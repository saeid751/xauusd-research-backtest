#!/usr/bin/env python3
"""Build a research-only XAUUSD M1 dataset from immutable raw monthly Bid/Ask CSVs.

Every row outside the DST-aware Dukascopy XAUUSD session calendar is excluded
from this derived dataset. Raw source files are read-only and never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import provider_boundary_partial_m1_slots, session_open_minute_series

OHLC = ["open", "high", "low", "close"]
REQUIRED = {"timestamp", *OHLC, "volume"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def month_bounds(month: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    if len(month) != 7 or month[4] != "-":
        raise ValueError("--month must be YYYY-MM")
    year, number = map(int, month.split("-"))
    start = pd.Timestamp(date(year, number, 1), tz="UTC")
    end = start + pd.offsets.MonthBegin(1)
    return start, end


def expected_minutes(month: str) -> pd.DatetimeIndex:
    start, end = month_bounds(month)
    slots = session_open_minute_series(start, end)
    return slots.index[slots.astype(bool)]


def inspect_source(path: Path, side: str, month: str, expected: pd.DatetimeIndex):
    raw = path.read_bytes()
    frame = pd.read_csv(io.BytesIO(raw))
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError(f"{side}: missing columns {sorted(missing)}")
    if frame.empty:
        raise ValueError(f"{side}: source CSV is empty")
    numeric_ts = pd.to_numeric(frame["timestamp"], errors="coerce")
    if numeric_ts.isna().any():
        raise ValueError(f"{side}: invalid Unix-millisecond timestamps")
    ts = pd.to_datetime(numeric_ts, unit="ms", utc=True, errors="coerce")
    if ts.isna().any() or not ts.is_monotonic_increasing or ts.duplicated().any():
        raise ValueError(f"{side}: invalid, unordered or duplicate timestamps")
    start, end = month_bounds(month)
    if (ts < start).any() or (ts >= end).any():
        raise ValueError(f"{side}: timestamp outside requested month")
    prices = frame[OHLC].apply(pd.to_numeric, errors="coerce")
    volume = pd.to_numeric(frame["volume"], errors="coerce")
    if prices.isna().any().any() or volume.isna().any():
        raise ValueError(f"{side}: missing or non-numeric price/volume")
    values = prices.to_numpy(dtype="float64")
    if not pd.notna(values).all() or not (abs(values) < float("inf")).all():
        raise ValueError(f"{side}: non-finite OHLC")
    if (prices <= 0).any().any() or (volume < 0).any() or volume.isna().any() or not (volume.abs() < float("inf")).all():
        raise ValueError(f"{side}: non-positive OHLC or invalid/non-finite/negative volume")
    bad = (
        (prices["high"] < prices[["open", "close", "low"]].max(axis=1))
        | (prices["low"] > prices[["open", "close", "high"]].min(axis=1))
        | (prices["high"] < prices["low"])
    )
    if bad.any():
        raise ValueError(f"{side}: {int(bad.sum())} invalid OHLC rows")

    in_session = pd.DatetimeIndex(ts).isin(expected)
    derived = frame.loc[in_session].copy()
    derived_ts = pd.DatetimeIndex(ts[in_session])
    missing_expected = expected.difference(derived_ts)
    coverage = len(derived_ts) / max(len(expected), 1)
    if len(missing_expected):
        run_sizes = missing_expected.to_series().groupby(
            (missing_expected.to_series().diff().dt.total_seconds().ne(60)).cumsum()
        ).size()
        longest_missing_run = int(run_sizes.max())
    else:
        longest_missing_run = 0
    # Keep the project's established raw-data acceptance gates: >=99.5%
    # session coverage and no unexpected missing run longer than 10 minutes.
    # Missing bars remain missing; no interpolation or synthetic rows are added.
    if coverage < 0.995 or longest_missing_run > 10:
        raise ValueError(
            f"{side}: session coverage/gap gate failed: coverage={coverage:.6%}, "
            f"missing={len(missing_expected)}, longest_run={longest_missing_run}"
        )

    outside = ~in_session
    boundary_slots = provider_boundary_partial_m1_slots(*month_bounds(month))
    provider_boundary = outside & pd.DatetimeIndex(ts).isin(boundary_slots)
    outside_nonboundary = outside & ~provider_boundary
    flat = prices.nunique(axis=1).eq(1)
    zero_volume = volume.eq(0)
    exceptions = int((outside_nonboundary & ~(flat & zero_volume)).sum())
    boundary_nonflat = int((provider_boundary & ~(flat & zero_volume)).sum())
    derived_bytes = derived.to_csv(index=False, lineterminator="\n").encode("utf-8")
    return derived_bytes, {
        "source_file": path.name,
        "source_rows": int(len(frame)),
        "source_bytes": len(raw),
        "source_sha256": sha256(raw),
        "source_out_of_session_rows_excluded": int(outside.sum()),
        "excluded_flat_zero_volume_rows": int((outside_nonboundary & flat & zero_volume).sum()),
        "excluded_nonflat_or_nonzero_volume_rows": exceptions,
        "excluded_provider_boundary_partial_m1_rows": int(provider_boundary.sum()),
        "excluded_provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows": boundary_nonflat,
        "research_file": path.name,
        "research_rows": int(len(derived)),
        "expected_session_minutes": int(len(expected)),
        "missing_expected_session_minutes": int(len(missing_expected)),
        "longest_missing_run_minutes": longest_missing_run,
        "session_coverage": coverage,
        "research_bytes": len(derived_bytes),
        "research_sha256": sha256(derived_bytes),
        "first_utc": derived_ts.min().isoformat().replace("+00:00", "Z"),
        "last_utc": derived_ts.max().isoformat().replace("+00:00", "Z"),
    }, derived


def build(month: str, raw_root: Path, output: Path, report: Path) -> dict:
    expected = expected_minutes(month)
    results, details, frames = {}, {}, {}
    for side in ("bid", "ask"):
        matches = sorted((raw_root / side).glob(f"xauusd-m1-{side}-{month}-*.csv"))
        if len(matches) != 1:
            raise ValueError(f"{side}: expected exactly one raw monthly CSV, found {len(matches)}")
        payload, detail, frame = inspect_source(matches[0], side, month, expected)
        results[side], details[side], frames[side] = payload, detail, frame

    bid_ts = pd.to_datetime(pd.read_csv(io.BytesIO(results["bid"]))["timestamp"], unit="ms", utc=True)
    ask_ts = pd.to_datetime(pd.read_csv(io.BytesIO(results["ask"]))["timestamp"], unit="ms", utc=True)
    if not bid_ts.equals(ask_ts):
        raise ValueError("derived Bid/Ask timestamps are not exactly aligned")
    bid_close = pd.to_numeric(frames["bid"]["close"], errors="coerce").to_numpy()
    ask_close = pd.to_numeric(frames["ask"]["close"], errors="coerce").to_numpy()
    spread = ask_close - bid_close
    if (spread < 0).any():
        raise ValueError(f"negative in-session Ask-minus-Bid spread rows: {int((spread < 0).sum())}")

    manifest = {
        "schema_version": 1,
        "dataset_type": "research_session_only",
        "instrument": "XAUUSD",
        "provider": "Dukascopy via dukascopy-node 1.52.0",
        "timeframe": "M1",
        "month": month,
        "timezone": "UTC",
        "session_calendar": "Dukascopy official XAU/USD Trading Breaks API for 2026 plus America/New_York DST; OPM proxy outside 2026",
        "session_calendar_version": "dukascopy_xauusd_breaks_2026_v1",
        "provider_boundary_partial_m1_policy_version": "minute_interval_overlap_v1",
        "raw_source_is_immutable": True,
        "raw_rows_are_filtered_not_modified": True,
        "expected_session_minutes": int(len(expected)),
        "missing_expected_session_minutes": int(details["bid"]["missing_expected_session_minutes"]),
        "longest_missing_run_minutes": int(details["bid"]["longest_missing_run_minutes"]),
        "session_coverage": float(details["bid"]["session_coverage"]),
        "bid_ask_common_timestamps": int(len(bid_ts)),
        "bid_ask_timestamp_match_ratio": 1.0,
        "negative_in_session_spread_rows": int((spread < 0).sum()),
        "files": details,
        "status": "QC_PASSED",
        "research_eligible": True,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, suffix=".tmp", delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with tarfile.open(temp_path, "w:gz") as archive:
            for side in ("bid", "ask"):
                info = tarfile.TarInfo(f"{side}/{details[side]['research_file']}")
                info.size = len(results[side])
                info.mtime = 0
                info.mode = 0o644
                archive.addfile(info, io.BytesIO(results[side]))
            payload = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
            info = tarfile.TarInfo("manifest.json")
            info.size = len(payload)
            info.mtime = 0
            info.mode = 0o644
            archive.addfile(info, io.BytesIO(payload))
        os.replace(temp_path, output)
    finally:
        temp_path.unlink(missing_ok=True)
    manifest["bundle"] = {
        "file": output.name,
        "bytes": output.stat().st_size,
        "sha256": sha256(output.read_bytes()),
    }
    report.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# XAUUSD {month} research session-only dataset QC",
        "",
        "**Disposition:** `QC_PASSED` — derived research dataset is eligible; original raw archive remains unchanged.",
        "",
        f"- Expected tradable M1 minutes: {len(expected):,}",
        f"- Bid/Ask common timestamps: {len(bid_ts):,} (100% exact alignment)",
        f"- Negative in-session spreads: {int((spread < 0).sum())}",
        f"- Derived archive SHA-256: `{manifest['bundle']['sha256']}`",
        "",
        "| Side | Raw rows | Excluded outside session | Flat zero-volume excluded | Boundary partial M1 excluded | Other non-flat/positive-volume exceptions excluded | Research rows |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for side in ("bid", "ask"):
        d = details[side]
        lines.append(
            f"| {side.upper()} | {d['source_rows']:,} | "
            f"{d['source_out_of_session_rows_excluded']:,} | "
            f"{d['excluded_flat_zero_volume_rows']:,} | "
            f"{d['excluded_provider_boundary_partial_m1_rows']:,} | "
            f"{d['excluded_nonflat_or_nonzero_volume_rows']:,} | "
            f"{d['research_rows']:,} |"
        )
    lines += [
        "",
        "All out-of-session rows are excluded from the derived research files, including non-flat/positive-volume exceptions. No source rows are edited, overwritten, filled, or synthesized.",
        "",
        "The original raw Bid/Ask files remain byte-for-byte preserved in the separate monthly raw Release. This QC result certifies only the derived session-only dataset.",
        "",
    ]
    report.write_text("\n".join(lines), encoding="utf-8")
    return manifest


def verify(bundle: Path, month: str, raw_root: Path | None = None) -> dict:
    expected = expected_minutes(month)
    members = {}
    with tarfile.open(bundle, "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile() or member.name.startswith("/") or ".." in Path(member.name).parts:
                raise ValueError(f"unsafe archive member: {member.name}")
            if member.name in members:
                raise ValueError(f"duplicate archive member: {member.name}")
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError(f"cannot read archive member: {member.name}")
            members[member.name] = stream.read()
    if "manifest.json" not in members:
        raise ValueError("manifest.json missing")
    manifest = json.loads(members["manifest.json"])
    if manifest.get("dataset_type") != "research_session_only" or manifest.get("month") != month:
        raise ValueError("wrong dataset type or month")
    if manifest.get("status") != "QC_PASSED" or manifest.get("research_eligible") is not True:
        raise ValueError("derived dataset is not marked research eligible")
    if manifest.get("expected_session_minutes") != len(expected):
        raise ValueError("expected session count mismatch")
    frames = {}
    expected_members = {"manifest.json"}
    for side in ("bid", "ask"):
        d = manifest.get("files", {}).get(side, {})
        name = d.get("research_file")
        member_name = f"{side}/{name}"
        expected_members.add(member_name)
        payload = members.get(member_name)
        if payload is None or sha256(payload) != d.get("research_sha256") or len(payload) != d.get("research_bytes"):
            raise ValueError(f"{side}: derived CSV checksum/size mismatch")
        if raw_root is not None:
            raw_matches = sorted((raw_root / side).glob(f"xauusd-m1-{side}-{month}-*.csv"))
            if len(raw_matches) != 1:
                raise ValueError(f"{side}: expected exactly one raw source file during lineage verification")
            raw_bytes = raw_matches[0].read_bytes()
            if sha256(raw_bytes) != d.get("source_sha256") or len(raw_bytes) != d.get("source_bytes"):
                raise ValueError(f"{side}: raw source checksum/size differs from derived manifest")
        frame = pd.read_csv(io.BytesIO(payload))
        ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"), unit="ms", utc=True)
        observed = pd.DatetimeIndex(ts)
        if ts.isna().any() or not observed.isin(expected).all():
            raise ValueError(f"{side}: derived file contains invalid or non-session timestamps")
        missing = expected.difference(observed)
        coverage = len(observed) / max(len(expected), 1)
        if len(missing):
            run_sizes = missing.to_series().groupby(
                (missing.to_series().diff().dt.total_seconds().ne(60)).cumsum()
            ).size()
            longest = int(run_sizes.max())
        else:
            longest = 0
        if coverage < 0.995 or longest > 10:
            raise ValueError(f"{side}: session coverage/gap gate failed during verification")
        recorded_missing = d.get("missing_expected_session_minutes")
        if recorded_missing is not None and recorded_missing != len(missing):
            raise ValueError(f"{side}: missing-minute count differs from manifest")
        if len(frame) != d.get("research_rows"):
            raise ValueError(f"{side}: derived row count mismatch")
        frames[side] = frame
    if set(members) != expected_members:
        raise ValueError("derived archive members mismatch")
    bid_ts = pd.to_datetime(frames["bid"]["timestamp"], unit="ms", utc=True)
    ask_ts = pd.to_datetime(frames["ask"]["timestamp"], unit="ms", utc=True)
    if not bid_ts.equals(ask_ts):
        raise ValueError("derived Bid/Ask timestamps do not align")
    spread = pd.to_numeric(frames["ask"]["close"]) - pd.to_numeric(frames["bid"]["close"])
    if (spread < 0).any():
        raise ValueError("negative derived in-session spread")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", required=True, help="YYYY-MM")
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/dukascopy"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--verify-archive", type=Path)
    args = parser.parse_args()
    if bool(args.output) == bool(args.verify_archive):
        parser.error("provide exactly one of --output or --verify-archive")
    if args.verify_archive:
        result = verify(args.verify_archive, args.month, args.raw_root)
        print(json.dumps({"status": "VERIFIED", "month": args.month,
                          "research_eligible": result["research_eligible"],
                          "expected_session_minutes": result["expected_session_minutes"]}, indent=2))
    else:
        if not args.report:
            parser.error("--report is required with --output")
        result = build(args.month, args.raw_root, args.output, args.report)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Build and verify an immutable, checksum-addressed monthly XAUUSD Bid/Ask bundle."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
import re
import tarfile
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import gap_report, provider_boundary_partial_m1_slots, session_open_minute_series

OHLC = ["open", "high", "low", "close"]
MIN_FULL_MONTH_ROWS = 10_000
SCHEMA_VERSION = 1


def month_bounds(value: str) -> tuple[date, date]:
    if not re.fullmatch(r"\d{4}-\d{2}", value):
        raise ValueError("--month must be YYYY-MM")
    year, month = map(int, value.split("-"))
    start = date(year, month, 1)
    end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    return start, end


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_file_range(path: Path, side: str, month: str) -> tuple[date, date]:
    match = re.fullmatch(
        rf"xauusd-m1-{side}-(\d{{4}}-\d{{2}}-\d{{2}})-(\d{{4}}-\d{{2}}-\d{{2}})\.csv",
        path.name,
    )
    if not match:
        raise ValueError(f"{path.name}: filename does not match the monthly archive convention")
    start, end = (date.fromisoformat(x) for x in match.groups())
    month_start, month_end = month_bounds(month)
    if start < month_start or start >= month_end or end != month_end or start >= end:
        raise ValueError(f"{path.name}: file range must be within {month} and end at {month_end}")
    return start, end


def inspect_csv(path: Path, month: str, side: str, min_rows: int = MIN_FULL_MONTH_ROWS) -> tuple[pd.DataFrame, dict]:
    start, end = parse_file_range(path, side, month)
    month_start, month_end = month_bounds(month)
    row_floor = max(100, math.ceil(min_rows * (end - start).days / (month_end - month_start).days))
    raw = path.read_bytes()
    if len(raw) < 200:
        raise ValueError(f"{path.name}: file too small ({len(raw)} bytes)")
    frame = pd.read_csv(io.BytesIO(raw))
    required = {"timestamp", *OHLC, "volume"}
    if frame.empty or not required.issubset(frame.columns):
        raise ValueError(f"{path.name}: empty CSV or missing required columns")
    if len(frame) < row_floor:
        raise ValueError(f"{path.name}: only {len(frame)} rows; minimum is {row_floor}")
    ts_raw = pd.to_numeric(frame["timestamp"], errors="coerce")
    if ts_raw.isna().any():
        raise ValueError(f"{path.name}: invalid Unix-millisecond timestamp")
    ts = pd.to_datetime(ts_raw, unit="ms", utc=True, errors="coerce")
    if ts.isna().any():
        raise ValueError(f"{path.name}: timestamp conversion failed")
    if not ts.is_monotonic_increasing:
        raise ValueError(f"{path.name}: timestamps are not ordered")
    if ts.duplicated().any():
        raise ValueError(f"{path.name}: duplicate timestamps")
    lower, upper = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    if (ts < lower).any() or (ts >= upper).any():
        raise ValueError(f"{path.name}: timestamp outside [{start}, {end}) UTC")
    expected_slots = session_open_minute_series(lower, upper)
    expected_open = expected_slots.index[expected_slots.astype(bool)]
    missing_open = expected_open.difference(pd.DatetimeIndex(ts))
    timestamp_index = pd.DatetimeIndex(ts)
    outside_mask = ~timestamp_index.isin(expected_open)
    boundary_slots = provider_boundary_partial_m1_slots(lower, upper)
    provider_boundary_mask = timestamp_index.isin(boundary_slots)
    outside_boundary_mask = outside_mask & provider_boundary_mask
    outside_nonboundary_mask = outside_mask & ~provider_boundary_mask
    outside_session_rows = int(outside_mask.sum())
    missing_steps = missing_open.to_series().diff().dt.total_seconds()
    run_ids = missing_steps.ne(60).cumsum()
    max_missing_run = int(run_ids.groupby(run_ids).size().max()) if len(run_ids) else 0
    coverage = (len(expected_open) - len(missing_open)) / max(len(expected_open), 1)
    gap_stats = gap_report(pd.DatetimeIndex(ts))
    if coverage < 0.995:
        raise ValueError(f"{path.name}: expected-session coverage only {coverage:.4%}")
    if max_missing_run > 10:
        raise ValueError(f"{path.name}: longest missing expected-session run is {max_missing_run} minutes")
    prices = frame[OHLC].apply(pd.to_numeric, errors="coerce")
    if prices.isna().any().any():
        raise ValueError(f"{path.name}: non-numeric or missing OHLC")
    values = prices.to_numpy(dtype="float64")
    if not pd.notna(values).all() or not (abs(values) < float("inf")).all():
        raise ValueError(f"{path.name}: non-finite OHLC")
    if (prices <= 0).any().any():
        raise ValueError(f"{path.name}: non-positive OHLC")
    volume = pd.to_numeric(frame["volume"], errors="coerce")
    if volume.isna().any() or not pd.notna(volume).all() or not (abs(volume.to_numpy(dtype="float64")) < float("inf")).all():
        raise ValueError(f"{path.name}: non-numeric or non-finite volume")
    if (volume < 0).any():
        raise ValueError(f"{path.name}: negative volume")

    # The downloader deliberately uses -fl/--flats: Dukascopy documents these
    # zero-volume candles as occurring typically on weekends and market holidays.
    # Preserve them, but never let non-flat or positive-volume bars extend the
    # modeled tradable session.
    outside_flat_zero_volume_rows = 0
    out_of_session_nonflat_or_nonzero_volume_rows = 0
    provider_boundary_partial_m1_rows = int(outside_boundary_mask.sum())
    provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows = 0
    if outside_session_rows:
        all_flat_rows = prices.nunique(axis=1).eq(1)
        all_zero_volume = volume.eq(0)
        valid_outside = all_flat_rows & all_zero_volume
        outside_flat_zero_volume_rows = int((outside_nonboundary_mask & valid_outside).sum())
        # A source M1 row whose minute intersects a :59 provider break is a
        # partial boundary bar: preserve it in raw, exclude it from research,
        # but do not classify it as an unexplained session exception.
        provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows = int(
            (outside_boundary_mask & ~valid_outside).sum()
        )
        out_of_session_nonflat_or_nonzero_volume_rows = int(
            (outside_nonboundary_mask & ~valid_outside).sum()
        )
    bad = (
        (prices["high"] < prices[["open", "close", "low"]].max(axis=1))
        | (prices["low"] > prices[["open", "close", "high"]].min(axis=1))
        | (prices["high"] < prices["low"])
    )
    if bad.any():
        raise ValueError(f"{path.name}: {int(bad.sum())} OHLC invariant violations")
    frame = frame.copy()
    frame["timestamp"] = ts
    frame[OHLC] = prices
    details = {
        "file": path.name,
        "rows": int(len(frame)),
        "bytes": len(raw),
        "sha256": sha256_bytes(raw),
        "first_utc": ts.iloc[0].isoformat().replace("+00:00", "Z"),
        "last_utc": ts.iloc[-1].isoformat().replace("+00:00", "Z"),
        "ordered": True,
        "duplicates": 0,
        "bad_ohlc": 0,
        "expected_open_minutes": int(len(expected_open)),
        "missing_expected_open_minutes": int(len(missing_open)),
        "max_missing_expected_run_minutes": max_missing_run,
        "session_coverage_ratio": float(coverage),
        "out_of_session_rows": outside_session_rows,
        "out_of_session_flat_zero_volume_rows": outside_flat_zero_volume_rows,
        "out_of_session_nonflat_or_nonzero_volume_rows": out_of_session_nonflat_or_nonzero_volume_rows,
        "provider_boundary_partial_m1_rows": provider_boundary_partial_m1_rows,
        "provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows": provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows,
        "gap_analysis": gap_stats,
    }
    return frame, details


def expected_name(side: str, start: date, end: date) -> str:
    return f"xauusd-m1-{side}-{start.isoformat()}-{end.isoformat()}.csv"


def build_manifest(month: str, raw_root: Path, min_rows: int) -> tuple[dict, dict[str, Path]]:
    start, end = month_bounds(month)
    files = {}
    file_ranges = {}
    for side in ("bid", "ask"):
        candidates = sorted((raw_root / side).glob(f"xauusd-m1-{side}-{month}-*.csv"))
        if len(candidates) != 1:
            raise ValueError(f"{side}: expected exactly one CSV for {month}, found {len(candidates)}")
        files[side] = candidates[0]
        file_ranges[side] = parse_file_range(candidates[0], side, month)
    if file_ranges["bid"] != file_ranges["ask"]:
        raise ValueError("Bid and Ask file date ranges do not match")
    requested_start, requested_end = file_ranges["bid"]
    frames, details = {}, {}
    for side, path in files.items():
        frame, detail = inspect_csv(path, month, side, min_rows)
        frames[side], details[side] = frame, detail

    bid = frames["bid"].set_index("timestamp")
    ask = frames["ask"].set_index("timestamp")
    common = bid[["close"]].join(ask[["close"]], lsuffix="_bid", rsuffix="_ask", how="inner")
    if common.empty:
        raise ValueError("Bid and Ask have no common timestamps")
    spread = common["close_ask"] - common["close_bid"]
    match_ratio = len(common) / max(len(bid.index.union(ask.index)), 1)
    if match_ratio < 0.9999:
        raise ValueError(f"Bid/Ask timestamp overlap is below 99.99% ({match_ratio:.6%})")
    negative = int((spread < 0).sum())
    if negative:
        raise ValueError(f"Ask below Bid at {negative} common timestamps")

    manifest = {
        "schema_version": SCHEMA_VERSION,
        "instrument": "XAUUSD",
        "provider": "Dukascopy via dukascopy-node",
        "dukascopy_node_version": "1.52.0",
        "timeframe": "M1",
        "price_sides": ["bid", "ask"],
        "month": month,
        "from_utc_inclusive": requested_start.isoformat(),
        "to_utc_exclusive": requested_end.isoformat(),
        "timestamp_unit": "Unix epoch milliseconds converted to UTC",
        "session_calendar_version": (
            "dukascopy_xauusd_breaks_2026_v1" if month.startswith("2026-")
            else "opm_federal_proxy_v1"
        ),
        "session_calendar_source": (
            "Dukascopy official XAU/USD Trading Breaks API (instrument 2482)"
            if month.startswith("2026-")
            else "OPM federal-holiday proxy plus America/New_York DST"
        ),
        "provider_boundary_partial_m1_policy_version": "minute_interval_overlap_v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "files": details,
        "bid_ask": {
            "common_timestamps": int(len(common)),
            "timestamp_match_ratio": float(match_ratio),
            "bid_only_timestamps": int(len(bid.index.difference(ask.index))),
            "ask_only_timestamps": int(len(ask.index.difference(bid.index))),
            "negative_spread_rows": negative,
            "spread_close_min": float(spread.min()),
            "spread_close_median": float(spread.median()),
            "spread_close_mean": float(spread.mean()),
            "spread_close_max": float(spread.max()),
        },
        # Raw archive QC and strict research readiness are separate gates.
        # Preserve raw rows even when a short expected-session gap exists, but
        # never label that bundle strictly research-eligible.
        "status": (
            "RAW_ARCHIVED_REVIEW_REQUIRED"
            if any(d["out_of_session_nonflat_or_nonzero_volume_rows"] for d in details.values())
            else "QC_PASSED"
        ),
        "research_eligible": not any(
            d["out_of_session_nonflat_or_nonzero_volume_rows"]
            or d["missing_expected_open_minutes"]
            for d in details.values()
        ),
        "strict_research_eligible": not any(
            d["out_of_session_nonflat_or_nonzero_volume_rows"]
            or d["missing_expected_open_minutes"]
            for d in details.values()
        ),
        "research_readiness": (
            "STRICT_READY"
            if all(
                d["missing_expected_open_minutes"] == 0
                and d["out_of_session_nonflat_or_nonzero_volume_rows"] == 0
                for d in details.values()
            )
            else "REVIEW_REQUIRED"
        ),
    }
    return manifest, files


def write_bundle(month: str, raw_root: Path, output: Path, min_rows: int) -> dict:
    manifest, files = build_manifest(month, raw_root, min_rows)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix=output.name + ".", suffix=".tmp", dir=output.parent, delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with tarfile.open(temp_path, "w:gz") as archive:
            for side, path in files.items():
                archive.add(path, arcname=f"{side}/{path.name}")
            payload = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
            info = tarfile.TarInfo("manifest.json")
            info.size = len(payload)
            info.mtime = 0
            info.mode = 0o644
            archive.addfile(info, io.BytesIO(payload))
        os.replace(temp_path, output)
    finally:
        temp_path.unlink(missing_ok=True)
    manifest["bundle"] = {"file": output.name, "bytes": output.stat().st_size,
                          "sha256": sha256_bytes(output.read_bytes())}
    return manifest


def verify_bundle(bundle: Path, month: str, min_rows: int) -> tuple[dict, dict[str, bytes]]:
    start, end = month_bounds(month)
    expected = {"manifest.json"}
    members: dict[str, bytes] = {}
    with tarfile.open(bundle, "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile() or member.name.startswith("/") or ".." in Path(member.name).parts:
                raise ValueError(f"unsafe or unexpected archive member: {member.name}")
            if member.name in members:
                raise ValueError(f"duplicate archive member: {member.name}")
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError(f"cannot read archive member: {member.name}")
            members[member.name] = stream.read()
    manifest = json.loads(members["manifest.json"].decode("utf-8"))
    required = {"manifest.json"}
    for side in ("bid", "ask"):
        name = manifest.get("files", {}).get(side, {}).get("file")
        if not isinstance(name, str) or Path(name).name != name:
            raise ValueError(f"{side} manifest filename is invalid")
        required.add(f"{side}/{name}")
    if set(members) != required:
        raise ValueError(f"archive members mismatch: expected {sorted(required)}, got {sorted(members)}")
    if manifest.get("schema_version") != SCHEMA_VERSION or manifest.get("month") != month:
        raise ValueError("manifest schema/month mismatch")
    verified_frames = {}
    for side in ("bid", "ask"):
        name = manifest.get("files", {}).get(side, {}).get("file")
        if not isinstance(name, str) or Path(name).name != name:
            raise ValueError(f"{side} manifest filename is invalid")
        payload = members[f"{side}/{name}"]
        recorded = manifest.get("files", {}).get(side, {})
        if recorded.get("sha256") != sha256_bytes(payload) or recorded.get("bytes") != len(payload):
            raise ValueError(f"{side} checksum/size does not match manifest")
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir) / name
            temp_path.write_bytes(payload)
            actual_frame, actual = inspect_csv(temp_path, month, side, min_rows)
        verified_frames[side] = actual_frame.set_index("timestamp")
        for key in ("rows", "first_utc", "last_utc"):
            if recorded.get(key) != actual.get(key):
                raise ValueError(f"{side} manifest field mismatch: {key}")
        # Older verified releases predate the explicit exception counter.
        # Session counters are calendar-dependent. Immutable legacy Releases
        # predate the provider-exact 2026 calendar, so verify their raw bytes
        # and stable row bounds without comparing counters recalculated under
        # the new calendar. New manifests must match every session counter.
        if "provider_boundary_partial_m1_rows" in recorded:
            for key in ("out_of_session_flat_zero_volume_rows",
                        "out_of_session_nonflat_or_nonzero_volume_rows",
                        "provider_boundary_partial_m1_rows",
                        "provider_boundary_partial_m1_nonflat_or_nonzero_volume_rows",
                        "missing_expected_open_minutes"):
                if recorded.get(key, 0) != actual.get(key, 0):
                    raise ValueError(f"{side} manifest field mismatch: {key}")
    bid, ask = verified_frames["bid"], verified_frames["ask"]
    common = bid[["close"]].join(ask[["close"]], lsuffix="_bid", rsuffix="_ask", how="inner")
    spread = common["close_ask"] - common["close_bid"]
    ratio = len(common) / max(len(bid.index.union(ask.index)), 1)
    if ratio < 0.9999 or (spread < 0).any():
        raise ValueError("Bid/Ask alignment or spread verification failed")
    recorded_pair = manifest.get("bid_ask", {})
    if recorded_pair.get("common_timestamps") != len(common):
        raise ValueError("Bid/Ask common timestamp count does not match manifest")
    if recorded_pair.get("negative_spread_rows") != int((spread < 0).sum()):
        raise ValueError("Bid/Ask negative spread count does not match manifest")
    expected_status = (
        "RAW_ARCHIVED_REVIEW_REQUIRED"
        if any(
            manifest.get("files", {}).get(side, {}).get(
                "out_of_session_nonflat_or_nonzero_volume_rows", 0
            )
            for side in ("bid", "ask")
        )
        else "QC_PASSED"
    )
    if manifest.get("status") != expected_status:
        raise ValueError("bundle status does not match verified session-exception counts")
    strict_research_eligible = expected_status == "QC_PASSED" and not any(
        manifest.get("files", {}).get(side, {}).get("missing_expected_open_minutes", 0)
        for side in ("bid", "ask")
    )
    recorded_strict = manifest.get("strict_research_eligible")
    recorded_research_eligible = manifest.get("research_eligible")
    # Backward compatibility: older immutable Releases used research_eligible
    # only for out-of-session exceptions and did not include a strict field.
    if recorded_strict is not None:
        if recorded_strict is not strict_research_eligible:
            raise ValueError("bundle strict_research_eligible flag does not match verified session completeness")
        if recorded_research_eligible is not strict_research_eligible:
            raise ValueError("bundle research_eligible flag does not match strict session readiness")
        expected_readiness = "STRICT_READY" if strict_research_eligible else "REVIEW_REQUIRED"
        if manifest.get("research_readiness") != expected_readiness:
            raise ValueError("bundle research_readiness does not match verified session completeness")
    else:
        legacy_research_eligible = expected_status == "QC_PASSED"
        if recorded_research_eligible is not None and recorded_research_eligible is not legacy_research_eligible:
            raise ValueError("legacy bundle research_eligible flag does not match verified session status")
        if recorded_research_eligible is None and not legacy_research_eligible:
            raise ValueError("review-required legacy bundle is missing research_eligible=false")
    return manifest, members


def restore_bundle(bundle: Path, month: str, raw_root: Path, min_rows: int) -> dict:
    manifest, members = verify_bundle(bundle, month, min_rows)
    for side in ("bid", "ask"):
        start, end = month_bounds(month)
        name = manifest.get("files", {}).get(side, {}).get("file")
        if not isinstance(name, str) or Path(name).name != name:
            raise ValueError(f"{side} manifest filename is invalid")
        destination = raw_root / side / name
        payload = members[f"{side}/{name}"]
        digest = sha256_bytes(payload)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            if sha256_bytes(destination.read_bytes()) != digest:
                raise ValueError(f"refusing to overwrite different existing raw file: {destination}")
            continue
        temp = destination.with_suffix(destination.suffix + ".tmp")
        temp.write_bytes(payload)
        if sha256_bytes(temp.read_bytes()) != digest:
            temp.unlink(missing_ok=True)
            raise ValueError(f"restored file checksum mismatch: {destination}")
        os.replace(temp, destination)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", required=True, help="Calendar month YYYY-MM")
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/dukascopy"))
    parser.add_argument("--min-rows", type=int, default=MIN_FULL_MONTH_ROWS)
    parser.add_argument("--output", type=Path, help="Create a verified .tar.gz monthly bundle")
    parser.add_argument("--verify-archive", type=Path, help="Verify an existing monthly bundle")
    parser.add_argument("--extract-to", type=Path, help="Restore verified raw files under this raw root")
    args = parser.parse_args()
    if args.min_rows < 1:
        parser.error("--min-rows must be positive")
    if bool(args.output) == bool(args.verify_archive):
        parser.error("provide exactly one of --output or --verify-archive")
    if args.verify_archive:
        manifest = restore_bundle(args.verify_archive, args.month, args.extract_to or args.raw_root, args.min_rows)
        print(json.dumps({"status": "VERIFIED_AND_RESTORED", "month": args.month,
                          "files": manifest["files"], "bid_ask": manifest["bid_ask"]}, indent=2))
    else:
        manifest = write_bundle(args.month, args.raw_root, args.output, args.min_rows)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

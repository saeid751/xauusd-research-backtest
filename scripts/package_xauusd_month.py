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
from functools import lru_cache
from datetime import date, datetime, timezone
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import (
    GOLD_LIVE_LAUNCH_UTC, gap_report, session_open_minute_series,
    is_provider_break_boundary_minute, is_documented_closed_minute,
)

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


@lru_cache(maxsize=48)
def _expected_open_minutes(month_start_utc: str, month_end_utc: str) -> pd.DatetimeIndex:
    lower = pd.Timestamp(month_start_utc)
    upper = pd.Timestamp(month_end_utc)
    slots = session_open_minute_series(lower, upper)
    return pd.DatetimeIndex(
        slots.index[slots.astype(bool) & (slots.index >= GOLD_LIVE_LAUNCH_UTC)]
    )


def inspect_csv(
    path: Path, month: str, side: str, min_rows: int = MIN_FULL_MONTH_ROWS,
    include_gap_report: bool = True,
) -> tuple[pd.DataFrame, dict]:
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
    if (ts != ts.dt.floor("min")).any():
        raise ValueError(f"{path.name}: timestamps are not minute-aligned")
    if not ts.is_monotonic_increasing:
        raise ValueError(f"{path.name}: timestamps are not ordered")
    if ts.duplicated().any():
        raise ValueError(f"{path.name}: duplicate timestamps")
    lower, upper = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    if (ts < lower).any() or (ts >= upper).any():
        raise ValueError(f"{path.name}: timestamp outside [{start}, {end}) UTC")
    expected_open = _expected_open_minutes(lower.isoformat(), upper.isoformat())
    missing_open = expected_open.difference(pd.DatetimeIndex(ts))
    timestamp_index = pd.DatetimeIndex(ts)
    prelaunch_mask = timestamp_index < GOLD_LIVE_LAUNCH_UTC
    outside_mask = (timestamp_index >= GOLD_LIVE_LAUNCH_UTC) & ~timestamp_index.isin(expected_open)
    outside_session_rows = int(outside_mask.sum())
    prelaunch_rows_unverified = int(prelaunch_mask.sum())
    missing_steps = missing_open.to_series().diff().dt.total_seconds()
    run_ids = missing_steps.ne(60).cumsum()
    max_missing_run = int(run_ids.groupby(run_ids).size().max()) if len(run_ids) else 0
    coverage = (len(expected_open) - len(missing_open)) / max(len(expected_open), 1)
    gap_stats = gap_report(pd.DatetimeIndex(ts)) if include_gap_report else None
    # Coverage and longest missing runs are diagnostics only. A scheduled-open
    # minute without a row is not proof of provider loss or a guaranteed no-tick bar.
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
    flat_ohlc = (
        prices["open"].eq(prices["high"])
        & prices["open"].eq(prices["low"])
        & prices["open"].eq(prices["close"])
    )
    zero_volume_flat = volume.eq(0) & flat_ohlc
    zero_volume_nonflat = volume.eq(0) & ~flat_ohlc

    # Preserve zero-volume/non-flat OHLC when its geometry is valid. Volume
    # semantics remain unresolved; this blocks volume-dependent research but
    # must not corrupt or discard valid price observations.
    outside_flat_zero_volume_rows = 0
    outside_boundary_rows = 0
    outside_documented_closure_rows = 0
    if outside_session_rows:
        outside_prices = prices.loc[outside_mask]
        outside_volume = volume.loc[outside_mask]
        flat_rows = flat_ohlc.loc[outside_mask]
        zero_volume_rows = outside_volume.eq(0)
        outside_timestamps = timestamp_index[outside_mask]
        boundary_rows = pd.Series(
            [is_provider_break_boundary_minute(value) for value in outside_timestamps],
            index=outside_prices.index,
        )
        documented_closure_rows = pd.Series(
            [is_documented_closed_minute(value) for value in outside_timestamps],
            index=outside_prices.index,
        )
        # Raw data are immutable: preserve non-flat provider prints that fall
        # inside an official/provider-modelled closure, but exclude them from
        # research bars in the backtest loader. Unknown out-of-session prints
        # still fail closed.
        valid_outside = (flat_rows & zero_volume_rows) | boundary_rows | documented_closure_rows
        invalid_outside = int((~valid_outside).sum())
        if invalid_outside:
            raise ValueError(
                f"{path.name}: {invalid_outside} out-of-session rows are neither "
                "zero-volume flat candles, documented closure prints, or close-boundary prints"
            )
        outside_flat_zero_volume_rows = int((flat_rows & zero_volume_rows).sum())
        outside_boundary_rows = int(boundary_rows.sum())
        outside_documented_closure_rows = int((documented_closure_rows & ~boundary_rows).sum())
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
        "zero_volume_rows": int(volume.eq(0).sum()),
        "zero_volume_flat_rows": int(zero_volume_flat.sum()),
        "zero_volume_nonflat_rows": int(zero_volume_nonflat.sum()),
        "volume_semantics_status": "UNRESOLVED" if zero_volume_nonflat.any() else "NO_NONFLAT_ZERO_VOLUME_ROWS",
        "session_model_status": (
            "UNVERIFIED_PRE_LAUNCH" if month_end <= GOLD_LIVE_LAUNCH_UTC.date()
            else "PARTIALLY_UNVERIFIED_PRE_LAUNCH" if month_start < GOLD_LIVE_LAUNCH_UTC.date()
            else "KNOWN_LIVE_PRODUCT"
        ),
        "prelaunch_rows_unverified": prelaunch_rows_unverified,
        "price_only_research_eligible": (
            month_start >= GOLD_LIVE_LAUNCH_UTC.date() and len(missing_open) == 0
        ),
        "volume_dependent_research_eligible": (
            month_start >= GOLD_LIVE_LAUNCH_UTC.date() and len(missing_open) == 0
            and not zero_volume_nonflat.any()
        ),
        "expected_open_minutes": int(len(expected_open)),
        "missing_expected_open_minutes": int(len(missing_open)),
        "max_missing_expected_run_minutes": max_missing_run,
        "session_coverage_ratio": float(coverage),
        "out_of_session_rows": outside_session_rows,
        "out_of_session_flat_zero_volume_rows": outside_flat_zero_volume_rows,
        "out_of_session_documented_boundary_rows": outside_boundary_rows,
        "out_of_session_documented_closure_rows": outside_documented_closure_rows,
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
    bid_only = bid.index.difference(ask.index)
    ask_only = ask.index.difference(bid.index)
    match_ratio = len(common) / max(len(bid.index.union(ask.index)), 1)
    if len(bid_only) or len(ask_only):
        raise ValueError(
            "Bid/Ask timestamps must match exactly; "
            f"bid_only={len(bid_only)}, ask_only={len(ask_only)}. "
            "Do not fill or silently intersect unmatched source rows."
        )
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
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "files": details,
        "bid_ask": {
            "common_timestamps": int(len(common)),
            "timestamp_match_ratio": float(match_ratio),
            "bid_only_timestamps": int(len(bid_only)),
            "ask_only_timestamps": int(len(ask_only)),
            "negative_spread_rows": negative,
            "spread_close_min": float(spread.min()),
            "spread_close_median": float(spread.median()),
            "spread_close_mean": float(spread.mean()),
            "spread_close_max": float(spread.max()),
        },
        "bundle_integrity_status": "PASS",
        "status": "QC_PASSED",
        "price_only_research_eligible": all(
            detail["price_only_research_eligible"] for detail in details.values()
        ),
        "volume_dependent_research_eligible": all(
            detail["volume_dependent_research_eligible"] for detail in details.values()
        ),
        "research_eligible": all(
            detail["price_only_research_eligible"]
            and detail["volume_dependent_research_eligible"]
            for detail in details.values()
        ),
        "research_eligibility_blockers": [
            f"{side}: {key}"
            for side, detail in details.items()
            for key, blocked in (
                ("unverified_session_regime", detail["session_model_status"] != "KNOWN_LIVE_PRODUCT"),
                ("unclassified_expected_open_gaps", detail["missing_expected_open_minutes"] > 0),
                ("unresolved_volume_semantics", detail["volume_semantics_status"] == "UNRESOLVED"),
            )
            if blocked
        ],
    }
    return manifest, files


def write_bundle(month: str, raw_root: Path, output: Path, min_rows: int) -> dict:
    manifest, files = build_manifest(month, raw_root, min_rows)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(f"refusing to overwrite existing bundle: {output}")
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
        os.link(temp_path, output)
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
    verified_details = {}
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
            actual_frame, actual = inspect_csv(
                temp_path, month, side, min_rows, include_gap_report=False
            )
        verified_frames[side] = actual_frame.set_index("timestamp")
        verified_details[side] = actual
        exact_fields = (
            "rows", "first_utc", "last_utc", "zero_volume_rows",
            "zero_volume_flat_rows", "zero_volume_nonflat_rows",
            "volume_semantics_status", "session_model_status",
            "prelaunch_rows_unverified", "expected_open_minutes",
            "missing_expected_open_minutes", "max_missing_expected_run_minutes",
            "price_only_research_eligible", "volume_dependent_research_eligible",
            "out_of_session_rows", "out_of_session_flat_zero_volume_rows",
            "out_of_session_documented_boundary_rows",
            "out_of_session_documented_closure_rows",
        )
        for key in exact_fields:
            if key in recorded and recorded.get(key) != actual.get(key):
                raise ValueError(f"{side} manifest field mismatch: {key}")
        if "session_coverage_ratio" in recorded and not math.isclose(
            float(recorded["session_coverage_ratio"]),
            float(actual["session_coverage_ratio"]), rel_tol=0.0, abs_tol=1e-12
        ):
            raise ValueError(f"{side} manifest field mismatch: session_coverage_ratio")
    bid, ask = verified_frames["bid"], verified_frames["ask"]
    common = bid[["close"]].join(ask[["close"]], lsuffix="_bid", rsuffix="_ask", how="inner")
    spread = common["close_ask"] - common["close_bid"]
    bid_only = bid.index.difference(ask.index)
    ask_only = ask.index.difference(bid.index)
    ratio = len(common) / max(len(bid.index.union(ask.index)), 1)
    if len(bid_only) or len(ask_only) or (spread < 0).any():
        raise ValueError(
            "Bid/Ask timestamps must match exactly and Ask must not be below Bid; "
            f"bid_only={len(bid_only)}, ask_only={len(ask_only)}"
        )
    recorded_pair = manifest.get("bid_ask", {})
    if recorded_pair.get("common_timestamps") != len(common):
        raise ValueError("Bid/Ask common timestamp count does not match manifest")
    if recorded_pair.get("bid_only_timestamps", 0) != len(bid_only):
        raise ValueError("Bid-only timestamp count does not match manifest")
    if recorded_pair.get("ask_only_timestamps", 0) != len(ask_only):
        raise ValueError("Ask-only timestamp count does not match manifest")
    if recorded_pair.get("negative_spread_rows") != int((spread < 0).sum()):
        raise ValueError("Bid/Ask negative spread count does not match manifest")
    if manifest.get("bundle_integrity_status", "PASS") != "PASS":
        raise ValueError("bundle integrity status is not PASS")
    expected_eligibility = {
        "price_only_research_eligible": all(
            detail["price_only_research_eligible"] for detail in verified_details.values()
        ),
        "volume_dependent_research_eligible": all(
            detail["volume_dependent_research_eligible"] for detail in verified_details.values()
        ),
        "research_eligible": all(
            detail["price_only_research_eligible"]
            and detail["volume_dependent_research_eligible"]
            for detail in verified_details.values()
        ),
    }
    for key, value in expected_eligibility.items():
        if key in manifest and manifest[key] != value:
            raise ValueError(f"manifest research eligibility mismatch: {key}")
    if manifest.get("status") != "QC_PASSED":
        raise ValueError("bundle is not marked QC_PASSED")
    # Raw bundle integrity is independent from research eligibility. A valid
    # immutable bundle may intentionally carry unresolved session/volume flags.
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
        with tempfile.NamedTemporaryFile(
            prefix=destination.name + ".", suffix=".tmp", dir=destination.parent, delete=False
        ) as stream:
            temp = Path(stream.name)
            stream.write(payload)
        try:
            if sha256_bytes(temp.read_bytes()) != digest:
                raise ValueError(f"restored file checksum mismatch: {destination}")
            try:
                os.link(temp, destination)
            except FileExistsError:
                if not destination.exists() or sha256_bytes(destination.read_bytes()) != digest:
                    raise ValueError(f"refusing to overwrite different existing raw file: {destination}")
        finally:
            temp.unlink(missing_ok=True)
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

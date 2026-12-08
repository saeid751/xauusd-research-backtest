#!/usr/bin/env python3
"""Read-only diagnostic of observed XAUUSD M1 rows versus the modeled session calendar.

This tool does not alter source files, infer a replacement calendar, or certify data.
It reports exact missing expected-session intervals and active rows outside the
currently modeled session so historical calendar changes can be reviewed safely.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import NEW_YORK, session_open_minute_series

OHLC = ["open", "high", "low", "close"]


def _runs(index: pd.DatetimeIndex) -> list[dict]:
    ordered = pd.DatetimeIndex(index).sort_values().unique()
    if not len(ordered):
        return []
    groups = ordered.to_series().diff().dt.total_seconds().ne(60).cumsum()
    result = []
    for _, values in ordered.to_series().groupby(groups):
        stamps = pd.DatetimeIndex(values)
        result.append({
            "from_utc": stamps[0].isoformat(),
            "to_utc_exclusive": (stamps[-1] + pd.Timedelta(minutes=1)).isoformat(),
            "missing_minutes": int(len(stamps)),
        })
    return sorted(result, key=lambda x: (-x["missing_minutes"], x["from_utc"]))


def analyze_frame(frame: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> dict:
    required = {"timestamp", *OHLC, "volume"}
    missing_columns = sorted(required - set(frame.columns))
    if missing_columns:
        raise ValueError(f"missing required columns: {missing_columns}")

    raw_ts = pd.to_numeric(frame["timestamp"], errors="coerce")
    if raw_ts.isna().any():
        raise ValueError(f"invalid timestamps: {int(raw_ts.isna().sum())}")
    timestamps = pd.to_datetime(raw_ts, unit="ms", utc=True, errors="coerce")
    if timestamps.isna().any():
        raise ValueError("timestamp conversion produced NaT")
    if not timestamps.is_monotonic_increasing:
        raise ValueError("timestamps are not ordered")
    if timestamps.duplicated().any():
        raise ValueError("duplicate timestamps found")
    if ((timestamps < start) | (timestamps >= end)).any():
        raise ValueError("timestamps outside requested [start, end)")

    prices = frame[OHLC].apply(pd.to_numeric, errors="coerce")
    volume = pd.to_numeric(frame["volume"], errors="coerce")
    if prices.isna().any().any() or volume.isna().any():
        raise ValueError("non-numeric OHLC or volume")
    if not np.isfinite(prices.to_numpy(dtype="float64")).all() or not np.isfinite(volume.to_numpy(dtype="float64")).all():
        raise ValueError("non-finite OHLC or volume")

    expected = session_open_minute_series(start, end)
    expected_open = pd.DatetimeIndex(expected.index[expected.astype(bool)])
    observed = pd.DatetimeIndex(timestamps)
    missing_expected = expected_open.difference(observed)
    outside = observed.difference(expected_open)

    outside_positions = observed.get_indexer(outside)
    outside_prices = prices.iloc[outside_positions]
    outside_volume = volume.iloc[outside_positions]
    flat = outside_prices.nunique(axis=1).eq(1)
    zero_volume = outside_volume.eq(0)
    active_mask = ~(flat & zero_volume)
    active_positions = outside_positions[active_mask.to_numpy()]

    active_local = observed[active_positions].tz_convert(NEW_YORK)
    by_hour = {}
    for hour in sorted(set(active_local.hour)):
        by_hour[f"{hour:02d}"] = int(sum(active_local.hour == hour))

    active_samples = []
    for pos in active_positions[:100]:
        active_samples.append({
            "timestamp_utc": observed[pos].isoformat(),
            "timestamp_new_york": observed[pos].tz_convert(NEW_YORK).isoformat(),
            "open": float(prices.iloc[pos]["open"]),
            "high": float(prices.iloc[pos]["high"]),
            "low": float(prices.iloc[pos]["low"]),
            "close": float(prices.iloc[pos]["close"]),
            "volume": float(volume.iloc[pos]),
        })

    missing_runs = _runs(missing_expected)
    return {
        "diagnostic_only": True,
        "modeled_session_timezone": "America/New_York",
        "requested_start_utc": start.isoformat(),
        "requested_end_utc_exclusive": end.isoformat(),
        "rows": int(len(frame)),
        "expected_open_minutes": int(len(expected_open)),
        "observed_expected_open_minutes": int(len(expected_open) - len(missing_expected)),
        "missing_expected_open_minutes": int(len(missing_expected)),
        "missing_expected_open_runs": len(missing_runs),
        "longest_missing_expected_runs": missing_runs[:50],
        "out_of_session_rows": int(len(outside)),
        "out_of_session_flat_zero_volume_rows": int((~active_mask).sum()),
        "out_of_session_active_rows": int(active_mask.sum()),
        "out_of_session_active_by_new_york_hour": by_hour,
        "out_of_session_active_samples": active_samples,
        "calendar_change_inferred": False,
        "certification": "NOT_CERTIFIED",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bid", type=Path, required=True)
    parser.add_argument("--ask", type=Path, required=True)
    parser.add_argument("--start", required=True, help="Inclusive UTC date/time")
    parser.add_argument("--end", required=True, help="Exclusive UTC date/time")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    start, end = pd.Timestamp(args.start), pd.Timestamp(args.end)
    start = start.tz_localize("UTC") if start.tzinfo is None else start.tz_convert("UTC")
    end = end.tz_localize("UTC") if end.tzinfo is None else end.tz_convert("UTC")
    if start >= end:
        parser.error("--start must be earlier than --end")

    results = {}
    for side, path in (("bid", args.bid), ("ask", args.ask)):
        raw = path.read_bytes()
        frame = pd.read_csv(path)
        results[side] = analyze_frame(frame, start, end)
        results[side]["source_file"] = str(path)
        results[side]["source_bytes"] = len(raw)
        results[side]["source_sha256"] = hashlib.sha256(raw).hexdigest()
    if results["bid"]["rows"] != results["ask"]["rows"]:
        alignment = "ROW_COUNTS_DIFFER"
    else:
        alignment = "ROW_COUNTS_MATCH_ONLY_TIMESTAMP_ALIGNMENT_NOT_PROVEN"
    report = {
        "schema_version": 1,
        "instrument": "XAUUSD",
        "purpose": "historical session-calendar diagnosis; no raw data mutation",
        "bid_ask_row_count_check": alignment,
        "sides": results,
        "interpretation": (
            "Observed activity outside the modeled calendar is evidence for review, "
            "not proof of a historical session schedule. Do not relax QC or relabel "
            "the calendar without independent historical evidence."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "bid_missing_minutes": results["bid"]["missing_expected_open_minutes"],
        "ask_missing_minutes": results["ask"]["missing_expected_open_minutes"],
        "bid_active_outside": results["bid"]["out_of_session_active_rows"],
        "ask_active_outside": results["ask"]["out_of_session_active_rows"],
        "certification": "NOT_CERTIFIED",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

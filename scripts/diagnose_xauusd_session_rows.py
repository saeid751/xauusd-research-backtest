#!/usr/bin/env python3
"""Emit row-level evidence for XAUUSD M1 records outside the modeled session."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

# When executed as `python scripts/<name>.py`, Python puts `scripts/` rather
# than the repository root on sys.path. The shared calendar module lives at
# the repository root, so add that exact root before importing it.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from market_sessions import NEW_YORK, session_open_minute_series


def inspect(path: Path, month: str) -> dict:
    frame = pd.read_csv(path)
    required = {"timestamp", "open", "high", "low", "close", "volume"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"{path.name}: missing columns {missing}")
    ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"),
                        unit="ms", utc=True, errors="coerce")
    if ts.isna().any():
        raise ValueError(f"{path.name}: invalid timestamp rows={int(ts.isna().sum())}")
    expected = session_open_minute_series(
        pd.Timestamp(f"{month}-01", tz="UTC"),
        pd.Timestamp((pd.Period(month) + 1).start_time, tz="UTC"),
    )
    expected_open = expected.index[expected.astype(bool)]
    present = pd.DatetimeIndex(ts)
    missing_expected = expected_open.difference(present)
    missing_runs = []
    if len(missing_expected):
        run_start = previous = missing_expected[0]
        for stamp in missing_expected[1:]:
            if stamp - previous != pd.Timedelta(minutes=1):
                missing_runs.append({"from_utc": run_start.isoformat(), "to_utc": previous.isoformat(),
                                     "minutes": int((previous-run_start)/pd.Timedelta(minutes=1))+1})
                run_start = stamp
            previous = stamp
        missing_runs.append({"from_utc": run_start.isoformat(), "to_utc": previous.isoformat(),
                             "minutes": int((previous-run_start)/pd.Timedelta(minutes=1))+1})
    outside = ~present.isin(expected_open)
    rows = []
    for pos in range(len(frame)):
        if not bool(outside[pos]):
            continue
        row = frame.iloc[pos]
        stamp = ts.iloc[pos]
        local = stamp.tz_convert(NEW_YORK)
        values = {k: pd.to_numeric(pd.Series([row[k]]), errors="coerce").iloc[0]
                  for k in ("open", "high", "low", "close", "volume")}
        prices = [values[k] for k in ("open", "high", "low", "close")]
        flat = all(pd.notna(v) for v in prices) and len(set(float(v) for v in prices)) == 1
        volume_zero = pd.notna(values["volume"]) and float(values["volume"]) == 0.0
        weekday = local.day_name()
        minute = local.hour * 60 + local.minute
        if local.weekday() == 5:
            reason = "Saturday"
        elif local.weekday() == 6 and minute < 18 * 60:
            reason = "Sunday_before_18_NY"
        elif local.weekday() <= 3 and 17 * 60 <= minute < 18 * 60:
            reason = "weekday_maintenance_break"
        elif local.weekday() == 4 and minute >= 17 * 60:
            reason = "Friday_after_17_NY"
        elif local.weekday() == 6 and minute >= 18 * 60:
            reason = "Sunday_open_boundary_or_calendar_mismatch"
        else:
            reason = "holiday_or_other_calendar_exclusion"
        rows.append({
            "row_number_1based": pos + 2,
            "timestamp_utc": stamp.isoformat(),
            "timestamp_new_york": local.isoformat(),
            "weekday_new_york": weekday,
            "reason_from_modeled_calendar": reason,
            **{k: (None if pd.isna(v) else float(v)) for k, v in values.items()},
            "ohlc_all_equal": bool(flat),
            "volume_is_zero": bool(volume_zero),
            "flat_zero_volume": bool(flat and volume_zero),
        })
    return {
        "file": path.name,
        "rows_total": int(len(frame)),
        "expected_session_minutes": int(len(expected_open)),
        "missing_expected_session_minutes": int(len(missing_expected)),
        "missing_expected_runs": missing_runs[:100],
        "out_of_session_rows": len(rows),
        "flat_zero_volume_rows": sum(r["flat_zero_volume"] for r in rows),
        "nonflat_or_nonzero_volume_rows": sum(not r["flat_zero_volume"] for r in rows),
        "out_of_session_records": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", required=True, help="YYYY-MM")
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/dukascopy"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reports = []
    errors = []
    for side in ("bid", "ask"):
        matches = sorted((args.raw_root / side).glob(f"xauusd-m1-{side}-{args.month}-*.csv"))
        if len(matches) != 1:
            errors.append({"side": side, "error": f"expected exactly one CSV; found {len(matches)}",
                           "matches": [p.name for p in matches]})
            continue
        try:
            reports.append({"side": side, **inspect(matches[0], args.month)})
        except Exception as exc:
            errors.append({"side": side, "error": repr(exc)})
    result = {
        "schema_version": 1,
        "instrument": "XAUUSD",
        "month": args.month,
        "timezone_for_session_review": "America/New_York",
        "purpose": "diagnostic only; does not modify or certify raw data",
        "sides": reports,
        "errors": errors,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "output": str(args.output),
        "sides": [{"side": r["side"], "out_of_session_rows": r["out_of_session_rows"],
                   "flat_zero_volume_rows": r["flat_zero_volume_rows"],
                   "nonflat_or_nonzero_volume_rows": r["nonflat_or_nonzero_volume_rows"]}
                  for r in reports],
        "errors": errors,
    }, indent=2))
    return 0 if reports and not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

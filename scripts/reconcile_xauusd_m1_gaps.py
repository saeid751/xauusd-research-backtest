#!/usr/bin/env python3
"""Read-only reconciliation of every M1 timestamp gap in the flat XAUUSD archive.

Classification is day-based and does not depend on a session time convention,
because the provider's weekly open/close times changed over 2003-2026:

* a gap whose fully covered days are Saturday/Sunday only is a weekend closure;
* a gap that fully covers a weekday is explained only when that date is a known
  exchange holiday (US federal holiday, Good Friday, 24/26 December, 2 January);
* a short gap inside a trading day is reported with its length and time of day,
  and is never filled.

Nothing is downloaded, written back or interpolated.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import _good_friday, us_federal_holidays  # noqa: E402

SIDES = ("bid", "ask")


def holiday_labels(first_year: int, last_year: int) -> dict[date, str]:
    labels: dict[date, str] = {}
    for year in range(first_year, last_year + 1):
        easter = _good_friday(year)
        labels.setdefault(easter, "Good Friday")
        for day in us_federal_holidays(year):
            labels.setdefault(day, "US federal holiday")
        labels.setdefault(date(year, 12, 24), "Christmas Eve")
        labels.setdefault(date(year, 12, 26), "Boxing Day")
        labels.setdefault(date(year, 12, 31), "New Year's Eve")
        labels.setdefault(date(year, 1, 2), "New Year holiday")
    return labels


def load_timestamps(archive: Path, side: str, months: list[str]) -> pd.DatetimeIndex:
    parts = []
    for month in months:
        path = archive / f"XAUUSD_{month}_M1_{side.upper()}.csv"
        frame = pd.read_csv(path, usecols=["timestamp"])
        parts.append(pd.to_datetime(frame["timestamp"], unit="ms", utc=True))
    index = pd.concat(parts, ignore_index=True)
    return pd.DatetimeIndex(index)


def classify_gap(start: pd.Timestamp, end: pd.Timestamp, holidays: dict[date, str]) -> dict:
    interior_start = start + pd.Timedelta(minutes=1)
    interior_end = end - pd.Timedelta(minutes=1)
    minutes = int((end - start).total_seconds() // 60) - 1
    if interior_end < interior_start:
        return {"kind": "none", "minutes": 0}

    first_day = interior_start.date()
    last_day = interior_end.date()
    full_days = []
    day = first_day
    while day <= last_day:
        day_start = pd.Timestamp(day, tz="UTC")
        day_end = day_start + pd.Timedelta(days=1)
        if interior_start <= day_start and interior_end >= day_end - pd.Timedelta(minutes=1):
            full_days.append(day)
        day += timedelta(days=1)

    weekday_full = [d for d in full_days if d.weekday() < 5]
    holiday_full = [d for d in weekday_full if d in holidays]
    unknown_full = [d for d in weekday_full if d not in holidays]

    local_hours = {start.tz_convert("America/New_York").hour, end.tz_convert("America/New_York").hour}
    if unknown_full:
        kind = "UNEXPLAINED"
    elif holiday_full:
        kind = "holiday_closure"
    elif full_days and all(d.weekday() >= 5 for d in full_days):
        kind = "weekend_closure"
    elif minutes >= 600:
        kind = "weekend_closure"
    elif minutes <= 120:
        kind = "intraday_break"
    else:
        kind = "session_edge"

    return {
        "kind": kind,
        "minutes": minutes,
        "from": start.isoformat(),
        "to": end.isoformat(),
        "full_days": [d.isoformat() for d in full_days],
        "weekday_full_days": [d.isoformat() for d in weekday_full],
        "holiday_days": [{"date": d.isoformat(), "name": holidays[d]} for d in holiday_full],
        "unexplained_days": [d.isoformat() for d in unknown_full],
        "ny_hours": sorted(local_hours),
    }


def summarise(gaps: list[dict]) -> dict:
    by_kind: dict[str, dict] = {}
    for gap in gaps:
        bucket = by_kind.setdefault(gap["kind"], {"runs": 0, "minutes": 0})
        bucket["runs"] += 1
        bucket["minutes"] += gap["minutes"]
    unexplained = [g for g in gaps if g["kind"] == "UNEXPLAINED"]
    intraday = [g for g in gaps if g["kind"] == "intraday_break"]
    return {
        "gap_runs": len(gaps),
        "gap_minutes_total": sum(g["minutes"] for g in gaps),
        "by_kind": by_kind,
        "unexplained_runs": len(unexplained),
        "unexplained_minutes": sum(g["minutes"] for g in unexplained),
        "unexplained_sample": unexplained[:40],
        "intraday_runs": len(intraday),
        "intraday_minutes": sum(g["minutes"] for g in intraday),
        "intraday_longest": sorted(intraday, key=lambda g: g["minutes"], reverse=True)[:10],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, default=ROOT / "data" / "output" / "xauusd_all")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "reports" / "data_quality" / "xauusd_flat_m1_gap_reconciliation.json")
    args = parser.parse_args()

    archive = args.archive_dir
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    months = sorted(b["month"] for b in manifest["bundles"])
    holidays = holiday_labels(int(months[0][:4]) - 1, int(months[-1][:4]) + 1)

    report = {
        "report_type": "XAUUSD flat M1 timestamp gap reconciliation",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "archive_dir": str(archive.resolve()),
        "mode": "READ_ONLY",
        "months": {"first": months[0], "last": months[-1], "count": len(months)},
        "sides": {},
    }
    indexes = {}
    for side in SIDES:
        index = load_timestamps(archive, side, months)
        indexes[side] = index
        seconds = index.to_series().diff().dt.total_seconds()
        gaps = []
        previous = None
        for stamp, delta in seconds.items():
            if previous is not None and delta is not None and delta > 60:
                gaps.append(classify_gap(previous, stamp, holidays))
            previous = stamp
        summary = summarise(gaps)
        summary.update({
            "rows": int(len(index)),
            "first_utc": index[0].isoformat(),
            "last_utc": index[-1].isoformat(),
            "duplicates": int(index.duplicated().sum()),
            "ordered": bool(index.is_monotonic_increasing),
        })
        report["sides"][side] = summary
        report["sides"][side]["gaps"] = gaps

    bid = indexes["bid"]
    ask = indexes["ask"]
    report["bid_ask"] = {
        "identical_timestamp_sets": bool(bid.equals(ask)),
        "bid_only": int(len(bid.difference(ask))),
        "ask_only": int(len(ask.difference(bid))),
        "ask_only_sample": [s.isoformat() for s in ask.difference(bid)[:10]],
        "bid_only_sample": [s.isoformat() for s in bid.difference(ask)[:10]],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    headline = {
        "output": str(args.output),
        "bid": {k: report["sides"]["bid"][k] for k in
                ("rows", "gap_runs", "gap_minutes_total", "by_kind",
                 "unexplained_runs", "unexplained_minutes", "duplicates", "ordered")},
        "ask": {k: report["sides"]["ask"][k] for k in
                ("rows", "gap_runs", "gap_minutes_total", "by_kind",
                 "unexplained_runs", "unexplained_minutes", "duplicates", "ordered")},
        "bid_ask": report["bid_ask"],
    }
    print(json.dumps(headline, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""UTC timestamp-gap classification using Dukascopy XAUUSD trading sessions.

Gold's published regular session is 18:00-17:00 America/New_York,
Sunday through Friday, with a daily 17:00-18:00 New York break.
The Friday closure continues until Sunday 18:00. DST is handled by zoneinfo.
Exceptional holiday closures are deliberately NOT auto-accepted; they remain
visible as unclassified gaps for manual review.
"""
from __future__ import annotations

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

NEW_YORK = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")


def _closure_windows(start: datetime, end: datetime):
    local_start = start.astimezone(NEW_YORK).date() - timedelta(days=1)
    local_end = end.astimezone(NEW_YORK).date() + timedelta(days=1)
    day = local_start
    while day <= local_end:
        if day.weekday() in (0, 1, 2, 3):
            close_start = datetime.combine(day, time(17, 0), NEW_YORK)
            close_end = datetime.combine(day, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "daily_break"
        elif day.weekday() == 4:
            sunday = day + timedelta(days=2)
            close_start = datetime.combine(day, time(17, 0), NEW_YORK)
            close_end = datetime.combine(sunday, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "weekend"
        day += timedelta(days=1)


def is_expected_regular_closure(start_utc: datetime, end_utc: datetime,
                                tolerance_minutes: int = 2) -> str | None:
    tolerance = timedelta(minutes=tolerance_minutes)
    for close_start, close_end, kind in _closure_windows(start_utc, end_utc):
        if close_start - tolerance <= start_utc and end_utc <= close_end + tolerance:
            return kind
    return None


def gap_report(index: pd.DatetimeIndex, review_threshold_minutes: int = 10) -> dict:
    if len(index) < 2:
        return {
            "missing_runs": 0, "expected_closure_runs": 0, "unexpected_runs": 0,
            "unexpected_over_threshold": 0, "unexpected_minutes": 0,
            "review_threshold_minutes": review_threshold_minutes,
            "longest_unexpected": [],
        }

    ordered = pd.DatetimeIndex(index).sort_values().unique()
    seconds = ordered.to_series().diff().dt.total_seconds()
    gaps = []
    for end, delta in seconds.dropna().items():
        if delta <= 60:
            continue
        start = end - pd.Timedelta(seconds=float(delta))
        missing_minutes = max(int(delta // 60) - 1, 1)
        kind = is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime())
        gaps.append({
            "from": start.isoformat(), "to": end.isoformat(),
            "missing_minutes": missing_minutes,
            "classification": kind or "UNCLASSIFIED",
        })

    expected = [g for g in gaps if g["classification"] != "UNCLASSIFIED"]
    unexpected = [g for g in gaps if g["classification"] == "UNCLASSIFIED"]
    over_threshold = [g for g in unexpected
                      if g["missing_minutes"] > review_threshold_minutes]
    longest = sorted(unexpected, key=lambda g: g["missing_minutes"], reverse=True)[:20]
    return {
        "missing_runs": len(gaps),
        "expected_closure_runs": len(expected),
        "unexpected_runs": len(unexpected),
        "unexpected_over_threshold": len(over_threshold),
        "unexpected_minutes": sum(g["missing_minutes"] for g in unexpected),
        "review_threshold_minutes": review_threshold_minutes,
        "longest_unexpected": longest,
    }



def session_open_minute_series(start_utc: pd.Timestamp, end_utc: pd.Timestamp) -> pd.Series:
    """Return expected regular-session M1 slots over [start_utc, end_utc).

    This is a conservative baseline calendar. It excludes the published daily
    break and weekend closure, but does not assume exceptional holidays are
    closed. Missing observations during such periods therefore remain visible
    as incomplete bars rather than being silently filled.
    """
    start = pd.Timestamp(start_utc)
    end = pd.Timestamp(end_utc)
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("session calendar boundaries must be timezone-aware")
    start = start.tz_convert("UTC").floor("min")
    end = end.tz_convert("UTC").ceil("min")
    if end <= start:
        return pd.Series(dtype="int8")
    index = pd.date_range(start, end, freq="1min", inclusive="left")
    local = index.tz_convert(NEW_YORK)
    weekday = local.dayofweek
    minute_of_day = local.hour * 60 + local.minute
    is_open = (
        ((weekday <= 3) & ((minute_of_day < 17 * 60) | (minute_of_day >= 18 * 60)))
        | ((weekday == 4) & (minute_of_day < 17 * 60))
        | ((weekday == 6) & (minute_of_day >= 18 * 60))
    )
    return pd.Series(is_open.astype("int8"), index=index)

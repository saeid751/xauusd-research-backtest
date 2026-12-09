"""UTC timestamp-gap classification using Dukascopy XAUUSD trading sessions.

Regular XAUUSD hours: Sunday 18:00 through Friday 17:00 America/New_York.
The weekday maintenance break is 17:00-18:00 New York time. For 2026, exact
XAU/USD holiday/special breaks come from Dukascopy's official Trading Breaks
API (instrument ID 2482); M1 slots intersecting a break are excluded. For
other years, OPM federal-holiday dates remain a documented proxy. DST is
handled by the IANA time zone database.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

NEW_YORK = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")

_CALENDAR_DIR = Path(__file__).resolve().parent / "data" / "calendar"


def _load_provider_breaks() -> tuple[tuple, set[int]]:
    """Load every provider calendar file, deduplicate by id, return (breaks, years)."""
    by_id: dict[str, tuple] = {}
    years: set[int] = set()
    for path in sorted(_CALENDAR_DIR.glob("dukascopy_xauusd_breaks_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        query_start = data.get("query_window_start_utc")
        query_end = data.get("query_window_end_exclusive_utc")
        if data.get("calendar_scope") == "single_closure":
            # A reviewed single closure does not replace the OPM proxy for its year.
            pass
        elif query_start and query_end:
            # Only complete calendar years may replace the OPM proxy; a partial
            # leading or trailing year keeps the proxy in addition to the breaks.
            first = int(query_start[:4]) + (0 if query_start[5:] == "01-01T00:00:00Z" else 1)
            last = int(query_end[:4]) - 1
            years.update(range(first, last + 1))
        else:
            years.update({int(e["start_utc"][:4]) for e in data.get("entries", [])})
            years.update({int(e["end_utc"][:4]) for e in data.get("entries", [])})
        for entry in data.get("entries", []):
            start = pd.Timestamp(entry["start_utc"])
            end = pd.Timestamp(entry["end_utc"])
            if end <= start:
                raise ValueError(f"invalid provider break {entry.get('id')}: {start} -> {end}")
            by_id[str(entry["id"])] = (start, end, entry["reason"])
    ordered = sorted(by_id.values(), key=lambda item: item[0])
    return tuple(ordered), years


DUKASCOPY_XAUUSD_BREAKS_2026, _PROVIDER_BREAK_YEARS = _load_provider_breaks()


def _nth_weekday(year: int, month: int, weekday: int, occurrence: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (occurrence - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    if month == 12:
        last = date(year, 12, 31)
    else:
        last = date(year, month + 1, 1) - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _observed(day: date) -> date:
    if day.weekday() == 5:
        return day - timedelta(days=1)
    if day.weekday() == 6:
        return day + timedelta(days=1)
    return day


def us_federal_holidays(year: int) -> set[date]:
    """Federal holiday dates plus OPM-style observed dates; Juneteenth from 2021."""
    actual = {
        date(year, 1, 1),
        _nth_weekday(year, 1, 0, 3),       # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),       # Washington's Birthday
        _last_weekday(year, 5, 0),         # Memorial Day
        date(year, 7, 4),
        _nth_weekday(year, 9, 0, 1),       # Labor Day
        _nth_weekday(year, 10, 0, 2),      # Columbus Day
        date(year, 11, 11),                # Veterans Day
        _nth_weekday(year, 11, 3, 4),      # Thanksgiving
        date(year, 12, 25),
    }
    if year >= 2021:
        actual.add(date(year, 6, 19))      # Juneteenth
    result = set(actual)
    result.update(_observed(day) for day in actual)
    return result


def _holiday_set(first_year: int, last_year: int) -> set[date]:
    holidays: set[date] = set()
    for year in range(first_year, last_year + 1):
        holidays.update(us_federal_holidays(year))
    return holidays


def _closure_windows(start: datetime, end: datetime):
    local_start = start.astimezone(NEW_YORK).date() - timedelta(days=1)
    local_end = end.astimezone(NEW_YORK).date() + timedelta(days=1)
    holidays = _holiday_set(local_start.year - 1, local_end.year + 1)
    day = local_start
    while day <= local_end:
        if day.year not in _PROVIDER_BREAK_YEARS and day in holidays and day.weekday() in (0, 1, 2, 3):
            close_start = datetime.combine(day, time(13, 0), NEW_YORK)
            close_end = datetime.combine(day, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "us_federal_holiday_proxy"
        elif day.year not in _PROVIDER_BREAK_YEARS and day in holidays and day.weekday() == 4:
            sunday = day + timedelta(days=2)
            close_start = datetime.combine(day, time(13, 0), NEW_YORK)
            close_end = datetime.combine(sunday, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "us_federal_holiday_weekend_proxy"
        elif day.weekday() in (0, 1, 2, 3):
            close_start = datetime.combine(day, time(17, 0), NEW_YORK)
            close_end = datetime.combine(day, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "daily_break"
        elif day.weekday() == 4:
            sunday = day + timedelta(days=2)
            close_start = datetime.combine(day, time(17, 0), NEW_YORK)
            close_end = datetime.combine(sunday, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "weekend"
        day += timedelta(days=1)

    # Exact provider-defined special breaks take precedence over the generic
    # OPM proxy for 2026. Keep the full UTC boundaries (including seconds).
    for close_start, close_end, reason in DUKASCOPY_XAUUSD_BREAKS_2026:
        start_dt = close_start.to_pydatetime()
        end_dt = close_end.to_pydatetime()
        if end_dt >= start and start_dt <= end:
            yield start_dt, end_dt, f"dukascopy_special:{reason}"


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


def provider_boundary_partial_m1_slots(start_utc: pd.Timestamp, end_utc: pd.Timestamp) -> pd.DatetimeIndex:
    """M1 slots intersected only by a provider break beginning at second 59.

    Dukascopy may publish a final partial M1 bar labelled HH:MM:00 while the
    official break begins at HH:MM:59. Preserve that source row in raw data,
    but exclude the overlapping minute from session-only research.
    """
    start = pd.Timestamp(start_utc)
    end = pd.Timestamp(end_utc)
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("boundary-slot range must be timezone-aware")
    start = start.tz_convert("UTC")
    end = end.tz_convert("UTC")
    slots = []
    for break_start, _break_end, _reason in DUKASCOPY_XAUUSD_BREAKS_2026:
        if break_start.second == 59 and break_start.microsecond == 0 and break_start.nanosecond == 0:
            slot = break_start.floor("min")
            if start <= slot < end:
                slots.append(slot)
    return pd.DatetimeIndex(sorted(set(slots)), tz="UTC")


def is_provider_boundary_partial_m1(timestamp: pd.Timestamp) -> bool:
    """Whether an M1 minute-start timestamp overlaps a provider break at :59."""
    ts = pd.Timestamp(timestamp)
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    else:
        ts = ts.tz_convert("UTC")
    if ts != ts.floor("min"):
        return False
    return ts in provider_boundary_partial_m1_slots(
        ts.floor("D"), ts.floor("D") + pd.Timedelta(days=1)
    )


def session_open_minute_series(start_utc: pd.Timestamp, end_utc: pd.Timestamp) -> pd.Series:
    """Return expected regular-session M1 slots over [start_utc, end_utc).

    Daily breaks, weekends and OPM federal-holiday closures are excluded.
    The federal-holiday calendar is a proxy; other special closures are not
    assumed and therefore remain visible as incomplete bars.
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
    holidays = _holiday_set(local[0].year - 1, local[-1].year + 1)
    holiday_mask = pd.Index(local.date).isin(holidays)
    # OPM holiday windows are only a proxy for years without a provider calendar.
    # Where the exact Dukascopy XAU/USD break schedule exists, it is authoritative.
    provider_year = pd.Index(local.year).isin(sorted(_PROVIDER_BREAK_YEARS))
    holiday_closure = (
        holiday_mask
        & (~provider_year)
        & (minute_of_day >= 13 * 60)
        & (minute_of_day < 18 * 60)
    )
    is_open = is_open & ~holiday_closure

    minute_end = index + pd.Timedelta(seconds=60)
    special_break = pd.Series(False, index=index)
    for break_start, break_end, _reason in DUKASCOPY_XAUUSD_BREAKS_2026:
        special_break |= (index < break_end) & (minute_end > break_start)
    is_open = is_open & ~special_break
    return pd.Series(is_open.astype("int8"), index=index)

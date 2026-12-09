"""UTC timestamp-gap classification using Dukascopy XAUUSD trading sessions.

Regular XAUUSD hours: Sunday 18:00 through Friday 17:00 America/New_York.
The weekday maintenance break is 17:00-18:00 New York time. On US national
holidays, Dukascopy closes XAU/USD from 13:00-17:00 New York time in addition
to the regular maintenance break. DST is handled by the IANA time zone database.
The federal-holiday dates are a documented proxy based on OPM's calendar;
unlisted/special closures remain unclassified for manual review.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

NEW_YORK = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")


def _nth_weekday(year: int, month: int, weekday: int, occurrence: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (occurrence - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    if month == 12:
        last = date(year, 12, 31)
    else:
        last = date(year, month + 1, 1) - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _easter_sunday(year: int) -> date:
    """Gregorian Easter computus (Meeus/Jones/Butcher)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)

def _good_friday(year: int) -> date:
    return _easter_sunday(year) - timedelta(days=2)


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
        # Columbus Day and Veterans Day are intentionally not OPM-proxied:
        # XAU/USD provider schedule/data show regular Gold trading on these dates.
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
        good_friday = _good_friday(day.year)
        if day == good_friday - timedelta(days=1):
            # Dukascopy's official bullion holiday notice closes Gold & Silver
            # on Good Friday; the feed shows closure from Thursday 18:00 NY
            # through the regular Sunday 18:00 NY reopening.
            close_start = datetime.combine(day, time(18, 0), NEW_YORK)
            sunday = good_friday + timedelta(days=2)
            close_end = datetime.combine(sunday, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "good_friday"
        elif day in holidays and day.weekday() in (0, 1, 2, 3):
            close_start = datetime.combine(day, time(13, 0), NEW_YORK)
            close_end = datetime.combine(day, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "us_federal_holiday"
        elif day in holidays and day.weekday() == 4:
            sunday = day + timedelta(days=2)
            close_start = datetime.combine(day, time(13, 0), NEW_YORK)
            close_end = datetime.combine(sunday, time(18, 0), NEW_YORK)
            yield close_start.astimezone(UTC), close_end.astimezone(UTC), "us_federal_holiday_weekend"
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

    Daily breaks, weekends, OPM federal-holiday closures and the documented
    Dukascopy Gold/Silver Good Friday closure are excluded. Other special
    closures are not assumed and remain visible as incomplete bars.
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
    holiday_closure = holiday_mask & (minute_of_day >= 13 * 60) & (minute_of_day < 18 * 60)
    good_fridays = {_good_friday(year) for year in range(local[0].year - 1, local[-1].year + 2)}
    good_friday_eves = {day - timedelta(days=1) for day in good_fridays}
    dates = pd.Index(local.date)
    good_friday_closure = dates.isin(good_fridays) | (dates.isin(good_friday_eves) & (minute_of_day >= 18 * 60))
    is_open = is_open & ~holiday_closure & ~good_friday_closure
    return pd.Series(is_open.astype("int8"), index=index)

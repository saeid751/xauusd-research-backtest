"""UTC XAU/USD session model with dated Dukascopy provider exceptions.

The documented live-product regular hours are applied from the first full
scheduled session after the 2011-04-08 launch date (2011-04-10 22:00 UTC):
Sunday 18:00 through Friday 17:00 America/New_York, with a weekday
17:00-18:00 maintenance break. Dukascopy also specifies a 13:00-17:00 New
York closure on US national holidays; this rule is used only outside exact
provider-calendar coverage. Dated provider breaks supersede the fallback.
Good Friday is not assumed closed without a dated provider entry.
The pre-launch historical session regime remains unverified.
"""
from __future__ import annotations

import json
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

NEW_YORK = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
CALENDAR_DIR = Path(__file__).resolve().parent / "data" / "calendar"
# Conservative first full scheduled session after Dukascopy's 2011-04-08 live launch date.
GOLD_LIVE_LAUNCH_UTC = pd.Timestamp("2011-04-10T22:00:00Z")


def _nth_weekday(year: int, month: int, weekday: int, occurrence: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (occurrence - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    last = date(year, 12, 31) if month == 12 else date(year, month + 1, 1) - timedelta(days=1)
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
    """Major US national/market holidays used by Dukascopy's XAU/USD holiday-hours rule.

    This intentionally excludes Columbus Day and Veterans Day. Observed dates
    are included for fixed-date holidays. Exact provider calendars supersede
    this fallback where their coverage is available.
    """
    actual = {
        date(year, 1, 1),
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _last_weekday(year, 5, 0),
        date(year, 7, 4),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4),
        date(year, 12, 25),
    }
    if year >= 2021:
        actual.add(date(year, 6, 19))
    result = set(actual)
    result.update(_observed(day) for day in actual)
    return result


def _load_provider_breaks():
    by_id = {}
    coverage = []
    for path in sorted(CALENDAR_DIR.glob("dukascopy_xauusd_breaks_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        scope = data.get("calendar_scope")
        start_text = data.get("query_window_start_utc")
        end_text = data.get("query_window_end_exclusive_utc")
        if scope != "single_closure" and start_text and end_text:
            start = pd.Timestamp(start_text).tz_convert("UTC")
            end = pd.Timestamp(end_text).tz_convert("UTC")
            if end <= start:
                raise ValueError(f"invalid provider calendar coverage in {path}")
            coverage.append((start, end))
        for entry in data.get("entries", []):
            start = pd.Timestamp(entry["start_utc"]).tz_convert("UTC")
            end = pd.Timestamp(entry["end_utc"]).tz_convert("UTC")
            if end <= start:
                raise ValueError(f"invalid provider break interval in {path}: {entry}")
            key = str(entry.get("id") or f"{start.isoformat()}|{end.isoformat()}")
            value = (start, end, str(entry.get("reason", "dukascopy_provider_break")))
            if key in by_id and by_id[key] != value:
                raise ValueError(f"conflicting provider break id {key}")
            by_id[key] = value
    ordered = tuple(sorted(by_id.values(), key=lambda x: (x[0], x[1], x[2])))
    return ordered, tuple(sorted(coverage, key=lambda x: x[0]))


DUKASCOPY_XAUUSD_BREAKS_2026, _PROVIDER_COVERAGE = _load_provider_breaks()

OVERRIDES_PATH = CALENDAR_DIR / "xauusd_documented_overrides.json"


def _load_documented_overrides(path: Path = OVERRIDES_PATH):
    """Narrow, per-window corrections with an exchange source.

    `close` adds one documented closure window. `truncate_provider_break`
    shortens exactly one provider break whose declared end contradicted the
    documented reopen. `boundary_print` preserves an exact raw M1 print for
    audit while keeping it outside the expected-open minute calendar.
    """
    if not path.is_file():
        return (), {}, ()
    data = json.loads(path.read_text(encoding="utf-8"))
    closes, truncations, boundary_prints = [], {}, set()
    for entry in data.get("entries", []):
        kind = entry.get("type")
        if kind == "close":
            start = pd.Timestamp(entry["start_utc"]).tz_convert("UTC")
            end = pd.Timestamp(entry["end_utc"]).tz_convert("UTC")
            if end <= start:
                raise ValueError(f"override {entry.get('id')}: close window is empty")
            closes.append((start, end, str(entry.get("id"))))
        elif kind == "truncate_provider_break":
            key = pd.Timestamp(entry["provider_break_start_utc"]).tz_convert("UTC")
            corrected = pd.Timestamp(entry["corrected_end_utc"]).tz_convert("UTC")
            if key in truncations:
                raise ValueError(f"override {entry.get('id')}: duplicate provider break key {key}")
            truncations[key] = corrected
        elif kind == "boundary_print":
            ts = pd.Timestamp(entry["timestamp_utc"])
            if ts.tzinfo is None:
                raise ValueError(f"override {entry.get('id')}: boundary print must be timezone-aware")
            ts = ts.tz_convert("UTC").floor("min")
            if ts in boundary_prints:
                raise ValueError(f"override {entry.get('id')}: duplicate boundary print {ts}")
            boundary_prints.add(ts)
        else:
            raise ValueError(f"override {entry.get('id')}: unknown type {kind!r}")
    return tuple(sorted(closes)), truncations, tuple(sorted(boundary_prints))


def _effective_breaks(breaks, truncations):
    if not truncations:
        return tuple(breaks)
    known = {start for start, _end, _reason in breaks}
    unknown = set(truncations) - known
    if unknown:
        raise ValueError(f"overrides reference unknown provider breaks: {sorted(unknown)}")
    out = []
    for start, end, reason in breaks:
        corrected = truncations.get(start)
        if corrected is not None:
            if not start < corrected < end:
                raise ValueError(f"override for {start} must shorten the break, not lengthen it")
            end = corrected
        out.append((start, end, reason))
    return tuple(out)


DOCUMENTED_CLOSURES, _BREAK_TRUNCATIONS, DOCUMENTED_BOUNDARY_PRINTS_UTC = _load_documented_overrides()
EFFECTIVE_BREAKS = _effective_breaks(DUKASCOPY_XAUUSD_BREAKS_2026, _BREAK_TRUNCATIONS)


def _provider_covers_day(day: date) -> bool:
    start = datetime.combine(day, time.min, NEW_YORK).astimezone(UTC)
    end = datetime.combine(day + timedelta(days=1), time.min, NEW_YORK).astimezone(UTC)
    return any(a < end and b > start for a, b in _PROVIDER_COVERAGE)


def is_provider_break_start_timestamp(value) -> bool:
    ts = pd.Timestamp(value)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    return any(ts == start for start, _end, _reason in DUKASCOPY_XAUUSD_BREAKS_2026)


def is_documented_boundary_print_minute(value) -> bool:
    """True for an exact raw M1 timestamp retained only as a boundary print."""
    ts = pd.Timestamp(value)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    return ts.floor("min") in DOCUMENTED_BOUNDARY_PRINTS_UTC


def is_provider_break_boundary_minute(value) -> bool:
    """True for a documented final partial minute or exact boundary print.

    Provider break starts are not always minute-aligned (for example
    19:29:59 UTC). An explicit boundary_print override also preserves a raw
    M1 candle stamped exactly at an early-close boundary, while the expected
    open-minute calendar excludes it from research bars.
    """
    ts = pd.Timestamp(value)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    if is_documented_boundary_print_minute(ts):
        return True
    minute_start = ts.floor("min")
    minute_end = minute_start + pd.Timedelta(minutes=1)
    return any(minute_start < start < minute_end
               for start, _end, _reason in DUKASCOPY_XAUUSD_BREAKS_2026)


def is_us_holiday_close_boundary(value) -> bool:
    """13:00 New York boundary of Dukascopy's US-national-holiday fallback.

    Only applies outside exact provider-calendar coverage. Within provider
    coverage, use the exact provider-break boundary rules instead.
    """
    ts = pd.Timestamp(value)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    local = ts.tz_convert(NEW_YORK)
    return (not _provider_covers_day(local.date())
            and local.date() in us_federal_holidays(local.year)
            and local.date().weekday() in (0, 1, 2, 3)
            and local.hour == 13 and local.minute == 0 and local.second == 0)


def _closure_windows(start: datetime, end: datetime):
    """Return weekly/daily closures, official holiday fallback and dated provider breaks.

    The US-national-holiday closure follows Dukascopy's published XAU/USD
    trading-hours footnote and is used only outside exact provider-calendar
    coverage. No generic Good-Friday closure is inferred.
    """
    launch = GOLD_LIVE_LAUNCH_UTC.to_pydatetime()
    local_start = start.astimezone(NEW_YORK).date() - timedelta(days=1)
    local_end = end.astimezone(NEW_YORK).date() + timedelta(days=1)
    holidays = set()
    for year in range(local_start.year - 1, local_end.year + 2):
        holidays.update(us_federal_holidays(year))
    day = local_start
    while day <= local_end:
        if not _provider_covers_day(day):
            if day in holidays and day.weekday() in (0, 1, 2, 3):
                close_start = datetime.combine(day, time(13, 0), NEW_YORK)
                close_end = datetime.combine(day, time(18, 0), NEW_YORK)
                if close_end > launch:
                    yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "us_holiday_proxy"
            elif day in holidays and day.weekday() == 4:
                close_start = datetime.combine(day, time(13, 0), NEW_YORK)
                close_end = datetime.combine(day + timedelta(days=2), time(18, 0), NEW_YORK)
                if close_end > launch:
                    yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "us_holiday_weekend_proxy"
        if day.weekday() in (0, 1, 2, 3):
            close_start = datetime.combine(day, time(17, 0), NEW_YORK)
            close_end = datetime.combine(day, time(18, 0), NEW_YORK)
            if close_end > launch:
                yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "daily_break"
        elif day.weekday() == 4:
            close_start = datetime.combine(day, time(17, 0), NEW_YORK)
            close_end = datetime.combine(day + timedelta(days=2), time(18, 0), NEW_YORK)
            if close_end > launch:
                yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "weekend"
        day += timedelta(days=1)
    for close_start, close_end, reason in DOCUMENTED_CLOSURES:
        close_start_dt, close_end_dt = close_start.to_pydatetime(), close_end.to_pydatetime()
        if close_end_dt > launch and close_start_dt < end and close_end_dt > start:
            yield max(close_start_dt, launch), close_end_dt, reason
    for break_start, break_end, reason in EFFECTIVE_BREAKS:
        if break_end.to_pydatetime() > launch and break_start < end and break_end > start:
            yield max(break_start.to_pydatetime(), launch), break_end.to_pydatetime(), reason


def last_expected_open_minute_mask(index: pd.DatetimeIndex, lookahead_days: int = 8) -> pd.Series:
    """Mark the last safely observed M1 row before each scheduled closure.

    If the final expected-open minute is missing, the immediately preceding
    observed minute is used only for an exact one-minute gap with a later
    observed session confirming that the input is not truncated. Longer gaps
    and immediate boundary prints are not inferred. The lookahead prevents
    the end of an arbitrary data chunk from being mistaken for a market close.
    """
    idx = pd.DatetimeIndex(index)
    if idx.tz is None:
        raise ValueError("M1 index must be timezone-aware")
    if len(idx) == 0:
        return pd.Series(False, index=idx, dtype=bool)
    idx = idx.tz_convert("UTC")
    if not idx.is_monotonic_increasing or idx.has_duplicates:
        raise ValueError("M1 index must be sorted and unique")
    expected_end = idx[-1] + pd.Timedelta(days=int(lookahead_days))
    expected = session_open_minute_series(idx[0], expected_end).astype(bool)
    last_open = expected & ~expected.shift(-1, fill_value=False)

    # Normally the final expected-open minute is present and can be marked
    # directly. If that exact final minute is absent, a one-minute source gap
    # immediately before a scheduled closure must not leave an open position
    # exposed across the whole closure/weekend. In that narrowly defined case,
    # flatten on the preceding observed minute, but only when a later observed
    # bar proves this is not merely the end of a truncated input chunk.
    mask = pd.Series(False, index=idx, dtype=bool)
    close_slots = last_open.index[last_open.to_numpy(dtype=bool)]
    for close_ts in close_slots:
        pos = idx.searchsorted(close_ts)
        if pos < len(idx) and idx[pos] == close_ts:
            mask.iloc[pos] = True
            continue

        previous = close_ts - pd.Timedelta(minutes=1)
        prev_pos = idx.searchsorted(previous)
        next_pos = idx.searchsorted(close_ts, side="right")
        if (
            prev_pos < len(idx)
            and idx[prev_pos] == previous
            and next_pos < len(idx)
            and idx[next_pos] > close_ts + pd.Timedelta(minutes=1)
        ):
            mask.iloc[prev_pos] = True

    return mask


def is_expected_regular_closure(start_utc: datetime, end_utc: datetime,
                                tolerance_minutes: int = 2) -> str | None:
    tolerance = timedelta(minutes=tolerance_minutes)
    # A gap may be covered by one closure window or by contiguous windows
    # (for example a weekend that runs into a documented holiday closure).
    expanded = sorted(
        (close_start - tolerance, close_end + tolerance, kind)
        for close_start, close_end, kind in _closure_windows(start_utc, end_utc)
        if close_end + tolerance > start_utc and close_start - tolerance < end_utc
    )
    cursor = start_utc
    kind_used = None
    for close_start, close_end, kind in expanded:
        if close_start > cursor:
            return None
        cursor = max(cursor, close_end)
        kind_used = kind
        if cursor >= end_utc:
            return kind_used
    return None


def is_documented_closed_minute(value) -> bool:
    """Whether this UTC M1 timestamp lies wholly inside a documented closure.

    This is used to preserve source prints that Dukascopy returned during a
    published break/holiday closure. Such rows remain in immutable raw bundles
    but are excluded from research bars. A minute that only overlaps a break
    boundary is handled separately by is_provider_break_boundary_minute().
    """
    ts = pd.Timestamp(value)
    ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    return is_expected_regular_closure(
        ts.to_pydatetime(), (ts + pd.Timedelta(minutes=1)).to_pydatetime(),
        tolerance_minutes=0,
    ) is not None


def gap_report(index: pd.DatetimeIndex, review_threshold_minutes: int = 10) -> dict:
    if len(index) < 2:
        return {"missing_runs": 0, "expected_closure_runs": 0, "unexpected_runs": 0,
                "unexpected_over_threshold": 0, "unexpected_minutes": 0,
                "review_threshold_minutes": review_threshold_minutes, "longest_unexpected": []}
    ordered = pd.DatetimeIndex(index).sort_values().unique()
    seconds = ordered.to_series().diff().dt.total_seconds()
    gaps = []
    for end, delta in seconds.dropna().items():
        if delta <= 60:
            continue
        start = end - pd.Timedelta(seconds=float(delta))
        missing_minutes = max(int(delta // 60) - 1, 1)
        kind = is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime())
        gaps.append({"from": start.isoformat(), "to": end.isoformat(),
                     "missing_minutes": missing_minutes, "classification": kind or "UNCLASSIFIED"})
    expected = [g for g in gaps if g["classification"] != "UNCLASSIFIED"]
    unexpected = [g for g in gaps if g["classification"] == "UNCLASSIFIED"]
    over = [g for g in unexpected if g["missing_minutes"] > review_threshold_minutes]
    longest = sorted(unexpected, key=lambda g: g["missing_minutes"], reverse=True)[:20]
    return {"missing_runs": len(gaps), "expected_closure_runs": len(expected),
            "unexpected_runs": len(unexpected), "unexpected_over_threshold": len(over),
            "unexpected_minutes": sum(g["missing_minutes"] for g in unexpected),
            "review_threshold_minutes": review_threshold_minutes, "longest_unexpected": longest}


def session_open_minute_series(start_utc: pd.Timestamp, end_utc: pd.Timestamp) -> pd.Series:
    """Modeled live-product session M1 slots over [start_utc, end_utc).

    The live-product weekly schedule and official US-national-holiday closure
    fallback apply from the first full session after the 2011-04-08 launch date.
    Exact provider-calendar breaks supersede the fallback where covered.
    Call session_model_known_mask() before treating pre-launch slots as verified.
    """
    start, end = pd.Timestamp(start_utc), pd.Timestamp(end_utc)
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("session calendar boundaries must be timezone-aware")
    start, end = start.tz_convert("UTC").floor("min"), end.tz_convert("UTC").ceil("min")
    if end <= start:
        return pd.Series(dtype="int8")
    index = pd.date_range(start, end, freq="1min", inclusive="left")
    local = index.tz_convert(NEW_YORK)
    weekday = local.dayofweek
    minute = local.hour * 60 + local.minute
    is_open = (((weekday <= 3) & ((minute < 17 * 60) | (minute >= 18 * 60)))
               | ((weekday == 4) & (minute < 17 * 60))
               | ((weekday == 6) & (minute >= 18 * 60)))
    holidays = set()
    for year in range(local[0].year - 1, local[-1].year + 2):
        holidays.update(us_federal_holidays(year))
    dates = pd.Index(local.date)
    holiday_mask = dates.isin(holidays)
    provider_coverage = pd.Series(False, index=index)
    for a, b in _PROVIDER_COVERAGE:
        provider_coverage |= (index >= a) & (index < b)
    holiday_proxy = (
        holiday_mask & (~provider_coverage.to_numpy())
        & (minute >= 13 * 60) & (minute < 18 * 60)
    )
    provider_break_mask = pd.Series(False, index=index)
    window_start = index[0]
    window_end = index[-1] + pd.Timedelta(minutes=1)
    minute_end = index + pd.Timedelta(minutes=1)
    for a, b, _reason in EFFECTIVE_BREAKS:
        if a >= window_end or b <= window_start:
            continue
        provider_break_mask |= (index < b) & (minute_end > a)
    for a, b, _reason in DOCUMENTED_CLOSURES:
        if a >= window_end or b <= window_start:
            continue
        provider_break_mask |= (index < b) & (minute_end > a)
    is_open &= ~holiday_proxy & ~provider_break_mask.to_numpy()
    return pd.Series(is_open.astype("int8"), index=index)


def session_model_known_mask(index: pd.DatetimeIndex) -> pd.Series:
    """Return whether the live-product session model is documented at each UTC timestamp."""
    idx = pd.DatetimeIndex(index)
    if idx.tz is None:
        raise ValueError("session-model index must be timezone-aware")
    utc_index = idx.tz_convert("UTC")
    return pd.Series(utc_index >= GOLD_LIVE_LAUNCH_UTC, index=utc_index, dtype=bool)


def regular_hours_open_minute_series(start_utc: pd.Timestamp, end_utc: pd.Timestamp) -> pd.Series:
    """Regular hours minus Dukascopy's official holiday fallback, but not provider breaks.

    Used to distinguish routine/official holiday closures from dated provider
    breaks, which still require matching provider evidence. The holiday fallback
    applies only outside exact provider-calendar coverage.
    """
    start, end = pd.Timestamp(start_utc), pd.Timestamp(end_utc)
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("regular-hours calendar boundaries must be timezone-aware")
    start, end = start.tz_convert("UTC").floor("min"), end.tz_convert("UTC").ceil("min")
    if end <= start:
        return pd.Series(dtype="int8")
    index = pd.date_range(start, end, freq="1min", inclusive="left")
    local = index.tz_convert(NEW_YORK)
    weekday = local.dayofweek
    minute = local.hour * 60 + local.minute
    is_open = (
        (((weekday <= 3) & ((minute < 17 * 60) | (minute >= 18 * 60)))
         | ((weekday == 4) & (minute < 17 * 60))
         | ((weekday == 6) & (minute >= 18 * 60)))
    )
    holidays = set()
    for year in range(local[0].year - 1, local[-1].year + 2):
        holidays.update(us_federal_holidays(year))
    dates = pd.Index(local.date)
    holiday_mask = dates.isin(holidays)
    provider_coverage = pd.Series(False, index=index)
    for a, b in _PROVIDER_COVERAGE:
        provider_coverage |= (index >= a) & (index < b)
    holiday_proxy = (
        holiday_mask & (~provider_coverage.to_numpy())
        & (minute >= 13 * 60) & (minute < 18 * 60)
    )
    is_open &= ~holiday_proxy
    return pd.Series(is_open.astype("int8"), index=index)

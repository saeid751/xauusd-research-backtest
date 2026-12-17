"""Causal XAUUSD context features inspired by TradingStats concepts.

These functions emit descriptive features only. They do not create trade entries,
orders, stops, targets, or profitability claims. Input is a UTC-indexed M1 OHLC
DataFrame from one explicitly selected price side (Bid or Ask).
"""
from __future__ import annotations

from typing import Literal

import numpy as np
import pandas as pd

OHLC = ("open", "high", "low", "close")


def _prepare(frame: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in OHLC if c not in frame.columns]
    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")
    out = frame.loc[:, OHLC].copy()
    if not isinstance(out.index, pd.DatetimeIndex):
        raise TypeError("DataFrame index must be a DatetimeIndex")
    if out.index.tz is None:
        raise ValueError("DatetimeIndex must be timezone-aware; UTC is required")
    out.index = out.index.tz_convert("UTC")
    if out.index.has_duplicates:
        raise ValueError("Duplicate timestamps are not allowed")
    if not out.index.is_monotonic_increasing:
        raise ValueError("Timestamps must be sorted ascending")
    out = out.apply(pd.to_numeric, errors="coerce")
    values = out.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("OHLC contains null or non-finite values")
    if (out[list(OHLC)] <= 0).any().any():
        raise ValueError("OHLC prices must be positive")
    if (out.high < out[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("Invalid OHLC: high below another price")
    if (out.low > out[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("Invalid OHLC: low above another price")
    return out


def _atr_prior(frame: pd.DataFrame, period: int) -> pd.Series:
    if period < 2:
        raise ValueError("ATR period must be >= 2")
    previous_close = frame.close.shift(1)
    tr = pd.concat(
        [frame.high - frame.low,
         (frame.high - previous_close).abs(),
         (frame.low - previous_close).abs()],
        axis=1,
    ).max(axis=1)
    # Only completed bars strictly before the current bar inform its ATR.
    return tr.shift(1).rolling(period, min_periods=period).mean()


def _local_parts(index: pd.DatetimeIndex, timezone: str):
    local = index.tz_convert(timezone)
    return local, pd.Index(local.strftime("%Y-%m-%d")), local.strftime("%H:%M")


def reversion_grader(
    frame: pd.DataFrame,
    *,
    timezone: str = "America/New_York",
    atr_period: int = 14,
    thresholds_atr: tuple[float, float, float] = (0.08, 0.15, 0.25),
    meaningful_extreme_atr: float = 0.15,
) -> pd.DataFrame:
    """Causal, simplified session-extreme context features (not TradingStats' private grade).

    The current implementation uses New York calendar dates as a provisional
    XAUUSD grouping. It reports excursion from the day's first open, pullback
    from running extremes, a 50%-of-excursion fade flag, and qualifying new
    extremes. It does not reproduce the site's full 18:00-16:00 futures session
    model or its proprietary multi-factor A+-F weights.
    """
    data = _prepare(frame)
    if tuple(sorted(thresholds_atr)) != thresholds_atr or any(x <= 0 for x in thresholds_atr):
        raise ValueError("thresholds_atr must be positive and ascending")
    if meaningful_extreme_atr <= 0:
        raise ValueError("meaningful_extreme_atr must be positive")
    atr = _atr_prior(data, atr_period)
    local, day, _ = _local_parts(data.index, timezone)
    group = pd.Series(day, index=data.index)
    running_high = data.high.groupby(group).cummax()
    running_low = data.low.groupby(group).cummin()
    day_open = data.open.groupby(group).transform("first")
    previous_running_high = running_high.groupby(group).shift(1)
    previous_running_low = running_low.groupby(group).shift(1)
    high_increment = (data.high - previous_running_high).clip(lower=0)
    low_increment = (previous_running_low - data.low).clip(lower=0)
    high_increment_atr = high_increment / atr
    low_increment_atr = low_increment / atr
    high_excursion = (running_high - day_open).clip(lower=0)
    low_excursion = (day_open - running_low).clip(lower=0)
    high_pullback = (running_high - data.close).clip(lower=0)
    low_pullback = (data.close - running_low).clip(lower=0)
    high_fade_fraction = high_pullback.div(high_excursion.replace(0, np.nan))
    low_fade_fraction = low_pullback.div(low_excursion.replace(0, np.nan))
    from_high = high_pullback / atr
    from_low = low_pullback / atr
    high_side = high_pullback <= low_pullback
    retrace = pd.Series(np.where(high_side, from_high, from_low), index=data.index)
    fade_fraction = pd.Series(np.where(high_side, high_fade_fraction, low_fade_fraction), index=data.index)
    grade = sum((retrace >= threshold).astype("int8") for threshold in thresholds_atr)
    minutes = pd.Series(local.hour * 60 + local.minute, index=data.index)
    return pd.DataFrame({
        "atr_prior": atr,
        "ny_day": day,
        "minutes_since_ny_midnight": minutes,
        "day_open": day_open,
        "running_day_high": running_high,
        "running_day_low": running_low,
        "high_excursion_atr": high_excursion / atr,
        "low_excursion_atr": low_excursion / atr,
        "new_high_increment_atr": high_increment_atr,
        "new_low_increment_atr": low_increment_atr,
        "qualified_new_high": high_increment_atr >= meaningful_extreme_atr,
        "qualified_new_low": low_increment_atr >= meaningful_extreme_atr,
        "retrace_from_running_high_atr": from_high,
        "retrace_from_running_low_atr": from_low,
        "retrace_from_relevant_extreme_atr": retrace,
        "retrace_fraction_of_open_to_extreme": fade_fraction,
        "high_fade_50pct_reached": high_fade_fraction >= 0.5,
        "low_fade_50pct_reached": low_fade_fraction >= 0.5,
        "reversion_grade": grade.astype("int8"),
        "reversion_threshold_1": thresholds_atr[0],
        "reversion_threshold_2": thresholds_atr[1],
        "reversion_threshold_3": thresholds_atr[2],
        "meaningful_extreme_threshold_atr": meaningful_extreme_atr,
    }, index=data.index)

def _range_context(
    data: pd.DataFrame,
    *,
    timezone: str,
    range_start: str,
    range_end: str,
    monitor_start: str,
    monitor_end: str,
    min_range_bars: int,
    prefix: str,
) -> pd.DataFrame:
    if not (range_start < range_end <= monitor_start < monitor_end):
        raise ValueError("Require range_start < range_end <= monitor_start < monitor_end")
    if min_range_bars < 1:
        raise ValueError("min_range_bars must be positive")
    atr = _atr_prior(data, 14)
    _, day, clock = _local_parts(data.index, timezone)
    clock = pd.Series(clock, index=data.index)
    day_s = pd.Series(day, index=data.index)
    in_range = (clock >= range_start) & (clock < range_end)
    monitor = (clock >= monitor_start) & (clock < monitor_end)
    out = pd.DataFrame(index=data.index)
    out[f"{prefix}_range_ready"] = False
    out[f"{prefix}_range_high"] = np.nan
    out[f"{prefix}_range_low"] = np.nan
    out[f"{prefix}_range_width_atr"] = np.nan
    out[f"{prefix}_breakout_up"] = False
    out[f"{prefix}_breakout_down"] = False
    out[f"{prefix}_reentry_after_up"] = False
    out[f"{prefix}_reentry_after_down"] = False
    out[f"{prefix}_distance_to_high_atr"] = np.nan
    out[f"{prefix}_distance_to_low_atr"] = np.nan
    out[f"{prefix}_range_bar_count"] = 0
    for key in pd.unique(day_s):
        positions = np.flatnonzero(day_s.to_numpy() == key)
        range_positions = positions[in_range.iloc[positions].to_numpy()]
        monitor_positions = positions[monitor.iloc[positions].to_numpy()]
        if len(range_positions) < min_range_bars or len(monitor_positions) == 0:
            continue
        # Range is frozen at the end of its window; no future bar enters it.
        rh = float(data.high.iloc[range_positions].max())
        rl = float(data.low.iloc[range_positions].min())
        for p in monitor_positions:
            current_atr = atr.iloc[p]
            out.iloc[out.index.get_loc(data.index[p]), out.columns.get_loc(f"{prefix}_range_ready")] = True
            out.iloc[out.index.get_loc(data.index[p]), out.columns.get_loc(f"{prefix}_range_high")] = rh
            out.iloc[out.index.get_loc(data.index[p]), out.columns.get_loc(f"{prefix}_range_low")] = rl
            out.iloc[out.index.get_loc(data.index[p]), out.columns.get_loc(f"{prefix}_range_bar_count")] = len(range_positions)
            if pd.notna(current_atr) and current_atr > 0:
                out.iloc[out.index.get_loc(data.index[p]), out.columns.get_loc(f"{prefix}_range_width_atr")] = (rh - rl) / current_atr
                out.iloc[out.index.get_loc(data.index[p]), out.columns.get_loc(f"{prefix}_distance_to_high_atr")] = (data.close.iloc[p] - rh) / current_atr
                out.iloc[out.index.get_loc(data.index[p]), out.columns.get_loc(f"{prefix}_distance_to_low_atr")] = (data.close.iloc[p] - rl) / current_atr
        # First close-confirmed break and later close back inside the frozen range.
        up_seen = False
        down_seen = False
        for p in monitor_positions:
            close = float(data.close.iloc[p])
            up = close > rh
            down = close < rl
            if up and not up_seen:
                out.at[data.index[p], f"{prefix}_breakout_up"] = True
                up_seen = True
            elif down and not down_seen:
                out.at[data.index[p], f"{prefix}_breakout_down"] = True
                down_seen = True
            if up_seen and rl <= close <= rh:
                out.at[data.index[p], f"{prefix}_reentry_after_up"] = True
            if down_seen and rl <= close <= rh:
                out.at[data.index[p], f"{prefix}_reentry_after_down"] = True
    return out


def initial_balance(
    frame: pd.DataFrame,
    *,
    timezone: str = "America/New_York",
    start: str = "09:30",
    duration_minutes: int = 60,
    monitor_minutes: int = 180,
    min_range_bars: int = 45,
) -> pd.DataFrame:
    """First-hour NY range context. Defaults are a research hypothesis for XAUUSD."""
    data = _prepare(frame)
    if duration_minutes < 1:
        raise ValueError("duration_minutes must be positive")
    start_ts = pd.Timestamp(start)
    end = (start_ts + pd.Timedelta(minutes=duration_minutes)).strftime("%H:%M")
    monitor_start = end
    if monitor_minutes < 1:
        raise ValueError("monitor_minutes must be positive")
    end_minutes = start_ts.hour * 60 + start_ts.minute + duration_minutes + monitor_minutes
    if end_minutes >= 24 * 60:
        raise ValueError("Initial Balance monitoring window must end before local midnight")
    monitor_end = (start_ts + pd.Timedelta(minutes=duration_minutes + monitor_minutes)).strftime("%H:%M")
    if monitor_end <= monitor_start:
        raise ValueError("Monitoring window must be positive and fit within the same local day")
    return _range_context(
        data, timezone=timezone, range_start=start, range_end=end,
        monitor_start=monitor_start, monitor_end=monitor_end,
        min_range_bars=min_range_bars, prefix="ib",
    )


def london_breakout(
    frame: pd.DataFrame,
    *,
    timezone: str = "America/New_York",
    pre_london_start: str = "20:00",
    pre_london_end: str = "02:00",
    monitor_end: str = "08:00",
    min_range_bars: int = 240,
) -> pd.DataFrame:
    """First close-confirmed break of the 20:00-02:00 ET pre-London range.

    The overnight range is assigned to the following ET calendar date. It is
    frozen at 02:00 ET; break/re-entry context is observed from 02:00 to 08:00.
    This mirrors the TradingStats pre-London-range concept, not a trade signal.
    """
    data = _prepare(frame)
    if not (pre_london_end < monitor_end and pre_london_start > pre_london_end):
        raise ValueError("Expected an overnight range such as 20:00-02:00 and monitor end after 02:00")
    if min_range_bars < 1:
        raise ValueError("min_range_bars must be positive")
    atr = _atr_prior(data, 14)
    local = data.index.tz_convert(timezone)
    clock = pd.Series(local.strftime("%H:%M"), index=data.index)
    local_day = pd.Series(local.strftime("%Y-%m-%d"), index=data.index)
    next_day = (pd.to_datetime(local_day) + pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")
    # Bars from 20:00 onward belong to the following day's pre-London range.
    session_day = local_day.where(clock < pre_london_start, next_day)
    in_range = (clock >= pre_london_start) | (clock < pre_london_end)
    monitor = (clock >= pre_london_end) & (clock < monitor_end)
    out = pd.DataFrame(index=data.index)
    out["london_range_ready"] = False
    out["london_range_high"] = np.nan
    out["london_range_low"] = np.nan
    out["london_range_width_atr"] = np.nan
    out["london_breakout_up"] = False
    out["london_breakout_down"] = False
    out["london_reentry_after_up"] = False
    out["london_reentry_after_down"] = False
    out["london_distance_to_high_atr"] = np.nan
    out["london_distance_to_low_atr"] = np.nan
    out["london_range_bar_count"] = 0
    for key in pd.unique(session_day):
        positions = np.flatnonzero(session_day.to_numpy() == key)
        range_positions = positions[in_range.iloc[positions].to_numpy()]
        monitor_positions = positions[monitor.iloc[positions].to_numpy()]
        if len(range_positions) < min_range_bars or len(monitor_positions) == 0:
            continue
        rh = float(data.high.iloc[range_positions].max())
        rl = float(data.low.iloc[range_positions].min())
        for p in monitor_positions:
            current_atr = atr.iloc[p]
            out.iloc[p, out.columns.get_loc("london_range_ready")] = True
            out.iloc[p, out.columns.get_loc("london_range_high")] = rh
            out.iloc[p, out.columns.get_loc("london_range_low")] = rl
            out.iloc[p, out.columns.get_loc("london_range_bar_count")] = len(range_positions)
            if pd.notna(current_atr) and current_atr > 0:
                out.iloc[p, out.columns.get_loc("london_range_width_atr")] = (rh - rl) / current_atr
                out.iloc[p, out.columns.get_loc("london_distance_to_high_atr")] = (data.close.iloc[p] - rh) / current_atr
                out.iloc[p, out.columns.get_loc("london_distance_to_low_atr")] = (data.close.iloc[p] - rl) / current_atr
        up_seen = False
        down_seen = False
        for p in monitor_positions:
            close = float(data.close.iloc[p])
            if close > rh and not up_seen:
                out.at[data.index[p], "london_breakout_up"] = True
                up_seen = True
            elif close < rl and not down_seen:
                out.at[data.index[p], "london_breakout_down"] = True
                down_seen = True
            if up_seen and rl <= close <= rh:
                out.at[data.index[p], "london_reentry_after_up"] = True
            if down_seen and rl <= close <= rh:
                out.at[data.index[p], "london_reentry_after_down"] = True
    return out

def build_context_features(
    frame: pd.DataFrame,
    *,
    price_side: Literal["bid", "ask"],
    atr_period: int = 14,
) -> pd.DataFrame:
    """Combine modules. Caller must pass a single price-side OHLC frame."""
    if price_side not in ("bid", "ask"):
        raise ValueError("price_side must explicitly be 'bid' or 'ask'")
    data = _prepare(frame)
    rev = reversion_grader(data, atr_period=atr_period)
    ib = initial_balance(data)
    london = london_breakout(data)
    result = pd.concat([rev, ib, london], axis=1)
    result.insert(0, "price_side", price_side)
    result.insert(1, "feature_role", "context_only_not_entry_signal")
    return result

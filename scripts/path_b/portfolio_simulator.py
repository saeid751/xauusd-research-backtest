#!/usr/bin/env python3
"""Account-wide, causal single-BID portfolio simulator for Path B.

This is a research proxy, not executable broker PnL: ASK, spread, slippage and
commission are not reconstructed. All candidate signals passed to one call
compete for one account-level position and share daily limits.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

NY = ZoneInfo("America/New_York")
TF_SECONDS = {"M1": 60, "M5": 300, "M15": 900, "M30": 1800}


@dataclass(frozen=True)
class PortfolioConfig:
    buffer_atr: float = 0.25
    tp_r: float = 2.0
    max_hold_m1_bars: int = 240
    max_trades_per_ny_day: int = 2
    daily_stop_r: float = -2.0
    entry_delay_seconds: int = 180
    close_hour_ny: int = 16
    min_stop_atr: float = 0.5
    max_stop_atr: float = 2.0


def _validate_bars(m1: pd.DataFrame) -> pd.DataFrame:
    required = {"timestamp", "open", "high", "low", "close"}
    missing = required - set(m1.columns)
    if missing:
        raise ValueError(f"Missing M1 columns: {sorted(missing)}")
    d = m1.loc[:, ["timestamp", "open", "high", "low", "close"]].copy()
    d["timestamp"] = pd.to_datetime(d["timestamp"], utc=True, errors="coerce")
    for col in ("open", "high", "low", "close"):
        d[col] = pd.to_numeric(d[col], errors="coerce")
    if d.isna().any().any():
        raise ValueError("M1 contains null or invalid timestamp/OHLC values")
    d = d.sort_values("timestamp", kind="stable").reset_index(drop=True)
    if d.timestamp.duplicated().any():
        raise ValueError("M1 timestamps must be unique")
    if not ((d.high >= d[["open", "close", "low"]].max(axis=1)) &
            (d.low <= d[["open", "close", "high"]].min(axis=1))).all():
        raise ValueError("Invalid OHLC envelope")
    return d


def simulate_portfolio(events: pd.DataFrame, m1: pd.DataFrame,
                       config: PortfolioConfig = PortfolioConfig()):
    """Simulate all supplied signals as one account; return (trades, skips).

    Event contract: breakout_time (UTC-compatible), timeframe, direction
    LONG/SHORT, pivot_prices (semicolon-separated numeric prices), atr.
    Signals are sorted by the first eligible M1 entry timestamp. An event that
    arrives while the account is occupied is skipped, never queued/re-entered.
    """
    required = {"breakout_time", "timeframe", "direction", "pivot_prices", "atr"}
    missing = required - set(events.columns)
    if missing:
        raise ValueError(f"Missing event columns: {sorted(missing)}")
    if config.buffer_atr < 0 or config.tp_r <= 0 or config.max_hold_m1_bars < 1:
        raise ValueError("Invalid portfolio configuration")
    if config.max_trades_per_ny_day < 1 or config.daily_stop_r >= 0:
        raise ValueError("Daily trade cap must be positive and daily stop must be negative")
    if config.min_stop_atr <= 0 or config.max_stop_atr < config.min_stop_atr:
        raise ValueError("Stop ATR bounds must be positive and max must be >= min")

    bars = _validate_bars(m1)
    if bars.empty:
        return [], [{"event": "ALL", "reason": "NO_M1_BARS"}]
    ts = bars.timestamp
    ts_values = ts.to_numpy(dtype="datetime64[ns]")
    op, hi, lo, cl = (bars[c].to_numpy(float) for c in ("open", "high", "low", "close"))

    work = events.copy()
    work["breakout_time"] = pd.to_datetime(work.breakout_time, utc=True, errors="coerce")
    work = work.dropna(subset=["breakout_time"]).copy()
    work["_duration"] = work.timeframe.map(TF_SECONDS)
    work = work[work._duration.notna()].copy()
    work["_trigger_close"] = work.breakout_time + pd.to_timedelta(work._duration, unit="s")
    work["_entry_i"] = np.searchsorted(ts_values, work["_trigger_close"].to_numpy(dtype="datetime64[ns]"), side="left")
    work = work.sort_values(["_entry_i", "breakout_time"], kind="stable")

    trades, skips = [], []
    last_exit_i = -1
    day_trade_count: dict[object, int] = {}
    day_realized_r: dict[object, float] = {}

    for event_no, ev in work.iterrows():
        entry_i = int(ev._entry_i)
        label = str(ev.get("candidate_id", event_no))
        if entry_i >= len(bars):
            skips.append({"event": label, "reason": "NO_ENTRY_BAR"}); continue
        delay = (ts.iloc[entry_i] - ev._trigger_close).total_seconds()
        if delay < 0 or delay > config.entry_delay_seconds:
            skips.append({"event": label, "reason": "ENTRY_DELAY_OR_CLOSED_MARKET"}); continue
        if entry_i <= last_exit_i:
            skips.append({"event": label, "reason": "ACCOUNT_POSITION_OCCUPIED"}); continue

        entry_time = ts.iloc[entry_i]
        local_entry_time = entry_time.tz_convert(NY)
        if local_entry_time.hour >= config.close_hour_ny:
            skips.append({"event": label, "reason": "ENTRY_AT_OR_AFTER_NY_CUTOFF"}); continue
        ny_day = local_entry_time.date()
        if day_realized_r.get(ny_day, 0.0) <= config.daily_stop_r:
            skips.append({"event": label, "reason": "NY_DAILY_LOSS_LIMIT"}); continue
        if day_trade_count.get(ny_day, 0) >= config.max_trades_per_ny_day:
            skips.append({"event": label, "reason": "NY_DAILY_TRADE_CAP"}); continue

        try:
            pivots = np.asarray([float(x) for x in str(ev.pivot_prices).split(";")], dtype=float)
        except (TypeError, ValueError):
            skips.append({"event": label, "reason": "INVALID_PIVOTS"}); continue
        atr = float(ev.atr)
        if not len(pivots) or not np.isfinite(pivots).all() or not np.isfinite(atr) or atr <= 0:
            skips.append({"event": label, "reason": "INVALID_PIVOTS_OR_ATR"}); continue

        side = 1 if ev.direction == "LONG" else -1 if ev.direction == "SHORT" else 0
        if not side:
            skips.append({"event": label, "reason": "INVALID_DIRECTION"}); continue
        entry = float(op[entry_i])
        stop = (float(pivots.min()) - config.buffer_atr * atr if side > 0
                else float(pivots.max()) + config.buffer_atr * atr)
        risk = side * (entry - stop)
        if not np.isfinite(risk) or risk <= 0:
            skips.append({"event": label, "reason": "STRUCTURAL_STOP_WRONG_SIDE"}); continue
        risk_atr = risk / atr
        if risk_atr < config.min_stop_atr:
            skips.append({"event": label, "reason": "STOP_DISTANCE_BELOW_MIN_ATR"}); continue
        if risk_atr > config.max_stop_atr:
            skips.append({"event": label, "reason": "STOP_DISTANCE_ABOVE_MAX_ATR"}); continue
        target = entry + side * config.tp_r * risk

        exit_i = None
        exit_price = None
        exit_reason = None
        end = min(len(bars), entry_i + config.max_hold_m1_bars)
        for j in range(entry_i, end):
            local = ts.iloc[j].tz_convert(NY)
            if j > entry_i and (ts.iloc[j] - ts.iloc[j - 1]).total_seconds() > config.entry_delay_seconds:
                exit_i, exit_price, exit_reason = j - 1, float(cl[j - 1]), "DATA_GAP_EXIT"
                break
            if local.hour >= config.close_hour_ny:
                exit_i, exit_price, exit_reason = j, float(op[j]), "NY_1600_TIME_EXIT"
                break

            stop_hit = lo[j] <= stop if side > 0 else hi[j] >= stop
            target_hit = hi[j] >= target if side > 0 else lo[j] <= target
            # Stop-first resolves ambiguous same-bar stop/target touches.
            if stop_hit:
                exit_i = j
                exit_price = float(min(op[j], stop) if side > 0 else max(op[j], stop))
                exit_reason = "STOP_GAP" if (op[j] < stop if side > 0 else op[j] > stop) else "STOP"
                break
            if target_hit:
                exit_i = j
                exit_price = float(max(op[j], target) if side > 0 else min(op[j], target))
                exit_reason = "TARGET"
                break

        if exit_i is None:
            exit_i = end - 1
            if exit_i < entry_i:
                skips.append({"event": label, "reason": "EMPTY_HOLD_WINDOW"}); continue
            exit_price, exit_reason = float(cl[exit_i]), "MAX_HOLD_EXIT"

        realized_r = side * (exit_price - entry) / risk
        day_trade_count[ny_day] = day_trade_count.get(ny_day, 0) + 1
        day_realized_r[ny_day] = day_realized_r.get(ny_day, 0.0) + realized_r
        last_exit_i = exit_i
        trades.append({
            "candidate_id": label, "entry_time": str(entry_time),
            "exit_time": str(ts.iloc[exit_i]), "ny_entry_date": str(ny_day),
            "direction": ev.direction, "entry": entry, "initial_stop": stop,
            "target": target, "exit": exit_price, "risk_price": risk,
            "R": float(realized_r), "exit_reason": exit_reason,
            "bars_held": int(exit_i - entry_i + 1),
            "account_position_lock": True,
        })
    return trades, skips

"""G4 execution simulator v3: conservative two-sided quote execution.

This is a research component, not a portfolio backtester. It resolves opening
barrier gaps before intrabar ambiguity, validates quote-side consistency, and
uses executable Bid for long exits / Ask for short exits.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Any, Iterable, Mapping, Optional


@dataclass(frozen=True)
class Signal:
    event_key: str
    confirmation_bar: int
    side: str
    stop: float
    target: float
    expiry_bar: int


def _price(bar: Mapping[str, Any], key: str) -> float:
    try:
        x = float(bar[key])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"bar missing numeric {key}") from exc
    if not isfinite(x):
        raise ValueError(f"{key} must be finite")
    return x


def _validate_bar(bar: Mapping[str, Any], i: int) -> None:
    sides = {}
    for p in ("bid", "ask"):
        o, h, lo, c = (_price(bar, f"{p}_{x}") for x in ("open", "high", "low", "close"))
        if lo > min(o, c) or h < max(o, c) or lo > h:
            raise ValueError(f"invalid {p.upper()} OHLC geometry at bar {i}")
        sides[p] = (o, h, lo, c)
    for j, field in enumerate(("open", "high", "low", "close")):
        if sides["ask"][j] < sides["bid"][j]:
            raise ValueError(f"crossed quote: ASK {field} < BID {field} at bar {i}")


def simulate_trade(
    bars: Iterable[Mapping[str, Any]],
    sig: Signal,
    *,
    tick_size: float = 0.01,
    entry_slippage_ticks: int = 0,
    stop_slippage_ticks: int = 0,
    time_exit_slippage_ticks: int = 0,
    conservative_intrabar: bool = True,
) -> Optional[dict[str, Any]]:
    bars = list(bars)
    if sig.side not in ("long", "short"):
        raise ValueError("side must be long or short")
    if not sig.event_key:
        raise ValueError("event_key must be non-empty")
    for name, value in (("confirmation_bar", sig.confirmation_bar), ("expiry_bar", sig.expiry_bar)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")
    if not isfinite(float(sig.stop)) or not isfinite(float(sig.target)):
        raise ValueError("stop and target must be finite")
    if not isfinite(float(tick_size)) or tick_size <= 0:
        raise ValueError("tick_size must be finite and positive")
    for name, value in (
        ("entry_slippage_ticks", entry_slippage_ticks),
        ("stop_slippage_ticks", stop_slippage_ticks),
        ("time_exit_slippage_ticks", time_exit_slippage_ticks),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")
    is_long = sig.side == "long"
    if (is_long and sig.stop >= sig.target) or (not is_long and sig.target >= sig.stop):
        raise ValueError("stop and target are not ordered correctly")

    start = sig.confirmation_bar + 1
    end = min(sig.expiry_bar, len(bars) - 1)
    if start > end:
        return None
    for i in range(start, end + 1):
        _validate_bar(bars[i], i)

    direction = 1.0 if is_long else -1.0
    exit_side = "bid" if is_long else "ask"
    entry_side = "ask" if is_long else "bid"
    first = bars[start]
    entry = _price(first, f"{entry_side}_open") + direction * entry_slippage_ticks * tick_size
    stop_slip = stop_slippage_ticks * tick_size
    time_slip = time_exit_slippage_ticks * tick_size
    risk = abs(entry - sig.stop)
    if risk <= 0:
        raise ValueError("entry and stop must differ")

    def pack(exit_price: float, reason: str, i: int, slip: float = 0.0) -> dict[str, Any]:
        pnl = exit_price - entry if is_long else entry - exit_price
        return {
            "event_key": sig.event_key, "side": sig.side,
            "entry_bar": start, "exit_bar": i, "entry": entry, "exit": exit_price,
            "reason": reason, "bars_held": i - start + 1, "pnl_points": pnl,
            "pnl_r": pnl / risk, "risk_points": risk,
            "entry_slippage_points": entry_slippage_ticks * tick_size,
            "exit_slippage_points": slip, "entry_quote_side": entry_side,
            "exit_quote_side": exit_side,
        }

    # Opening executable quote establishes event order before intrabar movement.
    for i in range(start, end + 1):
        bar = bars[i]
        op = _price(bar, f"{exit_side}_open")
        hi = _price(bar, f"{exit_side}_high")
        lo = _price(bar, f"{exit_side}_low")

        if is_long:
            if op <= sig.stop:
                return pack(op - stop_slip, "stop_gap_open", i, stop_slip)
            if op >= sig.target:
                return pack(op, "target_gap_open", i)
            hit_stop, hit_target = lo <= sig.stop, hi >= sig.target
        else:
            if op >= sig.stop:
                return pack(op + stop_slip, "stop_gap_open", i, stop_slip)
            if op <= sig.target:
                return pack(op, "target_gap_open", i)
            hit_stop, hit_target = hi >= sig.stop, lo <= sig.target

        if hit_stop and hit_target:
            if conservative_intrabar:
                fill = sig.stop - direction * stop_slip
                return pack(fill, "stop_both_touched", i, stop_slip)
            return pack(sig.target, "target_both_touched", i)
        if hit_stop:
            fill = sig.stop - direction * stop_slip
            return pack(fill, "stop", i, stop_slip)
        if hit_target:
            return pack(sig.target, "target", i)

    close = _price(bars[end], f"{exit_side}_close")
    fill = close - direction * time_slip
    return pack(fill, "time", end, time_slip)

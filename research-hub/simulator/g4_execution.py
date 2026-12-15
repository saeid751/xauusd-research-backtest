"""Conservative single-trade OHLC execution simulator for two-sided quotes.

Contract:
- A signal confirmed at bar t may enter only at bar t+1 open.
- Long entry executes at Ask; long exits execute at Bid.
- Short entry executes at Bid; short exits execute at Ask.
- Stop/target levels are expressed on the executable exit quote side.
- Stop-market gaps fill at the first available executable open, not the stale stop.
- Target limit gaps receive price improvement at the executable open.
- If both stop and target are touched intrabar, the selected policy resolves it;
  the default is conservative (stop first). A stop-only touch always stops.
- Spread is already represented by Bid/Ask; do not subtract it a second time.

This is a deterministic single-trade simulator, not a portfolio backtester.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Mapping, Optional, Any


@dataclass(frozen=True)
class Signal:
    event_key: str
    confirmation_bar: int
    side: str  # "long" | "short"
    stop: float
    target: float
    expiry_bar: int  # inclusive final bar on which an exit may occur


def _finite_price(bar: Mapping[str, Any], key: str) -> float:
    try:
        value = float(bar[key])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"bar missing numeric {key}") from exc
    if not isfinite(value):
        raise ValueError(f"bar {key} must be finite")
    return value


def _validate_bar(bar: Mapping[str, Any], pos: int) -> None:
    for prefix in ("bid", "ask"):
        o = _finite_price(bar, f"{prefix}_open")
        h = _finite_price(bar, f"{prefix}_high")
        lo = _finite_price(bar, f"{prefix}_low")
        c = _finite_price(bar, f"{prefix}_close")
        if lo > min(o, c) or h < max(o, c) or lo > h:
            raise ValueError(f"invalid {prefix.upper()} OHLC geometry at bar {pos}")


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
    """Simulate one signal; returns None when no eligible entry bar exists.

    Slippage is adverse and applied to market entry, stop-market and time exits.
    Target exits are limit fills and receive no adverse slippage; opening gaps
    through a target receive price improvement. Commission/swap are not modeled.
    """
    bars = list(bars)
    if sig.side not in ("long", "short"):
        raise ValueError("side must be 'long' or 'short'")
    if not sig.event_key:
        raise ValueError("event_key must be non-empty")
    if isinstance(sig.confirmation_bar, bool) or not isinstance(sig.confirmation_bar, int) or sig.confirmation_bar < 0:
        raise ValueError("confirmation_bar must be a non-negative integer")
    if isinstance(sig.expiry_bar, bool) or not isinstance(sig.expiry_bar, int) or sig.expiry_bar < 0:
        raise ValueError("expiry_bar must be a non-negative integer")
    if not isfinite(float(sig.stop)) or not isfinite(float(sig.target)):
        raise ValueError("stop and target must be finite")
    if not isfinite(float(tick_size)) or tick_size <= 0:
        raise ValueError("tick_size must be finite and > 0")
    for name, value in (("entry_slippage_ticks", entry_slippage_ticks),
                        ("stop_slippage_ticks", stop_slippage_ticks),
                        ("time_exit_slippage_ticks", time_exit_slippage_ticks)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")

    # The signal must define correctly ordered barriers. The next-bar open may
    # gap through either barrier; that is handled as an immediate executable fill.
    if (sig.side == "long" and not sig.stop < sig.target) or (
        sig.side == "short" and not sig.target < sig.stop
    ):
        raise ValueError("stop and target are not ordered correctly for side")

    start = sig.confirmation_bar + 1  # explicit next-bar convention
    end = min(sig.expiry_bar, len(bars) - 1)
    if start > end:
        return None
    for pos in range(start, end + 1):
        _validate_bar(bars[pos], pos)

    first = bars[start]
    is_long = sig.side == "long"
    entry_raw = _finite_price(first, "ask_open" if is_long else "bid_open")
    direction = 1.0 if is_long else -1.0
    entry = entry_raw + direction * entry_slippage_ticks * tick_size

    exit_quote_prefix = "bid" if is_long else "ask"
    stop_slip = stop_slippage_ticks * tick_size
    time_slip = time_exit_slippage_ticks * tick_size

    def result(exit_price: float, reason: str, exit_bar: int, slip: float = 0.0):
        pnl = (exit_price - entry) if is_long else (entry - exit_price)
        return {
            "event_key": sig.event_key,
            "side": sig.side,
            "entry_bar": start,
            "exit_bar": exit_bar,
            "entry": entry,
            "exit": exit_price,
            "reason": reason,
            "bars_held": exit_bar - start + 1,
            "pnl_points": pnl,
            "entry_slippage_points": entry_slippage_ticks * tick_size,
            "exit_slippage_points": slip,
            "exit_quote_side": "bid" if is_long else "ask",
        }

    # Entry-bar gap-through-stop: entry and exit are both modeled at bar open.
    first_exit_open = _finite_price(first, f"{exit_quote_prefix}_open")
    if (is_long and first_exit_open <= sig.stop) or (not is_long and first_exit_open >= sig.stop):
        fill = first_exit_open - direction * stop_slip
        return result(fill, "stop_gap_at_entry", start, stop_slip)

    for i in range(start, end + 1):
        bar = bars[i]
        op = _finite_price(bar, f"{exit_quote_prefix}_open")
        hi = _finite_price(bar, f"{exit_quote_prefix}_high")
        lo = _finite_price(bar, f"{exit_quote_prefix}_low")

        if is_long:
            hit_stop = lo <= sig.stop
            hit_target = hi >= sig.target
            stop_base = min(op, sig.stop)
            target_base = max(op, sig.target)
        else:
            hit_stop = hi >= sig.stop
            hit_target = lo <= sig.target
            stop_base = max(op, sig.stop)
            target_base = min(op, sig.target)

        if hit_stop and hit_target:
            if conservative_intrabar:
                fill = stop_base - direction * stop_slip
                return result(fill, "stop_both_touched", i, stop_slip)
            return result(target_base, "target_both_touched", i)
        if hit_stop:
            fill = stop_base - direction * stop_slip
            return result(fill, "stop", i, stop_slip)
        if hit_target:
            return result(target_base, "target", i)

    last = bars[end]
    raw_close = _finite_price(last, f"{exit_quote_prefix}_close")
    fill = raw_close - direction * time_slip
    return result(fill, "time", end, time_slip)

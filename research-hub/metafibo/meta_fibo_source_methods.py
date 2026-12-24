"""Causal research port of the public MetaFibo zone/target routines.

This is a source-faithful detector port, not a claim about hidden server logic.
Inputs are completed OHLC bars with timestamp and numeric OHLC fields.
"""
from __future__ import annotations

from math import isfinite
from typing import Mapping, Optional, Sequence


def _v(bar: Mapping, key: str) -> float:
    try:
        x = float(bar[key])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"missing numeric {key}") from exc
    if not isfinite(x):
        raise ValueError(f"{key} must be finite")
    return x


def _validate(bars: Sequence[Mapping]) -> None:
    for i, b in enumerate(bars):
        o, h, l, c = (_v(b, k) for k in ("open", "high", "low", "close"))
        if l > min(o, c) or h < max(o, c) or l > h:
            raise ValueError(f"invalid OHLC geometry at {i}")


def mf_pivot(bars: Sequence[Mapping], strength: int, index: int, field: str) -> bool:
    """Confirmed symmetric pivot; requires strength bars on both sides."""
    if field not in ("high", "low"):
        raise ValueError("field must be high or low")
    if strength < 1 or index < strength or index >= len(bars) - strength:
        return False
    value = _v(bars[index], field)
    for j in range(index - strength, index + strength + 1):
        if j == index:
            continue
        other = _v(bars[j], field)
        if field == "low" and other < value:
            return False
        if field == "high" and other > value:
            return False
    return True


def mf_zone(bars: Sequence[Mapping]) -> Optional[dict]:
    """Port of the visible mfbZone rule. Requires 112 completed source bars."""
    _validate(bars)
    if len(bars) < 112:
        return None
    recent_n = 12
    history = list(bars[:-recent_n])
    n = len(history)
    if n < 100:
        return None

    atr = sum(_v(x, "high") - _v(x, "low") for x in bars[-30:]) / 30.0
    if atr <= 0:
        return None

    def low_last(count: int) -> float:
        sample = history[-count:]
        return min(_v(x, "low") for x in sample)

    def pivot_low(strength: int) -> float:
        for i in range(n - 1 - strength, strength - 1, -1):
            if mf_pivot(history, strength, i, "low"):
                return _v(history[i], "low")
        return low_last(40)

    bi = n - 100
    best_body = _v(history[bi], "close") - _v(history[bi], "open")
    for i in range(n - 100, n):
        body = _v(history[i], "close") - _v(history[i], "open")
        if body > best_body:
            best_body, bi = body, i

    hi = max(_v(x, "high") for x in history[-150:])
    lo = min(_v(x, "low") for x in history[-150:])
    votes = sorted([
        pivot_low(3), pivot_low(8), low_last(30), low_last(80),
        low_last(200),
        min(_v(x, "low") for x in history[max(0, bi - 3):bi + 1]),
        hi - 0.786 * (hi - lo),
    ])

    px = _v(bars[-1], "close")
    best = None
    for base in votes:
        cluster = [v for v in votes if base <= v <= base + atr]
        if len(cluster) < 3:
            continue
        mn, mx = cluster[0], cluster[-1]
        if px < mn - 0.5 * atr:
            continue
        if best is None or len(cluster) > best["count"] or (
            len(cluster) == best["count"] and mx > best["max"]
        ):
            best = {"count": len(cluster), "min": mn, "max": mx}

    if best is None:
        return None

    top = best["max"] + 0.1 * atr
    bottom = best["min"] - 0.35 * atr
    recent = list(bars[-recent_n:])
    swept = False
    buy = None
    for i in range(len(recent) - 1):
        if _v(recent[i], "low") < best["min"]:
            swept = True
        if swept and _v(recent[i], "close") > top:
            buy = recent[i]
            break
    if buy is not None and _v(bars[-2], "close") < bottom:
        buy = None

    return {
        "top": top, "bottom": bottom, "buy_bar": buy,
        "buy_timestamp": buy.get("timestamp") if buy else None,
        "entry_reference": _v(buy, "close") if buy else top,
        "cluster_min": best["min"], "cluster_max": best["max"],
        "cluster_votes": best["count"], "atr_range_mean_30": atr,
        "range_high_150": hi, "range_low_150": lo,
        "asof_timestamp": bars[-1].get("timestamp"),
        "zone_start_timestamp": bars[max(0, len(bars) - 60)].get("timestamp"),
    }


def mf_target(daily_bars: Sequence[Mapping], entry: float) -> Optional[float]:
    """Port of visible mfbTP; only pivots confirmed by later bars are eligible."""
    _validate(daily_bars)
    n = len(daily_bars)
    if n < 21 or not isfinite(float(entry)):
        return None
    li = max(0, n - 60)
    for i in range(li, n):
        if _v(daily_bars[i], "low") < _v(daily_bars[li], "low"):
            li = i
    low = _v(daily_bars[li], "low")
    seen = float(entry)
    for i in range(li + 1, n):
        seen = max(seen, _v(daily_bars[i], "high"))
    top = 0.0
    for i in range(li - 1, 9, -1):
        if not mf_pivot(daily_bars, 10, i, "high"):
            continue
        high = _v(daily_bars[i], "high")
        if high <= top:
            continue
        top = high
        target = low + 0.2262 * (top - low)
        if high >= low * 1.25 and target > seen:
            return target
    return None


def mf_setup(
    intraday_bars: Sequence[Mapping],
    daily_bars: Sequence[Mapping],
) -> Optional[dict]:
    """Return a detected source-style setup; caller must schedule causal entry.

    buy_timestamp is the candle selected by mfbZone. The public chart draws its
    reference entry at that candle close. A backtest must not fill retrospectively:
    it must use the first executable quote after the time the detector could
    actually know the setup (the current as-of bar close).
    """
    zone = mf_zone(intraday_bars)
    if zone is None:
        return None
    target = mf_target(daily_bars, zone["entry_reference"])
    zone["target"] = target
    zone["executable_candidate"] = bool(zone["buy_bar"] is not None and target is not None)
    return zone


def mf_causal_entry_signal(
    intraday_bars: Sequence[Mapping],
    daily_bars: Sequence[Mapping],
) -> Optional[dict]:
    """Emit only when the source's buy candle has just become observable.

    In mfbZone the newest bar is excluded from the sweep/close loop. Therefore
    a buy candle first becomes visible when it is the second-newest bar. This
    wrapper prevents a backtest from entering retrospectively at that candle's
    close: confirmation is the newest completed bar and execution must occur
    on a later M1 quote.
    """
    if len(intraday_bars) < 2:
        return None
    setup = mf_setup(intraday_bars, daily_bars)
    if not setup or setup["buy_bar"] is None or setup["target"] is None:
        return None
    buy_ts = setup["buy_timestamp"]
    just_confirmed_ts = intraday_bars[-2].get("timestamp")
    if buy_ts != just_confirmed_ts:
        return None
    entry_reference = float(setup["entry_reference"])
    stop = float(setup["bottom"])
    target = float(setup["target"])
    if not (stop < entry_reference < target):
        return None
    return {
        "strategy_id": "META_FIBO_PUBLIC_SOURCE_LONG",
        "side": "long",
        "event_timestamp": buy_ts,
        "confirmation_timestamp": intraday_bars[-1].get("timestamp"),
        "entry_reference": entry_reference,
        "stop": stop,
        "target": target,
        "zone_top": float(setup["top"]),
        "zone_bottom": stop,
        "cluster_votes": int(setup["cluster_votes"]),
        "asof_timestamp": setup["asof_timestamp"],
    }

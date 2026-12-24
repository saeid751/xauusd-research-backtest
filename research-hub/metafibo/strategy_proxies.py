"""Public-source-faithful MetaFibo indicator proxies.

These functions reproduce only the visible public JavaScript logic for MF Squeeze
and MF Engulfing. They are indicator signals, not complete trading strategies.
All timestamps/availability handling belongs to the caller.
"""
from __future__ import annotations

from math import isfinite
from typing import Mapping, Optional, Sequence


def _num(bar: Mapping, key: str) -> float:
    try:
        x = float(bar[key])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"missing numeric {key}") from exc
    if not isfinite(x):
        raise ValueError(f"{key} must be finite")
    return x


def _validate_ohlc(bars: Sequence[Mapping]) -> None:
    for i, b in enumerate(bars):
        o, h, l, c = (_num(b, k) for k in ("open", "high", "low", "close"))
        if l > min(o, c) or h < max(o, c) or l > h:
            raise ValueError(f"invalid OHLC geometry at index {i}")


def _ema(values: Sequence[float], period: int) -> list[float]:
    if period < 1:
        raise ValueError("period must be >= 1")
    if not values:
        return []
    alpha = 2.0 / (period + 1.0)
    out = [float(values[0])]
    for x in values[1:]:
        out.append(x * alpha + out[-1] * (1.0 - alpha))
    return out


def _atr_sma(bars: Sequence[Mapping], period: int = 14) -> list[Optional[float]]:
    """MF Squeeze source uses a simple mean of the last 14 true ranges."""
    raw: list[Optional[float]] = [None] * len(bars)
    out: list[Optional[float]] = [None] * len(bars)
    for i in range(1, len(bars)):
        h, l = _num(bars[i], "high"), _num(bars[i], "low")
        pc = _num(bars[i - 1], "close")
        raw[i] = max(h - l, abs(h - pc), abs(l - pc))
    for i in range(period, len(bars)):
        vals = [float(raw[j]) for j in range(i - period + 1, i + 1)]
        out[i] = sum(vals) / period
    return out


def mf_squeeze_signal(
    bars: Sequence[Mapping],
    *,
    squeeze_atr_multiple: float = 0.6,
    breakout_atr_multiple: float = 0.5,
    lookback_bars: int = 7,
    minimum_bars: int = 120,
    index: Optional[int] = None,
) -> Optional[dict]:
    """Return MF Squeeze signal at an index using visible public-source rules.

    EMA 5/9/13/21/34; squeeze width <= 0.6*ATR(14); breakout close above
    max(EMAs)+0.5*ATR with EMA5>EMA9, or the inverse. A squeeze must have
    occurred within the last seven bars. Public alerts scan 1h/4h/1d.
    """
    if index is None:
        index = len(bars) - 1
    if isinstance(index, bool) or not isinstance(index, int) or index < 0 or index >= len(bars):
        raise ValueError("index is outside bars")
    bars = bars[: index + 1]
    _validate_ohlc(bars)
    if len(bars) < minimum_bars:
        return None
    closes = [_num(b, "close") for b in bars]
    periods = (5, 9, 13, 21, 34)
    emas = [_ema(closes, n) for n in periods]
    atr = _atr_sma(bars, 14)
    i = len(bars) - 1
    if atr[i] is None or atr[i - 1] is None:
        return None

    def vals(j: int) -> list[float]:
        return [e[j] for e in emas]

    def squeeze(j: int) -> bool:
        a = atr[j]
        return a is not None and max(vals(j)) - min(vals(j)) <= squeeze_atr_multiple * a

    def up(j: int) -> bool:
        a = atr[j]
        v = vals(j)
        return a is not None and closes[j] > max(v) + breakout_atr_multiple * a and emas[0][j] > emas[1][j]

    def down(j: int) -> bool:
        a = atr[j]
        v = vals(j)
        return a is not None and closes[j] < min(v) - breakout_atr_multiple * a and emas[0][j] < emas[1][j]

    lo = max(0, i - lookback_bars + 1)
    had_squeeze = any(squeeze(j) for j in range(lo, i + 1))
    result = {"index": i, "timestamp": bars[i].get("timestamp"), "price": closes[i]}
    if had_squeeze and up(i) and not up(i - 1):
        result["type"] = "bull"
    elif had_squeeze and down(i) and not down(i - 1):
        result["type"] = "bear"
    elif squeeze(i) and not squeeze(i - 1):
        result["type"] = "squeeze"
    else:
        return None
    result.update({
        "atr14": atr[i], "ema5": emas[0][i], "ema9": emas[1][i],
        "ema13": emas[2][i], "ema21": emas[3][i], "ema34": emas[4][i],
    })
    return result


def _engulf_kind(prev: Mapping, cur: Mapping, tolerance_fraction: float = 0.0002) -> int:
    """Return +1 bullish, -1 bearish, 0 none; public-source conditions."""
    po, pc = _num(prev, "open"), _num(prev, "close")
    ph, pl = _num(prev, "high"), _num(prev, "low")
    o, c = _num(cur, "open"), _num(cur, "close")
    h, l = _num(cur, "high"), _num(cur, "low")
    if not (h >= ph and l <= pl):
        return 0
    prev_body, body = abs(pc - po), abs(c - o)
    tol = pc * tolerance_fraction
    if not (prev_body > (ph - pl) * 0.15 and body > prev_body * 1.1):
        return 0
    if pc < po and c > o and o <= pc + tol and c >= po:
        return 1
    if pc > po and c < o and o >= pc - tol and c <= po:
        return -1
    return 0


def mf_engulfing_signal(
    bars: Sequence[Mapping],
    *,
    tolerance_fraction: float = 0.0002,
    index: Optional[int] = None,
) -> Optional[dict]:
    """Return latest MF Engulfing pattern; no entry/SL/TP is implied.

    The public alert code checks the last two closed candles and is configured
    for 1h/4h/1d. This function only detects the pattern.
    """
    if index is None:
        index = len(bars) - 1
    if isinstance(index, bool) or not isinstance(index, int) or index < 0 or index >= len(bars):
        raise ValueError("index is outside bars")
    bars = bars[: index + 1]
    _validate_ohlc(bars)
    if len(bars) < 2:
        return None
    k = _engulf_kind(bars[-2], bars[-1], tolerance_fraction)
    if not k:
        return None
    return {
        "index": len(bars) - 1,
        "timestamp": bars[-1].get("timestamp"),
        "type": "bull" if k > 0 else "bear",
        "price": _num(bars[-1], "close"),
    }

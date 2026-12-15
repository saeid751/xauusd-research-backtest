#!/usr/bin/env python3
"""Pre-registered, mechanical ICT-inspired XAUUSD research on full-history M1.

The rules below are explicit approximations for falsifiable research, not a
claim that they reproduce every discretionary ICT interpretation. All signals
are known at completed M15-bar close; execution is next M1 open. Structural
stops are supplied per signal and bounded by the execution engine to 0.5-2 ATR.
No missing candles are synthesized or forward-filled.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
QA_SCRIPTS = ROOT / "qa" / "scripts"
if str(QA_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(QA_SCRIPTS))

from scripts import backtest_xauusd_range as range_io
from market_sessions import gap_report, session_open_minute_series, last_expected_open_minute_mask
from backtest_xauusd_flat_range import (
    verify_transfer_manifest,
    verify_github_archive_manifest,
    load_event_calendar,
    annotate_gap_exposure,
    gap_runs,
)
from backtest_xauusd_ema_baseline import simulate, metrics


LOOKBACK_SWEEP = 20
SWEEP_BUFFER_ATR = 0.05
MSS_LOOKBACK = 5
MSS_MAX_WAIT = 4
FVG_MIN_ATR = 0.10
FVG_MAX_WAIT = 8
OB_DISPLACEMENT_ATR = 1.0
OB_LOOKBACK = 10
OB_SEARCH_BACK = 5
OB_MAX_WAIT = 8
STOP_BUFFER_ATR = 0.10

PERIODS = {
    "historical_context_2003_2015": ("2003-05-01", "2016-01-01"),
    "development_2016_2022": ("2016-01-01", "2023-01-01"),
    "validation_2023_2024": ("2023-01-01", "2025-01-01"),
    "lockbox_2025_2026": ("2025-01-01", "2026-12-01"),
}

STRATEGY_RULES = {
    "fvg_retest": "M15 three-candle FVG >= 0.10 ATR; enter first confirmed retrace within 8 complete M15 bars; bullish/bearish close confirms beyond zone midpoint.",
    "liquidity_sweep_reversal": "M15 sweeps the prior 20-bar high/low by >= 0.05 ATR and closes back inside the prior range.",
    "sweep_mss": "A 20-bar liquidity sweep is followed within 1-4 complete M15 bars by a close beyond the prior 5-bar swing in the reversal direction.",
    "ob_retest": "M15 displacement closes beyond the prior 10-bar extreme with body >= 1 ATR; mark the last opposite candle within 5 bars; enter its first confirmed retest within 8 bars.",
    "sweep_mss_fvg_retest": "FVG retest in the same direction as a sweep+MSS signal in the previous 4 complete M15 bars.",
    "sweep_mss_ob_retest": "Order-block retest in the same direction as a sweep+MSS signal in the previous 4 complete M15 bars.",
    "fvg_retest_h1_bias": "FVG retest only when the latest completed H1 EMA20/EMA50 bias agrees.",
    "sweep_mss_h1_bias": "Sweep+MSS only when the latest completed H1 EMA20/EMA50 bias agrees.",
    "sweep_mss_fvg_retest_h1_bias": "Sweep+MSS+FVG retest only when the latest completed H1 EMA20/EMA50 bias agrees.",
}


def build_complete_m15(
    bid: pd.DataFrame,
    missing_expected_open_minutes: pd.DatetimeIndex | None = None,
) -> pd.DataFrame:
    """Build complete M15 bars and reset ATR after unobserved expected-open M1 data.

    Scheduled closures do not break a segment. A gap in expected-open M1 minutes
    does: no rolling indicator is allowed to bridge unknown price history.
    """
    if bid.empty:
        raise ValueError("BID M1 frame is empty")
    if not bid.index.is_monotonic_increasing or bid.index.has_duplicates:
        raise ValueError("BID M1 index must be sorted and unique")
    if bid.index.tz is None:
        raise ValueError("BID M1 index must be timezone-aware UTC")
    bid = bid.copy()
    bid.index = bid.index.tz_convert("UTC")
    if missing_expected_open_minutes is None:
        expected = session_open_minute_series(
            bid.index[0], bid.index[-1] + pd.Timedelta(minutes=1)
        )
        missing = expected.index[expected.astype(bool)].difference(bid.index)
    else:
        missing = pd.DatetimeIndex(missing_expected_open_minutes)
        if len(missing) and missing.tz is None:
            raise ValueError("missing expected-open minutes must be timezone-aware UTC")
        missing = missing.tz_convert("UTC").sort_values().unique() if len(missing) else missing
    missing_ns = missing.asi8 if len(missing) else np.array([], dtype="int64")

    resampler = bid.resample("15min", label="left", closed="left", origin="start_day")
    bars = resampler.agg(
        open=("open", "first"),
        high=("high", "max"),
        low=("low", "min"),
        close=("close", "last"),
        volume=("volume", "sum"),
    )
    counts = resampler["close"].count()
    bars = bars.loc[counts.eq(15)].copy()
    if bars.empty:
        bars["atr"] = pd.Series(index=bars.index, dtype="float64")
        bars["_segment_id"] = pd.Series(index=bars.index, dtype="int32")
        return bars

    segment_ids = np.zeros(len(bars), dtype="int32")
    current_segment = 0
    bar_ns = bars.index.asi8
    for i in range(1, len(bars)):
        gap_start = bar_ns[i - 1] + 15 * 60 * 1_000_000_000
        gap_end = bar_ns[i]
        if len(missing_ns):
            left = np.searchsorted(missing_ns, gap_start, side="left")
            right = np.searchsorted(missing_ns, gap_end, side="left")
            if right > left:
                current_segment += 1
        segment_ids[i] = current_segment
    bars["_segment_id"] = segment_ids

    atr = pd.Series(index=bars.index, dtype="float64")
    for _segment, group in bars.groupby("_segment_id", sort=True):
        previous_close = group["close"].shift(1)
        true_range = pd.concat(
            [
                group["high"] - group["low"],
                (group["high"] - previous_close).abs(),
                (group["low"] - previous_close).abs(),
            ],
            axis=1,
        ).max(axis=1)
        atr.loc[group.index] = true_range.rolling(14, min_periods=14).mean()
    bars["atr"] = atr
    bars = bars.dropna(subset=["atr"])
    if not bars.index.is_monotonic_increasing or bars.index.has_duplicates:
        raise ValueError("M15 bars must be strictly increasing and unique")
    return bars


def _signal_frame(bars: pd.DataFrame, signal: np.ndarray, stop_price: np.ndarray) -> pd.DataFrame:
    index = bars.index + pd.Timedelta(minutes=15)
    frame = pd.DataFrame(
        {
            "signal": np.asarray(signal, dtype=np.int8),
            "atr": bars["atr"].to_numpy(dtype=float),
            "stop_price": np.asarray(stop_price, dtype=float),
        },
        index=index,
    )
    valid = frame["signal"].ne(0) & np.isfinite(frame["atr"]) & frame["atr"].gt(0)
    return frame.loc[valid].copy()


def fvg_retest_signals(bars: pd.DataFrame) -> pd.DataFrame:
    """First confirmed retrace into a prior, contiguous three-candle M15 FVG."""
    n = len(bars)
    signal = np.zeros(n, dtype=np.int8)
    stops = np.full(n, np.nan, dtype=float)
    o, h, l, c, atr = (bars[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close", "atr"))
    times = bars.index
    active: list[dict[str, Any]] = []

    for i in range(n):
        survivors = []
        for zone in reversed(active):
            if i <= zone["formed"] or i > zone["expires"]:
                if i <= zone["expires"]:
                    survivors.append(zone)
                continue
            lo, hi, mid, side = zone["lo"], zone["hi"], zone["mid"], zone["side"]
            if side == 1:
                if c[i] < lo:
                    continue
                touched = l[i] <= hi and h[i] >= lo
                confirmed = c[i] >= mid and c[i] > o[i]
                if touched and confirmed and signal[i] == 0:
                    signal[i] = 1
                    stops[i] = lo - STOP_BUFFER_ATR * atr[i]
                    continue
            else:
                if c[i] > hi:
                    continue
                touched = h[i] >= lo and l[i] <= hi
                confirmed = c[i] <= mid and c[i] < o[i]
                if touched and confirmed and signal[i] == 0:
                    signal[i] = -1
                    stops[i] = hi + STOP_BUFFER_ATR * atr[i]
                    continue
            survivors.append(zone)
        active = list(reversed(survivors))

        if i < 2 or not np.isfinite(atr[i]):
            continue
        # Require all three M15 bars to be consecutive; do not bridge closures/gaps.
        if times[i] - times[i - 1] != pd.Timedelta(minutes=15):
            continue
        if times[i - 1] - times[i - 2] != pd.Timedelta(minutes=15):
            continue
        bull_gap = l[i] - h[i - 2]
        bear_gap = l[i - 2] - h[i]
        if bull_gap >= FVG_MIN_ATR * atr[i]:
            active.append(
                {"side": 1, "lo": h[i - 2], "hi": l[i], "mid": (h[i - 2] + l[i]) / 2,
                 "formed": i, "expires": i + FVG_MAX_WAIT}
            )
        if bear_gap >= FVG_MIN_ATR * atr[i]:
            active.append(
                {"side": -1, "lo": h[i], "hi": l[i - 2], "mid": (h[i] + l[i - 2]) / 2,
                 "formed": i, "expires": i + FVG_MAX_WAIT}
            )
    return _signal_frame(bars, signal, stops)


def liquidity_sweep_signals(bars: pd.DataFrame) -> pd.DataFrame:
    """Reversal after taking the prior 20 complete M15-bar high/low."""
    h, l, c, atr = (bars[k] for k in ("high", "low", "close", "atr"))
    prior_high = h.shift(1).rolling(LOOKBACK_SWEEP, min_periods=LOOKBACK_SWEEP).max()
    prior_low = l.shift(1).rolling(LOOKBACK_SWEEP, min_periods=LOOKBACK_SWEEP).min()
    bullish = (l < prior_low - SWEEP_BUFFER_ATR * atr) & (c > prior_low)
    bearish = (h > prior_high + SWEEP_BUFFER_ATR * atr) & (c < prior_high)
    signal = np.zeros(len(bars), dtype=np.int8)
    signal[bullish.fillna(False).to_numpy()] = 1
    signal[bearish.fillna(False).to_numpy()] = -1
    stop = np.where(signal == 1, l.to_numpy() - STOP_BUFFER_ATR * atr.to_numpy(),
                    np.where(signal == -1, h.to_numpy() + STOP_BUFFER_ATR * atr.to_numpy(), np.nan))
    return _signal_frame(bars, signal, stop)


def sweep_mss_signals(bars: pd.DataFrame) -> pd.DataFrame:
    """Require a post-sweep close through the prior 5-bar swing within 4 bars."""
    sweep = liquidity_sweep_signals(bars)
    sweep_by_time = sweep.reindex(bars.index + pd.Timedelta(minutes=15))
    sweep_sig = sweep_by_time["signal"].fillna(0).to_numpy(dtype=np.int8)
    sweep_stop = sweep_by_time["stop_price"].to_numpy(dtype=float)
    h, l, c = (bars[k] for k in ("high", "low", "close"))
    prior_high = h.shift(1).rolling(MSS_LOOKBACK, min_periods=MSS_LOOKBACK).max().to_numpy(dtype=float)
    prior_low = l.shift(1).rolling(MSS_LOOKBACK, min_periods=MSS_LOOKBACK).min().to_numpy(dtype=float)
    close = c.to_numpy(dtype=float)
    signal = np.zeros(len(bars), dtype=np.int8)
    stops = np.full(len(bars), np.nan, dtype=float)
    last = None

    for i in range(len(bars)):
        if sweep_sig[i] != 0:
            last = (i, int(sweep_sig[i]), float(sweep_stop[i]))
            continue
        if last is None:
            continue
        formed, side, stop = last
        age = i - formed
        if age > MSS_MAX_WAIT:
            last = None
            continue
        if age < 1:
            continue
        if side == 1 and np.isfinite(prior_high[i]) and close[i] > prior_high[i]:
            signal[i], stops[i], last = 1, stop, None
        elif side == -1 and np.isfinite(prior_low[i]) and close[i] < prior_low[i]:
            signal[i], stops[i], last = -1, stop, None
    return _signal_frame(bars, signal, stops)


def ob_retest_signals(bars: pd.DataFrame) -> pd.DataFrame:
    """Last opposite M15 candle before a >=1 ATR displacement through 10-bar range."""
    n = len(bars)
    signal = np.zeros(n, dtype=np.int8)
    stops = np.full(n, np.nan, dtype=float)
    o, h, l, c, atr = (bars[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close", "atr"))
    active: list[dict[str, Any]] = []

    for i in range(n):
        survivors = []
        for zone in reversed(active):
            if i <= zone["formed"] or i > zone["expires"]:
                if i <= zone["expires"]:
                    survivors.append(zone)
                continue
            lo, hi, mid, side = zone["lo"], zone["hi"], zone["mid"], zone["side"]
            if side == 1:
                if c[i] < lo:
                    continue
                if l[i] <= hi and h[i] >= lo and c[i] >= mid and c[i] > o[i] and signal[i] == 0:
                    signal[i], stops[i] = 1, lo - STOP_BUFFER_ATR * atr[i]
                    continue
            else:
                if c[i] > hi:
                    continue
                if h[i] >= lo and l[i] <= hi and c[i] <= mid and c[i] < o[i] and signal[i] == 0:
                    signal[i], stops[i] = -1, hi + STOP_BUFFER_ATR * atr[i]
                    continue
            survivors.append(zone)
        active = list(reversed(survivors))

        if i < OB_LOOKBACK or not np.isfinite(atr[i]):
            continue
        prior_high = np.max(h[i - OB_LOOKBACK:i])
        prior_low = np.min(l[i - OB_LOOKBACK:i])
        body = abs(c[i] - o[i])
        if c[i] > prior_high and c[i] > o[i] and body >= OB_DISPLACEMENT_ATR * atr[i]:
            for j in range(i - 1, max(-1, i - OB_SEARCH_BACK - 1), -1):
                if c[j] < o[j] and o[j] > l[j]:
                    lo, hi = l[j], o[j]
                    active.append({"side": 1, "lo": lo, "hi": hi, "mid": (lo + hi) / 2,
                                   "formed": i, "expires": i + OB_MAX_WAIT})
                    break
        elif c[i] < prior_low and c[i] < o[i] and body >= OB_DISPLACEMENT_ATR * atr[i]:
            for j in range(i - 1, max(-1, i - OB_SEARCH_BACK - 1), -1):
                if c[j] > o[j] and h[j] > o[j]:
                    lo, hi = o[j], h[j]
                    active.append({"side": -1, "lo": lo, "hi": hi, "mid": (lo + hi) / 2,
                                   "formed": i, "expires": i + OB_MAX_WAIT})
                    break
    return _signal_frame(bars, signal, stops)


def combine_retest_after_mss(
    retest: pd.DataFrame, mss: pd.DataFrame, bars: pd.DataFrame, lookback: int = MSS_MAX_WAIT
) -> pd.DataFrame:
    """Keep a retest only when same-direction MSS occurred in the prior N bars."""
    n = len(bars)
    ret = retest.reindex(bars.index + pd.Timedelta(minutes=15))
    ms = mss.reindex(bars.index + pd.Timedelta(minutes=15))
    rs = ret["signal"].fillna(0).to_numpy(dtype=np.int8)
    rst = ret["stop_price"].to_numpy(dtype=float)
    msig = ms["signal"].fillna(0).to_numpy(dtype=np.int8)
    out = np.zeros(n, dtype=np.int8)
    stop = np.full(n, np.nan, dtype=float)
    for i in range(n):
        if rs[i] == 0:
            continue
        start = max(0, i - lookback)
        if np.any(msig[start:i] == rs[i]):
            out[i], stop[i] = rs[i], rst[i]
    return _signal_frame(bars, out, stop)


def h1_bias_filter(signals: pd.DataFrame, bid: pd.DataFrame) -> pd.DataFrame:
    """Filter M15 signals by the latest completed H1 EMA20/EMA50 direction."""
    if signals.empty:
        return signals.copy()
    resampler = bid.resample("1h", label="left", closed="left", origin="start_day")
    h1 = resampler.agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"),
        close=("close", "last"), volume=("volume", "sum"),
    )
    counts = resampler["close"].count()
    h1 = h1.loc[counts.eq(60)].copy()
    if h1.empty:
        return signals.iloc[0:0].copy()
    fast = h1["close"].ewm(span=20, adjust=False, min_periods=20).mean()
    slow = h1["close"].ewm(span=50, adjust=False, min_periods=50).mean()
    bias = np.sign(fast - slow)
    bias.index = bias.index + pd.Timedelta(hours=1)  # only after H1 close
    aligned = bias.reindex(signals.index, method="ffill")
    keep = aligned.eq(signals["signal"])
    return signals.loc[keep.fillna(False)].copy()


def generate_strategy_signals(bars: pd.DataFrame, bid: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Generate each strategy independently inside contiguous, gap-safe segments."""
    names = (
        "fvg_retest", "liquidity_sweep_reversal", "sweep_mss", "ob_retest",
        "sweep_mss_fvg_retest", "sweep_mss_ob_retest",
        "fvg_retest_h1_bias", "sweep_mss_h1_bias",
        "sweep_mss_fvg_retest_h1_bias",
    )
    empty = pd.DataFrame(
        {"signal": pd.Series(dtype="int8"), "atr": pd.Series(dtype="float64"),
         "stop_price": pd.Series(dtype="float64")},
        index=pd.DatetimeIndex([], tz="UTC"),
    )
    collected = {name: [] for name in names}
    if bars.empty:
        return {name: empty.copy() for name in names}

    if "_segment_id" in bars.columns:
        groups = bars.groupby("_segment_id", sort=True)
    else:
        segment_ids = bars.index.to_series().diff().gt(pd.Timedelta(minutes=15)).cumsum()
        groups = bars.groupby(segment_ids, sort=True)

    for _segment, segment_bars in groups:
        if segment_bars.empty:
            continue
        start = segment_bars.index[0]
        end = segment_bars.index[-1] + pd.Timedelta(minutes=15)
        segment_bid = bid.loc[(bid.index >= start) & (bid.index < end)]
        fvg = fvg_retest_signals(segment_bars)
        sweep = liquidity_sweep_signals(segment_bars)
        mss = sweep_mss_signals(segment_bars)
        ob = ob_retest_signals(segment_bars)
        combo_fvg = combine_retest_after_mss(fvg, mss, segment_bars)
        combo_ob = combine_retest_after_mss(ob, mss, segment_bars)
        result = {
            "fvg_retest": fvg,
            "liquidity_sweep_reversal": sweep,
            "sweep_mss": mss,
            "ob_retest": ob,
            "sweep_mss_fvg_retest": combo_fvg,
            "sweep_mss_ob_retest": combo_ob,
            "fvg_retest_h1_bias": h1_bias_filter(fvg, segment_bid),
            "sweep_mss_h1_bias": h1_bias_filter(mss, segment_bid),
            "sweep_mss_fvg_retest_h1_bias": h1_bias_filter(combo_fvg, segment_bid),
        }
        for name, frame in result.items():
            if not frame.empty:
                collected[name].append(frame)

    combined = {}
    for name in names:
        parts = collected[name]
        if not parts:
            combined[name] = empty.copy()
            continue
        frame = pd.concat(parts).sort_index()
        if frame.index.has_duplicates:
            raise ValueError(f"{name}: duplicate signals across M15 segments")
        combined[name] = frame
    return combined


def _safe_metrics(trades: pd.DataFrame) -> dict[str, Any]:
    if trades.empty:
        return {
            "trades": 0, "win_rate": None, "expectancy_r": None,
            "profit_factor": None, "net_r": 0.0, "max_drawdown_r": 0.0,
        }
    result = metrics(trades)
    return result


def _split_metrics(trades: pd.DataFrame) -> dict[str, Any]:
    result = {}
    if trades.empty:
        return {name: _safe_metrics(trades) for name in PERIODS}
    entry = pd.to_datetime(trades["entry_time"], utc=True)
    for name, (start, end) in PERIODS.items():
        mask = (entry >= pd.Timestamp(start, tz="UTC")) & (entry < pd.Timestamp(end, tz="UTC"))
        subset = trades.loc[mask]
        result[name] = _safe_metrics(subset)
        if "gap_exposed" in subset:
            result[name]["gap_free"] = _safe_metrics(subset.loc[~subset["gap_exposed"]])
    return result



def select_cost_stress_candidates(
    primary_results: dict[str, pd.DataFrame], max_candidates: int = 2
) -> list[tuple[str, float]]:
    """Select stress candidates using gap-free Dev+Val only; never inspect lockbox."""
    start = pd.Timestamp("2016-01-01", tz="UTC")
    end = pd.Timestamp("2025-01-01", tz="UTC")
    ranked: list[tuple[str, float]] = []
    for name, trades in primary_results.items():
        if trades.empty or "entry_time" not in trades:
            continue
        entry = pd.to_datetime(trades["entry_time"], utc=True)
        mask = entry.ge(start) & entry.lt(end)
        if "gap_exposed" in trades:
            mask &= ~trades["gap_exposed"].astype(bool)
        r_values = pd.to_numeric(trades.loc[mask, "r_multiple"], errors="coerce").dropna()
        expectancy = float(r_values.mean()) if not r_values.empty else None
        if expectancy is not None and math.isfinite(expectancy):
            ranked.append((name, expectancy))
    ranked.sort(key=lambda item: (-item[1], item[0]))
    return ranked[:max_candidates]


def _clean(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        value = float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    return value



def expected_open_gap_audit(
    observed_index: pd.DatetimeIndex,
    start_utc: pd.Timestamp,
    end_exclusive_utc: pd.Timestamp,
) -> tuple[dict[str, Any], pd.DatetimeIndex, pd.DatetimeIndex]:
    """Audit expected-open M1 gaps only inside the archive's observed coverage.

    Clamp the requested start to the first observed row so pre-archive minutes
    in a partial first month are not misreported as missing data. Keep the
    requested end exclusive so missing trailing expected-open minutes remain visible.
    """
    observed = pd.DatetimeIndex(observed_index)
    if observed.tz is None:
        raise ValueError("observed M1 index must be timezone-aware")
    observed = observed.tz_convert("UTC").sort_values().unique()
    if observed.empty:
        raise ValueError("cannot audit an empty observed M1 index")
    start = pd.Timestamp(start_utc)
    end = pd.Timestamp(end_exclusive_utc)
    start = start.tz_localize("UTC") if start.tzinfo is None else start.tz_convert("UTC")
    end = end.tz_localize("UTC") if end.tzinfo is None else end.tz_convert("UTC")
    if start >= end:
        raise ValueError("gap audit start must precede end")
    observed = observed[(observed >= start) & (observed < end)]
    if observed.empty:
        raise ValueError("no observed M1 rows inside requested range")
    coverage_start = max(start, observed[0])
    expected = session_open_minute_series(coverage_start, end)
    expected_open = expected.index[expected.astype(bool)]
    missing = expected_open.difference(observed)
    unexpected = observed.difference(expected_open)
    return {
        "requested_start_utc": start.isoformat(),
        "requested_end_exclusive_utc": end.isoformat(),
        "coverage_start_utc": coverage_start.isoformat(),
        "coverage_end_exclusive_utc": end.isoformat(),
        "start_clamped_to_first_observed": bool(coverage_start > start),
        "first_observed_m1_utc": observed[0].isoformat(),
        "last_observed_m1_utc": observed[-1].isoformat(),
        "expected_open_minutes": int(len(expected_open)),
        "observed_expected_open_minutes": int(len(expected_open) - len(missing)),
        "missing_expected_open_minutes": int(len(missing)),
        "unexpected_observed_minutes": int(len(unexpected)),
        "missing_gap_runs": gap_runs(missing),
        "calendar_gap_report": gap_report(observed, review_threshold_minutes=10),
    }, missing, unexpected


def run_research(
    data_dir: Path,
    start: str,
    end_exclusive: str,
    event_calendar: Path,
    event_metadata: Path,
    output_dir: Path,
    label: str,
    transfer_manifest: Path | None = None,
    source_manifest: Path | None = None,
    target_r: float = 2.0,
    slippage: float = 0.0,
    include_source_spread: bool = True,
    max_strategies: int | None = None,
) -> dict[str, Any]:
    start_ts, end_ts = pd.Timestamp(start), pd.Timestamp(end_exclusive)
    start_ts = start_ts.tz_localize("UTC") if start_ts.tzinfo is None else start_ts.tz_convert("UTC")
    end_ts = end_ts.tz_localize("UTC") if end_ts.tzinfo is None else end_ts.tz_convert("UTC")
    if start_ts >= end_ts:
        raise ValueError("start must be before end_exclusive")
    months = range_io.expected_month_labels(start_ts, end_ts)
    bid_paths = [data_dir / f"XAUUSD_{m}_M1_BID.csv" for m in months]
    ask_paths = [data_dir / f"XAUUSD_{m}_M1_ASK.csv" for m in months]
    missing_paths = [str(p) for p in bid_paths + ask_paths if not p.is_file()]
    if missing_paths:
        raise FileNotFoundError(f"{label}: missing raw files: {missing_paths[:10]}")

    bid_all, bid_info = range_io.load_csv_paths(bid_paths, "bid")
    ask_all, ask_info = range_io.load_csv_paths(ask_paths, "ask")
    transfer_audit = verify_transfer_manifest(transfer_manifest, bid_info + ask_info) if transfer_manifest else None
    source_audit = verify_github_archive_manifest(source_manifest, bid_info + ask_info) if source_manifest else None

    bid = range_io.filter_research_session(range_io.filter_range(bid_all, start_ts, end_ts))
    ask = range_io.filter_research_session(range_io.filter_range(ask_all, start_ts, end_ts))
    month_coverage = range_io.validate_month_coverage(bid, ask, start_ts, end_ts)
    if not bid.index.equals(ask.index):
        raise ValueError("BID/ASK timestamps differ after session filter")
    if bid.empty:
        raise ValueError("no research-session M1 data")

    gap_audit, missing, unexpected = expected_open_gap_audit(bid.index, start_ts, end_ts)
    events, event_meta = load_event_calendar(event_calendar, event_metadata, months)
    bars = build_complete_m15(bid, missing)
    strategy_signals = generate_strategy_signals(bars, bid)
    session_close_mask = last_expected_open_minute_mask(bid.index).to_numpy(dtype=bool)

    if max_strategies is not None:
        strategy_signals = dict(list(strategy_signals.items())[:max_strategies])
    output_dir.mkdir(parents=True, exist_ok=True)

    strategies: dict[str, Any] = {}
    primary_results: dict[str, pd.DataFrame] = {}
    for name, signals in strategy_signals.items():
        signals = signals.loc[signals.index.isin(bid.index)]
        trades = simulate(
            bid, ask, signals, risk_fraction=0.005, stop_atr=1.5, target_r=target_r,
            max_trades_per_day=2, slippage=slippage, flat_time_et="16:00",
            daily_loss_limit_r=2.0, events=events, event_blackout_minutes=15,
            include_inferred_events=True, session_close_mask=session_close_mask,
            zero_spread=True, stop_atr_min=0.5, stop_atr_max=2.0,
            missing_expected_open_minutes=missing,
        )
        trades = annotate_gap_exposure(trades, missing)
        primary_results[name] = trades
        gap_free = trades.loc[~trades["gap_exposed"]] if not trades.empty else trades
        trade_path = output_dir / f"trades_{name}_zero_spread.csv"
        trades.to_csv(trade_path, index=False)
        strategies[name] = {
            "signal_count": int(len(signals)),
            "metrics": _safe_metrics(trades),
            "gap_free_metrics": _safe_metrics(gap_free),
            "period_metrics": _split_metrics(trades),
            "gap_exposed_trades": int(trades["gap_exposed"].sum()) if not trades.empty else 0,
            "trade_ledger": trade_path.name,
            "stop_distance_sources": trades["stop_distance_source"].value_counts().to_dict() if not trades.empty else {},
        }

    # Select stress candidates only on gap-free Dev+Val data; lockbox is excluded.
    ranked = select_cost_stress_candidates(primary_results, max_candidates=2)
    stress: dict[str, Any] = {}
    for name, selection_expectancy in ranked:
        stress[name] = {
            "selection_basis": "gap_free_development_plus_validation_expectancy_r",
            "selection_period_utc": {"start": "2016-01-01", "end_exclusive": "2025-01-01"},
            "selection_expectancy_r": selection_expectancy,
        }
        signals = strategy_signals[name].loc[strategy_signals[name].index.isin(bid.index)]
        for cost_name, cost in (("slippage_0_05", 0.05), ("slippage_0_10", 0.10)):
            t = simulate(
                bid, ask, signals, risk_fraction=0.005, stop_atr=1.5, target_r=target_r,
                max_trades_per_day=2, slippage=cost, flat_time_et="16:00",
                daily_loss_limit_r=2.0, events=events, event_blackout_minutes=15,
                include_inferred_events=True, session_close_mask=session_close_mask,
                zero_spread=True, stop_atr_min=0.5, stop_atr_max=2.0,
                missing_expected_open_minutes=missing,
            )
            t = annotate_gap_exposure(t, missing)
            scenario = _safe_metrics(t)
            scenario["period_metrics"] = _split_metrics(t)
            stress[name][cost_name] = scenario
        if include_source_spread:
            for cost_name, cost in (("source_bid_ask", 0.0),):
                t = simulate(
                    bid, ask, signals, risk_fraction=0.005, stop_atr=1.5, target_r=target_r,
                    max_trades_per_day=2, slippage=cost, flat_time_et="16:00",
                    daily_loss_limit_r=2.0, events=events, event_blackout_minutes=15,
                    include_inferred_events=True, session_close_mask=session_close_mask,
                    zero_spread=False, stop_atr_min=0.5, stop_atr_max=2.0,
                    missing_expected_open_minutes=missing,
                )
                t = annotate_gap_exposure(t, missing)
                scenario = _safe_metrics(t)
                scenario["period_metrics"] = _split_metrics(t)
                stress[name][cost_name] = scenario

    report = {
        "status": "COMPLETED_ICT_INSPIRED_FULL_HISTORY_RESEARCH",
        "label": label,
        "range": {"start_utc": start_ts.isoformat(), "end_exclusive_utc": end_ts.isoformat(),
                  "months": len(months), "first_month": months[0], "last_month": months[-1]},
        "dataset": {
            "bid_rows_research_session": int(len(bid)),
            "ask_rows_research_session": int(len(ask)),
            "bid_ask_timestamps_match": True,
            "month_coverage": month_coverage,
            "expected_open_gap_audit": gap_audit,
            "missing_expected_open_minutes": int(gap_audit["missing_expected_open_minutes"]),
            "missing_gap_runs": gap_audit["missing_gap_runs"],
            "unexpected_minutes_after_session_filter": int(gap_audit["unexpected_observed_minutes"]),
            "gap_policy": "No synthetic bars or forward-fill; trades crossing expected-open gaps are separately flagged.",
            "transfer_manifest_audit": transfer_audit,
            "github_source_manifest_audit": source_audit,
        },
        "event_calendar": event_meta,
        "execution": {
            "primary_spread_mode": "zero_spread_midpoint",
            "source_bid_ask_stress_included_for_top_two": include_source_spread,
            "risk_fraction_nominal_only": 0.005,
            "max_trades_per_day": 2,
            "daily_loss_limit_r": -2.0,
            "flat_time_et": "16:00",
            "killzones_et": {"London": "02:00-05:00", "New_York_AM": "07:00-10:00"},
            "event_blackout_minutes_each_side": 15,
            "inferred_fomc_events_included": True,
            "cost_sensitivity_selection": {
                "basis": "gap_free_expectancy_r",
                "period_start_utc": "2016-01-01",
                "period_end_exclusive_utc": "2025-01-01",
                "lockbox_excluded": True,
                "selected": [{"strategy": name, "development_validation_expectancy_r": exp} for name, exp in ranked],
            },
            "stop_atr_bounds": [0.5, 2.0],
            "target_r": target_r,
            "slippage": slippage,
            "entry": "next M1 open after completed M15 signal bar",
            "same_bar_rule": "stop-first",
        },
        "strategy_rules": STRATEGY_RULES,
        "strategies": strategies,
        "top_two_cost_sensitivity": stress,
        "interpretation": "Fixed mechanical ICT-inspired hypotheses; no parameter optimization. Full-history results and time splits are discovery evidence, not proof of OOS edge.",
    }
    report_path = output_dir / f"{label}_ict_research_report.json"
    report_path.write_text(json.dumps(_clean(report), indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return report


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, required=True)
    p.add_argument("--event-calendar", type=Path, required=True)
    p.add_argument("--event-metadata", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--start", required=True)
    p.add_argument("--end-exclusive", required=True)
    p.add_argument("--label", required=True)
    p.add_argument("--transfer-manifest", type=Path, default=None)
    p.add_argument("--source-manifest", type=Path, default=None)
    p.add_argument("--target-r", type=float, default=2.0)
    p.add_argument("--slippage", type=float, default=0.0)
    p.add_argument("--no-source-spread-stress", action="store_true")
    p.add_argument("--max-strategies", type=int, default=None)
    a = p.parse_args()
    report = run_research(
        a.data_dir, a.start, a.end_exclusive, a.event_calendar, a.event_metadata,
        a.output_dir, a.label, a.transfer_manifest, a.source_manifest,
        a.target_r, a.slippage, not a.no_source_spread_stress, a.max_strategies,
    )
    print(json.dumps({
        "status": report["status"], "range": report["range"],
        "strategies": {k: v["metrics"] for k, v in report["strategies"].items()},
        "top_two_cost_sensitivity": report["top_two_cost_sensitivity"],
    }, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


def test_m15_atr_continues_across_scheduled_weekend_closure() -> None:
    friday_start = pd.Timestamp("2025-01-10T18:00:00Z")
    friday = pd.date_range(friday_start, periods=16 * 15, freq="min")
    sunday_start = pd.Timestamp("2025-01-12T23:00:00Z")
    sunday = pd.date_range(sunday_start, periods=15, freq="min")
    index = friday.append(sunday)
    close = np.linspace(2000.0, 2002.0, len(index))
    m1 = pd.DataFrame(
        {"open": close, "high": close + 0.2, "low": close - 0.2,
         "close": close, "volume": 1.0},
        index=index,
    )
    bars = build_complete_m15(m1)
    assert sunday_start in bars.index
    assert int(bars.loc[sunday_start, "_segment_id"]) == 0
    assert np.isfinite(float(bars.loc[sunday_start, "atr"]))

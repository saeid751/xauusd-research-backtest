from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qa/scripts"))

from backtest_xauusd_ict_research import (
    build_complete_m15,
    fvg_retest_signals,
    liquidity_sweep_signals,
    sweep_mss_signals,
    ob_retest_signals,
)


def _bars(n: int) -> pd.DataFrame:
    index = pd.date_range("2025-01-06T00:00:00Z", periods=n, freq="15min")
    return pd.DataFrame(
        {
            "open": np.full(n, 100.0),
            "high": np.full(n, 101.0),
            "low": np.full(n, 99.0),
            "close": np.full(n, 100.0),
            "volume": np.ones(n),
            "atr": np.ones(n),
        },
        index=index,
    )


def test_fvg_requires_completed_gap_then_later_retest() -> None:
    bars = _bars(20)
    bars.iloc[12, bars.columns.get_loc("high")] = 101.0
    bars.iloc[14, bars.columns.get_loc("low")] = 103.0
    bars.iloc[14, bars.columns.get_loc("open")] = 103.5
    bars.iloc[14, bars.columns.get_loc("close")] = 103.8
    bars.iloc[15, bars.columns.get_loc("open")] = 102.0
    bars.iloc[15, bars.columns.get_loc("high")] = 104.0
    bars.iloc[15, bars.columns.get_loc("low")] = 101.5
    bars.iloc[15, bars.columns.get_loc("close")] = 102.5

    signals = fvg_retest_signals(bars)
    assert len(signals) == 1
    assert signals.iloc[0]["signal"] == 1
    assert signals.index[0] == bars.index[15] + pd.Timedelta(minutes=15)
    assert abs(signals.iloc[0]["stop_price"] - 100.9) < 1e-12


def test_liquidity_sweep_reversal_uses_prior_range_only() -> None:
    bars = _bars(26)
    bars.iloc[20, bars.columns.get_loc("low")] = 98.8
    bars.iloc[20, bars.columns.get_loc("open")] = 99.2
    bars.iloc[20, bars.columns.get_loc("close")] = 99.5
    signals = liquidity_sweep_signals(bars)
    assert len(signals) == 1
    assert signals.iloc[0]["signal"] == 1
    assert abs(signals.iloc[0]["stop_price"] - 98.7) < 1e-12


def test_mss_requires_sweep_before_structure_break() -> None:
    bars = _bars(26)
    bars.iloc[20, bars.columns.get_loc("low")] = 98.8
    bars.iloc[20, bars.columns.get_loc("open")] = 99.2
    bars.iloc[20, bars.columns.get_loc("close")] = 99.5
    bars.iloc[22, bars.columns.get_loc("open")] = 101.7
    bars.iloc[22, bars.columns.get_loc("high")] = 102.5
    bars.iloc[22, bars.columns.get_loc("low")] = 101.5
    bars.iloc[22, bars.columns.get_loc("close")] = 102.0

    signals = sweep_mss_signals(bars)
    assert len(signals) == 1
    assert signals.iloc[0]["signal"] == 1
    assert signals.index[0] == bars.index[22] + pd.Timedelta(minutes=15)
    assert abs(signals.iloc[0]["stop_price"] - 98.7) < 1e-12


def test_order_block_retest_occurs_after_displacement() -> None:
    bars = _bars(20)
    bars.iloc[9, bars.columns.get_loc("open")] = 100.5
    bars.iloc[9, bars.columns.get_loc("close")] = 99.5
    bars.iloc[9, bars.columns.get_loc("low")] = 99.0
    bars.iloc[10, bars.columns.get_loc("open")] = 100.0
    bars.iloc[10, bars.columns.get_loc("close")] = 103.0
    bars.iloc[10, bars.columns.get_loc("high")] = 103.5
    bars.iloc[10, bars.columns.get_loc("low")] = 100.5
    bars.iloc[11, bars.columns.get_loc("open")] = 100.1
    bars.iloc[11, bars.columns.get_loc("close")] = 100.4
    bars.iloc[11, bars.columns.get_loc("high")] = 102.0
    bars.iloc[11, bars.columns.get_loc("low")] = 100.0

    signals = ob_retest_signals(bars)
    assert len(signals) == 1
    assert signals.iloc[0]["signal"] == 1
    assert signals.index[0] == bars.index[11] + pd.Timedelta(minutes=15)
    assert abs(signals.iloc[0]["stop_price"] - 98.9) < 1e-12


def test_m15_builder_drops_partial_bars_without_filling() -> None:
    index = pd.date_range("2025-01-06T00:00:00Z", periods=16 * 15, freq="min")
    index = index.delete(5 * 15 + 7)  # one missing M1 minute in the sixth bucket
    close = np.linspace(2000.0, 2010.0, len(index))
    m1 = pd.DataFrame(
        {"open": close, "high": close + 0.2, "low": close - 0.2,
         "close": close, "volume": 1.0},
        index=index,
    )
    bars = build_complete_m15(m1)
    assert pd.Timestamp("2025-01-06T01:15:00Z") not in bars.index
    assert bars.index.is_monotonic_increasing
    assert not bars.index.has_duplicates


def test_retest_combo_requires_prior_same_direction_mss() -> None:
    from backtest_xauusd_ict_research import combine_retest_after_mss

    bars = _bars(12)
    close_times = bars.index + pd.Timedelta(minutes=15)
    retest = pd.DataFrame(
        {"signal": [1], "atr": [1.0], "stop_price": [90.0]},
        index=pd.DatetimeIndex([close_times[9]]),
    )
    prior_mss = pd.DataFrame(
        {"signal": [1], "atr": [1.0], "stop_price": [80.0]},
        index=pd.DatetimeIndex([close_times[7]]),
    )
    combined = combine_retest_after_mss(retest, prior_mss, bars)
    assert len(combined) == 1
    assert combined.iloc[0]["signal"] == 1
    assert combined.iloc[0]["stop_price"] == 90.0

    opposite_mss = prior_mss.copy()
    opposite_mss["signal"] = -1
    assert combine_retest_after_mss(retest, opposite_mss, bars).empty

    same_bar_mss = prior_mss.copy()
    same_bar_mss.index = pd.DatetimeIndex([close_times[9]])
    assert combine_retest_after_mss(retest, same_bar_mss, bars).empty


def test_h1_bias_filter_uses_completed_hour_bars() -> None:
    from backtest_xauusd_ict_research import h1_bias_filter

    index = pd.date_range("2025-01-06T00:00:00Z", periods=80 * 60, freq="min")
    close = np.linspace(100.0, 180.0, len(index))
    bid = pd.DataFrame(
        {"open": close, "high": close + 0.1, "low": close - 0.1,
         "close": close, "volume": 1.0},
        index=index,
    )
    times = pd.DatetimeIndex([
        index[60 * 60 - 1] + pd.Timedelta(minutes=1),
        index[70 * 60 - 1] + pd.Timedelta(minutes=1),
    ])
    signals = pd.DataFrame(
        {"signal": [1, -1], "atr": [1.0, 1.0], "stop_price": [99.0, 181.0]},
        index=times,
    )
    filtered = h1_bias_filter(signals, bid)
    assert len(filtered) == 1
    assert filtered.iloc[0]["signal"] == 1
    assert filtered.index[0] == times[0]


def test_m15_atr_restarts_after_expected_open_gap() -> None:
    start = pd.Timestamp("2025-01-06T14:00:00Z")
    before = pd.date_range(start, periods=15 * 15, freq="min")
    after_start = start + pd.Timedelta(minutes=16 * 15)
    after = pd.date_range(after_start, periods=15 * 15, freq="min")
    index = before.append(after)
    close = np.linspace(2000.0, 2010.0, len(index))
    m1 = pd.DataFrame(
        {"open": close, "high": close + 0.2, "low": close - 0.2,
         "close": close, "volume": 1.0},
        index=index,
    )
    bars = build_complete_m15(m1)
    assert int(bars.loc[after_start, "_segment_id"]) == 1
    first_retained_after_gap = after_start + pd.Timedelta(minutes=13 * 15)
    assert after_start not in bars.index
    assert first_retained_after_gap in bars.index
    assert int(bars.loc[first_retained_after_gap, "_segment_id"]) == 1
    assert np.isfinite(float(bars.loc[first_retained_after_gap, "atr"]))


def test_strategy_rolling_lookbacks_do_not_borrow_bars_from_before_a_data_gap() -> None:
    from backtest_xauusd_ict_research import generate_strategy_signals

    bars = _bars(30)
    bars["_segment_id"] = [0] * 20 + [1] * 10
    bars.iloc[-1, bars.columns.get_loc("low")] = 98.8
    bars.iloc[-1, bars.columns.get_loc("open")] = 99.2
    bars.iloc[-1, bars.columns.get_loc("close")] = 99.5
    bid = pd.DataFrame(
        {"open": [], "high": [], "low": [], "close": [], "volume": []},
        index=pd.DatetimeIndex([], tz="UTC"),
    )
    signals = generate_strategy_signals(bars, bid)
    assert signals["liquidity_sweep_reversal"].empty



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

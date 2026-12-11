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

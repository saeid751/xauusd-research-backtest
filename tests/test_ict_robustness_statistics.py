from __future__ import annotations

import numpy as np
import pandas as pd

from qa.scripts.analyze_xauusd_ict_robustness import (
    bootstrap_expectancy_ci,
    calculate_pbo,
    deflated_sharpe_ratio,
    monthly_net_r,
    walk_forward_efficiency,
)


def test_bootstrap_ci_constant_one_r_is_exact():
    daily_r = np.ones(40, dtype=float)
    daily_n = np.ones(40, dtype=int)
    result = bootstrap_expectancy_ci(daily_r, daily_n, replicates=500, seed=7)
    assert result["lower"] == 1.0
    assert result["upper"] == 1.0


def test_deflated_sharpe_high_stable_positive_series():
    daily = np.tile(np.array([0.01, 0.02, 0.03, 0.02]), 100)
    result = deflated_sharpe_ratio(daily, trials=9)
    assert result["dsr"] is not None
    assert result["dsr"] > 0.95


def test_pbo_zero_when_same_candidate_wins_every_slice():
    months = pd.period_range("2016-01", periods=96, freq="M")
    data = {"winner": np.full(96, 3.0)}
    for i in range(8):
        data[f"other_{i}"] = np.full(96, float(i) / 10.0)
    result = calculate_pbo(pd.DataFrame(data, index=months))
    assert result["splits"] == 70
    assert result["pbo"] == 0.0


def test_pbo_detects_in_sample_winner_that_reverses_out_of_sample():
    months = pd.period_range("2016-01", periods=96, freq="M")
    first = np.arange(48)
    second = np.arange(48, 96)
    winner = np.r_[np.full(48, 5.0), np.full(48, -5.0)]
    stable = np.full(96, 0.1)
    result = calculate_pbo(pd.DataFrame({"unstable": winner, "stable": stable}, index=months))
    assert result["pbo"] > 0.0


def test_monthly_net_r_fills_months_without_trades():
    trades = pd.DataFrame({
        "entry_time": pd.to_datetime(["2023-01-04T12:00:00Z", "2023-03-04T12:00:00Z"], utc=True),
        "r_multiple": [1.0, -0.5],
    })
    result = monthly_net_r(trades, "2023-01", "2023-03")
    assert list(result.index.astype(str)) == ["2023-01", "2023-02", "2023-03"]
    assert result.tolist() == [1.0, 0.0, -0.5]


def test_wfe_is_null_when_in_sample_mean_is_not_positive():
    assert walk_forward_efficiency(pd.Series([-1.0, 0.0]), pd.Series([1.0])) is None
    assert walk_forward_efficiency(pd.Series([1.0, 1.0]), pd.Series([0.5, 1.5])) == 1.0

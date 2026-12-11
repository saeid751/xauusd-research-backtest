from __future__ import annotations

import numpy as np
import pandas as pd

from qa.scripts.backtest_xauusd_ict_research import expected_open_gap_audit, select_cost_stress_candidates
from qa.scripts.analyze_xauusd_ict_robustness import (
    analyze_report,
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




def test_gap_audit_clamps_start_to_first_observed_and_finds_internal_missing_minute():
    from market_sessions import session_open_minute_series

    start = pd.Timestamp("2026-12-04T00:00:00Z")
    end = pd.Timestamp("2026-12-07T14:05:00Z")
    expected = session_open_minute_series(pd.Timestamp("2026-12-07T14:00:00Z"), end)
    observed = expected.index[expected.astype(bool)].delete(2)
    audit, missing, unexpected = expected_open_gap_audit(observed, start, end)
    assert audit["start_clamped_to_first_observed"] is True
    assert audit["coverage_start_utc"] == "2026-12-07T14:00:00+00:00"
    assert len(missing) == 1
    assert missing[0] == pd.Timestamp("2026-12-07T14:02:00Z")
    assert len(unexpected) == 0
    assert audit["missing_expected_open_minutes"] == 1
    assert audit["calendar_gap_report"]["unexpected_minutes"] == 1

def test_cost_stress_selection_uses_dev_validation_and_excludes_lockbox():
    def ledger(dev_r, lock_r, gap_exposed_dev=False):
        return pd.DataFrame({
            "entry_time": pd.to_datetime([
                "2018-01-03T12:00:00Z",
                "2025-01-03T12:00:00Z",
            ], utc=True),
            "r_multiple": [dev_r, lock_r],
            "gap_exposed": [gap_exposed_dev, False],
        })

    selected = select_cost_stress_candidates({
        "dev_winner": ledger(0.8, 0.1),
        "dev_second": ledger(0.4, 0.2),
        "lockbox_leak": ledger(50.0, 100.0, gap_exposed_dev=True),
    })
    assert [name for name, _ in selected] == ["dev_winner", "dev_second"]
    assert selected[0][1] == 0.8

def test_analyze_report_integration_uses_lockbox_and_keeps_cost_gate_pending():
    import json
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)

        def make_trades(strategy, monthly_counts):
            rows = []
            for month, count in monthly_counts:
                dates = pd.bdate_range(f"{month}-01", periods=count, freq="B")
                for i, day in enumerate(dates):
                    rows.append({
                        "entry_time": pd.Timestamp(day).tz_localize("UTC") + pd.Timedelta(hours=12),
                        "r_multiple": (0.2 if strategy == "candidate_a" else 0.1) + (i % 3) * 0.02,
                        "gap_exposed": False,
                    })
            return pd.DataFrame(rows)

        dev = [(str(m), 1) for m in pd.period_range("2016-01", "2022-12", freq="M")]
        val = [(str(m), 2) for m in pd.period_range("2023-01", "2024-12", freq="M")]
        lock = [(str(m), 14) for m in pd.period_range("2025-01", "2026-11", freq="M")]
        monthly_counts = dev + val + lock
        make_trades("candidate_a", monthly_counts).to_csv(root / "candidate_a.csv", index=False)
        make_trades("candidate_b", monthly_counts).to_csv(root / "candidate_b.csv", index=False)
        report = {
            "status": "COMPLETED_ICT_INSPIRED_FULL_HISTORY_RESEARCH",
            "range": {"months": 283},
            "strategies": {
                "candidate_a": {"trade_ledger": "candidate_a.csv"},
                "candidate_b": {"trade_ledger": "candidate_b.csv"},
            },
            "top_two_cost_sensitivity": {
                "candidate_a": {
                    "slippage_0_05": {"period_metrics": {"lockbox_2025_2026": {"gap_free": {"expectancy_r": 0.10, "profit_factor": 1.2, "trades": 322}}}},
                    "slippage_0_10": {"period_metrics": {"lockbox_2025_2026": {"gap_free": {"expectancy_r": 0.08, "profit_factor": 1.15, "trades": 322}}}},
                }
            },
        }
        report_path = root / "report.json"
        report_path.write_text(json.dumps(report), encoding="utf-8")
        result = analyze_report(report_path, root, bootstrap_replicates=100, seed=19)
        assert result["status"] == "COMPLETED_ROBUSTNESS_DIAGNOSTICS"
        assert result["methodology"]["pbo_splits"]["splits"] == 70
        assert result["strategies"]["candidate_a"]["lockbox_gap_free"]["trades"] == 322
        assert result["strategies"]["candidate_a"]["cost_adjusted_lockbox_gate"]["status"] == "PASS"
        assert result["strategies"]["candidate_b"]["cost_adjusted_lockbox_gate"]["status"] == "PENDING"

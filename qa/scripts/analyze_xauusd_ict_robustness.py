#!/usr/bin/env python3
"""Post-process fixed ICT candidate ledgers for OOS robustness diagnostics.

Bootstrap CI uses circular five-business-day blocks on gap-free daily R and
trade counts. DSR uses daily weekday returns and a nine-trial expected-maximum
Sharpe adjustment. PBO uses CSCV over eight contiguous monthly slices from
development+validation only (2016-2024); the 2025-2026 lockbox is excluded.
WFE is explicitly defined here as the ratio of mean monthly net R in later
periods to earlier periods; it is a project diagnostic, not a universal WFE
definition. Cost-adjusted lockbox confirmation remains a separate gate.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

NY = "America/New_York"
PERIODS = {
    "historical_context_2003_2015": ("2003-05-01", "2016-01-01"),
    "development_2016_2022": ("2016-01-01", "2023-01-01"),
    "validation_2023_2024": ("2023-01-01", "2025-01-01"),
    "lockbox_2025_2026": ("2025-01-01", "2026-12-01"),
}
PBO_START = "2016-01"
PBO_END = "2024-12"


def _utc(value: str | pd.Timestamp) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    return ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")


def _bool_values(values: pd.Series) -> pd.Series:
    if pd.api.types.is_bool_dtype(values):
        return values.fillna(False)
    return values.fillna(False).astype(str).str.strip().str.lower().isin(
        {"true", "1", "yes", "y"}
    )


def load_trade_ledger(path: Path) -> pd.DataFrame:
    trades = pd.read_csv(path)
    required = {"entry_time", "r_multiple"}
    missing = required - set(trades.columns)
    if missing:
        raise ValueError(f"{path}: missing required trade columns {sorted(missing)}")
    trades = trades.copy()
    trades["entry_time"] = pd.to_datetime(trades["entry_time"], utc=True, errors="raise")
    trades["r_multiple"] = pd.to_numeric(trades["r_multiple"], errors="raise")
    if not np.isfinite(trades["r_multiple"].to_numpy(dtype=float)).all():
        raise ValueError(f"{path}: non-finite R multiple")
    if "gap_exposed" not in trades:
        trades["gap_exposed"] = False
    else:
        trades["gap_exposed"] = _bool_values(trades["gap_exposed"])
    return trades.sort_values("entry_time").reset_index(drop=True)


def period_trades(trades: pd.DataFrame, start: str, end: str, gap_free: bool = True) -> pd.DataFrame:
    lo, hi = _utc(start), _utc(end)
    mask = trades["entry_time"].ge(lo) & trades["entry_time"].lt(hi)
    if gap_free:
        mask &= ~trades["gap_exposed"]
    return trades.loc[mask].sort_values("entry_time").copy()


def trade_metrics(trades: pd.DataFrame) -> dict[str, Any]:
    if trades.empty:
        return {
            "trades": 0, "win_rate": None, "expectancy_r": None,
            "profit_factor": None, "net_r": 0.0, "max_drawdown_r": 0.0,
        }
    r = trades["r_multiple"].to_numpy(dtype=float)
    wins = float(r[r > 0].sum())
    losses = float(-r[r < 0].sum())
    pf = wins / losses if losses > 0 else None
    equity = np.cumsum(r)
    peak = np.maximum.accumulate(np.r_[0.0, equity])[1:]
    dd = equity - peak
    return {
        "trades": int(len(r)),
        "win_rate": float(np.mean(r > 0)),
        "expectancy_r": float(np.mean(r)),
        "profit_factor": float(pf) if pf is not None and math.isfinite(pf) else None,
        "net_r": float(np.sum(r)),
        "max_drawdown_r": float(np.min(dd)) if len(dd) else 0.0,
    }


def daily_business_series(
    trades: pd.DataFrame, start: str, end: str
) -> tuple[np.ndarray, np.ndarray, pd.DatetimeIndex]:
    lo, hi = _utc(start), _utc(end)
    local_start = lo.tz_convert(NY).tz_localize(None).normalize()
    local_end = (hi - pd.Timedelta(nanoseconds=1)).tz_convert(NY).tz_localize(None).normalize()
    days = pd.bdate_range(local_start, local_end, freq="B")
    subset = trades.loc[trades["entry_time"].ge(lo) & trades["entry_time"].lt(hi)].copy()
    if subset.empty:
        return np.zeros(len(days), dtype=float), np.zeros(len(days), dtype=int), days
    subset["ny_day"] = (
        subset["entry_time"].dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()
    )
    grouped = subset.groupby("ny_day")["r_multiple"]
    daily_r = grouped.sum().reindex(days, fill_value=0.0).to_numpy(dtype=float)
    daily_n = grouped.size().reindex(days, fill_value=0).to_numpy(dtype=int)
    return daily_r, daily_n, days


def bootstrap_expectancy_ci(
    daily_r: np.ndarray,
    daily_n: np.ndarray,
    replicates: int = 5000,
    block_business_days: int = 5,
    seed: int = 20261212,
    confidence: float = 0.95,
) -> dict[str, Any]:
    daily_r = np.asarray(daily_r, dtype=float)
    daily_n = np.asarray(daily_n, dtype=int)
    if daily_r.ndim != 1 or daily_n.ndim != 1 or len(daily_r) != len(daily_n):
        raise ValueError("daily_r and daily_n must be equal-length one-dimensional arrays")
    if replicates < 100 or block_business_days < 1:
        raise ValueError("replicates must be >=100 and block length >=1")
    n_days = len(daily_r)
    if n_days == 0 or int(daily_n.sum()) == 0:
        return {"lower": None, "upper": None, "replicates": 0, "method": "circular_moving_block"}
    block = min(block_business_days, n_days)
    n_blocks = int(math.ceil(n_days / block))
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n_days, size=(replicates, n_blocks))
    offsets = np.arange(block, dtype=int)[None, None, :]
    indices = (starts[:, :, None] + offsets) % n_days
    sampled_r = daily_r[indices].sum(axis=(1, 2))
    sampled_n = daily_n[indices].sum(axis=(1, 2))
    valid = sampled_n > 0
    estimates = sampled_r[valid] / sampled_n[valid]
    if not len(estimates):
        return {"lower": None, "upper": None, "replicates": 0, "method": "circular_moving_block"}
    alpha = 1.0 - confidence
    return {
        "lower": float(np.quantile(estimates, alpha / 2)),
        "upper": float(np.quantile(estimates, 1 - alpha / 2)),
        "replicates": int(len(estimates)),
        "method": "circular_moving_block",
        "block_business_days": int(block),
        "confidence": float(confidence),
    }


def deflated_sharpe_ratio(daily_returns: np.ndarray, trials: int = 9) -> dict[str, Any]:
    x = np.asarray(daily_returns, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 30 or trials < 1:
        return {"dsr": None, "sharpe_daily": None, "observations": n, "trials": trials}
    sd = float(np.std(x, ddof=1))
    if not math.isfinite(sd) or sd <= 0:
        return {"dsr": None, "sharpe_daily": None, "observations": n, "trials": trials}
    mean = float(np.mean(x))
    sr = mean / sd
    centered = x - mean
    m2 = float(np.mean(centered ** 2))
    if m2 <= 0:
        return {"dsr": None, "sharpe_daily": sr, "observations": n, "trials": trials}
    skew = float(np.mean(centered ** 3) / (m2 ** 1.5))
    kurtosis = float(np.mean(centered ** 4) / (m2 ** 2))  # raw, not excess kurtosis
    variance_term = 1.0 - skew * sr + ((kurtosis - 1.0) / 4.0) * (sr ** 2)
    if variance_term <= 0 or not math.isfinite(variance_term):
        return {"dsr": None, "sharpe_daily": float(sr), "observations": n, "trials": trials}
    gamma = 0.5772156649015329
    normal = NormalDist()
    z1 = normal.inv_cdf(1.0 - 1.0 / trials) if trials > 1 else 0.0
    z2 = normal.inv_cdf(1.0 - 1.0 / (trials * math.e)) if trials > 1 else 0.0
    expected_max_sr = ((1.0 - gamma) * z1 + gamma * z2) / math.sqrt(n - 1)
    z_score = (sr - expected_max_sr) * math.sqrt(n - 1) / math.sqrt(variance_term)
    dsr = normal.cdf(z_score)
    return {
        "dsr": float(dsr),
        "sharpe_daily": float(sr),
        "expected_max_null_sharpe_daily": float(expected_max_sr),
        "observations": int(n),
        "trials": int(trials),
        "skewness": float(skew),
        "raw_kurtosis": float(kurtosis),
        "assumption": "daily weekday R returns; iid Sharpe standard-error approximation; serial dependence addressed separately by block-bootstrap CI",
    }


def monthly_net_r(trades: pd.DataFrame, start_month: str, end_month: str) -> pd.Series:
    months = pd.period_range(start_month, end_month, freq="M")
    if trades.empty:
        return pd.Series(0.0, index=months, dtype=float)
    entry_month = trades["entry_time"].dt.tz_convert("UTC").dt.tz_localize(None).dt.to_period("M")
    sums = trades.assign(month=entry_month).groupby("month")["r_multiple"].sum()
    return sums.reindex(months, fill_value=0.0).astype(float)


def calculate_pbo(monthly_returns: pd.DataFrame, slices: int = 8) -> dict[str, Any]:
    if monthly_returns.shape[1] < 2 or len(monthly_returns) < slices:
        return {"pbo": None, "splits": 0, "method": "CSCV"}
    values = monthly_returns.to_numpy(dtype=float)
    chunks = np.array_split(np.arange(len(values)), slices)
    if any(len(chunk) == 0 for chunk in chunks):
        return {"pbo": None, "splits": 0, "method": "CSCV"}
    n_strategies = values.shape[1]
    lambdas = []
    for selected_chunks in itertools.combinations(range(slices), slices // 2):
        is_idx = np.concatenate([chunks[i] for i in selected_chunks])
        oos_idx = np.concatenate([chunks[i] for i in range(slices) if i not in selected_chunks])
        is_scores = values[is_idx].mean(axis=0)
        best = int(np.argmax(is_scores))
        oos_scores = values[oos_idx].mean(axis=0)
        ranks = pd.Series(oos_scores).rank(method="average", ascending=True).to_numpy()
        omega = float(ranks[best]) / (n_strategies + 1.0)
        lambdas.append(math.log(omega / (1.0 - omega)))
    lam = np.asarray(lambdas, dtype=float)
    return {
        "pbo": float(np.mean(lam < 0.0)),
        "splits": int(len(lam)),
        "slices": int(slices),
        "strategies": int(n_strategies),
        "lambda_median": float(np.median(lam)),
        "method": "CSCV on contiguous monthly blocks; development+validation only; lockbox excluded",
    }


def walk_forward_efficiency(is_monthly: pd.Series, oos_monthly: pd.Series) -> float | None:
    if is_monthly.empty or oos_monthly.empty:
        return None
    denominator = float(is_monthly.mean())
    numerator = float(oos_monthly.mean())
    if not math.isfinite(denominator) or denominator <= 0:
        return None
    return numerator / denominator


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()



def evaluate_cost_adjusted_lockbox_gate(stress: dict[str, Any] | None) -> dict[str, Any]:
    """Evaluate zero-spread slippage gates on lockbox; source BID/ASK remains sensitivity."""
    if not stress:
        return {"status": "PENDING", "reason": "candidate was not selected for Dev+Val cost stress"}
    details = {}
    for scenario_name in ("slippage_0_05", "slippage_0_10"):
        scenario = stress.get(scenario_name)
        period = scenario.get("period_metrics", {}) if isinstance(scenario, dict) else {}
        lockbox = period.get("lockbox_2025_2026", {}) if isinstance(period, dict) else {}
        metrics = lockbox.get("gap_free", {}) if isinstance(lockbox, dict) else {}
        if not metrics or "expectancy_r" not in metrics:
            return {"status": "PENDING", "reason": f"{scenario_name} lockbox gap-free metrics unavailable", "scenarios": details}
        expectancy = metrics.get("expectancy_r")
        pf = metrics.get("profit_factor")
        count = int(metrics.get("trades", 0))
        passed = (
            expectancy is not None and expectancy > 0.05
            and pf is not None and pf * 1.5 > 1.1
            and count >= 300
        )
        details[scenario_name] = {
            "expectancy_r": expectancy, "profit_factor": pf, "trades": count,
            "pf_times_1_5": (pf * 1.5) if pf is not None else None,
            "pass": bool(passed),
        }
    source_sensitivity = {}
    for scenario_name in ("source_bid_ask", "source_bid_ask_slippage_0_05", "source_bid_ask_slippage_0_10"):
        scenario = stress.get(scenario_name)
        period = scenario.get("period_metrics", {}) if isinstance(scenario, dict) else {}
        lockbox = period.get("lockbox_2025_2026", {}) if isinstance(period, dict) else {}
        source_sensitivity[scenario_name] = lockbox.get("gap_free") if isinstance(lockbox, dict) else None
    passed = all(item["pass"] for item in details.values())
    return {
        "status": "PASS" if passed else "FAIL",
        "reason": "both 0.05 and 0.10 zero-spread slippage scenarios must clear expectancy, PF, and OOS trade-count gates",
        "scenarios": details,
        "source_bid_ask_sensitivity_not_primary_gate": source_sensitivity,
    }


def analyze_report(
    report_path: Path,
    trades_dir: Path | None = None,
    bootstrap_replicates: int = 5000,
    block_business_days: int = 5,
    seed: int = 20261212,
) -> dict[str, Any]:
    report_path = report_path.resolve()
    trades_dir = (trades_dir or report_path.parent).resolve()
    report_bytes = report_path.read_bytes()
    report = json.loads(report_bytes)
    strategy_defs = report.get("strategies", {})
    if not strategy_defs:
        raise ValueError("ICT report has no strategies")
    ledgers: dict[str, pd.DataFrame] = {}
    ledger_hashes: dict[str, str] = {}
    for name, details in strategy_defs.items():
        ledger_name = details.get("trade_ledger")
        if not ledger_name:
            raise ValueError(f"{name}: report does not identify a trade ledger")
        path = trades_dir / ledger_name
        if not path.is_file():
            raise FileNotFoundError(f"{name}: trade ledger not found: {path}")
        ledgers[name] = load_trade_ledger(path)
        ledger_hashes[name] = _sha256(path)

    # PBO uses only development + validation months; the lockbox is never used
    # for candidate selection or PBO estimation.
    pbo_matrix = {}
    for name, trades in ledgers.items():
        devval = period_trades(trades, "2016-01-01", "2025-01-01", gap_free=True)
        pbo_matrix[name] = monthly_net_r(devval, PBO_START, PBO_END)
    pbo = calculate_pbo(pd.DataFrame(pbo_matrix))
    results: dict[str, Any] = {}
    for index, (name, trades) in enumerate(ledgers.items()):
        period_results: dict[str, Any] = {}
        for period_name, (start, end) in PERIODS.items():
            all_period = period_trades(trades, start, end, gap_free=False)
            clean_period = period_trades(trades, start, end, gap_free=True)
            period_results[period_name] = {
                "all_trades": trade_metrics(all_period),
                "gap_free_trades": trade_metrics(clean_period),
            }

        lockbox = period_trades(trades, *PERIODS["lockbox_2025_2026"], gap_free=True)
        daily_r, daily_n, days = daily_business_series(
            lockbox, *PERIODS["lockbox_2025_2026"]
        )
        ci = bootstrap_expectancy_ci(
            daily_r, daily_n, replicates=bootstrap_replicates,
            block_business_days=block_business_days,
            seed=seed + index * 101,
        )
        dsr = deflated_sharpe_ratio(daily_r, trials=len(ledgers))
        dev = monthly_net_r(period_trades(trades, *PERIODS["development_2016_2022"], gap_free=True), "2016-01", "2022-12")
        val = monthly_net_r(period_trades(trades, *PERIODS["validation_2023_2024"], gap_free=True), "2023-01", "2024-12")
        lock = monthly_net_r(lockbox, "2025-01", "2026-11")
        dev_to_val = walk_forward_efficiency(dev, val)
        val_to_lock = walk_forward_efficiency(val, lock)
        lock_metrics = trade_metrics(lockbox)
        gates = {
            "lockbox_expectancy_gt_0_05R": (
                lock_metrics["expectancy_r"] is not None and lock_metrics["expectancy_r"] > 0.05
            ),
            "lockbox_bootstrap_ci_lower_gt_0": ci["lower"] is not None and ci["lower"] > 0,
            "lockbox_pf_times_1_5_gt_1_1": (
                lock_metrics["profit_factor"] is not None and lock_metrics["profit_factor"] * 1.5 > 1.1
            ),
            "lockbox_dsr_ge_0_95": dsr["dsr"] is not None and dsr["dsr"] >= 0.95,
            "pbo_le_0_25": pbo["pbo"] is not None and pbo["pbo"] <= 0.25,
            "wfe_validation_vs_development_ge_0_5": dev_to_val is not None and dev_to_val >= 0.5,
            "wfe_lockbox_vs_validation_ge_0_5": val_to_lock is not None and val_to_lock >= 0.5,
            "lockbox_gap_free_trades_ge_300": lock_metrics["trades"] >= 300,
        }
        results[name] = {
            "periods": period_results,
            "lockbox_gap_free": {
                **lock_metrics,
                "bootstrap_expectancy_ci_95": ci,
                "daily_deflated_sharpe_ratio": dsr,
                "business_days_in_series": int(len(days)),
            },
            "walk_forward_efficiency": {
                "validation_vs_development_monthly_net_r": dev_to_val,
                "lockbox_vs_validation_monthly_net_r": val_to_lock,
                "definition": "mean monthly net R in OOS divided by mean monthly net R in preceding IS period; null when IS mean <=0",
            },
            "gates": gates,
            "all_statistical_gates_pass": bool(all(gates.values())),
            "cost_adjusted_lockbox_gate": evaluate_cost_adjusted_lockbox_gate(report.get("top_two_cost_sensitivity", {}).get(name)),
            "overall_candidate_gate_pass": bool(all(gates.values()) and evaluate_cost_adjusted_lockbox_gate(report.get("top_two_cost_sensitivity", {}).get(name)).get("status") == "PASS"),
            "trade_ledger_sha256": ledger_hashes[name],
        }

    return {
        "status": "COMPLETED_ROBUSTNESS_DIAGNOSTICS",
        "source_ict_report": str(report_path),
        "source_ict_report_sha256": hashlib.sha256(report_bytes).hexdigest(),
        "source_ict_report_status": report.get("status"),
        "range": report.get("range"),
        "methodology": {
            "bootstrap": f"{bootstrap_replicates} circular moving-block replicates; {block_business_days} NY business-day blocks; gap-exposed trades excluded from inference",
            "dsr": "daily weekday R series including zero-trade weekdays; nine-trial expected-maximum Sharpe adjustment; iid Sharpe SE approximation",
            "pbo": pbo["method"],
            "pbo_splits": pbo,
            "wfe": "project-defined monthly net-R transfer ratio; chronological Dev->Val and Val->Lockbox",
            "lockbox": "2025-01-01 through 2026-12-01 UTC-exclusive; excluded from PBO",
        },
        "strategies": results,
        "interpretation": "Statistical diagnostics use zero-spread base ledgers and gap-free trades. For the two candidates selected on Dev+Val only, zero-spread 0.05/0.10 slippage is evaluated on the chronological lockbox; source BID/ASK variants are reported as sensitivity. No strategy is approved by this script alone.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--trades-dir", type=Path, default=None)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bootstrap-replicates", type=int, default=5000)
    parser.add_argument("--block-business-days", type=int, default=5)
    parser.add_argument("--seed", type=int, default=20261212)
    args = parser.parse_args()
    result = analyze_report(
        args.report, args.trades_dir, args.bootstrap_replicates,
        args.block_business_days, args.seed,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "pbo": result["methodology"]["pbo_splits"],
        "strategies": {
            name: {
                "lockbox": data["lockbox_gap_free"],
                "gates": data["gates"],
                "all_statistical_gates_pass": data["all_statistical_gates_pass"],
            }
            for name, data in result["strategies"].items()
        },
        "output": str(args.output),
    }, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

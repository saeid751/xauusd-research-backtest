#!/usr/bin/env python3
"""DEV-only block-bootstrap and cost-stress analysis for PA portfolio outputs."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

SPLITS = {
    "DEV": ("2016-01-01", "2022-12-31"),
    "VAL": ("2023-01-01", "2024-12-31"),
}
COSTS_R = (0.05, 0.10, 0.20)
MIN_INFERENTIAL_TRADES = 300

def holm_adjust(p_values: np.ndarray) -> np.ndarray:
    p = np.asarray(p_values, dtype=float)
    n = len(p)
    order = np.argsort(p)
    adjusted = np.empty(n, dtype=float)
    running = 0.0
    for rank, idx in enumerate(order):
        value = min(1.0, (n - rank) * p[idx])
        running = max(running, value)
        adjusted[idx] = running
    return adjusted

def moving_block_indices(n_days: int, block: int, reps: int, rng: np.random.Generator) -> np.ndarray:
    blocks = int(np.ceil(n_days / block))
    starts = rng.integers(0, n_days, size=(reps, blocks))
    offsets = np.arange(block)
    idx = (starts[:, :, None] + offsets[None, None, :]) % n_days
    return idx.reshape(reps, -1)[:, :n_days]

def block_bootstrap_mean(daily_r: np.ndarray, daily_n: np.ndarray, reps: int = 2000,
                         block: int = 5, seed: int = 20261230) -> dict:
    if len(daily_r) != len(daily_n) or len(daily_r) == 0:
        raise ValueError("INVALID_DAILY_SERIES")
    trades = float(daily_n.sum())
    if trades <= 0:
        return {"mean_r": None, "ci95_low": None, "ci95_high": None, "p_one_sided": 1.0}
    observed = float(daily_r.sum() / trades)
    rng = np.random.default_rng(seed)
    indices = moving_block_indices(len(daily_r), block, reps, rng)
    sampled_n = daily_n[indices].sum(axis=1)
    sampled_r = daily_r[indices].sum(axis=1)
    valid = sampled_n > 0
    boot = sampled_r[valid] / sampled_n[valid]
    # Center daily PnL under the null of zero mean R per trade.
    centered = daily_r - observed * daily_n
    null_stat = centered[indices][valid].sum(axis=1) / sampled_n[valid]
    p = (1.0 + float((null_stat >= observed).sum())) / (1.0 + len(null_stat))
    return {
        "mean_r": observed,
        "ci95_low": float(np.quantile(boot, 0.025)),
        "ci95_high": float(np.quantile(boot, 0.975)),
        "p_one_sided": p,
    }

def spread_cost_r_per_trade(g: pd.DataFrame, spread_points: float,
                          point_value_usd_per_lot: float, contract_size_oz: float) -> np.ndarray:
    if spread_points < 0 or point_value_usd_per_lot < 0 or contract_size_oz <= 0:
        raise ValueError("INVALID_SPREAD_COST_INPUT")
    risk = g.risk_price.to_numpy(float)
    if np.any(~np.isfinite(risk)) or np.any(risk <= 0):
        raise ValueError("INVALID_RISK_PRICE_FOR_SPREAD_COST")
    return (spread_points * point_value_usd_per_lot) / (contract_size_oz * risk)

def group_stats(g: pd.DataFrame, cost: float = 0.0) -> dict:
    r = g.pnl_r.to_numpy(float) - cost
    gains = r[r > 0].sum()
    losses = -r[r < 0].sum()
    return {
        "n": int(len(r)),
        "mean_r": float(r.mean()) if len(r) else None,
        "profit_factor": float(gains / losses) if losses > 0 else (float("inf") if gains > 0 else None),
    }

def analyze(trades: pd.DataFrame, metrics: pd.DataFrame, reps: int = 2000, block: int = 5,
            spread_points: float | None = None, point_value_usd_per_lot: float = 1.0,
            contract_size_oz: float = 100.0) -> pd.DataFrame:
    rows = []
    family_targets = sorted(set(zip(metrics.family.astype(str), metrics.target_r.astype(float))))
    pvals = []
    spread_pvals = []
    for family, target in family_targets:
        record = {"family": family, "target_r": target}
        split_data = {}
        for split, (start, end) in SPLITS.items():
            g = trades[(trades.family == family) & (trades.target_r == target) & (trades.split == split)].copy()
            spread_net = None
            base = metrics[(metrics.family == family) & (metrics.target_r == target) & (metrics.split == split)]
            base_row = base.iloc[0].to_dict() if len(base) else {}
            record[f"{split.lower()}_trades"] = int(base_row.get("trades", len(g)))
            record[f"{split.lower()}_mean_r"] = base_row.get("mean_r")
            record[f"{split.lower()}_pf"] = base_row.get("profit_factor")
            record[f"{split.lower()}_maxdd_r"] = base_row.get("max_drawdown_r")
            for cost in COSTS_R:
                cs = group_stats(g, cost)
                key = f"{split.lower()}_mean_net_{cost:.2f}R"
                record[key] = cs["mean_r"]
                record[f"{split.lower()}_pf_net_{cost:.2f}R"] = cs["profit_factor"]
            if spread_points is not None:
                if len(g):
                    sc = spread_cost_r_per_trade(g, spread_points, point_value_usd_per_lot, contract_size_oz)
                    spread_net = g.pnl_r.to_numpy(float) - sc
                    gains = spread_net[spread_net > 0].sum()
                    losses = -spread_net[spread_net < 0].sum()
                    record[f"{split.lower()}_spread_snapshot_avg_cost_R"] = float(sc.mean())
                    record[f"{split.lower()}_spread_snapshot_mean_net_R"] = float(spread_net.mean())
                    record[f"{split.lower()}_spread_snapshot_pf_net"] = float(gains / losses) if losses > 0 else (float("inf") if gains > 0 else None)
                else:
                    record[f"{split.lower()}_spread_snapshot_avg_cost_R"] = None
                    record[f"{split.lower()}_spread_snapshot_mean_net_R"] = None
                    record[f"{split.lower()}_spread_snapshot_pf_net"] = None
            if split == "DEV":
                days = pd.date_range(start, end, freq="B")
                daily = g.groupby("new_york_day").pnl_r.agg(["sum", "count"])
                daily_r = daily["sum"].reindex(days.strftime("%Y-%m-%d"), fill_value=0.0).to_numpy(float)
                daily_n = daily["count"].reindex(days.strftime("%Y-%m-%d"), fill_value=0).to_numpy(float)
                stat = block_bootstrap_mean(daily_r, daily_n, reps=reps, block=block,
                                            seed=20261230 + len(rows))
                eligible = int(record.get("dev_trades", 0)) >= MIN_INFERENTIAL_TRADES
                record.update({
                    "dev_inference_eligible": bool(eligible),
                    "dev_block_bootstrap_ci95_low": stat["ci95_low"],
                    "dev_block_bootstrap_ci95_high": stat["ci95_high"],
                    "dev_p_one_sided": stat["p_one_sided"] if eligible else 1.0,
                })
                pvals.append(record["dev_p_one_sided"])
                if spread_points is not None:
                    if spread_net is None:
                        net_daily_r = np.zeros(len(days), dtype=float)
                        net_daily_n = np.zeros(len(days), dtype=float)
                    else:
                        net_daily = g.assign(_spread_net=spread_net).groupby("new_york_day")["_spread_net"].agg(["sum", "count"])
                        net_daily_r = net_daily["sum"].reindex(days.strftime("%Y-%m-%d"), fill_value=0.0).to_numpy(float)
                        net_daily_n = net_daily["count"].reindex(days.strftime("%Y-%m-%d"), fill_value=0).to_numpy(float)
                    net_stat = block_bootstrap_mean(net_daily_r, net_daily_n, reps=reps, block=block,
                                                    seed=20261230 + len(rows) + 100000)
                    record.update({
                        "dev_spread_snapshot_inference_eligible": bool(eligible),
                        "dev_spread_snapshot_ci95_low": net_stat["ci95_low"],
                        "dev_spread_snapshot_ci95_high": net_stat["ci95_high"],
                        "dev_spread_snapshot_p_one_sided": net_stat["p_one_sided"] if eligible else 1.0,
                    })
                    spread_pvals.append(record["dev_spread_snapshot_p_one_sided"])
        dev_n = record.get("dev_trades", 0)
        dev_mean = record.get("dev_mean_r")
        dev_pf = record.get("dev_pf")
        record["dev_screen_flag"] = bool(dev_n >= 300 and dev_mean is not None and dev_mean > 0 and dev_pf is not None and dev_pf > 1)
        rows.append(record)
    adjusted = holm_adjust(np.asarray(pvals, dtype=float))
    for row, p_adj in zip(rows, adjusted):
        row["dev_holm_adjusted_p"] = float(p_adj)
        row["dev_holm_significant"] = bool(row.get("dev_inference_eligible", False) and p_adj < 0.05 and row.get("dev_mean_r") is not None and row["dev_mean_r"] > 0)
    if spread_points is not None:
        adjusted_spread = holm_adjust(np.asarray(spread_pvals, dtype=float))
        for row, p_adj in zip(rows, adjusted_spread):
            net_mean = row.get("dev_spread_snapshot_mean_net_R")
            net_pf = row.get("dev_spread_snapshot_pf_net")
            eligible = bool(row.get("dev_spread_snapshot_inference_eligible", False))
            row["dev_spread_snapshot_holm_adjusted_p"] = float(p_adj)
            row["dev_spread_snapshot_holm_significant"] = bool(
                eligible and p_adj < 0.05 and net_mean is not None and net_mean > 0
            )
            row["dev_spread_snapshot_screen_flag"] = bool(
                eligible and net_mean is not None and net_mean > 0 and net_pf is not None and net_pf > 1
            )
    return pd.DataFrame(rows)

def read_trade_csv(path: Path) -> pd.DataFrame:
    """Read a trade export, treating a zero-byte file as a valid zero-trade result."""
    required = ["family", "target_r", "split", "new_york_day", "pnl_r", "risk_price"]
    if path.stat().st_size == 0:
        return pd.DataFrame(columns=required)
    try:
        frame = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=required)
    if frame.empty and not len(frame.columns):
        return pd.DataFrame(columns=required)
    return frame


def run(trades_path: Path, metrics_path: Path, out: Path, reps: int = 2000, block: int = 5,
        extra_trades: list[Path] | None = None, extra_metrics: list[Path] | None = None,
        spread_points: float | None = None, point_value_usd_per_lot: float = 1.0,
        contract_size_oz: float = 100.0) -> dict:
    trade_frames = [read_trade_csv(trades_path)] + [read_trade_csv(p) for p in (extra_trades or [])]
    metric_frames = [pd.read_csv(metrics_path)] + [pd.read_csv(p) for p in (extra_metrics or [])]
    trades = pd.concat(trade_frames, ignore_index=True)
    metrics = pd.concat(metric_frames, ignore_index=True)
    out.mkdir(parents=True, exist_ok=True)
    result = analyze(trades, metrics, reps=reps, block=block, spread_points=spread_points,
                     point_value_usd_per_lot=point_value_usd_per_lot, contract_size_oz=contract_size_oz)
    result.to_csv(out / "statistical_review.csv", index=False)
    dev_flags = result[result.dev_screen_flag].sort_values("dev_mean_r", ascending=False)
    holm = result[result.dev_holm_significant]
    val_top = result.sort_values("val_mean_r", ascending=False).head(5)
    lines = [
        "# Price Action Batch — Statistical Review",
        "",
        f"- Candidate family/target tests: {len(result)}",
        f"- DEV-only simple screen flags (n>=300, mean R>0, PF>1): {len(dev_flags)}",
        f"- DEV-only Holm-adjusted p<0.05 among n>={MIN_INFERENTIAL_TRADES} eligible hypotheses: {len(holm)}",
        f"- Under-{MIN_INFERENTIAL_TRADES}-trade hypotheses are exploratory only and assigned p=1 before Holm adjustment.",
        f"- Bootstrap: {reps} moving-block resamples, {block} business-day block length; seed 20261230.",
        f"- P-values are one-sided tests of positive mean R; hypotheses with fewer than {MIN_INFERENTIAL_TRADES} DEV trades are ineligible and assigned p=1.0; Holm correction is applied across all {len(result)} DEV family/target tests.",
        "- VAL is descriptive holdout only and was not used for candidate selection.",
        "- Costs are stress scenarios in R per trade (0.05R, 0.10R, 0.20R), not broker-calibrated fees.",
        "",
        "## DEV-only screen candidates",
        "",
        "| Family | TP | DEV n | DEV mean R | DEV PF | Holm p (one-sided) | DEV 95% block CI |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in dev_flags.iterrows():
        ci = f"[{r.dev_block_bootstrap_ci95_low:.3f}, {r.dev_block_bootstrap_ci95_high:.3f}]"
        lines.append(f"| {r.family} | {r.target_r:.0f}R | {r.dev_trades} | {r.dev_mean_r:.3f} | {r.dev_pf:.3f} | {r.dev_holm_adjusted_p:.4f} | {ci} |")
    lines += [
        "",
        "## VAL descriptive leaders",
        "",
        "| Family | TP | VAL n | VAL mean R | VAL PF |",
        "|---|---:|---:|---:|---:|",
    ]
    for _, r in val_top.iterrows():
        lines.append(f"| {r.family} | {r.target_r:.0f}R | {r.val_trades} | {r.val_mean_r:.3f} | {r.val_pf:.3f} |")
    lines += [
        "",
        "## Cost stress for DEV-Holm-significant hypotheses",
        "",
        "| Family | TP | VAL gross mean R | VAL PF | VAL net 0.05R | VAL net 0.10R | VAL net 0.20R |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in holm.iterrows():
        lines.append(f"| {r.family} | {r.target_r:.0f}R | {r.val_mean_r:.3f} | {r.val_pf:.3f} | {r['val_mean_net_0.05R']:.3f} | {r['val_mean_net_0.10R']:.3f} | {r['val_mean_net_0.20R']:.3f} |")
    if spread_points is not None:
        spread_holm = result[result["dev_spread_snapshot_holm_significant"]]
        spread_flags = result[result["dev_spread_snapshot_screen_flag"]].sort_values("dev_spread_snapshot_mean_net_R", ascending=False)
        lines += [
            "",
            "## Snapshot-cost adjusted DEV inference",
            "",
            f"- Scenario: {spread_points:g} points; point value: {point_value_usd_per_lot:g} USD per point per lot; contract size: {contract_size_oz:g} oz per lot; swap=0.",
            "- This is a fixed-spread snapshot sensitivity, not a timestamp-aligned historical replay. The M1 archive spread field may be a per-bar minimum; real-tick Bid/Ask history is required for exact execution costs.",
            f"- DEV net simple flags (n>=300, net mean R>0, net PF>1): {len(spread_flags)}.",
            f"- DEV net Holm-significant hypotheses: {len(spread_holm)}.",
            "",
            "| Family | TP | DEV n | DEV net mean R | DEV net PF | Net Holm p | VAL net mean R | VAL net PF |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for _, r in spread_flags.iterrows():
            lines.append(f"| {r.family} | {r.target_r:.0f}R | {r.dev_trades} | {r.get('dev_spread_snapshot_mean_net_R', float('nan')):.3f} | {r.get('dev_spread_snapshot_pf_net', float('nan')):.3f} | {r.get('dev_spread_snapshot_holm_adjusted_p', float('nan')):.4f} | {r.get('val_spread_snapshot_mean_net_R', float('nan')):.3f} | {r.get('val_spread_snapshot_pf_net', float('nan')):.3f} |")
    lines += [
        "",
        "## Interpretation",
        "",
        f"This is a first-pass dependent-day moving-block bootstrap and Holm correction across the {len(result)} family/target DEV hypotheses. It does not replace Romano–Wolf stepdown, nested walk-forward, Deflated Sharpe, PBO, WFE or lockbox validation. No strategy is approved by this report.",
    ]
    (out / "STATISTICAL_REVIEW.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"tests": len(result), "dev_flags": int(result.dev_screen_flag.sum()),
            "holm_significant": int(result.dev_holm_significant.sum()),
            "report": str(out / "STATISTICAL_REVIEW.md")}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trades", required=True)
    ap.add_argument("--metrics", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=2000)
    ap.add_argument("--block", type=int, default=5)
    ap.add_argument("--extra-trades", action="append", default=[], help="Additional trades CSV, e.g. Brooks EXP0002")
    ap.add_argument("--extra-metrics", action="append", default=[], help="Additional metrics CSV matching each extra trades CSV")
    ap.add_argument("--spread-points", type=float, default=None)
    ap.add_argument("--point-value-usd-per-lot", type=float, default=1.0)
    ap.add_argument("--contract-size-oz", type=float, default=100.0)
    a = ap.parse_args()
    if len(a.extra_trades) != len(a.extra_metrics):
        ap.error("Each --extra-trades requires a matching --extra-metrics")
    print(run(Path(a.trades), Path(a.metrics), Path(a.out), reps=a.reps, block=a.block,
              extra_trades=[Path(x) for x in a.extra_trades],
              extra_metrics=[Path(x) for x in a.extra_metrics],
              spread_points=a.spread_points,
              point_value_usd_per_lot=a.point_value_usd_per_lot,
              contract_size_oz=a.contract_size_oz))

if __name__ == "__main__":
    main()

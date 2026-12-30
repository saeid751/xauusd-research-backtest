#!/usr/bin/env python3
"""Rolling-origin, DEV-only method-selection walk-forward on precomputed trades."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

FOLDS = [(2017, 2018), (2018, 2019), (2019, 2020), (2020, 2021), (2021, 2022)]

def summarize(g: pd.DataFrame) -> dict:
    if g.empty:
        return {"trades": 0, "mean_r": None, "median_r": None, "win_rate": None,
                "profit_factor": None, "total_r": 0.0, "max_drawdown_r": None}
    r = g.sort_values("entry_time_utc").pnl_r.to_numpy(float)
    gains = r[r > 0].sum()
    losses = -r[r < 0].sum()
    eq = np.cumsum(r)
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    return {
        "trades": int(len(r)),
        "mean_r": float(r.mean()),
        "median_r": float(np.median(r)),
        "win_rate": float((r > 0).mean()),
        "profit_factor": float(gains / losses) if losses > 0 else (float("inf") if gains > 0 else None),
        "total_r": float(r.sum()),
        "max_drawdown_r": float((eq - peak).min()),
    }

def run(trades_paths: list[Path], out: Path, min_train_trades: int = 200) -> dict:
    frames = [pd.read_csv(p) for p in trades_paths]
    trades = pd.concat(frames, ignore_index=True)
    trades = trades[trades.split == "DEV"].copy()
    years = pd.to_datetime(trades.new_york_day).dt.year
    trades["year"] = years
    candidates = sorted(set(zip(trades.family.astype(str), trades.target_r.astype(float))))
    results = []
    for train_end, test_year in FOLDS:
        train = trades[(trades.year >= 2016) & (trades.year <= train_end)]
        test = trades[trades.year == test_year]
        ranked = []
        for family, target in candidates:
            g = train[(train.family == family) & (train.target_r == target)]
            s = summarize(g)
            if s["trades"] >= min_train_trades and s["mean_r"] is not None and s["mean_r"] > 0 and s["profit_factor"] is not None and s["profit_factor"] > 1:
                ranked.append((family, target, s))
        if not ranked:
            results.append({
                "train_start": 2016, "train_end": train_end, "test_year": test_year,
                "selected_family": None, "selected_target_r": None,
                "train_trades": 0, "train_mean_r": None, "train_pf": None,
                "test_trades": 0, "test_mean_r": None, "test_pf": None,
                "test_net_0.05R": None, "test_net_0.10R": None, "mean_r_wfe_proxy": None,
            })
            continue
        ranked.sort(key=lambda x: (x[2]["mean_r"], x[2]["profit_factor"], x[2]["trades"]), reverse=True)
        family, target, train_s = ranked[0]
        test_g = test[(test.family == family) & (test.target_r == target)]
        test_s = summarize(test_g)
        results.append({
            "train_start": 2016, "train_end": train_end, "test_year": test_year,
            "selected_family": family, "selected_target_r": target,
            "train_trades": train_s["trades"], "train_mean_r": train_s["mean_r"],
            "train_pf": train_s["profit_factor"],
            "test_trades": test_s["trades"], "test_mean_r": test_s["mean_r"],
            "test_pf": test_s["profit_factor"],
            "test_total_r": test_s["total_r"], "test_max_drawdown_r": test_s["max_drawdown_r"],
            "test_net_0.05R": None if test_s["mean_r"] is None else test_s["mean_r"] - 0.05,
            "test_net_0.10R": None if test_s["mean_r"] is None else test_s["mean_r"] - 0.10,
            "mean_r_wfe_proxy": None if not train_s["mean_r"] else (test_s["mean_r"] / train_s["mean_r"] if test_s["mean_r"] is not None else None),
        })
    result = pd.DataFrame(results)
    out.mkdir(parents=True, exist_ok=True)
    result.to_csv(out / "nested_walkforward.csv", index=False)
    selected = result[result.selected_family.notna()]
    positive = int((selected.test_mean_r > 0).sum())
    positive_cost = int((selected["test_net_0.05R"] > 0).sum())
    counts = selected.groupby("selected_family").size().sort_values(ascending=False)
    lines = [
        "# Plan A — DEV-only Rolling-Origin Method Selection",
        "",
        "- Five rolling-origin folds; each test year is strictly later than its training window.",
        f"- Minimum training trades per candidate: {min_train_trades}.",
        "- Selection rule: among candidates with positive training mean R and PF>1, choose the highest training mean R; tie-break by PF and trade count.",
        "- DEV only. VAL 2023–2024 and 2025+ lockbox are not used.",
        "- This tests family/target selection stability; it does not tune signal parameters or replace a fully nested bar-level walk-forward.",
        "",
        f"- Folds with a selected candidate: {len(selected)}/5.",
        f"- Selected candidate had positive next-year gross mean in {positive}/{len(selected)} folds.",
        f"- Selected candidate remained positive after 0.05R stress in {positive_cost}/{len(selected)} folds.",
        "",
        "| Train through | Test year | Selected family | TP | Train n | Train mean R | Train PF | Test n | Test mean R | Test PF | Test net 0.05R | Mean-R WFE proxy |",
        "|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in result.iterrows():
        fam = r.selected_family if pd.notna(r.selected_family) else "NONE"
        vals = [r.train_trades, r.train_mean_r, r.train_pf, r.test_trades, r.test_mean_r, r.test_pf, r.get("test_net_0.05R"), r.mean_r_wfe_proxy]
        def fmt(x, digits=3):
            return "NA" if pd.isna(x) else f"{x:.{digits}f}" if isinstance(x,(float,np.floating)) else str(int(x))
        lines.append(f"| {r.train_end} | {r.test_year} | {fam} | {fmt(r.selected_target_r,0)} | {fmt(r.train_trades,0)} | {fmt(r.train_mean_r)} | {fmt(r.train_pf)} | {fmt(r.test_trades,0)} | {fmt(r.test_mean_r)} | {fmt(r.test_pf)} | {fmt(r.get('test_net_0.05R'))} | {fmt(r.mean_r_wfe_proxy)} |")
    lines += ["", "## Selection frequency", ""]
    for family, n in counts.items():
        lines.append(f"- {family}: selected in {n} fold(s)")
    lines += ["", "The Mean-R WFE proxy is the test-year mean R divided by training mean R; it is not a full equity-curve walk-forward efficiency measure. No strategy approval is implied. Five annual folds are a limited stability check; cross-family selection, residual dependence, cost calibration and lockbox validation remain material."]
    (out / "NESTED_WALKFORWARD_REVIEW.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    return {"folds":len(result),"selected_folds":len(selected),"positive_oos":positive,"positive_after_0_05R":positive_cost}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--trades",required=True)
    ap.add_argument("--extra-trades",action="append",default=[])
    ap.add_argument("--out",required=True)
    ap.add_argument("--min-train-trades",type=int,default=200)
    a=ap.parse_args()
    print(run([Path(a.trades)]+[Path(x) for x in a.extra_trades],Path(a.out),a.min_train_trades))

if __name__=="__main__":
    main()

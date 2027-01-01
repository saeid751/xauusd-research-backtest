#!/usr/bin/env python3
"""Summarize XAUUSD_o Fibonacci confluence backtest outputs (pooled PF/DD + verdict)."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("C:/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd")
OUT = ROOT / "reports/freebuff/xauusd_o_fib_confluence_full_history_20270102"


def stats(g: pd.DataFrame, split: str) -> dict:
    r = g["result_r"].to_numpy(float)
    n = len(r)
    if n == 0:
        return {}
    wins = r[r > 0]
    losses = r[r < 0]
    gw = float(wins.sum()); gl = float(-losses.sum())
    sd = float(r.std(ddof=1)) if n > 1 else np.nan
    ci = 1.96 * sd / math.sqrt(n) if n > 1 and sd > 0 else np.nan
    srt = g.sort_values("entry_ts")
    cum = np.cumsum(srt["result_r"].to_numpy(float))
    peak = np.maximum.accumulate(cum)
    return {
        "split": split, "n_trades": int(n),
        "n_buys": int((g["direction"] == "UP").sum()),
        "n_sells": int((g["direction"] == "DOWN").sum()),
        "win_rate": float((r > 0).mean()),
        "net_R": float(r.sum()),
        "expectancy_R": float(r.mean()),
        "profit_factor": float(gw / gl) if gl > 0 else np.nan,
        "maxdd_R": float(np.max(peak - cum)),
        "ci95_lo_R": float(r.mean() - ci) if np.isfinite(ci) else np.nan,
        "ci95_hi_R": float(r.mean() + ci) if np.isfinite(ci) else np.nan,
        "mean_win_R": float(wins.mean()) if len(wins) else np.nan,
        "median_win_R": float(np.median(wins)) if len(wins) else np.nan,
        "mean_loss_R": float(losses.mean()) if len(losses) else np.nan,
        "median_loss_R": float(np.median(losses)) if len(losses) else np.nan,
        "avg_MAE_R": float(g["mae_r"].mean()),
        "avg_MFE_R": float(g["mfe_r"].mean()),
        "tp_hit_rate": float((g["exit_reason"] == "TP").mean()),
        "sl_rate": float((g["exit_reason"] == "SL").mean()),
        "time_exit_rate": float((g["exit_reason"] == "TIME").mean()),
    }


def main() -> int:
    tr = pd.read_csv(OUT / "trades_raw.csv.gz", compression="gzip")
    tr["entry_ts"] = pd.to_datetime(tr["entry_time"])
    tol_best = json.loads((OUT / "selected_tolerance.json").read_text())["selected_tolerance_atr"]
    print("trades", len(tr), "best tol", tol_best)

    rows = []
    for (cls, tol, tp), g in tr.groupby(["cluster_class", "tol_atr", "target_r"]):
        rows.append({**stats(g, "FULL"), "cluster_class": cls, "tol_atr": tol, "target_r": tp})
        for sp in ["DEV", "VAL", "HOLDOUT"]:
            gs = g[g["split"] == sp]
            rows.append({**stats(gs, sp), "cluster_class": cls, "tol_atr": tol, "target_r": tp})
    pooled = pd.DataFrame(rows)
    pooled.to_csv(OUT / "pooled_results.csv", index=False)

    # pooled by TF for selected tolerance & strong
    tf_rows = []
    sel = tr[(tr["tol_atr"] == tol_best) & (tr["cluster_class"] == "MULTI_STRONG")]
    for (tf, tp), g in sel.groupby(["tf", "target_r"]):
        tf_rows.append({**stats(g, "FULL"), "tf": tf, "target_r": tp, "tol_atr": tol_best})
        for sp in ["DEV", "VAL", "HOLDOUT"]:
            tf_rows.append({**stats(g[g["split"] == sp], sp), "tf": tf, "target_r": tp, "tol_atr": tol_best})
    tf_df = pd.DataFrame(tf_rows)
    tf_df.to_csv(OUT / "results_by_tf_selected.csv", index=False)

    # best / worst from per-group trade_summary at selected tolerance, strong
    ts = pd.read_csv(OUT / "trade_summary.csv")
    s = ts[(ts["cluster_class"] == "MULTI_STRONG") & (ts["tol_atr"] == tol_best)]
    bw_rows = []
    for (split, tp), g in s.groupby(["split", "target_r"]):
        g = g[g["n_trades"] >= 20]
        if len(g) == 0:
            continue
        g = g.sort_values("expectancy_R", ascending=False)
        for _, r in pd.concat([g.head(10), g.tail(10)]).iterrows():
            rr = r.to_dict()
            rr["rank_group"] = "BEST" if rr["expectancy_R"] >= 0 else "WORST"
            bw_rows.append(rr)
    bw = pd.DataFrame(bw_rows).sort_values(["split", "target_r", "expectancy_R"], ascending=[True, True, False])
    bw.to_csv(OUT / "best_worst_full.csv", index=False)

    # rejected reasons
    rej = pd.read_csv(OUT / "rejected_signals.csv")
    rej_sum = rej.groupby(["tf", "reason"]).size().reset_index(name="count")
    rej_sum.to_csv(OUT / "rejected_reason_summary.csv", index=False)

    # verdict gates on MULTI_STRONG selected tolerance, pooled across TF/wave/dir
    verdict = {}
    for sp in ["DEV", "VAL", "HOLDOUT"]:
        g = sel[sel["split"] == sp]
        st = stats(g, sp)
        verdict[sp] = st
    # validation gate: OOS requires >=300 trades, expectancy>0.05R, CI95 lower>0, PF>1; use VAL (pre-holdout)
    val = verdict["VAL"]
    gate = {
        "n_oos_val": val.get("n_trades", 0),
        "expectancy_val_R": val.get("expectancy_R"),
        "ci95_lo_val_R": val.get("ci95_lo_R"),
        "profit_factor_val": val.get("profit_factor"),
        "gate_min_300_trades": bool(val.get("n_trades", 0) >= 300),
        "gate_expectancy_gt_0.05R": bool((val.get("expectancy_R") or -1) > 0.05),
        "gate_ci95_lo_positive": bool((val.get("ci95_lo_R") or -1) > 0),
        "gate_pf_gt_1": bool((val.get("profit_factor") or 0) > 1),
    }
    gate["ALL_GATES_PASSED"] = all(gate[k] for k in [
        "gate_min_300_trades", "gate_expectancy_gt_0.05R", "gate_ci95_lo_positive", "gate_pf_gt_1"])
    findings = {
        "task": "EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102",
        "symbol": "XAUUSD_o",
        "selected_tolerance_atr": tol_best,
        "trades_total": int(len(tr)),
        "events_total": int(pd.read_csv(OUT / "confluence_events.csv").shape[0]),
        "pooled_strong_selected": verdict,
        "validation_gate": gate,
        "note": "HOLDOUT is reported once and is NOT used to select parameters; DEV/VAL negative -> no validated edge.",
    }
    (OUT / "key_findings.json").write_text(json.dumps(findings, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nPooled strong selected tol", tol_best)
    print(pooled[(pooled.cluster_class == "MULTI_STRONG") & (pooled.tol_atr == tol_best)][
        ["split", "target_r", "n_trades", "win_rate", "net_R", "expectancy_R", "profit_factor",
         "maxdd_R", "ci95_lo_R", "ci95_hi_R", "avg_MAE_R", "avg_MFE_R"]].round(4).to_string(index=False))
    print("\nGATE", json.dumps(gate, indent=2))
    print("\nRejected reasons")
    print(rej.groupby("reason").size().sort_values(ascending=False).head(10))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

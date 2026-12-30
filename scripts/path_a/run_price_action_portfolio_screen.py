#!/usr/bin/env python3
"""Portfolio-level execution screen for independent price-action families.

Uses M5 signals, confirmed M5 swing invalidation, next-observed M1 entry and
the shared Plan A risk/exit simulator. This is provisional BID-only research,
not a profitability approval.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np
import pandas as pd

from scripts.path_a.run_independent_hypothesis_screen import load_source, resample, build_signals
from scripts.path_a.run_brooks_price_action_study import (
    SPLITS, TARGETS_R, atr_series, confirmed_pivots, simulate_candidate, summarize
)

def build_execution_signals(m5: pd.DataFrame) -> tuple[list[dict], dict]:
    atr = atr_series(m5)
    _, _, last_hi, last_lo = confirmed_pivots(m5)
    families = build_signals(m5)
    out = []
    counts = {}
    atr_values = atr.to_numpy(dtype=float)
    index_values = m5.index
    for family, series in families.items():
        count = 0
        values = series.to_numpy(dtype=np.int8)
        for i in np.flatnonzero(values):
            direction = int(values[i])
            ts = index_values[i]
            a = float(atr_values[i]) if np.isfinite(atr_values[i]) else np.nan
            stop = last_lo[i] if direction == 1 else last_hi[i]
            if not np.isfinite(a) or a <= 0 or not np.isfinite(stop):
                continue
            out.append({
                "family": family,
                "tag": family,
                "direction": direction,
                "signal_time": ts,
                "signal_close_time": ts + pd.Timedelta(minutes=5),
                "atr": a,
                "structural_stop": float(stop),
                "h1_regime": 9,
                "m15_structure": 0,
            })
            count += 1
        counts[family] = count
    out.sort(key=lambda x: (x["signal_close_time"], x["family"], x["direction"]))
    return out, {"m5_bars": len(m5), "families": len(families),
                 "eligible_signals_with_confirmed_swing": len(out),
                 "signals_by_family": counts}

def validate_trades(trades: pd.DataFrame) -> dict:
    if trades.empty:
        return {"trades": 0, "violations": []}
    violations = []
    entry = pd.to_datetime(trades.entry_time_utc, utc=True)
    signal_close = pd.to_datetime(trades.signal_time_utc, utc=True) + pd.Timedelta(minutes=5)
    exit_time = pd.to_datetime(trades.exit_time_utc, utc=True)
    if (entry < signal_close).any():
        violations.append("ENTRY_BEFORE_SIGNAL_CLOSE")
    ratio = trades.risk_price / trades.atr_m5
    if ((ratio < 0.5 - 1e-9) | (ratio > 2.0 + 1e-9)).any():
        violations.append("STOP_ATR_RANGE")
    ny = entry.dt.tz_convert("America/New_York")
    if not (((ny.dt.hour >= 2) & (ny.dt.hour < 5)) | ((ny.dt.hour >= 7) & (ny.dt.hour < 10))).all():
        violations.append("OFF_SESSION_ENTRY")
    exit_ny = exit_time.dt.tz_convert("America/New_York")
    if ((exit_ny.dt.hour > 16) | ((exit_ny.dt.hour == 16) & (exit_ny.dt.minute > 0))).any():
        violations.append("EXIT_AFTER_1600_ET")
    if (exit_time >= pd.to_datetime(trades.split.map(lambda s: SPLITS[s][1]), utc=True)).any():
        violations.append("EXIT_OUTSIDE_SPLIT")
    group_cols = ["split", "family", "target_r"]
    for _, g in trades.assign(_entry=entry, _exit=exit_time, _day=ny.dt.date.astype(str)).groupby(group_cols):
        g = g.sort_values("_entry")
        if len(g) > 1 and (g._entry.iloc[1:].reset_index(drop=True) <= g._exit.iloc[:-1].reset_index(drop=True)).any():
            violations.append("OVERLAPPING_POSITIONS")
        daily = g.groupby("_day").agg(n=("pnl_r", "size"), r=("pnl_r", "sum"))
        if (daily.n > 2).any():
            violations.append("MORE_THAN_TWO_TRADES_PER_DAY")
        if (daily.r < -2.0 - 1e-8).any():
            violations.append("DAILY_LOSS_BELOW_MINUS_2R")
    return {"trades": len(trades), "violations": sorted(set(violations))}

def run(source: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    m1, source_audit = load_source(source)
    m5 = resample(m1, "5min")
    signals, signal_audit = build_execution_signals(m5)
    all_trades, all_equity, metrics = [], [], []
    signals_by_family = {
        family: [s for s in signals if s["family"] == family]
        for family in sorted({s["family"] for s in signals})
    }
    for family, family_signals in signals_by_family.items():
        for target in TARGETS_R:
            for split in SPLITS:
                trades, equity = simulate_candidate(m1, family_signals, family, target, split)
                all_trades.extend(trades)
                all_equity.extend(equity)
                metrics.append(summarize(trades, split, family, target))
    trades_df = pd.DataFrame(all_trades)
    equity_df = pd.DataFrame(all_equity)
    metrics_df = pd.DataFrame(metrics)
    qa = validate_trades(trades_df)
    if qa["violations"]:
        raise RuntimeError("TRADE_QA_FAILED:" + ",".join(qa["violations"]))
    trades_df.to_csv(out / "trades.csv", index=False)
    equity_df.to_csv(out / "equity_curve.csv", index=False)
    metrics_df.to_csv(out / "metrics.csv", index=False)
    audit = {
        "status": "COMPLETED_PROVISIONAL_PA_PORTFOLIO_SCREEN",
        "symbol": "LiteFinance XAUUSD_l",
        "source_side": "BID_ONLY",
        "source_audit": {k: v for k, v in source_audit.items() if k != "files"},
        "signal_audit": signal_audit,
        "splits": SPLITS,
        "timeframe": "M5 signals; M1 execution",
        "targets_R": list(TARGETS_R),
        "risk_per_trade": 0.005,
        "stop": "last confirmed M5 swing; reject outside 0.5-2.0 causal M5 ATR",
        "execution_controls": {
            "one_position_per_candidate": True, "max_trades_per_new_york_day": 2,
            "daily_stop_R": -2.0, "sessions": ["02:00-05:00", "07:00-10:00 America/New_York"],
            "end_of_day": "16:00 America/New_York", "same_M1_bar_collision": "STOP_FIRST"
        },
        "trade_qa": qa,
        "costs_included": False,
        "news_exclusion_applied": False,
        "ask_available": False,
        "lockbox_2025_plus_used": False,
        "multiple_testing_correction": False,
        "nested_walk_forward": False,
        "interpretation": "Portfolio-level provisional screen for independent M5 price-action hypotheses. BID-only zero-spread proxy; no profitability approval.",
        "limitations": [
            "Signals are OHLC operational proxies; discretionary method schools are not reproduced in full.",
            "BID-only input; no independent ASK fills, spread, commission, slippage, swap or latency.",
            "NFP/CPI/FOMC news exclusion not applied.",
            "No nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.",
            "M1 OHLC cannot reveal true tick order; same-bar SL/TP collisions use stop-first."
        ]
    }
    (out / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    (out / "README.md").write_text(
        "# Independent price-action portfolio screen\n\n"
        "M5 signals, confirmed structural swing stops and M1 execution. "
        "Provisional BID-only research; not a profitability approval. See audit.json.\n",
        encoding="utf-8"
    )
    return audit

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    result = run(Path(args.source), Path(args.out))
    print(json.dumps({
        "status": result["status"],
        "trades": result["trade_qa"]["trades"],
        "families": result["signal_audit"]["families"],
        "violations": result["trade_qa"]["violations"]
    }, indent=2))

if __name__ == "__main__":
    main()

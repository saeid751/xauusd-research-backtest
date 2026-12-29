#!/usr/bin/env python3
"""Replay Plan B's frozen 767 M30->M5->M1 chains with two M1 stop anchors.

This is a sensitivity experiment, not a strategy-selection or profitability claim.
The source is the already verified LiteFinance XAUUSD_l BID M1 archive.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.path_b.portfolio_simulator import PortfolioConfig, simulate_portfolio
from scripts.path_b.run_strict_confluence_portfolio import load_m1, metrics


def parse_pivots(value):
    try:
        values = np.asarray([float(x) for x in str(value).split(";")], dtype=float)
    except (TypeError, ValueError):
        return np.asarray([], dtype=float)
    return values[np.isfinite(values)]


def latest_protective_swing(pivots, direction):
    """Last local low for LONG or last local high for SHORT in confirmed pivots."""
    p = np.asarray(pivots, dtype=float)
    if len(p) < 3 or not np.isfinite(p).all():
        return None
    candidates = []
    # The input pivots are already right-bar-confirmed; a first/last pivot
    # can therefore be a valid swing endpoint with one adjacent pivot.
    for i, value in enumerate(p):
        neighbors = []
        if i > 0:
            neighbors.append(p[i - 1])
        if i + 1 < len(p):
            neighbors.append(p[i + 1])
        if not neighbors:
            continue
        if direction == "LONG" and all(value < other for other in neighbors):
            candidates.append(float(value))
        elif direction == "SHORT" and all(value > other for other in neighbors):
            candidates.append(float(value))
    return candidates[-1] if candidates else None


def apply_stop_policy(events, policy):
    """Return policy-specific events and explicit skips; never invent a fallback stop."""
    out = events.copy()
    skipped = []
    if policy == "pattern_extreme":
        out["stop_anchor_policy"] = policy
        return out, skipped
    if policy != "latest_protective_swing":
        raise ValueError(f"Unknown stop policy: {policy}")

    keep = []
    anchors = []
    for idx, row in out.iterrows():
        pivots = parse_pivots(row.get("pivot_prices"))
        anchor = latest_protective_swing(pivots, str(row.get("direction", "")))
        label = str(row.get("candidate_id", idx))
        if anchor is None:
            skipped.append({
                "candidate_id": label,
                "reason": "NO_CONFIRMED_PROTECTIVE_SWING",
                "stop_anchor_policy": policy,
            })
            continue
        keep.append(idx)
        anchors.append((idx, f"{anchor:.10f}"))
    out = out.loc[keep].copy()
    anchor_map = dict(anchors)
    out["pivot_prices"] = [anchor_map[i] for i in out.index]
    out["stop_anchor_policy"] = policy
    return out, skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", type=Path, required=True,
                    help="strict_confluence_767.csv from the frozen replay artifact")
    ap.add_argument("--m1-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--archive-sha256", required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    events = pd.read_csv(args.events, low_memory=False)
    required = {"candidate_id", "split", "direction", "breakout_time",
                "timeframe", "pivot_prices", "atr"}
    missing = required - set(events.columns)
    if missing:
        raise SystemExit(f"EVENT_COLUMNS_MISSING: {sorted(missing)}")
    split_counts = events.split.value_counts().to_dict()
    if len(events) != 767 or split_counts != {"DEV": 596, "VAL": 171}:
        raise SystemExit(f"FROZEN_CHAIN_UNIVERSE_MISMATCH: rows={len(events)} splits={split_counts}")
    if set(events.timeframe.astype(str)) != {"M1"}:
        raise SystemExit("EXPECTED_M1_TRIGGER_EVENTS_ONLY")

    m1, source_manifest, duplicate_audit = load_m1(args.m1_dir)
    all_trades, all_skips, summaries = [], [], []
    policies = ("pattern_extreme", "latest_protective_swing")
    tp_grid = (1.0, 2.0, 3.0)

    for split in ("DEV", "VAL"):
        split_events = events.loc[events.split.eq(split)].copy()
        for policy in policies:
            policy_events, policy_skips = apply_stop_policy(split_events, policy)
            for tp_r in tp_grid:
                cfg = PortfolioConfig(
                    buffer_atr=0.25,
                    tp_r=tp_r,
                    max_hold_m1_bars=240,
                    max_trades_per_ny_day=2,
                    daily_stop_r=-2.0,
                    entry_delay_seconds=180,
                    close_hour_ny=16,
                    min_stop_atr=0.5,
                    max_stop_atr=2.0,
                )
                trades, skips = simulate_portfolio(policy_events, m1, cfg)
                for row in trades:
                    row.update({"split": split, "tp_r": tp_r,
                                "stop_anchor_policy": policy})
                for row in skips:
                    row.update({"split": split, "tp_r": tp_r,
                                "stop_anchor_policy": policy})
                for row in policy_skips:
                    all_skips.append({**row, "split": split, "tp_r": tp_r})
                if trades:
                    td = pd.DataFrame(trades)
                    if int(td.groupby("ny_entry_date").size().max()) > 2:
                        raise SystemExit(f"DAILY_CAP_FAILURE: {split}/{policy}/TP{tp_r}")
                summaries.append({
                    "split": split,
                    "stop_anchor_policy": policy,
                    "tp_r": tp_r,
                    "input_chains": int(len(split_events)),
                    "eligible_after_anchor": int(len(policy_events)),
                    **metrics(trades),
                    "skipped_signals": int(len(skips) + len(policy_skips)),
                    "skip_reasons": json.dumps(
                        pd.Series([x["reason"] for x in skips + policy_skips]).value_counts().to_dict(),
                        sort_keys=True,
                    ),
                    "stop_contract": "M1 structural anchor +/- 0.25 M1 ATR; accept 0.5-2.0 M1 ATR",
                    "account_contract": "one global position; max 2 trades/NY day; daily stop -2R; forced exit 16:00 NY",
                    "execution_model": "single-BID OHLC; next M1 open; stop-first; gap-aware",
                })
                all_trades.extend(trades)
                all_skips.extend([{**x, "split": split, "tp_r": tp_r,
                                   "stop_anchor_policy": policy} for x in skips])

    pd.DataFrame(summaries).to_csv(args.out / "stop_anchor_sensitivity_summary.csv", index=False)
    pd.DataFrame(all_trades).to_csv(args.out / "stop_anchor_sensitivity_trades.csv", index=False)
    pd.DataFrame(all_skips).to_csv(args.out / "stop_anchor_sensitivity_skips.csv", index=False)
    audit = {
        "status": "COMPLETED_STOP_ANCHOR_SENSITIVITY",
        "source_symbol": "LiteFinance XAUUSD_l",
        "source_side": "BID only",
        "source_archive_sha256": args.archive_sha256,
        "source_months_loaded": len(source_manifest),
        "source_m1_rows": len(m1),
        "source_duplicate_audit": duplicate_audit,
        "frozen_chain_count": len(events),
        "split_counts": split_counts,
        "policies": list(policies),
        "tp_grid_R": list(tp_grid),
        "stop_distance_gate": "0.5-2.0 M1 ATR inclusive; no widening",
        "latest_protective_swing_scope": (
            "Last local directional pivot among the event's confirmed pattern pivots; "
            "not a fresh scan of every M1 swing formed after pattern confirmation."
        ),
        "account_limits": {
            "one_global_position": True,
            "max_trades_per_ny_day": 2,
            "daily_stop_R": -2.0,
            "forced_exit_new_york": "16:00",
        },
        "lockbox_2025_plus_used": False,
        "ask_available": False,
        "spread_slippage_commission_swap_modelled": False,
        "nested_walk_forward": False,
        "multiple_testing_correction": False,
        "profitability_claim": False,
        "interpretation": (
            "Compare stop-anchor eligibility and account-level trade counts. "
            "Do not select a policy or TP from VAL; this is a targeted sensitivity test, "
            "not a validated edge."
        ),
    }
    (args.out / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    (args.out / "README.md").write_text(
        "# Plan B stop-anchor sensitivity\n\n"
        "Compares the existing pattern-extreme stop with the last directional local swing "
        "inside the event's confirmed pattern-pivot list (not a full post-pattern M1 swing scan). "
        "Both retain the same 0.5-2.0 M1 ATR risk gate, 0.25 ATR buffer, account-wide "
        "position lock, two-trade NY-day cap, -2R daily stop and 16:00 NY exit. "
        "Single-BID proxy only; no profitability claim. Do not select from VAL.\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": audit["status"],
        "source_m1_rows": len(m1),
        "frozen_chains": len(events),
        "summaries": summaries,
        "output_dir": str(args.out),
    }, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Controlled before/after replay of the frozen 767-chain universe.

Only the M1 ATR input is repriced: the baseline keeps the ATR snapshot stored
in the frozen chain artifact; the corrected run recalculates ATR(14) from the
M1 breakout candle, which is known at that candle's close. Candidate identity,
timestamps, pivots, split membership, and account rules remain unchanged.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.path_b.discover_litefinance_classic_swing_patterns import atr
from scripts.path_b.portfolio_simulator import PortfolioConfig, simulate_portfolio
from scripts.path_b.run_strict_confluence_portfolio import load_m1, metrics

FROZEN_RUN_ID = 52575867967
FROZEN_ARTIFACT_NAME = "path-b-strict-confluence-portfolio-20261229"
FROZEN_CHAINS_SHA256 = "98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def recalculate_event_time_atr(chains: pd.DataFrame, m1: pd.DataFrame) -> pd.DataFrame:
    required = {"m1_breakout_time", "atr", "candidate_id"}
    missing = required - set(chains.columns)
    if missing:
        raise ValueError(f"Frozen chains missing columns: {sorted(missing)}")
    if "timestamp" not in m1 or not m1.timestamp.is_monotonic_increasing:
        raise ValueError("M1 source must be timestamp-sorted")
    if m1.timestamp.duplicated().any():
        raise ValueError("M1 source timestamps must be unique")

    out = chains.copy()
    event_times = pd.to_datetime(out["m1_breakout_time"], utc=True, errors="coerce")
    if event_times.isna().any():
        raise ValueError("Frozen chain contains invalid M1 breakout timestamps")
    indices = pd.Index(m1["timestamp"]).get_indexer(event_times)
    if (indices < 0).any():
        missing_times = event_times.iloc[np.flatnonzero(indices < 0)].astype(str).tolist()
        raise ValueError(f"M1 breakout bars missing from raw source: {missing_times[:10]}")

    atr_values = atr(m1)
    event_atr = atr_values[indices]
    if not np.isfinite(event_atr).all() or (event_atr <= 0).any():
        raise ValueError("Non-finite or non-positive event-time ATR at frozen breakout")
    out["atr_confirmation_snapshot"] = pd.to_numeric(out["atr"], errors="coerce")
    if out["atr_confirmation_snapshot"].isna().any() or (out["atr_confirmation_snapshot"] <= 0).any():
        raise ValueError("Frozen baseline ATR contains invalid values")
    out["atr"] = event_atr
    out["atr_index"] = indices.astype(int)
    out["atr_time"] = event_times.astype(str)
    out["atr_definition"] = "M1 ATR(14), SMA of True Range, breakout candle close"
    return out


def validate_frozen_universe(chains: pd.DataFrame) -> dict:
    expected = {"DEV": 596, "VAL": 171}
    if len(chains) != 767:
        raise SystemExit(f"FROZEN_UNIVERSE_ROW_COUNT_MISMATCH: {len(chains)}")
    counts = chains["split"].value_counts().to_dict()
    if counts != expected:
        raise SystemExit(f"FROZEN_UNIVERSE_SPLIT_MISMATCH: {counts}")
    if chains["candidate_id"].isna().any() or chains["candidate_id"].duplicated().any():
        raise SystemExit("FROZEN_UNIVERSE_CANDIDATE_ID_NOT_UNIQUE")
    for col in ("m30_known_at", "m5_breakout_time", "m5_known_at", "m1_breakout_time",
                "m1_known_at", "entry_time"):
        chains[col] = pd.to_datetime(chains[col], utc=True, errors="coerce")
        if chains[col].isna().any():
            raise SystemExit(f"INVALID_CHAIN_TIMESTAMP: {col}")
    if not (chains["m30_known_at"] <= chains["m5_breakout_time"]).all():
        raise SystemExit("M30_CAUSALITY_FAILURE")
    if not (chains["m5_known_at"] <= chains["m1_breakout_time"]).all():
        raise SystemExit("M5_CAUSALITY_FAILURE")
    if not ((chains["m5_breakout_time"] - chains["m30_known_at"]).dt.total_seconds() <= 1800).all():
        raise SystemExit("M30_FRESHNESS_FAILURE")
    if not ((chains["m1_breakout_time"] - chains["m5_known_at"]).dt.total_seconds() <= 300).all():
        raise SystemExit("M5_FRESHNESS_FAILURE")
    expected_entry = chains["m1_breakout_time"] + pd.Timedelta(minutes=1)
    if not (chains["entry_time"] == expected_entry).all():
        raise SystemExit("ENTRY_TIME_NOT_NEXT_M1_BAR")
    if (chains["entry_time"] >= pd.Timestamp("2025-01-01", tz="UTC")).any():
        raise SystemExit("LOCKBOX_LEAKAGE")
    return counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chains", type=Path, required=True)
    ap.add_argument("--m1-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--archive-sha256", required=True)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    if sha256(args.chains) != FROZEN_CHAINS_SHA256:
        raise SystemExit("FROZEN_CHAIN_ARTIFACT_SHA256_MISMATCH")
    chains = pd.read_csv(args.chains, low_memory=False)
    split_counts = validate_frozen_universe(chains)
    m1, source_manifest, duplicate_audit = load_m1(args.m1_dir)
    corrected = recalculate_event_time_atr(chains, m1)

    if len(corrected) != 767 or corrected.candidate_id.tolist() != chains.candidate_id.tolist():
        raise SystemExit("CORRECTED_CHAIN_UNIVERSE_CHANGED")
    if not (corrected.atr_time == corrected.m1_breakout_time.astype(str)).all():
        raise SystemExit("ATR_TIMESTAMP_ALIGNMENT_FAILURE")

    corrected["atr_change_ratio"] = corrected["atr"] / corrected["atr_confirmation_snapshot"]
    corrected["atr_change_abs"] = corrected["atr"] - corrected["atr_confirmation_snapshot"]
    corrected.to_csv(args.out / "frozen_confluence_767_event_time_atr.csv", index=False)

    (args.out / "m1_source_manifest_2016_2024.json").write_text(
        json.dumps({
            "status": "PASS",
            "source_symbol": "LiteFinance XAUUSD_l",
            "source_price_side": "BID",
            "months": len(source_manifest),
            "rows": len(m1),
            "first_utc": m1.timestamp.iloc[0].isoformat(),
            "last_utc": m1.timestamp.iloc[-1].isoformat(),
            "archive_sha256": args.archive_sha256,
            "records": source_manifest,
            "cross_month_duplicate_audit": duplicate_audit,
        }, indent=2), encoding="utf-8"
    )

    all_trades, all_skips, summaries = [], [], []
    for atr_version in ("confirmation_atr_baseline", "breakout_bar_atr_corrected"):
        base_events = chains.copy()
        if atr_version == "breakout_bar_atr_corrected":
            base_events = corrected.copy()
        base_events["breakout_time"] = pd.to_datetime(base_events["m1_breakout_time"], utc=True)
        base_events["timeframe"] = "M1"
        for split in ("DEV", "VAL"):
            split_events = base_events.loc[base_events.split.eq(split)].copy()
            for tp_r in (1.0, 2.0, 3.0):
                cfg = PortfolioConfig(
                    buffer_atr=0.25, tp_r=tp_r, max_hold_m1_bars=240,
                    max_trades_per_ny_day=2, daily_stop_r=-2.0,
                    entry_delay_seconds=180, close_hour_ny=16,
                    min_stop_atr=0.5, max_stop_atr=2.0,
                )
                trades, skips = simulate_portfolio(split_events, m1, cfg)
                for row in trades:
                    row.update({"split": split, "tp_r": tp_r, "atr_version": atr_version})
                for row in skips:
                    row.update({"split": split, "tp_r": tp_r, "atr_version": atr_version})
                summary = {
                    "atr_version": atr_version,
                    "split": split,
                    "tp_r": tp_r,
                    "input_signals": int(len(split_events)),
                    **metrics(trades),
                    "skipped_signals": int(len(skips)),
                    "skip_reasons": json.dumps(
                        pd.Series([x["reason"] for x in skips]).value_counts().to_dict(),
                        sort_keys=True,
                    ),
                    "execution_model": "single-BID OHLC; next M1 open; stop-first; gap-aware",
                    "stop_contract": "M1 structural pivot +/- 0.25 ATR buffer; accept only 0.5-2.0 M1 ATR risk distance",
                    "account_contract": "one global position; max 2 trades/NY day; stop new entries after realized -2R; exit at 16:00 NY",
                }
                summaries.append(summary)
                all_trades.extend(trades)
                all_skips.extend(skips)

    pd.DataFrame(all_trades).to_csv(args.out / "portfolio_trades_before_after.csv", index=False)
    pd.DataFrame(all_skips).to_csv(args.out / "portfolio_skips_before_after.csv", index=False)
    pd.DataFrame(summaries).to_csv(args.out / "portfolio_summary_before_after.csv", index=False)

    ratio = corrected["atr_change_ratio"].to_numpy(float)
    audit = {
        "status": "COMPLETED_CONTROLLED_REPLAY",
        "frozen_chain_artifact_run_id": FROZEN_RUN_ID,
        "frozen_chain_artifact_name": FROZEN_ARTIFACT_NAME,
        "frozen_chain_csv_sha256": FROZEN_CHAINS_SHA256,
        "frozen_chain_rows": len(chains),
        "split_counts": split_counts,
        "candidate_universe_changed": False,
        "m1_rows": len(m1),
        "m1_months": len(source_manifest),
        "archive_sha256": args.archive_sha256,
        "atr_definition": "M1 ATR(14) using simple rolling mean of True Range, sampled on the M1 breakout candle and known at its close",
        "atr_snapshot_baseline": "Original ATR stored on the frozen M1 event (pivot-confirmation snapshot)",
        "atr_corrected": "Recalculated ATR from raw M1 OHLC at m1_breakout_time",
        "atr_changed_rows": int((corrected.atr_change_abs.abs() > 1e-12).sum()),
        "atr_ratio_median": float(np.median(ratio)),
        "atr_ratio_p05": float(np.quantile(ratio, 0.05)),
        "atr_ratio_p95": float(np.quantile(ratio, 0.95)),
        "lockbox_2025_plus_used": False,
        "bid_only": True,
        "ask_reconstructed": False,
        "spread_slippage_commission_swap_modelled": False,
        "profitability_claim": False,
        "limitations": [
            "BID-only OHLC is not broker-realistic long/short execution.",
            "No ASK, spread, slippage, commission, swap, tick-level path, or partial fills.",
            "VAL is descriptive holdout only; do not select a TP from VAL.",
            "No nested walk-forward, bootstrap confidence intervals, DSR, PBO, WFE, or multiple-testing correction.",
            "Risk is reported in R; 0.5% position sizing and account-currency conversion are not applied.",
            "The frozen candidate universe is held fixed to isolate ATR timing; this is not a fresh detector-universe comparison.",
        ],
        "cross_month_duplicate_audit": duplicate_audit,
    }
    (args.out / "run_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": audit["status"],
        "frozen_chain_rows": len(chains),
        "split_counts": split_counts,
        "m1_rows": len(m1),
        "atr_changed_rows": audit["atr_changed_rows"],
        "atr_ratio_median": audit["atr_ratio_median"],
        "summaries": summaries,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

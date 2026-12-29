#!/usr/bin/env python3
"""Replay frozen M30->M5->M1 confluence signals through one account-wide M1 simulator.

This is a BID-only OHLC research proxy. It does not reconstruct ASK fills,
spread, slippage, commissions, swap, or broker execution.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.path_b.causal_confluence import build_causal_m30_m5_m1
from scripts.path_b.portfolio_simulator import PortfolioConfig, simulate_portfolio


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_m1(source_dir: Path) -> tuple[pd.DataFrame, list[dict]]:
    frames = []
    manifest = []
    expected = [f"M1_{y}_{m:02d}.csv" for y in range(2016, 2025) for m in range(1, 13)]
    for name in expected:
        path = source_dir / name
        if not path.is_file():
            raise SystemExit(f"SOURCE_MONTH_MISSING: {name}")
        raw = pd.read_csv(path, usecols=["time", "open", "high", "low", "close"])
        epoch = pd.to_numeric(raw["time"], errors="coerce")
        if epoch.isna().any():
            raise SystemExit(f"INVALID_EPOCH_SECONDS: {name}")
        ts = pd.to_datetime(epoch, unit="s", utc=True, errors="coerce")
        if ts.isna().any():
            raise SystemExit(f"INVALID_TIMESTAMP: {name}")
        x = pd.DataFrame({"timestamp": ts})
        for col in ("open", "high", "low", "close"):
            x[col] = pd.to_numeric(raw[col], errors="coerce")
        arr = x[["open", "high", "low", "close"]].to_numpy(dtype=float)
        if not np.isfinite(arr).all():
            raise SystemExit(f"NONFINITE_OHLC: {name}")
        valid = (
            (x.high >= x[["open", "close", "low"]].max(axis=1))
            & (x.low <= x[["open", "close", "high"]].min(axis=1))
            & (x.low > 0)
        )
        if not valid.all():
            raise SystemExit(f"INVALID_OHLC_ROWS: {name} count={int((~valid).sum())}")
        if x.timestamp.duplicated().any() or not x.timestamp.is_monotonic_increasing:
            raise SystemExit(f"DUPLICATE_OR_NONMONOTONIC_TIMESTAMPS: {name}")
        if x.empty:
            raise SystemExit(f"EMPTY_MONTH: {name}")
        x["source_file"] = name
        frames.append(x)
        manifest.append({
            "source_file": name,
            "source_bytes": path.stat().st_size,
            "source_sha256": sha256(path),
            "rows": len(x),
            "first_utc": x.timestamp.iloc[0].isoformat(),
            "last_utc": x.timestamp.iloc[-1].isoformat(),
        })
    m1 = pd.concat(frames, ignore_index=True)
    m1 = m1.sort_values(["timestamp", "source_file"], kind="stable").reset_index(drop=True)
    dup_mask = m1.timestamp.duplicated(keep=False)
    duplicate_groups = []
    conflicting_groups = []
    if dup_mask.any():
        for ts, group in m1.loc[dup_mask].groupby("timestamp", sort=True):
            record = {
                "timestamp_utc": ts.isoformat(),
                "source_files": sorted(group.source_file.unique().tolist()),
                "copies": int(len(group)),
            }
            if any(group[col].nunique(dropna=False) > 1 for col in ("open", "high", "low", "close")):
                conflicting_groups.append(record)
            else:
                duplicate_groups.append(record)
    if conflicting_groups:
        raise SystemExit(
            "CONFLICTING_CROSS_MONTH_DUPLICATES: "
            + json.dumps(conflicting_groups[:20], ensure_ascii=False)
        )
    duplicate_audit = {
        "identical_duplicate_timestamp_groups": len(duplicate_groups),
        "identical_duplicate_excess_rows": int(sum(x["copies"] - 1 for x in duplicate_groups)),
        "conflicting_duplicate_timestamp_groups": len(conflicting_groups),
        "examples": duplicate_groups[:20],
        "policy": "Deduplicate only cross-month timestamp copies with identical OHLC; original monthly files remain unchanged.",
    }
    m1 = m1.drop_duplicates("timestamp", keep="first").reset_index(drop=True)
    if not m1.timestamp.is_monotonic_increasing or m1.timestamp.duplicated().any():
        raise SystemExit("CANONICAL_M1_NOT_MONOTONIC_OR_NOT_UNIQUE")
    return m1, manifest, duplicate_audit


def metrics(trades: list[dict]) -> dict:
    if not trades:
        return {
            "trades": 0, "win_rate": None, "expectancy_R": None,
            "profit_factor": None, "total_R": 0.0, "max_drawdown_R": 0.0,
            "max_trades_per_ny_day": 0, "max_daily_realized_R": None,
            "min_daily_realized_R": None,
        }
    d = pd.DataFrame(trades)
    r = d["R"].astype(float)
    wins = float(r[r > 0].sum())
    losses = float(r[r < 0].sum())
    curve = r.cumsum()
    drawdown = curve - curve.cummax().clip(lower=0)
    daily = d.groupby("ny_entry_date").agg(
        trades=("R", "size"), realized_R=("R", "sum")
    )
    return {
        "trades": int(len(d)),
        "win_rate": float((r > 0).mean()),
        "expectancy_R": float(r.mean()),
        "profit_factor": float(wins / abs(losses)) if losses < 0 else None,
        "total_R": float(r.sum()),
        "max_drawdown_R": float(drawdown.min()),
        "max_trades_per_ny_day": int(daily.trades.max()),
        "max_daily_realized_R": float(daily.realized_R.max()),
        "min_daily_realized_R": float(daily.realized_R.min()),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", type=Path, required=True)
    ap.add_argument("--m1-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--archive-sha256", default=None)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    usecols = [
        "pattern", "direction", "timeframe", "split", "pivot_prices",
        "breakout_found", "breakout_time", "atr", "quality_heuristic",
    ]
    events = pd.read_csv(args.events, usecols=usecols, low_memory=False)
    chains = build_causal_m30_m5_m1(events, max_m30_age="30min", max_m5_age="5min")
    split_counts = chains["split"].value_counts().to_dict()
    if len(chains) != 767 or split_counts != {"DEV": 596, "VAL": 171}:
        raise SystemExit(
            f"FROZEN_CONFLUENCE_UNIVERSE_MISMATCH: rows={len(chains)} splits={split_counts}"
        )
    if not (chains.m30_age_minutes <= 30).all() or not (chains.m5_age_minutes <= 5).all():
        raise SystemExit("FRESHNESS_GATE_FAILURE")
    if not (chains.m30_known_at <= chains.m5_breakout_time).all():
        raise SystemExit("M30_LOOKAHEAD")
    if not (chains.m5_known_at <= chains.m1_breakout_time).all():
        raise SystemExit("M5_LOOKAHEAD")
    if (pd.to_datetime(chains.entry_time, utc=True) >= pd.Timestamp("2025-01-01", tz="UTC")).any():
        raise SystemExit("LOCKBOX_LEAKAGE")
    chains.to_csv(args.out / "strict_confluence_767.csv", index=False)

    m1, source_manifest, duplicate_audit = load_m1(args.m1_dir)
    (args.out / "m1_source_manifest_2016_2024.json").write_text(
        json.dumps({
            "status": "PASS",
            "source_symbol": "LiteFinance XAUUSD_l",
            "source_price_side": "BID",
            "source_time_encoding": "Unix epoch seconds, UTC",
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
    for split in ("DEV", "VAL"):
        split_events = chains.loc[chains.split.eq(split)].copy()
        for tp_r in (1.0, 2.0, 3.0):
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
            trades, skips = simulate_portfolio(split_events, m1, cfg)
            for row in trades:
                row.update({"split": split, "tp_r": tp_r})
            for row in skips:
                row.update({"split": split, "tp_r": tp_r})
            if trades:
                td = pd.DataFrame(trades)
                if int(td.groupby("ny_entry_date").size().max()) > 2:
                    raise SystemExit(f"DAILY_TRADE_CAP_FAILURE: {split} TP{tp_r}")
            summary = {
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
                "stop_contract": "structural pivot +/- 0.25 ATR buffer; accept only 0.5-2.0 ATR risk distance",
                "account_contract": "one global position; max 2 trades/NY day; stop new entries after realized -2R; exit at 16:00 NY",
            }
            summaries.append(summary)
            all_trades.extend(trades)
            all_skips.extend(skips)

    pd.DataFrame(all_trades).to_csv(args.out / "portfolio_trades.csv", index=False)
    pd.DataFrame(all_skips).to_csv(args.out / "portfolio_skips.csv", index=False)
    pd.DataFrame(summaries).to_csv(args.out / "portfolio_summary.csv", index=False)

    audit = {
        "status": "COMPLETED_RESEARCH_PROXY",
        "confluence_rows": len(chains),
        "confluence_split_counts": split_counts,
        "m1_rows": len(m1),
        "m1_months": len(source_manifest),
        "m1_first_utc": m1.timestamp.iloc[0].isoformat(),
        "m1_last_utc": m1.timestamp.iloc[-1].isoformat(),
        "cross_month_duplicate_audit": duplicate_audit,
        "archive_sha256": args.archive_sha256,
        "splits_simulated_independently": ["DEV", "VAL"],
        "tp_grid_R": [1.0, 2.0, 3.0],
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
        ],
    }
    (args.out / "run_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": audit["status"],
        "confluence_rows": len(chains),
        "split_counts": split_counts,
        "m1_rows": len(m1),
        "summaries": summaries,
        "output_dir": str(args.out),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

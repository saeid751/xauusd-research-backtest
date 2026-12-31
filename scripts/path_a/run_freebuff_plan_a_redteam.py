#!/usr/bin/env python3
"""Freebuff runner: Plan A execution-engine red-team + historical spread sensitivity.

Runs the existing PA portfolio baseline, partitions outputs by detected signal family,
audits the source code, and (when exact MT5 SYMBOL_POINT is supplied) revalues the
same baseline trade set using the archived per-M1 spread field.

IMPORTANT:
- This is a local Freebuff runner; it never downloads or edits raw price data.
- Spread revaluation is conditional on the baseline trade list (not a full portfolio
  re-simulation because altered exit times can change later trade eligibility).
- M1 spread-field execution is a proxy, not tick-accurate Bid/Ask execution.
- No point size is guessed. Without --point-size the spread replay is BLOCKED.
- Swap is fixed at 0 per user instruction. Commission/slippage/latency remain excluded.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO = "saeid751/xauusd-research-backtest"
METHOD_ROOT = Path("research_runs/plan_a_price_action/02_METHODS")
OUT_ROOT = Path("research_runs/plan_a_price_action/04_EXECUTION_AUDIT")
BASELINE_SCRIPT = Path("scripts/path_a/run_price_action_portfolio_screen.py")
AUDIT_FILES = [
    Path("scripts/path_a/run_independent_hypothesis_screen.py"),
    BASELINE_SCRIPT,
    Path("scripts/path_a/run_brooks_price_action_study.py"),
    Path("scripts/path_a/analyze_pa_batch_statistics.py"),
    Path("scripts/path_a/run_nested_pa_walkforward.py"),
    Path("scripts/path_a/run_pa_robustness_diagnostics.py"),
]

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")

def discover_methods(root: Path) -> list[dict]:
    rows = []
    for p in sorted(root.iterdir()):
        if not p.is_dir() or not (p.name.startswith("M") or p.name.startswith("PA-")):
            continue
        files = sorted(x for x in p.rglob("*") if x.is_file())
        rows.append({
            "method_folder": p.name,
            "method_id": p.name.split("_", 1)[0],
            "files": len(files),
            "file_manifest": [{"path": str(x), "sha256": sha256(x)} for x in files],
        })
    return rows

def static_redteam(repo_root: Path) -> list[dict]:
    findings = []
    patterns = {
        "BID_ONLY_OR_NO_ASK": ("ask_available", "BID_ONLY", "source_side"),
        "ZERO_SPREAD_ASSUMPTION": ("ZERO_SPREAD", "zero-spread", "spread_assumption"),
        "STOP_FIRST_COLLISION": ("STOP_FIRST", "sl_hit", "tp_hit"),
        "SINGLE_SHARED_STOP_MODEL": ("last confirmed M5 swing", "0.5-2.0", "structural_stop"),
        "NO_COSTS_OR_NEWS": ("costs_included", "news_exclusion_applied", "slippage"),
        "NO_NESTED_OR_MULTIPLE_TESTING": ("nested_walk_forward", "multiple_testing_correction", "Holm"),
        "LOCKBOX_GUARD": ("2025", "lockbox_2025_plus_used", "2025+"),
        "FORWARD_LOOKING_SHIFTS": ("shift(-", "searchsorted", "signal_close_time"),
    }
    for rel in AUDIT_FILES:
        p = repo_root / rel
        if not p.exists():
            findings.append({"file": str(rel), "status": "NOT_FOUND"})
            continue
        source = p.read_text(encoding="utf-8")
        try:
            tree = ast.parse(source)
            ast_ok = True
        except SyntaxError as exc:
            tree, ast_ok = None, False
            findings.append({"file": str(rel), "status": "SYNTAX_ERROR", "detail": str(exc)})
        lines = source.splitlines()
        for category, tokens in patterns.items():
            hits = []
            for n, line in enumerate(lines, 1):
                if any(t.lower() in line.lower() for t in tokens):
                    hits.append({"line": n, "text": line.strip()[:240]})
            if hits:
                findings.append({
                    "file": str(rel), "category": category, "ast_parse": ast_ok,
                    "hits": hits[:30], "hit_count": len(hits),
                    "interpretation": "REVIEW_REQUIRED_NOT_AUTOMATICALLY_A_DEFECT",
                })
        if tree is not None:
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    if node.func.attr in {"shift", "rolling", "resample", "searchsorted"}:
                        findings.append({
                            "file": str(rel), "category": "TIME_ALIGNMENT_REVIEW",
                            "line": getattr(node, "lineno", None),
                            "call": node.func.attr,
                            "interpretation": "Check causal availability, bar close and split boundaries manually.",
                        })
    return findings

def load_m1_spread(source: Path, start_year: int = 2016, end_year: int = 2024) -> pd.DataFrame:
    frames = []
    for year in range(start_year, end_year + 1):
        for month in range(1, 13):
            p = source / f"M1_{year}_{month:02d}.csv"
            if not p.is_file():
                raise FileNotFoundError(f"REQUIRED_MONTH_MISSING:{p}")
            d = pd.read_csv(p, usecols=lambda c: c in {"time", "open", "high", "low", "close", "spread"})
            if "spread" not in d.columns:
                raise ValueError(f"SPREAD_COLUMN_MISSING:{p.name}")
            ts = pd.to_numeric(d["time"], errors="coerce")
            if ts.isna().any():
                raise ValueError(f"INVALID_TIME:{p.name}")
            d["timestamp"] = pd.to_datetime(ts, unit="s", utc=True)
            for c in ("open", "high", "low", "close", "spread"):
                d[c] = pd.to_numeric(d[c], errors="coerce")
            if d[["open", "high", "low", "close", "spread"]].isna().any().any():
                raise ValueError(f"NULL_PRICE_OR_SPREAD:{p.name}")
            if (d.spread < 0).any():
                raise ValueError(f"NEGATIVE_SPREAD:{p.name}")
            d["source_file"] = p.name
            frames.append(d[["timestamp", "open", "high", "low", "close", "spread", "source_file"]])
    x = pd.concat(frames, ignore_index=True).sort_values("timestamp")
    if x.timestamp.duplicated().any():
        raise ValueError("DUPLICATE_M1_TIMESTAMPS_ACROSS_MONTHS")
    x = x.set_index("timestamp")
    return x

def replay_one_trade(trade: pd.Series, bars: pd.DataFrame, point_size: float, policy: str) -> dict | None:
    direction = int(trade.direction)
    entry_ts = pd.Timestamp(trade.entry_time_utc)
    end_ts = pd.Timestamp(trade.exit_time_utc)
    if entry_ts not in bars.index:
        return None
    path = bars.loc[entry_ts:end_ts]
    if path.empty:
        return None
    first = path.iloc[0]
    entry_bid = float(first.open)
    entry_spread = float(first.spread) * point_size
    entry = entry_bid + entry_spread if direction == 1 else entry_bid
    structural_stop = float(trade.stop)
    stop = structural_stop if direction == 1 else structural_stop + entry_spread
    risk = entry - stop if direction == 1 else stop - entry
    if not np.isfinite(risk) or risk <= 0:
        return None
    target_r = float(trade.target_r)
    target = entry + direction * target_r * risk
    ambiguous = False
    for ts, bar in path.iterrows():
        spr = float(bar.spread) * point_size
        ask_high = float(bar.high) + spr
        ask_low = float(bar.low) + spr
        if direction == 1:
            sl_hit = float(bar.low) <= stop
            tp_hit = float(bar.high) >= target
            sl_px, tp_px = stop, target
        else:
            sl_hit = ask_high >= stop
            tp_hit = ask_low <= target
            sl_px, tp_px = stop, target
        if sl_hit and tp_hit:
            ambiguous = True
            if policy == "EXCLUDE_AMBIGUOUS":
                return None
            if policy == "TARGET_FIRST":
                exit_px, reason = tp_px, "TP_AMBIGUOUS_UPPER_BOUND"
            else:
                exit_px, reason = sl_px, "SL_AMBIGUOUS_LOWER_BOUND"
            exit_ts = ts
            break
        if sl_hit:
            exit_px, reason, exit_ts = sl_px, "SL", ts
            break
        if tp_hit:
            exit_px, reason, exit_ts = tp_px, "TP", ts
            break
    else:
        last = path.iloc[-1]
        exit_ts = path.index[-1]
        exit_px = float(last.close) if direction == 1 else float(last.close) + float(last.spread) * point_size
        reason = "TIME"
    pnl_r = direction * (float(exit_px) - entry) / risk
    return {
        "method_family": str(trade.family), "split": str(trade.split),
        "target_r": target_r, "direction": direction,
        "entry_time_utc": entry_ts.isoformat(), "exit_time_utc": pd.Timestamp(exit_ts).isoformat(),
        "entry_executable": entry, "stop_executable": stop, "target_executable": target,
        "exit_executable": float(exit_px), "risk_price": risk, "pnl_r": pnl_r,
        "exit_reason": reason, "ambiguous_same_bar": ambiguous,
        "spread_points_entry": float(first.spread),
        "spread_points_max_path": float(path.spread.max()),
        "spread_points_any_over_1000": bool((path.spread > 1000).any()),
        "policy": policy, "spread_source": "M1_BAR_SPREAD_PROXY",
        "swap_assumption": 0, "commission_included": False, "slippage_included": False,
    }

def run_spread_replay(trades_path: Path, source: Path, out: Path, point_size: float) -> dict:
    if point_size <= 0 or not np.isfinite(point_size):
        raise ValueError("POINT_SIZE_MUST_BE_EXPLICIT_POSITIVE_MT5_SYMBOL_POINT")
    trades = pd.read_csv(trades_path)
    bars = load_m1_spread(source)
    rows = []
    for _, trade in trades.iterrows():
        for policy in ("STOP_FIRST", "TARGET_FIRST", "EXCLUDE_AMBIGUOUS"):
            result = replay_one_trade(trade, bars, point_size, policy)
            if result is not None:
                rows.append(result)
    detail = pd.DataFrame(rows)
    out.mkdir(parents=True, exist_ok=True)
    detail.to_csv(out / "spread_replay_trade_sensitivity.csv", index=False)
    if not detail.empty:
        summary = detail.groupby(["method_family", "split", "target_r", "policy"]).agg(
            trades=("pnl_r", "size"), mean_r=("pnl_r", "mean"),
            median_r=("pnl_r", "median"), win_rate=("pnl_r", lambda s: float((s > 0).mean())),
            total_r=("pnl_r", "sum"), ambiguous=("ambiguous_same_bar", "sum"),
            outlier_path_trades=("spread_points_any_over_1000", "sum"),
        ).reset_index()
    else:
        summary = pd.DataFrame()
    summary.to_csv(out / "spread_replay_summary.csv", index=False)
    return {
        "status": "COMPLETED_CONDITIONAL_M1_SPREAD_REPLAY",
        "point_size": point_size, "input_trades": int(len(trades)),
        "revalued_rows": int(len(detail)), "policies": ["STOP_FIRST", "TARGET_FIRST", "EXCLUDE_AMBIGUOUS"],
        "spread_source": "M1 bar spread field; not tick-accurate historical Bid/Ask",
        "limitations": [
            "Conditional revaluation of the baseline trade set; altered exit times do not regenerate skipped/new portfolio entries.",
            "M1 bar spread is not a guaranteed executable tick spread.",
            "No commission, slippage, latency or financing cost; swap=0 as instructed.",
            "No Ask tick history is synthesized or claimed.",
        ],
    }

def self_test() -> None:
    idx = pd.DatetimeIndex(["2024-01-01T00:00:00Z"])
    bars = pd.DataFrame([{"open": 100.0, "high": 103.0, "low": 97.0, "close": 100.0, "spread": 2.0}], index=idx)
    trade = pd.Series({"direction": 1, "entry_time_utc": idx[0].isoformat(),
                       "exit_time_utc": idx[0].isoformat(), "entry": 100.0,
                       "stop": 98.0, "target": 102.0, "target_r": 1.0,
                       "family": "SELF_TEST", "split": "DEV"})
    a = replay_one_trade(trade, bars, 0.01, "STOP_FIRST")
    b = replay_one_trade(trade, bars, 0.01, "TARGET_FIRST")
    c = replay_one_trade(trade, bars, 0.01, "EXCLUDE_AMBIGUOUS")
    assert a and a["exit_reason"].startswith("SL_")
    assert b and b["exit_reason"].startswith("TP_")
    assert c is None
    # Non-ambiguous long/short checks prove executable-side spread is charged.
    calm = pd.DataFrame([{"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0, "spread": 2.0}], index=idx)
    long_trade = trade.copy()
    long_trade["stop"] = 98.0
    long_trade["exit_time_utc"] = idx[0].isoformat()
    long_trade["target_r"] = 3.0
    long_result = replay_one_trade(long_trade, calm, 0.01, "STOP_FIRST")
    assert long_result and abs(long_result["entry_executable"] - 100.02) < 1e-12
    assert long_result["pnl_r"] < 0  # spread is paid on a flat long round trip
    short_trade = trade.copy()
    short_trade["direction"] = -1
    short_trade["stop"] = 102.0
    short_trade["target_r"] = 3.0
    short_result = replay_one_trade(short_trade, calm, 0.01, "STOP_FIRST")
    assert short_result and abs(short_result["exit_executable"] - 100.02) < 1e-12
    assert short_result["pnl_r"] < 0  # spread is paid on a flat short round trip
    print("SELF_TEST_PASS: long/short spread accounting + intrabar collision policies")

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--source", help="Directory containing M1_YYYY_MM.csv for 2016-2024")
    ap.add_argument("--point-size", type=float, default=None,
                    help="Exact MT5 XAUUSD_l SYMBOL_POINT from terminal export; never guessed")
    ap.add_argument("--out", default=None)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--skip-baseline", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    root = Path(args.repo_root).resolve()
    out = Path(args.out).resolve() if args.out else (root / OUT_ROOT / f"run_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}")
    out.mkdir(parents=True, exist_ok=True)
    methods = discover_methods(root / METHOD_ROOT)
    findings = static_redteam(root)
    write_json(out / "method_contract_inventory.json", methods)
    write_json(out / "engine_static_redteam.json", findings)
    missing = [str(p) for p in AUDIT_FILES if not (root / p).is_file()]
    run_meta = {
        "repo": REPO, "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "python": platform.python_version(), "platform": platform.platform(),
        "method_contract_folders": len(methods), "static_findings": len(findings),
        "missing_audit_files": missing, "lockbox_2025_plus_used": False,
        "swap_assumption": 0, "spread_zero_assumption": False,
    }
    if missing:
        run_meta["status"] = "BLOCKED_MISSING_RESEARCH_FILES"
        write_json(out / "run_manifest.json", run_meta)
        return 2
    if not args.skip_baseline:
        if not args.source:
            raise SystemExit("--source is required unless --skip-baseline")
        baseline_out = out / "baseline_current_engine"
        cmd = [sys.executable, str(root / BASELINE_SCRIPT), "--source", str(Path(args.source).resolve()), "--out", str(baseline_out)]
        proc = subprocess.run(cmd, cwd=root, text=True, capture_output=True)
        (out / "baseline_stdout.log").write_text(proc.stdout, encoding="utf-8")
        (out / "baseline_stderr.log").write_text(proc.stderr, encoding="utf-8")
        run_meta["baseline_command"] = cmd
        run_meta["baseline_exit_code"] = proc.returncode
        if proc.returncode != 0:
            run_meta["status"] = "BASELINE_FAILED"
            write_json(out / "run_manifest.json", run_meta)
            return proc.returncode
        trades_path = baseline_out / "trades.csv"
        trades = pd.read_csv(trades_path)
        # Keep each discovered signal family independently inspectable.
        for family, group in trades.groupby("family", dropna=False):
            safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in str(family))
            folder = out / "per_signal_family" / safe
            folder.mkdir(parents=True, exist_ok=True)
            group.to_csv(folder / "trades.csv", index=False)
            m = pd.read_csv(baseline_out / "metrics.csv")
            m[m.family.astype(str) == str(family)].to_csv(folder / "metrics.csv", index=False)
        run_meta["baseline_trade_rows"] = int(len(trades))
        run_meta["baseline_families"] = sorted(trades.family.astype(str).unique().tolist())
        if args.point_size is not None:
            run_meta["spread_replay"] = run_spread_replay(trades_path, Path(args.source).resolve(), out / "spread_replay", args.point_size)
        else:
            run_meta["spread_replay"] = {
                "status": "BLOCKED_POINT_SIZE_NOT_PROVIDED",
                "required": "Exact SYMBOL_POINT exported from LiteFinance MT5 XAUUSD_l; do not infer from digits or snapshot.",
            }
    else:
        run_meta["status"] = "STATIC_AUDIT_ONLY"
    run_meta.setdefault("status", "COMPLETED_WITH_LIMITATIONS")
    run_meta["source_code_hashes"] = {
        str(p): sha256(root / p) for p in AUDIT_FILES if (root / p).is_file()
    }
    write_json(out / "run_manifest.json", run_meta)
    # SHA manifest excludes itself to avoid recursive hashing.
    files = sorted(p for p in out.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt")
    (out / "SHA256SUMS.txt").write_text(
        "".join(f"{sha256(p)}  {p.relative_to(out).as_posix()}\n" for p in files), encoding="utf-8"
    )
    print(json.dumps(run_meta, indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

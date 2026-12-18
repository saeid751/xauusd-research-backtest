#!/usr/bin/env python3
"""
XAUUSD M1 March 2026 Backtest.

Reads March 2026 M1 Bid and Ask data from Git blob objects (commit 817ea09).
No download, no extraction, no new data. Bid/Ask treated separately; spread is
NOT double-counted as cost.

Execution model:
  Long  = Buy at Ask, Sell at Bid
  Short = Sell at Bid, Buy at Ask
No slippage, commissions, or swap modelled.
SMA crossover benchmark strategy; not a production strategy.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import subprocess
import sys
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

WORK_DIR = Path(__file__).resolve().parent
BID_BLOB = "3185078ad4b7d03b720b011288ff3f52c4461b7d"
ASK_BLOB = "9ebeb4d37fb2c6a240828fb9c10be86a02b5c919"
COMMIT_SHA = "817ea090c72ce76e2e0c91d66a81e41a0b8a1302"

# Expected SHA-256 of the raw CSV text as stored in the Git blob.
EXPECTED_BID_SHA256 = "bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b"
EXPECTED_ASK_SHA256 = "cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc"


def git_cat_file(blob_sha: str) -> str:
    result = subprocess.run(
        ["git", "cat-file", "-p", blob_sha],
        capture_output=True, text=True, cwd=WORK_DIR,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git cat-file failed for {blob_sha}: {result.stderr.strip()}")
    return result.stdout


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def verify_checksums(bid_raw: str, ask_raw: str) -> Tuple[bool, str, str]:
    bid_sha = sha256_text(bid_raw)
    ask_sha = sha256_text(ask_raw)
    bid_ok = bid_sha == EXPECTED_BID_SHA256
    ask_ok = ask_sha == EXPECTED_ASK_SHA256
    msg = (
        f"Bid SHA256: {'OK' if bid_ok else 'FAIL'} (actual={bid_sha})\n"
        f"Ask SHA256: {'OK' if ask_ok else 'FAIL'} (actual={ask_sha})"
    )
    return bid_ok and ask_ok, bid_sha, ask_sha


def parse_csv_rows(raw: str) -> List[Dict[str, str]]:
    return list(csv.DictReader(io.StringIO(raw)))


def load_aligned_from_raw(bid_raw: str, ask_raw: str) -> Tuple[
    List[int], List[float], List[float], List[float], List[float],
    List[float], List[float], Dict[str, int]
]:
    """Align Bid and Ask by common timestamps. Returns arrays + drop counts."""
    bid_rows = parse_csv_rows(bid_raw)
    ask_rows = parse_csv_rows(ask_raw)
    bid_by_ts = {int(r["timestamp"]): r for r in bid_rows}
    ask_by_ts = {int(r["timestamp"]): r for r in ask_rows}
    common = sorted(set(bid_by_ts) & set(ask_by_ts))
    bid_only = len(set(bid_by_ts) - set(ask_by_ts))
    ask_only = len(set(ask_by_ts) - set(bid_by_ts))

    ts: List[int] = []
    bc: List[float] = []
    ac: List[float] = []
    bh: List[float] = []
    bl: List[float] = []
    ah: List[float] = []
    al: List[float] = []
    for t in common:
        ts.append(t)
        bc.append(float(bid_by_ts[t]["close"]))
        ac.append(float(ask_by_ts[t]["close"]))
        bh.append(float(bid_by_ts[t]["high"]))
        bl.append(float(bid_by_ts[t]["low"]))
        ah.append(float(ask_by_ts[t]["high"]))
        al.append(float(ask_by_ts[t]["low"]))

    dropped = {
        "bid_rows": len(bid_rows),
        "ask_rows": len(ask_rows),
        "common": len(common),
        "bid_only_dropped": bid_only,
        "ask_only_dropped": ask_only,
        "total_dropped": bid_only + ask_only,
    }
    return ts, bc, ac, bh, bl, ah, al, dropped


def load_aligned() -> Tuple[
    List[int], List[float], List[float], List[float], List[float],
    List[float], List[float], Dict[str, int], str, str
]:
    bid_raw = git_cat_file(BID_BLOB)
    ask_raw = git_cat_file(ASK_BLOB)
    ok, bid_sha, ask_sha = verify_checksums(bid_raw, ask_raw)
    if not ok:
        raise ValueError(
            "Input checksum verification failed; refusing to run backtest on "
            "unverified data.\n" + f"bid_sha={bid_sha}\nask_sha={ask_sha}"
        )
    ts, bc, ac, bh, bl, ah, al, dropped = load_aligned_from_raw(bid_raw, ask_raw)
    return ts, bc, ac, bh, bl, ah, al, dropped, bid_sha, ask_sha


def run_backtest(
    timestamps: List[int],
    bid_close: List[float],
    ask_close: List[float],
    bid_high: Optional[List[float]] = None,
    bid_low: Optional[List[float]] = None,
    ask_high: Optional[List[float]] = None,
    ask_low: Optional[List[float]] = None,
    sma_period: int = 20,
    tp_points: float = 50.0,
    sl_points: float = 30.0,
) -> Dict[str, Any]:
    n = len(timestamps)
    if not (len(bid_close) == len(ask_close) == n):
        raise ValueError("bid_close and ask_close must have equal length")
    if bid_high is not None and len(bid_high) != n:
        raise ValueError("bid_high length mismatch")
    if bid_low is not None and len(bid_low) != n:
        raise ValueError("bid_low length mismatch")
    if ask_high is not None and len(ask_high) != n:
        raise ValueError("ask_high length mismatch")
    if ask_low is not None and len(ask_low) != n:
        raise ValueError("ask_low length mismatch")
    if n == 0:
        raise ValueError("empty input")

    bh = bid_high if bid_high is not None else bid_close
    bl = bid_low if bid_low is not None else bid_close
    ah = ask_high if ask_high is not None else ask_close
    al = ask_low if ask_low is not None else ask_close

    window = deque(maxlen=sma_period)
    sma: List[Optional[float]] = [None] * n
    for i in range(n):
        window.append(bid_close[i])
        if len(window) == sma_period:
            sma[i] = sum(window) / sma_period

    trades: List[Dict[str, Any]] = []
    position = 0  # 0 flat, +1 long, -1 short
    entry_price = 0.0
    entry_ts = 0
    pending_entry = 0
    entry_bar_index = -1

    for i in range(sma_period, n):
        b = bid_close[i]
        a = ask_close[i]
        cur_sma = sma[i]
        prev_sma = sma[i - 1]
        prev_bid = bid_close[i - 1]
        if cur_sma is None or prev_sma is None:
            continue

        prev_above = prev_bid > prev_sma
        cur_above = b > cur_sma

        if position == 0 and pending_entry != 0:
            if pending_entry == 1:
                position = 1
                entry_price = a
                entry_ts = timestamps[i]
                entry_bar_index = i
            elif pending_entry == -1:
                position = -1
                entry_price = b
                entry_ts = timestamps[i]
                entry_bar_index = i
            pending_entry = 0

        if position == 0 and pending_entry == 0:
            if (not prev_above) and cur_above:
                pending_entry = 1
            elif prev_above and (not cur_above):
                pending_entry = -1

        elif position == 1 and i > entry_bar_index:
            bar_high = bh[i]
            bar_low = bl[i]
            tp_hit = bar_high >= entry_price + tp_points
            sl_hit = bar_low <= entry_price - sl_points
            if tp_hit or sl_hit:
                if sl_hit and tp_hit:
                    exit_price = entry_price - sl_points
                    hit_sl = True
                    hit_tp = False
                elif sl_hit:
                    exit_price = entry_price - sl_points
                    hit_sl = True
                    hit_tp = False
                else:
                    exit_price = entry_price + tp_points
                    hit_sl = False
                    hit_tp = True
                pnl = exit_price - entry_price
                trades.append({
                    "type": "LONG",
                    "entry_ts": entry_ts,
                    "exit_ts": timestamps[i],
                    "entry_price": entry_price,
                    "exit_price": exit_price,
                    "pnl_points": pnl,
                    "sl": hit_sl,
                    "tp": hit_tp,
                    "intrabar": True,
                })
                position = 0
                entry_price = 0.0

        elif position == -1 and i > entry_bar_index:
            bar_high = ah[i]
            bar_low = al[i]
            tp_hit = bar_low <= entry_price - tp_points
            sl_hit = bar_high >= entry_price + sl_points
            if tp_hit or sl_hit:
                if sl_hit and tp_hit:
                    exit_price = entry_price + sl_points
                    hit_sl = True
                    hit_tp = False
                elif sl_hit:
                    exit_price = entry_price + sl_points
                    hit_sl = True
                    hit_tp = False
                else:
                    exit_price = entry_price - tp_points
                    hit_sl = False
                    hit_tp = True
                pnl = entry_price - exit_price
                trades.append({
                    "type": "SHORT",
                    "entry_ts": entry_ts,
                    "exit_ts": timestamps[i],
                    "entry_price": entry_price,
                    "exit_price": exit_price,
                    "pnl_points": pnl,
                    "sl": hit_sl,
                    "tp": hit_tp,
                    "intrabar": True,
                })
                position = 0
                entry_price = 0.0

    if position == 1:
        last_bid = bid_close[-1]
        pnl = last_bid - entry_price
        trades.append({
            "type": "LONG",
            "entry_ts": entry_ts,
            "exit_ts": timestamps[-1],
            "entry_price": entry_price,
            "exit_price": last_bid,
            "pnl_points": pnl,
            "sl": False,
            "tp": False,
            "forced": True,
        })
    elif position == -1:
        last_ask = ask_close[-1]
        pnl = entry_price - last_ask
        trades.append({
            "type": "SHORT",
            "entry_ts": entry_ts,
            "exit_ts": timestamps[-1],
            "entry_price": entry_price,
            "exit_price": last_ask,
            "pnl_points": pnl,
            "sl": False,
            "tp": False,
            "forced": True,
        })

    total_pnl = sum(t["pnl_points"] for t in trades)
    long_pnl = sum(t["pnl_points"] for t in trades if t["type"] == "LONG")
    short_pnl = sum(t["pnl_points"] for t in trades if t["type"] == "SHORT")
    wins = [t for t in trades if t["pnl_points"] > 0]
    losses = [t for t in trades if t["pnl_points"] < 0]
    r_vals = [t["pnl_points"] / sl_points for t in trades if t["pnl_points"] != 0]

    peak = 0.0
    max_dd = 0.0
    run = 0.0
    for t in trades:
        run += t["pnl_points"]
        if run > peak:
            peak = run
        dd = peak - run
        if dd > max_dd:
            max_dd = dd

    gross_profit = sum(t["pnl_points"] for t in wins)
    gross_loss = abs(sum(t["pnl_points"] for t in losses))
    profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else (float("inf") if gross_profit > 0 else 0.0)
    expectancy = (total_pnl / len(trades)) if trades else 0.0

    return {
        "parameters": {
            "sma_period": sma_period,
            "tp_points": tp_points,
            "sl_points": sl_points,
        },
        "summary": {
            "total_trades": len(trades),
            "long_entries": sum(1 for t in trades if t["type"] == "LONG"),
            "short_entries": sum(1 for t in trades if t["type"] == "SHORT"),
            "wins": len(wins),
            "losses": len(losses),
            "win_rate_pct": len(wins) / len(trades) * 100 if trades else 0.0,
            "total_pnl_points": total_pnl,
            "long_pnl_points": long_pnl,
            "short_pnl_points": short_pnl,
            "avg_win_points": sum(t["pnl_points"] for t in wins) / len(wins) if wins else 0.0,
            "avg_loss_points": sum(t["pnl_points"] for t in losses) / len(losses) if losses else 0.0,
            "sl_hits": sum(1 for t in trades if t["sl"]),
            "tp_hits": sum(1 for t in trades if t["tp"]),
            "total_r": sum(r_vals) if r_vals else 0.0,
            "max_drawdown_points": max_dd,
            "final_running_pnl_points": run,
            "expectancy_points_per_trade": expectancy,
            "profit_factor": profit_factor,
            "gross_profit_points": gross_profit,
            "gross_loss_points": gross_loss,
        },
        "r_analysis": {
            "total_r": sum(r_vals) if r_vals else 0.0,
            "positive_r_trades": sum(1 for r in r_vals if r > 0),
            "negative_r_trades": sum(1 for r in r_vals if r < 0),
            "max_r": max(r_vals) if r_vals else 0.0,
            "min_r": min(r_vals) if r_vals else 0.0,
            "avg_r_per_trade": sum(r_vals) / len(r_vals) if r_vals else 0.0,
        },
        "trades": trades,
    }


def main() -> int:
    print("=" * 70)
    print("XAUUSD M1 March 2026 Backtest")
    print("=" * 70)

    print("\n[1] DATA EXTRACTION (Git blobs)")
    try:
        bid_raw = git_cat_file(BID_BLOB)
        ask_raw = git_cat_file(ASK_BLOB)
    except RuntimeError as exc:
        print(f"\n[FATAL] Could not read input blobs: {exc}")
        print("No unverified or synthetic data will be used. Aborting.")
        return 1

    print("\n[2] SHA256 VERIFICATION")
    ok, bid_sha, ask_sha = verify_checksums(bid_raw, ask_raw)
    print(f"  Bid SHA256: {'OK' if bid_sha == EXPECTED_BID_SHA256 else 'FAIL'}")
    print(f"  Ask SHA256: {'OK' if ask_sha == EXPECTED_ASK_SHA256 else 'FAIL'}")
    if not ok:
        print("\n[FATAL] SHA256 verification failed — aborting backtest (unverified data).")
        return 1

    bid_rows = parse_csv_rows(bid_raw)
    ask_rows = parse_csv_rows(ask_raw)
    print(f"  Bid rows: {len(bid_rows)}  Ask rows: {len(ask_rows)}")

    ts, bc, ac, bh, bl, ah, al, dropped = load_aligned_from_raw(bid_raw, ask_raw)
    print(f"  Common timestamps (inner join): {dropped['common']}")
    print(f"  Dropped (bid-only): {dropped['bid_only_dropped']}, "
          f"Dropped (ask-only): {dropped['ask_only_dropped']}")
    if dropped["total_dropped"]:
        print(f"  [WARNING] Inner join dropped {dropped['total_dropped']} timestamps")

    # Guard: refuse to run on incomplete/empty aligned data
    if dropped["common"] == 0:
        print("\n[FATAL] No common timestamps — incomplete data. Aborting.")
        return 1

    first_dt = datetime.fromtimestamp(ts[0] / 1000, tz=timezone.utc)
    last_dt = datetime.fromtimestamp(ts[-1] / 1000, tz=timezone.utc)
    print(f"  First: {first_dt.isoformat()}  Last: {last_dt.isoformat()}")

    print("\n[3] BACKTEST ENGINE")
    result = run_backtest(ts, bc, ac, bh, bl, ah, al)

    print("\n[4] RESULTS")
    s = result["summary"]
    print(f"  Total trades: {s['total_trades']}  Wins: {s['wins']}  Losses: {s['losses']}")
    print(f"  Total PnL: {s['total_pnl_points']:.3f}  Expectancy: {s['expectancy_points_per_trade']:.3f}")
    print(f"  Profit factor: {s['profit_factor']:.3f}  Max DD: {s['max_drawdown_points']:.3f}")

    out = {
        "script": "backtest_march_2026.py",
        "data": {
            "bid_blob": BID_BLOB,
            "ask_blob": ASK_BLOB,
            "bid_sha256": bid_sha,
            "ask_sha256": ask_sha,
            "commit_sha": COMMIT_SHA,
            "rows_per_side_bid": dropped["bid_rows"],
            "rows_per_side_ask": dropped["ask_rows"],
            "common_timestamps": dropped["common"],
            "bid_only_dropped": dropped["bid_only_dropped"],
            "ask_only_dropped": dropped["ask_only_dropped"],
            "first_utc": first_dt.isoformat(),
            "last_utc": last_dt.isoformat(),
        },
        "parameters": result["parameters"],
        "results": result,
        "python_version": sys.version,
        "notes": [
            "READ-ONLY: data read directly from Git blob objects.",
            "No download, no extraction, no new data created.",
            "Spread not double-counted as cost.",
            "Single-month test only (March 2026).",
            "SL-first policy applied when both SL and TP hit in same bar.",
        ],
    }

    report_path = "backtest_march_2026_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"\n  Report written: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

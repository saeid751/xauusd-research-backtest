#!/usr/bin/env python3
"""Backtest the verified 10-year archive and 21-month recovery archive together.

The 21-month window is fully nested inside the 120-month window. This runner:
1) verifies every monthly bundle using the existing strict bundle verifier;
2) requires exact month coverage (120 + 21) and exact Bid/Ask alignment;
3) compares all overlapping 21 months byte-derived OHLCV rows against the
   corresponding ten-year rows and FAILS on any difference;
4) uses the recovery archive as the preferred provenance for those 21 months,
   while counting every UTC timestamp exactly once;
5) runs the same fixed EMA baseline on 10y, 21m and the de-duplicated union.

No data is downloaded, modified, or published by this script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

from scripts.backtest_xauusd_range import load_from_bundle_dir
from scripts.backtest_xauusd_ema_baseline import make_signals, simulate, metrics

TEN_START = "2016-12-01"
TEN_END = "2026-12-01"
RECOVERY_START = "2025-03-01"
RECOVERY_END = "2026-12-01"
OHLCV = ["open", "high", "low", "close", "volume"]


def month_labels(start: str, end: str) -> list[str]:
    a = pd.Timestamp(start, tz="UTC")
    b = pd.Timestamp(end, tz="UTC")
    if a.day != 1 or b.day != 1 or a >= b:
        raise ValueError("ranges must be increasing first-of-month UTC boundaries")
    return pd.date_range(a, b, freq="MS", inclusive="left").strftime("%Y-%m").tolist()


def assert_month_coverage(info: list[dict], expected: list[str], label: str) -> None:
    found = sorted(item.get("month") for item in info)
    if found != sorted(expected):
        missing = sorted(set(expected) - set(found))
        unexpected = sorted(set(found) - set(expected))
        raise ValueError(
            f"{label} bundle coverage mismatch: expected {len(expected)} months; "
            f"found {len(found)}; missing={missing}; unexpected={unexpected}"
        )


def assert_aligned(bid: pd.DataFrame, ask: pd.DataFrame, label: str) -> None:
    if bid.empty or ask.empty:
        raise ValueError(f"{label}: empty Bid or Ask data")
    if bid.index.has_duplicates or ask.index.has_duplicates:
        raise ValueError(f"{label}: duplicate UTC timestamps")
    if not bid.index.is_monotonic_increasing or not ask.index.is_monotonic_increasing:
        raise ValueError(f"{label}: timestamps are not strictly ordered")
    if not bid.index.equals(ask.index):
        bid_only = len(bid.index.difference(ask.index))
        ask_only = len(ask.index.difference(bid.index))
        raise ValueError(f"{label}: Bid/Ask are not exactly aligned (bid_only={bid_only}, ask_only={ask_only})")
    missing = set(OHLCV) - set(bid.columns) | set(OHLCV) - set(ask.columns)
    if missing:
        raise ValueError(f"{label}: required OHLCV columns missing: {sorted(missing)}")


def compare_overlap(
    ten: pd.DataFrame, recovery: pd.DataFrame, recovery_months: list[str], side: str
) -> dict[str, Any]:
    comparisons = []
    for month in recovery_months:
        lo = pd.Timestamp(month + "-01", tz="UTC")
        hi = lo + pd.offsets.MonthBegin(1)
        a = ten.loc[(ten.index >= lo) & (ten.index < hi), OHLCV]
        b = recovery.loc[(recovery.index >= lo) & (recovery.index < hi), OHLCV]
        if not a.index.equals(b.index):
            raise ValueError(
                f"{side} overlap timestamp mismatch in {month}: "
                f"ten_year_rows={len(a)}, recovery_rows={len(b)}, "
                f"ten_only={len(a.index.difference(b.index))}, "
                f"recovery_only={len(b.index.difference(a.index))}"
            )
        if not a.equals(b):
            diff = (a.astype("float64") != b.astype("float64")).any(axis=1)
            first = diff[diff].index[0].isoformat() if diff.any() else "unknown"
            raise ValueError(f"{side} OHLCV conflict in {month}; first differing timestamp={first}")
        comparisons.append({"month": month, "rows": len(a), "identical": True})
    return {"months_compared": len(comparisons), "rows_compared": sum(x["rows"] for x in comparisons),
            "all_identical": True, "monthly": comparisons}


def merge_prefer_recovery(
    ten: pd.DataFrame, recovery: pd.DataFrame, recovery_months: list[str]
) -> pd.DataFrame:
    """Replace overlapping ten-year month slices with exact-matching recovery rows."""
    pieces = []
    recovery_set = set(recovery_months)
    all_months = sorted(set(ten.index.strftime("%Y-%m")) | set(recovery.index.strftime("%Y-%m")))
    for month in all_months:
        lo = pd.Timestamp(month + "-01", tz="UTC")
        hi = lo + pd.offsets.MonthBegin(1)
        source = recovery if month in recovery_set else ten
        part = source.loc[(source.index >= lo) & (source.index < hi), OHLCV]
        if not part.empty:
            pieces.append(part)
    if not pieces:
        raise ValueError("combined archive is empty")
    out = pd.concat(pieces).sort_index()
    if out.index.has_duplicates:
        raise ValueError("combined archive still contains duplicate UTC timestamps")
    if not out.index.is_monotonic_increasing:
        raise ValueError("combined archive timestamps are not ordered")
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def run_baseline(bid: pd.DataFrame, ask: pd.DataFrame, start: str, end: str,
                 risk_fraction: float, stop_atr: float, target_r: float,
                 max_trades_per_day: int) -> tuple[dict, pd.DataFrame]:
    assert_aligned(bid, ask, f"backtest {start}..{end}")
    lo, hi = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    bid = bid.loc[(bid.index >= lo) & (bid.index < hi)]
    ask = ask.loc[(ask.index >= lo) & (ask.index < hi)]
    if not bid.index.equals(ask.index):
        raise ValueError("Bid/Ask lost alignment after date filtering")
    signals = make_signals(bid, ask)
    scenarios: dict[str, Any] = {}
    base_trades = []
    for name, slip in (("base", 0.0), ("slippage_0_05", 0.05), ("slippage_0_10", 0.10),
                       ("slippage_1_5x", 0.15), ("slippage_2x", 0.20)):
        trades = simulate(bid, ask, signals, risk_fraction=risk_fraction,
                          stop_atr=stop_atr, target_r=target_r,
                          max_trades_per_day=max_trades_per_day, slippage=slip)
        scenarios[name] = metrics(trades)
        if name == "base":
            base_trades = trades
    report = {
        "status": "COMPLETED",
        "strategy": "fixed M15 EMA20/EMA50 crossover, ATR14 stop 1.5x, target 2R",
        "range": {"start_inclusive": start, "end_exclusive": end},
        "data": {"bid_rows": len(bid), "ask_rows": len(ask),
                 "common_timestamps": len(bid.index),
                 "first_utc": bid.index[0].isoformat() if len(bid) else None,
                 "last_utc": bid.index[-1].isoformat() if len(bid) else None},
        "scenarios": scenarios,
    }
    return report, pd.DataFrame(base_trades)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ten-year-bundles", type=Path, required=True)
    p.add_argument("--recovery-21m-bundles", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--risk-fraction", type=float, default=0.005)
    p.add_argument("--stop-atr", type=float, default=1.5)
    p.add_argument("--target-r", type=float, default=2.0)
    p.add_argument("--max-trades-per-day", type=int, default=2)
    args = p.parse_args()

    ten_months = month_labels(TEN_START, TEN_END)
    recovery_months = month_labels(RECOVERY_START, RECOVERY_END)
    ten_bid, ten_ask, ten_info = load_from_bundle_dir(args.ten_year_bundles)
    rec_bid, rec_ask, rec_info = load_from_bundle_dir(args.recovery_21m_bundles)
    assert_month_coverage(ten_info, ten_months, "ten-year")
    assert_month_coverage(rec_info, recovery_months, "21-month recovery")
    assert_aligned(ten_bid, ten_ask, "ten-year")
    assert_aligned(rec_bid, rec_ask, "21-month recovery")

    bid_overlap = compare_overlap(ten_bid, rec_bid, recovery_months, "Bid")
    ask_overlap = compare_overlap(ten_ask, rec_ask, recovery_months, "Ask")
    combined_bid = merge_prefer_recovery(ten_bid, rec_bid, recovery_months)
    combined_ask = merge_prefer_recovery(ten_ask, rec_ask, recovery_months)
    assert_aligned(combined_bid, combined_ask, "combined")
    if month_labels(TEN_START, TEN_END) != sorted(set(combined_bid.index.strftime("%Y-%m"))):
        raise ValueError("combined archive does not cover exactly the 120 expected calendar months")

    ten_report, ten_trades = run_baseline(ten_bid, ten_ask, TEN_START, TEN_END,
        args.risk_fraction, args.stop_atr, args.target_r, args.max_trades_per_day)
    rec_report, rec_trades = run_baseline(rec_bid, rec_ask, RECOVERY_START, RECOVERY_END,
        args.risk_fraction, args.stop_atr, args.target_r, args.max_trades_per_day)
    union_report, union_trades = run_baseline(combined_bid, combined_ask, TEN_START, TEN_END,
        args.risk_fraction, args.stop_atr, args.target_r, args.max_trades_per_day)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for label, report, trades in (
        ("ten_year", ten_report, ten_trades),
        ("recovery_21m", rec_report, rec_trades),
        ("combined_union", union_report, union_trades),
    ):
        report["source_bundles"] = {
            "ten_year": [{"month": x["month"], "bundle": x["bundle"],
                          "sha256": sha256_file(Path(x["bundle"]))} for x in ten_info],
            "recovery_21m": [{"month": x["month"], "bundle": x["bundle"],
                              "sha256": sha256_file(Path(x["bundle"]))} for x in rec_info],
        }
        report["parameters"] = {"risk_fraction": args.risk_fraction, "stop_atr": args.stop_atr,
                                "target_r": args.target_r, "max_trades_per_day": args.max_trades_per_day}
        report["limitations"] = [
            "EMA baseline is a comparator, not an ICT strategy or a profitability claim.",
            "No news blackout, commissions or broker-specific slippage calibration.",
            "Dukascopy OTC feed may differ from LiteFinance quotes."
        ]
        if label == "combined_union":
            report["overlap_audit"] = {"Bid": bid_overlap, "Ask": ask_overlap,
                                       "overlap_months_counted_once": len(recovery_months),
                                       "union_month_count": len(ten_months)}
        range_label = "2025-03_2026-11" if label == "recovery_21m" else "2016-12_2026-11"
        report_path = args.output_dir / f"xauusd_{label}_{range_label}.json"
        trades_path = args.output_dir / f"xauusd_{label}_trades.csv"
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False, default=str) + "\n",
                               encoding="utf-8")
        trades.to_csv(trades_path, index=False)
        outputs[label] = {"report": str(report_path), "report_sha256": sha256_file(report_path),
                          "trades": str(trades_path), "trades_sha256": sha256_file(trades_path),
                          "trades_count": int(report["scenarios"]["base"].get("trades", 0))}
    print(json.dumps({"status": "COMPLETED", "outputs": outputs,
                      "overlap_months": len(recovery_months),
                      "overlap_rows_bid": bid_overlap["rows_compared"],
                      "overlap_rows_ask": ask_overlap["rows_compared"],
                      "combined_unique_bid_rows": len(combined_bid),
                      "combined_unique_ask_rows": len(combined_ask)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

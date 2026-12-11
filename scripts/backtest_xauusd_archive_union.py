#!/usr/bin/env python3
"""Backtest the exact 120-month union from either separate or one flat source folder.

Flat mode accepts 120 ten-year bundles plus 21 recovery bundles (141 files total)
in one directory, including both source versions for the 21-month overlap. It
creates only temporary symlink views, verifies all bundles and every overlap,
selects one source per calendar month, and never copies or rewrites persistent
archive files. All three backtests read the same 120-month unique-month view.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from scripts.backtest_xauusd_range import load_from_bundle_dir, filter_research_session
from scripts.audit_xauusd_flat_archive import classify_flat_directory
from scripts.backtest_xauusd_ema_baseline import make_signals, simulate, metrics
from scripts.package_xauusd_month import verify_bundle

TEN_START = "2016-12-01"
TEN_END = "2026-12-01"
RECOVERY_START = "2025-03-01"
RECOVERY_END = "2026-12-01"
OHLCV = ["open", "high", "low", "close", "volume"]


def month_labels(start: str, end: str) -> list[str]:
    a, b = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    if a.day != 1 or b.day != 1 or a >= b:
        raise ValueError("ranges must be increasing first-of-month UTC boundaries")
    return pd.date_range(a, b, freq="MS", inclusive="left").strftime("%Y-%m").tolist()


def assert_month_coverage(info: list[dict], expected: list[str], label: str) -> None:
    found = [item.get("month") for item in info]
    if len(found) != len(set(found)) or sorted(found) != sorted(expected):
        missing = sorted(set(expected) - set(found))
        unexpected = sorted(set(found) - set(expected))
        raise ValueError(f"{label} coverage mismatch: expected {len(expected)}, found {len(found)}, missing={missing}, unexpected={unexpected}")


def assert_aligned(bid: pd.DataFrame, ask: pd.DataFrame, label: str) -> None:
    if bid.empty or ask.empty:
        raise ValueError(f"{label}: empty Bid or Ask data")
    if bid.index.has_duplicates or ask.index.has_duplicates:
        raise ValueError(f"{label}: duplicate UTC timestamps")
    if not bid.index.is_monotonic_increasing or not ask.index.is_monotonic_increasing:
        raise ValueError(f"{label}: timestamps are not ordered")
    if not bid.index.equals(ask.index):
        raise ValueError(f"{label}: Bid/Ask mismatch (bid_only={len(bid.index.difference(ask.index))}, ask_only={len(ask.index.difference(bid.index))})")
    missing = (set(OHLCV) - set(bid.columns)) | (set(OHLCV) - set(ask.columns))
    if missing:
        raise ValueError(f"{label}: required columns missing: {sorted(missing)}")


def compare_overlap(ten: pd.DataFrame, recovery: pd.DataFrame, months: list[str], side: str) -> dict[str, Any]:
    comparisons = []
    for month in months:
        lo = pd.Timestamp(month + "-01", tz="UTC")
        hi = lo + pd.offsets.MonthBegin(1)
        a = ten.loc[(ten.index >= lo) & (ten.index < hi), OHLCV]
        b = recovery.loc[(recovery.index >= lo) & (recovery.index < hi), OHLCV]
        if not a.index.equals(b.index):
            raise ValueError(f"{side} timestamp conflict in {month}: ten_year={len(a)}, recovery={len(b)}")
        if not a.equals(b):
            diff = (a.astype("float64") != b.astype("float64")).any(axis=1)
            first = diff[diff].index[0].isoformat() if diff.any() else "unknown"
            raise ValueError(f"{side} OHLCV conflict in {month}; first={first}")
        comparisons.append({"month": month, "rows": len(a), "identical": True})
    return {"months_compared": len(comparisons), "rows_compared": sum(x["rows"] for x in comparisons), "all_identical": True, "monthly": comparisons}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare_flat_source_dirs(flat_dir: Path, work_dir: Path) -> tuple[Path, Path, Path, int]:
    """Create temporary symlink-only views of the one flat source folder.

    No source bundle is moved or copied. The temporary views let the existing
    strict loaders verify each source set independently while the user's
    persistent archive remains a single flat directory.
    """
    ten, recovery, unexpected = classify_flat_directory(flat_dir)
    if unexpected:
        raise ValueError(f"flat archive has unexpected filenames: {unexpected}")
    expected_ten = month_labels(TEN_START, TEN_END)
    expected_recovery = month_labels(RECOVERY_START, RECOVERY_END)
    assert_month_coverage([{"month": m} for m in ten], expected_ten, "flat ten-year source")
    assert_month_coverage([{"month": m} for m in recovery], expected_recovery, "flat 21-month source")
    total = len(ten) + len(recovery)
    if total != len(expected_ten) + len(expected_recovery):
        raise ValueError(f"flat archive must contain exactly 141 source bundles; found {total}")
    ten_dir, recovery_dir = work_dir / "ten_year", work_dir / "recovery_21m"
    canonical_dir = work_dir / "canonical-selection"
    ten_dir.mkdir(parents=True, exist_ok=True)
    recovery_dir.mkdir(parents=True, exist_ok=True)
    canonical_dir.mkdir(parents=True, exist_ok=True)
    for month, source in ten.items():
        (ten_dir / source.name).symlink_to(source.resolve())
    for month, source in recovery.items():
        (recovery_dir / source.name).symlink_to(source.resolve())
    # One temporary canonical symlink per calendar month; overlap source files
    # remain separately preserved in the user's flat archive directory.
    for month in expected_ten:
        source = recovery[month] if month in recovery else ten[month]
        (canonical_dir / f"xauusd-{month}.tar.gz").symlink_to(source.resolve())
    return ten_dir, recovery_dir, canonical_dir, total


def build_canonical_archive(ten_dir: Path, recovery_dir: Path, canonical_dir: Path) -> dict:
    ten_bid, ten_ask, ten_info = load_from_bundle_dir(ten_dir)
    rec_bid, rec_ask, rec_info = load_from_bundle_dir(recovery_dir)
    ten_months, rec_months = month_labels(TEN_START, TEN_END), month_labels(RECOVERY_START, RECOVERY_END)
    # Fail closed BEFORE creating/copying anything into the canonical archive.
    # The former implementation derived the expected set from the files found,
    # which allowed 112/120 and 20/21 inputs to pass as "complete".
    assert_month_coverage(ten_info, ten_months, "10-year source")
    assert_month_coverage(rec_info, rec_months, "21-month recovery source")
    ten_found_months = sorted({x["month"] for x in ten_info})
    ten_missing_months = sorted(set(ten_months) - set(ten_found_months))
    if set(ten_found_months) - set(ten_months):
        raise ValueError(f"10-year source has unexpected months: {sorted(set(ten_found_months)-set(ten_months))}")
    rec_found_months = sorted({x["month"] for x in rec_info})
    rec_missing_months = sorted(set(rec_months) - set(rec_found_months))
    if set(rec_found_months) - set(rec_months):
        raise ValueError(f"recovery source has unexpected months: {sorted(set(rec_found_months)-set(rec_months))}")
    # recovery source may be a subset (defective months excluded); not silently dropped.
    assert_aligned(ten_bid, ten_ask, "10-year source")
    assert_aligned(rec_bid, rec_ask, "21-month source")

    overlap_months = sorted(set(ten_found_months) & set(rec_found_months))
    bid_audit = compare_overlap(ten_bid, rec_bid, overlap_months, "Bid")
    ask_audit = compare_overlap(ten_ask, rec_ask, overlap_months, "Ask")
    ten_by_month = {x["month"]: Path(x["bundle"]) for x in ten_info}
    rec_by_month = {x["month"]: Path(x["bundle"]) for x in rec_info}

    canonical_dir.mkdir(parents=True, exist_ok=True)
    provenance = {}
    for month in ten_found_months:
        source = rec_by_month[month] if month in rec_by_month else ten_by_month[month]
        # Verify the exact bundle and its embedded manifest immediately before copy.
        verify_bundle(source, month, 10_000)
        target = canonical_dir / f"xauusd-{month}.tar.gz"
        digest = sha256_file(source)
        if target.exists():
            if sha256_file(target) != digest:
                raise ValueError(f"refusing to overwrite a different canonical monthly bundle: {target}")
        else:
            temp = target.with_suffix(target.suffix + ".tmp")
            shutil.copyfile(source, temp)
            if sha256_file(temp) != digest:
                temp.unlink(missing_ok=True)
                raise ValueError(f"copy hash mismatch for {month}")
            temp.replace(target)
        verify_bundle(target, month, 10_000)
        provenance[month] = {"selected_source": "recovery_21m" if month in rec_by_month else "ten_year", "sha256": digest, "bundle": target.name}

    expected_names = {f"xauusd-{m}.tar.gz" for m in ten_found_months}
    actual_names = {p.name for p in canonical_dir.glob("*.tar.gz")}
    if actual_names != expected_names:
        raise ValueError(f"canonical archive month set mismatch; missing={sorted(expected_names-actual_names)}, unexpected={sorted(actual_names-expected_names)}")

    return {"canonical_archive": str(canonical_dir), "month_count": len(expected_names),
            "expected_months_in_range": len(ten_months),
            "defective_or_missing_months": ten_missing_months,
            "first_month": ten_months[0], "last_month": ten_months[-1],
            "recovery_months_in_range": len(rec_months),
            "recovery_defective_or_missing_months": rec_missing_months,
            "overlap_months_compared": len(overlap_months),
            "overlap_months_selected_once_in_backtest": len(overlap_months),
            "overlap_audit": {"Bid": bid_audit, "Ask": ask_audit},
            "provenance": provenance}


def run_baseline(bid: pd.DataFrame, ask: pd.DataFrame, start: str, end: str,
                 risk_fraction: float, stop_atr: float, target_r: float,
                 max_trades_per_day: int, events: pd.DataFrame | None = None) -> tuple[dict, pd.DataFrame]:
    lo, hi = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    bid = filter_research_session(bid.loc[(bid.index >= lo) & (bid.index < hi)])
    ask = filter_research_session(ask.loc[(ask.index >= lo) & (ask.index < hi)])
    assert_aligned(bid, ask, f"backtest {start}..{end}")
    signals = make_signals(bid, ask)
    scenarios, base_trades = {}, None
    for name, slip in (("base", 0.0), ("slippage_0_05", 0.05), ("slippage_0_10", 0.10),
                       ("slippage_1_5x", 0.15), ("slippage_2x", 0.20)):
        trades = simulate(bid, ask, signals, risk_fraction=risk_fraction, stop_atr=stop_atr,
                          target_r=target_r, max_trades_per_day=max_trades_per_day, slippage=slip,
                          flat_time_et="16:00", daily_loss_limit_r=2.0,
                          events=events, event_blackout_minutes=15, include_inferred_events=True)
        scenarios[name] = metrics(trades)
        if name == "base":
            base_trades = trades
    report = {"status": "COMPLETED", "strategy": "fixed M15 EMA20/EMA50 crossover, ATR14 stop 1.5x, target 2R",
              "range": {"start_inclusive": start, "end_exclusive": end},
              "data": {"bid_rows": len(bid), "ask_rows": len(ask), "common_timestamps": len(bid.index),
                       "first_utc": bid.index[0].isoformat() if len(bid) else None,
                       "last_utc": bid.index[-1].isoformat() if len(bid) else None},
              "scenarios": scenarios}
    return report, pd.DataFrame(base_trades)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--flat-source-dir", type=Path, default=None,
                   help="one flat folder with all 120 ten-year and 21 recovery source bundles")
    p.add_argument("--ten-year-source-bundles", type=Path, default=None,
                   help="optional separate source directory with 120 verified monthly bundles")
    p.add_argument("--recovery-21m-source-bundles", type=Path, default=None,
                   help="optional separate source directory with 21 verified monthly bundles")
    p.add_argument("--canonical-archive-dir", type=Path, default=Path("data/archive/xauusd/monthly"),
                   help="persistent canonical output directory when using separate source folders")
    p.add_argument("--output-dir", type=Path, default=Path("reports/backtests"))
    p.add_argument("--risk-fraction", type=float, default=0.005)
    p.add_argument("--stop-atr", type=float, default=1.5)
    p.add_argument("--target-r", type=float, default=2.0)
    p.add_argument("--max-trades-per-day", type=int, default=2)
    p.add_argument("--event-calendar", type=Path, default=None,
                   help="optional official BLS/FOMC event calendar CSV")
    args = p.parse_args()
    events = pd.read_csv(args.event_calendar) if args.event_calendar else None

    if args.flat_source_dir is not None and (
        args.ten_year_source_bundles is not None or args.recovery_21m_source_bundles is not None
    ):
        p.error("use --flat-source-dir OR the two separate source directories, not both")
    if args.flat_source_dir is None and (
        args.ten_year_source_bundles is None or args.recovery_21m_source_bundles is None
    ):
        p.error("provide --flat-source-dir or both --ten-year-source-bundles and --recovery-21m-source-bundles")

    temp_context = None
    try:
        if args.flat_source_dir is not None:
            flat_dir = args.flat_source_dir.resolve()
            temp_context = tempfile.TemporaryDirectory(prefix="xauusd-flat-backtest-")
            ten_dir, recovery_dir, canonical_dir, source_bundle_count = prepare_flat_source_dirs(
                flat_dir, Path(temp_context.name)
            )
        else:
            flat_dir = None
            ten_dir = args.ten_year_source_bundles
            recovery_dir = args.recovery_21m_source_bundles
            source_bundle_count = None
            canonical_dir = args.canonical_archive_dir

        archive = build_canonical_archive(ten_dir, recovery_dir, canonical_dir)
        if flat_dir is not None:
            archive["canonical_archive"] = str(flat_dir)
            archive["source_bundle_count"] = source_bundle_count
            archive["storage_layout"] = "single flat folder; temporary symlinks only; no persistent bundle copies"
            archive["persistent_copies_created"] = 0
        else:
            archive["source_bundle_count"] = (
                archive["expected_months_in_range"] + archive["recovery_months_in_range"]
            )
            archive["storage_layout"] = "separate source folders with canonical monthly output folder"
            archive["persistent_copies_created"] = archive["month_count"]

        bid, ask, info = load_from_bundle_dir(canonical_dir)
        present_months = sorted({x["month"] for x in info})
        assert_month_coverage(info, month_labels(TEN_START, TEN_END), "canonical archive")
        assert_aligned(bid, ask, "canonical archive")
        if sorted(set(bid.index.strftime("%Y-%m"))) != present_months:
            raise ValueError("canonical archive data month set mismatch")

        ranges = [
            ("ten_year", TEN_START, TEN_END),
            ("recovery_21m", RECOVERY_START, RECOVERY_END),
            ("combined_union", TEN_START, TEN_END),
        ]
        args.output_dir.mkdir(parents=True, exist_ok=True)
        outputs = {}
        for label, start, end in ranges:
            report, trades = run_baseline(
                bid, ask, start, end, args.risk_fraction, args.stop_atr,
                args.target_r, args.max_trades_per_day, events,
            )
            report["canonical_archive"] = {
                "path": archive["canonical_archive"],
                "months": len(info),
                "source_bundle_count": archive["source_bundle_count"],
                "storage_layout": archive["storage_layout"],
                "persistent_copies_created": archive["persistent_copies_created"],
                "bundle_sha256": {
                    month: item["sha256"] for month, item in archive["provenance"].items()
                },
            }
            report["parameters"] = {
                "risk_fraction": args.risk_fraction,
                "stop_atr": args.stop_atr,
                "target_r": args.target_r,
                "max_trades_per_day": args.max_trades_per_day,
                "flat_time_et": "16:00",
                "daily_loss_limit_r": 2.0,
                "risk_fraction_used_for_sizing": False,
                "event_calendar": str(args.event_calendar) if args.event_calendar else None,
                "event_count": len(events) if events is not None else 0,
                "event_blackout_minutes": 15 if events is not None else None,
                "includes_inferred_fomc_times": True if events is not None else None,
            }
            report["limitations"] = [
                "EMA baseline is a comparator, not an ICT strategy or a profitability claim.",
                "No event blackout is applied when --event-calendar is omitted; inferred FOMC times require sensitivity testing.",
                "No commissions or broker-specific slippage calibration.",
                "Dukascopy OTC feed may differ from LiteFinance quotes.",
                "All out-of-session raw rows are excluded before indicators and execution.",
            ]
            if label == "combined_union":
                report["archive_union"] = {
                    "unique_months": 120,
                    "source_overlap_months": archive["overlap_months_compared"],
                    "duplicate_source_bundles": archive["overlap_months_compared"],
                    "selected_source_per_month": True,
                    "overlap_audit_before_selection": archive["overlap_audit"],
                    "persistent_copies_created": archive["persistent_copies_created"],
                }
            report_path = args.output_dir / f"xauusd_{label}_2016-12_2026-11.json"
            if label == "recovery_21m":
                report_path = args.output_dir / "xauusd_recovery_21m_2025-03_2026-11.json"
            trades_path = args.output_dir / f"{report_path.stem}.trades.csv"
            report_path.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False, default=str) + "\n",
                encoding="utf-8",
            )
            trades.to_csv(trades_path, index=False)
            outputs[label] = {
                "report": str(report_path),
                "report_sha256": sha256_file(report_path),
                "trades": str(trades_path),
                "trades_sha256": sha256_file(trades_path),
                "trades_count": int(report["scenarios"]["base"].get("trades", 0)),
            }

        print(json.dumps({
            "status": "COMPLETED",
            "canonical_archive": archive["canonical_archive"],
            "canonical_months": archive["month_count"],
            "source_bundle_count": archive["source_bundle_count"],
            "overlap_months_compared": archive["overlap_months_compared"],
            "persistent_copies_created": archive["persistent_copies_created"],
            "outputs": outputs,
        }, ensure_ascii=False, indent=2))
        return 0
    finally:
        if temp_context is not None:
            temp_context.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())

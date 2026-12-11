#!/usr/bin/env python3
"""Generic, reusable XAUUSD M1 backtest over an arbitrary UTC date range.

Inputs (choose one):
  * --bid / --ask : one or more raw CSV files (timestamp,open,high,low,close,volume)
  * --bundle-dir   : directory of monthly .tar.gz bundles (bid+ask verified)
  * --raw-root     : canonical data/raw/dukascopy layout (+ optional --months)

Strategy (fixed baseline, do not tune to results):
  M15 EMA20/EMA50 crossover, ATR14, SL 1.5 ATR, TP 2R, 0.5% nominal risk,
  one position, max 2 entries per NY day, London/NY killzones, next-M1-open
  execution, Ask for long entry/Bid for long exit, Bid for short entry/Ask for
  short exit, SL-first same bar. Spread is embedded in Bid/Ask; not subtracted
  twice.

Outputs:
  * JSON report with input checksums, row counts, common/dropped timestamps,
    first/last UTC, trade metrics, slippage scenarios.
  * CSV trade ledger (base scenario).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
import sys
import tarfile
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.backtest_xauusd_ema_baseline import (
    make_signals, simulate, metrics, in_killzone,
)
from market_sessions import session_open_minute_series

try:
    from scripts.package_xauusd_month import verify_bundle as _verify_bundle
except Exception:  # pragma: no cover - optional dependency
    _verify_bundle = None

OHLC = ["open", "high", "low", "close"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_csv_bytes(data: bytes, label: str) -> pd.DataFrame:
    if len(data) < 20:
        raise ValueError(f"{label}: file too small")
    df = pd.read_csv(io.BytesIO(data))
    required = {"timestamp", *OHLC, "volume"}
    if df.empty or not required.issubset(df.columns):
        raise ValueError(f"{label}: missing required columns {required}")
    ts_raw = pd.to_numeric(df["timestamp"], errors="coerce")
    if ts_raw.isna().any():
        raise ValueError(f"{label}: invalid timestamp")
    ts = pd.to_datetime(ts_raw, unit="ms", utc=True, errors="coerce")
    if ts.isna().any():
        raise ValueError(f"{label}: invalid timestamp")
    # ordering must be present in the input; never sort silently
    if not ts.is_monotonic_increasing:
        raise ValueError(f"{label}: timestamps not ordered")
    if ts.duplicated().any():
        raise ValueError(f"{label}: duplicate timestamps in input")
    df = df.copy()
    df["timestamp"] = ts
    for c in OHLC + ["volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    if df[OHLC + ["volume"]].isna().any().any():
        raise ValueError(f"{label}: non-numeric OHLC/volume")
    values = df[OHLC].to_numpy(dtype="float64")
    if not pd.notna(values).all() or not (abs(values) < float("inf")).all():
        raise ValueError(f"{label}: non-finite OHLC")
    if (df[OHLC] <= 0).any().any():
        raise ValueError(f"{label}: non-positive OHLC")
    if (df["volume"] < 0).any() or df["volume"].isna().any():
        raise ValueError(f"{label}: invalid volume")
    # OHLC geometry
    o = df["open"].astype(float); h = df["high"].astype(float)
    l = df["low"].astype(float); c = df["close"].astype(float)
    bad = (h < o) | (h < c) | (l > o) | (l > c) | (h < l)
    if bad.any():
        raise ValueError(f"{label}: invalid OHLC geometry")
    df = df.set_index("timestamp")
    if df.index.has_duplicates:
        raise ValueError(f"{label}: duplicate timestamps in input")
    if not df.index.is_monotonic_increasing:
        raise ValueError(f"{label}: timestamps not ordered")
    return df


def filter_research_session(frame: pd.DataFrame) -> pd.DataFrame:
    """Exclude all source prints outside the modeled tradable XAUUSD session.

    Raw bundle bytes remain unchanged and auditable. This view is used only by
    research/backtest calculations, so holiday/weekend/maintenance prints and
    documented close-boundary bars cannot contaminate indicators or execution.
    """
    if frame.empty:
        return frame.copy()
    start = frame.index.min().floor("min")
    end = (frame.index.max() + pd.Timedelta(minutes=1)).ceil("min")
    expected = session_open_minute_series(start, end)
    mask = expected.reindex(frame.index).fillna(0).astype(bool)
    return frame.loc[mask].copy()


def load_csv_paths(paths: List[Path], side: str) -> Tuple[pd.DataFrame, List[dict]]:
    if not paths:
        raise ValueError(f"no {side} CSV files given")
    frames = []
    info = []
    for p in paths:
        data = p.read_bytes()
        df = parse_csv_bytes(data, f"{side}:{p.name}")
        frames.append(df)
        info.append({"path": str(p), "rows": len(df), "sha256": sha256_file(p),
                     "first_utc": df.index[0].isoformat(), "last_utc": df.index[-1].isoformat()})
    out = pd.concat(frames).sort_index()
    if out.index.has_duplicates:
        raise ValueError(f"{side}: duplicate timestamps across input files")
    return out, info


def load_from_bundle_dir(directory: Path) -> Tuple[pd.DataFrame, pd.DataFrame, List[dict]]:
    bundles = sorted(directory.glob("*.tar.gz"))
    if not bundles:
        raise ValueError(f"no .tar.gz bundles in {directory}")
    if _verify_bundle is None:
        raise RuntimeError("bundle verifier unavailable; cannot validate bundles")
    bid_frames, ask_frames = [], []
    info = []
    for bundle in bundles:
        import re
        m = re.search(r"xauusd-(\d{4}-\d{2})", bundle.name)
        month = m.group(1) if m else None
        if month is None:
            raise ValueError(f"{bundle.name}: cannot infer month for validation")
        # Fail-closed: any verification error stops the backtest
        manifest, members = _verify_bundle(bundle, month, 10000)
        # research_eligible already checked in verifier; double-check here
        if manifest.get("status") != "QC_PASSED" or manifest.get("research_eligible") is not True:
            raise ValueError(f"{bundle.name}: bundle not QC_PASSED/research_eligible")
        # exact member names from manifest
        bid_name = manifest["files"]["bid"]["file"]
        ask_name = manifest["files"]["ask"]["file"]
        bid_member = f"bid/{bid_name}"
        ask_member = f"ask/{ask_name}"
        if bid_member not in members or ask_member not in members:
            raise ValueError(f"{bundle.name}: missing bid/ask member")
        bid_df = parse_csv_bytes(members[bid_member], f"bid:{bundle.name}:{bid_member}")
        ask_df = parse_csv_bytes(members[ask_member], f"ask:{bundle.name}:{ask_member}")
        bid_frames.append(bid_df)
        ask_frames.append(ask_df)
        info.append({"bundle": str(bundle), "month": month,
                     "bid_rows": len(bid_df), "ask_rows": len(ask_df),
                     "manifest_status": manifest.get("status"),
                     "research_eligible": manifest.get("research_eligible"),
                     "first_utc": str(bid_df.index[0]), "last_utc": str(bid_df.index[-1])})
    bid = pd.concat(bid_frames).sort_index()
    ask = pd.concat(ask_frames).sort_index()
    if bid.index.has_duplicates:
        raise ValueError("duplicate timestamps in bid bundles")
    if ask.index.has_duplicates:
        raise ValueError("duplicate timestamps in ask bundles")
    return bid, ask, info


def load_from_raw_root(raw_root: Path, months: Optional[List[str]]) -> Tuple[pd.DataFrame, pd.DataFrame, List[dict]]:
    bid_root = raw_root / "bid"
    ask_root = raw_root / "ask"
    if months:
        bid_paths = []
        ask_paths = []
        for m in months:
            bs = sorted(bid_root.glob(f"xauusd-m1-bid-{m}-*.csv"))
            as_ = sorted(ask_root.glob(f"xauusd-m1-ask-{m}-*.csv"))
            if len(bs) != 1 or len(as_) != 1:
                raise ValueError(f"month {m}: expected exactly one bid and one ask csv")
            bid_paths.append(bs[0]); ask_paths.append(as_[0])
    else:
        bid_paths = sorted(bid_root.glob("*.csv"))
        ask_paths = sorted(ask_root.glob("*.csv"))
    bid, bid_info = load_csv_paths(bid_paths, "bid")
    ask, ask_info = load_csv_paths(ask_paths, "ask")
    info = [{"bid": b, "ask": a} for b, a in zip(bid_info, ask_info)]
    return bid, ask, info


def filter_range(df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    return df[(df.index >= start) & (df.index < end)]


def align_bid_ask(bid: pd.DataFrame, ask: pd.DataFrame):
    # Fail closed: never silently discard one-sided quote timestamps.
    for side, frame in (("Bid", bid), ("Ask", ask)):
        if frame.index.tz is None or str(frame.index.tz) != "UTC":
            raise ValueError(f"{side} timestamps must be timezone-aware UTC")
        if frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
            raise ValueError(f"{side} timestamps must be unique and increasing")
    bid_only = bid.index.difference(ask.index)
    ask_only = ask.index.difference(bid.index)
    if len(bid_only) or len(ask_only):
        first_bid = bid_only[0].isoformat() if len(bid_only) else None
        first_ask = ask_only[0].isoformat() if len(ask_only) else None
        raise ValueError(
            "Bid/Ask timestamps are not exactly aligned; "
            f"bid_only={len(bid_only)} first_bid_only={first_bid}; "
            f"ask_only={len(ask_only)} first_ask_only={first_ask}"
        )
    return bid, ask, 0, 0


def expected_month_labels(start: pd.Timestamp, end: pd.Timestamp) -> List[str]:
    """Calendar months intersecting the requested half-open UTC range."""
    if start >= end:
        raise ValueError("start must be earlier than end")
    first = start.normalize().replace(day=1)
    last = (end - pd.Timedelta(nanoseconds=1)).normalize().replace(day=1)
    return pd.date_range(first, last, freq="MS").strftime("%Y-%m").tolist()


def validate_month_coverage(
    bid: pd.DataFrame, ask: pd.DataFrame,
    start: pd.Timestamp, end: pd.Timestamp,
) -> Dict[str, Any]:
    """Fail closed if any requested calendar month is absent on either quote side.

    This is a month-presence gate, not a substitute for the strict monthly
    archive QC performed by package_xauusd_month.py.
    """
    expected = expected_month_labels(start, end)
    bid_months = sorted(set(pd.DatetimeIndex(bid.index).strftime("%Y-%m")))
    ask_months = sorted(set(pd.DatetimeIndex(ask.index).strftime("%Y-%m")))
    missing_bid = sorted(set(expected) - set(bid_months))
    missing_ask = sorted(set(expected) - set(ask_months))
    unexpected_bid = sorted(set(bid_months) - set(expected))
    unexpected_ask = sorted(set(ask_months) - set(expected))
    if missing_bid or missing_ask or unexpected_bid or unexpected_ask:
        raise ValueError(
            "calendar-month coverage mismatch; "
            f"expected={len(expected)} months {expected[0]}..{expected[-1]}; "
            f"missing_bid={missing_bid}; missing_ask={missing_ask}; "
            f"unexpected_bid={unexpected_bid}; unexpected_ask={unexpected_ask}"
        )
    return {
        "expected_months": len(expected),
        "first_month": expected[0],
        "last_month": expected[-1],
        "bid_months_present": len(bid_months),
        "ask_months_present": len(ask_months),
        "all_months_present_on_both_sides": True,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", required=True, help="UTC inclusive start (ISO)")
    ap.add_argument("--end", required=True, help="UTC exclusive end (ISO)")
    ap.add_argument("--bid", nargs="*", type=Path, default=None, help="Bid CSV files")
    ap.add_argument("--ask", nargs="*", type=Path, default=None, help="Ask CSV files")
    ap.add_argument("--bundle-dir", type=Path, default=None)
    ap.add_argument("--raw-root", type=Path, default=None)
    ap.add_argument("--months", nargs="*", default=None)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--trades-output", type=Path, default=None)
    ap.add_argument("--risk-fraction", type=float, default=0.005)
    ap.add_argument("--stop-atr", type=float, default=1.5)
    ap.add_argument("--target-r", type=float, default=2.0)
    ap.add_argument("--max-trades-per-day", type=int, default=2)
    ap.add_argument("--event-calendar", type=Path, default=None,
                    help="optional official BLS/FOMC event calendar CSV")
    args = ap.parse_args()
    events = pd.read_csv(args.event_calendar) if args.event_calendar else None

    start_ts = pd.Timestamp(args.start, tz="UTC")
    end_ts = pd.Timestamp(args.end, tz="UTC")
    if start_ts >= end_ts:
        raise SystemExit("--start must be before --end")

    # Load data
    if args.bundle_dir is not None:
        bid, ask, load_info = load_from_bundle_dir(args.bundle_dir)
    elif args.raw_root is not None:
        bid, ask, load_info = load_from_raw_root(args.raw_root, args.months)
    elif args.bid is not None and args.ask is not None:
        bid, bid_info = load_csv_paths([Path(p) for p in args.bid], "bid")
        ask, ask_info = load_csv_paths([Path(p) for p in args.ask], "ask")
        load_info = [{"bid": b, "ask": a} for b, a in zip(bid_info, ask_info)]
    else:
        raise SystemExit("provide --bid/--ask, --bundle-dir, or --raw-root")

    # Filter range and fail closed if an entire requested calendar month is absent.
    bid = filter_research_session(filter_range(bid, start_ts, end_ts))
    ask = filter_research_session(filter_range(ask, start_ts, end_ts))
    month_coverage = validate_month_coverage(bid, ask, start_ts, end_ts)

    if bid.empty or ask.empty:
        raise SystemExit("no data in requested range")

    # Strict alignment: a one-sided quote timestamp is a data-quality failure,
    # not a row to silently drop before calculating signals or fills.
    bid_aligned, ask_aligned, bid_only, ask_only = align_bid_ask(bid, ask)
    common = bid_aligned.index
    if len(common) == 0:
        raise SystemExit("no common timestamps between Bid and Ask")

    # Check conflicts: same timestamp different? already aligned by ts
    # Check price conflicts across overlapping sources? handled at load (fail on dup)

    # Time gaps in common series
    common_idx = pd.DatetimeIndex(common)
    gaps = []
    if len(common_idx) > 1:
        deltas = common_idx.to_series().diff().dt.total_seconds().dropna()
        for i, d in enumerate(deltas, start=1):
            if d > 60:
                gaps.append({"start": common_idx[i-1].isoformat(), "end": common_idx[i].isoformat(),
                             "duration_seconds": float(d)})

    # Run strategy using ema_baseline make_signals (expects M1 DataFrames)
    # Need bid/ask as DataFrames with OHLC and timestamp index
    signals = make_signals(bid_aligned, ask_aligned)

    scenarios = {}
    trades_base = None
    for name, slip in (("base", 0.0), ("slippage_0_05", 0.05), ("slippage_0_10", 0.10),
                       ("slippage_1_5x", 0.15), ("slippage_2x", 0.20)):
        t = simulate(bid_aligned, ask_aligned, signals, risk_fraction=args.risk_fraction,
                     stop_atr=args.stop_atr, target_r=args.target_r,
                     max_trades_per_day=args.max_trades_per_day, slippage=slip,
                     flat_time_et="16:00", daily_loss_limit_r=2.0,
                     events=events, event_blackout_minutes=15, include_inferred_events=True)
        scenarios[name] = metrics(t)
        if name == "base":
            trades_base = t

    # Input checksums
    bid_sha = sha256_bytes(bid.to_csv().encode()) if False else None
    # compute per-file checksums already in load_info; aggregate
    bid_files = []
    ask_files = []
    if isinstance(load_info, list):
        for entry in load_info:
            if isinstance(entry, dict):
                if "path" in entry and "bid" not in entry:
                    bid_files.append(entry)
                elif "bid" in entry:
                    bid_files.append(entry["bid"])
                    ask_files.append(entry["ask"])
                elif "bundle" in entry:
                    bid_files.append({"path": entry["bundle"], "sha256": entry.get("bid_sha256")})
                    ask_files.append({"path": entry["bundle"], "sha256": entry.get("ask_sha256")})

    # Build checksum summary from aligned data content
    bid_content_sha = sha256_bytes(bid_aligned.to_csv().encode())
    ask_content_sha = sha256_bytes(ask_aligned.to_csv().encode())

    report = {
        "status": "COMPLETED",
        "strategy": "M15 EMA20/EMA50 crossover, ATR14 stop 1.5x, target 2R",
        "execution": "next M1 open; long Ask/Bid, short Bid/Ask; SL-first; no synthetic bars",
        "filters": "New York London/NY killzones; max 2 entries per NY day; one open position",
        "risk_model": "0.5% nominal risk per trade; results reported in R, no account compounding",
        "range": {"start": args.start, "end_exclusive": args.end},
        "dataset": {
            "bid_rows": len(bid),
            "ask_rows": len(ask),
            "bid_rows_in_range": len(bid),
            "ask_rows_in_range": len(ask),
            "common_timestamps": len(common),
            "bid_only_dropped": bid_only,
            "ask_only_dropped": ask_only,
            "total_dropped": bid_only + ask_only,
            "time_gap_count": len(gaps),
            "time_gaps": gaps,
            "calendar_month_coverage": month_coverage,
            "first_utc": common[0].isoformat() if common else None,
            "last_utc": common[-1].isoformat() if common else None,
            "bid_content_sha256": bid_content_sha,
            "ask_content_sha256": ask_content_sha,
        },
        "input_files": {"bid": bid_files, "ask": ask_files, "load_info": load_info},
        "parameters": {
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
        },
        "scenarios": scenarios,
        "limitations": [
            "Baseline comparator only, not an ICT setup.",
            "No event blackout is applied when --event-calendar is omitted; inferred FOMC times require sensitivity testing.",
            "No commissions or broker-specific slippage calibration.",
            "Results depend on input data validity; unverified months must not be presented as real.",
        ],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False, default=str) + "\n", encoding="utf-8")

    if args.trades_output is None:
        trades_path = args.output.with_name(args.output.stem + ".trades.csv")
    else:
        trades_path = args.trades_output
    trades_path.parent.mkdir(parents=True, exist_ok=True)
    if trades_base is not None:
        trades_base.to_csv(trades_path, index=False)
    else:
        pd.DataFrame().to_csv(trades_path, index=False)

    print(json.dumps({"status": "COMPLETED", "output": str(args.output), "trades": str(trades_path),
                      "trades_count": int(scenarios.get("base", {}).get("trades", 0))}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

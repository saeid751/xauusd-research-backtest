#!/usr/bin/env python3
"""Flat-archive XAUUSD backtest runner using the corrected QA execution engine.

The raw BID/ASK M1 CSVs remain immutable. This runner validates monthly coverage,
filters the modeled session, audits expected-open M1 gaps, and uses the corrected
QA EMA engine (true Bid M1 high/low ATR, event blackout, daily loss limit,
16:00 ET flatten, and scheduled session-close flatten). Results are R-multiples,
not position-sized account-equity returns.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
QA_SCRIPTS = ROOT / "qa" / "scripts"
if str(QA_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(QA_SCRIPTS))

# Reuse the strict flat-CSV loader and session/month validation.
from scripts import backtest_xauusd_range as range_io
from market_sessions import session_open_minute_series, last_expected_open_minute_mask

# This top-level import resolves to qa/scripts, not scripts/.
from backtest_xauusd_ema_baseline import make_signals, simulate, metrics


SLIPPAGE_CASES = (
    ("base", 0.00),
    ("slippage_0_05", 0.05),
    ("slippage_0_10", 0.10),
    ("slippage_0_15", 0.15),
    ("slippage_0_20", 0.20),
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_transfer_manifest(manifest_path: Path, file_info: list[dict[str, Any]]) -> dict[str, Any]:
    """Verify loaded raw files against the Kaggle transfer manifest.

    SHA-256 is checked when the transfer manifest provides it; size is always
    checked. The separate GitHub archive manifest is the mandatory SHA source
    for the full-history Kaggle run.
    """
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    rows = manifest.get("files")
    if not isinstance(rows, list) or not rows:
        raise ValueError("transfer manifest must contain a non-empty files list")
    by_name = {str(row.get("name")): row for row in rows if row.get("name")}
    if len(by_name) != len(rows):
        raise ValueError("transfer manifest contains missing or duplicate file names")
    names = [Path(str(info["path"])).name for info in file_info]
    if len(names) != 566 or len(set(names)) != len(names):
        raise ValueError(f"expected 566 unique full-history M1 source files, got {len(names)}")
    verified_bytes = 0
    sha_verified = 0
    for info, name in zip(file_info, names):
        row = by_name.get(name)
        if row is None:
            raise ValueError(f"transfer manifest missing raw file {name}")
        expected_size = row.get("size")
        expected_sha = row.get("sha256") or row.get("sha256_hex")
        if expected_size is None:
            raise ValueError(f"transfer manifest lacks file size for {name}")
        if int(info.get("size_bytes", -1)) != int(expected_size):
            raise ValueError(f"transfer manifest size mismatch for {name}")
        if expected_sha:
            if str(info.get("sha256", "")).lower() != str(expected_sha).lower():
                raise ValueError(f"transfer manifest SHA-256 mismatch for {name}")
            sha_verified += 1
        verified_bytes += int(expected_size)
    return {
        "status": "PASS",
        "manifest_path": str(manifest_path),
        "manifest_sha256": sha256_file(manifest_path),
        "manifest_file_count": len(rows),
        "verified_raw_m1_file_count": len(names),
        "verified_raw_m1_bytes": verified_bytes,
        "sha256_verified_raw_file_count": sha_verified,
        "verification": "all raw file sizes checked; SHA-256 checked where present in Kaggle transfer manifest",
    }


def verify_github_archive_manifest(manifest_path: Path, file_info: list[dict[str, Any]]) -> dict[str, Any]:
    """Verify all 566 loaded BID/ASK files against the GitHub canonical archive manifest."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    bundles = manifest.get("bundles")
    if not isinstance(bundles, list) or len(bundles) != 283:
        raise ValueError(f"GitHub archive manifest must contain 283 bundles, got {len(bundles or [])}")
    expected = {}
    for bundle in bundles:
        for side in ("bid", "ask"):
            name = bundle.get(f"{side}_file")
            if not name or name in expected:
                raise ValueError(f"GitHub archive manifest has missing/duplicate {side} filename: {name}")
            expected[name] = {
                "sha256": bundle.get(f"{side}_sha256"),
                "size": bundle.get(f"{side}_size"),
                "rows": bundle.get(f"{side}_rows"),
                "first": bundle.get(f"{side}_first"),
                "last": bundle.get(f"{side}_last"),
            }
    names = [Path(str(info["path"])).name for info in file_info]
    if len(names) != 566 or len(set(names)) != len(names):
        raise ValueError(f"expected 566 unique full-history M1 source files, got {len(names)}")
    verified_bytes = 0
    for info, name in zip(file_info, names):
        row = expected.get(name)
        if row is None:
            raise ValueError(f"GitHub archive manifest missing raw file {name}")
        if not row["sha256"] or row["size"] is None or row["rows"] is None:
            raise ValueError(f"GitHub archive manifest lacks SHA/size/rows for {name}")
        if str(info.get("sha256", "")).lower() != str(row["sha256"]).lower():
            raise ValueError(f"GitHub archive SHA-256 mismatch for {name}")
        if int(info.get("size_bytes", -1)) != int(row["size"]):
            raise ValueError(f"GitHub archive size mismatch for {name}")
        if int(info.get("rows", -1)) != int(row["rows"]):
            raise ValueError(f"GitHub archive row-count mismatch for {name}")
        if not row["first"] or not row["last"]:
            raise ValueError(f"GitHub archive manifest lacks timestamp bounds for {name}")
        if pd.Timestamp(info["first_utc"]) != pd.Timestamp(row["first"]):
            raise ValueError(f"GitHub archive first-timestamp mismatch for {name}")
        if pd.Timestamp(info["last_utc"]) != pd.Timestamp(row["last"]):
            raise ValueError(f"GitHub archive last-timestamp mismatch for {name}")
        verified_bytes += int(row["size"])
    return {
        "status": "PASS",
        "manifest_path": str(manifest_path),
        "manifest_sha256": sha256_file(manifest_path),
        "manifest_created_utc": manifest.get("created_utc"),
        "archive_total_months": manifest.get("total_months"),
        "verified_raw_m1_file_count": len(names),
        "verified_raw_m1_bytes": verified_bytes,
        "verification": "actual loaded raw CSV bytes SHA-256, size, row count and first/last UTC timestamps compared with GitHub data/output/xauusd_all/manifest.json",
    }


def gap_runs(missing: pd.DatetimeIndex) -> list[dict[str, Any]]:
    if len(missing) == 0:
        return []
    ordered = pd.DatetimeIndex(missing).sort_values()
    out: list[dict[str, Any]] = []
    first = previous = ordered[0]
    count = 1
    for ts in ordered[1:]:
        if ts - previous == pd.Timedelta(minutes=1):
            count += 1
        else:
            out.append({"start_utc": first.isoformat(), "end_utc": previous.isoformat(), "minutes": count})
            first = ts
            count = 1
        previous = ts
    out.append({"start_utc": first.isoformat(), "end_utc": previous.isoformat(), "minutes": count})
    return out


def annotate_gap_exposure(trades: pd.DataFrame, missing: pd.DatetimeIndex) -> pd.DataFrame:
    """Flag trades whose holding interval crosses any expected-open M1 gap.

    Keep exposed trades in the full ledger, but report gap-free performance
    separately; never synthesize candles or silently treat a gap as flat.
    """
    out = trades.copy()
    if out.empty:
        out["gap_exposed_missing_minutes"] = pd.Series(dtype="int64")
        out["gap_exposed"] = pd.Series(dtype="bool")
        return out
    if "entry_time" not in out or "exit_time" not in out:
        raise ValueError("trade ledger must include entry_time and exit_time")
    gap_ns = pd.DatetimeIndex(missing).sort_values().asi8
    entry_ns = pd.to_datetime(out["entry_time"], utc=True, errors="raise").astype("int64").to_numpy()
    exit_ns = pd.to_datetime(out["exit_time"], utc=True, errors="raise").astype("int64").to_numpy()
    left = np.searchsorted(gap_ns, entry_ns, side="right")
    right = np.searchsorted(gap_ns, exit_ns, side="right")
    counts = right - left
    out["gap_exposed_missing_minutes"] = counts.astype("int64")
    out["gap_exposed"] = counts > 0
    return out

def load_event_calendar(csv_path: Path, metadata_path: Path, months: list[str]):
    events = pd.read_csv(csv_path)
    required = {"event_type", "timestamp_utc", "time_status"}
    if not required.issubset(events.columns):
        raise ValueError(f"event calendar missing columns: {sorted(required - set(events.columns))}")
    events["timestamp_utc"] = pd.to_datetime(events["timestamp_utc"], utc=True, errors="raise")
    if events["timestamp_utc"].isna().any():
        raise ValueError("event calendar contains invalid UTC timestamps")
    if events.duplicated(["event_type", "timestamp_utc"]).any():
        raise ValueError("event calendar contains duplicate event_type/timestamp_utc rows")

    meta = json.loads(metadata_path.read_text(encoding="utf-8"))
    expected_csv_sha = meta.get("csv_sha256")
    if expected_csv_sha:
        actual_csv_sha = sha256_file(csv_path)
        if actual_csv_sha.lower() != str(expected_csv_sha).lower():
            raise ValueError("event calendar CSV SHA-256 does not match its metadata")
        meta["csv_sha256_verified"] = True
    else:
        meta["csv_sha256_verified"] = False
    meta["metadata_sha256"] = sha256_file(metadata_path)
    status = meta.get("status")
    if status not in {"PASS", "PASS_WITH_INFERRED_FOMC_TIMES"}:
        raise ValueError(f"event calendar is not certified: status={status}")
    unresolved_pages = meta.get("unresolved_fomc_pages", meta.get("unresolved", []))
    if unresolved_pages:
        raise ValueError(f"event calendar has unresolved source pages: {len(unresolved_pages)}")

    coverage = meta.get("bls_month_coverage")
    if coverage:
        by_type = coverage.get("by_type", {})
        for event_type in ("NFP", "CPI"):
            item = by_type.get(event_type)
            if not item:
                raise ValueError(f"event metadata missing BLS coverage for {event_type}")
            unexplained = item.get("unexplained_missing_reference_months", [])
            duplicates = item.get("duplicate_reference_months", [])
            unexpected = item.get("unexpected_reference_months", [])
            if unexplained or duplicates or unexpected:
                raise ValueError(
                    f"{event_type} reference-period coverage invalid: "
                    f"unexplained_missing={unexplained}, duplicates={duplicates}, unexpected={unexpected}"
                )
    else:
        # Backward-compatible validation for small synthetic test calendars.
        expected = set(months)
        for event_type in ("NFP", "CPI"):
            actual = set(events.loc[events["event_type"] == event_type, "timestamp_utc"].dt.strftime("%Y-%m"))
            missing = sorted(expected - actual)
            if missing:
                raise ValueError(f"{event_type} calendar missing months: {missing}")
    return events, meta


def run_range(
    data_dir: Path,
    start: str,
    end_exclusive: str,
    event_calendar: Path,
    event_metadata: Path,
    output_dir: Path,
    label: str,
    transfer_manifest: Path | None = None,
    source_manifest: Path | None = None,
) -> dict[str, Any]:
    start_ts = pd.Timestamp(start)
    end_ts = pd.Timestamp(end_exclusive)
    if start_ts.tzinfo is None:
        start_ts = start_ts.tz_localize("UTC")
    else:
        start_ts = start_ts.tz_convert("UTC")
    if end_ts.tzinfo is None:
        end_ts = end_ts.tz_localize("UTC")
    else:
        end_ts = end_ts.tz_convert("UTC")
    if start_ts >= end_ts:
        raise ValueError("start must be before end_exclusive")

    months = range_io.expected_month_labels(start_ts, end_ts)
    bid_paths = [data_dir / f"XAUUSD_{m}_M1_BID.csv" for m in months]
    ask_paths = [data_dir / f"XAUUSD_{m}_M1_ASK.csv" for m in months]
    missing_paths = [str(p) for p in bid_paths + ask_paths if not p.is_file()]
    if missing_paths:
        raise FileNotFoundError(f"{label}: missing raw source files: {missing_paths[:10]}")

    bid_all, bid_info = range_io.load_csv_paths(bid_paths, "bid")
    ask_all, ask_info = range_io.load_csv_paths(ask_paths, "ask")
    transfer_audit = None
    if transfer_manifest is not None:
        transfer_audit = verify_transfer_manifest(transfer_manifest, bid_info + ask_info)
    github_manifest_audit = None
    if source_manifest is not None:
        github_manifest_audit = verify_github_archive_manifest(source_manifest, bid_info + ask_info)
    bid = range_io.filter_research_session(range_io.filter_range(bid_all, start_ts, end_ts))
    ask = range_io.filter_research_session(range_io.filter_range(ask_all, start_ts, end_ts))
    month_coverage = range_io.validate_month_coverage(bid, ask, start_ts, end_ts)
    if not bid.index.equals(ask.index):
        common = bid.index.intersection(ask.index)
        raise ValueError(
            f"{label}: BID/ASK research-session timestamps differ; "
            f"bid_only={len(bid.index.difference(ask.index))}, "
            f"ask_only={len(ask.index.difference(bid.index))}, common={len(common)}"
        )
    if bid.empty:
        raise ValueError(f"{label}: no research-session M1 data")

    expected = session_open_minute_series(start_ts, end_ts)
    expected_open = expected.loc[expected.astype(bool)].index
    missing = expected_open.difference(bid.index)
    unexpected = bid.index.difference(expected_open)
    coverage = {
        "expected_open_m1_minutes": int(len(expected_open)),
        "actual_open_m1_minutes": int(len(bid)),
        "missing_expected_open_minutes": int(len(missing)),
        "unexpected_minutes_after_session_filter": int(len(unexpected)),
        "missing_gap_runs": gap_runs(missing),
            "gap_policy": "No missing M1 candles are synthesized; trades spanning any missing expected-open minute are flagged and excluded from gap-free metrics.",
    }

    events, event_meta = load_event_calendar(event_calendar, event_metadata, months)
    signals = make_signals(bid, ask)
    session_close_mask = last_expected_open_minute_mask(bid.index).to_numpy(dtype=bool)

    output_dir.mkdir(parents=True, exist_ok=True)
    scenario_results: dict[str, Any] = {}
    trade_files: dict[str, str] = {}
    for case_name, blackout_minutes, include_inferred, slippage_cases, zero_spread in (
        ("zero_spread_all_events_15m", 15, True, SLIPPAGE_CASES, True),
        ("source_bid_ask_all_events_15m", 15, True, SLIPPAGE_CASES, False),
        ("zero_spread_explicit_only_15m", 15, False, (("slippage_0_10", 0.10),), True),
        ("zero_spread_all_events_30m", 30, True, (("slippage_0_10", 0.10),), True),
    ):
        scenario_results[case_name] = {}
        for slip_name, slip in slippage_cases:
            trades = simulate(
                bid, ask, signals,
                risk_fraction=0.005,
                stop_atr=1.5,
                target_r=2.0,
                max_trades_per_day=2,
                slippage=slip,
                flat_time_et="16:00",
                daily_loss_limit_r=2.0,
                events=events,
                event_blackout_minutes=blackout_minutes,
                include_inferred_events=include_inferred,
                session_close_mask=session_close_mask,
                zero_spread=zero_spread,
            )
            trades = annotate_gap_exposure(trades, missing)
            full_metrics = metrics(trades)
            gap_free = trades.loc[~trades["gap_exposed"]]
            gap_exposed = trades.loc[trades["gap_exposed"]]
            full_metrics["zero_spread"] = bool(zero_spread)
            full_metrics["gap_exposed_trades"] = int(len(gap_exposed))
            full_metrics["gap_exposed_missing_minutes"] = int(trades["gap_exposed_missing_minutes"].sum())
            full_metrics["gap_free_metrics"] = metrics(gap_free)
            full_metrics["gap_exposed_metrics"] = metrics(gap_exposed)
            scenario_results[case_name][slip_name] = full_metrics
            if case_name == "zero_spread_all_events_15m" and slip_name in {"base", "slippage_0_10", "slippage_0_20"}:
                trade_path = output_dir / f"{label}_trades_zero_spread_{slip_name}.csv"
                trades.to_csv(trade_path, index=False)
                trade_files[f"zero_spread_{slip_name}"] = trade_path.name
            if case_name == "source_bid_ask_all_events_15m" and slip_name == "base":
                trade_path = output_dir / f"{label}_trades_source_bid_ask_base.csv"
                trades.to_csv(trade_path, index=False)
                trade_files["source_bid_ask_base"] = trade_path.name

    source_spread = (ask["close"].astype(float) - bid["close"].astype(float)).clip(lower=0)
    source_spread_stats = {
        "mean": float(source_spread.mean()),
        "median": float(source_spread.median()),
        "p95": float(source_spread.quantile(0.95)),
        "max": float(source_spread.max()),
    }

    report = {
        "status": ("COMPLETED_R_MULTIPLE_BASELINE_WITH_GAPS_QUARANTINED"
                   if len(missing) else "COMPLETED_R_MULTIPLE_BASELINE"),
        "range": {"start_utc": start_ts.isoformat(), "end_exclusive_utc": end_ts.isoformat(),
                  "months": len(months), "first_month": months[0], "last_month": months[-1]},
        "strategy": "M15 EMA20/EMA50 crossover; ATR14 from actual Bid M1 high/low; SL 1.5 ATR; TP 2R",
        "execution": "next M1 open; long Ask/Bid, short Bid/Ask; SL-first; no synthetic bars",
        "filters": {
            "killzones": ["London 02:00-05:00 ET", "New York AM 07:00-10:00 ET"],
            "one_open_position": True,
            "max_entries_per_NY_day": 2,
            "daily_realized_plus_open_loss_limit_r": -2.0,
            "flat_time_et": "16:00",
            "scheduled_session_close_flatten": True,
            "event_blackout": "NFP/CPI/FOMC +/-15 minutes (primary), with explicit-only and +/-30m sensitivities",
        },
        "risk_model": "R-multiples only; 0.5% nominal risk is not applied to position sizing or account-equity returns",
        "execution_spread_assumption": {
            "primary": "zero_spread_midpoint (user-stated LiteFinance spread assumption)",
            "sensitivity": "source_bid_ask (Dukascopy variable spread preserved once)",
            "commission": "not modeled; broker commission rate was not supplied",
            "source_spread_stats_price_units": source_spread_stats,
        },
        "dataset": {
            "bid_rows": int(len(bid)),
            "ask_rows": int(len(ask)),
            "first_utc": bid.index[0].isoformat(),
            "last_utc": bid.index[-1].isoformat(),
            "bid_ask_timestamps_identical": True,
            "month_coverage": month_coverage,
            "expected_open_m1_coverage": coverage,
            "transfer_manifest_verification": transfer_audit,
            "github_source_manifest_verification": github_manifest_audit,
            "bid_input_files": bid_info,
            "ask_input_files": ask_info,
        },
        "event_calendar": {
            "csv": str(event_calendar),
            "metadata": str(event_metadata),
            "sha256": sha256_file(event_calendar),
            "csv_sha256_verified": event_meta.get("csv_sha256_verified"),
            "metadata_sha256": event_meta.get("metadata_sha256"),
            "status": event_meta.get("status"),
            "counts_by_type": event_meta.get("counts_by_type"),
            "counts_by_time_status": event_meta.get("counts_by_time_status"),
            "unresolved_source_pages": len(event_meta.get("unresolved_fomc_pages", event_meta.get("unresolved", []))),
            "events_in_calendar": int(len(events)),
        },
        "parameters": {
            "stop_atr": 1.5, "target_r": 2.0, "max_trades_per_day": 2,
            "flat_time_et": "16:00", "daily_loss_limit_r": 2.0,
            "event_blackout_minutes_primary": 15, "risk_fraction_applied": False,
        },
        "scenarios": scenario_results,
        "trade_ledgers": trade_files,
        "limitations": [
            "EMA crossover is a baseline comparator, not an ICT setup.",
            "R-multiple statistics only; no contract quantity, account-equity curve or compounding.",
            "No commissions; slippage is an explicit absolute-price stress, not broker-calibrated spread.",
            "FOMC inferred timestamps are flagged by source metadata; compare explicit-only and wider-window sensitivities.",
            "Unscheduled emergency FOMC announcements are not exhaustively enumerated by the regular-meeting crawler.",
            "Trades spanning missing expected-open M1 minutes remain in the full ledger but are separately flagged; gap-free metrics exclude them.",
        ],
    }
    out_path = output_dir / f"{label}_corrected_ema_baseline.json"
    out_path.write_text(json.dumps(report, indent=2, allow_nan=False, default=str) + "\n", encoding="utf-8")
    return report


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, required=True)
    p.add_argument("--event-calendar", type=Path, required=True)
    p.add_argument("--event-metadata", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--start", required=True)
    p.add_argument("--end-exclusive", required=True)
    p.add_argument("--label", required=True)
    p.add_argument("--transfer-manifest", type=Path, default=None)
    p.add_argument("--source-manifest", type=Path, default=None)
    a = p.parse_args()
    report = run_range(a.data_dir, a.start, a.end_exclusive, a.event_calendar,
                       a.event_metadata, a.output_dir, a.label, a.transfer_manifest,
                       a.source_manifest)
    print(json.dumps({"status": report["status"], "range": report["range"],
                      "scenarios": report["scenarios"]}, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

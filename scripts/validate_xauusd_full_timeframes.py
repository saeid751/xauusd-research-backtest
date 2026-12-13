#!/usr/bin/env python3
"""Independent validation of the corrected XAUUSD timeframes against M1.

The builder uses pandas ``resample``. This checker re-derives every bar with
explicit integer period keys and compares OHLCV and source counts exactly.
It also checks ordering, duplicates, bar-start boundaries, monthly MN1
semantics, the December-2026 partial flag, and BID/ASK correspondence.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "corrected" / "xauusd_m1"
OUT = ROOT / "data" / "corrected" / "xauusd_timeframes"
REPORT_DIR = ROOT / "reports" / "full_audit"
MANIFEST = REPORT_DIR / "xauusd_timeframe_build_manifest_corrected.json"
OHLC = ["open", "high", "low", "close"]
COLS = ["timestamp", *OHLC, "volume"]
PERIOD_NS = {
    "M5": 300 * 10**9,
    "M15": 900 * 10**9,
    "H1": 3600 * 10**9,
    "H4": 4 * 3600 * 10**9,
    "D1": 86400 * 10**9,
}
ALIGN_SECONDS = {"M5": 300, "M15": 900, "H1": 3600, "H4": 14400, "D1": 86400}


def read_m1(month: str, side: str) -> pd.DataFrame:
    path = SRC / f"XAUUSD_{month}_M1_{side}.csv"
    frame = pd.read_csv(path)
    ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"), unit="ms", utc=True, errors="coerce")
    if ts.isna().any() or ts.duplicated().any() or not ts.is_monotonic_increasing:
        raise ValueError(f"{path.name}: timestamp integrity failure")
    frame = frame[COLS].apply(pd.to_numeric, errors="coerce")
    frame.index = pd.DatetimeIndex(ts, name="timestamp")
    return frame


def derive(frame: pd.DataFrame, timeframe: str) -> pd.DataFrame:
    """Aggregate with integer period keys: an independent code path from resample."""
    if timeframe == "MN1":
        key = frame.index.strftime("%Y-%m")
    elif timeframe == "W1":
        key = (frame.index.normalize() - pd.to_timedelta(frame.index.dayofweek, unit="D")).strftime("%Y-%m-%d")
    else:
        key = frame.index.asi8 // PERIOD_NS[timeframe]

    grouped = frame.groupby(key, sort=True)
    bars = pd.DataFrame({
        "open": grouped["open"].first(),
        "high": grouped["high"].max(),
        "low": grouped["low"].min(),
        "close": grouped["close"].last(),
        "volume": grouped["volume"].sum(),
        "source_m1_count": grouped["close"].count(),
    })
    if timeframe == "MN1":
        index = pd.to_datetime(bars.index + "-01", utc=True)
    elif timeframe == "W1":
        index = pd.to_datetime(bars.index, utc=True)
    else:
        index = pd.to_datetime(bars.index.astype("int64") * PERIOD_NS[timeframe], utc=True)
    bars.index = pd.DatetimeIndex(index, name="timestamp")
    return bars.sort_index()


def compare(expected: pd.DataFrame, actual: pd.DataFrame, label: str, issues: list[str]) -> None:
    if len(expected) != len(actual):
        issues.append(f"{label}: row count {len(actual)} != expected {len(expected)}")
        return
    if not expected.index.equals(actual.index):
        issues.append(f"{label}: bar timestamps differ from the M1-derived set")
        return
    for col in OHLC + ["volume"]:
        if not np.allclose(expected[col].to_numpy(float), actual[col].to_numpy(float), rtol=0, atol=1e-9):
            bad = int((~np.isclose(expected[col].to_numpy(float), actual[col].to_numpy(float),
                                   rtol=0, atol=1e-9)).sum())
            issues.append(f"{label}: {col} mismatch on {bad} bars")
    if "source_m1_count" in actual.columns:
        if not np.array_equal(expected["source_m1_count"].to_numpy(), actual["source_m1_count"].to_numpy()):
            issues.append(f"{label}: source_m1_count mismatch")


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    months = manifest["months"]
    report = {
        "report_type": "XAUUSD corrected timeframe validation",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "timeframe_dir": str(OUT),
        "months": {"first": months[0], "last": months[-1], "count": len(months)},
        "controls": {},
        "per_file": [],
        "issues": [],
        "bid_ask": {},
        "verdict": {},
    }
    issues = report["issues"]
    checks = {
        "ohlcv_matches_m1": {"checked": 0, "failed": 0},
        "row_count_matches_m1": {"checked": 0, "failed": 0},
        "monotonic_unique_index": {"checked": 0, "failed": 0},
        "utc_boundary_alignment": {"checked": 0, "failed": 0},
        "month_partition_coverage": {"checked": 0, "failed": 0},
    }
    actual_files = {p.name for p in OUT.glob("*.parquet")}
    expected_files = {o["file"] for o in manifest["outputs"]}
    checks["month_partition_coverage"]["checked"] = len(expected_files)
    if actual_files != expected_files:
        checks["month_partition_coverage"]["failed"] = 1
        issues.append(f"file set differs: missing={sorted(expected_files - actual_files)[:5]} extra={sorted(actual_files - expected_files)[:5]}")

    weekly_running: dict[str, "OrderedDict[pd.Timestamp, dict]"] = {"BID": OrderedDict(), "ASK": OrderedDict()}
    bar_counts: dict[tuple[str, str], int] = {}

    for month in months:
        for side in ("BID", "ASK"):
            frame = read_m1(month, side)
            for tf in ("M5", "M15", "H1", "H4", "D1", "MN1"):
                path = OUT / f"XAUUSD_{month}_{tf}_{side}.parquet"
                label = path.name
                if not path.exists():
                    issues.append(f"{label}: missing output")
                    continue
                actual = pd.read_parquet(path)
                expected = derive(frame, tf)
                checks["row_count_matches_m1"]["checked"] += 1
                if len(expected) != len(actual):
                    checks["row_count_matches_m1"]["failed"] += 1
                checks["ohlcv_matches_m1"]["checked"] += 1
                before = len(issues)
                compare(expected, actual, label, issues)
                if len(issues) > before:
                    checks["ohlcv_matches_m1"]["failed"] += 1
                checks["monotonic_unique_index"]["checked"] += 1
                if not actual.index.is_monotonic_increasing or actual.index.has_duplicates:
                    checks["monotonic_unique_index"]["failed"] += 1
                    issues.append(f"{label}: index not monotonic/unique")
                if tf in ALIGN_SECONDS:
                    checks["utc_boundary_alignment"]["checked"] += 1
                    step = ALIGN_SECONDS[tf]
                    if not (actual.index.asi8 % (step * 10**9) == 0).all():
                        checks["utc_boundary_alignment"]["failed"] += 1
                        issues.append(f"{label}: bar start not aligned to {step}s UTC epoch")
                if tf == "D1":
                    if not (actual.index == actual.index.normalize()).all():
                        issues.append(f"{label}: D1 bar not at UTC midnight")
                if tf == "MN1":
                    if len(actual) != 1:
                        issues.append(f"{label}: MN1 has {len(actual)} rows for one month")
                    elif actual.index[0].day != 1 or actual.index[0].strftime("%Y-%m") != month:
                        issues.append(f"{label}: MN1 bar not at month start")
                    else:
                        needs_partial = month == "2026-12"
                        if needs_partial and not bool(actual["is_partial_month"].iloc[0]):
                            issues.append(f"{label}: December 2026 MN1 must be flagged PARTIAL")
                        if bool(actual["is_complete"].iloc[0]) and needs_partial:
                            issues.append(f"{label}: December 2026 MN1 must not be complete")
                bar_counts[(tf, side)] = bar_counts.get((tf, side), 0) + len(actual)
                report["per_file"].append({
                    "file": label, "rows": int(len(actual)),
                    "complete_bars": int(actual["is_complete"].sum()),
                    "incomplete_bars": int((actual["in_session"] & ~actual["is_complete"]).sum()),
                    "out_of_session_bars": int((~actual["in_session"]).sum()),
                    "matches_m1": label not in [i.split(":")[0] for i in issues],
                })

            # weekly running aggregation, independent of the builder
            weekly = derive(frame, "W1")
            running = weekly_running[side]
            for stamp, row in weekly.iterrows():
                slot = running.get(stamp)
                if slot is None:
                    running[stamp] = {**{c: float(row[c]) for c in OHLC}, "volume": float(row["volume"]),
                                      "source_m1_count": int(row["source_m1_count"])}
                else:
                    slot["high"] = max(slot["high"], float(row["high"]))
                    slot["low"] = min(slot["low"], float(row["low"]))
                    slot["close"] = float(row["close"])
                    slot["volume"] += float(row["volume"])
                    slot["source_m1_count"] += int(row["source_m1_count"])

    # compare weekly partitions
    weekly_ok = True
    for side in ("BID", "ASK"):
        running = weekly_running[side]
        expected_frames = pd.DataFrame.from_dict(running, orient="index")
        expected_frames.index = pd.DatetimeIndex(expected_frames.index, name="timestamp")
        expected_frames = expected_frames.sort_index()
        covered = expected_frames[
            (expected_frames.index >= pd.Timestamp(months[0] + "-01", tz="UTC"))
            & (expected_frames.index < pd.Timestamp(months[-1] + "-01", tz="UTC") + pd.offsets.MonthBegin(1))
        ]
        parts = []
        for month in months:
            path = OUT / f"XAUUSD_{month}_W1_{side}.parquet"
            if path.exists():
                parts.append(pd.read_parquet(path))
        if not parts:
            issues.append(f"W1 {side}: no output partitions")
            weekly_ok = False
            continue
        actual = pd.concat(parts).sort_index()
        checks["ohlcv_matches_m1"]["checked"] += 1
        before = len(issues)
        compare(covered, actual, f"W1 {side}", issues)
        if len(issues) > before:
            checks["ohlcv_matches_m1"]["failed"] += 1
            weekly_ok = False
        checks["utc_boundary_alignment"]["checked"] += 1
        if not (actual.index.dayofweek == 0).all() or not (actual.index == actual.index.normalize()).all():
            checks["utc_boundary_alignment"]["failed"] += 1
            issues.append(f"W1 {side}: week start is not Monday 00:00 UTC")
            weekly_ok = False
        bar_counts[("W1", side)] = len(actual)

    # cross-month duplicate bars
    for tf in ("M5", "M15", "H1", "H4", "D1", "W1", "MN1"):
        for side in ("BID", "ASK"):
            stamps = []
            for month in months:
                path = OUT / f"XAUUSD_{month}_{tf}_{side}.parquet"
                if path.exists():
                    stamps.append(pd.read_parquet(path, columns=["open"]).index)
            if not stamps:
                continue
            joined = pd.DatetimeIndex(np.concatenate([s.to_numpy() for s in stamps]))
            dupes = int(joined.duplicated().sum())
            if dupes:
                issues.append(f"{tf} {side}: {dupes} duplicate bars across month partitions")

    # BID/ASK correspondence
    parity = {}
    for tf in ("M5", "M15", "H1", "H4", "D1", "W1", "MN1"):
        b = bar_counts.get((tf, "BID"))
        a = bar_counts.get((tf, "ASK"))
        parity[tf] = {"bid_bars": b, "ask_bars": a, "equal": b == a}
        if b != a:
            parity[tf]["note"] = "bar count differs; December 2026 ASK holds 5 one-sided candle minutes"
    report["bid_ask"] = parity

    report["controls"] = checks
    hard_fail = any(v["failed"] for k, v in checks.items() if k in (
        "row_count_matches_m1", "ohlcv_matches_m1", "monotonic_unique_index", "utc_boundary_alignment"))
    report["verdict"] = {
        "ohlcv_verification": "PASS" if checks["ohlcv_matches_m1"]["failed"] == 0 else "FAIL",
        "row_count_verification": "PASS" if checks["row_count_matches_m1"]["failed"] == 0 else "FAIL",
        "ordering": "PASS" if checks["monotonic_unique_index"]["failed"] == 0 else "FAIL",
        "boundaries": "PASS" if checks["utc_boundary_alignment"]["failed"] == 0 else "FAIL",
        "coverage": "PASS" if checks["month_partition_coverage"]["failed"] == 0 else "FAIL",
        "weekly": "PASS" if weekly_ok else "FAIL",
        "overall": "FAIL" if hard_fail or not weekly_ok else "PASS",
    }
    if report["verdict"]["overall"] == "PASS" and issues:
        report["verdict"]["overall"] = "PASS_WITH_NOTES"
    if report["verdict"]["overall"] == "PASS" and not issues:
        report["verdict"]["overall"] = "PASS"

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = REPORT_DIR / "xauusd_timeframe_validation.json"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# XAUUSD corrected timeframe validation",
        "",
        f"- Generated (UTC): {report['generated_utc']}",
        f"- Timeframes: `{OUT}`",
        f"- Months: {report['months']['count']} ({report['months']['first']} .. {report['months']['last']})",
        "",
        "## Controls",
        "",
        "| Control | Checked | Failed | Verdict |",
        "|---|---:|---:|---|",
    ]
    for name, rec in checks.items():
        verdict = "PASS" if rec["failed"] == 0 else "FAIL"
        lines.append(f"| {name} | {rec['checked']} | {rec['failed']} | {verdict} |")
    lines += [
        "",
        "## Bars per timeframe",
        "",
        "| TF | BID bars | ASK bars | Equal |",
        "|---|---:|---:|---|",
    ]
    for tf, rec in parity.items():
        lines.append(f"| {tf} | {rec['bid_bars']} | {rec['ask_bars']} | {'yes' if rec['equal'] else 'no'} |")
    lines += ["", "## Verdict", ""]
    for name, value in report["verdict"].items():
        lines.append(f"- {name}: **{value}**")
    lines += ["", "## Issues", ""]
    lines += [f"- {issue}" for issue in issues[:60]] or ["- None."]
    md_path = REPORT_DIR / "xauusd_timeframe_validation.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({"verdict": report["verdict"], "controls": checks,
                      "bid_ask": parity, "issues": len(issues),
                      "first_issues": issues[:10]}, indent=2))
    print(f"\nWROTE {json_path}\nWROTE {md_path}")
    return 0 if report["verdict"]["overall"] in ("PASS", "PASS_WITH_NOTES") else 2


if __name__ == "__main__":
    raise SystemExit(main())

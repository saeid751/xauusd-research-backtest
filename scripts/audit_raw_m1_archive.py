#!/usr/bin/env python3
"""Read-only audit of all existing XAUUSD Dukascopy raw M1 Bid/Ask CSVs.

Reads data/raw/dukascopy/{bid,ask}/*.csv and writes JSON/Markdown reports only.
It never downloads, renames, edits, deletes, or rewrites source CSV files.
Requires pandas and numpy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from market_sessions import gap_report as classify_session_gaps

OHLC = ["open", "high", "low", "close"]
SIDES = ("bid", "ask")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe(value: Any) -> Any:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return float(value) if math.isfinite(float(value)) else None
    return value


def parse_ts(values: pd.Series) -> tuple[pd.Series, str]:
    numeric = pd.to_numeric(values, errors="coerce")
    n = int(values.notna().sum())
    if n and int(numeric.notna().sum()) / n >= 0.8:
        return pd.to_datetime(numeric, unit="ms", utc=True, errors="coerce"), "epoch_ms_utc"
    return pd.to_datetime(values, utc=True, errors="coerce"), "datetime_text_utc_naive_assumed_utc"


def tail_rows(frame: pd.DataFrame, count: int) -> list[dict[str, Any]]:
    out = []
    for _, row in frame.tail(count).iterrows():
        item = {"source_row_number": int(row["source_row_number"]),
                "timestamp_raw": safe(row["timestamp"]), "timestamp_utc": safe(row["ts"])}
        item.update({c: safe(row[c]) for c in OHLC})
        out.append(item)
    return out


def load_side(root: Path, side: str, tail_count: int) -> tuple[pd.DataFrame, dict[str, Any]]:
    folder = root / "data/raw/dukascopy" / side
    paths = sorted(folder.glob("*.csv")) if folder.exists() else []
    frames, file_reports = [], []
    for path in paths:
        digest = sha256(path)
        try:
            df = pd.read_csv(path)
        except Exception as exc:
            file_reports.append({"file": str(path.relative_to(root)), "status": "READ_ERROR",
                                 "error": f"{type(exc).__name__}: {exc}", "sha256": digest})
            continue
        missing = [c for c in ["timestamp", *OHLC] if c not in df.columns]
        if missing:
            file_reports.append({"file": str(path.relative_to(root)), "status": "MISSING_COLUMNS",
                                 "missing_columns": missing, "raw_rows": len(df), "sha256": digest})
            continue

        df = df.copy()
        df["source_file"] = str(path.relative_to(root))
        df["source_row_number"] = np.arange(2, len(df) + 2, dtype=np.int64)
        df["ts"], ts_mode = parse_ts(df["timestamp"])
        for c in OHLC:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        valid_ts = df["ts"].notna()
        ts = df.loc[valid_ts, "ts"]
        finite = np.isfinite(df[OHLC].to_numpy(dtype=float)).all(axis=1)
        good = df.loc[finite, OHLC]
        dup = ts[ts.duplicated(keep=False)]
        dup_groups = df.loc[valid_ts].groupby("ts", sort=False)
        conflict_groups = sum(1 for _, g in dup_groups if len(g) > 1 and any(g[c].nunique(dropna=False) > 1 for c in OHLC))
        naive_rows = 0
        offset_rows = 0
        if ts_mode.startswith("datetime_text"):
            raw = df["timestamp"].astype("string").str.strip()
            nonempty = raw.notna() & raw.ne("")
            zone = raw.str.contains(r"(?:Z|[+-]\d{2}:?\d{2})$", case=False, regex=True, na=False)
            naive_rows = int((nonempty & ~zone & df["ts"].notna()).sum())
            offset_rows = int((nonempty & zone & df["ts"].notna()).sum())
        file_reports.append({
            "file": str(path.relative_to(root)), "status": "OK", "bytes": path.stat().st_size,
            "sha256": digest, "raw_rows": len(df), "valid_timestamp_rows": int(valid_ts.sum()),
            "invalid_timestamp_rows": int((~valid_ts).sum()), "timestamp_parse_mode": ts_mode,
            "naive_datetime_text_rows_assumed_utc": naive_rows,
            "offset_aware_datetime_text_rows_normalized_to_utc": offset_rows,
            "first_timestamp_utc": safe(ts.min()) if len(ts) else None,
            "last_timestamp_utc": safe(ts.max()) if len(ts) else None,
            "out_of_order_rows_in_file_order": int((ts.diff().dropna() < pd.Timedelta(0)).sum()),
            "duplicate_excess_rows_within_file": int(ts.duplicated(keep="first").sum()),
            "duplicate_timestamp_groups_within_file": int(dup.nunique()),
            "conflicting_duplicate_timestamp_groups_within_file": int(conflict_groups),
            "ohlc_missing_or_nonfinite_rows": int((~finite).sum()),
            "ohlc_nonpositive_rows": int((good <= 0).any(axis=1).sum()),
            "ohlc_high_below_required_max_rows": int((good.high < good[["open", "close", "low"]].max(axis=1)).sum()),
            "ohlc_low_above_required_min_rows": int((good.low > good[["open", "close", "high"]].min(axis=1)).sum()),
            "ohlc_high_below_low_rows": int((good.high < good.low).sum()),
            "non_minute_aligned_timestamp_rows": int((ts.dt.second.ne(0) | ts.dt.microsecond.ne(0)).sum()),
            "last_rows_in_physical_file_order": tail_rows(df, tail_count),
        })
        frames.append(df)

    all_rows = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(
        columns=["timestamp", *OHLC, "source_file", "source_row_number", "ts"])
    return all_rows, {"directory": str(folder), "file_count_discovered": len(paths),
                      "file_count_readable": sum(x.get("status") == "OK" for x in file_reports),
                      "file_reports": file_reports}


def summarize(frame: pd.DataFrame) -> tuple[dict[str, Any], pd.DataFrame]:
    if frame.empty:
        zero = {k: 0 for k in ["raw_rows", "valid_timestamp_rows", "invalid_timestamp_rows", "unique_timestamps",
               "duplicate_excess_rows", "duplicate_timestamp_groups", "conflicting_duplicate_timestamp_groups",
               "duplicate_timestamp_groups_across_files", "duplicate_excess_rows_across_files",
               "ohlc_missing_or_nonfinite_rows", "ohlc_nonpositive_rows", "ohlc_high_below_required_max_rows",
               "ohlc_low_above_required_min_rows", "ohlc_high_below_low_rows", "non_minute_aligned_timestamp_rows"]}
        zero.update({"first_timestamp_utc": None, "last_timestamp_utc": None})
        return zero, frame.copy()
    valid = frame.loc[frame.ts.notna()].copy()
    dup_mask = valid.ts.duplicated(keep=False)
    groups = valid.loc[dup_mask].groupby("ts", sort=False)
    conflict = cross_groups = cross_excess = 0
    for _, g in groups:
        conflict += int(any(g[c].nunique(dropna=False) > 1 for c in OHLC))
        if g.source_file.nunique() > 1:
            cross_groups += 1
            cross_excess += len(g) - 1
    arr = valid[OHLC].to_numpy(dtype=float)
    finite = np.isfinite(arr).all(axis=1)
    good = valid.loc[finite, OHLC]
    canonical = valid.sort_values(["ts", "source_file", "source_row_number"], kind="mergesort")
    canonical = canonical.drop_duplicates("ts", keep="last").set_index("ts").sort_index()
    stats = {
        "raw_rows": len(frame), "valid_timestamp_rows": int(frame.ts.notna().sum()),
        "invalid_timestamp_rows": int(frame.ts.isna().sum()), "unique_timestamps": int(valid.ts.nunique()),
        "duplicate_excess_rows": int(valid.ts.duplicated(keep="first").sum()),
        "duplicate_timestamp_groups": int(valid.loc[dup_mask, "ts"].nunique()),
        "conflicting_duplicate_timestamp_groups": int(conflict),
        "duplicate_timestamp_groups_across_files": int(cross_groups),
        "duplicate_excess_rows_across_files": int(cross_excess),
        "ohlc_missing_or_nonfinite_rows": int((~finite).sum()),
        "ohlc_nonpositive_rows": int((good <= 0).any(axis=1).sum()),
        "ohlc_high_below_required_max_rows": int((good.high < good[["open", "close", "low"]].max(axis=1)).sum()),
        "ohlc_low_above_required_min_rows": int((good.low > good[["open", "close", "high"]].min(axis=1)).sum()),
        "ohlc_high_below_low_rows": int((good.high < good.low).sum()),
        "non_minute_aligned_timestamp_rows": int((valid.ts.dt.second.ne(0) | valid.ts.dt.microsecond.ne(0)).sum()),
        "first_timestamp_utc": safe(canonical.index.min()), "last_timestamp_utc": safe(canonical.index.max()),
    }
    return stats, canonical


def gap_report(canonical: pd.DataFrame) -> dict[str, Any]:
    if len(canonical) < 2:
        calendar = classify_session_gaps(canonical.index)
        return {
            "gaps_over_10_minutes": 0, "gaps_over_1_hour": 0, "gaps_over_1_day": 0,
            "max_gap_hours": None, "largest_gaps": [],
            "classification": "CALENDAR_CLASSIFIED",
            "session_calendar": calendar,
        }
    idx = pd.DatetimeIndex(canonical.index).sort_values().unique()
    # Keep the leading NaN so positional indexes line up with idx. Dropping it
    # before building endpoints shifts every reported gap by one candle.
    seconds = idx.to_series().diff().dt.total_seconds()
    gap_positions = np.flatnonzero(seconds.to_numpy() > 600)
    largest = []
    for pos in sorted(gap_positions, key=lambda p: seconds.iloc[p], reverse=True)[:100]:
        largest.append({
            "from_utc": idx[pos - 1].isoformat(),
            "to_utc": idx[pos].isoformat(),
            "duration_minutes": float(seconds.iloc[pos] / 60),
        })
    calendar = classify_session_gaps(idx)
    return {
        "gaps_over_10_minutes": int((seconds > 600).sum()),
        "gaps_over_1_hour": int((seconds > 3600).sum()),
        "gaps_over_1_day": int((seconds > 86400).sum()),
        "max_gap_hours": float(seconds.dropna().max() / 3600),
        "largest_gaps": largest,
        "classification": (
            "CALENDAR_CLASSIFIED" if calendar["unexpected_runs"] == 0
            else "REVIEW_REQUIRED"
        ),
        "session_calendar": calendar,
    }


def anti_records(index: pd.Index, canonical: pd.DataFrame) -> list[dict[str, Any]]:
    out = []
    for ts in index.sort_values():
        row = canonical.loc[ts]
        out.append({"timestamp_utc": pd.Timestamp(ts).isoformat(),
                    **{c: safe(row[c]) for c in OHLC},
                    "source_file": row.source_file, "source_row_number": int(row.source_row_number)})
    return out


def monthly_report(frames: dict[str, pd.DataFrame], year: int | None) -> list[dict[str, Any]]:
    by_side: dict[str, dict[str, pd.DataFrame]] = {s: {} for s in SIDES}
    months: set[str] = set()
    for side, frame in frames.items():
        valid = frame.loc[frame.ts.notna()].copy()
        if valid.empty:
            continue
        if year is not None:
            valid = valid.loc[valid.ts.dt.year == year]
        if valid.empty:
            continue
        valid["month"] = valid.ts.dt.strftime("%Y-%m")
        for month, group in valid.groupby("month"):
            months.add(month)
            by_side[side][month] = group
    result = []
    for month in sorted(months):
        row: dict[str, Any] = {"month": month}
        sets = {}
        for side in SIDES:
            group = by_side[side].get(month, pd.DataFrame())
            unique = set(group.ts.dropna().tolist()) if len(group) else set()
            sets[side] = unique
            row[side] = {"rows_with_valid_timestamp": len(group), "unique_timestamps": len(unique),
                         "duplicate_excess_rows": len(group) - len(unique)}
        row["bid_only_timestamps"] = len(sets["bid"] - sets["ask"])
        row["ask_only_timestamps"] = len(sets["ask"] - sets["bid"])
        result.append(row)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--year", type=int, default=None, help="Filter monthly detail only; global Anti-Join remains full archive")
    parser.add_argument("--tail-rows", type=int, default=5)
    args = parser.parse_args()
    root = args.root.resolve()
    frames, sides, canonical = {}, {}, {}
    for side in SIDES:
        frames[side], discovery = load_side(root, side, max(1, args.tail_rows))
        stats, canonical[side] = summarize(frames[side])
        stats["out_of_order_rows_in_file_order"] = sum(x.get("out_of_order_rows_in_file_order", 0) for x in discovery["file_reports"])
        naive = sum(x.get("naive_datetime_text_rows_assumed_utc", 0) for x in discovery["file_reports"])
        gaps = gap_report(canonical[side])
        sides[side] = {**discovery, "summary": stats, "naive_datetime_text_rows_assumed_utc": naive, "gaps": gaps}

    bi, ai = canonical["bid"].index, canonical["ask"].index
    common, bid_only, ask_only = bi.intersection(ai), bi.difference(ai), ai.difference(bi)
    errors, warnings = [], []
    for side in SIDES:
        d, s = sides[side], sides[side]["summary"]
        if d["file_count_discovered"] == 0:
            errors.append(f"No CSV files discovered for {side}")
        errors.extend(f"{side}: {f['file']} {f['status']}" for f in d["file_reports"] if f.get("status") != "OK")
        for key, label in [("invalid_timestamp_rows", "invalid timestamps"), ("duplicate_excess_rows", "duplicate rows"),
                           ("conflicting_duplicate_timestamp_groups", "conflicting duplicate OHLC groups"),
                           ("ohlc_missing_or_nonfinite_rows", "missing/non-finite OHLC rows"),
                           ("ohlc_nonpositive_rows", "non-positive OHLC rows"),
                           ("ohlc_high_below_required_max_rows", "High below required OHLC maximum"),
                           ("ohlc_low_above_required_min_rows", "Low above required OHLC minimum"),
                           ("non_minute_aligned_timestamp_rows", "timestamps not minute-aligned"),
                           ("out_of_order_rows_in_file_order", "out-of-order rows")]:
            if s.get(key, 0):
                warnings.append(f"{side}: {s[key]} {label}")
        if d["naive_datetime_text_rows_assumed_utc"]:
            warnings.append(f"{side}: {d['naive_datetime_text_rows_assumed_utc']} naive datetime strings assumed UTC")
        unexpected = d["gaps"]["session_calendar"]["unexpected_runs"]
        if unexpected:
            warnings.append(f"{side}: {unexpected} session gaps remain unclassified")
    if len(bid_only) or len(ask_only):
        warnings.append("Bid and Ask unique timestamp sets differ")

    report = {
        "audit_name": "xauusd_raw_m1_archive_audit", "version": "1.0.0",
        "generated_utc": pd.Timestamp.now(tz="UTC").isoformat(), "root": str(root),
        "input": "data/raw/dukascopy/{bid,ask}/*.csv", "monthly_year_filter": args.year,
        "source_csvs_modified": False,
        "timestamp_policy": "numeric values are Unix epoch milliseconds; timestamps normalized to UTC; naive datetime strings assumed UTC and counted",
        "deduplication_policy": "Source rows are preserved. A deterministic representative is used only for timestamp-set comparison after duplicate/conflict counts are recorded.",
        "sides": sides,
        "bid_ask": {"common_unique_timestamps": len(common), "bid_only": anti_records(bid_only, canonical["bid"]),
                    "ask_only": anti_records(ask_only, canonical["ask"])},
        "monthly": monthly_report(frames, args.year),
        "errors": errors, "warnings": warnings,
        "overall_status": "FAIL" if errors else ("PASS_WITH_WARNINGS" if warnings else "PASS"),
        "not_checked": ["M5/M15/H1/H4/D1/W1 reconciliation",
                        "Parquet-to-CSV row-level reconciliation", "external Dukascopy source completeness"],
    }
    out = root / "reports/data_quality"
    out.mkdir(parents=True, exist_ok=True)
    json_path, md_path = out / "full_archive_audit.json", out / "full_archive_audit.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=safe) + "\n", encoding="utf-8")
    lines = ["# XAUUSD Raw M1 Archive Audit", "", f"Generated UTC: {report['generated_utc']}",
             f"Status: {report['overall_status']}", "", "| Side | Files | Raw rows | Unique timestamps | Duplicate rows | Conflicting duplicate groups |",
             "|---|---:|---:|---:|---:|---:|"]
    for side in SIDES:
        s = sides[side]["summary"]
        lines.append(f"| {side} | {sides[side]['file_count_discovered']} | {s['raw_rows']} | {s['unique_timestamps']} | {s['duplicate_excess_rows']} | {s['conflicting_duplicate_timestamp_groups']} |")
    lines += ["", f"Common timestamps: {len(common)}", f"Bid-only: {len(bid_only)}", f"Ask-only: {len(ask_only)}", "", "## Monthly counts", "",
              "| Month | Bid rows | Bid unique | Ask rows | Ask unique | Bid-only | Ask-only |", "|---|---:|---:|---:|---:|---:|---:|"]
    for m in report["monthly"]:
        lines.append(f"| {m['month']} | {m['bid']['rows_with_valid_timestamp']} | {m['bid']['unique_timestamps']} | {m['ask']['rows_with_valid_timestamp']} | {m['ask']['unique_timestamps']} | {m['bid_only_timestamps']} | {m['ask_only_timestamps']} |")
    lines += ["", "## Limitations", "", "This audits raw M1 CSVs only. Gaps are not classified as weekends/holidays. Derived timeframes, Parquet equivalence, and source completeness are not certified.",
              "", "## Bid-only records", ""]
    lines.extend(f"- {x['timestamp_utc']} | {x['source_file']} | OHLC={x['open']},{x['high']},{x['low']},{x['close']}" for x in report["bid_ask"]["bid_only"])
    lines += ["", "## Ask-only records", ""]
    lines.extend(f"- {x['timestamp_utc']} | {x['source_file']} | OHLC={x['open']},{x['high']},{x['low']},{x['close']}" for x in report["bid_ask"]["ask_only"])
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["overall_status"], "files": {s: sides[s]["file_count_discovered"] for s in SIDES},
                      "raw_rows": {s: sides[s]["summary"]["raw_rows"] for s in SIDES},
                      "common": len(common), "bid_only": len(bid_only), "ask_only": len(ask_only),
                      "json_report": str(json_path), "markdown_report": str(md_path),
                      "errors": errors, "warnings": warnings, "not_checked": report["not_checked"]}, ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

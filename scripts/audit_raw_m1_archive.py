#!/usr/bin/env python3
"""Read-only, reproducible audit of existing XAUUSD Dukascopy M1 Bid/Ask CSVs.

The script never downloads, renames, edits, deletes, or rewrites source data.
It writes only the requested audit reports under reports/data_quality by default.
Requires pandas and numpy (already used by the existing project validator).

Run from the repository root:
    python scripts/audit_raw_m1_archive.py

Optional:
    python scripts/audit_raw_m1_archive.py --root /path/to/repository
    python scripts/audit_raw_m1_archive.py --year 2026
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

OHLC = ["open", "high", "low", "close"]
SIDES = ("bid", "ask")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def json_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value) if math.isfinite(float(value)) else None
    if isinstance(value, (float,)):
        return value if math.isfinite(value) else None
    if pd.isna(value):
        return None
    return value


def parse_timestamps(values: pd.Series) -> tuple[pd.Series, str]:
    numeric = pd.to_numeric(values, errors="coerce")
    nonempty = int(values.notna().sum())
    numeric_count = int(numeric.notna().sum())
    if nonempty and numeric_count / nonempty >= 0.8:
        # Dukascopy exports used by this project store Unix epoch milliseconds.
        return pd.to_datetime(numeric, unit="ms", utc=True, errors="coerce"), "unix_epoch_milliseconds_utc"
    # ISO strings with offsets are normalized to UTC. Naive strings are assumed UTC
    # and are explicitly identified as such in the report.
    parsed = pd.to_datetime(values, utc=True, errors="coerce")
    return parsed, "datetime_text_normalized_to_utc_naive_text_assumed_utc_if_present"


def last_rows(df: pd.DataFrame, count: int) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for _, row in df.tail(count).iterrows():
        item = {
            "source_row_number": int(row["source_row_number"]),
            "timestamp_raw": json_value(row.get("timestamp")),
            "timestamp_utc": json_value(row.get("ts")),
        }
        for col in OHLC:
            item[col] = json_value(row.get(col))
        result.append(item)
    return result


def load_side(root: Path, side: str, tail_count: int) -> tuple[pd.DataFrame, dict[str, Any]]:
    folder = root / "data" / "raw" / "dukascopy" / side
    files = sorted(folder.glob("*.csv")) if folder.exists() else []
    frames: list[pd.DataFrame] = []
    file_reports: list[dict[str, Any]] = []

    for path in files:
        file_hash = sha256_file(path)
        try:
            frame = pd.read_csv(path)
        except Exception as exc:  # retain the failure as evidence; continue other files
            file_reports.append({
                "file": str(path.relative_to(root)), "status": "READ_ERROR",
                "error": f"{type(exc).__name__}: {exc}", "bytes": path.stat().st_size,
                "sha256": file_hash,
            })
            continue

        missing_columns = [c for c in ["timestamp", *OHLC] if c not in frame.columns]
        if missing_columns:
            file_reports.append({
                "file": str(path.relative_to(root)), "status": "MISSING_REQUIRED_COLUMNS",
                "missing_columns": missing_columns, "raw_rows": int(len(frame)),
                "bytes": path.stat().st_size, "sha256": file_hash,
            })
            continue

        frame = frame.copy()
        frame["source_file"] = str(path.relative_to(root))
        frame["source_row_number"] = np.arange(2, len(frame) + 2, dtype=np.int64)
        frame["ts"], timestamp_mode = parse_timestamps(frame["timestamp"])
        for col in OHLC:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")

        valid_ts = frame["ts"].notna()
        ts_valid = frame.loc[valid_ts, "ts"]
        out_of_order = int((ts_valid.diff().dropna() < pd.Timedelta(0)).sum())
        duplicate_excess = int(ts_valid.duplicated(keep="first").sum())
        duplicate_groups = int(ts_valid[ts_valid.duplicated(keep=False)].nunique())
        ohlc_array = frame[OHLC].to_numpy(dtype=float)
        finite_ohlc = np.isfinite(ohlc_array).all(axis=1)
        missing_or_nonfinite = int((~finite_ohlc).sum())
        valid_ohlc = frame.loc[finite_ohlc, OHLC]
        nonpositive = int((valid_ohlc <= 0).any(axis=1).sum())
        high_bad = int((valid_ohlc["high"] < valid_ohlc[["open", "close", "low"]].max(axis=1)).sum())
        low_bad = int((valid_ohlc["low"] > valid_ohlc[["open", "close", "high"]].min(axis=1)).sum())
        high_low_bad = int((valid_ohlc["high"] < valid_ohlc["low"]).sum())
        non_minute_aligned = int((ts_valid.dt.second.ne(0) | ts_valid.dt.microsecond.ne(0)).sum())
        naive_text_rows = 0
        offset_aware_text_rows = 0
        if timestamp_mode.startswith("datetime_text"):
            raw_text = frame["timestamp"].astype("string").str.strip()
            nonempty_text = raw_text.notna() & raw_text.ne("")
            has_explicit_zone = raw_text.str.contains(r"(?:Z|[+-]\d{2}:?\d{2})$", case=False, regex=True, na=False)
            parsed_text = frame["ts"].notna()
            naive_text_rows = int((nonempty_text & ~has_explicit_zone & parsed_text).sum())
            offset_aware_text_rows = int((nonempty_text & has_explicit_zone & parsed_text).sum())

        file_reports.append({
            "file": str(path.relative_to(root)), "status": "OK",
            "bytes": int(path.stat().st_size), "sha256": file_hash,
            "raw_rows": int(len(frame)), "valid_timestamp_rows": int(valid_ts.sum()),
            "invalid_timestamp_rows": int((~valid_ts).sum()),
            "timestamp_parse_mode": timestamp_mode,
            "naive_datetime_text_rows_assumed_utc": naive_text_rows,
            "offset_aware_datetime_text_rows_normalized_to_utc": offset_aware_text_rows,
            "first_timestamp_utc": json_value(ts_valid.min()) if len(ts_valid) else None,
            "last_timestamp_utc": json_value(ts_valid.max()) if len(ts_valid) else None,
            "out_of_order_rows_in_file_order": out_of_order,
            "duplicate_excess_rows_within_file": duplicate_excess,
            "duplicate_timestamp_groups_within_file": duplicate_groups,
            "ohlc_missing_or_nonfinite_rows": missing_or_nonfinite,
            "ohlc_nonpositive_rows": nonpositive,
            "ohlc_high_below_required_max_rows": high_bad,
            "ohlc_low_above_required_min_rows": low_bad,
            "ohlc_high_below_low_rows": high_low_bad,
            "non_minute_aligned_timestamp_rows": non_minute_aligned,
            "last_rows_in_physical_file_order": last_rows(frame, tail_count),
        })
        frames.append(frame)

    if frames:
        combined = pd.concat(frames, ignore_index=True)
    else:
        combined = pd.DataFrame(columns=["timestamp", *OHLC, "source_file", "source_row_number", "ts"])

    return combined, {
        "directory": str(folder.relative_to(root)) if folder.exists() else str(folder),
        "file_count_discovered": len(files),
        "file_count_readable": sum(1 for x in file_reports if x.get("status") == "OK"),
        "file_reports": file_reports,
    }


def side_summary(frame: pd.DataFrame) -> tuple[dict[str, Any], pd.DataFrame]:
    if frame.empty:
        return {
            "raw_rows": 0, "valid_timestamp_rows": 0, "invalid_timestamp_rows": 0,
            "unique_timestamps": 0, "duplicate_excess_rows": 0,
            "duplicate_timestamp_groups": 0, "conflicting_duplicate_timestamp_groups": 0,
            "duplicate_timestamp_groups_across_files": 0, "duplicate_excess_rows_across_files": 0,
            "ohlc_missing_or_nonfinite_rows": 0, "ohlc_nonpositive_rows": 0,
            "ohlc_high_below_required_max_rows": 0, "ohlc_low_above_required_min_rows": 0,
            "ohlc_high_below_low_rows": 0, "non_minute_aligned_timestamp_rows": 0,
            "first_timestamp_utc": None, "last_timestamp_utc": None,
        }, frame.copy()

    valid = frame.loc[frame["ts"].notna()].copy()
    dup_mask = valid["ts"].duplicated(keep=False)
    duplicate_groups = valid.loc[]º™š²H+¢ê[ÊÛ,¢»
#!/usr/bin/env python3
"""Memory-bounded builder for all XAUUSD research timeframes from the unified flat M1 archive.

Reads one monthly BID/ASK CSV at a time; raw inputs are never modified.
Writes M5/M15/H1/H4/D1/W1/MN1 Parquet outputs into the same flat directory.
W1 partials are stitched across month boundaries before final files are written.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from market_sessions import (
    CALENDAR_DIR, GOLD_LIVE_LAUNCH_UTC, is_documented_boundary_print_minute, session_open_minute_series,
)

FILE_RE = re.compile(r"^XAUUSD_(\d{4}-\d{2})_M1_(BID|ASK)\.csv$")
OHLC = ["open", "high", "low", "close"]
TIMEFRAMES = {"M5": "5min", "M15": "15min", "H1": "1h",
              "H4": "4h", "D1": "1D", "W1": "W-MON", "MN1": "MS"}
BAR_AGG = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}


ARCHIVE_M1_START_UTC = pd.Timestamp("2003-05-05T00:01:00Z")


def expected_session_calendar(start_utc: pd.Timestamp, end_utc: pd.Timestamp) -> pd.Series:
    """Expected session minutes clipped to the documented first available archive M1 slot."""
    start = max(pd.Timestamp(start_utc), ARCHIVE_M1_START_UTC)
    end = pd.Timestamp(end_utc)
    if start >= end:
        raise ValueError(f"no XAUUSD M1 archive coverage in requested window [{start}, {end})")
    return session_open_minute_series(start, end)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def bid_to_ask_filename(filename: str) -> str:
    """Return the exact ASK partner filename for a BID Parquet output."""
    suffix = "_BID.parquet"
    if not filename.endswith(suffix):
        raise ValueError(f"expected a BID Parquet filename, got: {filename}")
    return filename[:-len(suffix)] + "_ASK.parquet"


def month_starts(start: str | None = None, end_exclusive: str | None = None):
    first = pd.Timestamp(start + "-01", tz="UTC") if start else None
    stop = pd.Timestamp(end_exclusive + "-01", tz="UTC") if end_exclusive else None
    if first is None or stop is None:
        raise ValueError("start and end-exclusive month are required")
    if first >= stop:
        raise ValueError("start month must precede end-exclusive month")
    return list(pd.date_range(first, stop, freq="MS", inclusive="left"))


def source_inventory(source_dir: Path, months: list[pd.Timestamp]):
    found = {}
    for path in source_dir.iterdir():
        if not path.is_file():
            continue
        m = FILE_RE.fullmatch(path.name)
        if not m:
            continue
        month, side = m.groups()
        key = (month, side)
        if key in found:
            raise ValueError(f"duplicate source file for {key}: {found[key]} and {path}")
        found[key] = path
    expected = {ts.strftime("%Y-%m") for ts in months}
    extras = sorted({month for month, _side in found} - expected)
    return found, expected, extras


def read_month(path: Path, month_start: pd.Timestamp, strict: bool = True) -> pd.DataFrame:
    raw = pd.read_csv(path)
    required = {"timestamp", *OHLC, "volume"}
    if raw.empty or not required.issubset(raw.columns):
        raise ValueError(f"{path.name}: empty CSV or missing columns {sorted(required - set(raw.columns))}")
    ts_raw = pd.to_numeric(raw["timestamp"], errors="coerce")
    if ts_raw.isna().any():
        raise ValueError(f"{path.name}: non-numeric timestamp")
    ts = pd.to_datetime(ts_raw, unit="ms", utc=True, errors="coerce")
    if ts.isna().any() or not ts.is_monotonic_increasing or ts.duplicated().any():
        raise ValueError(f"{path.name}: invalid, unordered or duplicate timestamps")
    if (ts != ts.dt.floor("min")).any():
        raise ValueError(f"{path.name}: M1 timestamps are not minute-aligned")
    month_end = month_start + pd.offsets.MonthBegin(1)
    if (ts < month_start).any() or (ts >= month_end).any():
        raise ValueError(f"{path.name}: timestamps outside its named calendar month")
    frame = raw[OHLC + ["volume"]].apply(pd.to_numeric, errors="coerce")
    if frame.isna().any().any() or not np.isfinite(frame.to_numpy(dtype="float64")).all():
        raise ValueError(f"{path.name}: non-numeric or non-finite OHLCV")
    if (frame[OHLC] <= 0).any().any() or (frame["volume"] < 0).any():
        raise ValueError(f"{path.name}: non-positive OHLC or negative volume")
    # Zero reported Best Bid/Ask volume does not prove that quote OHLC is invalid.
    # Keep the provider's volume value unchanged; the archive audit records this
    # as unresolved volume semantics, while OHLC geometry remains a hard gate.
    # The strict parameter is retained for caller compatibility; it no longer
    # rejects this volume-only condition.
    bad = ((frame["high"] < frame[["open", "close", "low"]].max(axis=1))
           | (frame["low"] > frame[["open", "close", "high"]].min(axis=1)))
    if bad.any():
        raise ValueError(f"{path.name}: {int(bad.sum())} OHLC geometry violations")
    frame.index = pd.DatetimeIndex(ts, name="timestamp")
    return frame


def audit_expected_open_m1_gaps(expected: pd.Series, observed_index: pd.DatetimeIndex) -> dict:
    """List expected-open M1 slots absent from one raw side; never infer or fill prices."""
    if expected.index.tz is None:
        raise ValueError("expected M1 calendar must be timezone-aware")
    expected_index = expected.index[expected.astype(bool)]
    observed = pd.DatetimeIndex(observed_index)
    if observed.tz is None:
        raise ValueError("observed M1 index must be timezone-aware")
    observed = observed.tz_convert("UTC")
    if not observed.is_monotonic_increasing or observed.has_duplicates:
        raise ValueError("observed M1 index must be sorted and unique")
    missing = expected_index.difference(observed)
    runs = []
    if len(missing):
        groups = missing.to_series().diff().ne(pd.Timedelta(minutes=1)).cumsum()
        for _group, values in missing.to_series().groupby(groups):
            run = values.index
            runs.append({
                "start_utc": run[0].isoformat(),
                "end_exclusive_utc": (run[-1] + pd.Timedelta(minutes=1)).isoformat(),
                "missing_minutes": int(len(run)),
                "classification": "UNCLASSIFIED_EXPECTED_OPEN_NO_M1_BAR",
            })
    return {
        "expected_open_m1_minutes": int(len(expected_index)),
        "observed_expected_open_m1_minutes": int(len(expected_index) - len(missing)),
        "missing_expected_open_m1_minutes": int(len(missing)),
        "missing_expected_open_runs": runs,
        "policy": "A scheduled-open minute without an M1 row is unclassified, not proof of provider loss; no candle is synthesized or forward-filled.",
    }

def aggregate_month(frame: pd.DataFrame, month_start: pd.Timestamp):
    """Return timeframe bars for one calendar month plus expected weekly counts."""
    month_end = month_start + pd.offsets.MonthBegin(1)
    expected = expected_session_calendar(month_start, month_end)
    session_mask = expected.reindex(frame.index).fillna(0).astype(bool)
    research = frame.loc[session_mask]
    out = {}
    for tf, rule in TIMEFRAMES.items():
        bars = research.resample(rule, label="left", closed="left", origin="start_day").agg(BAR_AGG)
        bars = bars.dropna(subset=OHLC)
        source_counts = research["close"].resample(
            rule, label="left", closed="left", origin="start_day"
        ).count().reindex(bars.index).fillna(0).astype("int32")
        expected_counts = expected.resample(
            rule, label="left", closed="left", origin="start_day"
        ).sum().astype("int32")
        expected_counts = expected_counts[expected_counts > 0]
        bars = bars.reindex(expected_counts.index)
        source_counts = source_counts.reindex(expected_counts.index).fillna(0).astype("int32")
        bars["source_m1_count"] = source_counts
        bars["expected_m1_count"] = expected_counts
        session_model_known = expected_counts.index >= GOLD_LIVE_LAUNCH_UTC
        bars["session_model_status"] = np.where(
            session_model_known, "KNOWN_LIVE_PRODUCT", "UNVERIFIED_PRE_LAUNCH"
        )
        bars["is_complete"] = (
            session_model_known & (expected_counts > 0) & (source_counts == expected_counts)
        )
        out[tf] = bars
    # Keep expected weekly slots even when a month has no source file. They are
    # needed to prevent missing months from disappearing from W1 completeness.
    weekly_expected = expected.resample(
        "W-MON", label="left", closed="left", origin="start_day"
    ).sum().astype("int32")
    boundary_print_rows = int(sum(is_documented_boundary_print_minute(ts) for ts in frame.index))
    return out, weekly_expected, int(len(frame)), int((~session_mask).sum()), boundary_print_rows


def merge_weekly_parts(parts: list[pd.DataFrame], archive_first: pd.Timestamp,
                       archive_last_exclusive: pd.Timestamp) -> pd.DataFrame:
    if not parts:
        return pd.DataFrame()
    joined = pd.concat(parts).sort_index()
    joined = joined.groupby(level=0).agg({
        "open": "first", "high": "max", "low": "min", "close": "last",
        "volume": "sum", "source_m1_count": "sum", "expected_m1_count": "sum",
    })
    full_week = (joined.index >= archive_first.floor("D")) & (
        joined.index + pd.Timedelta(days=7) <= archive_last_exclusive
    )
    session_model_known = joined.index >= GOLD_LIVE_LAUNCH_UTC
    joined["session_model_status"] = np.where(
        session_model_known, "KNOWN_LIVE_PRODUCT", "UNVERIFIED_PRE_LAUNCH"
    )
    joined["is_complete"] = (
        session_model_known
        & (joined["expected_m1_count"] > 0)
        & (joined["source_m1_count"] == joined["expected_m1_count"])
        & full_week
    )
    return joined


def load_complete_bars(path: Path) -> pd.DataFrame:
    """Load only fully covered bars; incomplete bins are never backtest inputs."""
    frame = pd.read_parquet(path)
    required = {"is_complete", "session_model_status", *OHLC, "source_m1_count", "expected_m1_count"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"{path.name}: missing completeness fields {sorted(missing)}")
    complete_flag = frame["is_complete"].astype(bool)
    known_session = frame["session_model_status"].eq("KNOWN_LIVE_PRODUCT")
    if (complete_flag & ~known_session).any():
        raise ValueError(f"{path.name}: pre-launch session-model bars cannot be marked complete")
    complete = frame.loc[complete_flag & known_session].copy()
    if complete.empty:
        return complete
    values = complete[OHLC].to_numpy(dtype="float64")
    if not np.isfinite(values).all() or complete[OHLC].isna().any().any():
        raise ValueError(f"{path.name}: complete bars contain missing/non-finite OHLC")
    if not (complete["source_m1_count"] == complete["expected_m1_count"]).all():
        raise ValueError(f"{path.name}: complete bars have unequal source/expected counts")
    return complete


def write_parquet_atomic(frame: pd.DataFrame, path: Path, overwrite: bool):
    if path.exists() and not overwrite:
        raise FileExistsError(f"refusing to overwrite existing output: {path}")
    tmp = path.with_name(path.name + ".building")
    frame.to_parquet(tmp, index=True, compression="zstd")
    check = pd.read_parquet(tmp)
    if not check.index.equals(frame.index) or list(check.columns) != list(frame.columns):
        tmp.unlink(missing_ok=True)
        raise IOError(f"Parquet read-back mismatch: {path.name}")
    if not check["source_m1_count"].equals(frame["source_m1_count"]):
        tmp.unlink(missing_ok=True)
        raise IOError(f"Parquet source-count read-back mismatch: {path.name}")
    complete = check["is_complete"].astype(bool)
    if (check["source_m1_count"] > check["expected_m1_count"]).any():
        tmp.unlink(missing_ok=True)
        raise IOError(f"Parquet source count exceeds expected count: {path.name}")
    if complete.any():
        values = check.loc[complete, OHLC].to_numpy(dtype="float64")
        if not np.isfinite(values).all():
            tmp.unlink(missing_ok=True)
            raise IOError(f"Parquet complete bars contain non-finite OHLC: {path.name}")
        if not (check.loc[complete, "source_m1_count"] ==
                check.loc[complete, "expected_m1_count"]).all():
            tmp.unlink(missing_ok=True)
            raise IOError(f"Parquet completeness flag contradicts counts: {path.name}")
    tmp.replace(path)


def load_repair_overlay(path: Path | None) -> dict[str, pd.DataFrame]:
    """Load a validated BID/ASK M1 supplement; never edits the immutable raw archive."""
    if path is None:
        return {}
    raw = pd.read_csv(path)
    required = {"timestamp", "side", *OHLC, "volume"}
    missing = required - set(raw.columns)
    if missing or raw.empty:
        raise ValueError(f"repair overlay missing columns or empty: {sorted(missing)}")
    raw["side"] = raw["side"].astype(str).str.upper()
    if not set(raw["side"]).issubset({"BID", "ASK"}):
        raise ValueError("repair overlay side must be BID or ASK")
    ts_raw = pd.to_numeric(raw["timestamp"], errors="coerce")
    if ts_raw.isna().any():
        raise ValueError("repair overlay contains non-numeric timestamps")
    timestamps = pd.to_datetime(ts_raw, unit="ms", utc=True, errors="coerce")
    if timestamps.isna().any() or (timestamps != timestamps.dt.floor("min")).any():
        raise ValueError("repair overlay timestamps must be valid UTC minute boundaries")
    raw["timestamp_utc"] = timestamps
    values = raw[OHLC + ["volume"]].apply(pd.to_numeric, errors="coerce")
    if values.isna().any().any() or not np.isfinite(values.to_numpy(dtype="float64")).all():
        raise ValueError("repair overlay contains non-numeric or non-finite OHLCV")
    if (values[OHLC] <= 0).any().any() or (values["volume"] < 0).any():
        raise ValueError("repair overlay contains non-positive OHLC or negative volume")
    bad = ((values["high"] < values[["open", "close", "low"]].max(axis=1))
           | (values["low"] > values[["open", "close", "high"]].min(axis=1)))
    if bad.any():
        raise ValueError(f"repair overlay contains {int(bad.sum())} OHLC geometry violations")
    raw[OHLC + ["volume"]] = values
    if raw.duplicated(["side", "timestamp_utc"]).any():
        raise ValueError("repair overlay contains duplicate side/timestamp rows")
    overlays = {}
    for side in ("BID", "ASK"):
        subset = raw.loc[raw["side"] == side, ["timestamp_utc", *OHLC, "volume"]]
        if subset.empty:
            raise ValueError(f"repair overlay is missing {side} rows")
        frame = subset.set_index("timestamp_utc").drop(columns=[]).sort_index()
        frame.index = pd.DatetimeIndex(frame.index, name="timestamp")
        overlays[side] = frame
    if not overlays["BID"].index.equals(overlays["ASK"].index):
        raise ValueError("repair overlay BID/ASK timestamps do not match exactly")
    return overlays


def apply_repair_overlay(frame: pd.DataFrame, overlays: dict[str, pd.DataFrame],
                         side: str, month_start: pd.Timestamp) -> tuple[pd.DataFrame, int]:
    """Append only expected-open missing M1 rows from a separate overlay."""
    repair = overlays.get(side)
    if repair is None:
        return frame, 0
    month_end = month_start + pd.offsets.MonthBegin(1)
    repair = repair.loc[(repair.index >= month_start) & (repair.index < month_end)]
    if repair.empty:
        return frame, 0
    expected = expected_session_calendar(month_start, month_end)
    if not expected.reindex(repair.index).fillna(False).all():
        raise ValueError(f"{side}: repair overlay contains non-session minutes")
    overlap = frame.index.intersection(repair.index)
    if len(overlap):
        raise ValueError(f"{side}: repair overlay would overwrite {len(overlap)} existing raw rows")
    combined = pd.concat([frame, repair]).sort_index()
    if combined.index.has_duplicates or not combined.index.is_monotonic_increasing:
        raise ValueError(f"{side}: repaired M1 index is not unique and sorted")
    return combined, int(len(repair))


def build(source_dir: Path, start_month: str, end_month_exclusive: str,
          output_dir: Path | None = None, overwrite: bool = False,
          source_commit: str | None = None, repair_overlay: Path | None = None):
    source_dir = source_dir.resolve()
    output_dir = (output_dir or source_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    months = month_starts(start_month, end_month_exclusive)
    inventory, _expected_months, extra_months = source_inventory(source_dir, months)
    repair_overlay_path = repair_overlay.resolve() if repair_overlay is not None else None
    repair_overlays = load_repair_overlay(repair_overlay_path)
    try:
        detected_commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[1],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        detected_commit = None
    package_versions = {}
    for package in ("pandas", "numpy", "pyarrow"):
        try:
            package_versions[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            package_versions[package] = None
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": source_commit or os.environ.get("GITHUB_SHA") or detected_commit,
        "builder_sha256": sha256_file(Path(__file__).resolve()),
        "calendar_sha256": {
            path.name: sha256_file(path) for path in sorted(CALENDAR_DIR.glob("*.json"))
        },
        "runtime": {"python": platform.python_version(), **package_versions},
        "instrument": "XAUUSD", "source_dir": str(source_dir),
        "archive_m1_start_utc": ARCHIVE_M1_START_UTC.isoformat(),
        "expected_session_calendar_clipped_before_archive_start": True,
        "session_model_known_from_utc": GOLD_LIVE_LAUNCH_UTC.isoformat(),
        "pre_launch_session_regime_status": (
            "UNVERIFIED" if months[0] < GOLD_LIVE_LAUNCH_UTC else "NOT_IN_BUILD_RANGE"
        ),
        "output_dir": str(output_dir), "start_month": start_month,
        "end_month_exclusive": end_month_exclusive,
        "timeframes": list(TIMEFRAMES), "sides": ["BID", "ASK"],
        "months_expected": len(months), "months": [], "outputs": [],
        "repair_overlay": {
            "enabled": repair_overlay_path is not None,
            "path": str(repair_overlay_path) if repair_overlay_path is not None else None,
            "sha256": sha256_file(repair_overlay_path) if repair_overlay_path is not None else None,
            "rows_by_side": {side: int(len(repair_overlays.get(side, []))) for side in ("BID", "ASK")},
        },
        "missing_source_files": [], "out_of_range_source_months_ignored": extra_months,
        "errors": [], "status": "RUNNING",
    }
    weekly_parts = {"BID": [], "ASK": []}
    weekly_expected_parts = []
    archive_first = months[0]
    archive_last_exclusive = months[-1] + pd.offsets.MonthBegin(1)

    for month_start in months:
        month = month_start.strftime("%Y-%m")
        month_end = month_start + pd.offsets.MonthBegin(1)
        month_record = {"month": month, "sides": {}}
        expected_calendar = expected_session_calendar(month_start, month_end)
        month_indexes = {}
        weekly_expected = expected_calendar.resample(
            "W-MON", label="left", closed="left", origin="start_day"
        ).sum().astype("int32")
        weekly_expected_parts.append(weekly_expected)
        for side in ("BID", "ASK"):
            path = inventory.get((month, side))
            if path is None:
                manifest["missing_source_files"].append(f"XAUUSD_{month}_M1_{side}.csv")
                month_record["sides"][side] = {"status": "MISSING"}
                empty_week = pd.DataFrame({
                    "open": np.nan, "high": np.nan, "low": np.nan, "close": np.nan,
                    "volume": np.nan, "source_m1_count": np.zeros(len(weekly_expected), dtype="int32"),
                    "expected_m1_count": weekly_expected.to_numpy(dtype="int32"),
                }, index=weekly_expected.index)
                weekly_parts[side].append(empty_week)
                continue
            try:
                source_hash = sha256_file(path)
                raw_frame = read_month(path, month_start)
                if raw_frame.empty:
                    raise ValueError("source file has no rows")
                raw_month_indexes = raw_frame.index
                frame, repair_rows_applied = apply_repair_overlay(
                    raw_frame, repair_overlays, side, month_start
                )
                month_indexes[side] = frame.index
                bars, _weekly_expected, source_rows, out_of_session, boundary_print_rows = aggregate_month(frame, month_start)
                expected_session_rows = source_rows - out_of_session
                for tf, result in bars.items():
                    if int(result["source_m1_count"].sum()) != expected_session_rows:
                        raise ValueError(f"{tf}: source-row conservation failed")
                    if (result["source_m1_count"] > result["expected_m1_count"]).any():
                        raise ValueError(f"{tf}: source count exceeds expected session count")
                    present = result.dropna(subset=OHLC)
                    if ((present["high"] < present[["open", "close", "low"]].max(axis=1))
                            | (present["low"] > present[["open", "close", "high"]].min(axis=1))
                            | (present["volume"] < 0)).any():
                        raise ValueError(f"{tf}: derived OHLCV invariant failed")
                verified_expected = expected_calendar.loc[
                    expected_calendar.index >= GOLD_LIVE_LAUNCH_UTC
                ]
                raw_source_gap_audit = audit_expected_open_m1_gaps(
                    verified_expected, raw_month_indexes
                )
                effective_source_gap_audit = audit_expected_open_m1_gaps(
                    verified_expected, frame.index
                )
                month_record["sides"][side] = {
                    "status": "PASS", "source_file": path.name,
                    "source_bytes": path.stat().st_size, "source_sha256": source_hash,
                    "source_m1_rows": int(len(raw_frame)),
                    "effective_m1_rows": int(source_rows),
                    "repair_overlay_rows_applied": repair_rows_applied,
                    "out_of_session_rows": out_of_session,
                    "boundary_print_rows": boundary_print_rows,
                    "source_gap_audit": raw_source_gap_audit,
                    "effective_source_gap_audit": effective_source_gap_audit,
                }
                for tf, result in bars.items():
                    if tf == "W1":
                        weekly_parts[side].append(result)
                        continue
                    out_path = output_dir / f"XAUUSD_{month}_{tf}_{side}.parquet"
                    write_parquet_atomic(result, out_path, overwrite)
                    manifest["outputs"].append({
                        "file": out_path.name, "rows": len(result),
                        "bytes": out_path.stat().st_size, "sha256": sha256_file(out_path),
                        "complete_bars": int(result["is_complete"].sum()),
                        "incomplete_bars": int((~result["is_complete"]).sum()),
                        "source_m1_count": int(result["source_m1_count"].sum()),
                        "expected_m1_count": int(result["expected_m1_count"].sum()),
                    })
            except Exception as exc:
                month_record["sides"][side] = {"status": "FAILED", "error": repr(exc)}
                manifest["errors"].append({"month": month, "side": side, "error": repr(exc)})
                empty_week = pd.DataFrame({
                    "open": np.nan, "high": np.nan, "low": np.nan, "close": np.nan,
                    "volume": np.nan, "source_m1_count": np.zeros(len(weekly_expected), dtype="int32"),
                    "expected_m1_count": weekly_expected.to_numpy(dtype="int32"),
                }, index=weekly_expected.index)
                weekly_parts[side].append(empty_week)
        if "BID" in month_indexes and "ASK" in month_indexes:
            match = month_indexes["BID"].equals(month_indexes["ASK"])
            month_record["bid_ask_timestamps_match"] = match
            if not match:
                manifest["errors"].append({"month": month, "error": "BID/ASK timestamp indexes differ"})
        else:
            month_record["bid_ask_timestamps_match"] = False
        manifest["months"].append(month_record)

    if weekly_expected_parts:
        expected_weekly = pd.concat(weekly_expected_parts).groupby(level=0).sum()
        for side in ("BID", "ASK"):
            weekly = merge_weekly_parts(
                weekly_parts[side], archive_first, archive_last_exclusive
            )
            if not weekly.empty:
                weekly["expected_m1_count"] = expected_weekly.reindex(weekly.index).fillna(0).astype("int32")
                weekly_session_known = weekly.index >= GOLD_LIVE_LAUNCH_UTC
                weekly["session_model_status"] = np.where(
                    weekly_session_known, "KNOWN_LIVE_PRODUCT", "UNVERIFIED_PRE_LAUNCH"
                )
                weekly["is_complete"] = (
                    weekly_session_known
                    & (weekly["expected_m1_count"] > 0)
                    & (weekly["source_m1_count"] == weekly["expected_m1_count"])
                    & (weekly.index >= archive_first.floor("D"))
                    & (weekly.index + pd.Timedelta(days=7) <= archive_last_exclusive)
                )
                for month_key, group in weekly.groupby(weekly.index.strftime("%Y-%m")):
                    out_path = output_dir / f"XAUUSD_{month_key}_W1_{side}.parquet"
                    write_parquet_atomic(group, out_path, overwrite)
                    manifest["outputs"].append({
                        "file": out_path.name, "rows": len(group),
                        "bytes": out_path.stat().st_size, "sha256": sha256_file(out_path),
                        "complete_bars": int(group["is_complete"].sum()),
                        "incomplete_bars": int((~group["is_complete"]).sum()),
                        "source_m1_count": int(group["source_m1_count"].sum()),
                        "expected_m1_count": int(group["expected_m1_count"].sum()),
                    })

    total_complete_bars = sum(int(item["complete_bars"]) for item in manifest["outputs"])
    total_incomplete_bars = sum(int(item["incomplete_bars"]) for item in manifest["outputs"])
    total_output_bars = total_complete_bars + total_incomplete_bars
    manifest["total_complete_bars"] = total_complete_bars
    manifest["total_incomplete_bars"] = total_incomplete_bars
    manifest["total_output_bars"] = total_output_bars
    manifest["complete_bar_ratio"] = (
        total_complete_bars / total_output_bars if total_output_bars else 0.0
    )
    manifest["bar_eligibility_policy"] = (
        "Only rows with is_complete=true may be used for indicators, signals, "
        "entries or exits. Incomplete rows remain diagnostic records and must "
        "never be forward-filled or synthesized."
    )
    manifest["timeframe_anchors_utc"] = {
        "M5": "UTC 5-minute boundaries",
        "M15": "UTC 15-minute boundaries",
        "H1": "UTC hour boundaries",
        "H4": "UTC 00:00-anchored 4-hour boundaries",
        "D1": "UTC calendar day",
        "W1": "Monday 00:00 UTC; stitched across month boundaries",
        "MN1": "UTC calendar month",
    }
    source_gap_minutes_by_side = {
        side: sum(
            int(side_data.get("source_gap_audit", {}).get("missing_expected_open_m1_minutes", 0))
            for month_data in manifest["months"]
            for side_name, side_data in month_data["sides"].items()
            if side_name == side and side_data.get("status") == "PASS"
        )
        for side in ("BID", "ASK")
    }
    manifest["unclassified_expected_open_m1_gap_minutes_by_side"] = source_gap_minutes_by_side
    manifest["unclassified_expected_open_m1_gap_minutes_total"] = sum(source_gap_minutes_by_side.values())
    effective_gap_minutes_by_side = {
        side: sum(
            int(side_data.get("effective_source_gap_audit", {}).get("missing_expected_open_m1_minutes", 0))
            for month_data in manifest["months"]
            for side_name, side_data in month_data["sides"].items()
            if side_name == side and side_data.get("status") == "PASS"
        )
        for side in ("BID", "ASK")
    }
    manifest["effective_unclassified_expected_open_m1_gap_minutes_by_side"] = effective_gap_minutes_by_side
    manifest["effective_unclassified_expected_open_m1_gap_minutes_total"] = sum(effective_gap_minutes_by_side.values())
    manifest["repair_overlay_rows_applied_total"] = sum(
        int(side_data.get("repair_overlay_rows_applied", 0))
        for month_data in manifest["months"]
        for side_data in month_data["sides"].values()
    )
    # Raw archive certification remains tied to immutable source files. The
    # effective count separately measures coverage after explicitly supplied overlays.
    prelaunch_session_unverified = months[0] < GOLD_LIVE_LAUNCH_UTC
    manifest["effective_archive_certified"] = (
        not manifest["missing_source_files"] and not manifest["errors"]
        and not prelaunch_session_unverified
        and manifest["effective_unclassified_expected_open_m1_gap_minutes_total"] == 0
    )
    # Partial first/last timeframe bins at archive boundaries are expected and
    # remain excluded by is_complete. Internal expected-open source gaps,
    # missing files, or build errors still block certification.
    manifest["archive_certified"] = (
        not manifest["missing_source_files"] and not manifest["errors"]
        and not prelaunch_session_unverified
        and manifest["unclassified_expected_open_m1_gap_minutes_total"] == 0
    )
    if manifest["missing_source_files"] or manifest["errors"]:
        manifest["status"] = "BLOCKED_INCOMPLETE_SOURCE_OR_BUILD"
    elif prelaunch_session_unverified:
        manifest["status"] = "BLOCKED_UNVERIFIED_PRE_LAUNCH_SESSION_REGIME"
    elif manifest["unclassified_expected_open_m1_gap_minutes_total"] > 0:
        manifest["status"] = "BLOCKED_UNCLASSIFIED_SOURCE_GAPS"
    elif total_complete_bars == 0:
        manifest["status"] = "BLOCKED_NO_COMPLETE_BARS"
    elif total_incomplete_bars:
        manifest["status"] = "PASS_WITH_INCOMPLETE_BARS"
    else:
        manifest["status"] = "PASS"
    manifest["source_file_count"] = len([
        r for m in manifest["months"] for r in m["sides"].values()
        if r.get("status") == "PASS"
    ])
    manifest["total_boundary_print_rows"] = sum(
        side_data.get("boundary_print_rows", 0)
        for month_data in manifest["months"]
        for side_data in month_data["sides"].values()
        if side_data.get("status") == "PASS"
    )
    manifest["output_file_count"] = len(manifest["outputs"])
    manifest_path = output_dir / "xauusd_timeframe_build_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True,
                        help="flat directory containing XAUUSD_YYYY-MM_M1_BID/ASK.csv")
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="defaults to source-dir; all outputs remain flat")
    parser.add_argument("--start-month", required=True, help="inclusive YYYY-MM")
    parser.add_argument("--end-month-exclusive", required=True, help="exclusive YYYY-MM")
    parser.add_argument("--overwrite", action="store_true",
                        help="explicitly replace existing derived Parquet outputs")
    parser.add_argument("--source-commit", default=None,
                        help="source Git commit SHA to record in the manifest")
    parser.add_argument("--repair-overlay", type=Path, default=None,
                        help="validated BID/ASK M1 supplement CSV; raw source files remain unchanged")
    args = parser.parse_args()
    result = build(args.source_dir, args.start_month, args.end_month_exclusive,
                   args.output_dir, args.overwrite, args.source_commit, args.repair_overlay)
    print(json.dumps({k: result[k] for k in (
        "status", "archive_certified", "months_expected", "source_file_count", "output_file_count",
        "unclassified_expected_open_m1_gap_minutes_by_side",
        "unclassified_expected_open_m1_gap_minutes_total",
        "effective_unclassified_expected_open_m1_gap_minutes_by_side",
        "effective_unclassified_expected_open_m1_gap_minutes_total",
        "repair_overlay_rows_applied_total", "repair_overlay",
        "missing_source_files", "errors"
    )}, ensure_ascii=False, indent=2))
    return 0 if result["status"] in ("PASS", "PASS_WITH_INCOMPLETE_BARS") else 2


if __name__ == "__main__":
    raise SystemExit(main())

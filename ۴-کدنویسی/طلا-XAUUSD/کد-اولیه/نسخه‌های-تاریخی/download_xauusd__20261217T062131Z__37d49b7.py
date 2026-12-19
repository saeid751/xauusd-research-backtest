#!/usr/bin/env python3
"""Download XAUUSD M1 bid/ask history and build validated multi-timeframe Parquet files.

Design rules (see docs/DATA_POLICY.md):
  * one request per calendar month, per side, so a failure stays local to that month;
  * a month with no data is reported as NO_DATA; strict certification rejects it
    until the window is independently reviewed;
  * transient errors are retried with exponential backoff;
  * a 0-byte / header-only file is never accepted as data;
  * months already present with a valid file are reused, never re-downloaded;
  * gaps are reported instead of being filled.
"""
from __future__ import annotations

import argparse
import calendar
import hashlib
import math
import json
import logging
import re
import shutil
import subprocess
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from market_sessions import (gap_report as session_gap_report, session_open_minute_series,\n                             is_documented_closed_minute, is_provider_break_boundary_minute,\n                             is_us_holiday_close_boundary)
RAW = ROOT / "data" / "raw" / "dukascopy"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports" / "data_quality"
LOGS = ROOT / "logs"
TIMEFRAMES = {"M1": None, "M5": "5min", "M15": "15min", "H1": "1h",
              "H4": "4h", "D1": "1D", "W1": "W-MON"}
OHLC = ["open", "high", "low", "close"]

MIN_VALID_BYTES = 200
MIN_FULL_MONTH_ROWS = 10_000  # Reject short test samples masquerading as a full month
STATUS_OK = "DOWNLOADED"
STATUS_REUSED = "REUSED_EXISTING"
STATUS_NO_DATA = "NO_DATA"
STATUS_FAILED = "FAILED"


def month_ranges(start: date, end: date):
    y, m = start.year, start.month
    while date(y, m, 1) < end:
        first = date(y, m, 1)
        nxt = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
        a, b = max(first, start), min(nxt, end)
        if a < b:
            yield a, b
        y, m = nxt.year, nxt.month


def setup_logging():
    LOGS.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler(LOGS / "download_xauusd.log", encoding="utf-8"),
                                  logging.StreamHandler(sys.stdout)],
                        force=True)


def expected_file(side: str, a: date, b: date) -> Path:
    return RAW / side / f"xauusd-m1-{side}-{a.isoformat()}-{b.isoformat()}.csv"


def minimum_expected_rows(path: Path) -> int:
    """Scale a conservative row floor to the requested fraction of its calendar month."""
    match = re.search(r"-(\d{4}-\d{2}-\d{2})-(\d{4}-\d{2}-\d{2})\.csv$", path.name)
    if not match:
        return MIN_FULL_MONTH_ROWS
    start, end = date.fromisoformat(match.group(1)), date.fromisoformat(match.group(2))
    month_days = calendar.monthrange(start.year, start.month)[1]
    requested_days = max((end - start).days, 1)
    return max(100, math.ceil(MIN_FULL_MONTH_ROWS * requested_days / month_days))


SESSION_COVERAGE_MIN = 0.995
MAX_MISSING_SESSION_RUN_MINUTES = 10
SESSION_CALENDAR_CERTIFIED_FROM = date(2011, 4, 10)


def session_coverage_report(timestamps: pd.DatetimeIndex, start: date, end: date,\n                            frame: pd.DataFrame | None = None) -> dict:
    """Measure observed M1 timestamps against the DST-aware expected XAUUSD session calendar."""
    if start < SESSION_CALENDAR_CERTIFIED_FROM:
        return {"status": "UNVERIFIED_PRELAUNCH",
                "detail": f"session calendar is not certified before {SESSION_CALENDAR_CERTIFIED_FROM.isoformat()}",
                "coverage": None, "expected_minutes": 0, "missing_minutes": None,
                "longest_missing_run_minutes": None}
    expected = session_open_minute_series(
        pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    ).index
    if len(expected) == 0:
        return {"status": "BLOCKED_NO_EXPECTED_SESSION",
                "detail": "requested window contains no expected tradable-session minutes",
                "coverage": None, "expected_minutes": 0, "missing_minutes": 0,
                "longest_missing_run_minutes": 0}
    observed = pd.DatetimeIndex(timestamps)
    if observed.tz is None:
        observed = observed.tz_localize("UTC")
    else:
        observed = observed.tz_convert("UTC")
    missing = expected.difference(observed)
    coverage = 1.0 - (len(missing) / len(expected))
    unclassified_out_of_session = []
    if frame is not None:
        expected_set = set(expected)
        prices = frame[OHLC].apply(pd.to_numeric, errors="coerce")
        volumes = pd.to_numeric(frame["volume"], errors="coerce")
        for position, timestamp in enumerate(observed):
            if timestamp in expected_set:
                continue
            row_prices = prices.iloc[position]
            zero_volume_flat = (
                float(volumes.iloc[position]) == 0.0
                and row_prices.nunique(dropna=False) == 1
            )
            if zero_volume_flat:
                continue
            if (is_documented_closed_minute(timestamp)
                    or is_provider_break_boundary_minute(timestamp)
                    or is_us_holiday_close_boundary(timestamp)):
                continue
            unclassified_out_of_session.append(timestamp.isoformat())
    longest = 0
    if len(missing):
        missing_series = pd.Series(missing)
        groups = missing_series.diff().ne(pd.Timedelta(minutes=1)).cumsum()
        longest = int(missing_series.groupby(groups).size().max())
    passed = (coverage >= SESSION_COVERAGE_MIN
              and longest <= MAX_MISSING_SESSION_RUN_MINUTES
              and not unclassified_out_of_session)
    return {
        "status": "PASS" if passed else "BLOCKED",
        "detail": (f"coverage={coverage:.6%} (minimum {SESSION_COVERAGE_MIN:.3%}); "
                   f"longest_missing_run={longest}m (maximum {MAX_MISSING_SESSION_RUN_MINUTES}m); "
                   f"unclassified_out_of_session_rows={len(unclassified_out_of_session)}"),
        "coverage": coverage, "expected_minutes": int(len(expected)),
        "missing_minutes": int(len(missing)),
        "longest_missing_run_minutes": longest,
        "unclassified_out_of_session_rows": len(unclassified_out_of_session),
        "unclassified_out_of_session_examples": unclassified_out_of_session[:20],
    }


def validate_csv_file(path: Path, min_rows: int | None = None,
                      expected_start: date | None = None,
                      expected_end: date | None = None) -> tuple[bool, str]:
    """Validate structure AND expected-session completeness; hashes/row floors alone are insufficient."""
    if not path.is_file():
        return False, "file does not exist"
    try:
        size = path.stat().st_size
        if size < MIN_VALID_BYTES:
            return False, f"file too small ({size} bytes)"
        frame = pd.read_csv(path)
        required = {"timestamp", *OHLC, "volume"}
        if frame.empty or not required.issubset(frame.columns):
            return False, "empty CSV or required columns missing"
        floor = minimum_expected_rows(path) if min_rows is None else min_rows
        if len(frame) < floor:
            return False, f"too few rows ({len(frame)} < {floor})"
        raw_ts = pd.to_numeric(frame["timestamp"], errors="coerce")
        if raw_ts.isna().any():
            return False, "timestamp contains non-numeric or missing values"
        ts = pd.to_datetime(raw_ts, unit="ms", utc=True, errors="coerce")
        if ts.isna().any():
            return False, "timestamp cannot be parsed as Unix milliseconds"
        if not ts.is_monotonic_increasing:
            return False, "timestamps are not strictly ordered"
        if ts.duplicated().any():
            return False, "duplicate timestamps found"
        match = re.search(r"-(\d{4}-\d{2}-\d{2})-(\d{4}-\d{2}-\d{2})\.csv$", path.name)
        if expected_start is None or expected_end is None:
            if not match:
                return False, "cannot determine requested [from, to) dates for session validation"
            parsed_start, parsed_end = (date.fromisoformat(x) for x in match.groups())
            expected_start = expected_start or parsed_start
            expected_end = expected_end or parsed_end
        start_ts, end_ts = pd.Timestamp(expected_start, tz="UTC"), pd.Timestamp(expected_end, tz="UTC")
        if (ts < start_ts).any() or (ts >= end_ts).any():
            return False, "timestamps fall outside the requested [from, to) range"
        prices = frame[OHLC].apply(pd.to_numeric, errors="coerce")
        if prices.isna().any().any():
            return False, "OHLC contains non-numeric or missing values"
        if not np.isfinite(prices.to_numpy(dtype="float64")).all():
            return False, "OHLC contains non-finite values"
        if (prices <= 0).any().any():
            return False, "OHLC contains non-positive prices"
        volume = pd.to_numeric(frame["volume"], errors="coerce")
        if volume.isna().any() or not np.isfinite(volume.to_numpy(dtype="float64")).all():
            return False, "volume contains non-numeric or non-finite values"
        if (volume < 0).any():
            return False, "volume contains negative values"
        invalid = (
            (prices["high"] < prices[["open", "close", "low"]].max(axis=1))
            | (prices["low"] > prices[["open", "close", "high"]].min(axis=1))
            | (prices["high"] < prices["low"])
        )
        if invalid.any():
            return False, f"OHLC invariant violations ({int(invalid.sum())})"
        coverage = session_coverage_report(pd.DatetimeIndex(ts), expected_start, expected_end, frame=frame)
        if coverage["status"] != "PASS":
            return False, f"temporal validation {coverage['status']}: {coverage['detail']}"
        return True, f"{len(frame)} rows, {size} bytes; {coverage['detail']}"
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        return False, f"cannot parse CSV: {exc}"


def is_valid_file(path: Path) -> bool:
    return validate_csv_file(path)[0]


def _run_cli(side: str, a: date, b: date, workdir: Path) -> subprocess.CompletedProcess:
    cmd = ["npx", "--yes", "dukascopy-node@1.52.0", "-i", "xauusd",
           "-from", a.isoformat(), "-to", b.isoformat(), "-t", "m1",
           "-p", side, "-f", "csv", "-v", "-fl", "-utc", "0", "-dir", str(workdir),
           "--cache", "--cache-path", str(RAW / ".cache"),
           "--retries", "3", "--rate-limit-retries", "3", "--retry-on-empty",
           "--batch-size", "5", "--batch-pause", "1500"]
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)


def attempt_download(side: str, a: date, b: date) -> tuple[str, str]:
    """One attempt. Returns (status, detail) with status in DOWNLOADED / NO_DATA / FAILED."""
    workdir = RAW / ".tmp" / f"{side}-{a.isoformat()}"
    shutil.rmtree(workdir, ignore_errors=True)
    workdir.mkdir(parents=True, exist_ok=True)
    try:
        result = _run_cli(side, a, b, workdir)
        if result.stdout:
            logging.info(result.stdout[-2000:])
        csv_outputs = sorted(workdir.glob("*.csv"))
        produced = [p for p in csv_outputs if validate_csv_file(p, expected_start=a, expected_end=b)[0]]
        # Never accept a partial or malformed CSV from a failed CLI process.
        if produced and result.returncode == 0:
            if len(produced) != 1 or len(csv_outputs) != 1:
                return STATUS_FAILED, f"expected exactly one CSV output, found {len(csv_outputs)} ({len(produced)} valid)"
            target = expected_file(side, a, b)
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                quarantine = RAW / ".quarantine" / side
                quarantine.mkdir(parents=True, exist_ok=True)
                old_hash = sha256_file(target) if "sha256_file" in globals() else hashlib.sha256(target.read_bytes()).hexdigest()
                preserved = quarantine / f"{target.name}.{old_hash[:12]}.invalid"
                if not preserved.exists():
                    shutil.copy2(target, preserved)
                    copied_hash = hashlib.sha256(preserved.read_bytes()).hexdigest()
                    if copied_hash != old_hash:
                        preserved.unlink(missing_ok=True)
                        return STATUS_FAILED, "could not preserve invalid existing file byte-for-byte"
                logging.warning("Preserved invalid prior file at %s", preserved)
            # Atomic replacement only after the new CSV passed full validation.
            import os
            os.replace(produced[0], target)
            return STATUS_OK, f"{target.stat().st_size} bytes"
        combined = f"{result.stdout}\n{result.stderr}".lower()
        empty_markers = ("empty dataset", "no data", "empty response")
        if result.returncode == 0 and any(m in combined for m in empty_markers):
            return STATUS_NO_DATA, "provider explicitly reported an empty data window"
        detail = result.stderr or result.stdout or f"CLI exited {result.returncode} without a valid CSV"
        if csv_outputs and result.returncode != 0:
            detail = f"CLI exited {result.returncode} after producing a partial CSV or invalid CSV; discarded. {detail}"
        elif csv_outputs and not produced:
            detail = f"CLI produced a CSV that failed full-file validation; discarded. {detail}"
        return STATUS_FAILED, detail[-500:]
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def download_month(side: str, a: date, b: date, retries: int, delay: float,
                   force_download: bool = False) -> tuple[str, str]:
    target = expected_file(side, a, b)
    if target.exists() and not force_download:
        valid, detail = validate_csv_file(target)
        if valid:
            return STATUS_REUSED, f"existing {target.stat().st_size} bytes; {detail}"
        return STATUS_FAILED, (
            f"existing raw file is invalid and was left untouched: {detail}; "
            "explicit --force-download is required for a separately authorized replacement"
        )
    last = (STATUS_FAILED, "not attempted")
    for attempt in range(1, retries + 1):
        logging.info("Downloading %s %s to %s (attempt %d/%d)", side, a, b, attempt, retries)
        status, detail = attempt_download(side, a, b)
        if status in (STATUS_OK, STATUS_REUSED):
            logging.info("OK %s %s-%s: %s", side, a, b, detail)
            return status, detail
        last = (status, detail)
        if status == STATUS_NO_DATA:
            logging.warning("Empty response for %s %s-%s (attempt %d/%d): %s",
                            side, a, b, attempt, retries, detail)
            if attempt < retries:
                time.sleep(delay * (2 ** (attempt - 1)))
            continue
        logging.error("Attempt %d failed for %s %s-%s: %s", attempt, side, a, b, detail)
        if attempt < retries:
            backoff = delay * (2 ** (attempt - 1))
            logging.info("Retrying in %.1fs", backoff)
            time.sleep(backoff)
    return last


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _file_overlaps_range(path: Path, start: date | None, end: date | None) -> bool:
    if start is None or end is None:
        return True
    match = re.search(r"-(\d{4}-\d{2}-\d{2})-(\d{4}-\d{2}-\d{2})\.csv$", path.name)
    if not match:
        return True
    file_start, file_end = date.fromisoformat(match.group(1)), date.fromisoformat(match.group(2))
    return file_end > start and file_start < end


def read_side(side: str, start: date | None = None, end: date | None = None):
    files = sorted(p for p in (RAW / side).glob("*.csv")
                   if _file_overlaps_range(p, start, end))
    frames, failures = [], []
    raw_file_integrity = []
    for path in files:
        try:
            size = path.stat().st_size
            raw_file_integrity.append({
                "file": str(path.relative_to(ROOT)), "bytes": size,
                "sha256": sha256_file(path),
            })
        except OSError as exc:
            failures.append({"file": str(path), "error": f"cannot inspect raw file: {exc!r}"})
            continue
        if size == 0:
            failures.append({"file": str(path), "error": "zero-byte file ignored"})
            continue
        valid, validation_detail = validate_csv_file(path)
        if not valid:
            failures.append({"file": str(path), "error": validation_detail})
            continue
        try:
            frame = pd.read_csv(path)
            required = {"timestamp", *OHLC}
            if frame.empty or not required.issubset(frame.columns):
                failures.append({"file": str(path), "error": "required columns missing or no rows"})
                continue
            frame["timestamp"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True, errors="coerce")
            if start is not None and end is not None:
                frame = frame[(frame["timestamp"] >= pd.Timestamp(start, tz="UTC"))
                              & (frame["timestamp"] < pd.Timestamp(end, tz="UTC"))]
            for col in OHLC + (["volume"] if "volume" in frame.columns else []):
                frame[col] = pd.to_numeric(frame[col], errors="coerce")
            frame = frame.dropna(subset=["timestamp"] + OHLC)
            keep = ["timestamp"] + OHLC + (["volume"] if "volume" in frame.columns else [])
            frames.append(frame[keep])
        except Exception as exc:  # noqa: BLE001 - reported, never silently dropped
            failures.append({"file": str(path), "error": repr(exc)})
    if not frames:
        return None, {"side": side, "files_found": len(files), "raw_file_integrity": raw_file_integrity, "read_failures": failures, "rows": 0}
    data = pd.concat(frames, ignore_index=True).sort_values("timestamp")
    duplicates = int(data.duplicated("timestamp").sum())
    data = data.drop_duplicates("timestamp", keep="last").set_index("timestamp").sort_index()
    invalid = ((data[OHLC] <= 0).any(axis=1)
               | (data["high"] < data[["open", "close", "low"]].max(axis=1))
               | (data["low"] > data[["open", "close", "high"]].min(axis=1))
               | (data["high"] < data["low"]))
    invalid_count = int(invalid.sum())
    if invalid_count:
        REPORTS.mkdir(parents=True, exist_ok=True)
        data.loc[invalid].to_csv(REPORTS / f"xauusd_{side}_invalid_rows.csv")
        data = data.loc[~invalid]
    stats = {"side": side, "files_found": len(files), "raw_file_integrity": raw_file_integrity,
             "read_failures": failures,
             "duplicates_removed": duplicates, "invalid_rows_removed": invalid_count,
             "rows": int(len(data)), "first_timestamp_utc": data.index.min().isoformat(),
             "last_timestamp_utc": data.index.max().isoformat()}
    return data, stats


def gap_report(index: pd.DatetimeIndex) -> dict:
    """Use DST-aware Dukascopy XAUUSD sessions; holidays remain unclassified."""
    return session_gap_report(index)


def monthly_coverage(data: pd.DataFrame) -> dict:
    per_month = data.groupby([data.index.year, data.index.month]).size()
    return {f"{y}-{m:02d}": int(n) for (y, m), n in per_month.items()}


def bid_ask_overlap_report(bid: pd.DataFrame, ask: pd.DataFrame) -> dict:
    """Enforce the documented BID/ASK timestamp-overlap and nonnegative-spread policy."""
    aligned = ask[["close"]].join(
        bid[["close"]], how="inner", lsuffix="_ask", rsuffix="_bid"
    )
    bid_rows, ask_rows, matched = len(bid), len(ask), len(aligned)
    bid_ratio = matched / bid_rows if bid_rows else 0.0
    ask_ratio = matched / ask_rows if ask_rows else 0.0
    negative = int((aligned["close_ask"] - aligned["close_bid"] < 0).sum())
    passed = bid_ratio >= 0.9999 and ask_ratio >= 0.9999 and negative == 0
    return {
        "status": "PASS" if passed else "BLOCKED",
        "bid_rows": int(bid_rows), "ask_rows": int(ask_rows),
        "matched_rows": int(matched),
        "bid_overlap": bid_ratio, "ask_overlap": ask_ratio,
        "minimum_overlap": 0.9999, "negative_spread_rows": negative,
    }


def resample_side(data: pd.DataFrame, side: str) -> dict:
    """Build raw M1 plus session-filtered research timeframes.

    Raw M1 rows are preserved in the M1 output and tagged with is_session_open.
    All higher timeframes are aggregated only from expected tradable-session
    minutes, so provider/maintenance/holiday closure prints cannot affect OHLCV.
    """
    outputs = {}
    calendar_start = data.index.min().floor("D")
    # Extend beyond the final observation so the last weekly/daily bin is not
    # incorrectly marked complete merely because the source ends at its last row.
    calendar_end = data.index.max().ceil("D") + pd.Timedelta(days=8)
    expected_minutes = session_open_minute_series(calendar_start, calendar_end)
    session_mask = expected_minutes.reindex(data.index).fillna(0).astype(bool)
    research_data = data.loc[session_mask].copy()
    out_of_session_m1_rows = int((~session_mask).sum())

    for tf, rule in TIMEFRAMES.items():
        if rule is None:
            # Keep every original M1 observation for auditability; mark which
            # rows belong to the tradable research calendar.
            bars = data.copy()
            bars["is_session_open"] = session_mask
            complete_count = None
            incomplete_count = None
            research_input_rows = int(len(data))
        else:
            agg = {"open": "first", "high": "max", "low": "min", "close": "last"}
            if "volume" in research_data.columns:
                agg["volume"] = "sum"
            bars = research_data.resample(
                rule, label="left", closed="left", origin="start_day"
            ).agg(agg)
            bars = bars.dropna(subset=OHLC)
            source_counts = research_data["close"].resample(
                rule, label="left", closed="left", origin="start_day"
            ).count().reindex(bars.index).fillna(0).astype("int32")
            expected_counts = expected_minutes.resample(
                rule, label="left", closed="left", origin="start_day"
            ).sum().reindex(bars.index).fillna(0).astype("int32")
            bars["source_m1_count"] = source_counts
            bars["expected_m1_count"] = expected_counts
            bars["is_complete"] = (expected_counts > 0) & (source_counts == expected_counts)
            complete_count = int(bars["is_complete"].sum())
            incomplete_count = int((~bars["is_complete"]).sum())
            research_input_rows = int(len(research_data))

        path = PROCESSED / f"xauusd_{side}_{tf.lower()}.parquet"
        path.parent.mkdir(parents=True, exist_ok=True)
        bars.to_parquet(path, index=True, compression="zstd")
        outputs[tf] = {
            "rows": int(len(bars)), "file": str(path.relative_to(ROOT)),
            "complete_bars": complete_count, "incomplete_bars": incomplete_count,
            "out_of_session_m1_rows": out_of_session_m1_rows,
            "research_input_m1_rows": research_input_rows,
        }
    return outputs

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default=datetime.now(timezone.utc).date().isoformat(),
                        help="Exclusive UTC date; defaults to today (current day never included)")
    parser.add_argument("--sides", nargs="+", choices=["bid", "ask"], default=["bid", "ask"])
    parser.add_argument("--no-download", action="store_true", help="Only rebuild outputs from existing raw files")
    parser.add_argument("--download-only", action="store_true",
                        help="Download and write the manifest without rebuilding all historical timeframes")
    parser.add_argument("--retries", type=int, default=3, help="Attempts per month (default 3)")
    parser.add_argument("--retry-delay", type=float, default=5.0, help="Base backoff seconds")
    parser.add_argument("--strict", action="store_true",
                        help="Exit 2 if any month FAILED, is missing, or is explicitly NO_DATA")
    parser.add_argument("--force-download", action="store_true",
                        help="Re-fetch requested months even when schema-valid local CSVs exist; prior bytes are preserved in .quarantine before atomic replacement")
    parser.add_argument("--import-manifests", type=Path, default=None,
                        help="Import per-month extraction manifests from this directory during a no-download build")
    args = parser.parse_args()
    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    if start >= end:
        parser.error("--start must be earlier than --end")
    if args.no_download and args.download_only:
        parser.error("--no-download and --download-only cannot be used together")
    if args.force_download and (args.no_download or not args.download_only):
        parser.error("--force-download is permitted only with --download-only")
    setup_logging()
    RAW.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    ranges = list(month_ranges(start, end))
    months, failures, imported_no_data = [], [], []
    if args.no_download and args.import_manifests:
        manifest_files = sorted(args.import_manifests.rglob("xauusd_data_manifest.json"))
        for manifest_path in manifest_files:
            try:
                imported = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                failures.append({"manifest": str(manifest_path), "status": STATUS_FAILED,
                                 "detail": f"cannot read imported manifest: {exc}"})
                continue
            months.extend(imported.get("month_attempts", []))
            failures.extend(imported.get("failed_months", []))
            imported_no_data.extend(imported.get("no_data_months", []))
    if not args.no_download:
        if shutil.which("npx") is None:
            raise SystemExit("npx not found: run in a Node.js/npm environment")
        for a, b in ranges:
            for side in args.sides:
                status, detail = download_month(side, a, b, args.retries, args.retry_delay,
                                            force_download=args.force_download)
                entry = {"side": side, "from": a.isoformat(), "to": b.isoformat(),
                         "status": status, "detail": detail}
                months.append(entry)
                if status == STATUS_FAILED:
                    failures.append(entry)

    missing_files, no_data_months = [], []
    for a, b in ranges:
        for side in args.sides:
            path = expected_file(side, a, b)
            if not is_valid_file(path):
                if (any(m.get("side") == side and m.get("from") == a.isoformat()
                        and m.get("status") == STATUS_NO_DATA for m in months)
                    or any(m.get("side") == side and m.get("from") == a.isoformat()
                           for m in imported_no_data)):
                    no_data_months.append({"side": side, "from": a.isoformat(), "to": b.isoformat()})
                else:
                    missing_files.append({"side": side, "from": a.isoformat(),
                                          "to": b.isoformat(), "expected_file": str(path.relative_to(ROOT))})

    manifest = {"instrument": "XAUUSD", "provider": "Dukascopy via dukascopy-node",
                "requested_start_utc": start.isoformat(), "requested_end_exclusive_utc": end.isoformat(),
                "month_attempts": months, "failed_months": failures,
                "no_data_months": no_data_months, "missing_monthly_files": missing_files,
                "generated_at_utc": datetime.now(timezone.utc).isoformat(), "sides": {}}

    side_frames = {}
    if not args.download_only:
        for side in args.sides:
            frame, stats = read_side(side, start, end)
            if frame is None:
                manifest["sides"][side] = stats
                logging.error("No usable raw %s data found", side)
                continue
            stats["timeframes"] = resample_side(frame, side)
            stats["monthly_rows"] = monthly_coverage(frame)
            stats["gap_analysis"] = gap_report(frame.index)
            manifest["sides"][side] = stats
            side_frames[side] = frame

    if not args.download_only and "bid" in side_frames and "ask" in side_frames:
        aligned = side_frames["ask"][["close"]].join(
            side_frames["bid"][["close"]], how="inner", lsuffix="_ask", rsuffix="_bid")
        aligned["close_spread"] = aligned["close_ask"] - aligned["close_bid"]
        aligned.to_parquet(PROCESSED / "xauusd_spread_m1.parquet", compression="zstd")
        manifest["bid_ask_overlap"] = bid_ask_overlap_report(
            side_frames["bid"], side_frames["ask"]
        )
        manifest["bid_ask_overlap"].update({
            "mean_close_spread": float(aligned["close_spread"].mean()) if len(aligned) else None,
            "median_close_spread": float(aligned["close_spread"].median()) if len(aligned) else None,
        })

    real_missing = [m for m in missing_files]
    side_quality_failures = []
    for side, stats in manifest["sides"].items():
        if not isinstance(stats, dict):
            continue
        if stats.get("read_failures"):
            side_quality_failures.extend(
                {"side": side, **item} for item in stats["read_failures"]
            )
        if stats.get("duplicates_removed", 0):
            side_quality_failures.append({
                "side": side, "error": "duplicate timestamps found in raw archive",
                "count": stats["duplicates_removed"],
            })
        if stats.get("invalid_rows_removed", 0):
            side_quality_failures.append({
                "side": side, "error": "invalid OHLC rows found in raw archive",
                "count": stats["invalid_rows_removed"],
            })
    if manifest.get("bid_ask_overlap", {}).get("status") == "BLOCKED":
        side_quality_failures.append({
            "error": "BID/ASK overlap or spread policy failed",
            "details": manifest["bid_ask_overlap"],
        })
    manifest["side_quality_failures"] = side_quality_failures
    if failures or real_missing or side_quality_failures:
        manifest["status"] = "PARTIAL"
    elif no_data_months:
        manifest["status"] = "COMPLETE_WITH_NO_DATA_WINDOWS"
    else:
        manifest["status"] = "DOWNLOADED_PENDING_REVIEW"
    (REPORTS / "xauusd_data_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    logging.info("Manifest: %s", REPORTS / "xauusd_data_manifest.json")
    logging.info("status=%s failed=%d missing=%d no_data=%d",
                 manifest["status"], len(failures), len(real_missing), len(no_data_months))
    # A requested month with no rows is not proof of a complete archive.
    # It may be a provider outage, a transient empty response, or a coverage hole.
    # Keep NO_DATA visible in the manifest, but fail strict certification until
    # the operator has independently reviewed and explicitly accepted that window.
    if args.strict and (failures or real_missing or no_data_months or side_quality_failures):
        logging.error("Strict validation failed: failures=%d missing=%d no_data=%d quality=%d",
                      len(failures), len(real_missing), len(no_data_months), len(side_quality_failures))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

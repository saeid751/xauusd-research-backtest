#!/usr/bin/env python3
"""Audit raw XAUUSD M1 Bid/Ask files without downloading; volume semantics are a separate eligibility gate."""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import sys
from datetime import date, timezone
from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from market_sessions import gap_report
RAW = ROOT / "data" / "raw" / "dukascopy"
OUT = ROOT / "reports" / "data_quality" / "existing_data_audit.json"
OHLC = ["open", "high", "low", "close"]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def month_keys(start: date, end: date) -> list[str]:
    result = []
    y, m = start.year, start.month
    while date(y, m, 1) < end:
        result.append(f"{y}-{m:02d}")
        if m == 12:
            y, m = y + 1, 1
        else:
            m += 1
    return result


def _validated_filename_window(path: Path, side: str) -> tuple[date, date]:
    """Require the canonical side-specific filename and a valid non-empty [from,to) window."""
    match = re.fullmatch(
        rf"xauusd-m1-{re.escape(side)}-(\d{4}-\d{2}-\d{2})-(\d{4}-\d{2}-\d{2})\.csv",
        path.name,
    )
    if not match:
        raise ValueError(f"non-canonical {side.upper()} M1 filename")
    try:
        file_start, file_end = (date.fromisoformat(value) for value in match.groups())
    except ValueError as exc:
        raise ValueError(f"invalid dates in filename: {exc}") from exc
    if file_start >= file_end:
        raise ValueError("filename window must satisfy from < to")
    # Canonical archive objects are calendar-month files. The sole historical
    # exception is the documented first partial month at the archive boundary.
    valid_start = file_start.day == 1 or (
        file_start == date(2003, 5, 5) and file_end == date(2003, 6, 1)
    )
    if not valid_start or file_end.day != 1:
        raise ValueError(
            "non-canonical partial-month window; expected a calendar month "
            "or the documented 2003-05-05 archive-start window"
        )
    next_month = date(
        file_start.year + (file_start.month == 12),
        1 if file_start.month == 12 else file_start.month + 1,
        1,
    )
    if file_end != next_month:
        raise ValueError("filename window must cover exactly one calendar month")
    return file_start, file_end


def load_side(side: str, start: date | None = None, end: date | None = None) -> tuple[pd.DataFrame | None, dict]:
    paths = sorted(glob.glob(str(RAW / side / "*.csv")))
    if start is not None and end is not None:
        selected = []
        for raw_path in paths:
            try:
                file_start, file_end = _validated_filename_window(Path(raw_path), side)
            except ValueError:
                # Keep malformed names in the audit so they become explicit errors.
                selected.append(raw_path)
                continue
            if file_end > start and file_start < end:
                selected.append(raw_path)
        paths = selected
    frames, files, errors, volume_warnings = [], [], [], []
    for path in paths:
        entry = {"file": Path(path).name}
        try:
            entry["bytes"] = Path(path).stat().st_size
            entry["sha256"] = sha256_file(Path(path))
            file_start, file_end = _validated_filename_window(Path(path), side)
            if entry["bytes"] == 0:
                raise ValueError("zero-byte file")
            df = pd.read_csv(path)
            required = {"timestamp", *OHLC, "volume"}
            if not required.issubset(df.columns):
                raise ValueError(f"missing columns: {sorted(required - set(df.columns))}")
            if df.empty:
                raise ValueError("CSV contains no rows")
            raw_ts = pd.to_numeric(df["timestamp"], errors="coerce")
            ts = pd.to_datetime(raw_ts, unit="ms", utc=True, errors="coerce")
            bad_ts = int(ts.isna().sum())
            # Validate each source file before the archive-level sort below;
            # sorting must never conceal malformed source chronology.
            valid_ts = ts.dropna()
            invalid_timestamp_order = int(
                (valid_ts.diff().dropna() <= pd.Timedelta(0)).any()
            )
            invalid_timestamp_alignment = int(
                (valid_ts != valid_ts.dt.floor("min")).any()
            )
            invalid_timestamp_range = 0
            if len(valid_ts):
                window_start = pd.Timestamp(file_start, tz="UTC")
                window_end = pd.Timestamp(file_end, tz="UTC")
                invalid_timestamp_range = int(
                    ((valid_ts < window_start) | (valid_ts >= window_end)).any()
                )
            for col in OHLC:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            ohlc_values = df[OHLC].to_numpy(dtype="float64")
            bad_ohlc_mask = df[OHLC].isna().any(axis=1) | ~np.isfinite(ohlc_values).all(axis=1)
            bad_ohlc = int(bad_ohlc_mask.sum())
            volume = pd.to_numeric(df["volume"], errors="coerce")
            bad_volume_mask = volume.isna() | ~np.isfinite(volume.to_numpy(dtype="float64"))
            bad_volume_mask |= volume.lt(0)
            zero_volume_nonflat_mask = volume.eq(0) & df[OHLC].nunique(axis=1).ne(1)
            bad_volume = int(bad_volume_mask.sum())
            zero_volume_nonflat = int(zero_volume_nonflat_mask.sum())
            df["volume"] = volume
            df["ts"] = ts
            df = df.dropna(subset=["ts"] + OHLC)
            hard_invalid = bool(
                bad_ts or invalid_timestamp_order or invalid_timestamp_alignment
                or invalid_timestamp_range or bad_ohlc or bad_volume
            )
            entry.update({"status": "INVALID_ROWS" if hard_invalid else (
                              "OK_WITH_VOLUME_WARNINGS" if zero_volume_nonflat else "OK"),
                          "rows": int(len(df)), "invalid_timestamps": bad_ts,
                          "non_increasing_timestamp_sequence": invalid_timestamp_order,
                          "non_minute_aligned_timestamps": invalid_timestamp_alignment,
                          "timestamps_outside_filename_window": invalid_timestamp_range,
                          "invalid_ohlc_rows": bad_ohlc, "invalid_volume_rows": bad_volume,
                          "zero_volume_nonflat_rows": zero_volume_nonflat})
            if hard_invalid:
                errors.append({"file": entry["file"], "invalid_timestamps": bad_ts,
                               "non_increasing_timestamp_sequence": invalid_timestamp_order,
                               "non_minute_aligned_timestamps": invalid_timestamp_alignment,
                               "timestamps_outside_filename_window": invalid_timestamp_range,
                               "invalid_ohlc_rows": bad_ohlc, "invalid_volume_rows": bad_volume})
            if zero_volume_nonflat:
                volume_warnings.append({"file": entry["file"],
                                        "zero_volume_nonflat_rows": zero_volume_nonflat})
            if not df.empty:
                frames.append(df[["ts"] + OHLC + ["volume"]])
        except Exception as exc:
            entry["status"] = "ERROR"
            entry["error"] = str(exc)
            errors.append({"file": entry["file"], "error": str(exc)})
        files.append(entry)

    if not frames:
        return None, {"files": files, "rows": 0, "errors": errors,
                      "duplicates": 0, "invalid_ohlc_rows": 0, "invalid_volume_rows": 0,
                      "zero_volume_rows": 0, "zero_volume_flat_rows": 0,
                      "zero_volume_nonflat_rows": 0, "months_present": [],
                      "volume_semantics_warnings": volume_warnings,
                      "volume_semantics_status": "WARNING_ZERO_VOLUME_NONFLAT" if volume_warnings else "PASS"}

    raw = pd.concat(frames, ignore_index=True).sort_values("ts")
    if start is not None and end is not None:
        lower = pd.Timestamp(start, tz="UTC")
        upper = pd.Timestamp(end, tz="UTC")
        raw = raw[(raw["ts"] >= lower) & (raw["ts"] < upper)]
    if raw.empty:
        return None, {"files": files, "rows": 0, "errors": errors,
                      "duplicates": 0, "invalid_ohlc_rows": 0, "invalid_volume_rows": 0,
                      "zero_volume_rows": 0, "zero_volume_flat_rows": 0,
                      "zero_volume_nonflat_rows": 0, "months_present": [],
                      "monthly_coverage": {},
                      "volume_semantics_warnings": volume_warnings,
                      "volume_semantics_status": "WARNING_ZERO_VOLUME_NONFLAT" if volume_warnings else "PASS"}
    duplicates = int(raw.duplicated("ts").sum())
    data = raw.drop_duplicates("ts", keep="last").set_index("ts").sort_index()
    invalid = ((data[OHLC] <= 0).any(axis=1)
               | (data["high"] < data[["open", "close", "low"]].max(axis=1))
               | (data["low"] > data[["open", "close", "high"]].min(axis=1))
               | (data["high"] < data["low"]))
    invalid_count = int(invalid.sum())
    if invalid_count:
        errors.append({"invalid_ohlc_geometry_rows": invalid_count})
    volume = pd.to_numeric(data["volume"], errors="coerce")
    invalid_volume = volume.isna() | ~np.isfinite(volume.to_numpy(dtype="float64")) | volume.lt(0)
    zero_volume = volume.eq(0)
    zero_volume_nonflat = zero_volume & data[OHLC].nunique(axis=1).ne(1)
    invalid_volume_count = int(invalid_volume.sum())
    zero_volume_nonflat_count = int(zero_volume_nonflat.sum())
    if invalid_volume_count:
        errors.append({"invalid_volume_rows": invalid_volume_count})
    months = sorted({f"{x.year}-{x.month:02d}" for x in data.index})
    month_coverage = {}
    grouped = data.groupby([data.index.year, data.index.month], sort=True)
    for (year, month), chunk in grouped:
        month_coverage[f"{year}-{month:02d}"] = {
            "rows": int(len(chunk)),
            "first_utc": chunk.index.min().isoformat(),
            "last_utc": chunk.index.max().isoformat(),
        }
    stats = {"files": files, "rows": int(len(data)), "errors": errors,
             "duplicates": duplicates, "invalid_ohlc_rows": invalid_count,
             "invalid_volume_rows": invalid_volume_count,
             "zero_volume_rows": int(zero_volume.sum()),
             "zero_volume_flat_rows": int((zero_volume & ~zero_volume_nonflat).sum()),
             "zero_volume_nonflat_rows": zero_volume_nonflat_count,
             "volume_semantics_warnings": volume_warnings,
             "volume_semantics_status": ("WARNING_ZERO_VOLUME_NONFLAT"
                                         if zero_volume_nonflat_count or volume_warnings else "PASS"),
             "first_utc": data.index.min().isoformat(),
             "last_utc": data.index.max().isoformat(), "months_present": months,
             "monthly_coverage": month_coverage,
             "gap_analysis": gap_report(data.index)}
    return data, stats


def audit(start: date | None = None, end: date | None = None,
          sides: tuple[str, ...] = ("bid", "ask")) -> dict:
    report = {"instrument": "XAUUSD", "source": "existing raw CSV files; no download",
              "check_utc": pd.Timestamp.now(tz=timezone.utc).isoformat(),
              "requested_months": month_keys(start, end) if start and end else None,
              "sides": {}}
    loaded = {}
    for side in sides:
        frame, stats = load_side(side, start, end)
        report["sides"][side] = stats
        if frame is not None:
            loaded[side] = frame

    missing_by_side = {}
    if start and end:
        expected = set(month_keys(start, end))
        for side in sides:
            present = set(report["sides"][side]["months_present"])
            missing_by_side[side] = sorted(expected - present)
    report["missing_months_by_side"] = missing_by_side

    if "bid" in loaded and "ask" in loaded:
        bid_idx, ask_idx = loaded["bid"].index, loaded["ask"].index
        bid_only = bid_idx.difference(ask_idx)
        ask_only = ask_idx.difference(bid_idx)
        quote_fields = ["open", "high", "low", "close"]
        joined = loaded["ask"][quote_fields].join(
            loaded["bid"][quote_fields], how="inner", lsuffix="_ask", rsuffix="_bid"
        )
        spreads = pd.DataFrame({
            field: joined[f"{field}_ask"] - joined[f"{field}_bid"]
            for field in quote_fields
        }, index=joined.index)
        negative_by_field = {field: int(spreads[field].lt(0).sum()) for field in quote_fields}
        negative_any_field = spreads.lt(0).any(axis=1)
        close_spread = spreads["close"]
        report["bid_ask_alignment"] = {
            "bid_rows": int(len(bid_idx)), "ask_rows": int(len(ask_idx)),
            "matched_timestamps": int(len(joined)),
            "bid_only_timestamps": int(len(bid_only)),
            "ask_only_timestamps": int(len(ask_only)),
            "timestamp_match_ratio": float(len(joined) / max(len(bid_idx.union(ask_idx)), 1)),
            "negative_spread_rows": int(negative_any_field.sum()),
            "negative_spread_rows_by_field": negative_by_field,
            "zero_spread_rows": int(close_spread.eq(0).sum()),
            "mean_close_spread": float(close_spread.mean()) if len(close_spread) else None,
        }
    return report


def certification_errors(report: dict, sides: tuple[str, ...], *, require_volume_integrity: bool = False) -> list[str]:
    problems = []
    for side in sides:
        stats = report["sides"].get(side) or {}
        if not stats.get("rows"):
            problems.append(f"{side}: no usable rows")
        if stats.get("errors"):
            problems.append(f"{side}: malformed files/rows or invalid OHLC")
        if stats.get("duplicates", 0):
            problems.append(f"{side}: duplicate timestamps")
        if stats.get("invalid_ohlc_rows", 0):
            problems.append(f"{side}: invalid OHLC geometry")
        if stats.get("invalid_volume_rows", 0):
            problems.append(f"{side}: invalid, non-finite or negative volume values")
        if require_volume_integrity and stats.get("zero_volume_nonflat_rows", 0):
            problems.append(f"{side}: zero-volume candles are not flat (volume-dependent mode)")
        gap = stats.get("gap_analysis") or {}
        # Every unclassified in-session gap blocks research certification.
        # The 10-minute threshold is diagnostic prioritization, not acceptance.
        unclassified_runs = gap.get("unexpected_runs", gap.get("unexpected_over_threshold", 0))
        if unclassified_runs:
            problems.append(
                f"{side}: unclassified in-session gaps remain "
                f"(runs={unclassified_runs}, missing_minutes={gap.get('unexpected_minutes', 'unknown')})"
            )
        if report.get("requested_months") and report["missing_months_by_side"].get(side):
            problems.append(f"{side}: requested months without any rows")
    alignment = report.get("bid_ask_alignment")
    if set(sides) == {"bid", "ask"}:
        if not alignment:
            problems.append("Bid/Ask alignment could not be calculated")
        else:
            if alignment["bid_only_timestamps"] or alignment["ask_only_timestamps"]:
                problems.append(
                    "Bid/Ask timestamps do not match exactly; unmatched rows remain unfilled "
                    f"(bid_only={alignment['bid_only_timestamps']}, "
                    f"ask_only={alignment['ask_only_timestamps']})"
                )
            if alignment["negative_spread_rows"]:
                problems.append("negative Bid/Ask spread detected in one or more OHLC fields")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", help="Requested UTC start date, inclusive")
    parser.add_argument("--end", help="Requested UTC end date, exclusive")
    parser.add_argument("--sides", nargs="+", choices=("bid", "ask"), default=["bid", "ask"])
    parser.add_argument("--strict", action="store_true", help="Exit 2 if audit has certification blockers")
    parser.add_argument("--volume-dependent", action="store_true", help="Treat zero-volume non-flat candles as blockers for volume-dependent research")
    args = parser.parse_args()
    if bool(args.start) != bool(args.end):
        parser.error("--start and --end must be supplied together")
    start = date.fromisoformat(args.start) if args.start else None
    end = date.fromisoformat(args.end) if args.end else None
    if start and start >= end:
        parser.error("--start must be earlier than --end")

    report = audit(start, end, tuple(args.sides))
    problems = certification_errors(report, tuple(args.sides), require_volume_integrity=args.volume_dependent)
    report["research_mode"] = "volume_dependent" if args.volume_dependent else "price_only"
    volume_warning_count = sum(
        int((report["sides"].get(side) or {}).get("zero_volume_nonflat_rows", 0))
        for side in args.sides
    )
    report["volume_semantics"] = {
        "status": "BLOCKED_FOR_VOLUME_DEPENDENT" if args.volume_dependent and volume_warning_count
                  else ("WARNING_ZERO_VOLUME_NONFLAT" if volume_warning_count else "PASS"),
        "zero_volume_nonflat_rows_total": volume_warning_count,
        "price_only_volume_treatment": "WARNING_ONLY" if volume_warning_count else "NO_VOLUME_WARNING",
        "volume_dependent_volume_treatment": "BLOCKING" if volume_warning_count else "NO_VOLUME_WARNING",
    }
    report["certification"] = ("BLOCKED" if problems else
                               ("PASS_WITH_VOLUME_WARNINGS" if volume_warning_count else "PASS"))
    report["certification_blockers"] = problems
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if (args.strict or args.volume_dependent) and problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

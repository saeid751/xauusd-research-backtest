#!/usr/bin/env python3
"""Audit raw XAUUSD M1 Bid/Ask files without downloading; --strict gates certification."""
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


def load_side(side: str, start: date | None = None, end: date | None = None) -> tuple[pd.DataFrame | None, dict]:
    paths = sorted(glob.glob(str(RAW / side / "*.csv")))
    if start is not None and end is not None:
        selected = []
        for raw_path in paths:
            name = Path(raw_path).name
            match = re.search(r"-(\d{4}-\d{2}-\d{2})-(\d{4}-\d{2}-\d{2})\.csv$", name)
            if not match:
                selected.append(raw_path)
                continue
            file_start = date.fromisoformat(match.group(1))
            file_end = date.fromisoformat(match.group(2))
            if file_end > start and file_start < end:
                selected.append(raw_path)
        paths = selected
    frames, files, errors = [], [], []
    for path in paths:
        entry = {"file": Path(path).name}
        try:
            entry["bytes"] = Path(path).stat().st_size
            entry["sha256"] = sha256_file(Path(path))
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
            for col in OHLC:
                df[col] = pd.to_numeric(df[col], errors="coerce")
            bad_ohlc = int(df[OHLC].isna().any(axis=1).sum())
            volume = pd.to_numeric(df["volume"], errors="coerce")
            bad_volume_mask = volume.isna() | ~np.isfinite(volume.to_numpy(dtype="float64"))
            bad_volume_mask |= volume.lt(0)
            zero_volume_nonflat_mask = volume.eq(0) & df[OHLC].nunique(axis=1).ne(1)
            bad_volume = int(bad_volume_mask.sum())
            zero_volume_nonflat = int(zero_volume_nonflat_mask.sum())
            df["volume"] = volume
            df["ts"] = ts
            df = df.dropna(subset=["ts"] + OHLC)
            entry.update({"status": "OK" if not (bad_ts or bad_ohlc or bad_volume or zero_volume_nonflat) else "INVALID_ROWS",
                          "rows": int(len(df)), "invalid_timestamps": bad_ts,
                          "invalid_ohlc_rows": bad_ohlc, "invalid_volume_rows": bad_volume,
                          "zero_volume_nonflat_rows": zero_volume_nonflat})
            if bad_ts or bad_ohlc or bad_volume or zero_volume_nonflat:
                errors.append({"file": entry["file"], "invalid_timestamps": bad_ts,
                               "invalid_ohlc_rows": bad_ohlc, "invalid_volume_rows": bad_volume,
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
                      "zero_volume_nonflat_rows": 0, "months_present": []}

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
                      "monthly_coverage": {}}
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
    if zero_volume_nonflat_count:
        errors.append({"zero_volume_nonflat_rows": zero_volume_nonflat_count})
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
        joined = loaded["ask"][["close"]].join(loaded["bid"][["close"]],
                                               how="inner", lsuffix="_ask", rsuffix="_bid")
        spread = joined["close_ask"] - joined["close_bid"]
        report["bid_ask_alignment"] = {
            "bid_rows": int(len(bid_idx)), "ask_rows": int(len(ask_idx)),
            "matched_timestamps": int(len(joined)),
            "bid_only_timestamps": int(len(bid_only)),
            "ask_only_timestamps": int(len(ask_only)),
            "timestamp_match_ratio": float(len(joined) / max(len(bid_idx.union(ask_idx)), 1)),
            "negative_spread_rows": int((spread < 0).sum()),
            "zero_spread_rows": int((spread == 0).sum()),
            "mean_close_spread": float(spread.mean()) if len(spread) else None,
        }
    return report


def certification_errors(report: dict, sides: tuple[str, ...]) -> list[str]:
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
        if stats.get("zero_volume_nonflat_rows", 0):
            problems.append(f"{side}: zero-volume candles are not flat")
        gap = stats.get("gap_analysis") or {}
        if gap.get("unexpected_over_threshold", 0):
            problems.append(f"{side}: unclassified in-session gaps exceed {gap.get('review_threshold_minutes', 10)} missing minutes")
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
                problems.append("negative Bid/Ask close spreads detected")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", help="Requested UTC start date, inclusive")
    parser.add_argument("--end", help="Requested UTC end date, exclusive")
    parser.add_argument("--sides", nargs="+", choices=("bid", "ask"), default=["bid", "ask"])
    parser.add_argument("--strict", action="store_true", help="Exit 2 if audit has certification blockers")
    args = parser.parse_args()
    if bool(args.start) != bool(args.end):
        parser.error("--start and --end must be supplied together")
    start = date.fromisoformat(args.start) if args.start else None
    end = date.fromisoformat(args.end) if args.end else None
    if start and start >= end:
        parser.error("--start must be earlier than --end")

    report = audit(start, end, tuple(args.sides))
    problems = certification_errors(report, tuple(args.sides))
    report["certification"] = "BLOCKED" if problems else "NO_BLOCKERS_FOUND"
    report["certification_blockers"] = problems
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if args.strict and problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

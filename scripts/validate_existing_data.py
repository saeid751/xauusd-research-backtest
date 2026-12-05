#!/usr/bin/env python3
"""Validate whatever raw XAUUSD M1 files already exist, without downloading anything.

Writes reports/data_quality/existing_data_audit.json and prints a summary.
"""
from __future__ import annotations

import glob
import json
import os
from datetime import timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "dukascopy"
OUT = ROOT / "reports" / "data_quality" / "existing_data_audit.json"
OHLC = ["open", "high", "low", "close"]


def load_side(side: str):
    files = sorted(glob.glob(str(RAW / side / "*.csv")))
    frames, file_stats = [], []
    for path in files:
        size = os.path.getsize(path)
        entry = {"file": os.path.basename(path), "bytes": size, "rows": 0}
        if size == 0:
            entry["status"] = "EMPTY_ZERO_BYTES"
            file_stats.append(entry)
            continue
        df = pd.read_csv(path)
        if df.empty:
            entry["status"] = "EMPTY_NO_ROWS"
            file_stats.append(entry)
            continue
        df["ts"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True, errors="coerce")
        entry.update({
            "status": "OK",
            "rows": int(len(df)),
            "first_utc": df["ts"].min().isoformat(),
            "last_utc": df["ts"].max().isoformat(),
        })
        file_stats.append(entry)
        frames.append(df)
    if not frames:
        return None, file_stats
    data = pd.concat(frames, ignore_index=True).sort_values("ts")
    dup = int(data.duplicated("ts").sum())
    data = data.drop_duplicates("ts", keep="last").set_index("ts").sort_index()
    for col in OHLC:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    stats = {
        "rows": int(len(data)),
        "duplicates_removed": dup,
        "first_utc": data.index.min().isoformat(),
        "last_utc": data.index.max().isoformat(),
        "nan_ohlc": int(data[OHLC].isna().sum().sum()),
        "non_positive_prices": int((data[OHLC] <= 0).any(axis=1).sum()),
        "high_below_ohlc_max": int((data["high"] < data[["open", "close", "low"]].max(axis=1)).sum()),
        "low_above_ohlc_min": int((data["low"] > data[["open", "close", "high"]].min(axis=1)).sum()),
        "high_below_low": int((data["high"] < data["low"]).sum()),
        "months_present": sorted({f"{t.year}-{t.month:02d}" for t in data.index}),
    }
    steps = data.index.to_series().diff().dt.total_seconds().dropna()
    stats["median_step_minutes"] = float(steps.median() / 60) if len(steps) else None
    stats["gaps_over_10min"] = int((steps > 600).sum())
    stats["max_gap_hours"] = float(steps.max() / 3600) if len(steps) else None
    return data, {"files": file_stats, **stats}


def main() -> None:
    report = {"instrument": "XAUUSD", "source": "data/raw/dukascopy (existing files, no download)",
              "check_utc": pd.Timestamp.now(tz=timezone.utc).isoformat(), "sides": {}}
    loaded = {}
    for side in ("bid", "ask"):
        data, stats = load_side(side)
        report["sides"][side] = stats
        if data is not None:
            loaded[side] = data
    if "bid" in loaded and "ask" in loaded:
        joined = loaded["ask"][["close"]].join(loaded["bid"][["close"]], how="inner",
                                               lsuffix="_ask", rsuffix="_bid")
        spread = joined["close_ask"] - joined["close_bid"]
        report["bid_ask_overlap"] = {
            "rows": int(len(joined)),
            "mean_close_spread": float(spread.mean()) if len(joined) else None,
            "median_close_spread": float(spread.median()) if len(joined) else None,
            "negative_spread_rows": int((spread < 0).sum()),
            "zero_spread_rows": int((spread == 0).sum()),
        }
    # Continuity between blocks: identify missing months between first and last month present
    present = set()
    for stats in report["sides"].values():
        if isinstance(stats, dict):
            present.update(stats.get("months_present") or [])
    report["contiguous_months"] = sorted(present)
    report["missing_calendar_months"] = _missing_months(sorted(present))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "sides"}, ensure_ascii=False, indent=2))
    for side, stats in report["sides"].items():
        if isinstance(stats, dict) and "files" in stats:
            print(side, {k: v for k, v in stats.items() if k != "files"})
    print("audit ->", OUT.relative_to(ROOT))


def _missing_months(present: list[str]) -> list[str]:
    if not present:
        return []
    years = sorted({int(m[:4]) for m in present})
    have = set(present)
    missing = []
    for y in range(years[0], years[-1] + 1):
        for mm in range(1, 13):
            key = f"{y}-{mm:02d}"
            if key not in have:
                missing.append(key)
    return missing


if __name__ == "__main__":
    main()

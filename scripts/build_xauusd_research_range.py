#!/usr/bin/env python3
"""Build a unified XAUUSD research range from multiple data sources.

Merges several time ranges (for example the 10-year archive and the 21-month
window) into one set of unique timestamps. Timestamps are never counted twice.
Price conflicts on a shared timestamp are REPORTED, not silently resolved.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

OHLC = ["open", "high", "low", "close"]


def normalize_side_frame(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    if not isinstance(frame, pd.DataFrame):
        raise ValueError(f"{name}: expected a DataFrame")
    df = frame.copy()
    if "timestamp" in df.columns:
        ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
        if ts.isna().any():
            raise ValueError(f"{name}: invalid timestamp")
        df = df.set_index(ts)
        df.index.name = "timestamp"
    if not isinstance(df.index, pd.DatetimeIndex):
        try:
            df.index = pd.to_datetime(df.index, utc=True, errors="coerce")
        except Exception:
            raise ValueError(f"{name}: index is not a DatetimeIndex")
    if df.index.isna().any():
        raise ValueError(f"{name}: invalid index timestamp")
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    else:
        df.index = df.index.tz_convert("UTC")
    df = df.sort_index()
    if not df.index.is_monotonic_increasing:
        raise ValueError(f"{name}: timestamps not ordered")
    return df


def _side_value(row: pd.Series) -> tuple:
    return tuple(float(row[c]) for c in OHLC if c in row.index)


def build_research_range(sources: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Merge multiple sources into one unique timestamp set.

    sources: list of dicts with keys:
      - name: str
      - bid: pd.DataFrame (timestamp index, OHLC)
      - ask: pd.DataFrame (timestamp index, OHLC)
    Returns a dict with merged frames, counts, duplicates, conflicts.
    """
    if not sources:
        raise ValueError("at least one source is required")

    # Collect per-source info
    source_info = []
    for src in sources:
        name = src.get("name", "unnamed")
        bid = normalize_side_frame(src["bid"], f"{name}.bid")
        ask = normalize_side_frame(src["ask"], f"{name}.ask")
        if bid.index.has_duplicates:
            raise ValueError(f"{name}: duplicate timestamps in bid")
        if ask.index.has_duplicates:
            raise ValueError(f"{name}: duplicate timestamps in ask")
        source_info.append({"name": name, "bid": bid, "ask": ask,
                            "bid_rows": len(bid), "ask_rows": len(ask),
                            "first_utc": str(bid.index[0]) if len(bid) else None,
                            "last_utc": str(bid.index[-1]) if len(bid) else None})

    # Detect timestamps shared across sources
    all_bid_ts = [s["bid"].index for s in source_info]
    all_ask_ts = [s["ask"].index for s in source_info]

    # Build union of bid timestamps and union of ask timestamps
    bid_union = sorted(set().union(*[set(s["bid"].index) for s in source_info]))
    ask_union = sorted(set().union(*[set(s["ask"].index) for s in source_info]))

    # Conflicts: same timestamp in >=2 sources with differing close (or OHLC)
    conflicts = []
    for side in ("bid", "ask"):
        key = side
        frames = [s[side] for s in source_info]
        names = [s["name"] for s in source_info]
        # for each timestamp present in >=2 frames, compare
        ts_sets = [set(f.index) for f in frames]
        shared = set()
        for i in range(len(frames)):
            for j in range(i + 1, len(frames)):
                shared |= ts_sets[i] & ts_sets[j]
        for ts in sorted(shared):
            vals = []
            for idx, f in enumerate(frames):
                if ts in f.index:
                    vals.append((names[idx], _side_value(f.loc[ts])))
            # compare all pairs
            for i in range(len(vals)):
                for j in range(i + 1, len(vals)):
                    if vals[i][1] != vals[j][1]:
                        conflicts.append({
                            "side": side,
                            "timestamp": str(ts),
                            "source_a": vals[i][0],
                            "source_b": vals[j][0],
                            "value_a": list(vals[i][1]),
                            "value_b": list(vals[j][1]),
                        })

    # Duplicate count = total rows - unique rows (per side)
    bid_total = sum(s["bid_rows"] for s in source_info)
    ask_total = sum(s["ask_rows"] for s in source_info)
    bid_duplicates_removed = bid_total - len(bid_union)
    ask_duplicates_removed = ask_total - len(ask_union)

    # Build merged frames: include each unique timestamp once.
    # If a timestamp has a conflict, exclude it from merged data (no arbitrary pick).
    conflicted_ts = {c["timestamp"] for c in conflicts}
    # merged bid: take first occurrence among sources for non-conflicting timestamps
    merged_bid_rows = {}
    merged_ask_rows = {}
    for ts in bid_union:
        if str(ts) in conflicted_ts and any(c["side"] == "bid" and c["timestamp"] == str(ts) for c in conflicts):
            continue
        # find first source containing ts
        for s in source_info:
            if ts in s["bid"].index:
                merged_bid_rows[ts] = s["bid"].loc[ts]
                break
    for ts in ask_union:
        if str(ts) in conflicted_ts and any(c["side"] == "ask" and c["timestamp"] == str(ts) for c in conflicts):
            continue
        for s in source_info:
            if ts in s["ask"].index:
                merged_ask_rows[ts] = s["ask"].loc[ts]
                break

    if merged_bid_rows:
        merged_bid = pd.DataFrame.from_dict(merged_bid_rows, orient="index")
        merged_bid.index = pd.DatetimeIndex(list(merged_bid_rows.keys()))
        merged_bid = merged_bid.sort_index()
    else:
        merged_bid = pd.DataFrame()
    if merged_ask_rows:
        merged_ask = pd.DataFrame.from_dict(merged_ask_rows, orient="index")
        merged_ask.index = pd.DatetimeIndex(list(merged_ask_rows.keys()))
        merged_ask = merged_ask.sort_index()
    else:
        merged_ask = pd.DataFrame()

    # Common timestamps between merged bid and ask
    common = sorted(set(merged_bid.index) & set(merged_ask.index))

    result = {
        "sources": source_info,
        "merged_bid": merged_bid,
        "merged_ask": merged_ask,
        "bid_unique_timestamps": len(merged_bid),
        "ask_unique_timestamps": len(merged_ask),
        "common_timestamps": len(common),
        "bid_duplicates_removed": bid_duplicates_removed,
        "ask_duplicates_removed": ask_duplicates_removed,
        "conflicts": conflicts,
        "conflict_count": len(conflicts),
        "first_utc": str(merged_bid.index[0]) if len(merged_bid) else None,
        "last_utc": str(merged_bid.index[-1]) if len(merged_bid) else None,
        "overlap_note": "21-month window inside 10-year range is counted once (union of timestamps).",
    }
    return result


def _load_csv(path: Path) -> pd.DataFrame:
    import pandas as pd
    df = pd.read_csv(path)
    if "timestamp" in df.columns:
        ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
        if ts.isna().any():
            # try ms
            ts = pd.to_datetime(df["timestamp"], unit="ms", utc=True, errors="coerce")
        df = df.set_index(ts)
    return df


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", action="append", default=[], help="name=path (path to dir with bid/ask csv or single csv?)")
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()

    # Minimal CLI: sources are directories containing bid/*.csv and ask/*.csv
    sources = []
    for spec in args.source:
        if "=" in spec:
            name, path = spec.split("=", 1)
        else:
            name = Path(spec).name
            path = spec
        p = Path(path)
        if p.is_dir():
            bid_files = sorted((p / "bid").glob("*.csv")) if (p / "bid").exists() else sorted(p.glob("*bid*.csv"))
            ask_files = sorted((p / "ask").glob("*.csv")) if (p / "ask").exists() else sorted(p.glob("*ask*.csv"))
            bid = pd.concat([_load_csv(f) for f in bid_files]) if bid_files else pd.DataFrame()
            ask = pd.concat([_load_csv(f) for f in ask_files]) if ask_files else pd.DataFrame()
        else:
            raise SystemExit(f"source path must be a directory: {p}")
        sources.append({"name": name, "bid": bid, "ask": ask})

    if not sources:
        raise SystemExit("provide at least one --source name=path")

    result = build_research_range(sources)
    # Make serializable: drop DataFrames from JSON output (save separately)
    out = {
        "sources": result["sources"],
        "bid_unique_timestamps": result["bid_unique_timestamps"],
        "ask_unique_timestamps": result["ask_unique_timestamps"],
        "common_timestamps": result["common_timestamps"],
        "bid_duplicates_removed": result["bid_duplicates_removed"],
        "ask_duplicates_removed": result["ask_duplicates_removed"],
        "conflicts": result["conflicts"],
        "conflict_count": result["conflict_count"],
        "first_utc": result["first_utc"],
        "last_utc": result["last_utc"],
        "overlap_note": result["overlap_note"],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps({"status": "COMPLETED", "output": str(args.output),
                      "unique_bid": result["bid_unique_timestamps"],
                      "conflicts": result["conflict_count"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

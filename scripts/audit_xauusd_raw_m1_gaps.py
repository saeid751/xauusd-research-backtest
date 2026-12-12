#!/usr/bin/env python3
"""Read-only audit of expected-open M1 gaps in the immutable XAUUSD BID/ASK archive."""
from __future__ import annotations

import argparse
import json
import hashlib
from pathlib import Path

import pandas as pd

from scripts.build_xauusd_timeframes_flat import (
    audit_expected_open_m1_gaps, month_starts, read_month, source_inventory,
)
from market_sessions import session_open_minute_series


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def audit(source_dir: Path, start_month: str, end_month_exclusive: str) -> dict:
    source_dir = source_dir.resolve()
    months = month_starts(start_month, end_month_exclusive)
    inventory, _expected_months, extras = source_inventory(source_dir, months)
    report = {
        "instrument": "XAUUSD",
        "source_dir": str(source_dir),
        "start_month_inclusive": start_month,
        "end_month_exclusive": end_month_exclusive,
        "months_expected": len(months),
        "extra_source_months_ignored": extras,
        "missing_source_files": [],
        "months": [],
        "totals_by_side": {"BID": 0, "ASK": 0},
        "bid_ask_unmatched_timestamps": 0,
        "policy": "Read-only. No candle is synthesized, forward-filled, overwritten, or downloaded.",
    }
    for month_start in months:
        month = month_start.strftime("%Y-%m")
        month_end = month_start + pd.offsets.MonthBegin(1)
        expected = session_open_minute_series(month_start, month_end)
        record = {"month": month, "sides": {}}
        indexes = {}
        for side in ("BID", "ASK"):
            path = inventory.get((month, side))
            if path is None:
                name = f"XAUUSD_{month}_M1_{side}.csv"
                report["missing_source_files"].append(name)
                record["sides"][side] = {"status": "MISSING", "file": name}
                continue
            frame = read_month(path, month_start)
            indexes[side] = frame.index
            gap = audit_expected_open_m1_gaps(expected, frame.index)
            report["totals_by_side"][side] += gap["missing_expected_open_m1_minutes"]
            record["sides"][side] = {
                "status": "PASS_STRUCTURE_WITH_GAP_AUDIT",
                "file": path.name,
                "rows": int(len(frame)),
                "first_timestamp_utc": frame.index.min().isoformat(),
                "last_timestamp_utc": frame.index.max().isoformat(),
                "sha256": sha256_file(path),
                "gap_audit": gap,
            }
        if "BID" in indexes and "ASK" in indexes:
            bid_only = indexes["BID"].difference(indexes["ASK"])
            ask_only = indexes["ASK"].difference(indexes["BID"])
            unmatched = int(len(bid_only) + len(ask_only))
            report["bid_ask_unmatched_timestamps"] += unmatched
            record["bid_ask_timestamp_parity"] = {
                "match": unmatched == 0,
                "bid_only_count": int(len(bid_only)),
                "ask_only_count": int(len(ask_only)),
                "bid_only_examples": [x.isoformat() for x in bid_only[:20]],
                "ask_only_examples": [x.isoformat() for x in ask_only[:20]],
            }
        else:
            record["bid_ask_timestamp_parity"] = {"match": False, "reason": "one side missing"}
        report["months"].append(record)
    total_gaps = sum(report["totals_by_side"].values())
    report["unclassified_expected_open_m1_gap_minutes_total"] = total_gaps
    report["archive_source_audit_status"] = (
        "PASS" if not report["missing_source_files"] and total_gaps == 0
        and report["bid_ask_unmatched_timestamps"] == 0 else "BLOCKED"
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--start-month", default="2003-05")
    parser.add_argument("--end-month-exclusive", default="2026-12")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.source_dir, args.start_month, args.end_month_exclusive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["archive_source_audit_status"],
        "months": result["months_expected"],
        "missing_source_files": len(result["missing_source_files"]),
        "missing_expected_open_m1_minutes_by_side": result["totals_by_side"],
        "missing_expected_open_m1_minutes_total": result["unclassified_expected_open_m1_gap_minutes_total"],
        "bid_ask_unmatched_timestamps": result["bid_ask_unmatched_timestamps"],
        "report": str(args.output),
    }, ensure_ascii=False, indent=2))
    return 0 if result["archive_source_audit_status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())

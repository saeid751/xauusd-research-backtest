#!/usr/bin/env python3
"""Rebuild every W1 parquet partition from the full corrected M1 archive.

A month-limited rebuild can only see its own month, so a week that starts in
the previous month is incomplete, and writing it would replace that month's
file with a partial week. This script stitches all 284 months in one pass and
writes each weekly partition from the complete weekly series.

The M1 archive is read only. The manifest gets fresh W1 rows.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from build_xauusd_full_timeframes import (  # noqa: E402
    CORRECTED_M1, OUT, REPORT_DIR, bars_from, expected_for_bars,
    expected_session_for, finalise, read_month, sha256_file, write_atomic,
)

MANIFEST = REPORT_DIR / "xauusd_timeframe_build_manifest_corrected.json"


def main() -> int:
    months = sorted(p.stem.replace("XAUUSD_", "").replace("_M1_BID", "")
                    for p in CORRECTED_M1.glob("XAUUSD_*_M1_BID.csv"))
    parts = {"BID": [], "ASK": []}
    partial = {}
    for month in months:
        start = pd.Timestamp(month + "-01", tz="UTC")
        end = start + pd.offsets.MonthBegin(1)
        expected = expected_session_for(start, end)
        expected_index = expected.index[expected.to_numpy()]
        for side in ("BID", "ASK"):
            frame = read_month(CORRECTED_M1 / f"XAUUSD_{month}_M1_{side}.csv", month)
            flat = ((frame["open"] == frame["high"]) & (frame["high"] == frame["low"])
                    & (frame["low"] == frame["close"]))
            frame["zero_vol_nonflat"] = frame["volume"].eq(0) & ~flat
            head_missing = int((expected_index < frame.index[0]).sum())
            tail_missing = int((expected_index > frame.index[-1]).sum())
            partial_month = bool(head_missing > 1440 or tail_missing > 1440)
            session_mask = expected.reindex(frame.index).fillna(False).astype(bool)
            session_rows = frame["close"].where(session_mask, float("nan"))
            weekly = bars_from(frame, "W-MON")
            weekly = finalise(
                weekly,
                expected_for_bars(expected, "W-MON"),
                session_rows.resample("W-MON", label="left", closed="left", origin="epoch").count(),
                partial_month,
            )
            parts[side].append(weekly)
            partial[(month, side)] = partial_month
        if month.endswith("-12") or month.endswith("-06"):
            print(f"weekly parts for {month}", flush=True)

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest["outputs"] = [o for o in manifest["outputs"] if o["timeframe"] != "W1"]
    new_rows = []
    for side in ("BID", "ASK"):
        joined = pd.concat(parts[side]).sort_index()
        joined = joined.groupby(level=0).agg({
            "open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum",
            "source_m1_count": "sum", "expected_m1_count": "sum",
            "source_session_m1_count": "sum", "zero_volume_nonflat_count": "sum",
        })
        joined["in_session"] = joined["expected_m1_count"] > 0
        joined["is_complete"] = (joined["in_session"]
                                 & (joined["source_session_m1_count"] == joined["expected_m1_count"]))
        joined["is_partial_month"] = False
        joined["has_volume_artifact"] = joined["zero_volume_nonflat_count"] > 0
        for label, group in joined.groupby(joined.index.strftime("%Y-%m")):
            path = OUT / f"XAUUSD_{label}_W1_{side}.parquet"
            write_atomic(group, path)
            new_rows.append({
                "file": path.name, "month": label, "side": side, "timeframe": "W1",
                "rows": int(len(group)), "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
                "complete_bars": int(group["is_complete"].sum()),
                "incomplete_bars": int((group["in_session"] & ~group["is_complete"]).sum()),
                "out_of_session_bars": int((~group["in_session"]).sum()),
                "partial_month": False,
                "source_m1_count": int(group["source_m1_count"].sum()),
                "expected_m1_count": int(group["expected_m1_count"].sum()),
            })
    manifest["outputs"] += new_rows
    manifest["outputs"].sort(key=lambda o: (o["month"], o["timeframe"], o["side"]))
    total_complete = sum(int(o["complete_bars"]) for o in manifest["outputs"])
    total_incomplete = sum(int(o["incomplete_bars"]) for o in manifest["outputs"])
    total_out = sum(int(o["out_of_session_bars"]) for o in manifest["outputs"])
    manifest["total_output_bars"] = total_complete + total_incomplete + total_out
    manifest["total_complete_bars"] = total_complete
    manifest["total_incomplete_session_bars"] = total_incomplete
    manifest["total_out_of_session_bars"] = total_out
    manifest["partial_months"] = sorted({o["month"] for o in manifest["outputs"] if o["partial_month"]})
    manifest["status"] = "FAIL" if manifest["errors"] else (
        "PASS_WITH_INCOMPLETE_BARS" if total_incomplete else "PASS")
    manifest["w1_rebuild"] = {
        "rebuilt_at_utc": datetime.now(timezone.utc).isoformat(),
        "reason": "month-limited rebuilds wrote boundary weeks into the previous month's file",
        "files": len(new_rows),
        "bars": sum(r["rows"] for r in new_rows),
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"w1_files": len(new_rows), "w1_bars": sum(r["rows"] for r in new_rows),
                      "status": manifest["status"], "errors": len(manifest["errors"])},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

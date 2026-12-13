#!/usr/bin/env python3
"""Build the PASS/PARTIAL/FAIL tables per month and per timeframe.

Sources
-------
* `xauusd_m1_full_audit.json` — per-month M1 audit of the corrected archive.
* `xauusd_timeframe_build_manifest_corrected.json` — per-file bar counts.
* `xauusd_timeframe_validation.json` — independent re-derivation verdict.
* `xauusd_gap_classification.json` — gap classes with provider evidence.

Output: `xauusd_status_tables.json` and `.md`.
"""
from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports" / "full_audit"
AUDIT = REPORTS / "xauusd_m1_full_audit.json"
BUILD = REPORTS / "xauusd_timeframe_build_manifest_corrected.json"
VALID = REPORTS / "xauusd_timeframe_validation.json"
GAPS = REPORTS / "xauusd_gap_classification.json"
OUT_JSON = REPORTS / "xauusd_status_tables.json"
OUT_MD = REPORTS / "xauusd_status_tables.md"
TFS = ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"]


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    build = json.loads(BUILD.read_text(encoding="utf-8"))
    valid = json.loads(VALID.read_text(encoding="utf-8"))
    gaps = json.loads(GAPS.read_text(encoding="utf-8")) if GAPS.exists() else {}

    months = sorted(audit["sides"]["BID"]["months"])
    per_month = {}
    for month in months:
        row = {"month": month, "timeframes": {}}
        for side in ("BID", "ASK"):
            rec = audit["sides"][side]["months"][month]
            row[side] = {
                "rows": rec["rows"],
                "missing_expected_minutes": rec.get("missing_expected_minutes", 0),
                "duplicate_ts": rec.get("duplicate_ts", 0),
                "ohlc_violations": rec.get("ohlc_violations", 0),
            }
        for tf in TFS:
            files = [o for o in build["outputs"] if o["month"] == month and o["timeframe"] == tf]
            if not files:
                row["timeframes"][tf] = "MISSING"
                continue
            incomplete = sum(o["incomplete_bars"] for o in files)
            partial = any(o["partial_month"] for o in files)
            if partial:
                label = "PARTIAL"
            elif incomplete:
                label = "PASS_WITH_INCOMPLETE_BARS"
            else:
                label = "PASS"
            row["timeframes"][tf] = label
        bad = (row["BID"]["duplicate_ts"] or row["ASK"]["duplicate_ts"]
               or row["BID"]["ohlc_violations"] or row["ASK"]["ohlc_violations"])
        row["m1"] = "FAIL" if bad else ("PARTIAL" if month == "2026-12" else "PASS")
        per_month[month] = row

    gap_summary = gaps.get("summary", {})
    totals = defaultdict(int)
    for side in ("BID", "ASK"):
        for rec in gaps.get("gaps", {}).get(side, []):
            totals[rec["class"]] += 1

    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "validation_overall": valid["verdict"]["overall"],
        "validation_issues": len(valid["issues"]),
        "months": per_month,
        "gap_classes": dict(sorted(totals.items())),
        "gap_summary": gap_summary,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# XAUUSD PASS / PARTIAL / FAIL tables",
        "",
        f"- Generated (UTC): {payload['generated_utc']}",
        f"- Independent validator: **{valid['verdict']['overall']}**, issues: {len(valid['issues'])}",
        "",
        "## Gap classes (both sides)",
        "",
        "| Class | Runs |",
        "|---|---:|",
    ]
    for name, count in payload["gap_classes"].items():
        lines.append(f"| {name} | {count} |")
    lines += [
        "",
        "## Per month",
        "",
        "| Month | M1 BID | M1 ASK | M5 | M15 | H1 | H4 | D1 | W1 | MN1 |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for month in months:
        row = per_month[month]
        cells = " | ".join(row["timeframes"].get(tf, "MISSING") for tf in TFS)
        lines.append(f"| {month} | {row['m1']} | {row['m1']} | {cells} |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_JSON}\nWROTE {OUT_MD}")
    print("gap classes:", payload["gap_classes"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

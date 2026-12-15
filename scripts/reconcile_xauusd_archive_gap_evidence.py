#!/usr/bin/env python3
"""Reconcile legacy XAUUSD gap records against saved exact-hour evidence.

The original inventory remains unchanged. This creates a conservative,
evidence-aware replacement: calendar closures, exact source-hour no-tick gaps,
and gaps that remain unverified because the old R3 era extrapolation was not
an exact check of the relevant hour.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "storage" / "xauusd" / "verified_archive" / "2026-12-15"
UNRESOLVED = ARCHIVE / "reports" / "gaps_unresolved.json"
CLASSIFICATION = ROOT / "reports" / "full_audit" / "xauusd_gap_classification.json"
MANIFEST_PATH = ARCHIVE / "MANIFEST.json"
README_PATH = ARCHIVE / "README.md"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_ts(value: str) -> str:
    import pandas as pd
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    else:
        ts = ts.tz_convert("UTC")
    return ts.isoformat()


def add_report_entry(manifest: dict, rel: str, path: Path, period: str) -> bool:
    entries = {item["path"]: item for item in manifest["files"]}
    entry = {
        "path": rel,
        "source_file": rel,
        "size_bytes": path.stat().st_size,
        "sha256": sha256(path),
        "kind": "audit_artifact",
        "timeframe": "n/a",
        "side": "n/a",
        "period": period,
        "status": "present",
        "notes": ["evidence-aware reconciliation; original audit artifact retained unchanged"],
    }
    if rel in entries:
        entries[rel].update(entry)
        return False
    manifest["files"].append(entry)
    return True


def main() -> int:
    import pandas as pd

    unresolved = json.loads(UNRESOLVED.read_text(encoding="utf-8"))
    classification = json.loads(CLASSIFICATION.read_text(encoding="utf-8"))
    class_map = {}
    for side in ("BID", "ASK"):
        for gap in classification["gaps"][side]:
            key = (side, norm_ts(gap["from"]), norm_ts(gap["to"]))
            class_map[key] = gap

    records = []
    for item in unresolved:
        side = item["side"]
        start = norm_ts(item["after_ts"])
        end = norm_ts(item["before_ts"])
        evidence = class_map.get((side, start, end))
        if evidence is None:
            raise ValueError(f"no saved evidence record for {side} {start} -> {end}")
        rule = evidence.get("rule")
        klass = evidence.get("class")
        if rule == "R1" and klass == "closure_confirmed_calendar":
            category = "calendar_closed"
        elif rule == "R2" and klass == "no_data_at_source":
            category = "source_checked_no_ticks"
        elif rule == "R3":
            category = "unverified_exact_hour"
        else:
            category = "requires_manual_review"
        records.append({
            **item,
            "from": start,
            "to": end,
            "evidence_class": klass,
            "evidence_rule": rule,
            "evidence_category": category,
            "expected_open_minutes": int(evidence.get("expected_open_minutes", 0)),
            "minutes_with_ticks_reported": int(evidence.get("minutes_with_ticks", 0)),
            "minutes_without_ticks_reported": int(evidence.get("minutes_without_ticks", 0)),
            "evidence": evidence.get("evidence"),
            "unreachable_hours": evidence.get("unreachable_hours", []),
        })

    if len(records) != 118:
        raise ValueError(f"expected 118 original BID/ASK records, found {len(records)}")
    unique = {}
    for item in records:
        key = (item["from"], item["to"])
        unique.setdefault(key, []).append(item)
    if len(unique) != 59:
        raise ValueError(f"expected 59 unique time windows, found {len(unique)}")
    for key, pair in unique.items():
        if {x["side"] for x in pair} != {"BID", "ASK"} or len(pair) != 2:
            raise ValueError(f"BID/ASK parity failure for {key}")

    by_category = {}
    for category in ("calendar_closed", "source_checked_no_ticks",
                     "unverified_exact_hour", "requires_manual_review"):
        rows = [x for x in records if x["evidence_category"] == category]
        windows = {(x["from"], x["to"]) for x in rows}
        by_category[category] = {
            "windows": len(windows),
            "side_records": len(rows),
            "raw_missing_minutes_both_sides": sum(int(x["missing_minutes"]) for x in rows),
            "expected_open_minutes_per_side": sum(
                int(x["expected_open_minutes"]) for x in rows if x["side"] == "BID"
            ),
            "reported_minutes_without_ticks_per_side": sum(
                int(x["minutes_without_ticks_reported"]) for x in rows if x["side"] == "BID"
            ),
        }

    if by_category["calendar_closed"]["windows"] != 6:
        raise ValueError("saved R1 evidence no longer matches the expected 6 closure windows")
    if by_category["source_checked_no_ticks"]["windows"] != 9:
        raise ValueError("saved R2 evidence no longer matches the expected 9 exact-hour no-tick windows")
    if by_category["unverified_exact_hour"]["windows"] != 44:
        raise ValueError("saved R3 evidence no longer matches the expected 44 unverified windows")
    if by_category["requires_manual_review"]["windows"] != 0:
        raise ValueError("some gaps have an unrecognized evidence category")

    r2 = by_category["source_checked_no_ticks"]
    r3 = by_category["unverified_exact_hour"]
    if r2["expected_open_minutes_per_side"] != 472:
        raise ValueError(f"unexpected R2 expected-open minute total: {r2['expected_open_minutes_per_side']}")
    if r3["expected_open_minutes_per_side"] != 59:
        raise ValueError(f"unexpected R3 expected-open minute total: {r3['expected_open_minutes_per_side']}")
    undercount = r2["expected_open_minutes_per_side"] - r2["reported_minutes_without_ticks_per_side"]

    closed_records = [x for x in records if x["evidence_category"] == "calendar_closed"]
    no_tick_records = [x for x in records if x["evidence_category"] == "source_checked_no_ticks"]
    unresolved_records = [x for x in records if x["evidence_category"] == "unverified_exact_hour"]
    months = sorted({x["month"] for x in unresolved_records})

    report = {
        "report_type": "XAUUSD archive gap evidence reconciliation",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_files": {
            "legacy_unresolved_inventory": {
                "path": UNRESOLVED.relative_to(ROOT).as_posix(),
                "sha256": sha256(UNRESOLVED),
            },
            "saved_provider_classification": {
                "path": CLASSIFICATION.relative_to(ROOT).as_posix(),
                "sha256": sha256(CLASSIFICATION),
            },
        },
        "original_inventory": {"side_records": len(records), "unique_windows": len(unique)},
        "categories": by_category,
        "corrected_r2_empty_hour_count": {
            "expected_open_minutes_without_ticks_per_side": r2["expected_open_minutes_per_side"],
            "legacy_reported_without_ticks_per_side": r2["reported_minutes_without_ticks_per_side"],
            "underreported_minutes_per_side_due_to_skipped_empty_hour_frames": undercount,
            "explanation": "The old classifier skipped cached empty hourly BI5 files instead of counting every expected-open minute in them as no-tick evidence.",
        },
        "unresolved_after_reconciliation": {
            "side_records": len(unresolved_records),
            "unique_windows": len({(x["from"], x["to"]) for x in unresolved_records}),
            "expected_open_missing_minutes_both_sides": sum(
                int(x["expected_open_minutes"]) for x in unresolved_records
            ),
            "months": months,
            "reason": "The previous R3 rule generalized from sampled 2003-2009 hours; the exact hour for each of these 44 windows was not checked.",
        },
        "policy": {
            "raw_m1_is_unchanged": True,
            "no_synthetic_candles": True,
            "calendar_closures_removed_from_unresolved": True,
            "source_checked_no_tick_minutes_remain_gaps": True,
            "unverified_exact_hours_remain_unresolved": True,
        },
        "examples": {
            "2003-08-04": {
                "expected_open_minutes": 406,
                "old_reported_minutes_without_ticks": 46,
                "diagnostic_undercount": 360,
            },
            "2024-10-09": {
                "expected_open_minutes": 54,
                "evidence": "Exact source hour was present in the saved cache and no ticks were found in the missing minutes.",
            },
        },
    }

    outputs = {
        "reports/gap_evidence_reconciliation_2026-12-16.json": report,
        "reports/gaps_unresolved_reconciled_2026-12-16.json": {
            "report_type": "XAUUSD unresolved exact-hour gaps",
            "generated_utc": report["generated_utc"],
            "summary": report["unresolved_after_reconciliation"],
            "gaps": unresolved_records,
        },
        "reports/gaps_no_data_at_source_2026-12-16.json": {
            "report_type": "XAUUSD exact-hour source-checked gaps with no ticks",
            "generated_utc": report["generated_utc"],
            "summary": by_category["source_checked_no_ticks"],
            "gaps": no_tick_records,
        },
        "reports/gaps_calendar_closed_2026-12-16.json": {
            "report_type": "XAUUSD calendar-confirmed closures",
            "generated_utc": report["generated_utc"],
            "summary": by_category["calendar_closed"],
            "gaps": closed_records,
        },
    }

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    new_paths = []
    for rel, payload in outputs.items():
        path = ARCHIVE / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if add_report_entry(manifest, rel, path, "gap_reconciliation_2026-12-16"):
            new_paths.append(rel)

    qa = manifest["qa"]
    qa["gaps_unresolved_no_evidence"] = len(unresolved_records)
    qa["missing_minutes_unresolved"] = sum(int(x["missing_minutes"]) for x in unresolved_records)
    qa["months_with_unresolved_gaps"] = months
    qa["gap_evidence_reconciliation"] = {
        "report": "reports/gap_evidence_reconciliation_2026-12-16.json",
        "original_side_records": len(records),
        "original_unique_windows": len(unique),
        "calendar_closed_side_records": len(closed_records),
        "source_checked_no_tick_side_records": len(no_tick_records),
        "unverified_side_records": len(unresolved_records),
        "unverified_expected_open_missing_minutes_both_sides": qa["missing_minutes_unresolved"],
        "note": "The archive remains temporally incomplete; this is evidence classification, not candle recovery.",
    }

    verification = manifest["verification"]
    verification["placed_payload_files"] += len(new_paths)
    verification["report_files"] += len(new_paths)
    verification["files_not_covered_by_audit_run"] = sorted(
        set(verification.get("files_not_covered_by_audit_run", [])) | set(new_paths)
    )
    manifest["files"].sort(key=lambda x: x["path"])
    manifest["last_updated_utc"] = report["generated_utc"]
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    readme = README_PATH.read_text(encoding="utf-8")
    pattern = r"- Gaps found: 3062\n[\s\S]*?- The 2003-08-04 stop"
    replacement = (
        "- Gaps found: 3062\n"
        "- The original unresolved inventory contains 118 BID/ASK records across 59 unique time windows.\n"
        "- Evidence-aware reconciliation (2026-12-16):\n"
        "  - 6 windows (12 side records) are calendar-confirmed closures.\n"
        "  - 9 windows (18 side records) have exact source-hour checks and no ticks; they remain missing data, not synthetic candles.\n"
        "  - 44 windows (88 side records; 59 expected-open minutes per side) remain unverified because the previous R3 rule extrapolated from sampled hours rather than checking each exact hour.\n"
        "- The old R2 diagnostic undercounted no-tick minutes by 360 per side because it skipped cached empty hourly files; the corrected classifier counts every expected-open minute in an empty cached hour.\n"
        "- The backtest engine now resets M15 indicator history across expected-open gaps, preserves continuity across scheduled closures, and exits at the first observed quote after an expected-open data gap. Gap-exposed trades remain excluded from selection metrics.\n"
        "- See reports/gap_evidence_reconciliation_2026-12-16.json and the reconciled gap lists.\n"
        "- The 2003-08-04 stop"
    )
    updated, count = re.subn(pattern, replacement, readme, count=1)
    if count != 1:
        raise ValueError("README gap section anchor not found; refusing partial documentation update")
    README_PATH.write_text(updated, encoding="utf-8")

    print(json.dumps({
        "status": "PASS",
        "original_records": len(records),
        "unique_windows": len(unique),
        "calendar_closed_records": len(closed_records),
        "source_checked_no_tick_records": len(no_tick_records),
        "unverified_records": len(unresolved_records),
        "unverified_minutes_both_sides": qa["missing_minutes_unresolved"],
        "r2_underreported_minutes_per_side": undercount,
        "new_reports": new_paths,
        "months_with_unresolved_gaps": months,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

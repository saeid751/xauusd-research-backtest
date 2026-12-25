#!/usr/bin/env python3
"""Validate gap classification entries and catch audit bugs."""
from __future__ import annotations
import json
import sys
from pathlib import Path


def validate_gap_entry(gap: dict) -> list[str]:
    errors = []
    cls = gap.get("classification", "")
    hours = gap.get("gap_hours", 0)
    from_ts = gap.get("from_utc", "")
    to_ts = gap.get("to_utc", "")

    if cls in ("WEEKEND_HOLIDAY", "WEEKEND") and hours > 168:
        errors.append(f"Gap {from_ts} -> {to_ts} ({hours}h) classified as {cls} but spans more than 7 days; likely misclassified.")
    if cls == "HOLIDAY" and hours > 336:
        errors.append(f"Gap {from_ts} -> {to_ts} ({hours}h) classified as HOLIDAY but spans more than 14 days; likely misclassified.")
    if hours > 720 and cls in ("WEEKEND", "WEEKEND_HOLIDAY", "HOLIDAY", "SESSION_BREAK"):
        errors.append(f"Gap {from_ts} -> {to_ts} ({hours}h) classified as {cls} but spans more than 30 days; impossible for this classification.")
    return errors


def validate_gap_file(path: Path) -> list[str]:
    errors = []
    data = json.loads(path.read_text(encoding="utf-8"))
    gaps = data if isinstance(data, list) else data.get("gaps", data.get("gap_ledger", []))
    for gap in gaps:
        errors.extend(validate_gap_entry(gap))
    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: validate_gap_classification.py <gap_file.json>")
        return 1
    path = Path(sys.argv[1])
    errors = validate_gap_file(path)
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print(f"OK: {path} passed validation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

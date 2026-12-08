#!/usr/bin/env python3
"""Restore verified monthly XAUUSD bundles from the repository's durable GitHub Releases."""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.package_xauusd_month import restore_bundle


def month_ranges(start: date, end: date):
    year, month = start.year, start.month
    while date(year, month, 1) < end:
        first = date(year, month, 1)
        next_month = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
        a, b = max(first, start), min(next_month, end)
        if a < b:
            yield a, b
        year, month = next_month.year, next_month.month


def release_tag(start: date, end: date) -> str:
    month = f"{start.year}-{start.month:02d}"
    return f"xauusd-data-{month}-{start.isoformat()}-{end.isoformat()}-v1"


def validate_range(start: date, end: date) -> None:
    if start >= end:
        raise ValueError("--start must be earlier than --end")
    if start < date(2003, 5, 5):
        raise ValueError("M1 archive start cannot precede 2003-05-05")
    if start.day != 1 and start != date(2003, 5, 5):
        raise ValueError("--start must be the first day of a month, except the initial source boundary 2003-05-05")
    if end.day != 1:
        raise ValueError("--end must be the first day of a month; only completed calendar months are archived")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="UTC inclusive start date")
    parser.add_argument("--end", required=True, help="UTC exclusive end date; must be first of a month")
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/dukascopy"))
    parser.add_argument("--min-rows", type=int, default=10_000)
    args = parser.parse_args()
    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    try:
        validate_range(start, end)
    except ValueError as exc:
        parser.error(str(exc))

    restored = []
    for first, last in month_ranges(start, end):
        month = f"{first.year}-{first.month:02d}"
        tag = release_tag(first, last)
        asset = f"xauusd-{month}.tar.gz"
        with tempfile.TemporaryDirectory(prefix=f"xauusd-{month}-") as temp_dir:
            command = ["gh", "release", "download", tag, "--pattern", asset, "--dir", temp_dir]
            subprocess.run(command, check=True, text=True)
            bundle = Path(temp_dir) / asset
            manifest = restore_bundle(bundle, month, args.raw_root, args.min_rows)
            restored.append({
                "month": month,
                "tag": tag,
                "bundle": asset,
                "bid_rows": manifest["files"]["bid"]["rows"],
                "ask_rows": manifest["files"]["ask"]["rows"],
                "bid_sha256": manifest["files"]["bid"]["sha256"],
                "ask_sha256": manifest["files"]["ask"]["sha256"],
            })
    print(json.dumps({"status": "ALL_RELEASE_BUNDLES_VERIFIED_AND_RESTORED",
                      "months": restored}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

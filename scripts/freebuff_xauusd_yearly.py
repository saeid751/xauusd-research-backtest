#!/usr/bin/env python3
"""Legacy Freebuff diagnostic runner; not the canonical durable archive publisher.

This script never downloads unless --confirm-download is explicitly supplied.
For durable, verified monthly Releases use .github/workflows/xauusd-monthly-extraction.yml.
Date end is exclusive and all dates are interpreted as UTC.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOWNLOADER = ROOT / "scripts" / "download_xauusd.py"
VALIDATOR = ROOT / "scripts" / "validate_existing_data.py"


def iter_months(start: date, end: date):
    y, m = start.year, start.month
    while date(y, m, 1) < end:
        next_month = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
        yield max(start, date(y, m, 1)), min(end, next_month)
        y, m = next_month.year, next_month.month


def run(command: list[str]) -> int:
    print("\n$ " + " ".join(command), flush=True)
    return subprocess.run(command, cwd=ROOT, check=False).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="UTC start date, inclusive (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, help="UTC end date, exclusive (YYYY-MM-DD)")
    parser.add_argument("--sides", nargs="+", choices=("bid", "ask"), default=["bid", "ask"])
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--retry-delay", type=float, default=5.0)
    parser.add_argument("--plan-only", action="store_true", help="Print month plan; do not download")
    parser.add_argument("--confirm-download", action="store_true",
                        help="Required explicit confirmation before any market-data download")
    args = parser.parse_args()

    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    if start >= end:
        parser.error("--start must be earlier than --end")
    if start < date(2003, 5, 5):
        parser.error("XAUUSD M1 history begins on 2003-05-05; earlier data is only available for D1/MN1, not this M1 pipeline.")
    if args.retries < 1 or args.retry_delay < 0:
        parser.error("--retries must be >= 1 and --retry-delay must be >= 0")
    if len(set(args.sides)) != len(args.sides):
        parser.error("--sides must not contain duplicates")
    months = list(iter_months(start, end))
    print(f"Instrument: XAUUSD | range: [{start}, {end}) UTC | sides: {','.join(args.sides)}")
    print(f"Months: {len(months)}")
    for a, b in months:
        print(f"  {a.isoformat()} -> {b.isoformat()} (end exclusive)")
    if args.plan_only:
        print("PLAN ONLY: no files changed and no network request made.")
        return 0
    if not args.confirm_download:
        parser.error("No download started. Re-run with --confirm-download only after reviewing the plan.")

    missing = [str(p) for p in (DOWNLOADER, VALIDATOR, ROOT / "market_sessions.py")
               if not p.is_file()]
    if missing:
        print("Required project files are missing:", *missing, sep="\n", file=sys.stderr)
        return 2
    if sys.version_info < (3, 11):
        print(f"Python 3.11+ is required; found {sys.version.split()[0]}", file=sys.stderr)
        return 2
    if any(shutil.which(name) is None for name in ("node", "npm", "npx")):
        print("Node.js 20+, npm and npx are required and must be on PATH.", file=sys.stderr)
        return 2
    node_check = subprocess.run(["node", "--version"], capture_output=True, text=True, check=False)
    node_match = re.match(r"v?(\d+)\.", node_check.stdout.strip())
    if node_check.returncode != 0 or not node_match or int(node_match.group(1)) < 20:
        print(f"Node.js 20+ is required; reported version: {node_check.stdout.strip()!r}",
              file=sys.stderr)
        return 2
    try:
        import pandas  # noqa: F401
        import pyarrow  # noqa: F401
    except Exception as exc:
        print(f"Python dependency check failed: {exc}", file=sys.stderr)
        print("Install the repository requirements before running this script.", file=sys.stderr)
        return 2
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_root = ROOT / "reports" / "freebuff" / "runs" / run_id
    monthly_manifests = run_root / "monthly_manifests"
    monthly_manifests.mkdir(parents=True, exist_ok=False)
    monthly_results = []

    for a, b in months:
        cmd = [sys.executable, str(DOWNLOADER),
               "--start", a.isoformat(), "--end", b.isoformat(),
               "--sides", *args.sides,
               "--retries", str(args.retries), "--retry-delay", str(args.retry_delay),
               "--download-only"]
        exit_code = run(cmd)
        source_manifest = ROOT / "reports" / "data_quality" / "xauusd_data_manifest.json"
        destination = monthly_manifests / f"{a.year}-{a.month:02d}" / "xauusd_data_manifest.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source_manifest.is_file():
            shutil.copy2(source_manifest, destination)
            manifest_status = json.loads(destination.read_text(encoding="utf-8")).get("status", "UNKNOWN")
        else:
            manifest_status = "MISSING_MANIFEST"
        monthly_results.append({
            "from": a.isoformat(), "to": b.isoformat(), "exit_code": exit_code,
            "manifest_status": manifest_status,
            "manifest": str(destination.relative_to(ROOT)) if destination.exists() else None,
        })
        print(f"MONTH RESULT {a:%Y-%m}: exit={exit_code}, manifest={manifest_status}", flush=True)

    build_cmd = [sys.executable, str(DOWNLOADER),
                 "--no-download", "--start", start.isoformat(), "--end", end.isoformat(),
                 "--sides", *args.sides, "--import-manifests", str(monthly_manifests), "--strict"]
    build_exit = run(build_cmd)

    audit_cmd = [sys.executable, str(VALIDATOR),
                 "--start", start.isoformat(), "--end", end.isoformat(),
                 "--sides", *args.sides, "--strict"]
    audit_exit = run(audit_cmd)
    audit_file = ROOT / "reports" / "data_quality" / "existing_data_audit.json"
    if audit_file.is_file():
        shutil.copy2(audit_file, run_root / "existing_data_audit.json")

    summary = {
        "instrument": "XAUUSD", "provider": "Dukascopy / dukascopy-node@1.52.0",
        "start_utc_inclusive": start.isoformat(), "end_utc_exclusive": end.isoformat(),
        "sides": args.sides, "run_id_utc": run_id, "monthly_results": monthly_results,
        "merged_build_exit_code": build_exit, "strict_audit_exit_code": audit_exit,
        "monthly_process_failures": [m for m in monthly_results if m["exit_code"] != 0],
        "strict_checks_passed": build_exit == 0 and audit_exit == 0
                                and all(m["exit_code"] == 0 for m in monthly_results),
        "archive_certified": False,
        "certification_limit": "This legacy runner does not create or verify durable monthly GitHub Release bundles or enforce the monthly 99.5% expected-session coverage gate.",
        "monthly_manifest_directory": str(monthly_manifests.relative_to(ROOT)),
    }
    summary_file = run_root / "freebuff_run_summary.json"
    summary_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nFINAL SUMMARY")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not summary["strict_checks_passed"]:
        print("NOT CERTIFIED: inspect failed/NO_DATA months and audit blockers. Do not start strategy backtests.")
        return 2
    print("STRUCTURAL STRICT CHECKS PASSED.")
    print("ARCHIVE COMPLETENESS IS NOT CERTIFIED: use the GitHub monthly Release workflow for per-month session coverage and durable storage.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

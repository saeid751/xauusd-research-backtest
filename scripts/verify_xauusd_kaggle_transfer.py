#!/usr/bin/env python3
"""Pre-check the flat XAUUSD archive and compare it with the Kaggle destination.

Read-only. It never uploads, deletes or rewrites a source file.

Checks:
1. Flat source layout: no subdirectories, no symlinks, no zero-byte files.
2. Fresh SHA-256 of every source file against data/output/xauusd_all/file_hashes.json.
3. Manifest completeness: 283 months 2003-05..2026-11, per-month file, size, hash and QC.
4. Dec 2026 PARTIAL stays outside the full-month count.
5. Derived timeframe outputs against reports/validation/timeframe_outputs.csv.
6. Credential variable names (names only, never values).
7. Remote Kaggle file listing and per-file SHA-256 when credentials exist.

Writes a JSON report with the file list, sizes, hashes and the result of every check.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EXPECTED_FIRST_MONTH = "2003-05"
EXPECTED_LAST_MONTH = "2026-11"
EXPECTED_FULL_MONTHS = 283
PARTIAL_MONTH = "2026-12"
DEFAULT_DATASET = "kbpl751/xauusd-historical-archive-20261210"

CREDENTIAL_NAMES = ("KAGGLE_KEY", "KAGGLE_API_TOKEN", "KAGGLE_USERNAME")

# Report files that cannot match file_hashes.json by design.
STALE_METADATA = {
    "file_hashes.json": "a file cannot record its own hash",
    "final_report.md": "rewritten after file_hashes.json was written",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def source_inventory(source_dir: Path) -> dict[str, Any]:
    root = source_dir.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"source directory not found: {root}")
    entries = sorted(root.iterdir(), key=lambda p: p.name)
    nested = [p.name for p in entries if p.is_dir()]
    symlinks = [p.name for p in entries if p.is_symlink()]
    files = [p for p in entries if p.is_file()]
    zero_byte = [p.name for p in files if p.stat().st_size == 0]
    inventory = [
        {
            "name": path.name,
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
        }
        for path in files
    ]
    return {
        "root": str(root),
        "file_count": len(inventory),
        "total_bytes": sum(item["size"] for item in inventory),
        "nested_directories": nested,
        "symlinks": symlinks,
        "zero_byte_files": zero_byte,
        "files": inventory,
    }


def check_recorded_hashes(source_dir: Path, inventory: dict[str, Any]) -> dict[str, Any]:
    recorded_path = source_dir / "file_hashes.json"
    if not recorded_path.is_file():
        return {"status": "SKIPPED", "reason": "file_hashes.json not found"}
    recorded = json.loads(recorded_path.read_text(encoding="utf-8"))
    fresh = {item["name"]: item for item in inventory["files"]}
    missing = sorted(set(recorded) - set(fresh))
    extra = sorted(set(fresh) - set(recorded))
    # file_hashes.json stores either a plain hash string or {"sha256", "size"}.
    recorded_hashes = {
        name: (value["sha256"] if isinstance(value, dict) else value)
        for name, value in recorded.items()
    }
    mismatched = sorted(
        name
        for name in set(recorded_hashes) & set(fresh)
        if recorded_hashes[name] != fresh[name]["sha256"]
    )
    size_mismatch = sorted(
        name
        for name, value in recorded.items()
        if isinstance(value, dict)
        and name in fresh
        and name not in STALE_METADATA
        and int(value.get("size", -1)) != fresh[name]["size"]
    )
    stale_metadata = {
        name: STALE_METADATA[name] for name in mismatched if name in STALE_METADATA
    }
    unexplained = [name for name in mismatched if name not in STALE_METADATA]
    return {
        "status": "PASS" if not (missing or extra or unexplained or size_mismatch) else "FAIL",
        "data_files_verified": len(fresh) - len(stale_metadata),
        "stale_metadata": stale_metadata,
        "recorded_entries": len(recorded),
        "fresh_entries": len(fresh),
        "missing_in_source": missing,
        "not_recorded": extra,
        "hash_mismatches": mismatched,
        "size_mismatches": size_mismatch,
    }


def check_manifest(source_dir: Path) -> dict[str, Any]:
    manifest = json.loads((source_dir / "manifest.json").read_text(encoding="utf-8"))
    bundles = manifest.get("bundles", [])
    months = [item["month"] for item in bundles]
    duplicates = sorted({month for month in months if months.count(month) > 1})

    problems: list[str] = []
    qc_fail: list[str] = []
    sizes: dict[str, int] = {}
    for item in bundles:
        for side in ("bid", "ask"):
            name = item[f"{side}_file"]
            path = source_dir / name
            if not path.is_file():
                problems.append(f"missing {name}")
                continue
            size = path.stat().st_size
            sizes[name] = size
            if size != int(item[f"{side}_size"]):
                problems.append(f"size mismatch {name}: {size} != {item[f'{side}_size']}")
            actual = sha256_file(path)
            if actual != item[f"{side}_sha256"]:
                problems.append(f"sha256 mismatch {name}")
        if str(item.get("QC", "")).upper() != "PASS":
            qc_fail.append(item["month"])

    partial = {}
    for side in ("bid", "ask"):
        name = f"XAUUSD_{PARTIAL_MONTH}_M1_{side.upper()}_PARTIAL.csv"
        path = source_dir / name
        partial[side] = {
            "name": name,
            "present": path.is_file(),
            "size": path.stat().st_size if path.is_file() else 0,
        }

    return {
        "status": "PASS"
        if not (problems or qc_fail or duplicates or len(bundles) != EXPECTED_FULL_MONTHS)
        else "FAIL",
        "full_month_count": len(bundles),
        "first_month": months[0] if months else None,
        "last_month": months[-1] if months else None,
        "coverage_expected": f"{EXPECTED_FIRST_MONTH} to {EXPECTED_LAST_MONTH}",
        "coverage_ok": bool(months)
        and months[0] == EXPECTED_FIRST_MONTH
        and months[-1] == EXPECTED_LAST_MONTH,
        "duplicate_months": duplicates,
        "qc_not_pass_months": qc_fail,
        "problems": problems[:50],
        "partial_month": PARTIAL_MONTH,
        "partial_files": partial,
    }


def check_timeframes(timeframe_dir: Path, record_csv: Path) -> dict[str, Any]:
    if not record_csv.is_file():
        return {"status": "SKIPPED", "reason": f"{record_csv} not found"}
    if not timeframe_dir.is_dir():
        return {"status": "SKIPPED", "reason": f"{timeframe_dir} not found"}

    rows: list[dict[str, str]] = []
    with record_csv.open("r", newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))

    mismatched: list[str] = []
    missing: list[str] = []
    entries: list[dict[str, Any]] = []
    for row in rows:
        name = Path(row["file"]).name
        path = timeframe_dir / name
        if not path.is_file():
            missing.append(name)
            continue
        size = path.stat().st_size
        actual = sha256_file(path)
        entries.append({"name": name, "size": size, "sha256": actual})
        if actual != row["sha256"]:
            mismatched.append(name)

    disk_files = sorted(p for p in timeframe_dir.iterdir() if p.is_file())
    return {
        "status": "PASS" if not (missing or mismatched) and len(entries) == len(rows) else "FAIL",
        "directory": str(timeframe_dir.resolve()),
        "recorded_outputs": len(rows),
        "verified_outputs": len(entries),
        "disk_file_count": len(disk_files),
        "total_bytes": sum(item["size"] for item in entries),
        "missing_files": missing[:50],
        "hash_mismatches": mismatched[:50],
        "files": entries,
    }


def credential_report() -> dict[str, Any]:
    present = [name for name in CREDENTIAL_NAMES if os.environ.get(name)]
    key_file = Path.home() / ".kaggle" / "kaggle.json"
    return {
        "present_env_names": present,
        "kaggle_json_present": key_file.is_file(),
        "usable": bool(os.environ.get("KAGGLE_API_TOKEN") or os.environ.get("KAGGLE_KEY"))
        or key_file.is_file(),
    }


def remote_check(dataset_ref: str, prefix: str, inventory: dict[str, Any]) -> dict[str, Any]:
    credentials = credential_report()
    if not credentials["usable"]:
        return {
            "status": "NOT_RUN",
            "reason": "Kaggle credentials absent",
            "missing_env_names": [
                name for name in ("KAGGLE_KEY", "KAGGLE_API_TOKEN") if not os.environ.get(name)
            ],
            "credentials": credentials,
        }

    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from kaggle_rest_upload import KaggleRestClient

    client = KaggleRestClient.from_environment()
    listing = client.list_dataset_files(dataset_ref)
    expected = {f"{prefix}/{item['name']}": item for item in inventory["files"]}
    missing = sorted(name for name in expected if name not in listing)
    size_mismatch = sorted(
        name for name in expected if name in listing and listing[name] != expected[name]["size"]
    )
    hash_mismatch: list[str] = []
    for name in sorted(expected):
        if name not in listing or name in size_mismatch:
            continue
        if client.remote_sha256(dataset_ref, name) != expected[name]["sha256"]:
            hash_mismatch.append(name)
    return {
        "status": "PASS" if not (missing or size_mismatch or hash_mismatch) else "FAIL",
        "dataset": dataset_ref,
        "remote_prefix": prefix,
        "remote_file_count": len(listing),
        "missing": missing[:50],
        "size_mismatch": size_mismatch[:50],
        "hash_mismatch": hash_mismatch[:50],
        "credentials": {"present_env_names": credentials["present_env_names"]},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path("data/output/xauusd_all"))
    parser.add_argument(
        "--timeframe-dir", type=Path, default=Path("data/processed/xauusd_timeframes")
    )
    parser.add_argument(
        "--timeframe-record",
        type=Path,
        default=Path("reports/validation/timeframe_outputs.csv"),
    )
    parser.add_argument("--dataset-ref", default=DEFAULT_DATASET)
    parser.add_argument("--remote-prefix", default="xauusd_all")
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("reports/storage/xauusd_kaggle_transfer_precheck.json"),
    )
    args = parser.parse_args()

    inventory = source_inventory(args.source_dir)
    checks = {
        "flat_layout": {
            "status": "PASS"
            if not (
                inventory["nested_directories"]
                or inventory["symlinks"]
                or inventory["zero_byte_files"]
            )
            else "FAIL",
            "nested_directories": inventory["nested_directories"],
            "symlinks": inventory["symlinks"],
            "zero_byte_files": inventory["zero_byte_files"],
        },
        "recorded_hashes": check_recorded_hashes(args.source_dir, inventory),
        "manifest": check_manifest(args.source_dir),
        "timeframes": check_timeframes(args.timeframe_dir, args.timeframe_record),
    }
    remote = remote_check(args.dataset_ref, args.remote_prefix, inventory)

    statuses = [checks["flat_layout"]["status"], checks["recorded_hashes"]["status"],
                checks["manifest"]["status"], checks["timeframes"]["status"]]
    source_ok = all(status == "PASS" for status in statuses)
    if not source_ok:
        overall = "SOURCE_NOT_VERIFIED"
    elif remote["status"] == "PASS":
        overall = "DESTINATION_VERIFIED"
    elif remote["status"] == "NOT_RUN":
        overall = "SOURCE_VERIFIED_DESTINATION_NOT_RUN"
    else:
        overall = "DESTINATION_MISMATCH"

    report = {
        "report_type": "xauusd_kaggle_transfer_precheck",
        "generated_utc": utc_now(),
        "overall_status": overall,
        "dataset": args.dataset_ref,
        "remote_prefix": args.remote_prefix,
        "source": {
            "root": inventory["root"],
            "file_count": inventory["file_count"],
            "total_bytes": inventory["total_bytes"],
        },
        "checks": checks,
        "destination": remote,
        "files": inventory["files"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "overall_status": overall,
        "source_file_count": inventory["file_count"],
        "source_total_bytes": inventory["total_bytes"],
        "checks": {name: value["status"] for name, value in checks.items()},
        "destination_status": remote["status"],
        "destination_reason": remote.get("reason"),
        "missing_env_names": remote.get("missing_env_names"),
        "timeframes": {
            "verified_outputs": checks["timeframes"].get("verified_outputs"),
            "disk_file_count": checks["timeframes"].get("disk_file_count"),
            "total_bytes": checks["timeframes"].get("total_bytes"),
        },
        "report": str(args.report),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if source_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

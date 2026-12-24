#!/usr/bin/env python3
"""Read-only preflight for the approved XAUUSD_RESEARCH_CLEAN_V2 package.

No network calls, downloads, extraction, writes, or Parquet row loading occur.
By default it checks manifest identity, PASS classifications, paths, sizes and
row counts. Optional SHA-256 verification reads the local files only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED_FINGERPRINT = "6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c"
EXPECTED_MONTHS = 142
EXPECTED_PARQUET_FILES = 284
EXPECTED_PARQUET_BYTES = 340_632_406
EXPECTED_ROWS_PER_SIDE = 5_192_118


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_dataset(
    root: Path,
    *,
    expected_fingerprint: str = EXPECTED_FINGERPRINT,
    expected_months: int = EXPECTED_MONTHS,
    expected_parquet_files: int | None = EXPECTED_PARQUET_FILES,
    expected_parquet_bytes: int | None = EXPECTED_PARQUET_BYTES,
    expected_rows_per_side: int | None = EXPECTED_ROWS_PER_SIDE,
    verify_sha256: bool = False,
) -> dict[str, Any]:
    root = Path(root).resolve()
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"manifest.json not found under {root}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    errors: list[str] = []
    if manifest.get("dataset") != "XAUUSD_RESEARCH_CLEAN_V2":
        errors.append("dataset name mismatch")
    if manifest.get("version") != "v2":
        errors.append("dataset version mismatch")
    if manifest.get("dataset_fingerprint_sha256") != expected_fingerprint:
        errors.append("dataset fingerprint mismatch")

    included = list(manifest.get("included_months", []))
    months = list(manifest.get("months", []))
    if len(included) != expected_months:
        errors.append(f"included_months count {len(included)} != {expected_months}")
    if len(months) != expected_months:
        errors.append(f"months metadata count {len(months)} != {expected_months}")
    if [m.get("month") for m in months] != included:
        errors.append("months metadata order/content differs from included_months")

    file_count = 0
    byte_count = 0
    bid_rows = 0
    ask_rows = 0
    missing_expected = 0
    month_errors = []
    for m in months:
        month = m.get("month", "<unknown>")
        if m.get("status") != "PASS":
            month_errors.append(f"{month}: status is {m.get('status')!r}, not PASS")
        missing_expected += int(m.get("missing_expected_open_minutes", 0) or 0)
        for side in ("bid", "ask"):
            rec = m.get(side) or {}
            rel = rec.get("path")
            if not rel:
                month_errors.append(f"{month} {side}: manifest path missing")
                continue
            path = (root / rel).resolve()
            if root not in path.parents:
                month_errors.append(f"{month} {side}: path escapes dataset root")
                continue
            if not path.is_file():
                month_errors.append(f"{month} {side}: file missing: {rel}")
                continue
            size = path.stat().st_size
            rows = int(rec.get("rows", -1))
            if size != int(rec.get("bytes", -2)):
                month_errors.append(f"{month} {side}: byte size mismatch")
            if rows <= 0:
                month_errors.append(f"{month} {side}: invalid row count")
            if verify_sha256 and _sha256(path) != rec.get("sha256"):
                month_errors.append(f"{month} {side}: SHA-256 mismatch")
            file_count += 1
            byte_count += size
            if side == "bid":
                bid_rows += rows
            else:
                ask_rows += rows

    if missing_expected:
        errors.append(f"manifest reports {missing_expected} missing expected-open minutes")
    errors.extend(month_errors)
    if expected_parquet_files is not None and file_count != expected_parquet_files:
        errors.append(f"Parquet file count {file_count} != {expected_parquet_files}")
    if expected_parquet_bytes is not None and byte_count != expected_parquet_bytes:
        errors.append(f"Parquet bytes {byte_count} != {expected_parquet_bytes}")
    if expected_rows_per_side is not None and bid_rows != expected_rows_per_side:
        errors.append(f"BID rows {bid_rows} != {expected_rows_per_side}")
    if expected_rows_per_side is not None and ask_rows != expected_rows_per_side:
        errors.append(f"ASK rows {ask_rows} != {expected_rows_per_side}")

    return {
        "status": "PASS" if not errors else "FAIL",
        "dataset_root": str(root),
        "manifest_path": str(manifest_path),
        "fingerprint": manifest.get("dataset_fingerprint_sha256"),
        "included_months": len(included),
        "month_records": len(months),
        "parquet_files_found": file_count,
        "parquet_bytes_found": byte_count,
        "bid_rows_from_manifest": bid_rows,
        "ask_rows_from_manifest": ask_rows,
        "missing_expected_open_minutes_from_manifest": missing_expected,
        "sha256_verified": bool(verify_sha256),
        "errors": errors,
        "note": "Metadata/path/size preflight only; no Parquet data rows were loaded.",
    }


def discover_root(cwd: Path) -> Path | None:
    candidates = [
        cwd / "XAUUSD_RESEARCH_CLEAN_V2",
        cwd / "XAUUSD_BACKTEST_READY_2026-12-21" / "XAUUSD_RESEARCH_CLEAN_V2",
        cwd / "data" / "XAUUSD_RESEARCH_CLEAN_V2",
        cwd / "data" / "xauusd" / "XAUUSD_RESEARCH_CLEAN_V2",
    ]
    for candidate in candidates:
        if (candidate / "manifest.json").is_file():
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=None, help="Local dataset root containing manifest.json")
    parser.add_argument("--verify-sha256", action="store_true", help="Read and hash all 284 local Parquet files")
    args = parser.parse_args()
    root = args.root or discover_root(Path.cwd())
    if root is None:
        print(json.dumps({
            "status": "NOT_FOUND",
            "cwd": str(Path.cwd()),
            "expected_root": "XAUUSD_RESEARCH_CLEAN_V2 (directory containing manifest.json)",
            "action": "Pass --root with the existing local dataset directory. No download was attempted.",
        }, indent=2))
        return 2
    try:
        result = audit_dataset(root, verify_sha256=args.verify_sha256)
    except Exception as exc:
        print(json.dumps({"status": "ERROR", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

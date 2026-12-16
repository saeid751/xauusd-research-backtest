#!/usr/bin/env python3
"""Read-only SHA-256 verification of the existing 283-month XAUUSD archive."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.audit_xauusd_raw_m1_gaps import audit, sha256_file


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/data_quality/xauusd_raw_archive_integrity.json"),
    )
    args = parser.parse_args()

    source = args.source_dir.resolve()
    manifest_path = args.manifest.resolve()

    if not source.is_dir():
        raise FileNotFoundError(f"Archive directory not found: {source}")
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")

    # Reuse the repository's existing read-only auditor.
    result = audit(
        source_dir=source,
        start_month="2003-05",
        end_month_exclusive="2026-12",
        manifest_path=manifest_path,
    )

    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    bundles = manifest.get("bundles", [])

    checked = []
    for month_record in result["months"]:
        month = month_record["month"]
        for side in ("BID", "ASK"):
            item = month_record["sides"].get(side, {})
            if item.get("sha256"):
                checked.append({
                    "month": month,
                    "side": side,
                    "file": item["file"],
                    "bytes": item["bytes"],
                    "rows": item["rows"],
                    "sha256": item["sha256"],
                    "manifest_verified": item["manifest_verification"].get(
                        "verified"
                    ),
                })

    checked.sort(key=lambda x: (x["file"], x["side"]))

    # Stable digest over the complete ordered file/hash inventory.
    canonical = "\n".join(
        f'{item["file"]}\t{item["sha256"]}'
        for item in checked
    ).encode("utf-8")
    inventory_digest = hashlib.sha256(canonical).hexdigest()

    manifest_expected_files = len(bundles) * 2
    mismatch_count = (
        len(result["file_integrity_failures"])
        + len(result["missing_source_files"])
    )

    session_file = Path("market_sessions.py")
    if not session_file.is_file():
        raise FileNotFoundError("market_sessions.py not found in repository root")

    session_sha256 = sha256_file(session_file)

    integrity_pass = (
        len(bundles) == 283
        and manifest_expected_files == 566
        and len(checked) == 566
        and mismatch_count == 0
        and not result["missing_source_files"]
    )

    output = {
        "report_type": "XAUUSD immutable raw archive integrity verification",
        "mode": "READ_ONLY",
        "archive_dir": str(source),
        "manifest_path": str(manifest_path),
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "manifest_bundle_count": len(bundles),
        "manifest_expected_file_count": manifest_expected_files,
        "checked_file_count": len(checked),
        "integrity_mismatch_count": mismatch_count,
        "checked_file_inventory_sha256": inventory_digest,
        "market_sessions_py_path": str(session_file.resolve()),
        "market_sessions_py_sha256": session_sha256,
        "integrity_status": "PASS" if integrity_pass else "BLOCKED",
        "missing_source_files": result["missing_source_files"],
        "file_integrity_failures": result["file_integrity_failures"],
        "bid_ask_unmatched_timestamps": result[
            "bid_ask_unmatched_timestamps"
        ],
        "expected_open_missing_minutes_by_side": result["totals_by_side"],
        "files": checked,
        "limitations": [
            "This verifies raw-file integrity against the supplied manifest.",
            "PASS here does not certify historical market-session completeness.",
            "Unverified market gaps remain a separate certification blocker.",
        ],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(json.dumps({
        "integrity_status": output["integrity_status"],
        "manifest_sha256": output["manifest_sha256"],
        "manifest_expected_file_count": manifest_expected_files,
        "checked_file_count": len(checked),
        "integrity_mismatch_count": mismatch_count,
        "checked_file_inventory_sha256": inventory_digest,
        "market_sessions_py_sha256": session_sha256,
        "output": str(args.output),
    }, ensure_ascii=False, indent=2))

    return 0 if integrity_pass else 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only audit of expected-open M1 gaps in the immutable XAUUSD BID/ASK archive."""
from __future__ import annotations

import argparse
import json
import hashlib
from pathlib import Path

import pandas as pd

from market_sessions import GOLD_LIVE_LAUNCH_UTC
from scripts.build_xauusd_timeframes_flat import (
    ARCHIVE_M1_START_UTC, audit_expected_open_m1_gaps, expected_session_calendar, month_starts, read_month, source_inventory,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def audit(source_dir: Path, start_month: str, end_month_exclusive: str, manifest_path: Path | None = None) -> dict:
    source_dir = source_dir.resolve()
    months = month_starts(start_month, end_month_exclusive)
    inventory, _expected_months, extras = source_inventory(source_dir, months)
    expected_manifest = {}
    if manifest_path is not None:
        source_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if int(source_manifest.get("total_months", -1)) != len(source_manifest.get("bundles", [])):
            raise ValueError("source manifest month count is inconsistent")
        for bundle in source_manifest["bundles"]:
            month = bundle["month"]
            for side in ("bid", "ask"):
                expected_manifest[(month, side.upper())] = {
                    "file": bundle[f"{side}_file"],
                    "sha256": bundle[f"{side}_sha256"],
                    "bytes": int(bundle[f"{side}_size"]),
                    "rows": int(bundle[f"{side}_rows"]),
                    "first": bundle.get(f"{side}_first"),
                    "last": bundle.get(f"{side}_last"),
                }
    report = {
        "instrument": "XAUUSD",
        "source_dir": str(source_dir),
        "start_month_inclusive": start_month,
        "end_month_exclusive": end_month_exclusive,
        "archive_m1_start_utc": ARCHIVE_M1_START_UTC.isoformat(),
        "expected_session_calendar_clipped_before_archive_start": True,
        "session_model_known_from_utc": GOLD_LIVE_LAUNCH_UTC.isoformat(),
        "pre_launch_session_regime_status": (
            "UNVERIFIED" if months[0] < GOLD_LIVE_LAUNCH_UTC else "NOT_IN_AUDIT_RANGE"
        ),
        "months_expected": len(months),
        "extra_source_months_ignored": extras,
        "missing_source_files": [],
        "file_integrity_failures": [],
        "manifest_verification": {
            "enabled": manifest_path is not None,
            "path": str(manifest_path) if manifest_path is not None else None,
        },
        "months": [],
        "totals_by_side": {"BID": 0, "ASK": 0},
        "zero_volume_rows_by_side": {"BID": 0, "ASK": 0},
        "zero_volume_flat_rows_by_side": {"BID": 0, "ASK": 0},
        "zero_volume_nonflat_rows_by_side": {"BID": 0, "ASK": 0},
        "volume_semantics_warnings": [],
        "volume_semantics_status": "NO_NONFLAT_ZERO_VOLUME_ROWS",
        "candle_quality_failures": [],
        "read_failures": [],
        "bid_ask_unmatched_timestamps": 0,
        "policy": "Read-only. No candle is synthesized, forward-filled, overwritten, or downloaded.",
    }
    for month_start in months:
        month = month_start.strftime("%Y-%m")
        month_end = month_start + pd.offsets.MonthBegin(1)
        expected = expected_session_calendar(month_start, month_end)
        expected = expected.loc[expected.index >= GOLD_LIVE_LAUNCH_UTC]
        record = {"month": month, "sides": {}}
        indexes = {}
        for side in ("BID", "ASK"):
            path = inventory.get((month, side))
            if path is None:
                name = f"XAUUSD_{month}_M1_{side}.csv"
                report["missing_source_files"].append(name)
                record["sides"][side] = {"status": "MISSING", "file": name}
                continue
            # Hash, size and file inventory are computed first and independently
            # of candle validation, so a bad candle cannot stop the hash audit.
            digest = sha256_file(path)
            size = path.stat().st_size
            # Tolerant/diagnostic semantic validation: record anomalies, do not crash.
            frame = None
            read_error = None
            # Initialize per-file state before parsing: read failures must not
            # reuse an earlier side/month's manifest result.
            integrity = {
                "enabled": manifest_path is not None,
                "verified": None,
                "reason": "not_checked_due_to_read_error",
            }
            try:
                frame = read_month(path, month_start, strict=False)
            except Exception as exc:  # noqa: BLE001 - record and continue
                read_error = f"{type(exc).__name__}: {exc}"
            if read_error is not None:
                report.setdefault("read_failures", []).append(
                    {"month": month, "side": side, "file": path.name, "error": read_error,
                     "sha256": digest, "bytes": size}
                )
                record["sides"][side] = {
                    "status": "ERROR_READING_FILE",
                    "file": path.name,
                    "bytes": size,
                    "sha256": digest,
                    "error": read_error,
                    "manifest_verification": integrity,
                    "gap_audit": None,
                }
                continue
            indexes[side] = frame.index
            gap = audit_expected_open_m1_gaps(expected, frame.index)
            zero_volume = frame["volume"].eq(0)
            flat_ohlc = (frame["open"].eq(frame["high"]) & frame["open"].eq(frame["low"]) & frame["open"].eq(frame["close"]))
            zero_volume_flat = zero_volume & flat_ohlc
            zero_volume_nonflat = zero_volume & ~zero_volume_flat
            report["zero_volume_rows_by_side"][side] += int(zero_volume.sum())
            report["zero_volume_flat_rows_by_side"][side] += int(zero_volume_flat.sum())
            report["zero_volume_nonflat_rows_by_side"][side] += int(zero_volume_nonflat.sum())
            if int(zero_volume_nonflat.sum()) > 0:
                report["volume_semantics_warnings"].append({
                    "month": month, "side": side, "file": path.name,
                    "zero_volume_nonflat_rows": int(zero_volume_nonflat.sum()),
                    "sha256": digest, "bytes": size,
                    "classification": "UNRESOLVED_VOLUME_SEMANTICS",
                    "price_ohlc_geometry": "VALIDATED",
                })
            report["totals_by_side"][side] += gap["missing_expected_open_m1_minutes"]
            integrity = {"enabled": manifest_path is not None, "verified": None}
            expected_file = expected_manifest.get((month, side))
            if manifest_path is not None:
                if expected_file is None:
                    integrity["verified"] = False
                    integrity["reason"] = "month/side missing from source manifest"
                else:
                    checks = {
                        "file_name": path.name == expected_file["file"],
                        "bytes": size == expected_file["bytes"],
                        "rows": int(len(frame)) == expected_file["rows"],
                        "sha256": digest == expected_file["sha256"],
                        "first_timestamp": frame.index.min().isoformat() == pd.Timestamp(expected_file["first"]).isoformat(),
                        "last_timestamp": frame.index.max().isoformat() == pd.Timestamp(expected_file["last"]).isoformat(),
                    }
                    integrity["checks"] = checks
                    integrity["verified"] = all(checks.values())
                if not integrity["verified"]:
                    report["file_integrity_failures"].append({
                        "month": month, "side": side, "file": path.name,
                        "checks": integrity.get("checks"), "reason": integrity.get("reason"),
                    })
            record["sides"][side] = {
                "status": "PASS_STRUCTURE_WITH_GAP_AUDIT",
                "file": path.name,
                "rows": int(len(frame)),
                "zero_volume_rows": int(zero_volume.sum()),
                "zero_volume_flat_rows": int(zero_volume_flat.sum()),
                "zero_volume_nonflat_rows": int(zero_volume_nonflat.sum()),
                "bytes": size,
                "first_timestamp_utc": frame.index.min().isoformat(),
                "last_timestamp_utc": frame.index.max().isoformat(),
                "sha256": digest,
                "manifest_verification": integrity,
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
    report["volume_semantics_status"] = (
        "UNRESOLVED" if report["volume_semantics_warnings"]
        else "NO_NONFLAT_ZERO_VOLUME_ROWS"
    )
    report["archive_source_audit_status"] = (
        "PASS" if not report["missing_source_files"] and total_gaps == 0
        and report["bid_ask_unmatched_timestamps"] == 0
        and not report["file_integrity_failures"]
        and not report.get("candle_quality_failures")
        and not report.get("read_failures") else "BLOCKED"
    )
    report["price_only_research_status"] = (
        "BLOCKED_UNVERIFIED_PRE_LAUNCH_SESSION_REGIME"
        if report["pre_launch_session_regime_status"] == "UNVERIFIED"
        else report["archive_source_audit_status"]
    )
    report["volume_dependent_research_status"] = (
        "BLOCKED" if report["price_only_research_status"] != "PASS"
        or report["volume_semantics_status"] == "UNRESOLVED" else "PASS"
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--start-month", default="2003-05")
    parser.add_argument("--end-month-exclusive", default="2026-12")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=None,
                        help="optional canonical archive manifest for SHA-256/size/row/timestamp verification")
    args = parser.parse_args()
    result = audit(args.source_dir, args.start_month, args.end_month_exclusive, args.manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["archive_source_audit_status"],
        "months": result["months_expected"],
        "missing_source_files": len(result["missing_source_files"]),
        "file_integrity_failures": len(result["file_integrity_failures"]),
        "manifest_verification": result["manifest_verification"],
        "missing_expected_open_m1_minutes_by_side": result["totals_by_side"],
        "missing_expected_open_m1_minutes_total": result["unclassified_expected_open_m1_gap_minutes_total"],
        "zero_volume_rows_by_side": result["zero_volume_rows_by_side"],
        "zero_volume_flat_rows_by_side": result["zero_volume_flat_rows_by_side"],
        "zero_volume_nonflat_rows_by_side": result["zero_volume_nonflat_rows_by_side"],
        "volume_semantics_status": result["volume_semantics_status"],
        "volume_semantics_warnings": len(result["volume_semantics_warnings"]),
        "price_only_research_status": result["price_only_research_status"],
        "volume_dependent_research_status": result["volume_dependent_research_status"],
        "bid_ask_unmatched_timestamps": result["bid_ask_unmatched_timestamps"],
        "report": str(args.output),
    }, ensure_ascii=False, indent=2))
    return 0 if result["archive_source_audit_status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())

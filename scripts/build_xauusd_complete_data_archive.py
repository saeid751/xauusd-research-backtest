#!/usr/bin/env python3
"""Build and verify XAUUSD_COMPLETE_DATA.tar.gz from the existing archive.

The source directory is read-only. The archive contains the 566 canonical
completed-month raw M1 BID/ASK CSV files (2003-05 through 2026-11), plus a
manifest with per-file byte size, row count, UTC time range and SHA-256.
No candle is downloaded, edited, synthesized, or deleted.

Usage:
  python3 scripts/build_xauusd_complete_data_archive.py build \
    --source-dir data/output/xauusd_all \
    --output release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz
  python3 scripts/build_xauusd_complete_data_archive.py verify \
    --archive release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz \
    --source-dir data/output/xauusd_all
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ARCHIVE_ROOT = "XAUUSD_COMPLETE_DATA"
ARCHIVE_NAME = "XAUUSD_COMPLETE_DATA.tar.gz"
EXPECTED_HEADER = b"timestamp,open,high,low,close,volume"
DEFAULT_START_MONTH = "2003-05"
DEFAULT_END_MONTH = "2026-11"
DEFAULT_SOURCE = Path("data/output/xauusd_all")
DEFAULT_OUTPUT = Path("release_assets/xauusd_complete_data") / ARCHIVE_NAME
FILE_RE = re.compile(r"^XAUUSD_(\d{4}-\d{2})_M1_(BID|ASK)\.csv$")

PROVIDER_INFO: dict[str, Any] = {
    "name": "Dukascopy",
    "provider_instrument": "XAU/USD",
    "extractor": "dukascopy-node@1.52.0",
    "feed": "historical M1 candles, BID and ASK requested separately",
    "time_standard": "UTC",
    "timestamp_field": "timestamp",
    "timestamp_unit": "unix_epoch_milliseconds",
    "csv_columns": ["timestamp", "open", "high", "low", "close", "volume"],
    "canonical_local_path": "data/output/xauusd_all",
    "raw_staging_pattern": "data/raw/dukascopy/{side}/{source_filename}",
}

EXCLUDED_ARTIFACTS: list[dict[str, Any]] = [
    {
        "path": "data/output/xauusd_all/XAUUSD_2026-12_M1_{BID,ASK}_PARTIAL.csv",
        "classification": "INCOMPLETE_PARTIAL_MONTH",
        "comparison": "BID 12,581 rows, ASK 12,586 rows; 5 ASK-only timestamps; month ends 2026-12-10.",
        "action": "Excluded from the complete archive. Retained untouched in place.",
    },
    {
        "path": "data/output/xauusd_all/XAUUSD_2026-12_M1_{BID,ASK}.csv",
        "classification": "INCOMPLETE_PARTIAL_MONTH_VARIANT",
        "comparison": "A second 2026-12 copy; differs in byte size from the PARTIAL copies and is outside the 283-month window.",
        "action": "Excluded from the complete archive. Retained untouched in place.",
    },
    {
        "path": "data/corrected/xauusd_m1",
        "classification": "UNCERTIFIED_CORRECTED_CANDIDATE",
        "comparison": (
            "562 of 568 files are byte-identical to the canonical archive. Six files differ: "
            "2012-12 BID/ASK have 53 extra rows at 2012-12-25 23:06-23:59 UTC; "
            "2019-03 BID/ASK have 60 extra rows at 2019-03-10 23:00-23:59 UTC; "
            "2026-12 BID/ASK are partial-month variants. Volume fields are also reformatted as floats."
        ),
        "action": (
            "Excluded because the extra rows and reformatted values are not byte-preserved provider raw data "
            "and are not in the canonical manifest. Canonical raw files were used. Nothing was deleted."
        ),
    },
    {
        "path": "data/xauusd/2025/01/*.csv",
        "classification": "INVALID_SAMPLE_DO_NOT_USE",
        "comparison": "Two 977-byte files with 20 rows each and identical SHA-256 (STATUS.json = INVALID_SAMPLE_DO_NOT_USE).",
        "action": "Excluded from the valid archive. Retained untouched in place.",
    },
    {
        "path": "data/archive/xauusd/monthly/xauusd-*.tar.gz",
        "classification": "DUPLICATE_MONTHLY_BUNDLE_VIEW",
        "comparison": (
            "The 120-month bundle manifest hashes match the canonical M1 BID/ASK hashes for 120/120 months. "
            "The 21-month recovery set has 20 valid months and 1 defective month (2026-11); "
            "the 20 shared ten_year/recovery months have identical BID/ASK CSV content despite different bundle hashes."
        ),
        "action": "Excluded from the single archive to avoid duplicate data. Source bundles were not deleted.",
    },
    {
        "path": "data/output/xauusd_all/*.parquet and data/corrected/xauusd_timeframes/*.parquet",
        "classification": "DERIVED_AND_INCOMPLETE_LAYER",
        "comparison": "Derived M5-MN1 Parquet layer; the correction audit reports 26 missing derived files and unresolved gaps.",
        "action": "Excluded because the archive is the complete raw M1 BID/ASK source. Derived files remain untouched.",
    },
    {
        "path": "GitHub Releases tagged *-quarantine-v1 and session-only/research Releases",
        "classification": "QUARANTINED_OR_DERIVED_RELEASES",
        "comparison": (
            "Month registry records 17 quarantine raw monthly release tags. "
            "The 2026-12-09 live Release metadata audit recorded 111 Release records: "
            "71 non-quarantine raw monthly Releases covering 62 unique months, with 9 additional "
            "version records for months that already had a Release, and 58 target months without raw monthly metadata."
        ),
        "action": "Not used as valid source data and not modified or deleted. Canonical flat archive is authoritative.",
    },
    {
        "path": "XAUUSD raw data files of size 9 bytes",
        "classification": "SIZE_CHECK",
        "comparison": "No 9-byte XAUUSD raw files were found in the canonical or staging directories.",
        "action": "None included. Any such file would be excluded by the minimum-size check.",
    },
]

KNOWN_LIMITATIONS: list[str] = [
    "Raw M1 files preserve observed gaps; no candle was inserted, forward-filled, or synthesized.",
    "December 2026 is partial and excluded. The completed archive window is 2003-05 through 2026-11.",
    "127 months per side are INCOMPLETE_EXPECTED_OPEN under the documented session model; 812 unclassified gap runs (697,020 missing minutes per side) remain recorded in the 2026-12-16 audit.",
    "The 2003-2011 M1 archive remains UNVERIFIED for pre-live-launch session/provenance purposes.",
    "17 zero-volume non-flat rows per side in 2015-07 remain an UNRESOLVED_VOLUME_SEMANTICS warning; raw values are preserved.",
    "Derived timeframe Parquet files and the uncertified data/corrected candidate are not part of this raw M1 archive.",
]

RELEASE_REVIEW: dict[str, Any] = {
    "live_metadata_source": "reports/data_quality/xauusd_ten_year_release_metadata_audit_2026-12-09.md",
    "live_metadata_audit_utc": "2026-12-09",
    "release_records_listed": 111,
    "non_quarantine_raw_monthly_release_records": 71,
    "unique_months_with_raw_monthly_release": 62,
    "additional_version_records_for_existing_months": 9,
    "target_months_without_raw_monthly_release": 58,
    "quarantine_release_tags_noted_in_month_registry": 17,
    "version_policy": "v2 preferred over v1 where both exist; no Release, tag, or asset was deleted.",
    "local_bundle_comparison": {
        "canonical_manifest_months": 120,
        "bundle_months_matching_canonical_hashes": 120,
        "recovery_set_valid_months": 20,
        "recovery_set_defective_months": ["2026-11"],
        "shared_ten_year_recovery_months_compared": 20,
        "shared_months_with_identical_bid_ask_content": 20,
    },
    "no_deletion_performed": True,
}


class ArchiveError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def ms_to_iso(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def month_list(start: str, end: str) -> list[str]:
    def parse(value: str) -> tuple[int, int]:
        match = re.fullmatch(r"(\d{4})-(\d{2})", value)
        if not match:
            raise ValueError(f"month must be YYYY-MM: {value}")
        year, month = int(match.group(1)), int(match.group(2))
        if not 1 <= month <= 12:
            raise ValueError(f"invalid month: {value}")
        return year, month

    year, month = parse(start)
    end_year, end_month = parse(end)
    if (year, month) > (end_year, end_month):
        raise ValueError("start month is after end month")
    months: list[str] = []
    while (year, month) <= (end_year, end_month):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year += 1
            month = 1
    return months


def month_window(month: str) -> tuple[str, str]:
    """Return the inclusive-start/exclusive-end date labels for the raw filename."""
    year, mon = (int(x) for x in month.split("-"))
    start_day = "2003-05-05" if month == "2003-05" else f"{month}-01"
    if mon == 12:
        end = f"{year + 1:04d}-01-01"
    else:
        end = f"{year:04d}-{mon + 1:02d}-01"
    return start_day, end


def source_filename(side: str, month: str) -> str:
    start_day, end_day = month_window(month)
    return f"xauusd-m1-{side.lower()}-{start_day}-{end_day}.csv"


def scan_csv(path: Path, *, require_header: bool = True) -> dict[str, Any]:
    """Read one CSV once: SHA-256, byte size, rows, first/last timestamp, order."""
    digest = hashlib.sha256()
    size = 0
    rows = 0
    first_ts: int | None = None
    last_ts: int | None = None
    previous_ts: int | None = None
    header_ok = False
    with path.open("rb") as stream:
        header = stream.readline()
        digest.update(header)
        size += len(header)
        header_ok = header.rstrip(b"\r\n") == EXPECTED_HEADER
        if require_header and not header_ok:
            raise ArchiveError(f"unexpected CSV header in {path}")
        for line in stream:
            digest.update(line)
            size += len(line)
            stripped = line.strip()
            if not stripped:
                continue
            rows += 1
            field = line.split(b",", 1)[0].strip()
            try:
                ts = int(field)
            except ValueError as exc:
                raise ArchiveError(f"non-integer timestamp in {path}: {field!r}") from exc
            if first_ts is None:
                first_ts = ts
            if previous_ts is not None and ts <= previous_ts:
                raise ArchiveError(f"non-increasing timestamp in {path} at row {rows}")
            previous_ts = ts
            last_ts = ts
    if rows == 0 or first_ts is None or last_ts is None:
        raise ArchiveError(f"empty data file: {path}")
    return {
        "bytes": size,
        "rows": rows,
        "first_timestamp_ms": first_ts,
        "first_timestamp_utc": ms_to_iso(first_ts),
        "last_timestamp_ms": last_ts,
        "last_timestamp_utc": ms_to_iso(last_ts),
        "sha256": digest.hexdigest(),
        "header_ok": header_ok,
    }


def load_source_manifest(source_dir: Path) -> dict[str, dict[str, str]]:
    manifest_csv = source_dir / "manifest.csv"
    if not manifest_csv.is_file():
        return {}
    with manifest_csv.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        return {row["month"]: row for row in reader if row.get("month")}


def discover_canonical_files(
    source_dir: Path, months: list[str]
) -> tuple[list[tuple[str, str, Path]], list[dict[str, Any]]]:
    if not source_dir.is_dir():
        raise ArchiveError(f"source directory not found: {source_dir}")
    if any(p.is_symlink() for p in source_dir.iterdir()):
        raise ArchiveError("symlinks are not allowed in the source directory")
    month_set = set(months)
    valid: list[tuple[str, str, Path]] = []
    excluded: list[dict[str, Any]] = []
    for month in months:
        for side in ("BID", "ASK"):
            name = f"XAUUSD_{month}_M1_{side}.csv"
            path = source_dir / name
            if not path.is_file():
                raise ArchiveError(f"missing canonical source file: {name}")
            if path.stat().st_size < 10_000:
                raise ArchiveError(f"source file is smaller than the minimum size: {name}")
            valid.append((month, side, path))
    for path in sorted(source_dir.iterdir(), key=lambda p: p.name):
        if path.is_file() and path.name.startswith("XAUUSD_") and "_M1_" in path.name and path.name.endswith(".csv"):
            match = FILE_RE.fullmatch(path.name)
            if match and match.group(1) in month_set:
                continue
            excluded.append(
                {
                    "file": path.name,
                    "bytes": path.stat().st_size,
                    "reason": "outside complete-month window or partial/variant file",
                }
            )
    return valid, excluded


def build_manifest(
    source_dir: Path,
    months: list[str],
    files: list[tuple[str, str, Path]],
) -> dict[str, Any]:
    source_manifest = load_source_manifest(source_dir)
    records: list[dict[str, Any]] = []
    for month, side, path in files:
        info = scan_csv(path)
        if side == "BID":
            if source_manifest:
                expected = source_manifest.get(month, {})
                if expected.get("bid_sha256") and expected["bid_sha256"] != info["sha256"]:
                    raise ArchiveError(f"source manifest SHA-256 mismatch for {path.name}")
                if expected.get("bid_size") and int(expected["bid_size"]) != info["bytes"]:
                    raise ArchiveError(f"source manifest size mismatch for {path.name}")
                if expected.get("bid_rows") and int(expected["bid_rows"]) != info["rows"]:
                    raise ArchiveError(f"source manifest row mismatch for {path.name}")
        else:
            if source_manifest:
                expected = source_manifest.get(month, {})
                if expected.get("ask_sha256") and expected["ask_sha256"] != info["sha256"]:
                    raise ArchiveError(f"source manifest SHA-256 mismatch for {path.name}")
                if expected.get("ask_size") and int(expected["ask_size"]) != info["bytes"]:
                    raise ArchiveError(f"source manifest size mismatch for {path.name}")
                if expected.get("ask_rows") and int(expected["ask_rows"]) != info["rows"]:
                    raise ArchiveError(f"source manifest row mismatch for {path.name}")
        sf_name = source_filename(side, month)
        records.append(
            {
                "path": f"{side.lower()}/{path.name}",
                "canonical_filename": path.name,
                "source_filename": sf_name,
                "side": side,
                "month": month,
                "bytes": info["bytes"],
                "rows": info["rows"],
                "first_timestamp_ms": info["first_timestamp_ms"],
                "first_timestamp_utc": info["first_timestamp_utc"],
                "last_timestamp_ms": info["last_timestamp_ms"],
                "last_timestamp_utc": info["last_timestamp_utc"],
                "sha256": info["sha256"],
            }
        )
    records.sort(key=lambda item: (item["side"], item["month"]))
    if len(records) != len(months) * 2:
        raise ArchiveError("file count does not match expected 2 files per month")
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    totals = {
        "files": len(records),
        "bid_files": sum(1 for r in records if r["side"] == "BID"),
        "ask_files": sum(1 for r in records if r["side"] == "ASK"),
        "rows_bid": sum(r["rows"] for r in records if r["side"] == "BID"),
        "rows_ask": sum(r["rows"] for r in records if r["side"] == "ASK"),
        "rows_total": sum(r["rows"] for r in records),
        "bytes_total": sum(r["bytes"] for r in records),
    }
    manifest: dict[str, Any] = {
        "schema_version": 1,
        "archive_name": ARCHIVE_NAME,
        "archive_root_directory": ARCHIVE_ROOT,
        "generated_utc": generated,
        "instrument": "XAUUSD",
        "provider": PROVIDER_INFO,
        "coverage": {
            "first_month": months[0],
            "last_month": months[-1],
            "months": len(months),
            "first_timestamp_utc": min(r["first_timestamp_utc"] for r in records),
            "last_timestamp_utc": max(r["last_timestamp_utc"] for r in records),
            "window_rule": "start inclusive, end exclusive; 2003-05 starts at 2003-05-05; 2026-12 partial excluded",
        },
        "totals": totals,
        "checksum_algorithm": "SHA-256",
        "files": records,
        "excluded_artifacts": EXCLUDED_ARTIFACTS,
        "release_review": RELEASE_REVIEW,
        "known_limitations": KNOWN_LIMITATIONS,
    }
    return manifest


def write_metadata_files(staging_root: Path, manifest: dict[str, Any]) -> dict[str, str]:
    manifest_json = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    (staging_root / "manifest.json").write_text(manifest_json, encoding="utf-8")

    csv_buffer = io.StringIO()
    fieldnames = [
        "path",
        "canonical_filename",
        "source_filename",
        "side",
        "month",
        "rows",
        "bytes",
        "first_timestamp_ms",
        "first_timestamp_utc",
        "last_timestamp_ms",
        "last_timestamp_utc",
        "sha256",
    ]
    writer = csv.DictWriter(csv_buffer, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for record in manifest["files"]:
        writer.writerow({key: record[key] for key in fieldnames})
    (staging_root / "manifest.csv").write_text(csv_buffer.getvalue(), encoding="utf-8")

    totals = manifest["totals"]
    coverage = manifest["coverage"]
    readme = f"""# XAUUSD_COMPLETE_DATA

Complete raw M1 BID/ASK source archive for XAUUSD.

- Source: Dukascopy XAU/USD via pinned dukascopy-node 1.52.0 (historical download).
- Time standard: UTC. Timestamps are Unix epoch milliseconds in the `timestamp` column.
- Columns: timestamp,open,high,low,close,volume. BID and ASK are separate files.
- Coverage: {coverage['first_month']} through {coverage['last_month']} ({coverage['months']} calendar months).
- First timestamp: {coverage['first_timestamp_utc']}
- Last timestamp: {coverage['last_timestamp_utc']}
- Files: {totals['files']} CSV files ({totals['bid_files']} BID + {totals['ask_files']} ASK).
- Rows: {totals['rows_bid']} BID + {totals['rows_ask']} ASK = {totals['rows_total']} rows.
- Raw CSV bytes: {totals['bytes_total']} bytes.

## Layout

- `bid/XAUUSD_YYYY-MM_M1_BID.csv`
- `ask/XAUUSD_YYYY-MM_M1_ASK.csv`
- `manifest.json` - full machine-readable manifest with every file's byte size, row count, UTC range, SHA-256 and source filename.
- `manifest.csv` - flat CSV version of the file list.
- `SHA256SUMS.txt` - SHA-256 checksums of all archive files except SHA256SUMS.txt itself.

## Integrity check after extraction

Run from the archive root:

    sha256sum -c SHA256SUMS.txt

## Exclusions and caveats

- December 2026 is partial (5 ASK-only timestamps) and is not included. The completed window ends 2026-11.
- Duplicate monthly bundles, quarantine Releases, the invalid 2025-01 977-byte sample, and the uncertified data/corrected candidate are not included.
- No candle was inserted, forward-filled, or synthesized; observed gaps remain gaps.
- Known gap and volume-semantics limitations are listed in `manifest.json` under `known_limitations`.
- This archive is a raw-data archive. It is not a claim that every derived timeframe or backtest is certified.
"""
    (staging_root / "README.md").write_text(readme, encoding="utf-8")

    sum_lines: list[str] = []
    for record in sorted(manifest["files"], key=lambda r: r["path"]):
        sum_lines.append(f"{record['sha256']}  {record['path']}")
    for name in ("README.md", "manifest.json", "manifest.csv"):
        sum_lines.append(f"{sha256_file(staging_root / name)}  {name}")
    (staging_root / "SHA256SUMS.txt").write_text("\n".join(sum_lines) + "\n", encoding="utf-8")
    return {
        "manifest.json": sha256_file(staging_root / "manifest.json"),
        "manifest.csv": sha256_file(staging_root / "manifest.csv"),
        "README.md": sha256_file(staging_root / "README.md"),
        "SHA256SUMS.txt": sha256_file(staging_root / "SHA256SUMS.txt"),
    }


def tar_add_bytes(tar: tarfile.TarFile, arcname: str, data: bytes) -> None:
    info = tarfile.TarInfo(arcname)
    info.size = len(data)
    info.mtime = 0
    info.mode = 0o644
    info.uid = 0
    info.gid = 0
    info.uname = ""
    info.gname = ""
    tar.addfile(info, io.BytesIO(data))


def tar_add_file(tar: tarfile.TarFile, path: Path, arcname: str) -> None:
    info = tarfile.TarInfo(arcname)
    info.size = path.stat().st_size
    info.mtime = 0
    info.mode = 0o644
    info.uid = 0
    info.gid = 0
    info.uname = ""
    info.gname = ""
    with path.open("rb") as stream:
        tar.addfile(info, stream)


def cmd_build(args: argparse.Namespace) -> int:
    source_dir = args.source_dir.resolve()
    output = args.output.resolve()
    if output.exists():
        raise ArchiveError(f"refusing to overwrite existing archive: {output}")
    months = month_list(args.start_month, args.end_month)
    files, excluded_m1 = discover_canonical_files(source_dir, months)
    manifest = build_manifest(source_dir, months, files)
    if excluded_m1:
        manifest["excluded_artifacts"] = manifest["excluded_artifacts"] + [
            {"path": f"data/output/xauusd_all/{item['file']}", "classification": "OUTSIDE_COMPLETE_WINDOW", **item}
            for item in excluded_m1
        ]

    output.parent.mkdir(parents=True, exist_ok=True)
    staging_parent = Path(tempfile.mkdtemp(prefix=".xauusd_archive_stage_", dir=str(output.parent)))
    staging_root = staging_parent / ARCHIVE_ROOT
    staging_root.mkdir()
    try:
        metadata_hashes = write_metadata_files(staging_root, manifest)
        temp_archive = output.parent / (output.name + ".tmp")
        if temp_archive.exists():
            temp_archive.unlink()
        try:
            with temp_archive.open("wb") as raw:
                with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as gz:
                    with tarfile.open(fileobj=gz, mode="w", format=tarfile.GNU_FORMAT) as tar:
                        for name in ("README.md", "manifest.json", "manifest.csv", "SHA256SUMS.txt"):
                            tar_add_bytes(tar, f"{ARCHIVE_ROOT}/{name}", (staging_root / name).read_bytes())
                        for record in manifest["files"]:
                            path = source_dir / record["canonical_filename"]
                            tar_add_file(tar, path, f"{ARCHIVE_ROOT}/{record['path']}")
            os.replace(temp_archive, output)
        except Exception:
            if temp_archive.exists():
                temp_archive.unlink()
            raise
    finally:
        shutil.rmtree(staging_parent, ignore_errors=True)

    archive_bytes = output.stat().st_size
    archive_sha = sha256_file(output)
    sidecar = output.with_name(output.name + ".sha256")
    sidecar.write_text(f"{archive_sha}  {output.name}\n", encoding="utf-8")

    report = {
        "status": "BUILT",
        "generated_utc": manifest["generated_utc"],
        "archive_path": str(output),
        "archive_name": output.name,
        "archive_bytes": archive_bytes,
        "archive_sha256": archive_sha,
        "sidecar_path": str(sidecar),
        "source_dir": str(source_dir),
        "coverage": manifest["coverage"],
        "totals": manifest["totals"],
        "metadata_sha256": metadata_hashes,
        "manifest_file_count": len(manifest["files"]),
        "known_limitations": KNOWN_LIMITATIONS,
    }
    if args.manifest_out:
        manifest_path = Path(args.manifest_out)
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        report["manifest_out"] = str(manifest_path.resolve())
    if args.report_out:
        report_path = Path(args.report_out)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def parse_sha256sums(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, sep, name = line.partition("  ")
        if not sep:
            raise ArchiveError(f"malformed SHA256SUMS line: {line!r}")
        entries[name] = digest
    return entries


def cmd_verify(args: argparse.Namespace) -> int:
    archive = args.archive.resolve()
    source_dir = args.source_dir.resolve()
    if not archive.is_file():
        raise ArchiveError(f"archive not found: {archive}")
    errors: list[str] = []
    checks: dict[str, Any] = {}

    archive_bytes = archive.stat().st_size
    archive_sha = sha256_file(archive)
    sidecar = archive.with_name(archive.name + ".sha256")
    sidecar_sha = None
    if sidecar.is_file():
        sidecar_sha = sidecar.read_text(encoding="utf-8").split()[0]
    checks["archive_sha256"] = archive_sha
    checks["archive_bytes"] = archive_bytes
    checks["sidecar_sha256_match"] = sidecar_sha == archive_sha if sidecar_sha else None
    if sidecar_sha is not None and sidecar_sha != archive_sha:
        errors.append("archive SHA-256 does not match sidecar")

    if args.extract_dir:
        extract_dir = Path(args.extract_dir).resolve()
        if extract_dir.exists() and any(extract_dir.iterdir()):
            raise ArchiveError(f"extract directory must be empty or absent: {extract_dir}")
        extract_dir.mkdir(parents=True, exist_ok=True)
        cleanup_extract = False
    else:
        extract_dir = Path(tempfile.mkdtemp(prefix=".xauusd_verify_extract_", dir=str(archive.parent)))
        cleanup_extract = True

    try:
        with tarfile.open(archive, "r:gz") as tar:
            members = tar.getmembers()
            bad = []
            for member in members:
                name = member.name
                if name.startswith("/") or ".." in Path(name).parts:
                    bad.append(name)
                elif not (name == ARCHIVE_ROOT or name.startswith(ARCHIVE_ROOT + "/")):
                    bad.append(name)
                if member.issym() or member.islnk() or member.isdev():
                    bad.append(name)
            if bad:
                raise ArchiveError(f"unsafe or unexpected archive members: {bad[:10]}")
            if hasattr(tarfile, "data_filter"):
                tar.extractall(path=extract_dir, filter="data")
            else:
                tar.extractall(path=extract_dir)
        root = extract_dir / ARCHIVE_ROOT
        if not root.is_dir():
            raise ArchiveError("archive root directory is missing after extraction")

        manifest_path = root / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        sums_path = root / "SHA256SUMS.txt"
        sums = parse_sha256sums(sums_path)

        expected_rel = {
            "README.md",
            "manifest.json",
            "manifest.csv",
            "SHA256SUMS.txt",
        } | {r["path"] for r in manifest["files"]}
        actual_rel = {
            p.relative_to(root).as_posix()
            for p in root.rglob("*")
            if p.is_file()
        }
        missing = sorted(expected_rel - actual_rel)
        extra = sorted(actual_rel - expected_rel)
        checks["extracted_file_count"] = len(actual_rel)
        checks["missing_extracted_files"] = missing
        checks["unexpected_extracted_files"] = extra
        if missing:
            errors.append(f"missing extracted files: {missing[:5]}")
        if extra:
            errors.append(f"unexpected extracted files: {extra[:5]}")

        # Verify metadata files and SHA256SUMS coverage.
        metadata_ok = True
        for rel in ("README.md", "manifest.json", "manifest.csv"):
            actual_hash = sha256_file(root / rel)
            expected_hash = sums.get(rel)
            if expected_hash != actual_hash:
                metadata_ok = False
                errors.append(f"metadata checksum mismatch: {rel}")
        checks["metadata_checksums_ok"] = metadata_ok
        sums_data_files = {k: v for k, v in sums.items() if k not in ("README.md", "manifest.json", "manifest.csv", "SHA256SUMS.txt")}
        checks["sha256sums_data_entries"] = len(sums_data_files)
        if len(sums_data_files) != len(manifest["files"]):
            errors.append("SHA256SUMS data entry count differs from manifest file count")

        source_manifest = load_source_manifest(source_dir)
        by_month_side: dict[str, dict[str, dict[str, Any]]] = {}
        verified_files = 0
        rows_bid = 0
        rows_ask = 0
        bytes_verified = 0
        source_hash_matches = 0
        source_row_matches = 0

        records_by_key = {(r["month"], r["side"]): r for r in manifest["files"]}
        months = sorted({r["month"] for r in manifest["files"]})
        for month in months:
            month_ts: dict[str, list[int]] = {}
            for side in ("BID", "ASK"):
                record = records_by_key[(month, side)]
                rel = record["path"]
                if rel not in sums_data_files:
                    errors.append(f"missing SHA256SUMS entry: {rel}")
                extracted_path = root / rel
                if not extracted_path.is_file():
                    errors.append(f"missing data file after extraction: {rel}")
                    continue
                info = scan_csv(extracted_path)
                if info["sha256"] != record["sha256"]:
                    errors.append(f"extracted SHA-256 differs from manifest: {rel}")
                if info["bytes"] != record["bytes"]:
                    errors.append(f"extracted size differs from manifest: {rel}")
                if info["rows"] != record["rows"]:
                    errors.append(f"extracted row count differs from manifest: {rel}")
                if info["first_timestamp_ms"] != record["first_timestamp_ms"] or info["last_timestamp_ms"] != record["last_timestamp_ms"]:
                    errors.append(f"extracted time range differs from manifest: {rel}")
                if sums_data_files.get(rel) != info["sha256"]:
                    errors.append(f"extracted SHA-256 differs from SHA256SUMS: {rel}")
                source_path = source_dir / record["canonical_filename"]
                if not source_path.is_file():
                    errors.append(f"original source file missing: {record['canonical_filename']}")
                else:
                    source_hash = sha256_file(source_path)
                    if source_hash == info["sha256"]:
                        source_hash_matches += 1
                    else:
                        errors.append(f"extracted SHA-256 differs from original source: {rel}")
                expected_manifest_row = source_manifest.get(month, {})
                expected_rows_key = "bid_rows" if side == "BID" else "ask_rows"
                if expected_manifest_row and expected_manifest_row.get(expected_rows_key):
                    if int(expected_manifest_row[expected_rows_key]) == info["rows"]:
                        source_row_matches += 1
                    else:
                        errors.append(f"extracted row count differs from canonical manifest: {rel}")
                month_ts[side] = []
                with extracted_path.open("rb") as stream:
                    stream.readline()
                    for line in stream:
                        if line.strip():
                            month_ts[side].append(int(line.split(b",", 1)[0]))
                if side == "BID":
                    rows_bid += info["rows"]
                else:
                    rows_ask += info["rows"]
                bytes_verified += info["bytes"]
                verified_files += 1
            if month_ts.get("BID") != month_ts.get("ASK"):
                errors.append(f"BID/ASK timestamps differ after extraction: {month}")

        checks["files_verified"] = verified_files
        checks["rows_bid_verified"] = rows_bid
        checks["rows_ask_verified"] = rows_ask
        checks["rows_total_verified"] = rows_bid + rows_ask
        checks["bytes_verified"] = bytes_verified
        checks["source_hash_matches"] = source_hash_matches
        checks["source_row_matches"] = source_row_matches
        checks["month_count"] = len(months)
        checks["bid_ask_timestamp_parity_months_checked"] = len(months)
        checks["manifest_totals"] = manifest["totals"]
        checks["coverage"] = manifest["coverage"]
        if verified_files != manifest["totals"]["files"]:
            errors.append("verified file count differs from manifest totals")
        if rows_bid != manifest["totals"]["rows_bid"] or rows_ask != manifest["totals"]["rows_ask"]:
            errors.append("verified row totals differ from manifest totals")
        if bytes_verified != manifest["totals"]["bytes_total"]:
            errors.append("verified byte total differs from manifest totals")
        if source_hash_matches != verified_files:
            errors.append("not all extracted files matched original source hashes")
        if source_row_matches != verified_files:
            errors.append("not all extracted row counts matched canonical source manifest rows")

        report = {
            "status": "PASS" if not errors else "FAIL",
            "verified_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive_path": str(archive),
            "archive_bytes": archive_bytes,
            "archive_sha256": archive_sha,
            "source_dir": str(source_dir),
            "checks": checks,
            "errors": errors,
        }
        if args.report_out:
            report_path = Path(args.report_out)
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if not errors else 1
    finally:
        if cleanup_extract:
            shutil.rmtree(extract_dir, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="Build the archive and manifest from canonical raw M1 CSVs")
    build.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE)
    build.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    build.add_argument("--start-month", default=DEFAULT_START_MONTH)
    build.add_argument("--end-month", default=DEFAULT_END_MONTH)
    build.add_argument("--manifest-out", type=Path, default=None)
    build.add_argument("--report-out", type=Path, default=None)
    build.set_defaults(func=cmd_build)

    verify = sub.add_parser("verify", help="Extract and verify the archive against manifest and original source")
    verify.add_argument("--archive", type=Path, required=True)
    verify.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE)
    verify.add_argument("--extract-dir", type=Path, default=None)
    verify.add_argument("--report-out", type=Path, default=None)
    verify.set_defaults(func=cmd_verify)

    args = parser.parse_args()
    try:
        return args.func(args)
    except ArchiveError as exc:
        print(f"ERROR: {exc}", file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

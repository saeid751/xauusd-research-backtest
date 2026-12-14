#!/usr/bin/env python3
"""Copy the verified XAUUSD archive into an independent storage tree.

The source archive `data/output/xauusd_all/` is only read. Files are hard-linked
when the filesystem allows it (same bytes, same inode, no extra disk use) and
copied otherwise. No file is renamed: only the directory placement changes, so a
file keeps its exact name and bytes.

The script writes MANIFEST.json (path, size, SHA-256, kind, timeframe, side,
period, status) and README.md, then re-hashes every placed file and compares the
result with the audit run that verified the source.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

SRC = Path("data/output/xauusd_all")
DEST = Path("storage/xauusd/verified_archive/2026-12-15")
RUN = Path("reports/xauusd_m1_correction_audit/run_20261214T213756Z")
RUN_FILES = [
    "FINAL_REPORT.md", "artifacts_manifest.json", "audit.md", "derived_register.json",
    "evidence_search.json", "gaps_all.json", "gaps_over_one_day.json",
    "gaps_unresolved.json", "inventory.json", "per_file.json",
    "readback_verification.json", "sha256_manifest.json", "source_integrity.json",
    "summary.json",
]
POINTER_FILES = ["LATEST_RUN.json", "RUN_NOTES.md"]
RUN_PARENT = RUN.parent

MONTH_FILE = re.compile(
    r"^XAUUSD_(?P<month>\d{4}-\d{2})_(?P<tf>M1|M5|M15|H1|H4|D1|W1|MN1)"
    r"_(?P<side>BID|ASK)(?P<partial>_PARTIAL)?\.(?P<ext>csv|parquet)$"
)
BUNDLE_FILE = re.compile(r"^xauusd-(?P<month>\d{4}-\d{2})(?P<ten>-ten_year)?\.tar\.gz$")

METADATA_FILES = {
    "manifest.json", "manifest.csv", "qc_report.json", "qc_report.csv",
    "file_hashes.json", "final_report.md", "xauusd_timeframe_build_manifest.json",
    "dec_2026_partial.json", "dec_2026_partial.csv",
}

METADATA_NOTES = {
    "file_hashes.json": "archive's own hash list; covers 697 entries and no parquet file, so it does not cover the derived layer",
    "final_report.md": "archive's own report; its recorded SHA-256 does not match the file on disk",
    "manifest.json": "archive's own manifest; lists 283 months and does not include the partial period 2026-12",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def classify(name: str) -> dict:
    """Return placement and metadata for one source file name."""
    match = MONTH_FILE.match(name)
    if match:
        month, tf, side, partial, ext = match.group("month", "tf", "side", "partial", "ext")
        partial = bool(partial)
        notes = []
        if ext == "csv" and tf == "M1":
            rel = f"raw/M1/{side}/{name}"
            kind = "m1_candle_csv"
        elif ext == "parquet" and tf != "M1":
            rel = f"derived/{tf}/{side}/{name}"
            kind = f"derived_{tf.lower()}_parquet"
        else:
            raise ValueError(f"unexpected combination in file name: {name}")
        if partial:
            status = "present_partial_variant"
            notes.append("second 2026-12 copy; bytes differ from the regular 2026-12 file")
        elif month == "2026-12":
            status = "present_partial_period"
            notes.append("2026-12 is an incomplete month (partial period)")
        else:
            status = "present"
        return {
            "dest": rel, "kind": kind, "timeframe": tf, "side": side,
            "period": month, "status": status, "notes": notes,
        }

    bundle = BUNDLE_FILE.match(name)
    if bundle:
        month = bundle.group("month")
        return {
            "dest": f"raw/monthly_bundles/{name}", "kind": "monthly_extraction_bundle_tar_gz",
            "timeframe": "M1", "side": "BID+ASK", "period": month,
            "status": "present_partial_period" if month == "2026-12" else "present",
            "notes": ["original monthly tar.gz bundle (bid/ask CSV plus manifest inside); bytes kept as-is"],
        }

    if name in METADATA_FILES:
        note = METADATA_NOTES.get(name, "archive-level metadata, carried as-is")
        return {
            "dest": f"archive_metadata/{name}", "kind": "archive_metadata",
            "timeframe": "n/a", "side": "n/a", "period": "archive_level",
            "status": "present_with_known_defect" if name in METADATA_NOTES else "present",
            "notes": [note] if note else [],
        }
    raise ValueError(f"unclassified source file: {name}")


def place(src: Path, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        raise FileExistsError(f"refusing to overwrite: {dest}")
    try:
        os.link(src, dest)
        return "hardlink"
    except OSError:
        shutil.copy2(src, dest)
        return "copy"


def load_run_hashes() -> dict[str, str]:
    data = json.loads((RUN / "sha256_manifest.json").read_text(encoding="utf-8"))
    entries = data["entries"] if isinstance(data, dict) else data
    hashes = {}
    for entry in entries:
        name = entry.get("name") or Path(entry.get("path", "")).name
        value = entry.get("sha256")
        if name and value:
            hashes[name] = value
    return hashes


def main() -> int:
    if not SRC.is_dir():
        raise SystemExit(f"source directory missing: {SRC}")
    if not RUN.is_dir():
        raise SystemExit(f"audit run directory missing: {RUN}")
    if DEST.exists():
        raise SystemExit(f"destination already exists, refusing to rebuild: {DEST}")

    source_files = sorted(p for p in SRC.iterdir() if p.is_file())
    nested = [p.name for p in SRC.iterdir() if p.is_dir()]
    empty = [p.name for p in source_files if p.stat().st_size == 0]
    if nested or empty:
        raise SystemExit(f"source is not a clean flat directory: nested={nested} empty={empty}")

    plan = []
    for src in source_files:
        info = classify(src.name)
        plan.append((src, info))

    methods = {"hardlink": 0, "copy": 0}
    files = []
    for src, info in plan:
        dest = DEST / info["dest"]
        methods[place(src, dest)] += 1
        files.append({
            "path": str(dest.relative_to(DEST)),
            "source_file": src.name,
            "size_bytes": src.stat().st_size,
            "sha256": sha256_file(dest),
            "kind": info["kind"],
            "timeframe": info["timeframe"],
            "side": info["side"],
            "period": info["period"],
            "status": info["status"],
            "notes": info["notes"],
        })

    # Audit reports and pointer files.
    report_entries = []
    for name in RUN_FILES:
        src = RUN / name
        dest = DEST / "reports" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        methods[place(src, dest)] += 1
        report_entries.append({
            "path": f"reports/{name}", "source_file": f"{RUN}/{name}",
            "size_bytes": src.stat().st_size, "sha256": sha256_file(dest),
            "kind": "audit_artifact", "timeframe": "n/a", "side": "n/a",
            "period": "audit_run_20261214T213756Z", "status": "present", "notes": [],
        })
    for name in POINTER_FILES:
        src = RUN_PARENT / name
        dest = DEST / "reports" / name
        methods[place(src, dest)] += 1
        report_entries.append({
            "path": f"reports/{name}", "source_file": f"{RUN_PARENT}/{name}",
            "size_bytes": src.stat().st_size, "sha256": sha256_file(dest),
            "kind": "audit_pointer", "timeframe": "n/a", "side": "n/a",
            "period": "audit_run_20261214T213756Z", "status": "present", "notes": [],
        })

    # Compare the placed bytes with the audit run's own hash list.
    wanted = load_run_hashes()
    mismatched = [f["source_file"] for f in files if wanted.get(f["source_file"]) != f["sha256"]]
    uncovered = [f["source_file"] for f in files if f["source_file"] not in wanted]
    if mismatched:
        raise SystemExit(f"placed bytes differ from the audit run hashes: {mismatched[:10]}")

    summary = json.loads((RUN / "summary.json").read_text(encoding="utf-8"))
    derived = json.loads((RUN / "derived_register.json").read_text(encoding="utf-8"))
    missing = [
        {
            "expected_filename": e["expected_filename"],
            "month": e["month"],
            "timeframe": e["timeframe"],
            "side": e["side"],
            "status": "missing_not_created",
            "note": "no file was created to stand in for this missing derived file",
        }
        for e in derived["entries"] if not e.get("present")
    ]

    payload = files + report_entries
    manifest = {
        "schema_version": 1,
        "archive_id": "xauusd-verified-archive-2026-12-15",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "storage_path": str(DEST),
        "source": {
            "directory": str(SRC),
            "audit_run": str(RUN),
            "audit_run_id": summary["run_id"],
            "file_count": len(source_files),
            "total_bytes": sum(p.stat().st_size for p in source_files),
        },
        "layout_note": (
            "The source is one flat directory. Placement follows the file type: M1 CSV under "
            "raw/M1/<side>/, derived parquet under derived/<timeframe>/<side>/, monthly tar.gz "
            "bundles under raw/monthly_bundles/, archive-level metadata under archive_metadata/. "
            "File names and bytes are unchanged. MN1 exists in the data and is kept even though "
            "the proposed layout did not list it."
        ),
        "copy_method": methods,
        "verification": {
            "placed_payload_files": len(payload),
            "source_files": len(source_files),
            "report_files": len(report_entries),
            "sha256_matches_audit_run": len(files) - len(uncovered),
            "sha256_mismatches": mismatched,
            "files_not_covered_by_audit_run": uncovered,
            "zero_byte_files": [],
            "nested_directories_in_source": [],
        },
        "qa": {
            "verdict_structural": summary["verdict"]["structural"],
            "verdict_temporal_completeness": summary["verdict"]["temporal_completeness"],
            "verdict_overall": summary["verdict"]["overall"],
            "m1_rows_bid": summary["structural"]["total_rows_bid"],
            "m1_rows_ask": summary["structural"]["total_rows_ask"],
            "gaps_total": summary["temporal"]["total_gaps"],
            "gaps_unresolved_no_evidence": summary["temporal"]["gaps_by_classification"]["unresolved_no_evidence"],
            "missing_minutes_unresolved": summary["temporal"]["missing_minutes_unresolved"],
            "months_with_unresolved_gaps": summary["temporal"]["months_with_unresolved_gaps"],
            "derived_expected": summary["derived_register_summary"]["expected_files"],
            "derived_present": summary["derived_register_summary"]["present_files"],
            "derived_missing": summary["derived_register_summary"]["missing_files"],
            "coverage_expected": "2003-05 .. 2026-11 full months",
            "partial_period": "2026-12 (not a full month)",
            "not_claimed": "This archive is not complete and not gap free.",
        },
        "self_exclusion": {
            "files": ["MANIFEST.json", "README.md"],
            "reason": "a file cannot record its own SHA-256; these two files are covered by the git commit that stores them",
        },
        "files": payload,
        "expected_missing": missing,
    }
    (DEST / "MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    month_set = {f["period"] for f in files if f["kind"] == "m1_candle_csv"}
    tf_present = {}
    for f in files:
        if f["kind"].startswith("derived_"):
            tf_present[f["timeframe"]] = tf_present.get(f["timeframe"], 0) + 1

    readme = f"""# XAUUSD verified archive (2026-12-15)

This folder is a byte-exact copy of the audited XAUUSD archive. Only the folder
placement is new. No file was renamed, edited or re-created.

## Where the data comes from

- Source in the Freebuff workspace: `{SRC}`
- Audit run that verified it: `{RUN}` (run id `{summary['run_id']}`)
- The source tree is read only. The audit hashed all 4650 files before and after
  its work and found no change (`reports/source_integrity.json`).

## Coverage

- M1 BID/ASK CSV: {len(month_set)} months, 2003-05 to 2026-12
- Full months expected: 2003-05 to 2026-11 (283 months). All are present.
- 2026-12 is a **partial period**. It is present, and it is not a full month.
- M1 rows: {summary['structural']['total_rows_bid']:,} BID and
  {summary['structural']['total_rows_ask']:,} ASK.
- Derived parquet: {summary['derived_register_summary']['present_files']} files for
  7 timeframes (M5, M15, H1, H4, D1, W1, MN1), each side separate.
  Files per timeframe: {json.dumps(tf_present, sort_keys=True)}

## Folder layout

```
raw/M1/BID/                  M1 BID candles, one CSV per month
raw/M1/ASK/                  M1 ASK candles, one CSV per month
raw/monthly_bundles/         original monthly tar.gz bundles (bid/ask CSV + manifest inside)
derived/M5/BID/ ...          derived candles, one parquet per month and side
derived/M15/  M15, H1, H4, D1, W1, MN1 follow the same pattern
archive_metadata/            the archive's own manifest, QC report and hash list
reports/                     the audit run artifacts plus LATEST_RUN.json and RUN_NOTES.md
MANIFEST.json                path, size, SHA-256, kind, period and status of every file
```

The proposed layout had no `MN1` node and no place for the tar.gz bundles or the
archive-level metadata. Those three items are kept under their own nodes. The
layout note in `MANIFEST.json` records this.

## How the data was extracted

The project extracted Dukascopy M1 bid and ask candles per month and wrote them
as CSV, with one file per month and side. Timestamps are epoch milliseconds.
Derived timeframes were built from those M1 candles and stored as parquet. This
copy step did not download or re-extract anything.

## QA status

| Check | Result |
|---|---|
| Structural (records, timestamps, order, OHLC, BID/ASK parity, spread) | {summary['verdict']['structural']} |
| Temporal completeness | {summary['verdict']['temporal_completeness']} |
| Overall | {summary['verdict']['overall']} |

The archive is **not** complete and **not** free of gaps.

- Gaps found: {summary['temporal']['total_gaps']}
- Gaps with no evidence: {summary['temporal']['gaps_by_classification']['unresolved_no_evidence']}
  ({summary['temporal']['missing_minutes_unresolved']} missing minutes) in
  {len(summary['temporal']['months_with_unresolved_gaps'])} months:
  {", ".join(summary['temporal']['months_with_unresolved_gaps'])}
- Those gaps keep the label `unresolved_no_evidence`. No holiday label and no
  extraction-error label is applied to them. See `reports/gaps_unresolved.json`.
- The 2003-08-04 stop of 7.8 hours has no record in the repository.

## Missing derived files

{summary['derived_register_summary']['missing_files']} expected derived parquet files do not
exist: 12 for 2015-07 and 14 for 2026-12. `MANIFEST.json` lists each expected
filename under `expected_missing`. No empty file was created for any of them.

## Limits and known defects

- 2026-12 is partial. It is not a full month.
- `archive_metadata/file_hashes.json` lists 697 entries and no parquet file.
- `archive_metadata/final_report.md` records a SHA-256 that does not match the file on disk.
- `archive_metadata/manifest.json` lists 283 months and does not include 2026-12.
- The two `2026-12 ... _PARTIAL.csv` files are variants, not byte copies of the
  regular 2026-12 files.
- This archive is research data. It is not a trading signal and not a promise of
  completeness.

## How to check a file

```bash
sha256sum -c SHA256SUMS.txt      # not shipped; use MANIFEST.json instead
python3 - <<'PY'
import json, hashlib, pathlib
root = pathlib.Path(".")
manifest = json.loads((root / "MANIFEST.json").read_text())
bad = []
for item in manifest["files"]:
    data = (root / item["path"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        bad.append(item["path"])
print("checked", len(manifest["files"]), "mismatch", bad)
PY
```
"""
    (DEST / "README.md").write_text(readme, encoding="utf-8")

    result = {
        "destination": str(DEST),
        "placed_payload_files": len(payload),
        "source_files": len(source_files),
        "report_files": len(report_entries),
        "payload_bytes": sum(f["size_bytes"] for f in payload),
        "expected_missing": len(missing),
        "copy_method": methods,
        "sha256_mismatches": mismatched,
        "uncovered": uncovered,
    }
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Stage the flat M1 archive plus the derived timeframes into one flat folder.

Copies, never moves or rewrites, source files. Refuses to run when the staging
folder already exists, when either input folder is not flat, or when a copied
file's SHA-256 differs from its source.
"""
from pathlib import Path
import csv
import hashlib
import json
import shutil
import sys

SOURCE = Path("data/output/xauusd_all")
TIMEFRAMES = Path("data/processed/xauusd_timeframes")
TIMEFRAME_CSV = Path("reports/validation/timeframe_outputs.csv")
STAGE = Path("data/output/xauusd_kaggle_stage")


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def flat_files(folder):
    if not folder.is_dir():
        raise RuntimeError(f"Folder not found: {folder}")
    entries = list(folder.iterdir())
    nested = [p.name for p in entries if p.is_dir()]
    symlinks = [p.name for p in entries if p.is_symlink()]
    files = [p for p in entries if p.is_file()]
    zero = [p.name for p in files if p.stat().st_size == 0]
    if nested or symlinks or zero:
        raise RuntimeError(
            f"Invalid flat folder {folder}: "
            f"nested={nested[:10]}, symlinks={symlinks[:10]}, "
            f"zero_byte={zero[:10]}"
        )
    return files


source_files = flat_files(SOURCE)
timeframe_files = flat_files(TIMEFRAMES)

with TIMEFRAME_CSV.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

expected = {}
for row in rows:
    name = Path(row["file"]).name
    if name in expected:
        raise RuntimeError(f"Duplicate filename in timeframe manifest: {name}")
    expected[name] = row["sha256"]

actual_names = {p.name for p in timeframe_files}
missing = sorted(set(expected) - actual_names)
extra = sorted(actual_names - set(expected))

if missing or extra:
    raise RuntimeError(
        f"Timeframe inventory mismatch: missing={missing[:20]}, extra={extra[:20]}"
    )

for p in timeframe_files:
    if sha256(p) != expected[p.name]:
        raise RuntimeError(f"Timeframe SHA256 mismatch: {p.name}")

if STAGE.exists():
    raise RuntimeError(
        f"Staging folder already exists; refusing to overwrite: {STAGE}"
    )

# Detect filename collisions before copying anything.
source_by_name = {p.name: p for p in source_files}
timeframe_by_name = {p.name: p for p in timeframe_files}
collisions = sorted(set(source_by_name) & set(timeframe_by_name))

for name in collisions:
    if sha256(source_by_name[name]) != sha256(timeframe_by_name[name]):
        raise RuntimeError(f"Different files share the same name: {name}")

STAGE.mkdir(parents=True)

copied = {}
for group in (source_files, timeframe_files):
    for src in group:
        dst = STAGE / src.name
        if dst.exists():
            if sha256(dst) != sha256(src):
                raise RuntimeError(f"Staging collision: {src.name}")
            continue
        shutil.copy2(src, dst)
        if sha256(src) != sha256(dst):
            raise RuntimeError(f"Copy verification failed: {src.name}")
        copied[src.name] = {
            "size": dst.stat().st_size,
            "sha256": sha256(dst),
        }

inventory = {
    "source_file_count": len(source_files),
    "timeframe_file_count": len(timeframe_files),
    "identical_name_collisions": collisions,
    "staged_file_count": len(copied),
    "total_bytes": sum(x["size"] for x in copied.values()),
    "files": copied,
}

(STAGE / "transfer_inventory.json").write_text(
    json.dumps(inventory, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)

print(json.dumps({
    "status": "STAGING_VERIFIED",
    "source_files": len(source_files),
    "timeframe_files": len(timeframe_files),
    "identical_collisions_skipped": len(collisions),
    "staged_files_including_inventory": len(copied) + 1,
    "staged_bytes": inventory["total_bytes"],
    "staging_directory": str(STAGE),
}, indent=2, ensure_ascii=False))

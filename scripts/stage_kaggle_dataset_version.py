#!/usr/bin/env python3
"""Stage the verified archive for one Kaggle dataset version.

The staging folder holds hard links to the source files, so the bytes are the
same and no disk space is used twice. Archive files get a `.bin` suffix so
Kaggle does not unpack them; the mapping is recorded in TRANSFER_MANIFEST.json.

Nothing is uploaded here. The upload is a separate, explicit command.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

SRC = Path("data/output/xauusd_all")
STAGE = Path("data/kaggle_dataset_v6")
RUN = Path("reports/xauusd_m1_correction_audit/run_20261214T213756Z")
DATASET_ID = "kbpl751/xauusd-historical-archive-20261210"
ARCHIVE_SUFFIXES = (".tar.gz", ".tgz", ".zip", ".tar")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def guarded(name: str) -> str:
    return f"{name}.bin" if name.lower().endswith(ARCHIVE_SUFFIXES) else name


def main() -> int:
    if STAGE.exists():
        raise SystemExit(f"staging folder already exists: {STAGE}")
    files = sorted(p for p in SRC.iterdir() if p.is_file())
    if not files:
        raise SystemExit("source archive is empty")
    STAGE.mkdir(parents=True)

    entries = []
    methods = {"hardlink": 0, "copy": 0}
    for src in files:
        remote = guarded(src.name)
        dest = STAGE / remote
        try:
            os.link(src, dest)
            methods["hardlink"] += 1
        except OSError:
            shutil.copy2(src, dest)
            methods["copy"] += 1
        entries.append({
            "source_name": src.name,
            "remote_name": remote,
            "size": src.stat().st_size,
            "sha256": sha256_file(dest),
        })

    manifest = {
        "schema_version": 1,
        "dataset": DATASET_ID,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_dir": str(SRC),
        "audit_run": str(RUN),
        "file_count": len(entries),
        "total_bytes": sum(e["size"] for e in entries),
        "archive_guard_note": "archive names get a .bin suffix so Kaggle keeps the bytes as one file",
        "guarded_count": sum(1 for e in entries if e["remote_name"] != e["source_name"]),
        "note": "Hashes cover the original source files; this manifest does not hash itself.",
        "files": entries,
    }
    (STAGE / "TRANSFER_MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    metadata = {
        "title": "XAUUSD Historical Archive",
        "id": DATASET_ID,
        "subtitle": "XAUUSD M1 BID/ASK 2003-05..2026-11 plus derived timeframes and QC",
        "licenses": [{"name": "CC0-1.0"}],
        "keywords": ["xauusd", "gold", "market-data", "m1", "bid-ask", "dukascopy"],
        "description": (
            "XAUUSD M1 BID and ASK candles from Dukascopy, one CSV per month and side, "
            "plus derived M5, M15, H1, H4, D1, W1 and MN1 parquet files.\n\n"
            "Coverage: 2003-05 to 2026-11 full months (283 months). 2026-12 is a partial "
            "period and is labelled as such.\n\n"
            "QA: structural checks PASS (10,377,230 M1 rows per side, no invalid or duplicate "
            "timestamps, no OHLC errors, BID/ASK parity). Temporal completeness is INCOMPLETE: "
            "3062 gaps, of which 118 (1210 missing minutes) have no evidence and stay labelled "
            "unresolved_no_evidence. 26 derived parquet files are missing (12 for 2015-07, "
            "14 for 2026-12) and are listed in the audit register. This archive is not complete "
            "and not gap free.\n\n"
            "Files are flat at the dataset root. Archive files carry a .bin suffix so Kaggle "
            "keeps the original bytes; TRANSFER_MANIFEST.json maps each remote name to its "
            "source name, size and SHA-256.\n\n"
            "Audit run: reports/xauusd_m1_correction_audit/run_20261214T213756Z in "
            "saeid751/xauusd-research-backtest, branch storage/xauusd-verified-archive-2026-12-15."
        ),
    }
    (STAGE / "dataset-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps({
        "staging_dir": str(STAGE),
        "files": len(entries),
        "bytes": manifest["total_bytes"],
        "guarded": manifest["guarded_count"],
        "copy_method": methods,
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

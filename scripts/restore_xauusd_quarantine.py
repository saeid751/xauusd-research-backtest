#!/usr/bin/env python3
"""Restore byte-verified raw CSVs from a quarantine bundle without overwriting data."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tarfile
import tempfile
from pathlib import Path, PurePosixPath


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def restore(archive: Path, month: str, raw_root: Path) -> dict:
    if not re.fullmatch(r"\d{4}-\d{2}", month):
        raise ValueError("month must be YYYY-MM")
    restored = {}
    with tarfile.open(archive, "r:gz") as tf:
        member_map = {m.name: m for m in tf.getmembers() if m.isfile()}
        if "manifest.json" not in member_map:
            raise ValueError("quarantine manifest.json is missing")
        stream = tf.extractfile(member_map["manifest.json"])
        if stream is None:
            raise ValueError("cannot read quarantine manifest")
        manifest = json.loads(stream.read())
        if manifest.get("month") != month:
            raise ValueError(f"archive month {manifest.get('month')} does not match requested {month}")
        if manifest.get("status") != "QC_FAILED_QUARANTINE" or manifest.get("research_eligible") is not False:
            raise ValueError("archive is not explicitly marked as non-research quarantine")

        for side in ("bid", "ask"):
            record = manifest.get("sides", {}).get(side)
            if not isinstance(record, dict):
                raise ValueError(f"{side}: quarantine manifest record missing")
            member_name = record.get("archive_name")
            if not isinstance(member_name, str):
                raise ValueError(f"{side}: archive member name missing")
            member_path = PurePosixPath(member_name)
            if member_path.is_absolute() or ".." in member_path.parts or len(member_path.parts) != 3:
                raise ValueError(f"{side}: unsafe archive member path {member_name!r}")
            if member_path.parts[:2] != ("raw", side):
                raise ValueError(f"{side}: unexpected archive member path {member_name!r}")
            basename = member_path.name
            year, month_number = map(int, month.split("-"))
            end_year = year + (month_number == 12)
            end_month = 1 if month_number == 12 else month_number + 1
            expected_basename = (
                f"xauusd-m1-{side}-{month}-01-{end_year:04d}-{end_month:02d}-01.csv"
            )
            if basename != expected_basename:
                raise ValueError(f"{side}: filename does not match month {month}: {basename}")
            member = member_map.get(member_name)
            if member is None:
                raise ValueError(f"{side}: raw archive member is missing")
            source = tf.extractfile(member)
            if source is None:
                raise ValueError(f"{side}: cannot read raw archive member")
            data = source.read()
            if len(data) != record.get("bytes") or sha256(data) != record.get("sha256"):
                raise ValueError(f"{side}: raw bytes/sha256 do not match quarantine manifest")

            target = raw_root / side / basename
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                existing = target.read_bytes()
                if sha256(existing) != record["sha256"]:
                    raise ValueError(f"{target}: different file exists; refusing to overwrite")
                restored[side] = {"path": str(target), "status": "ALREADY_PRESENT_IDENTICAL",
                                  "bytes": len(existing), "sha256": record["sha256"]}
                continue

            fd, temp_name = tempfile.mkstemp(prefix=f".{basename}.", suffix=".restore", dir=target.parent)
            try:
                with os.fdopen(fd, "wb") as out:
                    out.write(data)
                    out.flush()
                    os.fsync(out.fileno())
                # Do not replace a path created concurrently by another process.
                if target.exists():
                    if sha256(target.read_bytes()) != record["sha256"]:
                        raise ValueError(f"{target}: concurrent different file appeared; refusing to overwrite")
                    os.unlink(temp_name)
                    status = "ALREADY_PRESENT_IDENTICAL"
                else:
                    os.replace(temp_name, target)
                    status = "RESTORED_BYTE_IDENTICAL"
            finally:
                if os.path.exists(temp_name):
                    os.unlink(temp_name)
            restored[side] = {"path": str(target), "status": status,
                              "bytes": len(data), "sha256": record["sha256"]}

    return {"status": "RESTORE_VERIFIED", "month": month,
            "source_archive": str(archive), "research_eligible": False,
            "sides": restored,
            "note": "Raw bytes restored unchanged from quarantine; they remain non-research until monthly QC passes."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    report = restore(args.archive, args.month, args.raw_root)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

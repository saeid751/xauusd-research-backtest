#!/usr/bin/env python3
"""Read-only inventory of local XAUUSD sources for the missing 2025-03..2025-11 months.

This script does not access the network, download data, alter source files, or publish
anything. It scans explicitly supplied roots (or conservative default roots), hashes
candidate files, and lists matching members inside ZIP/TAR archives.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import tarfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

TARGET_MONTHS = tuple(f"2025-{month:02d}" for month in range(3, 12))
ARCHIVE_SUFFIXES = (".zip", ".tar", ".tar.gz", ".tgz")
PRUNE_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".cache"}
MAX_HASH_BYTES = 512 * 1024 * 1024


def source_months(name: str) -> set[str]:
    """Return represented months, excluding the exclusive end month in range filenames."""
    lowered = name.lower().replace("\\", "/")
    range_match = re.search(
        r"xauusd-m1-(?:bid|ask)-(20\d{2}-\d{2})-\d{2}-(20\d{2}-\d{2})-\d{2}",
        lowered,
    )
    if range_match:
        return {range_match.group(1)}
    return {
        match.group(1)
        for match in re.finditer(r"(?<!\d)(20\d{2}-\d{2})(?!-\d{2})", lowered)
    }


def relevant_name(name: str) -> bool:
    lowered = name.lower().replace("\\", "/")
    return "xauusd" in lowered and bool(source_months(lowered) & set(TARGET_MONTHS))


def sha256_file(path: Path) -> str | None:
    if path.stat().st_size > MAX_HASH_BYTES:
        return None
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_csv_bytes(raw: bytes, member_name: str) -> dict:
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        fields = reader.fieldnames or []
        required = {"timestamp", "open", "high", "low", "close"}
        if not required.issubset(set(fields)):
            return {"csv_status": "INVALID_HEADER", "fields": fields}
        count = 0
        first = last = None
        previous = None
        seen_timestamps = set()
        duplicates = 0
        out_of_order = 0
        invalid_timestamp = 0
        for row in reader:
            count += 1
            try:
                stamp = int(float(row["timestamp"]))
            except (TypeError, ValueError, OverflowError):
                invalid_timestamp += 1
                continue
            if first is None:
                first = stamp
            if stamp in seen_timestamps:
                duplicates += 1
            seen_timestamps.add(stamp)
            if previous is not None and stamp < previous:
                out_of_order += 1
            previous = stamp
            last = stamp
        def iso(value):
            return datetime.fromtimestamp(value / 1000, tz=timezone.utc).isoformat() if value is not None else None
        return {
            "csv_status": "PARSED",
            "rows": count,
            "first_timestamp_ms": first,
            "last_timestamp_ms": last,
            "first_utc": iso(first),
            "last_utc": iso(last),
            "duplicates_adjacent": duplicates,
            "out_of_order_adjacent": out_of_order,
            "invalid_timestamps": invalid_timestamp,
        }
    except Exception as exc:
        return {"csv_status": "PARSE_ERROR", "error": type(exc).__name__}


def archive_members(path: Path) -> list[dict]:
    found = []
    try:
        if path.name.lower().endswith(".zip"):
            with zipfile.ZipFile(path) as archive:
                for info in archive.infolist():
                    if not info.is_dir() and relevant_name(info.filename):
                        found.append({"member": info.filename, "size_bytes": info.file_size, "archive_type": "zip"})
        elif path.name.lower().endswith((".tar", ".tar.gz", ".tgz")):
            with tarfile.open(path, "r:*") as archive:
                for info in archive.getmembers():
                    if info.isfile() and relevant_name(info.name):
                        found.append({"member": info.name, "size_bytes": info.size, "archive_type": "tar"})
    except (OSError, tarfile.TarError, zipfile.BadZipFile) as exc:
        return [{"archive_error": type(exc).__name__}]
    return found


def walk_files(roots: Iterable[Path]):
    seen = set()
    for root in roots:
        if not root.exists():
            continue
        if root.is_file():
            candidates = [root]
        else:
            candidates = []
            for directory, subdirs, filenames in __import__("os").walk(root):
                subdirs[:] = [d for d in subdirs if d not in PRUNE_DIRS]
                for filename in filenames:
                    candidates.append(Path(directory) / filename)
        for path in candidates:
            try:
                resolved = str(path.resolve())
                if resolved in seen:
                    continue
                seen.add(resolved)
                yield path
            except OSError:
                continue


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", default=[], help="Search root; may be repeated.")
    parser.add_argument("--output-dir", default="reports/data_recovery", help="Where to write inventory reports.")
    args = parser.parse_args()

    if args.root:
        roots = [Path(p).expanduser() for p in args.root]
    else:
        cwd = Path.cwd()
        home = Path.home()
        roots = [
            cwd / "data",
            cwd / "artifacts",
            cwd / ".scratch" / "dukascopy-project",
            home / ".scratch" / "dukascopy-project",
            home / "artifacts",
        ]

    files = []
    for path in walk_files(roots):
        try:
            is_archive = path.name.lower().endswith(ARCHIVE_SUFFIXES)
            if relevant_name(str(path)) or is_archive:
                item = {
                    "path": str(path),
                    "size_bytes": path.stat().st_size,
                    "sha256": sha256_file(path),
                    "sha256_skipped_over_512MiB": path.stat().st_size > MAX_HASH_BYTES,
                }
                if path.suffix.lower() == ".csv":
                    item.update(inspect_csv_bytes(path.read_bytes(), path.name))
                elif is_archive:
                    item["matching_archive_members"] = archive_members(path)
                    if not item["matching_archive_members"]:
                        continue
                files.append(item)
        except OSError as exc:
            files.append({"path": str(path), "error": type(exc).__name__})

    month_hits = {
        month: [
            item for item in files
            if month in source_months(item.get("path", ""))
            or any(
                month in source_months(member.get("member", ""))
                for member in item.get("matching_archive_members", [])
            )
        ]
        for month in TARGET_MONTHS
    }

    result = {
        "task": "XAUUSD missing 21-month archive source inventory",
        "target_months": list(TARGET_MONTHS),
        "searched_roots": [str(p) for p in roots],
        "network_used": False,
        "source_files_modified": False,
        "candidate_count": len(files),
        "files": files,
        "month_hits": {month: len(hits) for month, hits in month_hits.items()},
        "missing_months_in_scanned_sources": [month for month, hits in month_hits.items() if not hits],
    }

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "xauusd_2025-03_2025-11_source_inventory.json"
    md_path = output_dir / "xauusd_2025-03_2025-11_source_inventory.md"
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# XAUUSD 2025-03..2025-11 local source inventory",
        "",
        f"- Candidate files: {len(files)}",
        f"- Network used: {result['network_used']}",
        f"- Source files modified: {result['source_files_modified']}",
        "",
        "| Month | Matching local source entries |",
        "|---|---:|",
    ]
    lines.extend(f"| {month} | {count} |" for month, count in result["month_hits"].items())
    lines.extend(["", "## Missing in scanned roots", ""])
    lines.extend(f"- {month}" for month in result["missing_months_in_scanned_sources"])
    lines.extend(["", "## Candidate paths", ""])
    lines.extend(f"- `{item.get('path', 'unknown')}` — {item.get('size_bytes', 'n/a')} bytes — SHA-256: {item.get('sha256') or 'not computed'}" for item in files)
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "candidate_count": len(files),
        "month_hits": result["month_hits"],
        "missing_months": result["missing_months_in_scanned_sources"],
        "json_report": str(json_path),
        "markdown_report": str(md_path),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

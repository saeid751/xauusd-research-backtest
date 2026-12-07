#!/usr/bin/env python3
"""Read-only inventory of existing XAUUSD data files for PD-00.

This script does not download, modify, rename, delete, or hash data by default.
It reads directory metadata and small file headers only. Optional row counting
and SHA-256 are explicit because they can be expensive on large archives.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

DATA_EXTENSIONS = {".csv", ".parquet", ".pq", ".feather", ".json"}
SKIP_DIRS = {".git", "__pycache__", ".ipynb_checkpoints", ".cache", "node_modules"}
OHLC_NAMES = {"open", "high", "low", "close"}
TIMEFRAME_RE = re.compile(r"(?<![A-Z0-9])(M1|M5|M15|M30|H1|H4|D1|W1)(?![A-Z0-9])", re.I)


def infer_timeframe(path: Path) -> str | None:
    text = str(path).upper().replace("-", "_").replace(".", "_")
    matches = TIMEFRAME_RE.findall(text)
    return matches[-1].upper() if matches else None


def infer_side(path: Path) -> str | None:
    parts = {p.lower() for p in path.parts}
    name = path.name.lower()
    if "bid" in parts or re.search(r"(^|[-_])bid([-_.]|$)", name):
        return "bid"
    if "ask" in parts or re.search(r"(^|[-_])ask([-_.]|$)", name):
        return "ask"
    return None


def csv_header(path: Path) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            first = next(csv.reader(f), [])
        normalized = {str(x).strip().lower() for x in first}
        return {
            "header": first[:30],
            "has_ohlc_columns": OHLC_NAMES.issubset(normalized),
            "has_timestamp_column": bool({"timestamp", "time", "datetime", "date"} & normalized),
        }
    except Exception as exc:
        return {"header_error": f"{type(exc).__name__}: {exc}"}


def count_csv_rows(path: Path) -> int | None:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            return max(sum(1 for _ in f) - 1, 0)
    except Exception:
        return None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(root: Path, count_rows: bool = False, hash_files: bool = False) -> dict[str, Any]:
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Root directory does not exist or is not a directory: {root}")

    files: list[dict[str, Any]] = []
    for current, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        base = Path(current)
        for name in sorted(names):
            path = base / name
            if path.suffix.lower() not in DATA_EXTENSIONS or not path.is_file():
                continue
            try:
                rel = path.relative_to(root)
                stat = path.stat()
                item: dict[str, Any] = {
                    "path": str(rel).replace(os.sep, "/"),
                    "bytes": stat.st_size,
                    "extension": path.suffix.lower(),
                    "timeframe": infer_timeframe(path),
                    "side": infer_side(path),
                }
                if path.suffix.lower() == ".csv":
                    item.update(csv_header(path))
                    if count_rows:
                        item["data_rows"] = count_csv_rows(path)
                elif path.suffix.lower() == ".json" and stat.st_size <= 1_000_000:
                    try:
                        with path.open("r", encoding="utf-8") as f:
                            obj = json.load(f)
                        if isinstance(obj, dict):
                            item["json_keys"] = sorted(obj.keys())[:40]
                            item["declared_status"] = obj.get("status")
                            item["declared_month"] = obj.get("month")
                            item["declared_side"] = obj.get("side")
                    except Exception as exc:
                        item["json_error"] = f"{type(exc).__name__}: {exc}"
                if hash_files:
                    item["sha256"] = sha256_file(path)
                files.append(item)
            except OSError as exc:
                files.append({"path": str(path), "scan_error": f"{type(exc).__name__}: {exc}"})

    by_group: dict[str, dict[str, Any]] = defaultdict(lambda: {"files": 0, "bytes": 0})
    for item in files:
        group = str(Path(item["path"]).parent)
        by_group[group]["files"] += 1
        by_group[group]["bytes"] += int(item.get("bytes", 0))

    valid_ohlc = sum(1 for x in files if x.get("has_ohlc_columns"))
    return {
        "inventory_version": "1.0.0",
        "root": str(root.resolve()),
        "read_only": True,
        "optional_full_file_operations": {
            "row_counting_enabled": count_rows,
            "sha256_enabled": hash_files,
        },
        "summary": {
            "candidate_data_files": len(files),
            "csv_files": sum(1 for x in files if x.get("extension") == ".csv"),
            "parquet_files": sum(1 for x in files if x.get("extension") in {".parquet", ".pq"}),
            "json_files": sum(1 for x in files if x.get("extension") == ".json"),
            "csv_files_with_ohlc_header": valid_ohlc,
            "total_bytes": sum(int(x.get("bytes", 0)) for x in files),
        },
        "directories": [
            {"path": k, **v} for k, v in sorted(by_group.items())
        ],
        "files": sorted(files, key=lambda x: x.get("path", "")),
        "notes": [
            "File presence and headers do not certify data completeness or quality.",
            "No data rows are loaded unless --count-rows is explicitly supplied.",
            "No file is modified. SHA-256 is calculated only with --sha256.",
            "Do not upload broker credentials, API keys, or private tokens with the report.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True,
                        help="Existing workspace or mounted dataset root; no downloads are performed.")
    parser.add_argument("--count-rows", action="store_true",
                        help="Count CSV data rows (reads all CSV files; may take time).")
    parser.add_argument("--sha256", action="store_true",
                        help="Hash every candidate data file (reads all file bytes; may take time).")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()

    try:
        result = inventory(args.root.expanduser().resolve(), args.count_rows, args.sha256)
    except Exception as exc:
        print(f"INVENTORY_ERROR: {type(exc).__name__}: {exc}")
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        s = result["summary"]
        print("PD00 EXISTING-DATA INVENTORY (READ-ONLY)")
        print("Root:", result["root"])
        print("Candidate files:", s["candidate_data_files"])
        print("CSV / Parquet / JSON:", s["csv_files"], "/", s["parquet_files"], "/", s["json_files"])
        print("CSV with OHLC header:", s["csv_files_with_ohlc_header"])
        print("Total bytes:", s["total_bytes"])
        print("\nDIRECTORY SUMMARY")
        for d in result["directories"]:
            print(f"- {d['path']}: files={d['files']} bytes={d['bytes']}")
        print("\nFILES")
        for item in result["files"]:
            print(json.dumps(item, ensure_ascii=False, sort_keys=True))
        print("\nNo files were modified. Completeness and OHLC validity are NOT certified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

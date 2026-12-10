#!/usr/bin/env python3
"""Gate the XAUUSD 10y+21m archive, backtest it, publish to private Kaggle,
then extract/package the earlier history into the same flat directory.

No source bundle is fabricated. Every stage fails closed on missing/invalid data.
The 141 research-source bundles retain the existing .tar.gz naming convention.
Pre-2016 history is stored alongside them as xauusd-YYYY-MM-history.tgz.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/archive/xauusd/monthly"
DATASET = "kbpl751/xauusd-historical-archive-20261210"
TEN_START = date(2016, 12, 1)
TEN_END = date(2026, 12, 1)
HISTORY_START = date(2003, 5, 1)
HISTORY_END = TEN_START
HISTORY_NAME = re.compile(r"^xauusd-(\d{4}-\d{2})-history\.tgz$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def month_labels(start: date, end: date) -> list[str]:
    labels = []
    year, month = start.year, start.month
    while date(year, month, 1) < end:
        labels.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year, month = year + 1, 1
    return labels


def run_checked(command: list[str], *, cwd: Path = ROOT, env=None) -> None:
    print("RUN:", " ".join(command), flush=True)
    result = subprocess.run(command, cwd=cwd, env=env, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.stdout:
        print(result.stdout[-12000:], flush=True)
    if result.returncode:
        raise RuntimeError(f"command failed ({result.returncode}): {command[0]}")


def kaggle_environment() -> dict:
    env = os.environ.copy()
    token = env.get("KAGGLE_KEY", "")
    username = env.get("KAGGLE_USERNAME", "")
    if not token:
        token = env.get("KAGGLE_API_TOKEN", "")
    if not token:
        raise RuntimeError("Kaggle API token is missing; no upload attempted.")
    if token.startswith("KGAT_"):
        env["KAGGLE_API_TOKEN"] = token
    elif not username:
        raise RuntimeError("Legacy Kaggle key detected but KAGGLE_USERNAME is missing.")
    if shutil.which("kaggle") is None:
        raise RuntimeError("Kaggle CLI is not installed. No package was installed automatically.")
    return env


def verify_kaggle_files(expected: dict[str, int], env: dict) -> dict:
    token = env.get("KAGGLE_API_TOKEN") or env.get("KAGGLE_KEY")
    username = env.get("KAGGLE_USERNAME", "")
    headers = {"Authorization": f"Bearer {token}"} if token.startswith("KGAT_") else None
    auth = None if headers else (username, token)
    url = f"https://www.kaggle.com/api/v1/datasets/list/{DATASET}"
    found = {}
    page_token = None
    while True:
        params = {"pageToken": page_token} if page_token else None
        response = requests.get(url, headers=headers, auth=auth, params=params, timeout=60)
        response.raise_for_status()
        payload = response.json()
        for item in payload.get("datasetFiles", []):
            found[item.get("name")] = int(item.get("totalBytes", -1))
        if not payload.get("hasNextPageToken"):
            break
        page_token = payload.get("nextPageToken")
        if not page_token:
            raise RuntimeError("Kaggle reports another page but did not return its token.")
    missing = sorted(set(expected) - set(found))
    size_mismatch = {name: {"local": size, "kaggle": found.get(name)}
                     for name, size in expected.items()
                     if name in found and found[name] != size}
    if missing or size_mismatch:
        raise RuntimeError(f"Kaggle verification failed: missing={missing}, size_mismatch={size_mismatch}")
    return {"dataset": DATASET, "verified_files": len(expected),
            "kaggle_files_total": len(found), "all_expected_names_and_sizes_match": True}


def publish_version(directory: Path, message: str) -> dict:
    env = kaggle_environment()
    run_checked(["kaggle", "datasets", "metadata", "-d", DATASET, "-p", str(directory)], env=env)
    metadata = directory / "dataset-metadata.json"
    if not metadata.is_file() or metadata.stat().st_size == 0:
        raise RuntimeError("Kaggle metadata download did not produce dataset-metadata.json.")
    expected = {
        p.name: p.stat().st_size
        for p in directory.iterdir()
        if p.is_file() and p.name != "dataset-metadata.json"
    }
    if not expected:
        raise RuntimeError("No data files found for Kaggle upload.")
    run_checked(["kaggle", "datasets", "version", "-p", str(directory),
                 "-m", message, "--dir-mode", "zip"], env=env)
    return verify_kaggle_files(expected, env)


def verify_and_backtest(flat_dir: Path, output_dir: Path) -> dict:
    if not flat_dir.is_dir():
        raise FileNotFoundError(f"flat archive directory not found: {flat_dir}")
    from scripts.audit_xauusd_flat_archive import audit
    report = audit(flat_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    audit_path = output_dir / "xauusd_flat_archive_audit.json"
    audit_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ARCHIVE_AUDIT:", json.dumps({
        "status": report.get("status"),
        "found": report.get("found"),
        "missing": report.get("missing"),
        "qc_failed": report.get("qc_failed"),
        "backtest_allowed": report.get("backtest_allowed"),
    }, ensure_ascii=False), flush=True)
    if not report.get("backtest_allowed"):
        raise RuntimeError(f"141-bundle strict audit blocked; see {audit_path}")
    run_checked([sys.executable, "scripts/backtest_xauusd_archive_union.py",
                 "--flat-source-dir", str(flat_dir),
                 "--output-dir", str(output_dir / "backtests")])
    return {"audit": str(audit_path), "backtests": str(output_dir / "backtests")}


def extract_older_history(flat_dir: Path, start: date, end: date) -> dict:
    """Reuse valid local M1 files; download only missing months, then bundle them flat."""
    if start >= end:
        raise ValueError("historical start must be earlier than end")
    downloader = ROOT / "scripts/download_xauusd.py"
    packager = ROOT / "scripts/package_xauusd_month.py"
    run_checked([sys.executable, str(downloader), "--start", start.isoformat(),
                 "--end", end.isoformat(), "--sides", "bid", "ask",
                 "--download-only", "--strict"])
    from scripts.package_xauusd_month import verify_bundle, write_bundle
    flat_dir.mkdir(parents=True, exist_ok=True)
    packaged = []
    for month in month_labels(start, end):
        target = flat_dir / f"xauusd-{month}-history.tgz"
        if target.exists():
            # Never overwrite an existing history bundle; verify it and reuse it.
            verify_bundle(target, month, 10_000)
        else:
            write_bundle(month, ROOT / "data/raw/dukascopy", target, 10_000)
            verify_bundle(target, month, 10_000)
        packaged.append({"month": month, "file": target.name,
                         "bytes": target.stat().st_size, "sha256": sha256_file(target)})
    return {"history_months": len(packaged), "first_month": packaged[0]["month"],
            "last_month": packaged[-1]["month"], "bundles": packaged}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, default=ARCHIVE)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports/storage/kaggle_pipeline")
    parser.add_argument("--skip-history", action="store_true",
                        help="publish the verified 10y+21m archive only; do not extract older history")
    parser.add_argument("--history-start", default=HISTORY_START.isoformat())
    parser.add_argument("--history-end", default=HISTORY_END.isoformat())
    args = parser.parse_args()
    archive_dir = args.archive_dir.resolve()
    output_dir = args.output_dir.resolve()

    # Stage 1: strict audit + real 10y, 21m and union baseline backtests.
    research = verify_and_backtest(archive_dir, output_dir)

    # Stage 2: publish the verified source set to the existing private Kaggle dataset.
    first_expected = {
        p.name: p.stat().st_size for p in archive_dir.iterdir()
        if p.is_file() and p.name.endswith(".tar.gz")
    }
    if len(first_expected) != 141:
        raise RuntimeError(f"Expected exactly 141 research bundles before first upload; found {len(first_expected)}")
    first_upload = publish_version(archive_dir, "Verified XAUUSD 10-year + 21-month archive; strict QC and overlap audit passed")

    result = {"status": "TEN_YEAR_AND_21_MONTH_PUBLISHED",
              "research": research, "first_kaggle_upload": first_upload}

    # Stage 3: only after successful 141-file upload, extend the same flat folder
    # with all earlier history, preserving the original 141 bundle names/bytes.
    if not args.skip_history:
        history = extract_older_history(archive_dir, date.fromisoformat(args.history_start),
                                        date.fromisoformat(args.history_end))
        result["older_history"] = history
        second_upload = publish_version(archive_dir, "Added verified pre-2016 XAUUSD history in the same flat archive folder")
        result["second_kaggle_upload"] = second_upload
        result["status"] = "COMPLETE_ARCHIVE_PUBLISHED"
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "pipeline_result.json").write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

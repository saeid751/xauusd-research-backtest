#!/usr/bin/env python3
"""Independent read-back check of the two storage targets.

GitHub side: compares the blob SHA-1 that GitHub stored for every archived path
against the local tree (git object names are content hashes) and re-reads a
sample of files byte for byte from the fetched ref.

Kaggle side: lists the remote dataset, compares every remote name and byte size
with the local manifest, then downloads a sample of files and compares SHA-256.

The report is written to reports/storage/. Nothing is uploaded, deleted or
rewritten. Credentials are never printed.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

STORAGE = Path("storage/xauusd/verified_archive/2026-12-15")
REPORT = Path("reports/storage/xauusd_storage_verification_2026-12-15.json")
GITHUB_BRANCH = "storage/xauusd-verified-archive-2026-12-15"
GITHUB_REPO = "saeid751/xauusd-research-backtest"
KAGGLE_REF = "kbpl751/xauusd-historical-archive-20261210"

# The uploader hides archive extensions so Kaggle does not unpack the bytes.
ARCHIVE_SUFFIXES = (".tar.gz", ".tgz", ".zip", ".tar")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def git_tree(rev: str) -> dict[str, tuple[str, int]]:
    result = {}
    for line in git("ls-tree", "-r", "-l", rev).splitlines():
        meta, path = line.split("\t", 1)
        _mode, _type, sha, size = meta.split()
        result[path] = (sha, int(size))
    return result


def guarded(name: str) -> str:
    return f"{name}.bin" if name.lower().endswith(ARCHIVE_SUFFIXES) else name


def main() -> int:
    manifest = json.loads((STORAGE / "MANIFEST.json").read_text(encoding="utf-8"))
    payload = manifest["files"]
    prefix = str(STORAGE) + "/"

    # 1. Local: every placed file must still hash to the manifest value.
    local_mismatch = []
    for item in payload:
        if sha256_file(Path(item["path"]) if Path(item["path"]).is_absolute() else STORAGE / item["path"]) != item["sha256"]:
            local_mismatch.append(item["path"])

    # 2. GitHub: compare stored content hashes for all archived paths.
    subprocess.run(["git", "fetch", "origin", GITHUB_BRANCH], capture_output=True, text=True)
    remote = git_tree("FETCH_HEAD")
    remote_commit = git("rev-parse", "FETCH_HEAD").strip()
    stored = {p: v for p, v in remote.items() if p.startswith(prefix)}
    expected_paths = {f"{prefix}{item['path']}" for item in payload}
    gh_missing = sorted(expected_paths - set(stored))
    local_tree = git_tree("HEAD")
    gh_sha_mismatch = sorted(
        p for p in expected_paths & set(stored)
        if stored[p][0] != local_tree.get(p, ("", -1))[0]
    )
    sample_paths = [
        "raw/M1/BID/XAUUSD_2021-03_M1_BID.csv",
        "raw/M1/ASK/XAUUSD_2003-05_M1_ASK.csv",
        "raw/M1/BID/XAUUSD_2026-12_M1_BID_PARTIAL.csv",
        "raw/monthly_bundles/xauusd-2016-12.tar.gz",
        "derived/M5/BID/XAUUSD_2026-11_M5_BID.parquet",
        "derived/W1/ASK/XAUUSD_2015-06_W1_ASK.parquet",
        "MANIFEST.json",
        "README.md",
        "reports/FINAL_REPORT.md",
        "reports/gaps_unresolved.json",
    ]
    gh_sample = []
    for rel in sample_paths:
        blob = subprocess.run(["git", "cat-file", "-p", f"FETCH_HEAD:{prefix}{rel}"], capture_output=True)
        local_bytes = (STORAGE / rel).read_bytes()
        gh_sample.append({
            "path": rel,
            "bytes_read": len(blob.stdout),
            "byte_identical": blob.stdout == local_bytes,
        })

    # 3. Kaggle: name/size comparison for every file, byte check for a sample.
    kaggle = {"attempted": False, "reason": None}
    token = os.environ.get("KAGGLE_API_TOKEN") or os.environ.get("KAGGLE_KEY")
    if not token:
        kaggle["reason"] = "KAGGLE_API_TOKEN / KAGGLE_KEY is not set in this environment"
    else:
        import requests

        session = requests.Session()
        session.headers.update({"Authorization": f"Bearer {token}"})
        view = session.get(f"https://www.kaggle.com/api/v1/datasets/view/{KAGGLE_REF}", timeout=60)
        view.raise_for_status()
        meta = view.json()
        remote_files: dict[str, int] = {}
        page = None
        while True:
            params = {"pageToken": page} if page else {}
            response = session.get(
                f"https://www.kaggle.com/api/v1/datasets/list/{KAGGLE_REF}",
                params=params, timeout=120,
            )
            response.raise_for_status()
            body = response.json()
            for entry in body.get("datasetFiles", []):
                if entry.get("name"):
                    remote_files[entry["name"]] = int(entry.get("totalBytes", -1))
            page = body.get("nextPageTokenNullable") or body.get("nextPageToken")
            if not page:
                break

        expected_remote = {guarded(item["source_file"]): item["size_bytes"] for item in payload if item["kind"] != "audit_artifact" and item["kind"] != "audit_pointer"}
        expected_remote["TRANSFER_MANIFEST.json"] = remote_files.get("TRANSFER_MANIFEST.json", -1)
        size_mismatch = sorted(
            name for name, size in expected_remote.items()
            if remote_files.get(name) != size
        )
        missing = sorted(name for name in expected_remote if name not in remote_files)

        download_sample = [
            "XAUUSD_2021-03_M1_BID.csv",
            "XAUUSD_2003-05_M1_ASK.csv",
            "XAUUSD_2026-12_M1_BID_PARTIAL.csv",
            "xauusd-2016-12.tar.gz",
            "XAUUSD_2026-11_M5_BID.parquet",
            "XAUUSD_2015-06_W1_ASK.parquet",
        ]
        remote_by_source = {guarded(item["source_file"]): item for item in payload}
        downloads = []
        for source_name in download_sample:
            remote_name = guarded(source_name)
            response = session.get(
                f"https://www.kaggle.com/api/v1/datasets/download/{KAGGLE_REF}",
                params={"fileName": remote_name}, timeout=300,
            )
            response.raise_for_status()
            raw = response.content
            if raw.startswith(b"PK\x03\x04"):
                with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                    members = [n for n in archive.namelist() if not n.endswith("/")]
                    raw = archive.read(members[0]) if len(members) == 1 else raw
            expected = remote_by_source[source_name]["sha256"]
            downloads.append({
                "remote_name": remote_name,
                "bytes_read": len(raw),
                "sha256": sha256_bytes(raw),
                "sha256_matches_source": sha256_bytes(raw) == expected,
            })

        kaggle = {
            "attempted": True,
            "dataset": KAGGLE_REF,
            "is_private": meta.get("isPrivate"),
            "version_number": meta.get("currentVersionNumber"),
            "last_updated": meta.get("lastUpdated"),
            "reported_total_bytes": meta.get("totalBytes"),
            "remote_file_count": len(remote_files),
            "remote_total_bytes": sum(remote_files.values()),
            "expected_file_count": len(expected_remote),
            "missing_remote_files": missing,
            "size_mismatches": size_mismatch,
            "download_sample": downloads,
            "sample_all_match": all(d["sha256_matches_source"] for d in downloads),
        }

    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "archive": {
            "storage_path": str(STORAGE),
            "manifest_files": len(payload),
            "manifest_expected_missing": len(manifest["expected_missing"]),
            "payload_bytes": sum(item["size_bytes"] for item in payload),
            "qa": manifest["qa"],
        },
        "local_rehash": {
            "checked": len(payload),
            "mismatches": local_mismatch,
        },
        "github": {
            "repository": GITHUB_REPO,
            "branch": GITHUB_BRANCH,
            "commit": remote_commit,
            "archive_path": prefix.rstrip("/"),
            "files_on_github": len(stored),
            "files_expected": len(expected_paths),
            "missing_on_github": gh_missing,
            "blob_sha_mismatches": gh_sha_mismatch,
            "blob_sha_checked": len(expected_paths & set(stored)),
            "byte_sample": gh_sample,
            "byte_sample_all_identical": all(s["byte_identical"] for s in gh_sample),
        },
        "kaggle": kaggle,
        "note": (
            "GitHub content equality is checked with git blob SHA-1 for every archived path, "
            "because git object names are content hashes; a byte sample is read back as well. "
            "Kaggle has no checksum API, so every remote name and byte size is compared and a "
            "sample is downloaded and hashed."
        ),
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "report": str(REPORT),
        "local_mismatches": len(local_mismatch),
        "github_files": len(stored),
        "github_blob_mismatches": len(gh_sha_mismatch),
        "github_missing": len(gh_missing),
        "github_sample_ok": report["github"]["byte_sample_all_identical"],
        "kaggle": {k: kaggle.get(k) for k in ("attempted", "version_number", "remote_file_count", "missing_remote_files", "size_mismatches", "sample_all_match")},
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

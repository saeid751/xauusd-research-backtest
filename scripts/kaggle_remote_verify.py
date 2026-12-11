#!/usr/bin/env python3
"""Read-only verification of an already-published Kaggle dataset.

This script never uploads, creates a dataset version, changes visibility, or
modifies local source data. It reconciles Kaggle's listing representation with
the original transfer manifest:
- Kaggle may expose files at dataset root even when the manifest records
  remote_prefix=xauusd_all.
- Kaggle may append .bin to some .tar.gz names while preserving file bytes.

Default mode verifies every manifest filename and byte size against the remote
inventory. Pass --verify-hashes to download every remote file sequentially and
verify SHA-256 (this can download the full dataset, so it is opt-in).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

import requests

WEB_API = "https://www.kaggle.com/api/v1"
DEFAULT_DATASET = "kbpl751/xauusd-historical-archive-20261210"


class VerificationError(RuntimeError):
    pass


class KaggleReadOnlyClient:
    def __init__(self, token: str, *, timeout: int = 90, delay: float = 1.0):
        if not token:
            raise VerificationError("KAGGLE_API_TOKEN or KAGGLE_KEY is required")
        self.session = requests.Session()
        if token.startswith("KGAT_"):
            self.session.headers["Authorization"] = f"Bearer {token}"
        else:
            username = os.environ.get("KAGGLE_USERNAME", "")
            if not username:
                raise VerificationError("Legacy Kaggle key requires KAGGLE_USERNAME")
            self.session.auth = (username, token)
        self.timeout = timeout
        self.delay = max(0.0, delay)

    def get(self, url: str, *, params: dict | None = None) -> requests.Response:
        response = self.session.get(url, params=params, timeout=self.timeout)
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise VerificationError(
                "Kaggle rate limit (HTTP 429); stopped without retry. "
                f"Retry-After={retry_after or 'not supplied'}"
            )
        response.raise_for_status()
        return response

    def list_files(self, dataset: str) -> dict[str, int]:
        url = f"{WEB_API}/datasets/list/{dataset}"
        found: dict[str, int] = {}
        page_token = None
        pages = 0
        while True:
            response = self.get(url, params={"pageToken": page_token} if page_token else None)
            payload = response.json()
            pages += 1
            for item in payload.get("datasetFiles", []):
                name = item.get("name")
                if name:
                    found[name] = int(item.get("totalBytes", -1))
            if not payload.get("hasNextPageToken"):
                break
            page_token = payload.get("nextPageToken")
            if not page_token:
                raise VerificationError("Kaggle pagination omitted nextPageToken")
            if self.delay:
                time.sleep(self.delay)
        return found

    def download(self, dataset: str, filename: str) -> bytes:
        url = f"{WEB_API}/datasets/download/{dataset}"
        response = self.get(url, params={"fileName": filename})
        raw = response.content
        if raw.startswith(b"PK\\x03\\x04"):
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                members = [name for name in archive.namelist() if not name.endswith("/")]
                if len(members) != 1:
                    raise VerificationError(
                        f"Expected one member in Kaggle ZIP wrapper for {filename}; got {members[:10]}"
                    )
                return archive.read(members[0])
        return raw


def decode_manifest(raw: bytes) -> dict[str, Any]:
    if raw.startswith(b"PK\\x03\\x04"):
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            members = [name for name in archive.namelist() if name.endswith("TRANSFER_MANIFEST.json")]
            if len(members) != 1:
                raise VerificationError(f"Expected one manifest in ZIP; got {members[:10]}")
            raw = archive.read(members[0])
    try:
        payload = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise VerificationError(f"Cannot parse transfer manifest: {exc}") from exc
    if not isinstance(payload.get("files"), list):
        raise VerificationError("Manifest has no files array")
    return payload


def resolve_remote_name(name: str, prefix: str, remote: dict[str, int]) -> str | None:
    candidates = [f"{prefix}/{name}", name]
    if name.endswith(".tar.gz"):
        candidates.append(name + ".bin")
    matches = [candidate for candidate in candidates if candidate in remote]
    if len(matches) > 1:
        raise VerificationError(f"Ambiguous remote matches for {name}: {matches}")
    return matches[0] if matches else None


def verify(dataset: str, *, verify_hashes: bool = False, delay: float = 1.0) -> dict[str, Any]:
    token = os.environ.get("KAGGLE_API_TOKEN") or os.environ.get("KAGGLE_KEY") or ""
    client = KaggleReadOnlyClient(token, delay=delay)
    remote = client.list_files(dataset)
    manifest_raw = client.download(dataset, "TRANSFER_MANIFEST.json")
    manifest = decode_manifest(manifest_raw)
    prefix = str(manifest.get("remote_prefix", "")).strip("/")
    expected_files = manifest["files"]
    resolved: list[tuple[dict[str, Any], str]] = []
    missing: list[str] = []
    size_mismatches: list[dict[str, Any]] = []
    suffix_bin_count = 0
    for item in expected_files:
        name = str(item["name"])
        remote_name = resolve_remote_name(name, prefix, remote)
        if remote_name is None:
            missing.append(name)
            continue
        if remote_name.endswith(".tar.gz.bin"):
            suffix_bin_count += 1
        expected_size = int(item["size"])
        actual_size = remote[remote_name]
        if actual_size != expected_size:
            size_mismatches.append({
                "manifest_name": name,
                "remote_name": remote_name,
                "expected": expected_size,
                "actual": actual_size,
            })
        resolved.append((item, remote_name))

    expected_remote_names = {remote_name for _, remote_name in resolved}
    extras = sorted(
        name for name in remote
        if name != "TRANSFER_MANIFEST.json" and name not in expected_remote_names
    )
    hashes_verified = 0
    hash_mismatches: list[dict[str, str]] = []
    if verify_hashes and not missing and not size_mismatches and not extras:
        for item, remote_name in resolved:
            data = client.download(dataset, remote_name)
            actual_hash = hashlib.sha256(data).hexdigest()
            if len(data) != int(item["size"]) or actual_hash != item["sha256"]:
                hash_mismatches.append({
                    "manifest_name": item["name"],
                    "remote_name": remote_name,
                    "expected_sha256": item["sha256"],
                    "actual_sha256": actual_hash,
                    "expected_size": str(item["size"]),
                    "actual_size": str(len(data)),
                })
            else:
                hashes_verified += 1
            if delay:
                time.sleep(delay)

    inventory_ok = not missing and not size_mismatches and not extras
    hashes_ok = verify_hashes and inventory_ok and not hash_mismatches and hashes_verified == len(expected_files)
    return {
        "dataset": dataset,
        "manifest_remote_prefix": prefix,
        "manifest_file_count": len(expected_files),
        "remote_file_count_including_manifest": len(remote),
        "remote_data_file_count": len(remote) - (1 if "TRANSFER_MANIFEST.json" in remote else 0),
        "manifest_source_total_bytes": int(manifest.get("source_total_bytes", -1)),
        "remote_data_total_bytes": sum(size for name, size in remote.items() if name != "TRANSFER_MANIFEST.json"),
        "root_level_files": sum(1 for name in remote if name != "TRANSFER_MANIFEST.json" and "/" not in name),
        "tar_gz_names_exposed_with_bin_suffix": suffix_bin_count,
        "missing": missing,
        "extras": extras,
        "size_mismatches": size_mismatches,
        "inventory_size_verified": inventory_ok,
        "sha256_verification_requested": verify_hashes,
        "sha256_verified_count": hashes_verified,
        "sha256_mismatches": hash_mismatches,
        "status": "TRANSFER_VERIFIED" if hashes_ok else (
            "TRANSFER_SIZE_VERIFIED_ONLY" if inventory_ok and not verify_hashes else "TRANSFER_VERIFICATION_FAILED"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default=DEFAULT_DATASET)
    parser.add_argument("--verify-hashes", action="store_true",
                        help="download every file sequentially and compare SHA-256; can download the full archive")
    parser.add_argument("--delay", type=float, default=1.0,
                        help="seconds between paginated/download requests (default: 1)")
    parser.add_argument("--report", type=Path,
                        default=Path("reports/storage/kaggle_remote_verification.json"))
    args = parser.parse_args()
    result = verify(args.dataset, verify_hashes=args.verify_hashes, delay=args.delay)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["inventory_size_verified"] and (
        not args.verify_hashes or result["status"] == "TRANSFER_VERIFIED"
    ) else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except VerificationError as exc:
        print(f"VERIFICATION_STOPPED: {exc}", file=sys.stderr)
        raise SystemExit(2)

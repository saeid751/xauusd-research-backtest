#!/usr/bin/env python3
"""Upload a verified flat XAUUSD archive to an existing private Kaggle dataset.

Uses Kaggle's current REST/SDK endpoints directly with requests; no kaggle CLI or
extra package installation is required. Uploads each file under
xauusd_all/<filename>, then creates one dataset version and verifies remote
names, byte sizes, and SHA-256 by reading the remote files back.

No source file is modified. Actual publication requires --execute.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import time
import zipfile
from pathlib import Path
from typing import Any

import requests

API_BASE = "https://api.kaggle.com/v1"
WEB_API_BASE = "https://www.kaggle.com/api/v1"
DEFAULT_DATASET = "kbpl751/xauusd-historical-archive-20261210"
DEFAULT_PREFIX = "xauusd_all"
# Kaggle unpacks archive files during a dataset version build. Appending this
# suffix keeps the exact archive bytes as one flat file.
ARCHIVE_SUFFIXES = (".tar.gz", ".tgz", ".zip", ".tar")
GUARD_SUFFIX = ".bin"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def guarded_remote_name(name: str) -> str:
    """Keep archive bytes intact on Kaggle by hiding the archive extension."""
    return f"{name}{GUARD_SUFFIX}" if name.lower().endswith(ARCHIVE_SUFFIXES) else name


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory_flat_directory(source_dir: Path) -> list[dict[str, Any]]:
    root = source_dir.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"source directory not found: {root}")
    entries = sorted(root.iterdir(), key=lambda p: p.name)
    nested = [p.name for p in entries if p.is_dir()]
    if nested:
        raise ValueError(f"xauusd_all must be flat; subdirectories found: {nested[:20]}")
    symlinks = [p.name for p in entries if p.is_symlink()]
    if symlinks:
        raise ValueError(f"symlinks are not accepted in transfer source: {symlinks[:20]}")
    files = [p for p in entries if p.is_file()]
    if not files:
        raise ValueError("source directory is empty")
    inventory = []
    for path in files:
        size = path.stat().st_size
        if size <= 0:
            raise ValueError(f"zero-byte source file is not eligible: {path.name}")
        inventory.append({
            "name": path.name,
            "path": str(path),
            "size": size,
            "sha256": sha256_file(path),
        })
    return inventory


class KaggleRestClient:
    """Small requests-only implementation of Kaggle's published SDK upload flow."""

    def __init__(
        self,
        username: str,
        key: str,
        *,
        session=None,
        storage_session=None,
        api_base: str = API_BASE,
        web_api_base: str = WEB_API_BASE,
        timeout: tuple[int, int] = (30, 600),
    ):
        if not key:
            raise ValueError("Kaggle API key/token is missing")
        self.username = username or ""
        self.key = key
        self.api_base = api_base.rstrip("/")
        self.web_api_base = web_api_base.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.storage = storage_session or requests.Session()
        if key.startswith("KGAT_"):
            self.session.headers.update({"Authorization": f"Bearer {key}"})
        else:
            if not username:
                raise ValueError("legacy Kaggle key requires KAGGLE_USERNAME")
            self.session.auth = (username, key)
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "xauusd-research-backtest/flat-archive-uploader",
        })

    @classmethod
    def from_environment(cls):
        username = os.environ.get("KAGGLE_USERNAME", "")
        key = os.environ.get("KAGGLE_KEY") or os.environ.get("KAGGLE_API_TOKEN") or ""
        return cls(username, key)

    def clone(self) -> "KaggleRestClient":
        """Return a client with its own sessions, for use in one worker thread."""
        return KaggleRestClient(
            self.username, self.key, api_base=self.api_base,
            web_api_base=self.web_api_base, timeout=self.timeout,
        )

    def _api_post(self, service: str, method: str, payload: dict, attempts: int = 10) -> dict:
        url = f"{self.api_base}/{service}/{method}"
        # Kaggle answers StartBlobUpload with an HTML 404 or a 400 when the
        # token is throttled or the edge node is busy. The same call succeeds
        # again after a short pause, so retry.
        delay = 1
        response = None
        for attempt in range(attempts):
            response = self.session.post(url, json=payload, timeout=self.timeout)
            if response.status_code in (400, 404, 429, 500, 502, 503, 504) and attempt < attempts - 1:
                time.sleep(delay)
                delay = min(delay * 2, 30)
                continue
            break
        if response.status_code >= 400:
            raise RuntimeError(
                f"Kaggle {method} failed with HTTP {response.status_code}: {response.text[:300]}"
            )
        result = response.json()
        if not isinstance(result, dict):
            raise RuntimeError(f"Kaggle returned a non-object response from {method}")
        if result.get("error"):
            raise RuntimeError(f"Kaggle {method} error: {result['error']}")
        return result

    def start_blob_upload(self, remote_name: str, size: int, modified_epoch: int) -> tuple[str, str]:
        result = self._api_post(
            "blobs.BlobApiService",
            "StartBlobUpload",
            {
                "type": "DATASET",
                "name": remote_name,
                "contentLength": int(size),
                "lastModifiedEpochSeconds": int(modified_epoch),
            },
        )
        token = result.get("token")
        create_url = result.get("createUrl") or result.get("create_url")
        if not token or not create_url:
            raise RuntimeError("Kaggle upload-init response omitted token or createUrl")
        return str(token), str(create_url)

    @staticmethod
    def _uploaded_offset(response) -> int | None:
        value = response.headers.get("Range")
        if not value:
            return 0
        try:
            return int(value.rsplit("-", 1)[1]) + 1
        except (ValueError, IndexError):
            return None

    def _put_file_resumable(self, path: Path, create_url: str) -> None:
        size = path.stat().st_size
        offset = 0
        for attempt in range(1, 7):
            remaining = size - offset
            headers = {"Content-Length": str(remaining)}
            if offset:
                headers["Content-Range"] = f"bytes {offset}-{size - 1}/{size}"
            with path.open("rb") as stream:
                stream.seek(offset)
                response = self.storage.put(
                    create_url,
                    data=stream,
                    headers=headers,
                    timeout=self.timeout,
                )
            if response.status_code in (200, 201):
                return
            if response.status_code == 503:
                time.sleep(min(attempt * 2, 15))
                continue
            if response.status_code != 308:
                response.raise_for_status()
                raise RuntimeError(f"unexpected storage upload status: {response.status_code}")

            # Query the resumable endpoint for the confirmed byte offset.
            probe = self.storage.put(
                create_url,
                headers={
                    "Content-Length": "0",
                    "Content-Range": f"bytes */{size}",
                },
                timeout=self.timeout,
            )
            if probe.status_code in (200, 201):
                return
            if probe.status_code != 308:
                probe.raise_for_status()
                raise RuntimeError(f"unexpected resumable probe status: {probe.status_code}")
            confirmed = self._uploaded_offset(probe)
            if confirmed is None:
                raise RuntimeError("Kaggle storage returned an invalid Range header")
            if confirmed >= size:
                return
            offset = confirmed
        raise RuntimeError(f"upload did not complete after retries: {path.name}")

    def upload_path(self, path: Path, remote_name: str) -> str:
        token, create_url = self.start_blob_upload(
            remote_name, path.stat().st_size, int(path.stat().st_mtime)
        )
        self._put_file_resumable(path, create_url)
        return token

    def upload_bytes(self, data: bytes, remote_name: str) -> str:
        import tempfile
        with tempfile.NamedTemporaryFile(prefix="xauusd-kaggle-", delete=True) as tmp:
            tmp.write(data)
            tmp.flush()
            return self.upload_path(Path(tmp.name), remote_name)

    def create_dataset_version(self, dataset_ref: str, version_notes: str, file_tokens: list[str]) -> dict:
        owner, slug = dataset_ref.split("/", 1)
        if not owner or not slug:
            raise ValueError(f"invalid Kaggle dataset reference: {dataset_ref}")
        return self._api_post(
            "datasets.DatasetApiService",
            "CreateDatasetVersion",
            {
                "ownerSlug": owner,
                "datasetSlug": slug,
                "body": {
                    "versionNotes": version_notes,
                    "deleteOldVersions": False,
                    "files": [{"token": token} for token in file_tokens],
                },
            },
        )

    def _get_retry(self, url: str, params=None, attempts: int = 7):
        """GET with backoff for Kaggle rate limits and transient errors."""
        delay = 10
        response = None
        for attempt in range(attempts):
            response = self.session.get(url, params=params, timeout=self.timeout)
            if response.status_code in (429, 500, 502, 503, 504) and attempt < attempts - 1:
                time.sleep(delay)
                delay = min(delay * 2, 120)
                continue
            return response
        return response

    def list_dataset_files(self, dataset_ref: str) -> dict[str, int]:
        url = f"{self.web_api_base}/datasets/list/{dataset_ref}"
        found: dict[str, int] = {}
        page_token = None
        while True:
            params = {"pageToken": page_token} if page_token else None
            response = self._get_retry(url, params)
            response.raise_for_status()
            payload = response.json()
            for item in payload.get("datasetFiles", []):
                name = item.get("name")
                if name:
                    found[name] = int(item.get("totalBytes", -1))
            if not payload.get("hasNextPageToken"):
                break
            page_token = payload.get("nextPageToken")
            if not page_token:
                raise RuntimeError("Kaggle pagination indicated more files but no page token was returned")
        return found

    def download_file_bytes(self, dataset_ref: str, remote_name: str) -> bytes:
        url = f"{self.web_api_base}/datasets/download/{dataset_ref}"
        response = self._get_retry(url, {"fileName": remote_name})
        response.raise_for_status()
        raw = response.content
        # Kaggle may return small files directly and large file downloads as ZIPs.
        if raw.startswith(b"PK\x03\x04"):
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                members = [name for name in archive.namelist() if not name.endswith("/")]
                if len(members) != 1:
                    raise RuntimeError(
                        f"expected one member in Kaggle download wrapper for {remote_name}; got {members[:10]}"
                    )
                return archive.read(members[0])
        return raw

    def remote_sha256(self, dataset_ref: str, remote_name: str) -> str:
        return sha256_bytes(self.download_file_bytes(dataset_ref, remote_name))


def build_transfer_manifest(inventory: list[dict], dataset_ref: str, remote_prefix: str) -> bytes:
    payload = {
        "schema_version": 1,
        "dataset": dataset_ref,
        "remote_prefix": remote_prefix,
        "source_file_count": len(inventory),
        "source_total_bytes": sum(item["size"] for item in inventory),
        "files": [
            {"name": item["name"], "size": item["size"], "sha256": item["sha256"]}
            for item in inventory
        ],
        "note": "Hashes cover the original flat source files; this manifest does not hash itself.",
    }
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def transfer_directory(
    source_dir: Path,
    *,
    dataset_ref: str = DEFAULT_DATASET,
    remote_prefix: str = DEFAULT_PREFIX,
    version_notes: str = "XAUUSD flat archive transfer: verified M1 and derived timeframes",
    verify_remote_hashes: bool = True,
    upload: bool = True,
    client: KaggleRestClient | None = None,
    wait_timeout: int = 1800,
    poll_interval: int = 20,
    workers: int = 1,
    upload_workers: int = 1,
) -> dict:
    inventory = inventory_flat_directory(source_dir)
    client = client or KaggleRestClient.from_environment()
    prefix = remote_prefix.strip("/")

    # Two Kaggle behaviours shape the remote layout:
    # 1. A single top-level folder is removed, so files land at the dataset root.
    # 2. Archive files are unpacked, so their names get a guard suffix.
    remote_names = {item["name"]: guarded_remote_name(item["name"]) for item in inventory}
    guarded = {item["name"]: remote_names[item["name"]] for item in inventory if remote_names[item["name"]] != item["name"]}
    expected = {remote_names[item["name"]]: item["size"] for item in inventory}
    manifest_name = "TRANSFER_MANIFEST.json"
    manifest_bytes = build_transfer_manifest(inventory, dataset_ref, prefix)
    expected[manifest_name] = len(manifest_bytes)
    manifest_hash = sha256_bytes(manifest_bytes)

    # A dataset version is an exact snapshot. Every file needs a token in this
    # run, because files that are not listed are dropped from the new version.
    tokens: list[str] = []
    uploaded: list[str] = []
    if upload:
        def send(item: dict, worker_client: KaggleRestClient) -> tuple[str, str]:
            remote_name = remote_names[item["name"]]
            upload_name = f"{prefix}/{remote_name}" if prefix else remote_name
            return worker_client.upload_path(Path(item["path"]), upload_name), remote_name

        if upload_workers > 1:
            from concurrent.futures import ThreadPoolExecutor

            pool = [client] + [client.clone() for _ in range(upload_workers - 1)]
            with ThreadPoolExecutor(max_workers=upload_workers) as executor:
                futures = [
                    executor.submit(send, item, pool[index % upload_workers])
                    for index, item in enumerate(inventory)
                ]
                for future in futures:
                    token, remote_name = future.result()
                    tokens.append(token)
                    uploaded.append(remote_name)
        else:
            for item in inventory:
                token, remote_name = send(item, client)
                tokens.append(token)
                uploaded.append(remote_name)

        manifest_upload_name = f"{prefix}/{manifest_name}" if prefix else manifest_name
        token = client.upload_bytes(manifest_bytes, manifest_upload_name)
        tokens.append(token)
        uploaded.append(manifest_name)

    version_response = client.create_dataset_version(dataset_ref, version_notes, tokens) if upload else None

    # Version processing is asynchronous; the file listing fills in over time.
    deadline = time.time() + wait_timeout
    while True:
        final_remote = client.list_dataset_files(dataset_ref)
        missing = sorted(name for name, size in expected.items() if final_remote.get(name) != size)
        if not missing or time.time() >= deadline:
            break
        time.sleep(poll_interval)
    if missing:
        raise RuntimeError(f"remote Kaggle inventory/size verification failed; missing or mismatched: {missing[:30]}")

    hashes_verified = 0
    if verify_remote_hashes:
        def check(item: dict, worker_client: KaggleRestClient) -> str:
            remote_name = remote_names[item["name"]]
            actual = worker_client.remote_sha256(dataset_ref, remote_name)
            if actual != item["sha256"]:
                raise RuntimeError(f"remote SHA-256 mismatch: {remote_name}")
            return remote_name

        if workers > 1:
            from concurrent.futures import ThreadPoolExecutor

            pool = [client] + [client.clone() for _ in range(workers - 1)]
            with ThreadPoolExecutor(max_workers=workers) as executor:
                futures = [
                    executor.submit(check, item, pool[index % workers])
                    for index, item in enumerate(inventory)
                ]
                for future in futures:
                    future.result()
                    hashes_verified += 1
        else:
            for item in inventory:
                check(item, client)
                hashes_verified += 1
        actual_manifest_hash = client.remote_sha256(dataset_ref, manifest_name)
        if actual_manifest_hash != manifest_hash:
            raise RuntimeError("remote transfer manifest SHA-256 mismatch")
        hashes_verified += 1

    return {
        "status": "TRANSFER_VERIFIED" if verify_remote_hashes else "TRANSFER_SIZE_VERIFIED_ONLY",
        "mode": "UPLOAD_AND_VERIFY" if upload else "VERIFY_ONLY",
        "dataset": dataset_ref,
        "requested_prefix": prefix,
        "remote_prefix": "",
        "prefix_note": "Kaggle removes a single top-level folder, so remote files are flat at the dataset root.",
        "archive_guard_note": "Archive file names get a .bin suffix so Kaggle does not unpack them; bytes are unchanged.",
        "archive_renamed_count": len(guarded),
        "archive_renamed_map": guarded,
        "source_file_count": len(inventory),
        "source_total_bytes": sum(item["size"] for item in inventory),
        "uploaded_count": len(uploaded),
        "uploaded_names": uploaded,
        "hashes_verified_count": hashes_verified,
        "remote_expected_file_count": len(expected),
        "remote_file_count": len(final_remote),
        "manifest_sha256": manifest_hash,
        "dataset_version_response": version_response,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path("data/output/xauusd_all"))
    parser.add_argument("--dataset-ref", default=DEFAULT_DATASET)
    parser.add_argument("--remote-prefix", default=DEFAULT_PREFIX)
    parser.add_argument("--version-notes", default="XAUUSD flat archive: M1 plus verified derived timeframes")
    parser.add_argument("--skip-remote-hash", action="store_true")
    parser.add_argument("--execute", action="store_true", help="actually upload and publish a Kaggle dataset version")
    parser.add_argument("--verify-only", action="store_true", help="verify existing remote files; no upload or new version")
    parser.add_argument("--workers", type=int, default=1, help="parallel download workers for the read-back check (default 1)")
    parser.add_argument("--upload-workers", type=int, default=1, help="parallel upload workers (default 1; Kaggle returned 404 with 6)")
    parser.add_argument("--report", type=Path, default=Path("reports/storage/xauusd_kaggle_transfer_report.json"))
    args = parser.parse_args()

    inventory = inventory_flat_directory(args.source_dir)
    summary = {
        "source_dir": str(args.source_dir.resolve()),
        "file_count": len(inventory),
        "total_bytes": sum(item["size"] for item in inventory),
        "first_10_files": inventory[:10],
        "execute": args.execute,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not args.execute and not args.verify_only:
        print("DRY_RUN_ONLY: no Kaggle upload or dataset version was created.")
        return 0

    result = transfer_directory(
        args.source_dir,
        dataset_ref=args.dataset_ref,
        remote_prefix=args.remote_prefix,
        version_notes=args.version_notes,
        verify_remote_hashes=not args.skip_remote_hash,
        upload=not args.verify_only,
        workers=max(1, args.workers),
        upload_workers=max(1, args.upload_workers),
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

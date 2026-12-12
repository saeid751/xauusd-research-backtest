#!/usr/bin/env python3
"""Package a flat XAUUSD archive into GitHub Release-sized ZIP assets.

The source directory is read-only. Each ZIP contains files under one
xauusd_all/ root. No GitHub upload is attempted; upload the resulting ZIP parts,
release_manifest.json and SHA256SUMS.txt to a dedicated GitHub Release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any

DEFAULT_MAX_ASSET_BYTES = int(1.8 * 1024**3)
ZIP_HEADROOM = 1024 * 1024


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_inventory(source_dir: Path) -> list[dict[str, Any]]:
    root = source_dir.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"source directory not found: {root}")
    entries = sorted(root.iterdir(), key=lambda p: p.name)
    nested = [p.name for p in entries if p.is_dir()]
    if nested:
        raise ValueError(f"source directory must be flat; found subdirectories: {nested[:20]}")
    if any(p.is_symlink() for p in entries):
        raise ValueError("symlinks are not allowed in the release source")
    files = [p for p in entries if p.is_file()]
    if not files:
        raise ValueError("source directory is empty")
    result = []
    for path in files:
        size = path.stat().st_size
        if size <= 0:
            raise ValueError(f"zero-byte file is not eligible: {path.name}")
        result.append({
            "name": path.name,
            "path": str(path),
            "size": size,
            "sha256": sha256_file(path),
        })
    return result


def package_release_parts(
    source_dir: Path,
    output_dir: Path,
    *,
    max_asset_bytes: int = DEFAULT_MAX_ASSET_BYTES,
) -> dict[str, Any]:
    if max_asset_bytes <= ZIP_HEADROOM:
        raise ValueError("max_asset_bytes is too small")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"output directory is not empty: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    inventory = source_inventory(source_dir)
    threshold = max_asset_bytes - ZIP_HEADROOM

    groups: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    current_bytes = 0
    for item in inventory:
        if item["size"] > threshold:
            raise ValueError(
                f"single file exceeds safe per-asset size; split/repackage separately: "
                f"{item['name']} ({item['size']} bytes)"
            )
        if current and current_bytes + item["size"] > threshold:
            groups.append(current)
            current = []
            current_bytes = 0
        current.append(item)
        current_bytes += item["size"]
    if current:
        groups.append(current)
    if len(groups) + 2 > 1000:
        raise ValueError(f"release would exceed 1,000 assets: {len(groups) + 2}")

    parts = []
    for index, group in enumerate(groups, start=1):
        name = f"xauusd_all_part_{index:03d}.zip"
        archive_path = output_dir / name
        with zipfile.ZipFile(
            archive_path, "w", compression=zipfile.ZIP_STORED, allowZip64=True
        ) as archive:
            for item in group:
                archive.write(item["path"], arcname=f"xauusd_all/{item['name']}")
        size = archive_path.stat().st_size
        if size >= max_asset_bytes:
            raise RuntimeError(f"release asset exceeded configured cap: {name} ({size} bytes)")
        # Verify the packaged members byte-for-byte against the source hashes.
        with zipfile.ZipFile(archive_path, "r") as archive:
            for item in group:
                member = f"xauusd_all/{item['name']}"
                digest = hashlib.sha256()
                with archive.open(member, "r") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                if digest.hexdigest() != item["sha256"]:
                    raise RuntimeError(f"packaged member hash mismatch: {member}")
        parts.append({
            "asset": name,
            "bytes": size,
            "sha256": sha256_file(archive_path),
            "file_count": len(group),
            "files": [{"name": x["name"], "size": x["size"], "sha256": x["sha256"]} for x in group],
        })

    manifest = {
        "schema_version": 1,
        "source_directory": str(source_dir.resolve()),
        "source_file_count": len(inventory),
        "source_total_bytes": sum(x["size"] for x in inventory),
        "max_asset_bytes": max_asset_bytes,
        "parts": parts,
    }
    manifest_path = output_dir / "release_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sums_path = output_dir / "SHA256SUMS.txt"
    sums = [f"{part['sha256']}  {part['asset']}" for part in parts]
    sums.append(f"{sha256_file(manifest_path)}  release_manifest.json")
    sums_path.write_text("\n".join(sums) + "\n", encoding="utf-8")
    return {
        "status": "RELEASE_ASSETS_PACKAGED",
        "source_file_count": len(inventory),
        "source_total_bytes": manifest["source_total_bytes"],
        "asset_count": len(parts) + 2,
        "parts": [{"asset": p["asset"], "bytes": p["bytes"], "sha256": p["sha256"], "file_count": p["file_count"]} for p in parts],
        "manifest": "release_manifest.json",
        "checksums": "SHA256SUMS.txt",
        "output_dir": str(output_dir.resolve()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path("data/output/xauusd_all"))
    parser.add_argument("--output-dir", type=Path, default=Path("release_assets/xauusd_all"))
    parser.add_argument("--max-asset-bytes", type=int, default=DEFAULT_MAX_ASSET_BYTES)
    args = parser.parse_args()
    result = package_release_parts(args.source_dir, args.output_dir, max_asset_bytes=args.max_asset_bytes)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

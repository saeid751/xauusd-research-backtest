#!/usr/bin/env python3
"""Independent verifier for XAUUSD GitHub Release assets.

This script only READS release metadata by default. It downloads files only
when --confirm-download is given. It never overwrites an existing valid file.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import tempfile
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

GITHUB_API = "https://api.github.com"
DEFAULT_TAG_PREFIX = "xauusd-data-"
DEFAULT_OUTPUT_DIR = "data/raw/dukascopy"


def _token() -> Optional[str]:
    for env in ("GITHUB_TOKEN", "GH_TOKEN"):
        v = os.environ.get(env)
        if v:
            return v
    # try gh CLI
    try:
        import subprocess
        out = subprocess.check_output(["gh", "auth", "token"], stderr=subprocess.DEVNULL, text=True)
        out = out.strip()
        if out:
            return out
    except Exception:
        pass
    return None


def _headers(token: Optional[str]) -> Dict[str, str]:
    h = {"Accept": "application/vnd.github+json", "User-Agent": "xauusd-verify/1.0"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def fetch_releases(owner: str, repo: str, token: Optional[str] = None) -> List[Dict[str, Any]]:
    releases: List[Dict[str, Any]] = []
    page = 1
    while True:
        url = f"{GITHUB_API}/repos/{owner}/{repo}/releases?per_page=100&page={page}"
        req = urllib.request.Request(url, headers=_headers(token))
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if not isinstance(data, list) or not data:
            break
        releases.extend(data)
        if len(data) < 100:
            break
        page += 1
    return releases


def _parse_digest(digest: Optional[str]) -> Optional[str]:
    if not digest:
        return None
    # github digest format: "sha256:hex"
    if ":" in digest:
        return digest.split(":", 1)[1]
    return digest


def classify_asset(name: str) -> str:
    low = name.lower()
    if "bid" in low:
        return "bid"
    if "ask" in low:
        return "ask"
    return "unknown"


def extract_assets(release: Dict[str, Any]) -> List[Dict[str, Any]]:
    tag = release.get("tag_name")
    published = release.get("published_at")
    out = []
    for a in release.get("assets", []) or []:
        out.append({
            "tag": tag,
            "release_name": release.get("name"),
            "published_at": published,
            "asset_name": a.get("name"),
            "size": a.get("size"),
            "download_url": a.get("browser_download_url"),
            "digest": _parse_digest(a.get("digest")),
            "content_type": a.get("content_type"),
            "kind": classify_asset(a.get("name", "")),
        })
    return out


def filter_releases(releases: List[Dict[str, Any]], tag_prefix: str, months: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    out = []
    for r in releases:
        tag = r.get("tag_name") or ""
        if not tag.startswith(tag_prefix):
            continue
        if months:
            # month string like 2026-03 must appear in tag
            if not any(m in tag for m in months):
                continue
        out.append(r)
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_local(path: Path, expected_size: Optional[int], expected_sha: Optional[str]) -> Dict[str, Any]:
    res = {"path": str(path), "exists": path.exists(), "size_ok": False, "sha_ok": False, "valid": False}
    if not path.exists():
        return res
    try:
        sz = path.stat().st_size
    except OSError:
        return res
    res["actual_size"] = sz
    if expected_size is not None:
        res["size_ok"] = (sz == expected_size)
    else:
        res["size_ok"] = True
    if expected_sha is not None:
        try:
            actual = sha256_file(path)
            res["actual_sha256"] = actual
            res["sha_ok"] = (actual == expected_sha)
        except OSError:
            res["sha_ok"] = False
    else:
        res["sha_ok"] = True
    res["valid"] = res["exists"] and res["size_ok"] and res["sha_ok"]
    return res


def download_asset(asset: Dict[str, Any], dest: Path, token: Optional[str]) -> Dict[str, Any]:
    url = asset["download_url"]
    expected_size = asset.get("size")
    expected_sha = asset.get("digest")
    # skip if valid
    v = verify_local(dest, expected_size, expected_sha)
    if v["valid"]:
        return {"status": "skipped_valid", "path": str(dest), "size": expected_size, "sha256": expected_sha}
    dest.parent.mkdir(parents=True, exist_ok=True)
    # atomic download to temp then rename
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", dir=str(dest.parent))
    tmp_path = Path(tmp)
    try:
        req = urllib.request.Request(url, headers=_headers(token))
        with urllib.request.urlopen(req, timeout=300) as resp:
            with os.fdopen(fd, "wb") as f:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
        # verify
        v2 = verify_local(tmp_path, expected_size, expected_sha)
        if not v2["valid"]:
            tmp_path.unlink(missing_ok=True)
            return {"status": "failed_verify", "path": str(dest), "detail": v2}
        os.replace(str(tmp_path), str(dest))
        return {"status": "downloaded", "path": str(dest), "size": expected_size, "sha256": expected_sha}
    except Exception as e:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
        return {"status": "error", "path": str(dest), "error": str(e)}


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Verify (and optionally download) XAUUSD release assets")
    p.add_argument("--owner", default="saeid751")
    p.add_argument("--repo", default="xauusd-research-backtest")
    p.add_argument("--tag-prefix", default=DEFAULT_TAG_PREFIX)
    p.add_argument("--months", nargs="*", help="Month strings like 2026-03")
    p.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    p.add_argument("--confirm-download", action="store_true", help="Actually download files")
    p.add_argument("--json-out", default=None)
    p.add_argument("--csv-out", default=None)
    p.add_argument("--dry-run", action="store_true", help="Only print total size, no metadata files")
    args = p.parse_args(argv)

    token = _token()
    releases = fetch_releases(args.owner, args.repo, token)
    sel = filter_releases(releases, args.tag_prefix, args.months)

    assets: List[Dict[str, Any]] = []
    for r in sel:
        assets.extend(extract_assets(r))

    total_size = sum(a.get("size") or 0 for a in assets)

    # build per-asset report
    out_dir = Path(args.output_dir)
    report_rows = []
    for a in assets:
        dest = out_dir / (a["tag"] or "unknown") / (a["asset_name"] or "asset")
        v = verify_local(dest, a.get("size"), a.get("digest"))
        row = dict(a)
        row["local_path"] = str(dest)
        row["local_valid"] = v["valid"]
        row["local_size"] = v.get("actual_size")
        row["local_sha256"] = v.get("actual_sha256")
        report_rows.append(row)

    if args.dry_run:
        print(f"releases={len(sel)} assets={len(assets)} total_bytes={total_size}")
        return 0

    # download if confirmed
    download_results = []
    if args.confirm_download:
        for a in assets:
            dest = out_dir / (a["tag"] or "unknown") / (a["asset_name"] or "asset")
            res = download_asset(a, dest, token)
            download_results.append(res)

    summary = {
        "owner": args.owner,
        "repo": args.repo,
        "tag_prefix": args.tag_prefix,
        "months": args.months,
        "releases": len(sel),
        "assets": len(assets),
        "total_bytes": total_size,
        "download_results": download_results,
    }

    # print human summary
    print(f"Releases: {len(sel)}  Assets: {len(assets)}  Total bytes: {total_size}")
    for a in assets:
        print(f"  [{a['kind']}] {a['tag']} {a['asset_name']} size={a['size']} sha256={a['digest']}")

    if args.json_out:
        Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump({"summary": summary, "assets": report_rows, "downloads": download_results}, f, indent=2)

    if args.csv_out:
        Path(args.csv_out).parent.mkdir(parents=True, exist_ok=True)
        fieldnames = ["tag", "asset_name", "kind", "size", "digest", "published_at", "download_url", "local_path", "local_valid"]
        with open(args.csv_out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            for row in report_rows:
                w.writerow({k: row.get(k) for k in fieldnames})

    return 0


if __name__ == "__main__":
    sys.exit(main())

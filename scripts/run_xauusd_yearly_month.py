#!/usr/bin/env python3
"""One-month XAUUSD archive runner: raw v2-first, then v1, and session-only research v2."""
from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys, tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from scripts import package_xauusd_month as raw_package
from scripts import build_xauusd_research_session_dataset as research_builder

def month_bounds(month):
    if len(month) != 7 or month[4] != "-": raise ValueError("month must be YYYY-MM")
    y, m = map(int, month.split("-"))
    return date(y,m,1), date(y+(m==12),1 if m==12 else m+1,1)

def raw_release_candidates(month):
    start,end=month_bounds(month)
    prefix=f"xauusd-data-{month}-{start.isoformat()}-{end.isoformat()}"
    return [f"{prefix}-v2",f"{prefix}-v1"]

def raw_asset_candidates(month, tag):
    legacy = f"xauusd-{month}.tar.gz"
    versioned = f"xauusd-{month}-v2.tar.gz"
    return [versioned, legacy] if tag.endswith("-v2") else [legacy]

def resolve_raw_asset_name(tag, month, repository):
    result = subprocess.run(["gh", "api", f"repos/{repository}/releases/tags/{tag}"],
                            capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"cannot inspect assets for existing Release {tag}: {result.stderr.strip()}")
    assets = {item["name"] for item in json.loads(result.stdout).get("assets", [])}
    for candidate in raw_asset_candidates(month, tag):
        if candidate in assets:
            return candidate
    raise RuntimeError(f"{tag}: no recognized raw archive asset; found {sorted(assets)}")

def release_exists(tag, repository):
    r=subprocess.run(["gh","api",f"repos/{repository}/releases/tags/{tag}"],capture_output=True,text=True)
    if r.returncode==0: return True
    error=(r.stderr+r.stdout).lower()
    if "http 404" in error or "not found" in error: return False
    raise RuntimeError(f"Release lookup failed for {tag}: {r.stderr.strip()}")

def download_release(tag,asset,directory):
    directory.mkdir(parents=True,exist_ok=True)
    subprocess.run(["gh","release","download",tag,"--pattern",asset,"--dir",str(directory)],check=True)
    path=directory/asset
    if not path.is_file() or path.stat().st_size==0: raise RuntimeError(f"missing/empty asset {tag}/{asset}")
    return path

def publish(tag,asset,title,notes):
    subprocess.run(["gh","release","create",tag,str(asset),"--title",title,"--notes",notes],check=True)

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def run(a):
    month=a.month
    start,end=month_bounds(month)
    repo=os.environ.get("GITHUB_REPOSITORY")
    if not repo: raise RuntimeError("GITHUB_REPOSITORY is required")
    a.raw_root.mkdir(parents=True,exist_ok=True); a.dist_dir.mkdir(parents=True,exist_ok=True); a.report_dir.mkdir(parents=True,exist_ok=True)
    raw_tag=next((tag for tag in raw_release_candidates(month) if release_exists(tag,repo)),None)
    raw_asset=resolve_raw_asset_name(raw_tag,month,repo) if raw_tag else f"xauusd-{month}-v2.tar.gz"
    raw_bundle=a.dist_dir/raw_asset
    if raw_tag:
        with tempfile.TemporaryDirectory() as td:
            downloaded=download_release(raw_tag,raw_asset,Path(td))
            raw_manifest=raw_package.restore_bundle(downloaded,month,a.raw_root,10000)
            raw_bundle.write_bytes(downloaded.read_bytes())
        raw_status="REUSED_VERIFIED_RELEASE"
    else:
        subprocess.run([sys.executable,str(ROOT/"scripts/download_xauusd.py"),
            "--start",start.isoformat(),"--end",end.isoformat(),"--sides","bid","ask",
            "--download-only","--retries","3","--retry-delay","5","--strict"],cwd=ROOT,check=True)
        raw_manifest=raw_package.write_bundle(month,a.raw_root,raw_bundle,10000)
        raw_tag=raw_release_candidates(month)[0]
        publish(raw_tag,raw_bundle,f"XAUUSD {month} M1 Bid/Ask raw v2",
            "Immutable monthly raw Bid/Ask archive. Strict monthly archive QC passed.")
        raw_status="EXTRACTED_QC_PASSED_AND_PUBLISHED"
        with tempfile.TemporaryDirectory() as td:
            check=download_release(raw_tag,raw_asset,Path(td))
            raw_package.verify_bundle(check,month,10000)
            if digest(check)!=digest(raw_bundle): raise RuntimeError("published raw asset checksum differs")
    raw_package.verify_bundle(raw_bundle,month,10000)

    research_tag=f"xauusd-research-session-{month}-v2"
    research_asset=f"xauusd-{month}-session-research-v2.tar.gz"
    research_bundle=a.dist_dir/research_asset
    if release_exists(research_tag,repo):
        with tempfile.TemporaryDirectory() as td:
            downloaded=download_release(research_tag,research_asset,Path(td))
            research_manifest=research_builder.verify(downloaded,month,raw_root=a.raw_root)
            research_bundle.write_bytes(downloaded.read_bytes())
        research_status="REUSED_VERIFIED_V2_RELEASE"
    else:
        research_manifest=research_builder.build(month,a.raw_root,research_bundle,
            a.report_dir/f"xauusd_{month}_research_session_qc.md")
        research_builder.verify(research_bundle,month,raw_root=a.raw_root)
        publish(research_tag,research_bundle,f"XAUUSD {month} session-only research v2",
            "Derived session-only M1 Bid/Ask. Raw lineage, SHA-256, session coverage and gap QC verified. No missing bars synthesized.")
        research_status="BUILT_QC_PASSED_AND_PUBLISHED"
        with tempfile.TemporaryDirectory() as td:
            check=download_release(research_tag,research_asset,Path(td))
            research_manifest=research_builder.verify(check,month,raw_root=a.raw_root)
            if digest(check)!=digest(research_bundle): raise RuntimeError("published research asset checksum differs")

    result={"month":month,"status":"PASS","raw_status":raw_status,"raw_release_tag":raw_tag,
        "raw_bundle_sha256":digest(raw_bundle),"raw_bid_rows":raw_manifest["files"]["bid"]["rows"],
        "raw_ask_rows":raw_manifest["files"]["ask"]["rows"],"research_status":research_status,
        "research_release_tag":research_tag,"research_bundle_sha256":digest(research_bundle),
        "research_bid_rows":research_manifest["files"]["bid"]["research_rows"],
        "research_ask_rows":research_manifest["files"]["ask"]["research_rows"],
        "expected_session_minutes":research_manifest["expected_session_minutes"],
        "missing_expected_session_minutes":research_manifest.get("missing_expected_session_minutes", research_manifest["expected_session_minutes"] - research_manifest["files"]["bid"]["research_rows"]),
        "longest_missing_run_minutes":research_manifest.get("longest_missing_run_minutes", 0),
        "session_coverage":research_manifest.get("session_coverage", research_manifest["files"]["bid"]["research_rows"] / max(research_manifest["expected_session_minutes"], 1)),
        "negative_in_session_spread_rows":research_manifest["negative_in_session_spread_rows"]}
    (a.report_dir/f"{month}.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--month",required=True); p.add_argument("--raw-root",type=Path,default=Path("data/raw/dukascopy"))
    p.add_argument("--dist-dir",type=Path,default=Path("dist")); p.add_argument("--report-dir",type=Path,default=Path("reports/yearly"))
    a=p.parse_args()
    try: run(a)
    except Exception as exc:
        a.report_dir.mkdir(parents=True,exist_ok=True)
        (a.report_dir/f"{a.month}.json").write_text(json.dumps({"month":a.month,"status":"FAIL","error":f"{type(exc).__name__}: {exc}"},ensure_ascii=False,indent=2),encoding="utf-8")
        raise
if __name__=="__main__": main()

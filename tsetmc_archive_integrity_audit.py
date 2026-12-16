#!/usr/bin/env python3
"""Resumable, bounded read-back integrity audit for TSETMC daily raw archive."""
from __future__ import annotations
import argparse, hashlib, json, os, gzip
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import date
import tsetmc_market_archive as archive

TERMINAL={"PASS","NO_DATA"}

def audit_one(item:dict)->dict:
    key=str(item.get("date",""))
    result={"date":key,"audit_status":"FAIL"}
    try:
        if len(key)!=8 or not key.isdigit():
            raise ValueError("invalid manifest date")
        day=date.fromisoformat(f"{key[:4]}-{key[4:6]}-{key[6:]}")
        raw_path=item.get("raw_path")
        if not raw_path:
            raise ValueError("manifest raw_path missing")
        path=Path(raw_path)
        if path.name!=f"{key}.json.gz" or path.parent.name!=key[:4]:
            raise ValueError(f"raw_path/date mismatch: {path}")
        if not path.is_file():
            raise FileNotFoundError(str(path))
        compressed=path.read_bytes()
        if len(compressed)!=item.get("compressed_bytes"):
            raise ValueError("compressed_bytes mismatch")
        if hashlib.sha256(compressed).hexdigest()!=item.get("compressed_sha256"):
            raise ValueError("compressed_sha256 mismatch")
        raw=gzip.decompress(compressed)
        if len(raw)!=item.get("raw_bytes"):
            raise ValueError("raw_bytes mismatch")
        if hashlib.sha256(raw).hexdigest()!=item.get("raw_sha256"):
            raise ValueError("raw_sha256 mismatch")
        rows=archive.parse_list_response(raw,archive.DAILY_MEMBER)
        qa=archive.validate_daily_rows(rows,day)
        for field in ("row_count","distinct_insCode","duplicate_insCode","invalid_insCode","missing_required_fields"):
            if field in item and qa[field]!=item[field]:
                raise ValueError(f"{field} mismatch: manifest={item[field]} readback={qa[field]}")
        expected="PASS" if rows else "NO_DATA"
        if item.get("status")!=expected:
            raise ValueError(f"status mismatch: manifest={item.get('status')} readback={expected}")
        result.update({"audit_status":"PASS","raw_path":str(path),"compressed_bytes":len(compressed),
                       "raw_bytes":len(raw),"compressed_sha256":hashlib.sha256(compressed).hexdigest(),
                       "raw_sha256":hashlib.sha256(raw).hexdigest(),**qa})
    except Exception as exc:
        result.update({"error_type":type(exc).__name__,"error":str(exc)})
    return result

def load_audited_dates(path:Path, latest_manifest:dict[str,dict]|None=None)->set[str]:
    """Skip only a PASS audit for the same immutable raw artifact as the latest manifest.

    Legacy audit rows without SHA fields remain reusable only when path and both
    byte counts match. New audit rows also bind to the manifest's raw/compressed
    SHA-256 values, so a replacement attempt for the same date is audited again.
    """
    latest={}
    if not path.exists(): return set()
    with path.open("r",encoding="utf-8") as f:
        for line in f:
            if not line.strip(): continue
            item=json.loads(line)
            key=item.get("date")
            if key: latest[key]=item
    passed=set()
    for key,item in latest.items():
        if item.get("audit_status")!="PASS":
            continue
        if latest_manifest is None:
            passed.add(key)
            continue
        source=latest_manifest.get(key)
        if not source or source.get("status") not in TERMINAL:
            continue
        identity_fields=("raw_path","compressed_bytes","raw_bytes")
        if any(item.get(field)!=source.get(field) for field in identity_fields):
            continue
        for field in ("compressed_sha256","raw_sha256"):
            if item.get(field) is not None and item.get(field)!=source.get(field):
                break
        else:
            passed.add(key)
    return passed

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",default="data/raw/tsetmc_market_daily")
    ap.add_argument("--manifest",default="data/manifests/tsetmc_daily_manifest.jsonl")
    ap.add_argument("--audit-manifest",default="data/manifests/tsetmc_integrity_audit.jsonl")
    ap.add_argument("--max-files",type=int,default=100)
    ap.add_argument("--workers",type=int,default=16)
    args=ap.parse_args()
    if args.max_files<1: raise SystemExit("--max-files must be >= 1")
    if args.workers<1 or args.workers>32: raise SystemExit("--workers must be between 1 and 32")
    source=Path(args.manifest); audit_path=Path(args.audit_manifest)
    latest=archive.load_latest_manifest_entries(source)
    audited=load_audited_dates(audit_path,latest)
    pending=[latest[k] for k in sorted(latest)
             if latest[k].get("status") in TERMINAL and k not in audited]
    batch=pending[:args.max_files]
    audit_path.parent.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results=list(pool.map(audit_one,batch))
    good=sum(x["audit_status"]=="PASS" for x in results)
    bad=len(results)-good
    with audit_path.open("a",encoding="utf-8") as out:
        for result in results:
            out.write(json.dumps(result,ensure_ascii=False)+"\n")
        out.flush()
        os.fsync(out.fileno())
    remaining=max(0,len(pending)-len(batch))
    print(json.dumps({"batch_checked":len(batch),"pass":good,"fail":bad,
        "remaining_not_yet_audited":remaining,"audit_manifest":str(audit_path),
        "workers":args.workers,"raw_files_modified":0,
        "status":"PASS" if bad==0 else "NEEDS_REVIEW"},ensure_ascii=False),flush=True)
    return 0 if bad==0 else 2

if __name__=="__main__": raise SystemExit(main())

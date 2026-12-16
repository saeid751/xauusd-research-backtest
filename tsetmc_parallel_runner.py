#!/usr/bin/env python3
"""Threaded, resumable TSETMC archive runner with O(manifest) resume selection."""
from __future__ import annotations
import argparse, concurrent.futures, json, threading, time
from pathlib import Path
import tsetmc_market_archive as archive

_LOCK=threading.Lock()
_APPEND=archive.append_manifest
def safe_append(path:Path,entry:dict)->None:
    with _LOCK: _APPEND(path,entry)
archive.append_manifest=safe_append

TERMINAL={"PASS","NO_DATA"}

def select_pending_dates(sessions, latest):
    """Use append-only manifest checkpoints; never hash thousands of files on every resume.

    Existing raw files without a terminal manifest are verified/recovered by extract_day.
    Full integrity read-back is a separate bounded audit and is not implied by this selection.
    """
    pending=[]
    for day in sessions:
        item=latest.get(day.strftime("%Y%m%d"))
        if item and item.get("status") in TERMINAL and item.get("raw_path"):
            continue
        pending.append(day)
    return pending

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--start",default="2003-01-01")
    ap.add_argument("--end",default="2026-12-13")
    ap.add_argument("--root",default="data/raw/tsetmc_market_daily")
    ap.add_argument("--manifest",default="data/manifests/tsetmc_daily_manifest.jsonl")
    ap.add_argument("--workers",type=int,default=2)
    ap.add_argument("--timeout",type=float,default=15.0)
    ap.add_argument("--max-bytes",type=int,default=25*1024*1024)
    ap.add_argument("--sleep",type=float,default=0.5)
    ap.add_argument("--max-sessions",type=int,default=None)
    ap.add_argument("--dry-run",action="store_true")
    args=ap.parse_args()
    if not 1<=args.workers<=2: raise SystemExit("workers must be 1 or 2 on CPU Basic")
    if args.max_sessions is None:
        args.max_sessions = 100
    if not 1 <= args.max_sessions <= 100:
        raise SystemExit("--max-sessions must be between 1 and 100; use bounded sequential chunks")
    start=archive.date.fromisoformat(args.start); end=archive.date.fromisoformat(args.end)
    sessions=archive.candidate_market_dates(start,end)
    manifest=Path(args.manifest); root=Path(args.root)
    latest=archive.load_latest_manifest_entries(manifest)
    pending=select_pending_dates(sessions,latest)
    if args.max_sessions is not None: pending=pending[:max(0,args.max_sessions)]
    terminal=sum(1 for d in sessions if (latest.get(d.strftime("%Y%m%d")) or {}).get("status") in TERMINAL and (latest.get(d.strftime("%Y%m%d")) or {}).get("raw_path"))
    print(json.dumps({"mode":"DRY_RUN" if args.dry_run else "THREADED_BULK",
        "workers":args.workers,"candidate_dates":len(sessions),
        "manifest_terminal_dates":terminal,"pending_this_run":len(pending),
        "first_pending":pending[0].isoformat() if pending else None,
        "last_pending":pending[-1].isoformat() if pending else None,
        "raw_root":str(root),"manifest":str(manifest),"raw_overwrite":False,
        "resume_selection":"manifest-only; no full-archive hashing on startup"},ensure_ascii=False),flush=True)
    if args.dry_run or not pending: return 0
    def work(day):
        key=day.strftime("%Y%m%d")
        try: result=archive.extract_day(day,root,manifest,args.max_bytes,args.timeout)
        except Exception as exc:
            result={"date":key,"status":"FAIL","error":type(exc).__name__,"detail":str(exc),"at_utc":archive.utc_now()}
            archive.append_manifest(manifest,result)
        time.sleep(max(0,args.sleep))
        return result
    good=empty=bad=done=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs={ex.submit(work,d):d for d in pending}
        for fut in concurrent.futures.as_completed(futs):
            d=futs[fut]; done+=1
            try: item=fut.result()
            except Exception as exc: item={"date":d.strftime("%Y%m%d"),"status":"FAIL","detail":str(exc)}
            if item.get("status")=="PASS": good+=1
            elif item.get("status")=="NO_DATA": empty+=1
            else: bad+=1
            if done==1 or done%10==0 or done==len(pending):
                print(json.dumps({"progress":done,"total":len(pending),"date":item.get("date"),
                    "status":item.get("status"),"pass":good,"no_data":empty,"fail":bad},ensure_ascii=False),flush=True)
    latest=archive.load_latest_manifest_entries(manifest)
    unresolved=[d.strftime("%Y%m%d") for d in sessions
        if not ((latest.get(d.strftime("%Y%m%d")) or {}).get("status") in TERMINAL
        and (latest.get(d.strftime("%Y%m%d")) or {}).get("raw_path"))]
    print(json.dumps({"summary":{"pass":good,"no_data":empty,"fail":bad},
        "manifest_coverage":{"candidate_dates":len(sessions),"manifest_unresolved_dates":len(unresolved),
        "unresolved_sample":unresolved[:30],"status":"PASS" if not unresolved else "INCOMPLETE"},
        "integrity_readback":"NOT_PERFORMED; run the separate bounded SHA256/gzip/JSON audit",
        "note":"Manifest coverage is not equivalent to verified raw-file integrity."},ensure_ascii=False),flush=True)
    return 0 if bad==0 and not unresolved else 2

if __name__=="__main__": raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only reconciliation of TSETMC daily raw files, manifest, and candidate dates."""
from __future__ import annotations
import argparse, collections, json
from pathlib import Path
from datetime import date
import tsetmc_market_archive as archive

TERMINAL={"PASS","NO_DATA"}

def reconcile(root:Path, manifest:Path, start:date, end:date)->dict:
    all_lines=[line for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()] if manifest.exists() else []
    latest=archive.load_latest_manifest_entries(manifest)
    sessions=archive.candidate_market_dates(start,end)
    candidate={d.strftime("%Y%m%d") for d in sessions}
    raw_paths=sorted(root.glob("*/*.json.gz"))
    raw_by_date=collections.defaultdict(list)
    for p in raw_paths:
        key=p.name.replace(".json.gz","")
        raw_by_date[key].append(str(p))
    status_counts=collections.Counter()
    missing_raw=[]
    nonterminal=[]
    bad_status_shape=[]
    referenced=set()
    for key in sorted(candidate):
        item=latest.get(key)
        if not item:
            nonterminal.append({"date":key,"status":"MISSING_MANIFEST"})
            continue
        status=item.get("status")
        status_counts[str(status)]+=1
        raw=item.get("raw_path")
        if status in TERMINAL:
            if not raw:
                missing_raw.append({"date":key,"issue":"terminal_without_raw_path"})
            else:
                referenced.add(str(raw))
                raw_obj=Path(raw)
                if raw_obj.name!=f"{key}.json.gz" or raw_obj.parent.name!=key[:4]:
                    missing_raw.append({"date":key,"issue":"raw_path_date_mismatch","raw_path":raw})
                elif not raw_obj.is_file():
                    missing_raw.append({"date":key,"issue":"raw_file_missing","raw_path":raw})
            rows=item.get("row_count")
            if status=="PASS" and (not isinstance(rows,int) or rows<=0):
                bad_status_shape.append({"date":key,"status":status,"row_count":rows})
            if status=="NO_DATA" and rows!=0:
                bad_status_shape.append({"date":key,"status":status,"row_count":rows})
        else:
            nonterminal.append({"date":key,"status":status,"error":item.get("detail") or item.get("error")})
    raw_orphans=[p for p in map(str,raw_paths) if p not in referenced]
    duplicate_raw_dates={k:v for k,v in raw_by_date.items() if len(v)>1}
    outside_range=sorted(set(latest)-candidate)
    unresolved=len(nonterminal)+len(missing_raw)+len(bad_status_shape)
    report={
      "audit":"TSETMC_ARCHIVE_MANIFEST_RECONCILIATION",
      "range":{"start":start.isoformat(),"end":end.isoformat()},
      "candidate_dates":len(candidate),
      "manifest":{"line_count":len(all_lines),"unique_dates":len(latest),
                 "append_history_extra_records":len(all_lines)-len(latest),
                 "status_counts_within_range":dict(status_counts),
                 "dates_outside_range":len(outside_range),"outside_range_sample":outside_range[:20]},
      "raw_inventory":{"file_count":len(raw_paths),"unique_filename_dates":len(raw_by_date),
                       "duplicate_filename_dates":len(duplicate_raw_dates),
                       "duplicate_filename_sample":dict(list(duplicate_raw_dates.items())[:10]),
                       "orphan_files_not_referenced_by_latest_manifest":len(raw_orphans),
                       "orphan_sample":raw_orphans[:20]},
      "issues":{"missing_or_nonterminal_dates":len(nonterminal),"nonterminal_sample":nonterminal[:30],
                "missing_raw_files":len(missing_raw),"missing_raw_sample":missing_raw[:30],
                "status_row_count_inconsistencies":len(bad_status_shape),"status_shape_sample":bad_status_shape[:30]},
      "manifest_coverage_status":"PASS" if not unresolved and len(candidate)==sum(status_counts.values()) else "NEEDS_REVIEW",
      "raw_files_modified":0,
      "note":"This report reconciles paths and manifest state only; it does not replace per-file SHA256/gzip/JSON read-back or official trading-calendar validation."
    }
    return report

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",default="data/raw/tsetmc_market_daily")
    ap.add_argument("--manifest",default="data/manifests/tsetmc_daily_manifest.jsonl")
    ap.add_argument("--start",default="2003-01-01")
    ap.add_argument("--end",default="2026-12-13")
    ap.add_argument("--output",default="reports/tsetmc_archive_reconciliation.json")
    args=ap.parse_args()
    report=reconcile(Path(args.root),Path(args.manifest),date.fromisoformat(args.start),date.fromisoformat(args.end))
    output=Path(args.output); output.parent.mkdir(parents=True,exist_ok=True)
    tmp=output.with_suffix(output.suffix+".tmp")
    if tmp.exists(): raise RuntimeError(f"refusing to overwrite stale report temp: {tmp}")
    tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    tmp.replace(output)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report["manifest_coverage_status"]=="PASS" else 2

if __name__=="__main__": raise SystemExit(main())

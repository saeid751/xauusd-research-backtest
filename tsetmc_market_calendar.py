#!/usr/bin/env python3
"""Fetch/cache TSE and IFB index calendars and compare them with daily archive coverage."""
from __future__ import annotations
import argparse, gzip, hashlib, json
from pathlib import Path
from datetime import date
import tsetmc_market_archive as archive

INDEXES={
 "TSE":"32097828799138957",
 "IFB":"43685683301327984",
}
MEMBER="indexB2"

INDEX_VALUE_FIELDS=("xNivInuClMresIbs","xNivInuPbMresIbs","xNivInuPhMresIbs")

def classify_index_date(rows_by_index:dict[str,dict|None],
                        previous_by_index:dict[str,dict|None])->tuple[str,dict]:
    """Distinguish index carry-forward rows from dates with actual index movement.

    A date's mere presence in IndexB2 is not sufficient proof of a trading
    session: the endpoint can carry forward unchanged index values over
    holidays/closures. Close/high/low movement in either index is evidence of
    index movement, not definitive proof of stock trading; when the daily
    archive is empty such dates remain unresolved. A first-ever index row is
    kept separately as unverified.
    """
    evidence={}
    movement=False
    first_record=False
    for name,row in rows_by_index.items():
        if row is None:
            continue
        previous=previous_by_index.get(name)
        if previous is None:
            evidence[name]={"status":"FIRST_RECORD","changed_fields":[]}
            first_record=True
            continue
        changed=[field for field in INDEX_VALUE_FIELDS if row.get(field)!=previous.get(field)]
        evidence[name]={"status":"MOVEMENT" if changed else "UNCHANGED","changed_fields":changed}
        movement=movement or bool(changed)
    if movement:
        return "INDEX_MOVEMENT",evidence
    if first_record:
        return "FIRST_INDEX_RECORD",evidence
    return "INDEX_CARRY_FORWARD",evidence

def load_or_fetch(name:str, code:str, root:Path, timeout:float)->dict:
    root.mkdir(parents=True,exist_ok=True)
    path=root/f"{name.lower()}_{code}.json.gz"
    if path.exists():
        compressed=path.read_bytes()
        raw=gzip.decompress(compressed)
        source="existing_immutable_cache"
    else:
        url=f"{archive.BASE}/Index/GetIndexB2History/{code}"
        raw,status,ctype,attempts=archive.request_bytes(url,timeout=timeout,retries=3,max_bytes=5*1024*1024)
        if status!=200: raise RuntimeError(f"{name} calendar HTTP {status}")
        payload=json.loads(raw.decode("utf-8-sig"))
        rows=payload.get(MEMBER)
        if not isinstance(rows,list) or not rows: raise RuntimeError(f"{name} indexB2 is missing/empty")
        compressed=gzip.compress(raw,compresslevel=6,mtime=0)
        archive.write_immutable(path,compressed)
        source="downloaded_once"
    payload=json.loads(raw.decode("utf-8-sig"))
    rows=payload.get(MEMBER)
    if not isinstance(rows,list) or not rows: raise RuntimeError(f"{name} indexB2 is missing/empty")
    dates=set()
    bad=[]
    for row in rows:
        try:
            row_code=str(row.get("insCode",""))
            if row_code and row_code!=code: raise ValueError(f"index code mismatch {row_code}")
            key=str(row.get("dEven",""))
            if len(key)!=8 or not key.isdigit(): raise ValueError(f"invalid dEven {key}")
            date.fromisoformat(f"{key[:4]}-{key[4:6]}-{key[6:]}")
            dates.add(key)
        except Exception as exc:
            bad.append(str(exc))
    if bad: raise RuntimeError(f"{name} calendar has invalid rows: {bad[:5]}")
    if len(dates)!=len(rows):
        raise RuntimeError(f"{name} calendar has duplicate dates: rows={len(rows)} unique_dates={len(dates)}")
    rows_by_date={str(row["dEven"]):row for row in rows}
    ordered=sorted(rows_by_date)
    previous_by_date={key:(rows_by_date[ordered[i-1]] if i else None)
                       for i,key in enumerate(ordered)}
    return {"name":name,"code":code,"rows":len(rows),"unique_dates":len(dates),
            "first_date":min(dates),"last_date":max(dates),"dates":dates,
            "rows_by_date":rows_by_date,"previous_by_date":previous_by_date,
            "source":source,"raw_sha256":hashlib.sha256(raw).hexdigest(),
            "compressed_sha256":hashlib.sha256(compressed).hexdigest(),"path":str(path)}

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",default="data/reference/tsetmc_index_calendars")
    ap.add_argument("--manifest",default="data/manifests/tsetmc_daily_manifest.jsonl")
    ap.add_argument("--start",default="2003-01-01")
    ap.add_argument("--end",default="2026-12-13")
    ap.add_argument("--timeout",type=float,default=15)
    ap.add_argument("--output",default="reports/tsetmc_market_calendar_validation.json")
    args=ap.parse_args()
    root=Path(args.root)
    calendars={name:load_or_fetch(name,code,root,args.timeout) for name,code in INDEXES.items()}
    latest=archive.load_latest_manifest_entries(Path(args.manifest))
    sessions=archive.candidate_market_dates(date.fromisoformat(args.start),date.fromisoformat(args.end))
    tsetmc_coverage_start=min(calendars["TSE"]["dates"])
    ifb_coverage_start=min(calendars["IFB"]["dates"])
    union=calendars["TSE"]["dates"]|calendars["IFB"]["dates"]
    missing=[]
    no_data_on_open=[]
    no_data_on_carry_forward=[]
    index_dates_on_weekly_closure=[]
    index_movement_dates=[]
    index_carry_forward_dates=[]
    first_index_record_dates=[]
    for key in sorted(union):
        if not (args.start.replace("-","")<=key<=args.end.replace("-","")): continue
        # TSE/IFB index history can contain Friday-stamped carry-forward rows;
        # Friday is not a candidate trading session in the archive extractor.
        day=date.fromisoformat(f"{key[:4]}-{key[4:6]}-{key[6:]}")
        if day.weekday()==4:
            index_dates_on_weekly_closure.append(key)
            continue
        rows_by_index={name:item["rows_by_date"].get(key) for name,item in calendars.items()}
        previous_by_index={name:item["previous_by_date"].get(key) for name,item in calendars.items()}
        classification,evidence=classify_index_date(rows_by_index,previous_by_index)
        item=latest.get(key)
        # Raw-file existence and SHA-256 were already independently
        # reconciled for the full archive; avoid thousands of redundant
        # per-date filesystem stats in this calendar-only cross-check.
        has_pass=bool(item and item.get("status")=="PASS" and item.get("raw_path"))
        if classification=="INDEX_CARRY_FORWARD":
            index_carry_forward_dates.append(key)
            if item and item.get("status")=="NO_DATA":
                no_data_on_carry_forward.append({"date":key,"manifest_status":"NO_DATA","index_evidence":evidence})
            continue
        if classification=="FIRST_INDEX_RECORD":
            first_index_record_dates.append(key)
        else:
            index_movement_dates.append(key)
        if not has_pass:
            missing.append({"date":key,"classification":classification,
                            "manifest_status":item.get("status") if item else "MISSING",
                            "index_evidence":evidence})
        if item and item.get("status")=="NO_DATA":
            no_data_on_open.append({"date":key,"row_count":item.get("row_count"),
                                    "manifest_status":"NO_DATA","classification":classification})
    candidate={d.strftime("%Y%m%d") for d in sessions}
    no_data_dates=sorted(k for k in candidate if (latest.get(k) or {}).get("status")=="NO_DATA")
    no_data_without_index=[k for k in no_data_dates if k not in union]
    no_data_coverage_unknown=[k for k in no_data_without_index if k<tsetmc_coverage_start]
    report={
      "audit":"TSETMC_OFFICIAL_INDEX_CALENDAR_CROSSCHECK",
      "indexes":{name:{k:v for k,v in item.items()
                         if k not in {"dates","rows_by_date","previous_by_date"}}
                         |{"date_count":len(item["dates"])} for name,item in calendars.items()},
      "calendar_union":{"unique_dates":len(union),"first_date":min(union),"last_date":max(union)},
      "coverage_limits":{"TSE_from":tsetmc_coverage_start,"IFB_from":ifb_coverage_start,
                         "pre_TSE_index_coverage_days":"NOT_VERIFIED_BY_INDEX_API"},
      "index_date_classification":{"index_movement_dates":len(index_movement_dates),
          "index_movement_sample":index_movement_dates[:50],
          "index_carry_forward_dates":len(index_carry_forward_dates),
          "index_carry_forward_sample":index_carry_forward_dates[:50],
          "first_index_record_dates":len(first_index_record_dates),
          "first_index_record_sample":first_index_record_dates[:50]},
      "crosscheck":{"index_open_dates_missing_daily_archive_PASS":len(missing),"missing_sample":missing[:50],
                    "index_dates_on_weekly_closure_excluded":len(index_dates_on_weekly_closure),
                    "weekly_closure_date_sample":index_dates_on_weekly_closure[:50],
                    "NO_DATA_dates":len(no_data_dates),"NO_DATA_on_index_open_dates":len(no_data_on_open),
                    "no_data_open_sample":no_data_on_open[:50],
                    "NO_DATA_on_index_carry_forward_dates":len(no_data_on_carry_forward),
                    "no_data_carry_forward_sample":no_data_on_carry_forward[:50],
                    "NO_DATA_not_in_either_index_calendar":len(no_data_without_index),
                    "NO_DATA_without_index_before_TSE_coverage":len(no_data_coverage_unknown)},
      "raw_archive_modified":False,
      "interpretation":"IndexB2 row presence alone is not proof of a trading session. If TSE and IFB close/high/low values are unchanged and the daily archive is empty, the date is classified as an unchanged-index carry-forward candidate. Any movement in either index is only an index-activity signal; if the market-wide daily archive is empty, the date remains unresolved until a valid stock-level source or official trading calendar confirms it. The first-ever index row without a previous row remains unverified."
    }
    output=Path(args.output); output.parent.mkdir(parents=True,exist_ok=True)
    tmp=output.with_suffix(output.suffix+".tmp")
    if tmp.exists(): raise RuntimeError(f"refusing to overwrite stale report temp: {tmp}")
    tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    tmp.replace(output)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if not missing and not no_data_on_open else 2

if __name__=="__main__": raise SystemExit(main())

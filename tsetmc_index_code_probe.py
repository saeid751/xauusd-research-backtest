#!/usr/bin/env python3
"""Probe an alternate published TEDPIX index code for earlier historical calendar coverage."""
import argparse, json
from pathlib import Path
import tsetmc_market_archive as archive

CODE="32097828820363860"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--timeout",type=float,default=15)
    ap.add_argument("--output",default="reports/tsetmc_alternate_tedpix_calendar_probe.json")
    args=ap.parse_args()
    url=f"{archive.BASE}/Index/GetIndexB2History/{CODE}"
    raw,status,ctype,attempts=archive.request_bytes(url,timeout=args.timeout,retries=2,max_bytes=5*1024*1024)
    payload=json.loads(raw.decode("utf-8-sig"))
    rows=payload.get("indexB2")
    if not isinstance(rows,list): raise RuntimeError("indexB2 list missing")
    dates=sorted({str(x.get("dEven")) for x in rows if x.get("dEven")})
    report={"code":CODE,"http_status":status,"content_type":ctype,"attempts":attempts,
            "rows":len(rows),"unique_dates":len(dates),
            "first_date":dates[0] if dates else None,"last_date":dates[-1] if dates else None,
            "matches_code":all(str(x.get("insCode"))==CODE for x in rows if x.get("insCode")),
            "interpretation":"Candidate only; use as a calendar only after verifying it is the same main-market index and dates are unique."}
    out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True)
    tmp=out.with_suffix(out.suffix+".tmp")
    if tmp.exists(): raise RuntimeError(f"refusing stale temp {tmp}")
    tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    tmp.replace(out)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if rows and report["matches_code"] else 2
if __name__=="__main__": raise SystemExit(main())

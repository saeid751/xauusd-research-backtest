#!/usr/bin/env python3
"""Small, read-only Binance REST cross-check for historical Spot kline timestamp anomalies."""
from __future__ import annotations
import argparse, json, zipfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API="https://api.binance.com/api/v3/klines"
COLUMNS=["open_time","open","high","low","close","volume","close_time",
         "quote_asset_volume","number_of_trades","taker_buy_base_asset_volume",
         "taker_buy_quote_asset_volume","ignore"]
COMPARE_INDEXES=[1,2,3,4,5,7,8,9,10]

def dec_equal(a,b):
    try: return Decimal(str(a))==Decimal(str(b))
    except (InvalidOperation,ValueError): return False

def compare_rows(raw_rows,api_rows):
    api_by_open={int(r[0]):r for r in api_rows}
    details=[]
    floor_counts={}
    for raw in raw_rows:
        raw_open=int(raw[0]); floor_open=(raw_open//60000)*60000
        floor_counts[floor_open]=floor_counts.get(floor_open,0)+1
        exact=api_by_open.get(raw_open)
        floored=api_by_open.get(floor_open)
        candidate=exact or floored
        values_match=bool(candidate) and all(dec_equal(raw[i],candidate[i]) for i in COMPARE_INDEXES)
        details.append({
          "raw_open_time_ms":raw_open,
          "raw_open_utc":datetime.fromtimestamp(raw_open/1000,timezone.utc).isoformat(),
          "floor_open_time_ms":floor_open,
          "floor_open_utc":datetime.fromtimestamp(floor_open/1000,timezone.utc).isoformat(),
          "api_exact_timestamp_match":exact is not None,
          "api_floor_timestamp_match":floored is not None,
          "ohlcv_trade_fields_match":values_match,
          "match_type":"EXACT" if exact and values_match else "FLOOR" if floored and values_match else "UNRESOLVED",
          "close_time_delta_ms":int(raw[6])-raw_open
        })
    duplicates=[{"floor_open_time_ms":k,"raw_row_count":v} for k,v in floor_counts.items() if v>1]
    return {"raw_rows_checked":len(raw_rows),"api_rows_returned":len(api_rows),
      "exact_match_count":sum(x["match_type"]=="EXACT" for x in details),
      "floor_match_count":sum(x["match_type"]=="FLOOR" for x in details),
      "unresolved_count":sum(x["match_type"]=="UNRESOLVED" for x in details),
      "duplicate_floor_keys":duplicates,"rows":details}

def fetch_api(symbol,start_ms,end_ms):
    s=requests.Session()
    retry=Retry(total=4,connect=4,read=4,status=4,backoff_factor=1,
      status_forcelist=[429,500,502,503,504],allowed_methods=["GET"],
      respect_retry_after_header=True)
    s.mount("https://",HTTPAdapter(max_retries=retry))
    r=s.get(API,params={"symbol":symbol,"interval":"1m","startTime":start_ms,
                        "endTime":end_ms,"limit":1000},timeout=(15,60))
    r.raise_for_status()
    data=r.json()
    if not isinstance(data,list): raise RuntimeError(f"Unexpected Binance API response: {data}")
    return data

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--zip",required=True)
    ap.add_argument("--symbol",required=True)
    ap.add_argument("--start-utc",required=True,help="UTC ISO time, e.g. 2017-12-04T06:00:00Z")
    ap.add_argument("--minutes",type=int,default=10)
    ap.add_argument("--output",default="reports/crypto_spot_rest_anomaly_crosscheck.json")
    a=ap.parse_args()
    start=pd.Timestamp(a.start_utc)
    if start.tzinfo is None: raise ValueError("--start-utc must include timezone")
    start_ms=int(start.tz_convert("UTC").timestamp()*1000)
    end_ms=start_ms+a.minutes*60000
    with zipfile.ZipFile(a.zip) as z:
        members=[n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(members)!=1: raise ValueError(f"Expected one CSV member, found {members}")
        frame=pd.read_csv(z.open(members[0]),header=None,dtype=str)
    frame[0]=pd.to_numeric(frame[0],errors="raise").astype("int64")
    lo=start_ms-60000; hi=end_ms+60000
    raw=frame[(frame[0]>=lo)&(frame[0]<hi)].values.tolist()
    api=fetch_api(a.symbol,start_ms,end_ms)
    result={"generated_utc":datetime.now(timezone.utc).isoformat(),"source_zip":str(a.zip),
      "symbol":a.symbol,"start_utc":start.isoformat(),"minutes":a.minutes,
      "method":"Compare raw source rows to official Spot REST klines by exact timestamp and by floor-to-minute; never rewrite source rows.",
      **compare_rows(raw,api)}
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},indent=2))
    print("REPORT_PATH",out)
if __name__=="__main__": main()

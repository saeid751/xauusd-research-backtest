#!/usr/bin/env python3
"""Checksum-first, no-clobber Binance Vision monthly M1 archive extractor."""
from __future__ import annotations
import argparse, hashlib, io, json, os, re, shutil, sys, time, zipfile
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock, local
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE="https://data.binance.vision"
PARSER_VERSION="1.0.0"
COLUMNS=["open_time","open","high","low","close","volume","close_time",
         "quote_asset_volume","number_of_trades","taker_buy_base_asset_volume",
         "taker_buy_quote_asset_volume","ignore"]
MARKETS={"spot":"spot","um_futures":"futures/um"}
ALIASES={"quote_volume":"quote_asset_volume","count":"number_of_trades",
         "taker_buy_volume":"taker_buy_base_asset_volume",
         "taker_buy_quote_volume":"taker_buy_quote_asset_volume"}

def sha256_file(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

_thread_local=local()
def thread_session():
    if not hasattr(_thread_local,"session"):
        _thread_local.session=make_session()
    return _thread_local.session

def make_session():
    s=requests.Session()
    s.headers.update({"User-Agent":"personal-crypto-market-data-archive/1.0"})
    retry=Retry(total=5,connect=5,read=5,status=5,backoff_factor=1.5,
                status_forcelist=[429,500,502,503,504],allowed_methods=["GET","HEAD"],
                respect_retry_after_header=True)
    adapter=HTTPAdapter(max_retries=retry,pool_connections=2,pool_maxsize=2)
    s.mount("https://",adapter)
    return s

def parse_monthly_zip(path:Path,market:str,symbol:str,month:str,expected_sha:str|None=None)->dict:
    if market not in MARKETS: raise ValueError(f"Unsupported market: {market}")
    if not re.fullmatch(r"\d{4}-\d{2}",month): raise ValueError(f"Invalid month: {month}")
    digest=sha256_file(path)
    if expected_sha and digest!=expected_sha: raise ValueError("Downloaded ZIP SHA-256 mismatch")
    with zipfile.ZipFile(path) as zf:
        bad=zf.testzip()
        if bad: raise ValueError(f"ZIP CRC failure: {bad}")
        members=[n for n in zf.namelist() if n.lower().endswith(".csv")]
        if len(members)!=1: raise ValueError(f"Expected one CSV member; found {members}")
        csv_bytes=zf.read(members[0])
    raw=pd.read_csv(io.BytesIO(csv_bytes),header=None,dtype=str)
    has_header=not str(raw.iloc[0,0]).strip().lstrip("+-").isdigit()
    if has_header:
        frame=pd.read_csv(io.BytesIO(csv_bytes),dtype=str)
        frame.columns=[str(x).strip().lower().replace(" ","_") for x in frame.columns]
        frame=frame.rename(columns=ALIASES)
        if not set(COLUMNS).issubset(frame.columns):
            raise ValueError(f"Unexpected {market} CSV header: {list(frame.columns)}")
        frame=frame[COLUMNS]
    else:
        if raw.shape[1]!=12: raise ValueError(f"Expected 12 columns, found {raw.shape[1]}")
        frame=raw.copy(); frame.columns=COLUMNS
    for col in COLUMNS: frame[col]=pd.to_numeric(frame[col],errors="coerce")
    if frame.empty or frame.isna().any().any(): raise ValueError("Empty, null or non-numeric kline fields")
    if not np.isfinite(frame[COLUMNS].to_numpy(dtype="float64")).all(): raise ValueError("Non-finite kline fields")
    for col in ("open_time","close_time","number_of_trades"):
        if (frame[col]%1!=0).any(): raise ValueError(f"Non-integer {col}")
    if (frame.number_of_trades<0).any(): raise ValueError("Negative trade count")
    unit="us" if market=="spot" and month>="2025-01" else "ms"
    ts=pd.to_datetime(frame.open_time,unit=unit,utc=True,errors="coerce")
    if ts.isna().any() or not ts.is_monotonic_increasing or ts.duplicated().any():
        raise ValueError("Invalid, unordered or duplicate open_time")
    minute_alignment_violations=int((ts!=ts.dt.floor("min")).sum())
    start=pd.Timestamp(month+"-01",tz="UTC")
    end=start+pd.offsets.MonthBegin(1)
    if (ts<start).any() or (ts>=end).any(): raise ValueError("Timestamp outside requested month")
    prices=frame[["open","high","low","close"]]
    invalid=((prices.high<prices[["open","close","low"]].max(axis=1))|
             (prices.low>prices[["open","close","high"]].min(axis=1))|
             (prices.high<prices.low)|(prices<=0).any(axis=1))
    if invalid.any(): raise ValueError(f"OHLC invariant violations: {int(invalid.sum())}")
    volumes=["volume","quote_asset_volume","taker_buy_base_asset_volume","taker_buy_quote_asset_volume"]
    if (frame[volumes]<0).any().any(): raise ValueError("Negative volume")
    if (frame.taker_buy_base_asset_volume>frame.volume+np.maximum(1e-12,frame.volume.abs()*1e-12)).any():
        raise ValueError("Taker-buy base volume exceeds total")
    if (frame.taker_buy_quote_asset_volume>frame.quote_asset_volume+np.maximum(1e-12,frame.quote_asset_volume.abs()*1e-12)).any():
        raise ValueError("Taker-buy quote volume exceeds total")
    expected_delta=60_000_000-1 if unit=="us" else 60_000-1
    delta=frame.close_time-frame.open_time
    close_time_violations=int((~delta.eq(expected_delta)).sum())
    expected_minutes=int((end-start).total_seconds()//60)
    expected=pd.date_range(start,end,freq="min",inclusive="left")
    missing=int(len(expected.difference(pd.DatetimeIndex(ts))))
    return {"market_type":market,"symbol":symbol,"interval":"1m","month":month,
      "source_file_name":path.name,"source_bytes":path.stat().st_size,
      "downloaded_sha256":digest,"csv_member":members[0],"csv_sha256":hashlib.sha256(csv_bytes).hexdigest(),
      "zip_crc":"PASS","header_present":bool(has_header),"row_count":len(frame),
      "expected_minutes":expected_minutes,"missing_interval_count":missing,
      "minute_alignment_violation_count":minute_alignment_violations,
      "close_time_interval_violation_count":close_time_violations,
      "source_anomaly_flags":[flag for flag,condition in [
        ("NON_MINUTE_ALIGNED_SOURCE_TIMESTAMPS",minute_alignment_violations>0),
        ("CLOSE_TIME_INTERVAL_MISMATCH",close_time_violations>0)] if condition],
      "duplicate_count":int(ts.duplicated().sum()),"ordered":bool(ts.is_monotonic_increasing),
      "timestamp_unit":unit,"first_timestamp_raw":int(frame.open_time.iloc[0]),"last_timestamp_raw":int(frame.open_time.iloc[-1]),
      "first_timestamp_utc":ts.iloc[0].isoformat(),
      "last_timestamp_utc":ts.iloc[-1].isoformat(),"archive_status":"VALIDATED_CHECKSUM_AND_QC_PASS","invalid_ohlc_count":int(invalid.sum()),
      "negative_volume_count":int((frame[volumes]<0).any(axis=1).sum()),
      "trade_count_noninteger_count":int((frame.number_of_trades%1!=0).sum()),
      "negative_trade_count_count":int((frame.number_of_trades<0).sum()),
      "row_coverage":float(len(frame)/expected_minutes),
      "close_time_delta_min":int(delta.min()),"close_time_delta_max":int(delta.max()),
      "parser_version":PARSER_VERSION}

def download_one(session,record,market,root:Path):
    key=record["key"]; name=key.rsplit("/",1)[-1]
    url=BASE+"/"+key
    checksum=session.get(url+".CHECKSUM",timeout=(15,60)); checksum.raise_for_status()
    parts=checksum.text.strip().split()
    if len(parts)!=2 or not re.fullmatch(r"[0-9a-fA-F]{64}",parts[0]) or parts[1]!=name:
        raise ValueError(f"Malformed checksum sidecar: {key}")
    expected_sha=parts[0].lower()
    head=session.head(url,timeout=(15,60),allow_redirects=True); head.raise_for_status()
    content_length=head.headers.get("Content-Length")
    if not content_length or int(content_length)!=int(record["bytes"]):
        raise ValueError(f"HEAD size mismatch for {key}: {content_length}/{record['bytes']}")
    dest=root/"raw"/"binance"/market/record["symbol"]/"1m"/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        if dest.stat().st_size!=int(record["bytes"]) or sha256_file(dest)!=expected_sha:
            raise FileExistsError(f"Existing raw file conflicts; preserved: {dest}")
        status="REUSED_VERIFIED"
    else:
        staging=root/"raw"/".staging"; staging.mkdir(parents=True,exist_ok=True)
        part=staging/(market+"__"+record["symbol"]+"__"+name+".part")
        if part.exists():
            raise FileExistsError(f"Partial staging file exists; refusing overwrite: {part}")
        h=hashlib.sha256(); size=0
        response=session.get(url,timeout=(15,180),stream=True); response.raise_for_status()
        with part.open("xb") as f:
            for chunk in response.iter_content(1024*256):
                if not chunk: continue
                size+=len(chunk); h.update(chunk); f.write(chunk)
            f.flush(); os.fsync(f.fileno())
        if size!=int(record["bytes"]) or h.hexdigest()!=expected_sha:
            raise ValueError(f"Downloaded size/hash mismatch for {key}: {size}/{record['bytes']}")
        with dest.open("xb") as out, part.open("rb") as src:
            shutil.copyfileobj(src,out,length=1024*256); out.flush(); os.fsync(out.fileno())
        if dest.stat().st_size!=size or sha256_file(dest)!=expected_sha:
            raise ValueError(f"Published raw copy failed verification: {dest}")
        part.unlink(); status="DOWNLOADED_CHECKSUM_PASS"
    qa=parse_monthly_zip(dest,market,record["symbol"],record["month"],expected_sha)
    qa.update({"source_url":url,"source_checksum":expected_sha,"source_status":status,
               "extraction_utc":datetime.now(timezone.utc).isoformat()})
    return qa

def load_records(root:Path):
    all_records=[]
    for market in ("spot","um_futures"):
        file_stem="spot" if market=="spot" else "um"
        path=root/"reports"/f"{file_stem}_12asset_m1_monthly_metadata_preflight.json"
        payload=json.loads(path.read_text(encoding="utf-8"))
        for row in payload["files"]:
            all_records.append((market,row))
    return all_records

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--markets",default="spot,um_futures")
    ap.add_argument("--max-files",type=int,default=0,help="0 means all selected metadata records")
    ap.add_argument("--month",default="",help="optional YYYY-MM filter for a small pilot")
    ap.add_argument("--symbols",default="",help="optional comma-separated symbol allowlist")
    ap.add_argument("--workers",type=int,default=4,help="bounded concurrent downloads; default 4")
    args=ap.parse_args()
    root=Path.cwd()
    records=load_records(root)
    markets=set(args.markets.split(","))
    symbols=set(args.symbols.split(",")) if args.symbols else None
    records=[(m,r) for m,r in records if m in markets and (not args.month or r["month"]==args.month) and (symbols is None or r["symbol"] in symbols)]
    if args.max_files: records=records[:args.max_files]
    manifest=root/"reports"/"crypto_monthly_m1_manifest.jsonl"
    completed={}
    if manifest.exists():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            if line.strip():
                item=json.loads(line); completed[(item["market_type"],item["symbol"],item["month"])]=item
    if args.workers<1 or args.workers>8: raise ValueError("--workers must be between 1 and 8")
    results=[]; errors=[]; manifest_lock=Lock()
    def process(item):
        market,record=item
        key=(market,record["symbol"],record["month"])
        prior=completed.get(key)
        try:
            if prior and prior.get("source_checksum")==prior.get("downloaded_sha256"):
                dest=root/"raw"/"binance"/market/record["symbol"]/"1m"/record["key"].rsplit("/",1)[-1]
                if dest.exists() and dest.stat().st_size==record["bytes"] and sha256_file(dest)==prior["downloaded_sha256"]:
                    qa=parse_monthly_zip(dest,market,record["symbol"],record["month"],prior["downloaded_sha256"])
                    qa.update(prior); qa["source_status"]="REUSED_MANIFEST_VERIFIED"
                else: qa=download_one(thread_session(),record,market,root)
            else: qa=download_one(thread_session(),record,market,root)
            with manifest_lock:
                with manifest.open("a",encoding="utf-8") as f: f.write(json.dumps(qa,sort_keys=True)+"\n")
            return qa,None
        except Exception as exc:
            return None,{"market_type":market,"symbol":record["symbol"],"month":record["month"],
                         "source_key":record["key"],"error":f"{type(exc).__name__}: {exc}"}
    done=0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(process,item) for item in records]
        for future in as_completed(futures):
            qa,error=future.result(); done+=1
            if qa is not None: results.append(qa)
            if error is not None: errors.append(error)
            if done%25==0: print(json.dumps({"processed":done,"total":len(records),"passed":len(results),"errors":len(errors)}))
    report={"generated_utc":datetime.now(timezone.utc).isoformat(),"scope":"12 USDT pairs; Binance Vision monthly M1; Spot and USD-M only",
      "selected_files":len(records),"validated_this_run":len(results),"errors":errors,
      "downloaded_this_run":sum(x["source_status"]=="DOWNLOADED_CHECKSUM_PASS" for x in results),
      "reused_verified_this_run":sum(x["source_status"] in ("REUSED_VERIFIED","REUSED_MANIFEST_VERIFIED") for x in results),
      "total_bytes_validated":sum(x["source_bytes"] for x in results),
      "source_anomaly_file_count":sum(bool(x.get("source_anomaly_flags")) for x in results),
      "status":("PARTIAL_OR_BLOCKED" if len(results)!=len(records) or errors else
                "PASS_WITH_SOURCE_ANOMALIES" if any(x.get("source_anomaly_flags") for x in results) else "PASS"),
      "manifest_path":str(manifest)}
    out=root/"reports"; out.mkdir(exist_ok=True)
    name="crypto_monthly_m1_run_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+".json"
    (out/name).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("FINAL_REPORT",json.dumps(report,indent=2))
    return 0 if report["status"] in ("PASS","PASS_WITH_SOURCE_ANOMALIES") else 2

if __name__=="__main__": raise SystemExit(main())

#!/usr/bin/env python3
"""Stream monthly tick CSVs into continuous complete 70-tick bars without losing month-boundary carry."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd

FIELDS=("timestamp","bidPrice","askPrice")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def bars_from_ticks(d,bar_start_id=0):
 n=len(d)//70
 if n==0:return pd.DataFrame(),d.copy(),bar_start_id
 full=d.iloc[:n*70].copy();full["bar_id"]=np.arange(len(full))//70+bar_start_id
 g=full.groupby("bar_id",sort=True)
 b=g.agg(start_timestamp=("timestamp","first"),end_timestamp=("timestamp","last"),
  bid_open=("bidPrice","first"),bid_high=("bidPrice","max"),bid_low=("bidPrice","min"),bid_close=("bidPrice","last"),
  ask_open=("askPrice","first"),ask_high=("askPrice","max"),ask_low=("askPrice","min"),ask_close=("askPrice","last"))
 b.insert(0,"bar_id",b.index.astype(int));b["tick_count"]=70
 b["start_time_utc"]=pd.to_datetime(b.start_timestamp,unit="ms",utc=True).astype(str)
 b["end_time_utc"]=pd.to_datetime(b.end_timestamp,unit="ms",utc=True).astype(str)
 return b.reset_index(drop=True),d.iloc[n*70:].copy(),bar_start_id+n

def run(files,out,chunksize=500000):
 out.mkdir(parents=True,exist_ok=True);carry=pd.DataFrame(columns=["timestamp","bidPrice","askPrice"])
 manifest=[];bar_id=0;total_ticks=0;total_bars=0;gap15=0;global_max_gap=0;global_gap=None;previous=None
 for path in sorted(files):
  month=path.stem.replace("xauusd-ticks-","")
  if not month:raise ValueError("MONTH_NOT_IN_FILENAME:"+path.name)
  if path.stat().st_size==0:raise ValueError("EMPTY_MONTH_FILE:"+path.name)
  file_sha=sha(path);file_rows=0;first=last=None;max_gap=0;max_gap_pair=None;gaps15=0;dups=0;parts=[];large_gaps=[]
  for chunk in pd.read_csv(path,chunksize=chunksize):
   if not set(FIELDS).issubset(chunk.columns):raise ValueError("MISSING_COLUMNS:"+path.name+":"+str(chunk.columns.tolist()))
   d=chunk[list(FIELDS)].copy()
   for c in FIELDS:d[c]=pd.to_numeric(d[c],errors="coerce")
   if d[list(FIELDS)].isna().any().any() or not np.isfinite(d[list(FIELDS)].to_numpy(float)).all():raise ValueError("INVALID_TICK_FIELDS:"+path.name)
   if (d.bidPrice<=0).any() or (d.askPrice<=0).any() or (d.askPrice<d.bidPrice).any():raise ValueError("INVALID_BID_ASK:"+path.name)
   ts=d.timestamp.to_numpy(np.int64)
   dif=np.diff(ts)
   if (dif<0).any():raise ValueError("NON_MONOTONIC_TICKS:"+path.name)
   if previous is not None and ts[0]<previous:raise ValueError("CROSS_FILE_NON_MONOTONIC:"+path.name)
   if previous is not None:
    delta=int(ts[0]-previous)
    if delta>max_gap:max_gap=delta;max_gap_pair=(previous,int(ts[0]))
    if delta>900000:
     gaps15+=1
     large_gaps.append({"start_utc":pd.to_datetime(previous,unit="ms",utc=True).isoformat(),"end_utc":pd.to_datetime(int(ts[0]),unit="ms",utc=True).isoformat(),"gap_ms":delta})
   if len(dif):
    k=int(np.argmax(dif));v=int(dif[k])
    if v>max_gap:max_gap=v;max_gap_pair=(int(ts[k]),int(ts[k+1]))
    
    for k in np.flatnonzero(dif>900000):
     large_gaps.append({"start_utc":pd.to_datetime(int(ts[k]),unit="ms",utc=True).isoformat(),"end_utc":pd.to_datetime(int(ts[k+1]),unit="ms",utc=True).isoformat(),"gap_ms":int(dif[k])})
    gaps15+=int((dif>900000).sum())
   dups+=int(pd.Series(ts).duplicated().sum())
   if first is None:first=int(ts[0])
   last=int(ts[-1]);previous=last;file_rows+=len(d);total_ticks+=len(d)
   combo=pd.concat([carry,d],ignore_index=True)
   b,carry,bar_id=bars_from_ticks(combo,bar_id)
   if len(b):parts.append(b);total_bars+=len(b)
  if file_rows==0:raise ValueError("NO_TICKS_IN_MONTH:"+path.name)
  if parts:
   month_bars=pd.concat(parts,ignore_index=True)
   month_bars.to_csv(out/f"volman_70tick_{month}.csv.gz",index=False,compression="gzip")
  else:
   (out/f"volman_70tick_{month}.EMPTY").write_text("No complete bar generated in this source month; carry retained.\n")
  manifest.append({"month":month,"file":path.name,"sha256":file_sha,"bytes":path.stat().st_size,"ticks":file_rows,
   "first_tick_utc":pd.to_datetime(first,unit="ms",utc=True).isoformat(),"last_tick_utc":pd.to_datetime(last,unit="ms",utc=True).isoformat(),
   "max_intertick_gap_ms":max_gap,"max_gap_start_utc":pd.to_datetime(max_gap_pair[0],unit="ms",utc=True).isoformat() if max_gap_pair else None,
   "max_gap_end_utc":pd.to_datetime(max_gap_pair[1],unit="ms",utc=True).isoformat() if max_gap_pair else None,
   "gaps_over_15m":gaps15,"gaps_over_2h":sum(g["gap_ms"]>7200000 for g in large_gaps),"gaps_over_24h":sum(g["gap_ms"]>86400000 for g in large_gaps),"large_gaps":large_gaps,"duplicate_timestamp_rows":dups,"complete_bars_emitted":sum(len(x) for x in parts),"carry_ticks_after_month":len(carry)})
  global_max_gap=max(global_max_gap,max_gap);gap15+=gaps15
  if max_gap==global_max_gap:global_gap=max_gap_pair
 summary={"source_months":len(manifest),"source_ticks":total_ticks,"complete_70tick_bars":total_bars,
  "tail_ticks_discarded_at_end":len(carry),"bar_size_ticks":70,"global_max_intertick_gap_ms":global_max_gap,
  "global_max_gap_start_end_utc":[pd.to_datetime(x,unit="ms",utc=True).isoformat() for x in global_gap] if global_gap else None,
  "gaps_over_15m":gap15,"gaps_over_2h":sum(m.get("gaps_over_2h",0) for m in manifest),"gaps_over_24h":sum(m.get("gaps_over_24h",0) for m in manifest),"source_month_manifest":manifest,
  "interpretation":"Sequential 70-quote bars from external Dukascopy XAUUSD feed. Not LiteFinance-native and not a trading result."}
 (out/"MONTHLY_TICK_MANIFEST.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
 with open(out/"MONTHLY_TICK_MANIFEST.csv","w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=list(manifest[0]) if manifest else ["month"]);w.writeheader();w.writerows(manifest)
 print(json.dumps({k:summary[k] for k in ("source_months","source_ticks","complete_70tick_bars","tail_ticks_discarded_at_end","global_max_intertick_gap_ms","global_max_gap_start_end_utc","gaps_over_15m")},indent=2))
 return summary
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source-dir",required=True,type=Path);ap.add_argument("--out",required=True,type=Path);ap.add_argument("--chunksize",type=int,default=500000);a=ap.parse_args()
 files=sorted(a.source_dir.glob("xauusd-ticks-*.csv"))
 if not files:ap.error("no xauusd-ticks-YYYY-MM.csv files found")
 run(files,a.out,a.chunksize)

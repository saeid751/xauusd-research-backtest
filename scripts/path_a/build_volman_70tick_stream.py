#!/usr/bin/env python3
"""Process one Dukascopy month at a time while preserving 70-tick carry across months."""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.build_volman_70tick_archive import bars_from_ticks

FIELDS=("timestamp","bidPrice","askPrice")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def process_month(source:Path,out:Path,state_dir:Path,chunksize=500000,max_gap_ms=900000):
 state_dir.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
 state_path=state_dir/"CARRY_STATE.json"
 if state_path.exists():
  state=json.loads(state_path.read_text(encoding="utf-8"))
  carry=pd.DataFrame(state.get("carry",[]),columns=FIELDS)
  bar_id=int(state["next_bar_id"]);previous=state.get("previous_timestamp")
  cumulative_ticks=int(state.get("total_ticks",0));cumulative_bars=int(state.get("total_bars",0))
  global_max_gap=int(state.get("global_max_intertick_gap_ms",0));global_gap=state.get("global_max_gap_start_end_ms")
  total_gaps=int(state.get("gaps_over_threshold",0));total_discarded=int(state.get("carry_ticks_discarded_at_gaps",0))
 else:
  carry=pd.DataFrame(columns=FIELDS);bar_id=0;previous=None;cumulative_ticks=0;cumulative_bars=0;global_max_gap=0;global_gap=None;total_gaps=0;total_discarded=0
 if not source.is_file() or source.stat().st_size==0:raise ValueError("MISSING_OR_EMPTY_SOURCE:"+str(source))
 month=source.stem.replace("xauusd-ticks-","")
 if not month:raise ValueError("MONTH_NOT_IN_FILENAME")
 file_rows=0;first=last=None;max_gap=0;max_gap_pair=None;gaps=0;duplicates=0;discarded=0;parts=[];large_gaps=[]
 def record_gap(a,b):
  nonlocal max_gap,max_gap_pair,gaps,large_gaps
  delta=int(b-a)
  if delta>max_gap:max_gap=delta;max_gap_pair=(int(a),int(b))
  if delta>max_gap_ms:
   gaps+=1
   large_gaps.append({"start_utc":pd.to_datetime(int(a),unit="ms",utc=True).isoformat(),"end_utc":pd.to_datetime(int(b),unit="ms",utc=True).isoformat(),"gap_ms":delta})
 def flush_segment(seg):
  nonlocal carry,bar_id,cumulative_bars
  if len(seg)==0:return
  combined=pd.concat([carry,seg],ignore_index=True)
  bars,carry,bar_id=bars_from_ticks(combined,bar_id)
  if len(bars):parts.append(bars);cumulative_bars+=len(bars)
 for chunk in pd.read_csv(source,chunksize=chunksize):
  if not set(FIELDS).issubset(chunk.columns):raise ValueError("MISSING_TICK_COLUMNS:"+source.name)
  d=chunk[list(FIELDS)].copy()
  for col in FIELDS:d[col]=pd.to_numeric(d[col],errors="coerce")
  if d[list(FIELDS)].isna().any().any() or not np.isfinite(d[list(FIELDS)].to_numpy(float)).all():raise ValueError("INVALID_TICK_FIELDS:"+source.name)
  if (d.bidPrice<=0).any() or (d.askPrice<=0).any() or (d.askPrice<d.bidPrice).any():raise ValueError("INVALID_BID_ASK:"+source.name)
  ts=d.timestamp.to_numpy(np.int64);dif=np.diff(ts)
  if (dif<0).any():raise ValueError("NON_MONOTONIC_TICKS:"+source.name)
  if previous is not None:
   delta=int(ts[0]-previous)
   if delta<0:raise ValueError("CROSS_FILE_NON_MONOTONIC:"+source.name)
   record_gap(previous,ts[0])
   if delta>max_gap_ms:
    gaps+=0
    discarded+=len(carry);carry=pd.DataFrame(columns=FIELDS)
  if len(dif):
   for k,v in enumerate(dif):record_gap(int(ts[k]),int(ts[k+1]))
  duplicates+=int(pd.Series(ts).duplicated().sum())
  if first is None:first=int(ts[0])
  last=int(ts[-1]);previous=last;file_rows+=len(d);cumulative_ticks+=len(d)
  cut=np.flatnonzero(dif>max_gap_ms)+1
  bounds=np.r_[0,cut,len(d)]
  for si in range(len(bounds)-1):
   lo=int(bounds[si]);hi=int(bounds[si+1])
   if si>0:
    discarded+=len(carry);carry=pd.DataFrame(columns=FIELDS)
   flush_segment(d.iloc[lo:hi].copy())
 if file_rows==0:raise ValueError("NO_TICKS_IN_MONTH:"+source.name)
 dest=out/f"volman_70tick_{month}.csv.gz"
 if parts:pd.concat(parts,ignore_index=True).to_csv(dest,index=False,compression="gzip")
 else:(out/f"volman_70tick_{month}.EMPTY").write_text("No complete bar emitted; carry retained.\\n")
 if max_gap>global_max_gap:global_max_gap=max_gap;global_gap=list(max_gap_pair) if max_gap_pair else global_gap
 total_gaps+=gaps;total_discarded+=discarded
 manifest={"month":month,"file":source.name,"sha256":sha(source),"bytes":source.stat().st_size,"ticks":file_rows,
  "first_tick_utc":pd.to_datetime(first,unit="ms",utc=True).isoformat(),"last_tick_utc":pd.to_datetime(last,unit="ms",utc=True).isoformat(),
  "max_intertick_gap_ms":max_gap,"max_gap_start_utc":pd.to_datetime(max_gap_pair[0],unit="ms",utc=True).isoformat() if max_gap_pair else None,
  "max_gap_end_utc":pd.to_datetime(max_gap_pair[1],unit="ms",utc=True).isoformat() if max_gap_pair else None,
  "gaps_over_threshold":gaps,"gaps_over_2h":sum(g["gap_ms"]>7200000 for g in large_gaps),"gaps_over_24h":sum(g["gap_ms"]>86400000 for g in large_gaps),"large_gaps":large_gaps,"gap_reset_threshold_ms":max_gap_ms,"carry_ticks_discarded_at_long_gaps":discarded,
  "duplicate_timestamp_rows":duplicates,"complete_bars_emitted":sum(len(x) for x in parts),"carry_ticks_after_month":len(carry)}
 (state_dir/f"{month}.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 state={"carry":carry.to_dict(orient="records"),"next_bar_id":bar_id,"previous_timestamp":previous,"total_ticks":cumulative_ticks,"total_bars":cumulative_bars,
  "global_max_intertick_gap_ms":global_max_gap,"global_max_gap_start_end_ms":global_gap,"gaps_over_threshold":total_gaps,
  "carry_ticks_discarded_at_gaps":total_discarded,"gap_reset_threshold_ms":max_gap_ms}
 state_path.write_text(json.dumps(state),encoding="utf-8")
 return manifest,state

def finalize(state_dir:Path,out:Path):
 rows=[json.loads(p.read_text(encoding="utf-8")) for p in sorted(state_dir.glob("20??-??.json"))]
 state=json.loads((state_dir/"CARRY_STATE.json").read_text(encoding="utf-8"))
 if len(rows)!=108:raise ValueError("EXPECTED_108_MONTHS_GOT_"+str(len(rows)))
 expected=[f"{y}-{m:02d}" for y in range(2016,2025) for m in range(1,13)]
 actual=[x["month"] for x in rows]
 if actual!=expected:raise ValueError("MONTH_SEQUENCE_MISMATCH")
 gap=state.get("global_max_gap_start_end_ms")
 summary={"source_months":len(rows),"source_ticks":sum(x["ticks"] for x in rows),"complete_70tick_bars":state["total_bars"],"tail_ticks_discarded_at_end":len(state["carry"]),"carry_ticks_discarded_at_long_gaps":state["carry_ticks_discarded_at_gaps"],"bar_size_ticks":70,"gap_reset_threshold_ms":state["gap_reset_threshold_ms"],"global_max_intertick_gap_ms":state["global_max_intertick_gap_ms"],"global_max_gap_start_end_utc":[pd.to_datetime(v,unit="ms",utc=True).isoformat() for v in gap] if gap else None,"global_gaps_over_threshold":state["gaps_over_threshold"],"global_gaps_over_2h":sum(x["gaps_over_2h"] for x in rows),"global_gaps_over_24h":sum(x["gaps_over_24h"] for x in rows),"source_month_manifest":rows,"interpretation":"Sequential 70-quote bars from external Dukascopy XAUUSD feed; >15-minute inactivity gaps reset the 70-tick bar accumulator; not LiteFinance-native and not centralized trade volume."}
 out.mkdir(parents=True,exist_ok=True)
 (out/"MONTHLY_TICK_MANIFEST.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
 with open(out/"MONTHLY_TICK_MANIFEST.csv","w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps({k:summary[k] for k in ("source_months","source_ticks","complete_70tick_bars","tail_ticks_discarded_at_end","carry_ticks_discarded_at_long_gaps","global_max_intertick_gap_ms","global_gaps_over_threshold")},indent=2))
 return summary
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path,required=True);ap.add_argument("--state-dir",type=Path,required=True);ap.add_argument("--finalize",action="store_true");a=ap.parse_args()
 if a.finalize:finalize(a.state_dir,a.out)
 else:
  if not a.source:ap.error("--source required")
  print(json.dumps(process_month(a.source,a.out,a.state_dir)[0],indent=2))

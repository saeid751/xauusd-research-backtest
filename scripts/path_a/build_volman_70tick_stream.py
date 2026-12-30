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
def process_month(source:Path,out:Path,state_dir:Path,chunksize=500000):
 state_dir.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
 state_path=state_dir/"CARRY_STATE.json"
 if state_path.exists():
  state=json.loads(state_path.read_text(encoding="utf-8"))
  carry=pd.DataFrame(state.get("carry",[]),columns=FIELDS)
  bar_id=int(state["next_bar_id"]);previous=state.get("previous_timestamp")
  cumulative_ticks=int(state.get("total_ticks",0));cumulative_bars=int(state.get("total_bars",0))
  global_max_gap=int(state.get("global_max_intertick_gap_ms",0));global_gap=state.get("global_max_gap_start_end_ms")
  total_gaps=int(state.get("gaps_over_15m",0))
 else:
  carry=pd.DataFrame(columns=FIELDS);bar_id=0;previous=None;cumulative_ticks=0;cumulative_bars=0;global_max_gap=0;global_gap=None;total_gaps=0
 if not source.is_file() or source.stat().st_size==0:raise ValueError("MISSING_OR_EMPTY_SOURCE:"+str(source))
 month=source.stem.replace("xauusd-ticks-","")
 if not month:raise ValueError("MONTH_NOT_IN_FILENAME")
 file_rows=0;first=last=None;max_gap=0;max_gap_pair=None;gaps15=0;duplicates=0;parts=[]
 for chunk in pd.read_csv(source,chunksize=chunksize):
  if not set(FIELDS).issubset(chunk.columns):raise ValueError("MISSING_TICK_COLUMNS:"+source.name)
  d=chunk[list(FIELDS)].copy()
  for c in FIELDS:d[c]=pd.to_numeric(d[c],errors="coerce")
  if d[list(FIELDS)].isna().any().any() or not np.isfinite(d[list(FIELDS)].to_numpy(float)).all():raise ValueError("INVALID_TICK_FIELDS:"+source.name)
  if (d.bidPrice<=0).any() or (d.askPrice<=0).any() or (d.askPrice<d.bidPrice).any():raise ValueError("INVALID_BID_ASK:"+source.name)
  ts=d.timestamp.to_numpy(np.int64);dif=np.diff(ts)
  if (dif<0).any():raise ValueError("NON_MONOTONIC_TICKS:"+source.name)
  if previous is not None:
   delta=int(ts[0]-previous)
   if delta<0:raise ValueError("CROSS_FILE_NON_MONOTONIC:"+source.name)
   if delta>max_gap:max_gap=delta;max_gap_pair=(previous,int(ts[0]))
   if delta>900000:gaps15+=1
   if delta==0:duplicates+=1
  if len(dif):
   k=int(np.argmax(dif));v=int(dif[k])
   if v>max_gap:max_gap=v;max_gap_pair=(int(ts[k]),int(ts[k+1]))
   gaps15+=int((dif>900000).sum())
  duplicates+=int(pd.Series(ts).duplicated().sum())
  if first is None:first=int(ts[0])
  last=int(ts[-1]);previous=last;file_rows+=len(d);cumulative_ticks+=len(d)
  combined=pd.concat([carry,d],ignore_index=True)
  b,carry,bar_id=bars_from_ticks(combined,bar_id)
  if len(b):parts.append(b);cumulative_bars+=len(b)
 if file_rows==0:raise ValueError("NO_TICKS_IN_MONTH:"+source.name)
 dest=out/f"volman_70tick_{month}.csv.gz"
 if parts:pd.concat(parts,ignore_index=True).to_csv(dest,index=False,compression="gzip")
 else:(out/f"volman_70tick_{month}.EMPTY").write_text("No complete bar emitted; carry retained.\\n")
 global_gaps=total_gaps+gaps15
 if max_gap>global_max_gap:global_max_gap=max_gap;global_gap=list(max_gap_pair) if max_gap_pair else global_gap
 manifest={"month":month,"file":source.name,"sha256":sha(source),"bytes":source.stat().st_size,"ticks":file_rows,
  "first_tick_utc":pd.to_datetime(first,unit="ms",utc=True).isoformat(),"last_tick_utc":pd.to_datetime(last,unit="ms",utc=True).isoformat(),
  "max_intertick_gap_ms":max_gap,"max_gap_start_utc":pd.to_datetime(max_gap_pair[0],unit="ms",utc=True).isoformat() if max_gap_pair else None,
  "max_gap_end_utc":pd.to_datetime(max_gap_pair[1],unit="ms",utc=True).isoformat() if max_gap_pair else None,
  "gaps_over_15m":gaps15,"duplicate_timestamp_rows":duplicates,"complete_bars_emitted":sum(len(x) for x in parts),"carry_ticks_after_month":len(carry)}
 (state_dir/f"{month}.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 state={"carry":carry.to_dict(orient="records"),"next_bar_id":bar_id,"previous_timestamp":previous,"total_ticks":cumulative_ticks,"total_bars":cumulative_bars,"global_max_intertick_gap_ms":global_max_gap,"global_max_gap_start_end_ms":global_gap,"gaps_over_15m":global_gaps}
 state_path.write_text(json.dumps(state),encoding="utf-8")
 return manifest,state

def finalize(state_dir:Path,out:Path):
 rows=[json.loads(p.read_text(encoding="utf-8")) for p in sorted(state_dir.glob("20??-??.json"))]
 state=json.loads((state_dir/"CARRY_STATE.json").read_text(encoding="utf-8"))
 if len(rows)!=108:raise ValueError("EXPECTED_108_MONTHS_GOT_"+str(len(rows)))
 summary={"source_months":len(rows),"source_ticks":sum(x["ticks"] for x in rows),"complete_70tick_bars":state["total_bars"],"tail_ticks_discarded_at_end":len(state["carry"]),"bar_size_ticks":70,"global_max_intertick_gap_ms":state["global_max_intertick_gap_ms"],"global_gaps_over_15m":state["gaps_over_15m"],"source_month_manifest":rows,"interpretation":"Sequential 70-quote bars from external Dukascopy XAUUSD feed; not LiteFinance-native and not centralized trade volume."}
 out.mkdir(parents=True,exist_ok=True)
 (out/"MONTHLY_TICK_MANIFEST.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
 with open(out/"MONTHLY_TICK_MANIFEST.csv","w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps({k:summary[k] for k in ("source_months","source_ticks","complete_70tick_bars","tail_ticks_discarded_at_end","global_max_intertick_gap_ms","global_gaps_over_15m")},indent=2))
 return summary
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path,required=True);ap.add_argument("--state-dir",type=Path,required=True);ap.add_argument("--finalize",action="store_true");a=ap.parse_args()
 if a.finalize:finalize(a.state_dir,a.out)
 else:
  if not a.source:ap.error("--source required")
  print(json.dumps(process_month(a.source,a.out,a.state_dir)[0],indent=2))

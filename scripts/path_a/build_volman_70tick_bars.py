#!/usr/bin/env python3
"""Convert ordered Dukascopy XAUUSD quote ticks into complete 70-tick bars."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd

def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()

def build(ticks:pd.DataFrame):
 need={"timestamp","bidPrice","askPrice"}
 if not need.issubset(ticks.columns):raise ValueError("MISSING_TICK_COLUMNS:"+str(sorted(need-set(ticks.columns))))
 d=ticks.copy()
 for c in ("timestamp","bidPrice","askPrice"):d[c]=pd.to_numeric(d[c],errors="coerce")
 if d[["timestamp","bidPrice","askPrice"]].isna().any().any():raise ValueError("NON_NUMERIC_TICK_FIELDS")
 if not np.isfinite(d[["timestamp","bidPrice","askPrice"]].to_numpy(float)).all():raise ValueError("NONFINITE_TICK_FIELDS")
 if (d.bidPrice<=0).any() or (d.askPrice<=0).any() or (d.askPrice<d.bidPrice).any():raise ValueError("INVALID_BID_ASK")
 if (d.timestamp.diff().dropna()<0).any():raise ValueError("TICK_ORDER_NOT_MONOTONIC")
 d["time_utc"]=pd.to_datetime(d.timestamp,unit="ms",utc=True)
 n=len(d);complete=n//70;remainder=n%70
 if complete<1:raise ValueError("INSUFFICIENT_TICKS_FOR_70_TICK_BAR")
 d=d.iloc[:complete*70].copy()
 d["bar_id"]=np.arange(len(d))//70
 agg={"time_utc":["first","last"],"bidPrice":["first","max","min","last"],"askPrice":["first","max","min","last"]}
 b=d.groupby("bar_id",sort=True).agg(agg)
 b.columns=["_".join(x) for x in b.columns]
 b=b.rename(columns={"time_utc_first":"start_time_utc","time_utc_last":"end_time_utc",
 "bidPrice_first":"bid_open","bidPrice_max":"bid_high","bidPrice_min":"bid_low","bidPrice_last":"bid_close",
 "askPrice_first":"ask_open","askPrice_max":"ask_high","askPrice_min":"ask_low","askPrice_last":"ask_close"})
 b.insert(0,"bar_id",b.index.astype(int));b["tick_count"]=70
 b["start_time_utc"]=b.start_time_utc.astype(str);b["end_time_utc"]=b.end_time_utc.astype(str)
 return b.reset_index(drop=True),{"tick_rows":n,"complete_70tick_bars":complete,"discarded_incomplete_tail_ticks":remainder,
 "first_tick_utc":d.time_utc.iloc[0].isoformat(),"last_tick_utc":d.time_utc.iloc[-1].isoformat(),
 "max_intertick_gap_ms":int(pd.to_numeric(ticks.timestamp,errors="coerce").diff().max() or 0),
 "duplicate_timestamp_rows":int(pd.to_numeric(ticks.timestamp,errors="coerce").duplicated().sum())}

def run(path,out):
 out.mkdir(parents=True,exist_ok=True)
 d=pd.read_csv(path)
 bars,stats=build(d)
 bars.to_csv(out/"volman_70tick_bars.csv",index=False)
 report={"method":"Bob Volman-style 70-tick bar construction","instrument":"Dukascopy XAUUSD (external feed; not LiteFinance XAUUSD_l)","source_file":path.name,"source_sha256":sha(path),"source_rows":len(d),"bar_size_ticks":70,"stats":stats,
 "columns":list(d.columns),"interpretation":"Tick bars count sequential quote updates; this pilot validates acquisition and aggregation only. It does not test a trading setup or establish broker-feed equivalence."}
 (out/"pilot_audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# Bob Volman 70-tick acquisition pilot\n\nExternal Dukascopy XAUUSD quote feed, not LiteFinance-native. One UTC day only. This validates data retrieval and deterministic 70-tick aggregation; it is not a strategy result.\n",encoding="utf-8")
 print(json.dumps(report,indent=2))
 return report

def self_test():
 d=pd.DataFrame({"timestamp":np.arange(145,dtype=np.int64)*100,"bidPrice":np.arange(145,dtype=float)+2000,"askPrice":np.arange(145,dtype=float)+2000.2})
 b,s=build(d);assert len(b)==2 and s["discarded_incomplete_tail_ticks"]==5
 assert (b.tick_count==70).all() and b.bid_open.iloc[0]==2000 and b.bid_close.iloc[0]==2069
 print("SELF_TEST_PASS")
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--ticks",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
 if a.self_test:self_test()
 else:
  if not a.ticks or not a.out:ap.error("--ticks and --out required")
  run(a.ticks,a.out)

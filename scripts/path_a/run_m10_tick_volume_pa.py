#!/usr/bin/env python3
"""M10 tick-volume price-action portfolio experiment; never treats tick count as traded volume."""
from __future__ import annotations
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np
import pandas as pd
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()

def load_source_with_tick_volume(source:Path):
 frames=[];manifest=[]
 for y in range(2016,2025):
  for m in range(1,13):
   p=source/f"M1_{y}_{m:02d}.csv"
   if not p.is_file():raise ValueError("SOURCE_MONTH_MISSING:"+p.name)
   d=pd.read_csv(p)
   need={"time","open","high","low","close","tick_volume"}
   if not need.issubset(d.columns):raise ValueError("MISSING_COLUMNS:"+p.name+":"+str(sorted(need-set(d.columns))))
   t=pd.to_numeric(d.time,errors="coerce")
   if t.isna().any():raise ValueError("INVALID_TIME:"+p.name)
   d["timestamp"]=pd.to_datetime(t,unit="s",utc=True)
   for c in ("open","high","low","close","tick_volume"):d[c]=pd.to_numeric(d[c],errors="coerce")
   vals=d[["open","high","low","close","tick_volume"]].to_numpy(float)
   if not np.isfinite(vals).all() or (d.tick_volume<0).any():raise ValueError("INVALID_OHLC_OR_TICK_VOLUME:"+p.name)
   valid=(d.high>=d[["open","close","low"]].max(axis=1))&(d.low<=d[["open","close","high"]].min(axis=1))
   if not valid.all():raise ValueError("INVALID_OHLC:"+p.name)
   if d.timestamp.duplicated().any() or not d.timestamp.is_monotonic_increasing:raise ValueError("BAD_ORDER_OR_DUPLICATES:"+p.name)
   frames.append(d[["timestamp","open","high","low","close","tick_volume"]])
   manifest.append({"file":p.name,"rows":len(d),"sha256":sha(p),"first":d.timestamp.iloc[0].isoformat(),"last":d.timestamp.iloc[-1].isoformat()})
 x=pd.concat(frames,ignore_index=True).sort_values("timestamp")
 dup=x.duplicated("timestamp",keep=False);removed=0;conflict=0
 if dup.any():
  for _,g in x.loc[dup].groupby("timestamp"):
   if len(g[["open","high","low","close","tick_volume"]].drop_duplicates())>1:conflict+=1
  if conflict:raise ValueError("CONFLICTING_CROSS_MONTH_DUPLICATES:"+str(conflict))
  before=len(x);x=x.drop_duplicates("timestamp",keep="first");removed=before-len(x)
 if x.timestamp.duplicated().any():raise ValueError("DUPLICATES_REMAIN")
 x=x.set_index("timestamp").sort_index()
 return x,{"months":len(manifest),"rows_after_identical_dedup":len(x),"identical_cross_month_rows_removed":removed,"conflicting_duplicate_groups":conflict,"files":manifest}

def resample_m5(x):
 g=x.resample("5min",origin="epoch",label="left",closed="left")
 out=g.agg({"open":"first","high":"max","low":"min","close":"last","tick_volume":"sum"})
 counts=g["close"].count()
 # A five-row bucket is valid only when all five exact minute timestamps exist.
 times=x.index.to_series().resample("5min",origin="epoch",label="left",closed="left").agg(["min","max"])
 expected_first=times.index
 expected_last=expected_first+pd.Timedelta(minutes=4)
 complete=(counts==5)&(times["min"].to_numpy()==expected_first.to_numpy())&(times["max"].to_numpy()==expected_last.to_numpy())
 return out.loc[complete].dropna()

def build_m10_signals(d):
 required={"open","high","low","close","tick_volume"}
 if not required.issubset(d.columns):raise ValueError("TICK_VOLUME_REQUIRED")
 o,h,l,c,tv=d.open,d.high,d.low,d.close,d.tick_volume
 tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
 atr=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
 baseline=tv.shift(1).rolling(20,min_periods=20).median().replace(0,np.nan)
 rel=tv/baseline
 rng=(h-l).replace(0,np.nan);body=(c-o).abs()
 lower=pd.concat([o,c],axis=1).min(axis=1)-l
 upper=h-pd.concat([o,c],axis=1).max(axis=1)
 prev_hi=h.rolling(20,min_periods=20).max().shift(1)
 prev_lo=l.rolling(20,min_periods=20).min().shift(1)
 ema20=c.ewm(span=20,adjust=False,min_periods=20).mean()
 ema50=c.ewm(span=50,adjust=False,min_periods=50).mean()
 high_effort=rel>=1.8
 low_effort=rel<=0.65
 # 1) High activity + wide directional result: effort/result continuation.
 effort_up=high_effort&(rng>=1.2*atr)&(c>o)&(c>=l+0.75*rng)
 effort_dn=high_effort&(rng>=1.2*atr)&(c<o)&(c<=l+0.25*rng)
 # 2) Low-activity two-bar pullback followed by a close through prior bar.
 low_pb_long=(tv.shift(1)<=0.65*baseline.shift(1))&(tv.shift(2)<=0.65*baseline.shift(2))&(c.shift(1)<c.shift(2))&(c.shift(2)<c.shift(3))&(ema20>ema50)&(c>h.shift(1))&(c>o)
 low_pb_short=(tv.shift(1)<=0.65*baseline.shift(1))&(tv.shift(2)<=0.65*baseline.shift(2))&(c.shift(1)>c.shift(2))&(c.shift(2)>c.shift(3))&(ema20<ema50)&(c<l.shift(1))&(c<o)
 # 3) High-volume climax beyond a prior extreme, rejected back into the range.
 climax_long=(l<prev_lo)&(c>prev_lo)&high_effort&(rng>=1.2*atr)&(c>=l+0.65*rng)
 climax_short=(h>prev_hi)&(c<prev_hi)&high_effort&(rng>=1.2*atr)&(c<=l+0.35*rng)
 # 4) High activity but compressed result at a prior extreme, with a rejection wick.
 absorb_long=(l<=prev_lo)&high_effort&(rng<=0.65*atr)&(lower>=1.5*body)&(c>=l+0.65*rng)
 absorb_short=(h>=prev_hi)&high_effort&(rng<=0.65*atr)&(upper>=1.5*body)&(c<=l+0.35*rng)
 # 5) Weak activity on a marginal new extreme: volume-price divergence/rejection.
 div_long=(l<prev_lo)&low_effort&(c>prev_lo)&(c>o)
 div_short=(h>prev_hi)&low_effort&(c<prev_hi)&(c<o)
 return {
  "m10_effort_result_continuation":pd.Series(np.select([effort_up,effort_dn],[1,-1],default=0),index=d.index),
  "m10_low_volume_pullback":pd.Series(np.select([low_pb_long,low_pb_short],[1,-1],default=0),index=d.index),
  "m10_volume_climax_reversal":pd.Series(np.select([climax_long,climax_short],[1,-1],default=0),index=d.index),
  "m10_high_volume_absorption":pd.Series(np.select([absorb_long,absorb_short],[1,-1],default=0),index=d.index),
  "m10_tick_volume_divergence":pd.Series(np.select([div_long,div_short],[1,-1],default=0),index=d.index),
 }

def build_execution_signals(m5):
 atr=atr_series(m5);_,_,last_hi,last_lo=confirmed_pivots(m5)
 families=build_m10_signals(m5);out=[];counts={}
 av=atr.to_numpy(float);idx=m5.index
 for family,series in families.items():
  n=0
  for i in np.flatnonzero(series.to_numpy(dtype=np.int8)):
   a=float(av[i]) if np.isfinite(av[i]) else np.nan
   stop=last_lo[i] if int(series.iloc[i])==1 else last_hi[i]
   if not np.isfinite(a) or a<=0 or not np.isfinite(stop):continue
   out.append({"family":family,"tag":family,"direction":int(series.iloc[i]),"signal_time":idx[i],"signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":a,"structural_stop":float(stop),"h1_regime":9,"m15_structure":0});n+=1
  counts[family]=n
 out.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
 return out,{"m5_bars":len(m5),"families":len(families),"eligible_signals_with_confirmed_swing":len(out),"signals_by_family":counts}

def run(source,out):
 out.mkdir(parents=True,exist_ok=True)
 m1,src=load_source_with_tick_volume(source);m5=resample_m5(m1)
 sigs,sa=build_execution_signals(m5);by={f:[s for s in sigs if s["family"]==f] for f in sorted({s["family"] for s in sigs})}
 trades=[];equity=[];metrics=[]
 for family,fs in by.items():
  for target in TARGETS_R:
   for split in SPLITS:
    t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
 td=pd.DataFrame(trades);ed=pd.DataFrame(equity);md=pd.DataFrame(metrics)
 qa=validate_trades(td)
 if qa["violations"]:raise RuntimeError("TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);ed.to_csv(out/"equity_curve.csv",index=False);md.to_csv(out/"metrics.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_M10_TICK_VOLUME_PORTFOLIO","method":"M10 Volume Price Analysis","symbol":"LiteFinance XAUUSD_l","source_side":"BID_ONLY","volume_field":"tick_volume","volume_semantics":"broker-feed tick/quote activity count; not traded lots or centralized market volume","source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":sa,"splits":SPLITS,"signal_timeframe":"M5","execution_timeframe":"M1","targets_R":list(TARGETS_R),"risk_per_trade":0.005,"stop":"last confirmed M5 swing; reject outside 0.5-2.0 causal M5 ATR","trade_qa":qa,"lockbox_2025_plus_used":False,"ask_available":False,"costs_included":False,"news_exclusion_applied":False,"multiple_testing_correction":False,"interpretation":"Tick-volume activity proxy only. Does not measure consolidated gold traded volume. Provisional research, not profitability approval.","limitations":["Tick volume is broker-feed quote activity, not centralized traded volume.","real_volume excluded because source audit found extreme anomalous values and semantics are unverified.","BID-only zero-spread execution proxy; no Ask verification or calibrated costs.","No scheduled-news exclusions, multiple-testing correction, nested parameter walk-forward, DSR/PBO/WFE or lockbox validation.","OHLC-derived M5 signals and M1 execution do not reconstruct native tick path."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# M10 tick-volume PA portfolio experiment\n\nFive independently labelled tick-activity/price-response hypotheses. Tick volume is not real traded volume. BID-only provisional portfolio test; not a profitability approval. See audit.json.\n",encoding="utf-8")
 return audit

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--source",required=True);ap.add_argument("--out",required=True);a=ap.parse_args()
 r=run(Path(a.source),Path(a.out));print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["eligible_signals_with_confirmed_swing"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))
if __name__=="__main__":main()

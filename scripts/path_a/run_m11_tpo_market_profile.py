#!/usr/bin/env python3
"""M11 TPO Market Profile: 30-minute OHLC-range approximation, causal prior-session signals."""
import argparse,hashlib,json,sys
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from scripts.path_a.run_brooks_price_action_study import (
 SPLITS,TARGETS_R,NY,load_m1,resample_complete,atr_series,confirmed_pivots,
 simulate_candidate,summarize
)
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

ROW_SIZE=0.10
TPO_MIN_BRACKETS=20
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()

def load_with_warmup(source:Path):
 m1,audit=load_m1(source)
 p=source/"M1_2015_12.csv"
 if not p.is_file():raise ValueError("WARMUP_MONTH_MISSING")
 d=pd.read_csv(p)
 need={"time","open","high","low","close"}
 if not need.issubset(d.columns):raise ValueError("WARMUP_SCHEMA_INVALID")
 t=pd.to_numeric(d.time,errors="coerce")
 if t.isna().any():raise ValueError("WARMUP_TIME_INVALID")
 d["timestamp"]=pd.to_datetime(t,unit="s",utc=True)
 for c in ("open","high","low","close"):d[c]=pd.to_numeric(d[c],errors="coerce")
 if not np.isfinite(d[["open","high","low","close"]].to_numpy(float)).all():raise ValueError("WARMUP_NONFINITE")
 w=d.set_index("timestamp")[["open","high","low","close"]]
 x=pd.concat([w,m1]).sort_index()
 dup=x.index.duplicated(keep=False);removed=0
 if dup.any():
  for ts,g in x.loc[dup].groupby(level=0):
   if len(g.drop_duplicates())>1:raise ValueError("WARMUP_CONFLICTING_DUPLICATE:"+str(ts))
  before=len(x);x=x[~x.index.duplicated(keep="first")];removed=before-len(x)
 audit.update({"warmup_file":p.name,"warmup_rows":len(w),"warmup_sha256":sha(p),"warmup_duplicate_rows_removed":removed})
 return x,audit

def build_30m_brackets(m1):
 local=m1.copy()
 local.index=local.index.tz_convert(NY)
 local["session_date"]=local.index.strftime("%Y-%m-%d")
 local["bracket_start_utc"]=m1.index.floor("30min")
 rows=[]
 for (day,start),g in local.groupby(["session_date","bracket_start_utc"],sort=True):
  if len(g)!=30:continue
  start_utc=start
  rows.append({"session_date":day,"start_utc":start_utc,"end_utc":start_utc+pd.Timedelta(minutes=30),
    "last_m1_time":g.index[-1].tz_convert("UTC"),"open":float(g.open.iloc[0]),
    "high":float(g.high.max()),"low":float(g.low.min()),"close":float(g.close.iloc[-1]),"m1_count":len(g)})
 return pd.DataFrame(rows).sort_values(["session_date","start_utc"]).reset_index(drop=True)

def build_tpo_profile(bars,row_size=ROW_SIZE):
 counts=Counter()
 for r in bars.itertuples():
  lo=int(np.floor(float(r.low)/row_size+1e-10))
  hi=int(np.floor(float(r.high)/row_size+1e-10))
  for level in range(lo,hi+1):counts[level]+=1
 if not counts:raise ValueError("EMPTY_TPO_PROFILE")
 total=sum(counts.values());mid=(min(counts)+max(counts))/2
 max_count=max(counts.values())
 poc=min((k for k,v in counts.items() if v==max_count),key=lambda k:(abs(k-mid),k))
 low=high=poc;covered=counts[poc];target=0.70*total;min_level=min(counts);max_level=max(counts)
 while covered<target:
  down=counts.get(low-1,0) if low>min_level else -1
  up=counts.get(high+1,0) if high<max_level else -1
  if down<0 and up<0:break
  if up>down:high+=1;covered+=max(up,0)
  else:low-=1;covered+=max(down,0)
 return {"poc":(poc+0.5)*row_size,"vah":(high+0.5)*row_size,"val":(low+0.5)*row_size,
         "total_tpo":total,"covered_tpo":covered,"coverage":covered/total,
         "brackets":int(bars.shape[0]),"row_size":row_size,"levels":dict(counts)}

def build_profiles(brackets):
 profiles={};records=[]
 for day,g in brackets.groupby("session_date",sort=True):
  if len(g)<TPO_MIN_BRACKETS:continue
  p=build_tpo_profile(g)
  profiles[day]=p
  records.append({"session_date":day,**{k:v for k,v in p.items() if k!="levels"}})
 return profiles,pd.DataFrame(records)

def build_signals(m1,m5,brackets,profiles):
 _,_,last_hi,last_lo=confirmed_pivots(m5);atr=atr_series(m5)
 m5idx=m5.index;signals=[];counts=Counter();prevdays=sorted(profiles)
 for pos,day in enumerate(prevdays):
  if pos==0:continue
  prev=profiles[prevdays[pos-1]]
  g=brackets[brackets.session_date==day].sort_values("start_utc").reset_index(drop=True)
  if len(g)<3:continue
  ib_high=float(g.iloc[:2].high.max());ib_low=float(g.iloc[:2].low.min())
  used={name:set() for name in ("m11_prior_value_area_rejection","m11_value_area_acceptance_breakout","m11_poc_rejection","m11_initial_balance_breakout")}
  for i,r in g.iterrows():
   if i<2:continue
   close=float(r.close);op=float(r.open);hi=float(r.high);lo=float(r.low)
   prev_close=float(g.iloc[i-1].close)
   candidates=[]
   if "short" not in used["m11_prior_value_area_rejection"] and hi>prev["vah"] and close<prev["vah"] and close<op:
    candidates.append(("m11_prior_value_area_rejection",-1,"short"))
   if "long" not in used["m11_prior_value_area_rejection"] and lo<prev["val"] and close>prev["val"] and close>op:
    candidates.append(("m11_prior_value_area_rejection",1,"long"))
   if "long" not in used["m11_value_area_acceptance_breakout"] and close>prev["vah"] and prev_close>prev["vah"]:
    candidates.append(("m11_value_area_acceptance_breakout",1,"long"))
   if "short" not in used["m11_value_area_acceptance_breakout"] and close<prev["val"] and prev_close<prev["val"]:
    candidates.append(("m11_value_area_acceptance_breakout",-1,"short"))
   if "long" not in used["m11_poc_rejection"] and lo<=prev["poc"] and close>prev["poc"] and close>op:
    candidates.append(("m11_poc_rejection",1,"long"))
   if "short" not in used["m11_poc_rejection"] and hi>=prev["poc"] and close<prev["poc"] and close<op:
    candidates.append(("m11_poc_rejection",-1,"short"))
   if "long" not in used["m11_initial_balance_breakout"] and close>ib_high and close>prev["vah"]:
    candidates.append(("m11_initial_balance_breakout",1,"long"))
   if "short" not in used["m11_initial_balance_breakout"] and close<ib_low and close<prev["val"]:
    candidates.append(("m11_initial_balance_breakout",-1,"short"))
   for family,direction,side in candidates:
    used[family].add(side)
    close_time=pd.Timestamp(r.end_utc)
    mi=int(m5idx.searchsorted(close_time,side="left")-1)
    if mi<0 or mi>=len(m5idx):continue
    av=float(atr.iloc[mi]) if np.isfinite(atr.iloc[mi]) else np.nan
    stop=last_lo[mi] if direction==1 else last_hi[mi]
    if not np.isfinite(av) or av<=0 or not np.isfinite(stop):continue
    signals.append({"family":family,"tag":family,"direction":direction,"signal_time":close_time-pd.Timedelta(minutes=5),
      "signal_close_time":close_time,"atr":av,"structural_stop":float(stop),"h1_regime":9,"m15_structure":0,
      "prior_poc":prev["poc"],"prior_vah":prev["vah"],"prior_val":prev["val"],"initial_balance_high":ib_high,"initial_balance_low":ib_low})
    counts[family]+=1
 signals.sort(key=lambda s:(s["signal_close_time"],s["family"],s["direction"]))
 return signals,dict(counts)

def run(source,out):
 out.mkdir(parents=True,exist_ok=True)
 m1,source_audit=load_with_warmup(source)
 m5=resample_complete(m1,"5min",5)
 brackets=build_30m_brackets(m1)
 profiles,profile_rows=build_profiles(brackets)
 signals,signal_counts=build_signals(m1,m5,brackets,profiles)
 families=sorted({s["family"] for s in signals});trades=[];curves=[];metrics=[]
 for family in families:
  fs=[s for s in signals if s["family"]==family]
  for target in TARGETS_R:
   for split in SPLITS:
    t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);curves.extend(e);metrics.append(summarize(t,split,family,target))
 td=pd.DataFrame(trades);md=pd.DataFrame(metrics)
 qa=validate_trades(td)
 if qa["violations"]:raise RuntimeError("TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);pd.DataFrame(curves).to_csv(out/"equity_curve.csv",index=False);md.to_csv(out/"metrics.csv",index=False)
 profile_rows.to_csv(out/"daily_tpo_profiles.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_M11_TPO_OHLC_APPROXIMATION","symbol":"LiteFinance XAUUSD_l","source_side":"BID_ONLY","source_audit":{k:v for k,v in source_audit.items() if k!="files"},
 "session_timezone":NY,"session_definition":"00:00-24:00 America/New_York calendar day","tpo_bracket_minutes":30,"price_row_size_usd":ROW_SIZE,
 "tpo_construction":"One TPO per 30-minute bracket per 0.10 USD price bin touched by that bracket's M1 OHLC low-high range; range-based approximation, not tick-path reconstruction.",
 "poc_tie_break":"Among equal maxima, choose the price bin nearest session range midpoint; lower price breaks any remaining tie.",
 "value_area":"Expand one price row at a time from POC toward the adjacent row with greater TPO count until at least 70% of all TPO counts are included; lower side wins ties.",
 "minimum_brackets_per_session":TPO_MIN_BRACKETS,"profiles":len(profile_rows),"complete_30m_brackets":len(brackets),
 "signal_counts":signal_counts,"signal_families":families,"targets_R":list(TARGETS_R),"splits":SPLITS,
 "execution":"next observed M1 open at or after completed 30m bracket close; confirmed M5 swing stop 0.5-2 ATR; existing Plan A daily/session controls; SL-first.",
 "trade_qa":qa,"lockbox_2025_plus_used":False,"ask_available":False,"costs_included":False,"news_exclusion_applied":False,
 "limitations":["TPO price levels are inferred from M1 high-low ranges; intrabracket path is not observed.","0.10 USD price row and midnight-New-York daily session are frozen research proxies, not exchange-specific contract settings.","BID-only zero-spread execution proxy; no Ask verification or calibrated costs.","No scheduled-news exclusions, multiple-testing correction across the full PA universe, nested parameter walk-forward, DSR/PBO/WFE or lockbox.","TPO Market Profile is adjacent auction-market methodology, not a pure price-action school and not a volume profile."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# M11 TPO Market Profile OHLC-range experiment\n\n30-minute TPO approximation from M1 high-low ranges. It is not a volume profile and does not use real_volume. See audit.json.\n",encoding="utf-8")
 print(json.dumps({k:audit[k] for k in ("status","profiles","complete_30m_brackets","signal_counts","trade_qa","limitations")},indent=2))
 return audit

if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",required=True);ap.add_argument("--out",required=True);a=ap.parse_args();run(Path(a.source),Path(a.out))

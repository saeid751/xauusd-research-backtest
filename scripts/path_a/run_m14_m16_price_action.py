#!/usr/bin/env python3
"""Independent Joe Ross, Naked Forex and James16 price-action proxy portfolios."""
from __future__ import annotations
import argparse,json
from collections import deque
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_m10_tick_volume_pa import load_source_with_tick_volume
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize

M14=("joe_ross_123_breakout","joe_ross_ross_hook")
M15=("naked_wammies_moolahs","naked_kangaroo_tail","naked_big_shadow","naked_last_kiss","naked_trendy_kangaroo","naked_bend_trade")
M16=("j16_pinbar_confluence","j16_outside_bar_confluence","j16_inside_bar_breakout","j16_double_bar_high_low_close")
FAMILIES=M14+M15+M16

def resample_exact(m1,minutes):
 g=m1.resample(f"{minutes}min",origin="epoch",label="left",closed="left")
 out=g.agg({"open":"first","high":"max","low":"min","close":"last"})
 counts=g["close"].count()
 times=m1.index.to_series().resample(f"{minutes}min",origin="epoch",label="left",closed="left").agg(["min","max"])
 first=times.index;last=first+pd.Timedelta(minutes=minutes-1)
 good=(counts==minutes)&(times["min"].to_numpy()==first.to_numpy())&(times["max"].to_numpy()==last.to_numpy())
 return out.loc[good].dropna()

def build_signals(h1):
 d=h1.copy();o,h,l,c=(d[k].to_numpy(float) for k in ("open","high","low","close"))
 atr=atr_series(d).to_numpy(float);ema=d.close.ewm(span=20,adjust=False,min_periods=20).mean().to_numpy(float)
 slope=ema-np.roll(ema,5);slope[:5]=np.nan
 highs,lows,last_hi,last_lo=confirmed_pivots(d)
 hi_map={};lo_map={}
 for confirm,pivot,value in highs:hi_map.setdefault(confirm,[]).append((pivot,value))
 for confirm,pivot,value in lows:lo_map.setdefault(confirm,[]).append((pivot,value))
 events=deque(maxlen=3);recent_l=[];recent_h=[];signals=[];used=set()
 def emit(fam,i,side,stop):
  if i>=len(d)-1 or not np.isfinite(atr[i]) or atr[i]<=0 or not np.isfinite(stop):return
  key=(fam,i,side)
  if key in used:return
  used.add(key)
  signals.append({"family":fam,"tag":fam,"direction":side,"signal_time":d.index[i],
   "signal_close_time":d.index[i]+pd.Timedelta(hours=1),"atr":float(atr[i]),
   "structural_stop":float(stop),"h1_regime":9,"m15_structure":0})
 for i in range(30,len(d)-1):
  new_events=[]
  for p,v in lo_map.get(i,[]):
   e=("L",p,v);recent_l.append(e);new_events.append(e)
  for p,v in hi_map.get(i,[]):
   e=("H",p,v);recent_h.append(e);new_events.append(e)
  for e in sorted(new_events,key=lambda z:z[1]):events.append(e)
  while recent_l and i-recent_l[0][1]>30:recent_l.pop(0)
  while recent_h and i-recent_h[0][1]>30:recent_h.pop(0)
  up=np.isfinite(ema[i]) and c[i]>ema[i] and slope[i]>0
  dn=np.isfinite(ema[i]) and c[i]<ema[i] and slope[i]<0
  near_sup=np.isfinite(last_lo[i]) and abs(l[i]-last_lo[i])<=0.25*atr[i]
  near_res=np.isfinite(last_hi[i]) and abs(h[i]-last_hi[i])<=0.25*atr[i]
  rng=max(h[i]-l[i],1e-12);body=abs(c[i]-o[i]);lw=min(o[i],c[i])-l[i];uw=h[i]-max(o[i],c[i])
  bull_close=(c[i]-l[i])/rng>=0.70;bear_close=(h[i]-c[i])/rng>=0.70
  bull_tail=lw>=2*max(body,0.02*atr[i]) and lw>=0.60*rng and bull_close
  bear_tail=uw>=2*max(body,0.02*atr[i]) and uw>=0.60*rng and bear_close
  # Joe Ross: confirmed alternating 1-2-3 pivots followed by close through point 2.
  if len(events)>=3:
   a,b,cc=list(events)[-3:]
   if (a[0],b[0],cc[0])==("L","H","L") and cc[2]>a[2] and c[i]>b[2] and cc[1]<i:
    emit(M14[0],i,1,cc[2])
   if (a[0],b[0],cc[0])==("H","L","H") and cc[2]<a[2] and c[i]<b[2] and cc[1]<i:
    emit(M14[0],i,-1,cc[2])
  # Ross Hook: breakout, first pullback/failure to extend, then secondary break.
  prior_hi=h[max(0,i-12):i].max();prior_lo=l[max(0,i-12):i].min()
  rh_long=(c[i-4]>h[max(0,i-12):i-4].max()) and (h[i-2]<=h[i-3]) and (c[i-1]<c[i-2]) and c[i]>h[i-1]
  rh_short=(c[i-4]<l[max(0,i-12):i-4].min()) and (l[i-2]>=l[i-3]) and (c[i-1]>c[i-2]) and c[i]<l[i-1]
  if rh_long:emit(M14[1],i,1,l[max(0,i-4):i].min())
  if rh_short:emit(M14[1],i,-1,h[max(0,i-4):i].max())
  # Naked Forex: Wammies/Moolahs require two confirmed same-side pivots and a second-touch catalyst.
  recent_l=[e for e in recent_l if 6<=i-e[1]<=30]
  recent_h=[e for e in recent_h if 6<=i-e[1]<=30]
  if len(recent_l)>=2:
   p1,p2=recent_l[-2:]
   if abs(p2[2]-p1[2])<=0.30*atr[i] and bull_tail and abs(l[i]-p2[2])<=0.35*atr[i]:
    emit(M15[0],i,1,min(l[i],p2[2]))
  if len(recent_h)>=2:
   p1,p2=recent_h[-2:]
   if abs(p2[2]-p1[2])<=0.30*atr[i] and bear_tail and abs(h[i]-p2[2])<=0.35*atr[i]:
    emit(M15[0],i,-1,max(h[i],p2[2]))
  if bull_tail and near_sup:emit(M15[1],i,1,l[i])
  if bear_tail and near_res:emit(M15[1],i,-1,h[i])
  avg_body=np.mean(np.abs(c[max(0,i-5):i]-o[max(0,i-5):i]))
  if avg_body>0 and body>=2.0*avg_body and c[i]>o[i] and c[i]>h[i-1] and o[i]<l[i-1]:
   emit(M15[2],i,1,l[i])
  if avg_body>0 and body>=2.0*avg_body and c[i]<o[i] and c[i]<l[i-1] and o[i]>h[i-1]:
   emit(M15[2],i,-1,h[i])
  # Last Kiss: breakout of 20-bar boundary, retest within 3-10 bars, then renewed close.
  rhi=h[max(0,i-20):i].max();rlo=l[max(0,i-20):i].min()
  lk_long=(c[i-5]>h[max(0,i-25):i-5].max()) and l[i-2]<=c[i-5]+0.20*atr[i] and c[i-2]>=c[i-5]-0.20*atr[i] and c[i]>h[i-1]
  lk_short=(c[i-5]<l[max(0,i-25):i-5].min()) and h[i-2]>=c[i-5]-0.20*atr[i] and c[i-2]<=c[i-5]+0.20*atr[i] and c[i]<l[i-1]
  if lk_long:emit(M15[3],i,1,l[i-2:i+1].min())
  if lk_short:emit(M15[3],i,-1,h[i-2:i+1].max())
  if bull_tail and up and abs(l[i]-ema[i])<=0.5*atr[i]:emit(M15[4],i,1,l[i])
  if bear_tail and dn and abs(h[i]-ema[i])<=0.5*atr[i]:emit(M15[4],i,-1,h[i])
  # Bend Trade: third touch of a repeatedly defended pivot zone, no candle catalyst required.
  if len(recent_l)>=3 and max(e[2] for e in recent_l[-3:])-min(e[2] for e in recent_l[-3:])<=0.30*atr[i] and near_sup and c[i]>o[i]:
   emit(M15[5],i,1,l[i])
  if len(recent_h)>=3 and max(e[2] for e in recent_h[-3:])-min(e[2] for e in recent_h[-3:])<=0.30*atr[i] and near_res and c[i]<o[i]:
   emit(M15[5],i,-1,h[i])
  # James16: location + classic PA bar patterns; levels use only confirmed pivots.
  round_level=round(c[i]/10.0)*10.0
  near_round=abs(c[i]-round_level)<=0.25*atr[i]
  if bull_tail and near_sup and near_round:emit(M16[0],i,1,l[i])
  if bear_tail and near_res and near_round:emit(M16[0],i,-1,h[i])
  outside=(h[i]>h[i-1]) and (l[i]<l[i-1])
  if outside and c[i]>o[i] and bull_close and near_sup:emit(M16[1],i,1,l[i])
  if outside and c[i]<o[i] and bear_close and near_res:emit(M16[1],i,-1,h[i])
  inside=(h[i-1]<h[i-2]) and (l[i-1]>l[i-2])
  if inside and c[i]>h[i-1] and near_sup:emit(M16[2],i,1,l[i-1])
  if inside and c[i]<l[i-1] and near_res:emit(M16[2],i,-1,h[i-1])
  tol=0.10*atr[i]
  if abs(h[i]-h[i-1])<=tol and c[i]<o[i] and c[i-1]<o[i-1] and near_res:
   emit(M16[3],i,-1,max(h[i],h[i-1]))
  if abs(l[i]-l[i-1])<=tol and c[i]>o[i] and c[i-1]>o[i-1] and near_sup:
   emit(M16[3],i,1,min(l[i],l[i-1]))
 signals.sort(key=lambda z:(z["signal_close_time"],z["family"],z["direction"]))
 counts={f:sum(s["family"]==f for s in signals) for f in FAMILIES}
 return signals,{"signal_timeframe":"H1","execution_timeframe":"M1","families":len(FAMILIES),"eligible_signals":len(signals),"signals_by_family":counts}

def validate_h1_trades(trades):
 if trades.empty:return {"trades":0,"violations":[]}
 violations=[]
 entry=pd.to_datetime(trades.entry_time_utc,utc=True);signal=pd.to_datetime(trades.signal_time_utc,utc=True)
 signal_close=signal+pd.Timedelta(hours=1);exit_time=pd.to_datetime(trades.exit_time_utc,utc=True)
 if (entry<signal_close).any():violations.append("ENTRY_BEFORE_COMPLETED_H1_CLOSE")
 ratio=trades.risk_price/trades.atr_h1
 if ((ratio<0.5-1e-9)|(ratio>2.0+1e-9)).any():violations.append("STOP_ATR_RANGE")
 ny=entry.dt.tz_convert("America/New_York")
 if not (((ny.dt.hour>=2)&(ny.dt.hour<5))|((ny.dt.hour>=7)&(ny.dt.hour<10))).all():violations.append("OFF_SESSION_ENTRY")
 en=exit_time.dt.tz_convert("America/New_York")
 if ((en.dt.hour>16)|((en.dt.hour==16)&(en.dt.minute>0))).any():violations.append("EXIT_AFTER_1600_ET")
 if (exit_time>=pd.to_datetime(trades.split.map(lambda s:SPLITS[s][1]),utc=True)).any():violations.append("SPLIT_BOUNDARY")
 for _,g in trades.assign(_entry=entry,_exit=exit_time,_day=ny.dt.date.astype(str)).groupby(["split","family","target_r"]):
  g=g.sort_values("_entry")
  if len(g)>1 and (g._entry.iloc[1:].reset_index(drop=True)<=g._exit.iloc[:-1].reset_index(drop=True)).any():violations.append("OVERLAPPING_POSITIONS")
  daily=g.groupby("_day").agg(n=("pnl_r","size"),r=("pnl_r","sum"))
  if (daily.n>2).any():violations.append("MORE_THAN_TWO_TRADES_PER_DAY")
  if (daily.r < -2.0-1e-8).any():violations.append("DAILY_LOSS_BELOW_MINUS_2R")
 return {"trades":len(trades),"violations":sorted(set(violations)),"signal_close_rule":"H1 start + 60 minutes","min_stop_atr":0.5,"max_stop_atr":2.0}

def run(source,out):
 out.mkdir(parents=True,exist_ok=True)
 m1,source_audit=load_source_with_tick_volume(source)
 h1=resample_exact(m1,60);signals,sa=build_signals(h1)
 trades=[];equity=[];metrics=[]
 for family in FAMILIES:
  fs=[s for s in signals if s["family"]==family]
  for target in TARGETS_R:
   for split in SPLITS:
    t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
 td=pd.DataFrame(trades);md=pd.DataFrame(metrics)
 if not td.empty:
  td["atr_h1"]=td["atr_m5"]
  td["signal_close_time_utc"]=(pd.to_datetime(td["signal_time_utc"],utc=True)+pd.Timedelta(hours=1)).astype(str)
 qa=validate_h1_trades(td)
 if qa["violations"]:raise RuntimeError("TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);md.to_csv(out/"metrics.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_H1_PA_METHODS","methods":["Joe Ross Law of Charts","Naked Forex (Nekritin/Peters)","James16 community PA"],"source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5","source_audit":{k:v for k,v in source_audit.items() if k!="files"},"signal_audit":sa,"trades":len(td),"trade_qa":qa,"splits":SPLITS,"targets_R":list(TARGETS_R),"risk_per_trade":0.005,"lockbox_2025_plus_used":False,"limitations":["Deterministic OHLC proxies; not discretionary replication.","H1 signal timeframe chosen for common comparison; original James16 commonly emphasizes daily/weekly charts and Naked Forex supports multiple timeframes.","BID-only zero-spread execution proxy; no Ask verification or calibrated costs.","No scheduled-news exclusions or calibrated commission/slippage/latency; BID-only zero-spread execution remains provisional.",
"No full parameter-level nested walk-forward, full equity-curve WFE or lockbox approval. Method-level rolling-origin, DSR, Romano-Wolf and CSCV PBO diagnostics are produced separately.",
"Fibonacci/harmonic and Elliott Wave rules deliberately excluded."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# Joe Ross, Naked Forex and James16 independent PA method portfolios\n\nEach family is separately identified. H1 signals, M1 BID-only execution proxy. See audit.json for limitations.\n",encoding="utf-8")
 return audit
def self_test():
 idx=pd.date_range("2024-01-01",periods=1000,freq="h",tz="UTC")
 base=2000+0.02*np.arange(1000)+3*np.sin(np.arange(1000)/8)
 d=pd.DataFrame({"open":base-.2,"high":base+.8,"low":base-.8,"close":base},index=idx)
 s,a=build_signals(d)
 assert a["families"]==12 and set(a["signals_by_family"])==set(FAMILIES)
 assert all(x["signal_close_time"]>x["signal_time"] for x in s)
 print("SELF_TEST_PASS",a["eligible_signals"])
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
 if a.self_test:self_test()
 else:
  if not a.source or not a.out:ap.error("--source and --out required")
  r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["eligible_signals"],"trades":r["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

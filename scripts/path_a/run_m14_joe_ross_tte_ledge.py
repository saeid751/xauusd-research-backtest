#!/usr/bin/env python3
"""M14 Joe Ross Traders Trick Entry and Ledge independent H1/M1 proxy study."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np,pandas as pd
from scripts.path_a.run_m10_tick_volume_pa import load_source_with_tick_volume
from scripts.path_a.run_m14_m16_price_action import resample_exact,validate_h1_trades
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
FAMILIES=("joe_ross_traders_trick_entry","joe_ross_ledge")
def build_signals(d):
 n=len(d);o=d.open.to_numpy(float);h=d.high.to_numpy(float);l=d.low.to_numpy(float);c=d.close.to_numpy(float)
 atr=atr_series(d).to_numpy(float);highs,lows,_,_=confirmed_pivots(d)
 highs_by={};lows_by={}
 for confirm,pivot,price in highs:highs_by.setdefault(confirm,[]).append((pivot,float(price)))
 for confirm,pivot,price in lows:lows_by.setdefault(confirm,[]).append((pivot,float(price)))
 out=[]
 # Causal TTE state machine. A confirmed #2 pivot starts the correction count;
 # the second/third correction bar defines a stop-entry trigger. The entry
 # signal is only emitted after a later completed H1 bar trades through it,
 # while price remains short of #2.
 states=[]
 seen_l=[];seen_h=[]
 for i in range(n):
  seen_l.extend(lows_by.get(i,[]));seen_h.extend(highs_by.get(i,[]))
  seen_l=[x for x in seen_l if i-x[0]<=60];seen_h=[x for x in seen_h if i-x[0]<=60]
  for p2,v2 in highs_by.get(i,[]):
   prior=[x for x in seen_l if x[0]<p2]
   if prior:
    p1,v1=prior[-1]
    if 3<=p2-p1<=30 and p1>=10 and c[p1]-c[p1-10]<-0.8*atr[p1]:
     states.append({"dir":1,"p1":p1,"p2":p2,"p2_price":v2,"confirm":i,"count":0,"trigger":None,"trigger_i":None})
  for p2,v2 in lows_by.get(i,[]):
   prior=[x for x in seen_h if x[0]<p2]
   if prior:
    p1,v1=prior[-1]
    if 3<=p2-p1<=30 and p1>=10 and c[p1]-c[p1-10]>0.8*atr[p1]:
     states.append({"dir":-1,"p1":p1,"p2":p2,"p2_price":v2,"confirm":i,"count":0,"trigger":None,"trigger_i":None})
  keep=[]
  for st in states:
   if i<=st["confirm"]:keep.append(st);continue
   if i-st["confirm"]>12:continue
   if st["dir"]==1:
    if c[i]>=st["p2_price"] or l[i]<=l[st["p1"]]:continue
    if st["trigger"] is None:
     if h[i]<h[i-1] and l[i]<l[i-1]:
      st["count"]+=1
      if st["count"] in (2,3):
       risk=max(h[i]-l[st["p1"]],1e-12);room=st["p2_price"]-h[i]
       if room>=risk:st["trigger"]=h[i]+0.01;st["trigger_i"]=i
     elif st["count"]>0:
      st["count"]=0
    elif i>st["trigger_i"] and h[i]>=st["trigger"] and c[i]<st["p2_price"]:
     out.append({"family":FAMILIES[0],"tag":FAMILIES[0],"direction":1,"signal_time":d.index[i],"signal_close_time":d.index[i]+pd.Timedelta(hours=1),"atr":float(atr[i]),"structural_stop":float(l[st["p1"]]),"h1_regime":9,"m15_structure":0})
     continue
   else:
    if c[i]<=st["p2_price"] or h[i]>=h[st["p1"]]:continue
    if st["trigger"] is None:
     if l[i]>l[i-1] and h[i]>h[i-1]:
      st["count"]+=1
      if st["count"] in (2,3):
       risk=max(h[st["p1"]]-l[i],1e-12);room=l[i]-st["p2_price"]
       if room>=risk:st["trigger"]=l[i]-0.01;st["trigger_i"]=i
     elif st["count"]>0:
      st["count"]=0
    elif i>st["trigger_i"] and l[i]<=st["trigger"] and c[i]>st["p2_price"]:
     out.append({"family":FAMILIES[0],"tag":FAMILIES[0],"direction":-1,"signal_time":d.index[i],"signal_close_time":d.index[i]+pd.Timedelta(hours=1),"atr":float(atr[i]),"structural_stop":float(h[st["p1"]]),"h1_regime":9,"m15_structure":0})
     continue
   keep.append(st)
  states=keep
 # Ledge: 4–10 H1 bars, two matching highs and lows within 3 assumed quote ticks
 # (0.03 USD), in a prior directional leg; breakout continuation only.
 last_signal=-100
 for i in range(20,n):
  if i-last_signal<4:continue
  a=float(atr[i]) if np.isfinite(atr[i]) else np.nan
  if not np.isfinite(a) or a<=0:continue
  for length in range(4,11):
   start=i-length
   if start<10:continue
   wh=h[start:i];wl=l[start:i]
   hi_level=max(wh,key=lambda x:int(np.sum(np.abs(wh-x)<=0.03)))
   lo_level=max(wl,key=lambda x:int(np.sum(np.abs(wl-x)<=0.03)))
   hi_touches=int(np.sum(np.abs(wh-hi_level)<=0.03));lo_touches=int(np.sum(np.abs(wl-lo_level)<=0.03))
   if hi_touches<2 or lo_touches<2:continue
   # Ensure at least one bar separates matching extrema.
   hi_idx=np.flatnonzero(np.abs(wh-hi_level)<=0.03);lo_idx=np.flatnonzero(np.abs(wl-lo_level)<=0.03)
   if len(hi_idx)<2 or len(lo_idx)<2 or np.min(np.diff(hi_idx))<2 or np.min(np.diff(lo_idx))<2:continue
   prior_move=c[start-1]-c[start-10]
   if prior_move>0.8*a and c[i]>hi_level+0.03 and c[i]>o[i]:
    out.append({"family":FAMILIES[1],"tag":FAMILIES[1],"direction":1,"signal_time":d.index[i],"signal_close_time":d.index[i]+pd.Timedelta(hours=1),"atr":a,"structural_stop":float(lo_level),"h1_regime":9,"m15_structure":0});last_signal=i;break
   if prior_move< -0.8*a and c[i]<lo_level-0.03 and c[i]<o[i]:
    out.append({"family":FAMILIES[1],"tag":FAMILIES[1],"direction":-1,"signal_time":d.index[i],"signal_close_time":d.index[i]+pd.Timedelta(hours=1),"atr":a,"structural_stop":float(hi_level),"h1_regime":9,"m15_structure":0});last_signal=i;break
 return sorted(out,key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))

def run(source,out):
 out.mkdir(parents=True,exist_ok=True)
 m1,source_audit=load_source_with_tick_volume(source);h1=resample_exact(m1,60);signals=build_signals(h1)
 trades=[];equity=[];metrics=[]
 for family in FAMILIES:
  fs=[s for s in signals if s["family"]==family]
  for target in TARGETS_R:
   for split in SPLITS:
    t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
 columns=["split","family","tag","target_r","direction","signal_time_utc","entry_time_utc","exit_time_utc","entry","stop","target","exit","risk_price","atr_m5","pnl_r","pnl_cash","exit_reason","new_york_day","h1_regime","m15_structure"]
 td=pd.DataFrame(trades,columns=columns);md=pd.DataFrame(metrics)
 if not td.empty:
  td["atr_h1"]=td["atr_m5"]
  td["signal_close_time_utc"]=(pd.to_datetime(td["signal_time_utc"],utc=True)+pd.Timedelta(hours=1)).astype(str)
 qa=validate_h1_trades(td)
 if qa["violations"]:raise RuntimeError("TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);md.to_csv(out/"metrics.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False)
 pd.DataFrame([{k:v for k,v in x.items() if k not in ("signal_time","signal_close_time")} for x in signals]).to_csv(out/"signals.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_M14_TTE_LEDGE","families":list(FAMILIES),"signal_count":len(signals),"signals_by_family":{f:sum(x["family"]==f for x in signals) for f in FAMILIES},"source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5","source_audit":{k:v for k,v in source_audit.items() if k!="files"},"signal_timeframe":"H1","execution_timeframe":"M1","trade_qa":qa,"targets_R":list(TARGETS_R),"splits":SPLITS,"risk_per_trade":0.005,"lockbox_2025_plus_used":False,"limitations":["TTE and Ledge are mechanical H1 proxies; TTE stop-entry is approximated by a completed-H1 breakout of the second/third correction-bar trigger.","Ledge matching tolerance assumes 0.01 USD quote tick and uses 0.03 USD for three ticks; verify broker tick size before treating as native.","BID-only zero-spread execution proxy; no Ask verification, calibrated costs or scheduled-news exclusion."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# Joe Ross TTE and Ledge independent experiment\n\nTwo separate H1 signal families, M1 BID execution. See audit.json for limitations.\n",encoding="utf-8")
 print(json.dumps({"status":audit["status"],"signal_count":len(signals),"signals_by_family":audit["signals_by_family"],"trade_qa":qa},indent=2));return audit
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",required=True,type=Path);ap.add_argument("--out",required=True,type=Path);a=ap.parse_args();run(a.source,a.out)

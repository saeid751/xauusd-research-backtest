#!/usr/bin/env python3
"""M15 Naked Forex: six independent M5 pattern families; unique IDs prevent merging with H1 variants."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np,pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import load_source,resample
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

FAMILIES=("naked_last_kiss","naked_big_shadow","naked_wammies_moolahs","naked_kangaroo_tail","naked_big_belt","naked_trendy_kangaroo")
def registered_family_name(family):return "naked_m5_"+family.removeprefix("naked_")
NY="America/New_York"
def build_signals(d):
 n=len(d);o=d.open.to_numpy(float);h=d.high.to_numpy(float);l=d.low.to_numpy(float);c=d.close.to_numpy(float)
 atr=atr_series(d).to_numpy(float);ema=d.close.ewm(span=20,adjust=False).mean().to_numpy(float)
 prev_hi=d.high.rolling(20,min_periods=20).max().shift(1).to_numpy(float)
 prev_lo=d.low.rolling(20,min_periods=20).min().shift(1).to_numpy(float)
 out={k:np.zeros(n,dtype=np.int8) for k in FAMILIES}
 rng=np.maximum(h-l,1e-12);body=np.abs(c-o)
 close_pos=(c-l)/rng
 # Shared catalyst shapes.
 lower_tail=np.minimum(o,c)-l;upper_tail=h-np.maximum(o,c)
 bull_k=(lower_tail>=2*np.maximum(body,0.01))&(lower_tail/rng>=0.60)&(close_pos>=0.70)&(rng>=1.2*atr)&(l<=prev_lo+0.25*atr)
 bear_k=(upper_tail>=2*np.maximum(body,0.01))&(upper_tail/rng>=0.60)&(close_pos<=0.30)&(rng>=1.2*atr)&(h>=prev_hi-0.25*atr)
 # Kangaroo Tail: reversal catalyst at a prior 20-bar zone, entry on next-bar break.
 for i in range(1,n):
  if bull_k[i-1] and c[i]>h[i-1]:out["naked_kangaroo_tail"][i]=1
  if bear_k[i-1] and c[i]<l[i-1]:out["naked_kangaroo_tail"][i]=-1
 # Trendy Kangaroo: same tail catalyst, but only with EMA trend and a pullback to EMA20.
 slope=ema-np.r_[np.full(5,np.nan),ema[:-5]]
 for i in range(1,n):
  if bull_k[i-1] and c[i]>h[i-1] and c[i-1]>ema[i-1] and slope[i-1]>0 and l[i-1]<=ema[i-1]+0.25*atr[i-1]:
   out["naked_trendy_kangaroo"][i]=1
  if bear_k[i-1] and c[i]<l[i-1] and c[i-1]<ema[i-1] and slope[i-1]<0 and h[i-1]>=ema[i-1]-0.25*atr[i-1]:
   out["naked_trendy_kangaroo"][i]=-1
 # Big Shadow: outside bar with decisive close at a prior zone; entry on next-bar break.
 outside=(h>np.r_[np.nan,h[:-1]])&(l<np.r_[np.nan,l[:-1]])
 bull_shadow=outside&(close_pos>=0.80)&(rng>=1.2*atr)&(l<=prev_lo+0.25*atr)
 bear_shadow=outside&(close_pos<=0.20)&(rng>=1.2*atr)&(h>=prev_hi-0.25*atr)
 for i in range(1,n):
  if bull_shadow[i-1] and c[i]>h[i-1]:out["naked_big_shadow"][i]=1
  if bear_shadow[i-1] and c[i]<l[i-1]:out["naked_big_shadow"][i]=-1
 # Big Belt: first observed bar of a new NY trading week, gap against prior close,
 # decisive belt close at a prior zone; entry on next-bar break of belt extreme.
 local=d.index.tz_convert(NY)
 week=local.to_period("W-SUN")
 new_week=np.r_[False,week[1:]!=week[:-1]]
 for i in range(1,n):
  if not new_week[i] or not np.isfinite(atr[i]) or atr[i]<=0:continue
  gap=o[i]-c[i-1]
  # The belt candle itself is the signal; the following completed bar must break its extreme.
  if i+1<n:
   if gap < -0.5*atr[i] and close_pos[i]>=0.80 and l[i]<=prev_lo[i]+0.25*atr[i] and c[i+1]>h[i]:
    out["naked_big_belt"][i+1]=1
   if gap > 0.5*atr[i] and close_pos[i]<=0.20 and h[i]>=prev_hi[i]-0.25*atr[i] and c[i+1]<l[i]:
    out["naked_big_belt"][i+1]=-1
 # Wammies/Moolahs: two confirmed swing lows/highs forming a higher-low/lower-high
 # retest near a zone, followed by a close through the intervening neckline.
 highs,lows,_,_=confirmed_pivots(d)
 lows_by={};highs_by={}
 for confirm,pivot,price in lows:lows_by.setdefault(confirm,[]).append((pivot,price))
 for confirm,pivot,price in highs:highs_by.setdefault(confirm,[]).append((pivot,price))
 seen_l=[];seen_h=[]
 for i in range(n):
  seen_l.extend(lows_by.get(i,[]));seen_h.extend(highs_by.get(i,[]))
  seen_l=[x for x in seen_l if i-x[0]<=30];seen_h=[x for x in seen_h if i-x[0]<=30]
  if len(seen_l)>=2:
   (p1,v1),(p2,v2)=seen_l[-2:]
   if p2-p1>=3 and 0.10*atr[i]<=v2-v1<=0.50*atr[i] and v2<=prev_lo[i]+0.75*atr[i]:
    neck=float(np.max(h[p1:p2+1]))
    if c[i-1]<=neck<c[i]:out["naked_wammies_moolahs"][i]=1
  if len(seen_h)>=2:
   (p1,v1),(p2,v2)=seen_h[-2:]
   if p2-p1>=3 and 0.10*atr[i]<=v1-v2<=0.50*atr[i] and v2>=prev_hi[i]-0.75*atr[i]:
    neck=float(np.min(l[p1:p2+1]))
    if c[i-1]>=neck>c[i]:out["naked_wammies_moolahs"][i]=-1
 # Last Kiss: a 20-bar box with at least two touches on each side, breakout,
 # then a return to the broken edge with a directional catalyst close.
 state_dir=0;level=np.nan;break_i=-1;box_mid=np.nan
 for i in range(21,n):
  if state_dir==0:
   wh=float(np.max(h[i-20:i]));wl=float(np.min(l[i-20:i]));width=wh-wl
   if width<=4*atr[i] and width>=0.5*atr[i]:
    th=int(np.sum(h[i-20:i]>=wh-0.25*atr[i]));tl=int(np.sum(l[i-20:i]<=wl+0.25*atr[i]))
    if th>=2 and tl>=2:
     if c[i]>wh:state_dir=1;level=wh;break_i=i;box_mid=(wh+wl)/2
     elif c[i]<wl:state_dir=-1;level=wl;break_i=i;box_mid=(wh+wl)/2
  else:
   if i-break_i>10 or (state_dir==1 and c[i]<box_mid) or (state_dir==-1 and c[i]>box_mid):
    state_dir=0;level=np.nan;break_i=-1
   elif state_dir==1 and l[i]<=level+0.25*atr[i] and c[i]>level and c[i]>o[i]:
    out["naked_last_kiss"][i]=1;state_dir=0
   elif state_dir==-1 and h[i]>=level-0.25*atr[i] and c[i]<level and c[i]<o[i]:
    out["naked_last_kiss"][i]=-1;state_dir=0
 return {k:pd.Series(v,index=d.index,name=k) for k,v in out.items()}

def build_execution_signals(m5):
 atr=atr_series(m5).to_numpy(float);_,_,last_hi,last_lo=confirmed_pivots(m5);index=m5.index
 out=[];counts={}
 families=build_signals(m5)
 for family,series in families.items():
  count=0
  for i in np.flatnonzero(series.to_numpy(dtype=np.int8)):
   direction=int(series.iloc[i]);a=float(atr[i]) if np.isfinite(atr[i]) else np.nan
   stop=last_lo[i] if direction==1 else last_hi[i]
   if not np.isfinite(a) or a<=0 or not np.isfinite(stop):continue
   registered_family=registered_family_name(family)
   out.append({"family":registered_family,"tag":family,"direction":direction,"signal_time":index[i],
    "signal_close_time":index[i]+pd.Timedelta(minutes=5),"atr":a,"structural_stop":float(stop),"h1_regime":9,"m15_structure":0})
   count+=1
  counts[registered_family]=count
 out.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
 return out,{"m5_bars":len(m5),"families":len(families),"eligible_signals_with_confirmed_swing":len(out),"signals_by_family":counts}

def run(source,out):
 out.mkdir(parents=True,exist_ok=True)
 m1,source_audit=load_source(source);m5=resample(m1,"5min")
 signals,audit=build_execution_signals(m5)
 all_trades=[];all_equity=[];metrics=[]
 for family in FAMILIES:
  registered_family="naked_m5_"+family.removeprefix("naked_")
  fs=[s for s in signals if s["family"]==registered_family]
  for target in TARGETS_R:
   for split in SPLITS:
    t,e=simulate_candidate(m1,fs,registered_family,target,split);all_trades.extend(t);all_equity.extend(e);metrics.append(summarize(t,split,registered_family,target))
 td=pd.DataFrame(all_trades);md=pd.DataFrame(metrics);qa=validate_trades(td)
 if qa["violations"]:raise RuntimeError("TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);pd.DataFrame(all_equity).to_csv(out/"equity_curve.csv",index=False);md.to_csv(out/"metrics.csv",index=False)
 result={"status":"COMPLETED_PROVISIONAL_M15_NAKED_FOREX_M5","symbol":"LiteFinance XAUUSD_l","side":"BID_ONLY","source_audit":{k:v for k,v in source_audit.items() if k!="files"},
  "timeframe":"M5 signals; M1 execution","families":[registered_family_name(f) for f in FAMILIES],"signal_audit":audit,"targets_R":list(TARGETS_R),"splits":SPLITS,
  "trade_qa":qa,"risk_per_trade":0.005,"stop":"last confirmed M5 swing; 0.5-2.0 ATR eligibility",
  "execution_controls":{"max_trades_per_new_york_day":2,"daily_stop_R":-2,"sessions":["02:00-05:00","07:00-10:00 America/New_York"],"exit":"16:00 America/New_York","collision":"STOP_FIRST"},
  "lockbox_2025_plus_used":False,"ask_available":False,"costs_included":False,"news_exclusion_applied":False,
  "limitations":["Mechanical M5 proxies of a multi-timeframe discretionary book; zone context approximated by prior 20-bar extremes.","BID-only zero-spread execution; no Ask, commission, slippage, swap, latency or scheduled-news exclusion.","No nested parameter walk-forward or lockbox; results are not profitability approval."]}
 (out/"audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# M15 Naked Forex M5 independent setup screen\n\nSix named Naked Forex catalysts tested independently on LiteFinance XAUUSD_l M5 signals/M1 execution. M5 family IDs are namespaced to keep them distinct from H1 experiments. See audit.json for limitations.\n",encoding="utf-8")
 print(json.dumps({"status":result["status"],"signals":audit["eligible_signals_with_confirmed_swing"],"signal_counts":audit["signals_by_family"],"trade_qa":qa},indent=2))
 return result

if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",required=True);ap.add_argument("--out",required=True);a=ap.parse_args();run(Path(a.source),Path(a.out))

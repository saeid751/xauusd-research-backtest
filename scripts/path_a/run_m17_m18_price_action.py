#!/usr/bin/env python3
"""DIBS and Turtle Soup price-action systems with explicit M1 stop-entry execution."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_m10_tick_volume_pa import load_source_with_tick_volume
from scripts.path_a.run_m14_m16_price_action import resample_exact
from scripts.path_a.run_brooks_price_action_study import SPLITS,atr_series

NY="America/New_York";TARGETS=(1.0,2.0,3.0)
FAMILIES=("dibs_hourly_inside_bar","turtle_soup_20day_failure","turtle_soup_plus_one")

def in_session(ts):
 z=ts.tz_convert(NY);return (2<=z.hour<5) or (7<=z.hour<10)

def build_ny_daily(h1):
 local=h1.index.tz_convert(NY);labels=(local-pd.Timedelta(hours=17)).date
 rows=[]
 for day,positions in pd.Series(np.arange(len(h1)),index=h1.index).groupby(labels):
  g=h1.iloc[positions.to_numpy()]
  if len(g)<20:continue
  rows.append({"session_day":str(day),"start_time":g.index[0],"end_time":g.index[-1]+pd.Timedelta(hours=1),
   "open":float(g.open.iloc[0]),"high":float(g.high.max()),"low":float(g.low.min()),"close":float(g.close.iloc[-1]),"h1_bars":len(g)})
 if not rows:raise ValueError("NO_COMPLETE_NY_DAILY_BARS")
 d=pd.DataFrame(rows).set_index("start_time").sort_index()
 return d

def build_dibs_signals(h1):
 atr=atr_series(h1);day_open={}
 for i,ts in enumerate(h1.index):
  if ts.hour==6 and ts.minute==0:day_open[ts.date()]=float(h1.open.iloc[i])
 out=[]
 for i in range(1,len(h1)):
  ts=h1.index[i]
  if not (6<=ts.hour<15):continue
  op=day_open.get(ts.date())
  if op is None:continue
  inside=(h1.high.iloc[i]<=h1.high.iloc[i-1]) and (h1.low.iloc[i]>=h1.low.iloc[i-1])
  a=float(atr.iloc[i]) if np.isfinite(atr.iloc[i]) else np.nan
  if not inside or not np.isfinite(a) or a<=0:continue
  ib_hi=float(h1.high.iloc[i]);ib_lo=float(h1.low.iloc[i])
  # DIBS only trades the breakout whose trigger lies on the correct side of the 06:00 GMT day open.
  # If the inside bar straddles the open, both directions could trigger; skip this ambiguous OHLC case.
  if ib_lo>=op and ib_hi>op:direction=1;trigger=ib_hi;stop=ib_lo
  elif ib_hi<=op and ib_lo<op:direction=-1;trigger=ib_lo;stop=ib_hi
  else:continue
  close=ts+pd.Timedelta(hours=1);expiry=pd.Timestamp(f"{ts.date()} 15:00:00",tz="UTC")
  if close>=expiry:continue
  out.append({"family":FAMILIES[0],"direction":direction,"signal_time":ts,"signal_close_time":close,
   "entry_trigger":trigger,"structural_stop":stop,"atr_signal":a,"expiry_time":expiry})
 return out

def build_turtle_signals(h1,d1):
 atr_d=atr_series(d1);out=[]
 day_to_j={str(day):j for j,day in enumerate(d1.session_day)}
 # Standard Turtle Soup: same-session reversal order after a new 20-day extreme; 4-session age rule.
 used_standard=set()
 for i,ts in enumerate(h1.index):
  day=(ts.tz_convert(NY)-pd.Timedelta(hours=17)).date().isoformat()
  j=day_to_j.get(day)
  if j is None or j<20:continue
  prior=d1.iloc[j-20:j]
  lo=float(prior.low.min());hi=float(prior.high.max())
  lo_pos=np.flatnonzero(prior.low.to_numpy(float)==lo);hi_pos=np.flatnonzero(prior.high.to_numpy(float)==hi)
  lo_age=20-int(lo_pos[-1]);hi_age=20-int(hi_pos[-1])
  a=float(atr_d.iloc[j]) if np.isfinite(atr_d.iloc[j]) else np.nan
  if not np.isfinite(a) or a<=0:continue
  session_start=d1.index[j];session_end=pd.Timestamp(d1.end_time.iloc[j])
  current=h1.loc[session_start:ts]
  if lo_age>=4 and float(h1.low.iloc[i])<lo and (day,"L") not in used_standard:
   day_low=float(current.low.min())
   out.append({"family":FAMILIES[1],"direction":1,"signal_time":ts,"signal_close_time":ts+pd.Timedelta(hours=1),
    "entry_trigger":lo+0.05,"structural_stop":day_low-0.01,"atr_signal":a,"expiry_time":session_end,"stop_mode":"fixed"})
   used_standard.add((day,"L"))
  if hi_age>=4 and float(h1.high.iloc[i])>hi and (day,"H") not in used_standard:
   day_high=float(current.high.max())
   out.append({"family":FAMILIES[1],"direction":-1,"signal_time":ts,"signal_close_time":ts+pd.Timedelta(hours=1),
    "entry_trigger":hi-0.05,"structural_stop":day_high+0.01,"atr_signal":a,"expiry_time":session_end,"stop_mode":"fixed"})
   used_standard.add((day,"H"))
 # Turtle Soup Plus One: day one closes beyond the old 20-day extreme; entry order is active on day two only.
 for j in range(20,len(d1)-1):
  prior=d1.iloc[j-20:j];cur=d1.iloc[j];nextday=d1.iloc[j+1]
  lo=float(prior.low.min());hi=float(prior.high.max())
  lo_pos=np.flatnonzero(prior.low.to_numpy(float)==lo);hi_pos=np.flatnonzero(prior.high.to_numpy(float)==hi)
  lo_age=20-int(lo_pos[-1]);hi_age=20-int(hi_pos[-1])
  a=float(atr_d.iloc[j]) if np.isfinite(atr_d.iloc[j]) else np.nan
  if not np.isfinite(a) or a<=0:continue
  if lo_age>=3 and float(cur.low)<lo and float(cur.close)<=lo:
   out.append({"family":FAMILIES[2],"direction":1,"signal_time":d1.index[j],"signal_close_time":pd.Timestamp(cur.end_time),
    "entry_trigger":lo,"structural_stop":float(cur.low),"atr_signal":a,"expiry_time":pd.Timestamp(nextday.end_time),"stop_mode":"plus_one_dynamic"})
  if hi_age>=3 and float(cur.high)>hi and float(cur.close)>=hi:
   out.append({"family":FAMILIES[2],"direction":-1,"signal_time":d1.index[j],"signal_close_time":pd.Timestamp(cur.end_time),
    "entry_trigger":hi,"structural_stop":float(cur.high),"atr_signal":a,"expiry_time":pd.Timestamp(nextday.end_time),"stop_mode":"plus_one_dynamic"})
 out.sort(key=lambda s:(s["signal_close_time"],s["family"],s["direction"]))
 return out

def simulate_trigger_portfolio(m1,signals,family,target,split):
 start,end=(pd.Timestamp(v,tz="UTC") for v in SPLITS[split])
 idx=m1.index;trades=[];equity=100000.0;daily_r={};daily_n={};next_free=0
 for s in signals:
  if s["family"]!=family:continue
  signal_close=pd.Timestamp(s["signal_close_time"])
  window_start_i=int(idx.searchsorted(signal_close,side="left"))
  begin=max(window_start_i,next_free)
  expiry_i=int(idx.searchsorted(pd.Timestamp(s["expiry_time"]),side="left"))
  filled=False
  for i in range(begin,min(expiry_i,len(m1))):
   et=idx[i]
   if et>=end:break
   if not in_session(et):continue
   if not(start<=et<end):continue
   day=et.tz_convert(NY).date().isoformat()
   if daily_n.get(day,0)>=2 or daily_r.get(day,0.0)<=-2.0:continue
   direction=int(s["direction"]);trigger=float(s["entry_trigger"])
   if direction==1 and float(m1.high.iloc[i])>=trigger:
    entry=max(float(m1.open.iloc[i]),trigger)
   elif direction==-1 and float(m1.low.iloc[i])<=trigger:
    entry=min(float(m1.open.iloc[i]),trigger)
   else:continue
   stop=float(s["structural_stop"])
   if s.get("stop_mode")=="plus_one_dynamic":
    stop=min(stop,float(m1.low.iloc[window_start_i:i+1].min()))-0.01 if direction==1 else max(stop,float(m1.high.iloc[window_start_i:i+1].max()))+0.01
   risk=entry-stop if direction==1 else stop-entry
   if risk<=0 or risk<0.5*float(s["atr_signal"]) or risk>2.0*float(s["atr_signal"]):
    filled=True;break
   target_px=entry+direction*target*risk
   eod=pd.Timestamp(f"{day} 16:00:00",tz=NY).tz_convert("UTC")
   eod_i=min(int(idx.searchsorted(eod,side="left")),len(m1))
   last_i=None;exit_i=None;exit_px=None;reason=None
   for k in range(i,eod_i):
    if idx[k].tz_convert(NY).date().isoformat()!=day:break
    last_i=k
    hi=float(m1.high.iloc[k]);lo=float(m1.low.iloc[k])
    if direction==1:
     sl=lo<=stop;tp=hi>=target_px
    else:
     sl=hi>=stop;tp=lo<=target_px
    if sl:exit_i=k;exit_px=stop;reason="SL";break
    if tp:exit_i=k;exit_px=target_px;reason="TP";break
   if exit_i is None:
    if last_i is None:filled=True;break
    exit_i=last_i;exit_px=float(m1.close.iloc[last_i]);reason="TIME"
   pnl=direction*(float(exit_px)-entry)/risk;cash=equity*0.005*pnl;equity+=cash
   daily_r[day]=daily_r.get(day,0.0)+pnl;daily_n[day]=daily_n.get(day,0)+1
   trades.append({"split":split,"family":family,"target_r":target,"direction":direction,
    "signal_time_utc":pd.Timestamp(s["signal_time"]).isoformat(),"signal_close_time_utc":signal_close.isoformat(),
    "entry_time_utc":et.isoformat(),"exit_time_utc":(idx[exit_i]+pd.Timedelta(minutes=1)).isoformat(),
    "entry":entry,"stop":stop,"target":target_px,"exit":float(exit_px),"risk_price":risk,
    "atr_signal":float(s["atr_signal"]),"pnl_r":pnl,"pnl_cash":cash,"exit_reason":reason,"new_york_day":day})
   next_free=exit_i+1;filled=True;break
  if filled:continue
 return trades

def summarize(ts,family,target,split):
 r=np.array([t["pnl_r"] for t in ts],float);win=r[r>0].sum();loss=-r[r<0].sum()
 return {"split":split,"family":family,"target_r":target,"trades":len(r),"win_rate":float((r>0).mean()) if len(r) else None,
  "mean_r":float(r.mean()) if len(r) else None,"profit_factor":float(win/loss) if loss>0 else (None if win==0 else float("inf")),"total_r":float(r.sum()) if len(r) else 0.0}

def validate_trades(td):
 if td.empty:return {"trades":0,"violations":[]}
 v=[];entry=pd.to_datetime(td.entry_time_utc,utc=True);sig=pd.to_datetime(td.signal_close_time_utc,utc=True);exit_t=pd.to_datetime(td.exit_time_utc,utc=True)
 if (entry<sig).any():v.append("ENTRY_BEFORE_SIGNAL_CLOSE")
 ratio=td.risk_price/td.atr_signal
 if ((ratio<0.5-1e-9)|(ratio>2+1e-9)).any():v.append("STOP_ATR_RANGE")
 ny=entry.dt.tz_convert(NY)
 if not (((ny.dt.hour>=2)&(ny.dt.hour<5))|((ny.dt.hour>=7)&(ny.dt.hour<10))).all():v.append("OFF_SESSION")
 local_exit=exit_t.dt.tz_convert(NY)
 if ((local_exit.dt.hour>16)|((local_exit.dt.hour==16)&(local_exit.dt.minute>0))).any():v.append("EXIT_AFTER_1600_ET")
 if (exit_t>=pd.to_datetime(td.split.map(lambda s:SPLITS[s][1]),utc=True)).any():v.append("SPLIT_BOUNDARY")
 for _,g in td.assign(_entry=entry,_exit=exit_t,_day=ny.dt.date.astype(str)).groupby(["split","family","target_r"]):
  g=g.sort_values("_entry")
  if len(g)>1 and (g._entry.iloc[1:].reset_index(drop=True)<=g._exit.iloc[:-1].reset_index(drop=True)).any():v.append("OVERLAPPING_POSITIONS")
  day=g.groupby("_day").agg(n=("pnl_r","size"),r=("pnl_r","sum"))
  if (day.n>2).any():v.append("MORE_THAN_TWO_TRADES_PER_DAY")
  if (day.r < -2.0-1e-8).any():v.append("DAILY_LOSS_BELOW_MINUS_2R")
 return {"trades":len(td),"violations":sorted(set(v))}

def run(source,out):
 out.mkdir(parents=True,exist_ok=True);m1,src=load_source_with_tick_volume(source);h1=resample_exact(m1,60);d1=build_ny_daily(h1)
 dibs=build_dibs_signals(h1);turtle=build_turtle_signals(h1,d1);signals=sorted(dibs+turtle,key=lambda s:(s["signal_close_time"],s["family"],s["direction"]))
 audits={"h1_bars":len(h1),"ny_daily_bars":len(d1),"families":len(FAMILIES),"eligible_signals":len(signals),
  "signals_by_family":{f:sum(s["family"]==f for s in signals) for f in FAMILIES},"dibs_signals":len(dibs),"turtle_signals":len(turtle)}
 all_trades=[];metrics=[]
 for family in FAMILIES:
  for target in TARGETS:
   for split in SPLITS:
    ts=simulate_trigger_portfolio(m1,signals,family,target,split);all_trades.extend(ts);metrics.append(summarize(ts,family,target,split))
 td=pd.DataFrame(all_trades);md=pd.DataFrame(metrics);qa=validate_trades(td)
 if qa["violations"]:raise RuntimeError("TRIGGER_TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);md.to_csv(out/"metrics.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_DIBS_TURTLE_SOUP","methods":["DIBS","Turtle Soup","Turtle Soup Plus One"],"source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
  "source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":audits,"trade_qa":qa,"splits":SPLITS,"targets_R":TARGETS,
  "execution":"M1 BID OHLC; stop-entry at frozen trigger; stop-first; time exit 16:00 ET","risk_per_trade":0.005,"lockbox_2025_plus_used":False,
  "limitations":["DIBS is a frozen H1 inside-bar adaptation of a method often described with hourly charts and a 06:00 GMT daily-open filter; exit management is standardized to 1R/2R/3R rather than discretionary scaling.",
  "Turtle Soup uses New York 17:00 ET session-day bars aggregated from available H1 bars; it is a daily-method proxy, not a reconstruction of every original discretionary rule.",
  "BID-only zero-spread execution proxy; no Ask verification, commission, slippage, latency or scheduled-news exclusions.",
  "No global multiple-testing correction, nested parameter-level walk-forward, DSR/PBO/WFE or lockbox approval."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# DIBS and Turtle Soup independent PA methods\n\nThree separately registered stop-entry families; see audit.json for source and execution limitations.\n",encoding="utf-8")
 return audit

def self_test():
 idx=pd.date_range("2024-01-01",periods=5*24*60,freq="min",tz="UTC")
 base=2000+np.sin(np.arange(1000)/8)
 m1=pd.DataFrame({"open":base,"high":base+0.5,"low":base-0.5,"close":base+0.1},index=idx)
 h1=resample_exact(m1,60)
 d1=build_ny_daily(h1)
 assert len(h1)>0 and len(d1)>=1
 assert set(FAMILIES)=={"dibs_hourly_inside_bar","turtle_soup_20day_failure","turtle_soup_plus_one"}
 print("SELF_TEST_PASS",len(h1),len(d1))
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
 if a.self_test:self_test()
 else:
  if not a.source or not a.out:ap.error("--source and --out required")
  r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["eligible_signals"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

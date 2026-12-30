#!/usr/bin/env python3
"""Independent seven-family Bob Volman-style 70-tick quote-bar proxy study.

External Dukascopy XAUUSD feed only. This is not LiteFinance-native data or a
claim to reproduce discretionary Volman decisions exactly.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd

SPLITS={"DEV":("2016-01-01","2023-01-01"),"VAL":("2023-01-01","2025-01-01")}
TARGETS=(1.0,2.0,3.0)
FAMILIES=("volman_dd_double_doji","volman_fb_first_break","volman_sb_second_break","volman_bb_block_break","volman_rb_range_break","volman_irb_inside_range_break","volman_arb_advanced_range_break")
NY="America/New_York"

def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()

def load_bars(source:Path):
 files=sorted(source.glob("volman_70tick_*.csv.gz"))
 if not files:raise ValueError("NO_70TICK_BAR_FILES")
 frames=[];manifest=[]
 for p in files:
  d=pd.read_csv(p)
  need={"bar_id","start_time_utc","end_time_utc","bid_open","bid_high","bid_low","bid_close","ask_open","ask_high","ask_low","ask_close","tick_count"}
  if not need.issubset(d.columns):raise ValueError("MISSING_BAR_COLUMNS:"+p.name)
  if (pd.to_numeric(d.tick_count,errors="coerce")!=70).any():raise ValueError("NON_70_TICK_BAR:"+p.name)
  for c in ("bid_open","bid_high","bid_low","bid_close","ask_open","ask_high","ask_low","ask_close"):
   d[c]=pd.to_numeric(d[c],errors="coerce")
  if not np.isfinite(d[list(need-{"bar_id","start_time_utc","end_time_utc","tick_count"})].to_numpy(float)).all():raise ValueError("NONFINITE_BAR:"+p.name)
  if (d.ask_low<d.bid_low).any() or (d.ask_high<d.bid_high).any() or (d.ask_open<d.bid_open).any() or (d.ask_close<d.bid_close).any():raise ValueError("CROSSED_QUOTE_BAR:"+p.name)
  d["start_time"]=pd.to_datetime(d.start_time_utc,utc=True,format="mixed")
  d["end_time"]=pd.to_datetime(d.end_time_utc,utc=True,format="mixed")
  if (d.end_time<d.start_time).any() or not d.start_time.is_monotonic_increasing:raise ValueError("BAD_BAR_TIME:"+p.name)
  d["mid_open"]=(d.bid_open+d.ask_open)/2
  d["mid_high"]=(d.bid_high+d.ask_high)/2
  d["mid_low"]=(d.bid_low+d.ask_low)/2
  d["mid_close"]=(d.bid_close+d.ask_close)/2
  manifest.append({"file":p.name,"rows":len(d),"sha256":sha(p),"first":d.start_time.iloc[0].isoformat(),"last":d.end_time.iloc[-1].isoformat()})
  frames.append(d)
 x=pd.concat(frames,ignore_index=True).sort_values("bar_id").reset_index(drop=True)
 if x.bar_id.duplicated().any():raise ValueError("DUPLICATE_BAR_IDS")
 if len(x)>1 and not np.all(np.diff(x.bar_id.to_numpy(np.int64))==1):raise ValueError("NON_CONTIGUOUS_BAR_IDS")
 if not x.start_time.is_monotonic_increasing or x.start_time.duplicated().any():raise ValueError("NON_MONOTONIC_OR_DUPLICATE_BAR_TIMES")
 return x,{"files":len(files),"bars":len(x),"first":x.start_time.iloc[0].isoformat(),"last":x.end_time.iloc[-1].isoformat(),"files_manifest":manifest}

def add_features(d):
 x=d.copy()
 c=x.mid_close;h=x.mid_high;l=x.mid_low;o=x.mid_open
 tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
 x["atr14"]=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
 x["ema20"]=c.ewm(span=20,adjust=False,min_periods=20).mean()
 x["ema20_slope10"]=x.ema20-x.ema20.shift(10)
 x["eff10"]=(c-c.shift(10)).abs()/c.diff().abs().rolling(10,min_periods=10).sum().replace(0,np.nan)
 x["range10_hi"]=h.rolling(10,min_periods=10).max().shift(1)
 x["range10_lo"]=l.rolling(10,min_periods=10).min().shift(1)
 x["range5_hi"]=h.rolling(5,min_periods=5).max().shift(1)
 x["range5_lo"]=l.rolling(5,min_periods=5).min().shift(1)
 x["bar_range"]=h-l
 x["body"]=(c-o).abs()
 x["doji"]=x.body<=0.20*x.bar_range.replace(0,np.nan)
 x["prior_range10"]=x.range10_hi-x.range10_lo
 return x

def build_signals(bars):
 x=add_features(bars);o=x.mid_open;h=x.mid_high;l=x.mid_low;c=x.mid_close
 atr=x.atr14;ema=x.ema20;slope=x.ema20_slope10;eff=x.eff10
 up=(c>ema)&(slope>0);dn=(c<ema)&(slope<0)
 sig=[]
 def add(mask,fam,direction,stop):
  ix=np.flatnonzero(mask.fillna(False).to_numpy() if hasattr(mask,"fillna") else np.asarray(mask,dtype=bool))
  sv=stop.to_numpy(float) if hasattr(stop,"to_numpy") else np.asarray(stop,dtype=float)
  for i in ix:
   if i<1 or i>=len(x)-1 or not np.isfinite(atr.iloc[i]) or atr.iloc[i]<=0 or not np.isfinite(sv[i]):continue
   sig.append({"family":fam,"direction":int(direction[i] if hasattr(direction,"__len__") and not isinstance(direction,(int,np.integer)) else direction),"signal_index":int(i),"signal_time":x.end_time.iloc[i],"atr":float(atr.iloc[i]),"structural_stop":float(sv[i])})
 # DD: two adjacent dojis with matching extremes; close-confirmed breakout in EMA direction.
 tol=0.15*atr
 dd_pair=x.doji & x.doji.shift(1) & ((h-h.shift(1)).abs()<=tol) & ((l-l.shift(1)).abs()<=tol)
 add(dd_pair.shift(1,fill_value=False)&up&(c>x.range5_hi),FAMILIES[0],1,l.rolling(2).min())
 add(dd_pair.shift(1,fill_value=False)&dn&(c<x.range5_lo),FAMILIES[0],-1,h.rolling(2).max())
 # FB: first pullback after a strong directional impulse; trigger breaks prior bar in trend direction.
 impulse_up=(c.shift(2)-c.shift(8))>1.5*atr.shift(2)
 impulse_dn=(c.shift(8)-c.shift(2))>1.5*atr.shift(2)
 pb_up=(c.shift(1)<c.shift(2))&(c.shift(2)<c.shift(3))&(c.shift(3)>c.shift(6))
 pb_dn=(c.shift(1)>c.shift(2))&(c.shift(2)>c.shift(3))&(c.shift(3)<c.shift(6))
 add(impulse_up&pb_up&up&(c>h.shift(1))& (x.eff10>0.35),FAMILIES[1],1,l.rolling(6).min())
 add(impulse_dn&pb_dn&dn&(c<l.shift(1))& (x.eff10>0.35),FAMILIES[1],-1,h.rolling(6).max())
 # SB: a first trend-side break fails to extend; second close-confirmed break resumes trend.
 first_fail_up=up.shift(4)&(c.shift(3)>h.shift(4))&(c.shift(2)<h.shift(4))&(c.shift(1)<c.shift(2))
 first_fail_dn=dn.shift(4)&(c.shift(3)<l.shift(4))&(c.shift(2)>l.shift(4))&(c.shift(1)>c.shift(2))
 add(first_fail_up&up&(c>h.shift(1)),FAMILIES[2],1,l.rolling(5).min())
 add(first_fail_dn&dn&(c<l.shift(1)),FAMILIES[2],-1,h.rolling(5).max())
 # BB: 3-6 bar compact overlapping block; confirmed close outside block.
 overlap=(x.bar_range.rolling(5).mean()<=0.75*atr)&((x.mid_high.rolling(5).max()-x.mid_low.rolling(5).min())<=2.5*atr)
 add(overlap.shift(1,fill_value=False)&(c>x.range5_hi)&up,FAMILIES[3],1,l.rolling(5).min())
 add(overlap.shift(1,fill_value=False)&(c<x.range5_lo)&dn,FAMILIES[3],-1,h.rolling(5).max())
 # RB: low-efficiency 10-bar auction/range followed by close outside prior range.
 range_reg=(eff<0.20)&(x.prior_range10<=4.0*atr)
 add(range_reg.shift(1,fill_value=False)&(c>x.range10_hi)&(x.bar_range>0.8*atr),FAMILIES[4],1,x.range10_hi)
 add(range_reg.shift(1,fill_value=False)&(c<x.range10_lo)&(x.bar_range>0.8*atr),FAMILIES[4],-1,x.range10_lo)
 # IRB: 3-bar micro-range within a larger 10-bar range, breakout still inside parent range.
 micro_hi=h.rolling(3,min_periods=3).max().shift(1);micro_lo=l.rolling(3,min_periods=3).min().shift(1)
 micro_range=micro_hi-micro_lo
 irb_compression=(micro_range<=0.8*atr)&(eff<0.25)&(x.prior_range10>2*atr)
 strong_up=(c>micro_hi+0.10*atr)&(c<x.range10_hi)&(x.bar_range>=0.6*atr)&(c>=l+0.70*x.bar_range)
 strong_dn=(c<micro_lo-0.10*atr)&(c>x.range10_lo)&(x.bar_range>=0.6*atr)&(c<=l+0.30*x.bar_range)
 add(irb_compression&strong_up&up,FAMILIES[5],1,micro_lo)
 add(irb_compression&strong_dn&dn,FAMILIES[5],-1,micro_hi)
 # ARB: prior range breakout, boundary retest, then close through retest bar.
 prior_up=c.shift(4)>x.range10_hi.shift(4);prior_dn=c.shift(4)<x.range10_lo.shift(4)
 retest_up=(l.shift(2)<=x.range10_hi.shift(3))&(c.shift(2)>=x.range10_hi.shift(3))
 retest_dn=(h.shift(2)>=x.range10_lo.shift(3))&(c.shift(2)<=x.range10_lo.shift(3))
 add(prior_up&retest_up&up&(c>h.shift(1)),FAMILIES[6],1,l.rolling(4).min())
 add(prior_dn&retest_dn&dn&(c<l.shift(1)),FAMILIES[6],-1,h.rolling(4).max())
 sig.sort(key=lambda z:(z["signal_index"],z["family"],z["direction"]))
 counts={f:sum(s["family"]==f for s in sig) for f in FAMILIES}
 return x,sig,{"bars":len(x),"families":len(FAMILIES),"eligible_signals":len(sig),"signals_by_family":counts}

def in_session(ts):
 z=ts.tz_convert(NY);return (2<=z.hour<5) or (7<=z.hour<10)

def simulate(bars,signals,family,target,split):
 start,end=(pd.Timestamp(v,tz="UTC") for v in SPLITS[split])
 trades=[];equity=100000.0;daily_r={};daily_n={};next_free=0
 for s in signals:
  i=s["signal_index"]
  if s["family"]!=family or i+1>=len(bars):continue
  entry_i=i+1;et=bars.start_time.iloc[entry_i]
  if not(start<=et<end) or not in_session(et):continue
  day=et.tz_convert(NY).date().isoformat()
  if entry_i<next_free or daily_n.get(day,0)>=2 or daily_r.get(day,0.0)<=-2:continue
  direction=s["direction"];entry=float(bars.ask_open.iloc[entry_i] if direction==1 else bars.bid_open.iloc[entry_i])
  stop=float(s["structural_stop"]);risk=entry-stop if direction==1 else stop-entry
  if risk<=0 or risk<0.5*s["atr"] or risk>2.0*s["atr"]:continue
  target_px=entry+direction*target*risk
  eod=pd.Timestamp(f"{day} 16:00:00",tz=NY).tz_convert("UTC")
  exit_i=None;exit_px=None;reason=None;last_completed_before_eod=None
  for j in range(entry_i,len(bars)):
   st=bars.start_time.iloc[j]
   if st.tz_convert(NY).date().isoformat()!=day:break
   if st>=eod:break
   if bars.end_time.iloc[j]>eod:break
   last_completed_before_eod=j
   if direction==1:
    sl=bars.bid_low.iloc[j]<=stop;tp=bars.bid_high.iloc[j]>=target_px
   else:
    sl=bars.ask_high.iloc[j]>=stop;tp=bars.ask_low.iloc[j]<=target_px
   if sl:exit_i=j;exit_px=stop;reason="SL";break
   if tp:exit_i=j;exit_px=target_px;reason="TP";break
  if exit_i is None:
   if last_completed_before_eod is None:continue
   exit_i=last_completed_before_eod
   exit_px=float(bars.bid_close.iloc[exit_i] if direction==1 else bars.ask_close.iloc[exit_i])
   reason="TIME"
  pnl=direction*(float(exit_px)-entry)/risk
  cash=equity*0.005*pnl;equity+=cash;daily_r[day]=daily_r.get(day,0)+pnl;daily_n[day]=daily_n.get(day,0)+1
  trades.append({"split":split,"family":family,"target_r":target,"direction":direction,"signal_time_utc":s["signal_time"].isoformat(),"entry_time_utc":et.isoformat(),"exit_time_utc":bars.end_time.iloc[exit_i].isoformat(),"entry":entry,"stop":stop,"target":target_px,"exit":float(exit_px),"risk_price":risk,"atr_70tick":s["atr"],"pnl_r":pnl,"pnl_cash":cash,"exit_reason":reason,"new_york_day":day})
  next_free=exit_i+1
 return trades

def summarize(ts,family,target,split):
 r=np.array([t["pnl_r"] for t in ts],float);win=r[r>0].sum();loss=-r[r<0].sum()
 return {"split":split,"family":family,"target_r":target,"trades":len(r),"win_rate":float((r>0).mean()) if len(r) else None,"mean_r":float(r.mean()) if len(r) else None,"profit_factor":float(win/loss) if loss>0 else (None if win==0 else float("inf")),"total_r":float(r.sum()) if len(r) else 0.0}

def run(source,out):
 out.mkdir(parents=True,exist_ok=True);bars,source_audit=load_bars(source);features,signals,signal_audit=build_signals(bars)
 all_trades=[];metrics=[]
 for family in FAMILIES:
  fs=[s for s in signals if s["family"]==family]
  for target in TARGETS:
   for split in SPLITS:
    ts=simulate(features,fs,family,target,split);all_trades.extend(ts);metrics.append(summarize(ts,family,target,split))
 td=pd.DataFrame(all_trades);md=pd.DataFrame(metrics)
 violations=[]
 if not td.empty:
  et=pd.to_datetime(td.entry_time_utc,utc=True,format="mixed");xt=pd.to_datetime(td.exit_time_utc,utc=True,format="mixed");ny=et.dt.tz_convert(NY)
  if (et<pd.to_datetime(td.signal_time_utc,utc=True,format="mixed")).any():violations.append("ENTRY_BEFORE_SIGNAL_CLOSE")
  if not (((ny.dt.hour>=2)&(ny.dt.hour<5))|((ny.dt.hour>=7)&(ny.dt.hour<10))).all():violations.append("OFF_SESSION")
  if (xt>=pd.to_datetime(td.split.map(lambda s:SPLITS[s][1]),utc=True,format="mixed")).any():violations.append("SPLIT_BOUNDARY")
  ratio=td.risk_price/td.atr_70tick
  if ((ratio<0.5-1e-9)|(ratio>2.0+1e-9)).any():violations.append("STOP_ATR_RANGE")
  local_exit=xt.dt.tz_convert(NY)
  if ((local_exit.dt.hour>16)|((local_exit.dt.hour==16)&(local_exit.dt.minute>0))).any():violations.append("EXIT_AFTER_1600_ET")
  for _,g in td.groupby(["split","family","target_r"]):
   g=g.sort_values("entry_time_utc")
   if len(g)>1 and (pd.to_datetime(g.entry_time_utc,utc=True,format="mixed").iloc[1:].reset_index(drop=True)<=pd.to_datetime(g.exit_time_utc,utc=True,format="mixed").iloc[:-1].reset_index(drop=True)).any():violations.append("OVERLAP")
   daily=g.groupby("new_york_day").agg(n=("pnl_r","size"),r=("pnl_r","sum"))
   if (daily.n>2).any():violations.append("DAILY_TRADE_CAP")
   if (daily.r < -2.0-1e-8).any():violations.append("DAILY_LOSS_LIMIT")
 if violations:raise RuntimeError("TRADE_QA_FAILED:"+",".join(sorted(set(violations))))
 td.to_csv(out/"trades.csv",index=False);md.to_csv(out/"metrics.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_EXTERNAL_FEED_70TICK_VOLMAN_PROXY","method":"Bob Volman seven 70-tick setup proxies","instrument":"Dukascopy XAUUSD; external feed, not LiteFinance XAUUSD_l","source_audit":{k:v for k,v in source_audit.items() if k!="files_manifest"},"signal_audit":signal_audit,"trade_qa":{"trades":len(td),"violations":[]},"splits":SPLITS,"targets_R":TARGETS,"entry":"next 70-tick bar open; long at Ask, short at Bid","exit":"long stop/target on Bid; short stop/target on Ask; stop-first","risk":0.005,"lockbox_2025_plus_used":False,"limitations":["External Dukascopy XAUUSD feed, not LiteFinance XAUUSD_l; broker equivalence not established.","70-tick bars are quote-update bars, not centralized exchange trades.","Seven setups are deterministic proxies and do not capture all discretionary Volman chart reading.","No calibrated commission, latency or slippage beyond observed Bid/Ask spread; no news exclusions.","No global multiple-testing correction, nested parameter walk-forward, DSR/PBO/WFE or lockbox validation."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# Bob Volman 70-tick external-feed proxy portfolio\n\nSeven separately reported deterministic entry-setup proxies. External Dukascopy XAUUSD Bid/Ask feed, not LiteFinance-native. See audit.json for limitations.\n",encoding="utf-8")
 return audit

def self_test():
 idx=pd.date_range("2024-01-01",periods=500,freq="min",tz="UTC")
 base=2000+np.sin(np.arange(500)/8)*2+np.arange(500)*0.01
 d=pd.DataFrame({"start_time":idx,"end_time":idx+pd.Timedelta(seconds=30),"bar_id":np.arange(500),"bid_open":base-.1,"bid_high":base+.5,"bid_low":base-.5,"bid_close":base,"ask_open":base+.1,"ask_high":base+.7,"ask_low":base-.3,"ask_close":base+.1,"tick_count":70})
 d["mid_open"]=(d.bid_open+d.ask_open)/2;d["mid_high"]=(d.bid_high+d.ask_high)/2;d["mid_low"]=(d.bid_low+d.ask_low)/2;d["mid_close"]=(d.bid_close+d.ask_close)/2
 f,s,a=build_signals(d)
 assert len(FAMILIES)==7 and a["families"]==7
 assert all(z["family"] in FAMILIES and z["signal_index"]<len(d)-1 for z in s)
 assert set(a["signals_by_family"])==set(FAMILIES)
 print("SELF_TEST_PASS",a["eligible_signals"])
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
 if a.self_test:self_test()
 else:
  if not a.source or not a.out:ap.error("--source and --out required")
  r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["eligible_signals"],"trades":r["trade_qa"]["trades"]},indent=2))

#!/usr/bin/env python3
"""Causal multi-scale swing and classical chart-pattern research for LiteFinance XAUUSD_l."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
import numpy as np
import pandas as pd

RULES={"M5":"5min","M15":"15min","M30":"30min","H1":"1h","H4":"4h","D1":"1D"}
DEV=("2016-01-01","2022-12-31 23:59:59.999999")
VAL=("2023-01-01","2024-12-31 23:59:59.999999")

def sha256(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1<<20),b""): h.update(b)
 return h.hexdigest()

def load_m1(root):
 paths=[p for p in sorted(Path(root).glob("M1_20??_??.csv")) if re.fullmatch(r"M1_(201[6-9]|202[0-4])_(0[1-9]|1[0-2])",p.stem)]
 if len(paths)!=108: raise RuntimeError(f"Expected 108 DEV/VAL files, got {len(paths)}")
 chunks=[]; manifest=[]
 for p in paths:
  z=pd.read_csv(p,usecols=["time","open","high","low","close"])
  d=pd.DataFrame({"timestamp":pd.to_datetime(pd.to_numeric(z.time,errors="coerce"),unit="s",utc=True,errors="coerce")})
  for c in ("open","high","low","close"): d[c]=pd.to_numeric(z[c],errors="coerce")
  d=d.dropna().sort_values("timestamp")
  d=d[(d.high>=d[["open","close","low"]].max(axis=1))&(d.low<=d[["open","close","high"]].min(axis=1))]
  chunks.append(d); manifest.append({"file":p.name,"rows":len(d),"sha256":sha256(p)})
 x=pd.concat(chunks,ignore_index=True).sort_values("timestamp")
 for t,g in x[x.timestamp.duplicated(keep=False)].groupby("timestamp"):
  if len(g[["open","high","low","close"]].drop_duplicates())>1: raise RuntimeError(f"Conflicting OHLC duplicate {t}")
 x=x.drop_duplicates("timestamp").reset_index(drop=True)
 if x.timestamp.max()>=pd.Timestamp("2025-01-01",tz="UTC"): raise RuntimeError("Lockbox contamination")
 return x,manifest

def timeframes(m1):
 out={"M1":m1.copy()}; z=m1.set_index("timestamp")
 for tf,rule in RULES.items():
  z["ts_for_check"]=z.index
  d=z.resample(rule,label="left",closed="left").agg(open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),n=("close","count"),first_ts=("ts_for_check","first"),last_ts=("ts_for_check","last"))
  if tf in ("M5","M15","M30","H1","H4"):
   expected={"M5":5,"M15":15,"M30":30,"H1":60,"H4":240}[tf]
   # Count alone is insufficient: require every minute in the UTC bucket,
   # including exact bucket boundaries, to prevent bars spanning data gaps.
   complete=(d.n==expected)&(d.first_ts==d.index)&(d.last_ts==d.index+pd.Timedelta(minutes=expected-1))
   d=d.loc[complete]
  else:
   # D1 remains session-coverage filtered; no missing minute is synthesized.
   d=d[d.n>=600]
  out[tf]=d.drop(columns=["n","first_ts","last_ts"]).dropna(subset=["open","high","low","close"]).reset_index()[["timestamp","open","high","low","close"]]
 return out

def atr(d):
 h,l,c=(d[x].to_numpy(float) for x in ("high","low","close")); pc=np.r_[np.nan,c[:-1]]
 tr=np.maximum(h-l,np.maximum(abs(h-pc),abs(l-pc)))
 return pd.Series(tr).rolling(14,min_periods=14).mean().to_numpy()

def swings(d,radius,prom):
 h,l=d.high.to_numpy(float),d.low.to_numpy(float); a=atr(d); raw=[]; pw=max(12,radius*5)
 for i in range(radius,len(d)-radius):
  hh=h[i-radius:i+radius+1]; ll=l[i-radius:i+radius+1]
  # Pivot becomes observable only at confirm=i+radius. Prominence uses no
  # observations after that confirmation bar (never i+pw).
  confirm=i+radius
  lo=max(0,confirm-pw); hi=confirm+1
  if not np.isfinite(a[confirm]) or a[confirm]<=0: continue
  # Plateau extrema are assigned to their first bar instead of being discarded.
  if h[i]==hh.max() and int(np.argmax(hh))==radius and h[i]-l[lo:hi].min()>=prom*a[confirm]: raw.append((i,"H",h[i],confirm))
  if l[i]==ll.min() and int(np.argmin(ll))==radius and h[lo:hi].max()-l[i]>=prom*a[confirm]: raw.append((i,"L",l[i],confirm))
 raw.sort(); out=[]
 for p in raw:
  if not out or out[-1][1]!=p[1]:
   out.append(p)
  # Immutable/causal policy: never replace an already confirmed pivot with a
  # later same-direction extreme. The later pivot is ignored for this sequence.
 return out

def detect(d,piv,tf,split,radius,prom):
 c,h,l=(d[x].to_numpy(float) for x in ("close","high","low")); a=atr(d); ts=d.timestamp; rows=[]; n=len(d)
 def add(name,side,p,neck,strength,quality):
  confirm=max(q[3] for q in p)
  if confirm>=n or not np.isfinite(a[confirm]) or a[confirm]<=0: return
  # Only a close after the confirmation bar can trigger breakout.
  # Confirmation bar is not eligible as a breakout trigger; require a later close.
  brk=next((j for j in range(confirm+1,min(n,confirm+81)) if (c[j]<neck if side=="SHORT" else c[j]>neck) if side!="NEUTRAL"),None) if side!="NEUTRAL" else None
  i=brk if brk is not None else confirm; s=1 if side=="LONG" else -1 if side=="SHORT" else 0
  # The event ATR must be measured on the event/breakout bar, not at pivot
  # confirmation: a breakout may occur up to 80 bars later. This is causal
  # because the event is emitted only after that breakout bar has closed.
  if not np.isfinite(a[i]) or a[i]<=0: return
  event_atr=float(a[i])
  row={"pattern":name,"direction":side,"timeframe":tf,"split":split,"pivot_indices":";".join(str(q[0]) for q in p),
   "pivot_prices":";".join(f"{q[2]:.5f}" for q in p),"confirmation_time":str(ts.iloc[confirm]),
   "first_pivot_time":str(ts.iloc[p[0][0]]),"last_pivot_time":str(ts.iloc[p[-1][0]]),
   "neckline":float(neck),"breakout_found":brk is not None,"breakout_time":str(ts.iloc[brk]) if brk is not None else "",
   "breakout_index":int(brk) if brk is not None else -1,"confirmation_index":confirm,
   "atr_index":int(i),"atr_time":str(ts.iloc[i]),"entry_close":float(c[i]),"atr":event_atr,"shape_strength_atr":float(strength),
   "quality_heuristic":float(quality),"radius":radius,"prominence_atr":prom}
  for horizon in (5,10,20,40):
   j=min(n-1,i+horizon); row[f"fwd_{horizon}_atr"]=float(s*(c[j]-c[i])/event_atr) if s else np.nan
   row[f"mfe_{horizon}_atr"]=float((np.max(h[i+1:j+1])-c[i])/event_atr) if s==1 and j>i else float((c[i]-np.min(l[i+1:j+1]))/event_atr) if s==-1 and j>i else np.nan
   row[f"mae_{horizon}_atr"]=float((np.min(l[i+1:j+1])-c[i])/event_atr) if s==1 and j>i else float((c[i]-np.max(h[i+1:j+1]))/event_atr) if s==-1 and j>i else np.nan
  rows.append(row)
 for k in range(3,len(piv)+1):
  p=piv[k-3:k]; typ="".join(q[1] for q in p); av=max(a[p[-1][0]],1e-9)
  if typ=="HLH":
   tol=.65*av; depth=min(p[0][2],p[2][2])-p[1][2]
   if abs(p[0][2]-p[2][2])<=tol and depth>=av: add("DOUBLE_TOP","SHORT",p,p[1][2],depth/av,1-abs(p[0][2]-p[2][2])/tol)
  if typ=="LHL":
   tol=.65*av; depth=p[1][2]-max(p[0][2],p[2][2])
   if abs(p[0][2]-p[2][2])<=tol and depth>=av: add("DOUBLE_BOTTOM","LONG",p,p[1][2],depth/av,1-abs(p[0][2]-p[2][2])/tol)
 for k in range(5,len(piv)+1):
  p=piv[k-5:k]; typ="".join(q[1] for q in p); av=max(a[p[2][0]],1e-9)
  if typ=="HLHLH":
   tol=.7*av; depth=min(p[0][2],p[2][2],p[4][2])-max(p[1][2],p[3][2])
   if max(p[0][2],p[2][2],p[4][2])-min(p[0][2],p[2][2],p[4][2])<=tol and depth>=av:
    add("TRIPLE_TOP","SHORT",p,(p[1][2]+p[3][2])/2,depth/av,1-(max(p[0][2],p[2][2],p[4][2])-min(p[0][2],p[2][2],p[4][2]))/tol)
   shoulder=abs(p[0][2]-p[4][2]); head=p[2][2]-max(p[0][2],p[4][2])
   if shoulder<=.85*av and head>=.8*av: add("HEAD_AND_SHOULDERS","SHORT",p,(p[1][2]+p[3][2])/2,head/av,1-shoulder/(.85*av))
  if typ=="LHLHL":
   tol=.7*av; depth=min(p[1][2],p[3][2])-max(p[0][2],p[2][2],p[4][2])
   if max(p[0][2],p[2][2],p[4][2])-min(p[0][2],p[2][2],p[4][2])<=tol and depth>=av:
    add("TRIPLE_BOTTOM","LONG",p,(p[1][2]+p[3][2])/2,depth/av,1-(max(p[0][2],p[2][2],p[4][2])-min(p[0][2],p[2][2],p[4][2]))/tol)
   shoulder=abs(p[0][2]-p[4][2]); head=min(p[0][2],p[4][2])-p[2][2]
   if shoulder<=.85*av and head>=.8*av: add("INVERSE_HEAD_AND_SHOULDERS","LONG",p,(p[1][2]+p[3][2])/2,head/av,1-shoulder/(.85*av))
 for k in range(4,len(piv)+1):
  p=piv[k-4:k]; typ="".join(q[1] for q in p); hs=[q for q in p if q[1]=="H"]; ls=[q for q in p if q[1]=="L"]; av=max(a[p[-1][0]],1e-9)
  if len(hs)!=2 or len(ls)!=2: continue
  dh=hs[1][2]-hs[0][2]; dl=ls[1][2]-ls[0][2]
  if dh<-.35*av and dl>.35*av: add("SYMMETRICAL_TRIANGLE","NEUTRAL",p,(hs[-1][2]+ls[-1][2])/2,abs(dh-dl)/av,.5)
  elif abs(dh)<=.45*av and dl>.6*av: add("ASCENDING_TRIANGLE","LONG",p,np.mean([q[2] for q in hs]),dl/av,.6)
  elif abs(dl)<=.45*av and dh<-.6*av: add("DESCENDING_TRIANGLE","SHORT",p,np.mean([q[2] for q in ls]),abs(dh)/av,.6)
  if typ=="HLHL":
   depth=min(p[0][2],p[2][2])-p[1][2]; handle=p[2][2]-p[3][2]
   if abs(p[0][2]-p[2][2])<=1.2*av and depth>=2*av and 0<handle<=.55*depth:
    add("CUP_AND_HANDLE","LONG",p,p[2][2],depth/av,.55)
 return rows

def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--m1-root",required=True); ap.add_argument("--out",required=True); a=ap.parse_args()
 out=Path(a.out); out.mkdir(parents=True,exist_ok=True); m1,manifest=load_m1(a.m1_root); tfs=timeframes(m1)
 rows=[]; coverage=[]; configs=[(2,.75),(3,1.0),(5,1.5),(8,2.0)]
 for tf,full in tfs.items():
  for split,(lo,hi) in (("DEV",DEV),("VAL",VAL)):
   d=full[(full.timestamp>=pd.Timestamp(lo,tz="UTC"))&(full.timestamp<=pd.Timestamp(hi,tz="UTC"))].reset_index(drop=True)
   if len(d)<100: continue
   for radius,prom in configs:
    p=swings(d,radius,prom); found=detect(d,p,tf,split,radius,prom); rows.extend(found)
    coverage.append({"timeframe":tf,"split":split,"radius":radius,"prominence_atr":prom,"bars":len(d),"confirmed_swings":len(p),"events":len(found)})
 ev=pd.DataFrame(rows); cov=pd.DataFrame(coverage); ev.to_csv(out/"classic_pattern_events.csv",index=False); cov.to_csv(out/"detection_coverage.csv",index=False)
 if len(ev):
  perf=ev.groupby(["pattern","direction","timeframe","split"]).agg(events=("pattern","size"),breakouts=("breakout_found","sum"),
   mean_fwd_5_atr=("fwd_5_atr","mean"),median_fwd_5_atr=("fwd_5_atr","median"),positive_5_fraction=("fwd_5_atr",lambda x:(x.dropna()>0).mean()),
   mean_fwd_20_atr=("fwd_20_atr","mean"),positive_20_fraction=("fwd_20_atr",lambda x:(x.dropna()>0).mean()),
   mean_mfe_20_atr=("mfe_20_atr","mean"),mean_mae_20_atr=("mae_20_atr","mean")).reset_index()
 else: perf=pd.DataFrame()
 perf.to_csv(out/"pattern_performance_by_split.csv",index=False)
 audit={"status":"COMPLETED","symbol":"LiteFinance XAUUSD_l","source_months":len(manifest),"M1_rows":len(m1),
  "first":str(m1.timestamp.min()),"last":str(m1.timestamp.max()),"timeframes":{k:len(v) for k,v in tfs.items()},
  "DEV":list(DEV),"VAL":list(VAL),"2025_plus_lockbox_excluded":True,"swing_configs":configs,
  "event_count":len(ev),"pattern_counts":ev.pattern.value_counts().to_dict() if len(ev) else {},
  "manifest":manifest,"limitations":["Single BID OHLC; no ASK, spread, slippage or commission.",
  "Pattern definitions are explicit heuristic geometry, not universal definitions.",
  "Pivots are usable only at their right-bar confirmation time; no signal is backdated to pivot time.",
  "DEV/VAL summaries are descriptive and uncorrected for multiple testing; no profitability claim.",
  "Intraday resampled bars require exact contiguous minute coverage and exact UTC bucket boundaries.",
  "A breakout must close strictly after the pivot confirmation bar.",
  "Flags, pennants, channels and full rounded-bottom/top models are reserved for a follow-on detector."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2,default=str),encoding="utf-8")
 (out/"README.md").write_text("LiteFinance classic swing-pattern research. DEV/VAL only; 2025+ lockbox excluded. See audit.json, detection_coverage.csv, classic_pattern_events.csv and pattern_performance_by_split.csv. Exploratory only; not a validated trading strategy.\n",encoding="utf-8")
 print(json.dumps({"status":"COMPLETED","M1_rows":len(m1),"events":len(ev),"pattern_counts":audit["pattern_counts"]},indent=2))

if __name__=="__main__": main()

#!/usr/bin/env python3
"""M20 classical chartist price-action formations, causal M5 signals / M1 execution."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import load_source,resample
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

FAMILIES=("m20_head_shoulders_reversal","m20_triangle_breakout","m20_flag_pennant_continuation","m20_rectangle_breakout")

def build_signals(m5:pd.DataFrame):
    required={"open","high","low","close"}
    if not required.issubset(m5.columns):raise ValueError("M20_OHLC_REQUIRED")
    d=m5.sort_index()
    if not d.index.is_monotonic_increasing or d.index.has_duplicates:raise ValueError("M20_BAD_INDEX")
    o,h,l,c=(d[k].to_numpy(float) for k in ("open","high","low","close"))
    n=len(d);atr=atr_series(d).to_numpy(float)
    highs,lows,_,_=confirmed_pivots(d,left=2,right=2)
    hi_by_confirm={};lo_by_confirm={}
    for confirm,pivot,value in highs:hi_by_confirm.setdefault(confirm,[]).append((pivot,value))
    for confirm,pivot,value in lows:lo_by_confirm.setdefault(confirm,[]).append((pivot,value))
    seen_hi=[x for k,v in hi_by_confirm.items() if k<55 for x in v];seen_lo=[x for k,v in lo_by_confirm.items() if k<55 for x in v]
    out={f:np.zeros(n,dtype=np.int8) for f in FAMILIES}
    audit={"m5_bars":n,"confirmed_high_pivots":len(highs),"confirmed_low_pivots":len(lows),"breakout_candidates":0,"signals_by_family":{}}
    prior_hi=pd.Series(h,index=d.index).rolling(20,min_periods=20).max().shift(1).to_numpy(float)
    prior_lo=pd.Series(l,index=d.index).rolling(20,min_periods=20).min().shift(1).to_numpy(float)
    for i in range(55,n):
        seen_hi.extend(hi_by_confirm.get(i,[]));seen_lo.extend(lo_by_confirm.get(i,[]))
        seen_hi=[x for x in seen_hi if i-x[0]<=70]
        seen_lo=[x for x in seen_lo if i-x[0]<=70]
        a=atr[i]
        if not np.isfinite(a) or a<=0:continue
        up=np.isfinite(prior_hi[i]) and c[i]>prior_hi[i]
        dn=np.isfinite(prior_lo[i]) and c[i]<prior_lo[i]
        if not (up or dn):continue
        audit["breakout_candidates"]+=1
        # 1) Head-and-shoulders / inverse H&S: three confirmed extrema and a
        # two-point neckline; signal only after right shoulder confirmation.
        if dn and len(seen_hi)>=3:
            hs=seen_hi[-3:]
            if hs[0][0]<hs[1][0]<hs[2][0] and hs[0][1]<hs[1][1] and hs[2][1]<hs[1][1]:
                shoulders=abs(hs[0][1]-hs[2][1])<=0.6*a
                neck=[x for x in seen_lo if hs[0][0]<x[0]<hs[1][0] or hs[1][0]<x[0]<hs[2][0]]
                if shoulders and len(neck)>=2:
                    n1,n2=neck[-2],neck[-1]
                    slope=(n2[1]-n1[1])/max(n2[0]-n1[0],1)
                    neckline=n2[1]+slope*(i-n2[0])
                    prev_neck=n2[1]+slope*(i-1-n2[0])
                    if c[i]<neckline and c[i-1]>=prev_neck:out[FAMILIES[0]][i]=-1
        if up and len(seen_lo)>=3:
            hs=seen_lo[-3:]
            if hs[0][0]<hs[1][0]<hs[2][0] and hs[0][1]>hs[1][1] and hs[2][1]>hs[1][1]:
                shoulders=abs(hs[0][1]-hs[2][1])<=0.6*a
                neck=[x for x in seen_hi if hs[0][0]<x[0]<hs[1][0] or hs[1][0]<x[0]<hs[2][0]]
                if shoulders and len(neck)>=2:
                    n1,n2=neck[-2],neck[-1]
                    slope=(n2[1]-n1[1])/max(n2[0]-n1[0],1)
                    neckline=n2[1]+slope*(i-n2[0])
                    prev_neck=n2[1]+slope*(i-1-n2[0])
                    if c[i]>neckline and c[i-1]<=prev_neck:out[FAMILIES[0]][i]=1
        # 2) Triangles: converging prior 20-bar highs/lows; classify symmetric,
        # ascending and descending structures; breakout is close-confirmed.
        start=i-20;xx=np.arange(20,dtype=float);xc=xx-xx.mean();den=float(xc@xc)
        uh=h[start:i];ll=l[start:i]
        us=float(xc@(uh-uh.mean())/den)/a
        ls=float(xc@(ll-ll.mean())/den)/a
        width0=float((uh[0]-ll[0])/a);width1=float((uh[-1]-ll[-1])/a)
        compressed=width1<0.75*width0 and width1>0.15
        sym=(us< -0.015 and ls>0.015)
        asc=(abs(us)<=0.012 and ls>0.02)
        desc=(abs(ls)<=0.012 and us< -0.02)
        if compressed and (sym or asc) and up:out[FAMILIES[1]][i]=1
        if compressed and (sym or desc) and dn:out[FAMILIES[1]][i]=-1
        # 3) Flag / pennant continuation: impulse then countertrend, narrowing
        # 8-bar pause; breakout resumes impulse direction.
        impulse_start=i-20;impulse_end=i-8
        impulse=float(c[impulse_end-1]-c[impulse_start])
        pause_h=h[i-8:i];pause_l=l[i-8:i]
        pause_width=float(np.max(pause_h)-np.min(pause_l))
        impulse_abs=abs(impulse)
        if impulse_abs>=1.5*a and pause_width<=1.8*a:
            pxx=np.arange(8,dtype=float);pc=pxx-pxx.mean();pden=float(pc@pc)
            psu=float(pc@(pause_h-pause_h.mean())/pden)/a
            psl=float(pc@(pause_l-pause_l.mean())/pden)/a
            if impulse>0 and c[i]>np.max(pause_h) and (psu<0 or psl<0):
                out[FAMILIES[2]][i]=1
            if impulse<0 and c[i]<np.min(pause_l) and (psu>0 or psl>0):
                out[FAMILIES[2]][i]=-1
        # 4) Rectangle: at least two touches at each horizontal boundary,
        # tight range; enter only on a close beyond the prior range.
        top=float(np.max(uh));bottom=float(np.min(ll));tol=0.20*a
        top_touches=int(np.sum(np.abs(uh-top)<=tol))
        bottom_touches=int(np.sum(np.abs(ll-bottom)<=tol))
        if top_touches>=2 and bottom_touches>=2 and (top-bottom)<=3.5*a:
            if up:out[FAMILIES[3]][i]=1
            if dn:out[FAMILIES[3]][i]=-1
    signals={}
    for family,values in out.items():signals[family]=pd.Series(values,index=d.index,dtype="int8")
    audit["signals_by_family"]={k:int(np.count_nonzero(v)) for k,v in out.items()}
    audit["total_signals"]=sum(audit["signals_by_family"].values())
    return signals,audit

def build_execution_signals(m5):
    atr=atr_series(m5);_,_,last_hi,last_lo=confirmed_pivots(m5)
    families,audit=build_signals(m5);out=[]
    av=atr.to_numpy(float);idx=m5.index
    for family,series in families.items():
        for i in np.flatnonzero(series.to_numpy(dtype=np.int8)):
            direction=int(series.iloc[i]);a=float(av[i]) if np.isfinite(av[i]) else np.nan
            stop=last_lo[i] if direction==1 else last_hi[i]
            if not np.isfinite(a) or a<=0 or not np.isfinite(stop):continue
            out.append({"family":family,"tag":family,"direction":direction,"signal_time":idx[i],
              "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":a,"structural_stop":float(stop),
              "h1_regime":9,"m15_structure":0})
    out.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
    audit["eligible_signals_with_confirmed_swing"]=len(out)
    return out,audit

def run(source:Path,out:Path):
    out.mkdir(parents=True,exist_ok=True);m1,src=load_source(source);m5=resample(m1,"5min")
    signals,sa=build_execution_signals(m5);trades=[];equity=[];metrics=[]
    for family in FAMILIES:
        fs=[x for x in signals if x["family"]==family]
        for target in TARGETS_R:
            for split in SPLITS:
                t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
    td=pd.DataFrame(trades);qa=validate_trades(td)
    if qa["violations"]:raise RuntimeError("M20_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    td.to_csv(out/"trades.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False);pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_M20_CLASSICAL_CHART_PATTERNS","method":"Classical Western chart-pattern price action",
      "source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
      "source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":sa,"trade_qa":qa,
      "signal_timeframe":"M5","execution_timeframe":"M1","families":list(FAMILIES),"targets_R":list(TARGETS_R),"splits":SPLITS,
      "risk_per_trade":0.005,"lockbox_2025_plus_used":False,"costs_included":False,"ask_available":False,
      "limitations":["H&S, triangle, flag/pennant and rectangle formations are frozen mechanical OHLC proxies; discretionary chart interpretation is not reproduced.",
       "M5 signal close and next-observed M1 execution; confirmed M5 swing stop, BID-only zero-spread proxy.",
       "No Ask verification, calibrated spread/commission/slippage/swap/latency or scheduled-news exclusions.",
       "No family-wise correction in this method-specific run; global correction and untouched lockbox validation remain mandatory."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# M20 Classical Chart Patterns\n\nFour independent families: head-and-shoulders/inverse, triangles, flags/pennants, and rectangles. Mechanical OHLC proxies only; see audit.json.\n",encoding="utf-8")
    return audit

def self_test():
    idx=pd.date_range("2024-01-01",periods=160,freq="5min",tz="UTC")
    base=2000+0.03*np.arange(160)+0.4*np.sin(np.arange(160)/4)
    d=pd.DataFrame({"open":base-.05,"high":base+.25,"low":base-.25,"close":base},index=idx)
    s,a=build_signals(d)
    assert len(s)==4 and all(set(x.unique()).issubset({-1,0,1}) for x in s.values())
    future=d.copy();future.loc[idx[120]:,["open","high","low","close"]]=future.loc[idx[120]:,["open","high","low","close"]]+100
    sf,_=build_signals(future)
    for k in s:pd.testing.assert_series_equal(s[k].iloc[:120],sf[k].iloc[:120],check_names=False)
    bad=d.copy();bad.index=pd.DatetimeIndex(list(idx[:20])+list(idx[19:]))
    try:build_signals(bad)
    except ValueError:pass
    else:raise AssertionError("duplicate timestamps accepted")
    print("SELF_TEST_PASS")
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["total_signals"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

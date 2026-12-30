#!/usr/bin/env python3
"""M24 confirmed-pivot trendline bounce and break/retest price-action study."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import load_source,resample
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

FAMILIES=("m24_trendline_bounce","m24_trendline_break_retest")

def fit_line(points):
    x=np.asarray([p[0] for p in points],dtype=float);y=np.asarray([p[1] for p in points],dtype=float)
    xm=x.mean();ym=y.mean();den=float(np.sum((x-xm)**2))
    if den<=0:return None
    slope=float(np.sum((x-xm)*(y-ym))/den)
    return slope,float(ym-slope*xm)

def build_signals(m5):
    if not {"open","high","low","close"}.issubset(m5.columns):raise ValueError("M24_OHLC_REQUIRED")
    d=m5.sort_index()
    if not d.index.is_monotonic_increasing or d.index.has_duplicates:raise ValueError("M24_BAD_INDEX")
    atr=atr_series(d);highs,lows,_,_=confirmed_pivots(d,left=2,right=2)
    hi_by={};lo_by={}
    for conf,piv,val in highs:hi_by.setdefault(conf,[]).append((piv,val))
    for conf,piv,val in lows:lo_by.setdefault(conf,[]).append((piv,val))
    seen_h=[];seen_l=[];signals=[]
    o,h,l,c=(d[k].to_numpy(float) for k in ("open","high","low","close"))
    av=atr.to_numpy(float);idx=d.index
    active_support_break=None;active_resistance_break=None
    counts={k:0 for k in FAMILIES}
    for i in range(60,len(d)):
        seen_h.extend(hi_by.get(i,[]));seen_l.extend(lo_by.get(i,[]))
        seen_h=[p for p in seen_h if i-p[0]<=100];seen_l=[p for p in seen_l if i-p[0]<=100]
        a=av[i]
        if not np.isfinite(a) or a<=0:continue
        sup=fit_line(seen_l[-3:]) if len(seen_l)>=3 else None
        res=fit_line(seen_h[-3:]) if len(seen_h)>=3 else None
        # Three confirmed rising lows create an uptrend support line.
        if sup is not None:
            ss,si=sup;line=ss*i+si;prev_line=ss*(i-1)+si
            residuals=[abs(y-(ss*x+si)) for x,y in seen_l[-3:]]
            valid=ss/a>=0.01 and ss/a<=0.25 and max(residuals)<=0.35*a
            if valid:
                if l[i]<=line+0.25*a and c[i]>line and c[i]>o[i] and c[i-1]>=prev_line-0.2*a:
                    signals.append({"family":FAMILIES[0],"tag":FAMILIES[0],"direction":1,"signal_time":idx[i],
                      "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":float(a),"structural_stop":float(seen_l[-1][1]),
                      "h1_regime":9,"m15_structure":0});counts[FAMILIES[0]]+=1
                if c[i]<line-0.1*a and c[i-1]>=prev_line-0.1*a:
                    active_support_break=(ss,si,i)
        # Three confirmed falling highs create a downtrend resistance line.
        if res is not None:
            rs,ri=res;line=rs*i+ri;prev_line=rs*(i-1)+ri
            residuals=[abs(y-(rs*x+ri)) for x,y in seen_h[-3:]]
            valid=rs/a<=-0.01 and rs/a>=-0.25 and max(residuals)<=0.35*a
            if valid:
                if h[i]>=line-0.25*a and c[i]<line and c[i]<o[i] and c[i-1]<=prev_line+0.2*a:
                    signals.append({"family":FAMILIES[0],"tag":FAMILIES[0],"direction":-1,"signal_time":idx[i],
                      "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":float(a),"structural_stop":float(seen_h[-1][1]),
                      "h1_regime":9,"m15_structure":0});counts[FAMILIES[0]]+=1
                if c[i]>line+0.1*a and c[i-1]<=prev_line+0.1*a:
                    active_resistance_break=(rs,ri,i)
        # Freeze a broken line; enter only after a retest/rejection within 10 bars.
        if active_support_break is not None:
            ss,si,bi=active_support_break;line=ss*i+si
            if i-bi>10:active_support_break=None
            elif i>bi and h[i]>=line-0.25*a and c[i]<line-0.1*a and c[i]<o[i]:
                stop=float(h[i])
                signals.append({"family":FAMILIES[1],"tag":FAMILIES[1],"direction":-1,"signal_time":idx[i],
                  "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":float(a),"structural_stop":stop,
                  "h1_regime":9,"m15_structure":0});counts[FAMILIES[1]]+=1;active_support_break=None
        if active_resistance_break is not None:
            rs,ri,bi=active_resistance_break;line=rs*i+ri
            if i-bi>10:active_resistance_break=None
            elif i>bi and l[i]<=line+0.25*a and c[i]>line+0.1*a and c[i]>o[i]:
                stop=float(l[i])
                signals.append({"family":FAMILIES[1],"tag":FAMILIES[1],"direction":1,"signal_time":idx[i],
                  "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":float(a),"structural_stop":stop,
                  "h1_regime":9,"m15_structure":0});counts[FAMILIES[1]]+=1;active_resistance_break=None
    signals.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
    return signals,{"m5_bars":len(d),"confirmed_high_pivots":len(highs),"confirmed_low_pivots":len(lows),
                    "signals_by_family":counts,"total_signals":len(signals)}

def run(source,out):
    out.mkdir(parents=True,exist_ok=True);m1,src=load_source(source);m5=resample(m1,"5min")
    signals,sa=build_signals(m5);trades=[];equity=[];metrics=[]
    for family in FAMILIES:
        fs=[x for x in signals if x["family"]==family]
        for target in TARGETS_R:
            for split in SPLITS:
                t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
    td=pd.DataFrame(trades);qa=validate_trades(td)
    if qa["violations"]:raise RuntimeError("M24_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    td.to_csv(out/"trades.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False);pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_M24_TRENDLINES","method":"Confirmed-pivot trendline bounce and break/retest",
      "source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
      "source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":sa,"trade_qa":qa,
      "signal_timeframe":"M5","execution_timeframe":"M1","families":list(FAMILIES),"targets_R":list(TARGETS_R),"splits":SPLITS,
      "risk_per_trade":0.005,"lockbox_2025_plus_used":False,"costs_included":False,"ask_available":False,
      "limitations":["Trendlines are fit to three confirmed swing pivots; subjective line drawing and channel discretion are not reproduced.",
       "Bounce and break/retest thresholds are fixed ATR-normalized OHLC proxies.",
       "BID-only zero-spread proxy; no Ask verification, calibrated costs or scheduled-news exclusions.",
       "Trendline signals overlap with M07 support/resistance and M20 chart patterns; global multiple-testing correction is mandatory."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# M24 Trendline Price Action\n\nTwo separate families: trendline bounce and break/retest. Three-pivot causal lines; see audit.json.\n",encoding="utf-8")
    return audit

def self_test():
    idx=pd.date_range("2024-01-01",periods=240,freq="5min",tz="UTC");x=np.arange(240);base=2000+0.02*x+2*np.sin(x/10)
    d=pd.DataFrame({"open":base-.2,"high":base+.6,"low":base-.6,"close":base},index=idx)
    s,a=build_signals(d);assert set(x["family"] for x in s).issubset(set(FAMILIES))
    changed=d.copy();changed.loc[idx[180]:,["open","high","low","close"]]+=100
    ss,_=build_signals(changed)
    assert [x for x in s if x["signal_time"]<idx[180]]==[x for x in ss if x["signal_time"]<idx[180]]
    print("SELF_TEST_PASS",a)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["total_signals"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

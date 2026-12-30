#!/usr/bin/env python3
"""M22 Dow-Theory-inspired swing trend / secondary reaction / reversal proxies."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import load_source
from scripts.path_a.run_m14_m16_price_action import resample_exact,validate_h1_trades
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize

FAMILIES=("m22_primary_swing_continuation","m22_secondary_reaction_entry","m22_confirmed_swing_reversal")

def build_signals(h1):
    if not {"open","high","low","close"}.issubset(h1.columns):raise ValueError("M22_OHLC_REQUIRED")
    d=h1.sort_index()
    if not d.index.is_monotonic_increasing or d.index.has_duplicates:raise ValueError("M22_BAD_INDEX")
    atr=atr_series(d);highs,lows,_,_=confirmed_pivots(d,left=2,right=2)
    hi_by={};lo_by={}
    for conf,piv,val in highs:hi_by.setdefault(conf,[]).append((piv,val))
    for conf,piv,val in lows:lo_by.setdefault(conf,[]).append((piv,val))
    seen_h=[];seen_l=[];signals=[]
    o,h,l,c=(d[k].to_numpy(float) for k in ("open","high","low","close"))
    av=atr.to_numpy(float);idx=d.index
    counts={k:0 for k in FAMILIES}
    for i in range(10,len(d)):
        seen_h.extend(hi_by.get(i,[]));seen_l.extend(lo_by.get(i,[]))
        seen_h=[x for x in seen_h if i-x[0]<=180]
        seen_l=[x for x in seen_l if i-x[0]<=180]
        if len(seen_h)<2 or len(seen_l)<2 or not np.isfinite(av[i]) or av[i]<=0:continue
        h1,h2=seen_h[-2:];l1,l2=seen_l[-2:]
        bull=(h2[1]>h1[1]) and (l2[1]>l1[1]) and (l2[0]>h2[0]>l1[0])
        bear=(h2[1]<h1[1]) and (l2[1]<l1[1]) and (h2[0]>l2[0]>h1[0])
        bull_cross=c[i]>h2[1] and c[i-1]<=h2[1]
        bear_cross=c[i]<l2[1] and c[i-1]>=l2[1]
        # Primary swing trend continuation: HH+HL or LL+LH and confirmed close break.
        if bull and bull_cross:
            signals.append({"family":FAMILIES[0],"tag":FAMILIES[0],"direction":1,"signal_time":idx[i],
             "signal_close_time":idx[i]+pd.Timedelta(hours=1),"atr":float(av[i]),"structural_stop":float(l2[1]),
             "h1_regime":1,"m15_structure":1});counts[FAMILIES[0]]+=1
        if bear and bear_cross:
            signals.append({"family":FAMILIES[0],"tag":FAMILIES[0],"direction":-1,"signal_time":idx[i],
             "signal_close_time":idx[i]+pd.Timedelta(hours=1),"atr":float(av[i]),"structural_stop":float(h2[1]),
             "h1_regime":-1,"m15_structure":-1});counts[FAMILIES[0]]+=1
        # Secondary reaction: retracement between 1/3 and 2/3 of the prior swing,
        # followed by a close through the immediately preceding bar after the reaction pivot is confirmed.
        if bull and h2[1]>l1[1]:
            retr=(h2[1]-l2[1])/max(h2[1]-l1[1],1e-12)
            if 1/3<=retr<=2/3 and c[i]>h[i-1] and c[i]>o[i]:
                signals.append({"family":FAMILIES[1],"tag":FAMILIES[1],"direction":1,"signal_time":idx[i],
                 "signal_close_time":idx[i]+pd.Timedelta(hours=1),"atr":float(av[i]),"structural_stop":float(l2[1]),
                 "h1_regime":1,"m15_structure":1});counts[FAMILIES[1]]+=1
        if bear and l2[1]<h1[1]:
            retr=(h2[1]-l2[1])/max(h1[1]-l2[1],1e-12)
            if 1/3<=retr<=2/3 and c[i]<l[i-1] and c[i]<o[i]:
                signals.append({"family":FAMILIES[1],"tag":FAMILIES[1],"direction":-1,"signal_time":idx[i],
                 "signal_close_time":idx[i]+pd.Timedelta(hours=1),"atr":float(av[i]),"structural_stop":float(h2[1]),
                 "h1_regime":-1,"m15_structure":-1});counts[FAMILIES[1]]+=1
        # Confirmed reversal: opposite swing sequence followed by close beyond last reaction extreme.
        if len(seen_h)>=3 and len(seen_l)>=3:
            h0,hp,hc=seen_h[-3:];l0,lp,lc=seen_l[-3:]
            prior_bull=(hp[1]>h0[1]) and (lp[1]>l0[1])
            prior_bear=(hp[1]<h0[1]) and (lp[1]<l0[1])
            lower_high_lower_low=(hc[1]<hp[1]) and (lc[1]<lp[1]) and (hc[0]>lc[0])
            higher_high_higher_low=(hc[1]>hp[1]) and (lc[1]>lp[1]) and (lc[0]>hc[0])
            if prior_bull and lower_high_lower_low and c[i]<lc[1] and c[i-1]>=lc[1]:
                signals.append({"family":FAMILIES[2],"tag":FAMILIES[2],"direction":-1,"signal_time":idx[i],
                 "signal_close_time":idx[i]+pd.Timedelta(hours=1),"atr":float(av[i]),"structural_stop":float(hc[1]),
                 "h1_regime":-1,"m15_structure":-1});counts[FAMILIES[2]]+=1
            if prior_bear and higher_high_higher_low and c[i]>hc[1] and c[i-1]<=hc[1]:
                signals.append({"family":FAMILIES[2],"tag":FAMILIES[2],"direction":1,"signal_time":idx[i],
                 "signal_close_time":idx[i]+pd.Timedelta(hours=1),"atr":float(av[i]),"structural_stop":float(lc[1]),
                 "h1_regime":1,"m15_structure":1});counts[FAMILIES[2]]+=1
    signals.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
    return signals,{"h1_bars":len(d),"confirmed_high_pivots":len(highs),"confirmed_low_pivots":len(lows),
                    "signals_by_family":counts,"total_signals":len(signals)}

def run(source,out):
    out.mkdir(parents=True,exist_ok=True);m1,src=load_source(source);h1=resample_exact(m1,60)
    signals,sa=build_signals(h1);trades=[];equity=[];metrics=[]
    for family in FAMILIES:
        fs=[x for x in signals if x["family"]==family]
        for target in TARGETS_R:
            for split in SPLITS:
                t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
    td=pd.DataFrame(trades)
    if not td.empty:
        td["atr_h1"]=td["atr_m5"]
        td["signal_close_time_utc"]=(pd.to_datetime(td["signal_time_utc"],utc=True)+pd.Timedelta(hours=1)).astype(str)
    qa=validate_h1_trades(td)
    if qa["violations"]:raise RuntimeError("M22_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    td.to_csv(out/"trades.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False);pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_M22_DOW_THEORY","method":"Dow Theory single-instrument swing-structure adaptation",
      "source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
      "source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":sa,"trade_qa":qa,
      "signal_timeframe":"H1","execution_timeframe":"M1","families":list(FAMILIES),"targets_R":list(TARGETS_R),"splits":SPLITS,
      "risk_per_trade":0.005,"lockbox_2025_plus_used":False,"costs_included":False,"ask_available":False,
      "limitations":["Single-instrument Dow-inspired adaptation: cannot apply classical confirmation between Industrials and Transports or other market averages.",
       "Primary/secondary/minor time scales are operationalized with confirmed H1 swing pivots; not a full historical Dow/Hamilton/Rhea reproduction.",
       "BID-only zero-spread proxy; no Ask verification, calibrated costs, volume confirmation, scheduled-news exclusions or lockbox.",
       "The three families overlap with existing swing-structure, trend-pullback and reversal hypotheses; global multiple-testing correction is mandatory."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# M22 Dow Theory Price Action\n\nThree separate H1 swing-structure hypotheses: primary trend continuation, secondary reaction entry, and confirmed swing reversal. Single-instrument adaptation only; see audit.json.\n",encoding="utf-8")
    return audit

def self_test():
    idx=pd.date_range("2024-01-01",periods=240,freq="h",tz="UTC");x=np.arange(240);base=2000+0.02*x+2*np.sin(x/9)
    d=pd.DataFrame({"open":base-.2,"high":base+.6,"low":base-.6,"close":base},index=idx)
    s,a=build_signals(d);assert set(x["family"] for x in s).issubset(set(FAMILIES))
    changed=d.copy();changed.loc[idx[180]:,["open","high","low","close"]]+=100
    ss,_=build_signals(changed)
    prefix=[x for x in s if x["signal_time"]<idx[180]]
    prefix2=[x for x in ss if x["signal_time"]<idx[180]]
    assert prefix==prefix2
    print("SELF_TEST_PASS",a)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out);print(json.dumps({"status":r["status"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

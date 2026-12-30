#!/usr/bin/env python3
"""M21 Japanese candlestick price-action families (Nison-style OHLC rules)."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import load_source,resample
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

FAMILIES=("m21_hammer_reversal","m21_shooting_star_reversal","m21_morning_star","m21_evening_star","m21_bullish_harami","m21_bearish_harami","m21_piercing_line","m21_dark_cloud_cover")

def build_signals(d):
    if not {"open","high","low","close"}.issubset(d.columns):raise ValueError("M21_OHLC_REQUIRED")
    d=d.sort_index()
    if not d.index.is_monotonic_increasing or d.index.has_duplicates:raise ValueError("M21_BAD_INDEX")
    o,h,l,c=(d[k] for k in ("open","high","low","close"))
    atr=atr_series(d);rng=(h-l).replace(0,np.nan);body=(c-o).abs()
    upper=h-pd.concat([o,c],axis=1).max(axis=1);lower=pd.concat([o,c],axis=1).min(axis=1)-l
    close_pos=(c-l)/rng
    prior_low=l.rolling(20,min_periods=20).min().shift(1)
    prior_high=h.rolling(20,min_periods=20).max().shift(1)
    support=l<=prior_low+0.35*atr
    resistance=h>=prior_high-0.35*atr
    downtrend=c.shift(1)<c.shift(5);uptrend=c.shift(1)>c.shift(5)
    # Single-candle reversal bars, requiring location and preceding trend.
    hammer=support&downtrend&(lower>=2*body)&(upper<=0.5*body)&(close_pos>=0.65)&(body<=0.35*rng)
    shooting=resistance&uptrend&(upper>=2*body)&(lower<=0.5*body)&(close_pos<=0.35)&(body<=0.35*rng)
    # Three-candle star: large trend candle, small real body, decisive opposite candle.
    b0=body.shift(2);mid_body=body.shift(1);mid_rng=(h.shift(1)-l.shift(1)).replace(0,np.nan)
    mid0=(o.shift(2)+c.shift(2))/2
    morning=(support&(c.shift(2)<o.shift(2))&(b0>=0.6*atr.shift(2))&
      (mid_body<=0.35*mid_rng)&(c>o)&(body>=0.5*atr)&(c>mid0))
    evening=(resistance&(c.shift(2)>o.shift(2))&(b0>=0.6*atr.shift(2))&
      (mid_body<=0.35*mid_rng)&(c<o)&(body>=0.5*atr)&(c<mid0))
    # Harami: current real body contained in prior real body, with location.
    prev_top=pd.concat([o.shift(1),c.shift(1)],axis=1).max(axis=1)
    prev_bot=pd.concat([o.shift(1),c.shift(1)],axis=1).min(axis=1)
    contained=(pd.concat([o,c],axis=1).max(axis=1)<=prev_top)&(pd.concat([o,c],axis=1).min(axis=1)>=prev_bot)
    bullish_harami=support&(c.shift(1)<o.shift(1))&(body.shift(1)>=0.6*atr.shift(1))&contained&(c>o)&(body<=0.5*body.shift(1))
    bearish_harami=resistance&(c.shift(1)>o.shift(1))&(body.shift(1)>=0.6*atr.shift(1))&contained&(c<o)&(body<=0.5*body.shift(1))
    # Piercing / dark-cloud: second body retraces beyond midpoint but not full prior body.
    midpoint=(o.shift(1)+c.shift(1))/2
    piercing=support&(c.shift(1)<o.shift(1))&(body.shift(1)>=0.6*atr.shift(1))&(o<c.shift(1))&(c>midpoint)&(c<o.shift(1))&(c>o)
    dark_cloud=resistance&(c.shift(1)>o.shift(1))&(body.shift(1)>=0.6*atr.shift(1))&(o>c.shift(1))&(c<midpoint)&(c>o.shift(1))&(c<o)
    raw={
      FAMILIES[0]:hammer,FAMILIES[1]:shooting,FAMILIES[2]:morning,FAMILIES[3]:evening,
      FAMILIES[4]:bullish_harami,FAMILIES[5]:bearish_harami,FAMILIES[6]:piercing,FAMILIES[7]:dark_cloud}
    out={k:pd.Series(np.where(v.fillna(False),1 if k in (FAMILIES[0],FAMILIES[2],FAMILIES[4],FAMILIES[6]) else -1,0),index=d.index,dtype="int8") for k,v in raw.items()}
    return out

def build_execution_signals(m5):
    atr=atr_series(m5);_,_,last_hi,last_lo=confirmed_pivots(m5);families=build_signals(m5);out=[]
    av=atr.to_numpy(float);idx=m5.index
    for family,series in families.items():
        direction=1 if family in (FAMILIES[0],FAMILIES[2],FAMILIES[4],FAMILIES[6]) else -1
        for i in np.flatnonzero(series.to_numpy(dtype=np.int8)):
            a=float(av[i]) if np.isfinite(av[i]) else np.nan;stop=last_lo[i] if direction==1 else last_hi[i]
            if not np.isfinite(a) or a<=0 or not np.isfinite(stop):continue
            out.append({"family":family,"tag":family,"direction":direction,"signal_time":idx[i],
              "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":a,"structural_stop":float(stop),
              "h1_regime":9,"m15_structure":0})
    out.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
    return out,{"families":len(families),"signals_by_family":{k:int(v.ne(0).sum()) for k,v in families.items()},"eligible_signals_with_confirmed_swing":len(out)}

def run(source,out):
    out.mkdir(parents=True,exist_ok=True);m1,src=load_source(source);m5=resample(m1,"5min")
    sigs,sa=build_execution_signals(m5);trades=[];equity=[];metrics=[]
    for family in FAMILIES:
        fs=[x for x in sigs if x["family"]==family]
        for target in TARGETS_R:
            for split in SPLITS:
                t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
    td=pd.DataFrame(trades);qa=validate_trades(td)
    if qa["violations"]:raise RuntimeError("M21_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    td.to_csv(out/"trades.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False);pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_M21_JAPANESE_CANDLESTICKS","method":"Japanese candlestick price action","source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5","source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":sa,"trade_qa":qa,"signal_timeframe":"M5","execution_timeframe":"M1","families":list(FAMILIES),"targets_R":list(TARGETS_R),"splits":SPLITS,"risk_per_trade":0.005,"lockbox_2025_plus_used":False,"costs_included":False,"ask_available":False,"limitations":["Nison-style hammer, shooting star, morning/evening star, harami, piercing and dark-cloud rules are frozen OHLC proxies, not subjective candlestick interpretation.","Patterns require support/resistance location and preceding trend; parameter thresholds are preregistered.","BID-only zero-spread proxy; no Ask verification, calibrated costs or scheduled-news exclusions.","Family-wise multiple-testing correction and untouched lockbox validation remain mandatory."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# M21 Japanese Candlestick Price Action\n\nEight independent Nison-style candlestick reversal families. Mechanical OHLC rules only; see audit.json.\n",encoding="utf-8")
    return audit

def self_test():
    idx=pd.date_range("2024-01-01",periods=160,freq="5min",tz="UTC");x=np.arange(160)
    base=2000+0.02*x+0.2*np.sin(x/5)
    d=pd.DataFrame({"open":base-.05,"high":base+.3,"low":base-.3,"close":base},index=idx)
    s=build_signals(d);assert len(s)==8
    for k,v in s.items():assert set(v.unique()).issubset({-1,0,1}),k
    changed=d.copy();changed.loc[idx[120]:,["open","high","low","close"]]+=100
    z=build_signals(changed)
    for k in s:pd.testing.assert_series_equal(s[k].iloc[:120],z[k].iloc[:120],check_names=False)
    print("SELF_TEST_PASS")
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out);print(json.dumps({"status":r["status"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

# Workflow-triggered M21 source audit.

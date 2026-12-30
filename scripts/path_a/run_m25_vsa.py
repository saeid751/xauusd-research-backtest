#!/usr/bin/env python3
"""M25 Tom Williams-style VSA OHLC + broker tick-activity proxy."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_m10_tick_volume_pa import load_source_with_tick_volume,resample_m5
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

FAMILIES=("m25_no_demand","m25_no_supply","m25_stopping_volume","m25_buying_climax","m25_upthrust","m25_spring")

def build_signals(m5):
    req={"open","high","low","close","tick_volume"}
    if not req.issubset(m5.columns):raise ValueError("M25_TICK_VOLUME_REQUIRED")
    d=m5.sort_index()
    if not d.index.is_monotonic_increasing or d.index.has_duplicates:raise ValueError("M25_BAD_INDEX")
    o,h,l,c,tv=(d[k] for k in ("open","high","low","close","tick_volume"))
    atr=atr_series(d);spread=(h-l).replace(0,np.nan);body=(c-o).abs()
    close_pos=(c-l)/spread
    baseline=tv.shift(1).rolling(20,min_periods=20).median().replace(0,np.nan)
    rel=tv/baseline
    prior_hi=h.rolling(20,min_periods=20).max().shift(1)
    prior_lo=l.rolling(20,min_periods=20).min().shift(1)
    uptrend=c.shift(1)>c.shift(5);downtrend=c.shift(1)<c.shift(5)
    # The setup bar is closed at i-1; entry signal is only confirmed by bar i.
    no_demand=(c.shift(1)>o.shift(1))&(spread.shift(1)<=0.8*atr.shift(1))&(rel.shift(1)<=0.70)&(close_pos.shift(1)<=0.70)&uptrend.shift(1)
    no_supply=(c.shift(1)<o.shift(1))&(spread.shift(1)<=0.8*atr.shift(1))&(rel.shift(1)<=0.70)&(close_pos.shift(1)>=0.30)&downtrend.shift(1)
    stopping=(c.shift(1)<o.shift(1))&(spread.shift(1)>=1.2*atr.shift(1))&(rel.shift(1)>=1.8)&(close_pos.shift(1)>=0.60)&(l.shift(1)<=prior_lo.shift(1)+0.25*atr.shift(1))
    climax=(c.shift(1)>o.shift(1))&(spread.shift(1)>=1.2*atr.shift(1))&(rel.shift(1)>=1.8)&(close_pos.shift(1)<=0.40)&(h.shift(1)>=prior_hi.shift(1)-0.25*atr.shift(1))
    upthrust=(h.shift(1)>prior_hi.shift(1))&(c.shift(1)<prior_hi.shift(1))&(rel.shift(1)>=1.5)&(close_pos.shift(1)<=0.35)
    spring=(l.shift(1)<prior_lo.shift(1))&(c.shift(1)>prior_lo.shift(1))&(rel.shift(1)>=1.5)&(close_pos.shift(1)>=0.65)
    raw={
      FAMILIES[0]:no_demand&(c<l.shift(1))&(c<o),
      FAMILIES[1]:no_supply&(c>h.shift(1))&(c>o),
      FAMILIES[2]:stopping&(c>h.shift(1))&(c>o),
      FAMILIES[3]:climax&(c<l.shift(1))&(c<o),
      FAMILIES[4]:upthrust&(c<l.shift(1))&(c<o),
      FAMILIES[5]:spring&(c>h.shift(1))&(c>o)
    }
    out={k:pd.Series(np.where(v.fillna(False),1 if k in (FAMILIES[1],FAMILIES[2],FAMILIES[5]) else -1,0),index=d.index,dtype="int8") for k,v in raw.items()}
    return out,{"m5_bars":len(d),"tick_volume_positive":int((tv>0).sum()),"families":len(out),"signals_by_family":{k:int(v.ne(0).sum()) for k,v in out.items()},"total_signals":sum(int(v.ne(0).sum()) for v in out.values())}

def build_execution_signals(m5):
    atr=atr_series(m5);_,_,last_hi,last_lo=confirmed_pivots(m5);families,audit=build_signals(m5);out=[]
    av=atr.to_numpy(float);idx=m5.index
    for family,series in families.items():
        direction=1 if family in (FAMILIES[1],FAMILIES[2],FAMILIES[5]) else -1
        for i in np.flatnonzero(series.to_numpy(dtype=np.int8)):
            a=float(av[i]) if np.isfinite(av[i]) else np.nan;stop=last_lo[i] if direction==1 else last_hi[i]
            if not np.isfinite(a) or a<=0 or not np.isfinite(stop):continue
            out.append({"family":family,"tag":family,"direction":direction,"signal_time":idx[i],
              "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":a,"structural_stop":float(stop),
              "h1_regime":9,"m15_structure":0})
    out.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
    audit["eligible_signals_with_confirmed_swing"]=len(out)
    return out,audit

def run(source,out):
    out.mkdir(parents=True,exist_ok=True);m1,src=load_source_with_tick_volume(source);m5=resample_m5(m1)
    signals,sa=build_execution_signals(m5);trades=[];equity=[];metrics=[]
    for family in FAMILIES:
        fs=[x for x in signals if x["family"]==family]
        for target in TARGETS_R:
            for split in SPLITS:
                t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
    td=pd.DataFrame(trades);qa=validate_trades(td)
    if qa["violations"]:raise RuntimeError("M25_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    td.to_csv(out/"trades.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False);pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_M25_VSA","method":"Tom Williams-style Volume Spread Analysis",
      "source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
      "source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":sa,"trade_qa":qa,
      "signal_timeframe":"M5","execution_timeframe":"M1","families":list(FAMILIES),"targets_R":list(TARGETS_R),"splits":SPLITS,
      "volume_field":"tick_volume","volume_semantics":"broker-feed quote/tick activity count, not centralized traded volume",
      "risk_per_trade":0.005,"lockbox_2025_plus_used":False,"costs_included":False,"ask_available":False,
      "limitations":["VSA No Demand/No Supply, stopping volume, climax, upthrust and spring are deterministic OHLC plus broker tick-activity proxies, not full discretionary Tom Williams VSA.",
       "tick_volume is not centralized gold traded volume; real_volume excluded pending semantics validation.",
       "BID-only zero-spread proxy; no Ask verification, calibrated costs or scheduled-news exclusions.",
       "M25 is adjacent volume-price analysis, not counted as a pure price-action school; it is globally corrected with all tested hypotheses."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# M25 Volume Spread Analysis\n\nSix independent VSA-style tick-activity/price-response patterns; tick volume is not exchange-traded volume. See audit.json.\n",encoding="utf-8")
    return audit

def self_test():
    idx=pd.date_range("2024-01-01",periods=240,freq="5min",tz="UTC");x=np.arange(240);base=2000+0.02*x+2*np.sin(x/9)
    d=pd.DataFrame({"open":base-.2,"high":base+.6,"low":base-.6,"close":base,"tick_volume":100+10*np.sin(x/4)},index=idx)
    s,a=build_signals(d);assert tuple(s)==FAMILIES
    for k,v in s.items():assert set(v.unique()).issubset({-1,0,1}),k
    changed=d.copy();changed.loc[idx[180]:,["open","high","low","close","tick_volume"]]+=100
    ss,_=build_signals(changed)
    for k in s:pd.testing.assert_series_equal(s[k].iloc[:180],ss[k].iloc[:180],check_names=False)
    print("SELF_TEST_PASS",a)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["total_signals"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

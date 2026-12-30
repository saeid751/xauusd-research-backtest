#!/usr/bin/env python3
"""M23 London/NY Opening Range Breakout and failed-break reversal study."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from datetime import time,timedelta
from zoneinfo import ZoneInfo
import numpy as np,pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import load_source
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

TZ=ZoneInfo("America/New_York")
SESSIONS={"london":(time(2,0),time(5,0)),"ny_am":(time(7,0),time(10,0))}
WINDOWS=(15,30,60)
FAMILIES=tuple(f"m23_{session}_{window}m_{kind}" for session in SESSIONS for window in WINDOWS for kind in ("orb_breakout","failed_breakout_reversal"))

def build_signals(m1,m5):
    if not m1.index.is_monotonic_increasing or m1.index.has_duplicates:raise ValueError("M23_BAD_M1_INDEX")
    if not {"open","high","low","close"}.issubset(m1.columns):raise ValueError("M23_OHLC_REQUIRED")
    local=m1.index.tz_convert(TZ)
    local_dates=np.asarray(local.date)
    atr5=atr_series(m5);m5_close=(m5.index+pd.Timedelta(minutes=5)).asi8
    days=sorted(set(local_dates));signals=[];counts={f:0 for f in FAMILIES}
    audit={"days_seen":len(days),"incomplete_opening_windows":0,"signals_by_family":counts}
    o,h,l,c=(m1[k].to_numpy(float) for k in ("open","high","low","close"))
    for day in days:
        day_start=int(np.searchsorted(local_dates,day,side="left"))
        day_end=int(np.searchsorted(local_dates,day,side="right"))
        day_idx=np.arange(day_start,day_end,dtype=int)
        day_times=local[day_start:day_end]
        for session,(start_clock,end_clock) in SESSIONS.items():
            start=pd.Timestamp.combine(day,start_clock).replace(tzinfo=TZ)
            session_end=pd.Timestamp.combine(day,end_clock).replace(tzinfo=TZ)
            for window in WINDOWS:
                or_end=start+timedelta(minutes=window)
                or_idx=day_idx[(day_times>=start)&(day_times<or_end)]
                if len(or_idx)!=window:
                    audit["incomplete_opening_windows"]+=1;continue
                # A complete, observed M1 opening range only; never fill missing bars.
                or_high=float(np.max(h[or_idx]));or_low=float(np.min(l[or_idx]))
                if not np.isfinite(or_high+or_low) or or_high<=or_low:continue
                post=day_idx[(day_times>=or_end)&(day_times<session_end)]
                if not len(post):continue
                family_break=f"m23_{session}_{window}m_orb_breakout"
                family_fail=f"m23_{session}_{window}m_failed_breakout_reversal"
                breakout=None
                for j in post:
                    if c[j]>or_high:
                        breakout=(j,1);break
                    if c[j]<or_low:
                        breakout=(j,-1);break
                if breakout is None:continue
                j,direction=breakout
                close_time=m1.index[j]+pd.Timedelta(minutes=1)
                pos=int(np.searchsorted(m5_close,close_time.value,side="right")-1)
                if pos<0 or pos>=len(atr5):continue
                av=float(atr5.iloc[pos])
                if not np.isfinite(av) or av<=0:continue
                stop=or_low if direction==1 else or_high
                if not 0.5*av<=abs(c[j]-stop)<=2.0*av:continue
                signals.append({"family":family_break,"tag":family_break,"direction":direction,
                  "signal_time":m1.index[j],"signal_close_time":close_time,"atr":av,"structural_stop":stop,
                  "h1_regime":9,"m15_structure":0});counts[family_break]+=1
                # Failed break: within five observed M1 bars, close back inside the frozen range.
                excursion_extreme=h[j] if direction==1 else l[j]
                endpos=min(j+6,len(m1))
                for k in range(j+1,endpos):
                    if local[k].date()!=day or local[k]>=session_end:break
                    excursion_extreme=max(excursion_extreme,h[k]) if direction==1 else min(excursion_extreme,l[k])
                    returned=(c[k]<=or_high if direction==1 else c[k]>=or_low)
                    still_inside=(c[k]>=or_low if direction==1 else c[k]<=or_high)
                    if returned and still_inside:
                        ct=m1.index[k]+pd.Timedelta(minutes=1)
                        pp=int(np.searchsorted(m5_close,ct.value,side="right")-1)
                        if pp<0 or pp>=len(atr5):break
                        aa=float(atr5.iloc[pp])
                        if not np.isfinite(aa) or aa<=0:break
                        fail_dir=-direction
                        fail_stop=float(excursion_extreme)
                        if not 0.5*aa<=abs(c[k]-fail_stop)<=2.0*aa:break
                        signals.append({"family":family_fail,"tag":family_fail,"direction":fail_dir,
                          "signal_time":m1.index[k],"signal_close_time":ct,"atr":aa,"structural_stop":fail_stop,
                          "h1_regime":9,"m15_structure":0});counts[family_fail]+=1
                        break
    signals.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
    audit["total_signals"]=len(signals)
    return signals,audit

def validate_trades_m1(trades:pd.DataFrame)->dict:
    if trades.empty:return {"trades":0,"violations":[]}
    violations=[]
    entry=pd.to_datetime(trades.entry_time_utc,utc=True)
    signal_close=pd.to_datetime(trades.signal_time_utc,utc=True)+pd.Timedelta(minutes=1)
    exit_time=pd.to_datetime(trades.exit_time_utc,utc=True)
    if (entry<signal_close).any():violations.append("ENTRY_BEFORE_SIGNAL_CLOSE")
    ratio=trades.risk_price/trades.atr_m5
    if ((ratio<0.5-1e-9)|(ratio>2.0+1e-9)).any():violations.append("STOP_ATR_RANGE")
    ny=entry.dt.tz_convert("America/New_York")
    if not ((((ny.dt.hour>=2)&(ny.dt.hour<5))|((ny.dt.hour>=7)&(ny.dt.hour<10))).all()):violations.append("OFF_SESSION_ENTRY")
    exit_ny=exit_time.dt.tz_convert("America/New_York")
    if ((exit_ny.dt.hour>16)|((exit_ny.dt.hour==16)&(exit_ny.dt.minute>0))).any():violations.append("EXIT_AFTER_1600_ET")
    if (exit_time>=pd.to_datetime(trades.split.map(lambda x:SPLITS[x][1]),utc=True)).any():violations.append("EXIT_OUTSIDE_SPLIT")
    for _,g in trades.assign(_entry=entry,_exit=exit_time,_day=ny.dt.date.astype(str)).groupby(["split","family","target_r"]):
        g=g.sort_values("_entry")
        if len(g)>1 and (g._entry.iloc[1:].reset_index(drop=True)<=g._exit.iloc[:-1].reset_index(drop=True)).any():violations.append("OVERLAPPING_POSITIONS")
        daily=g.groupby("_day").agg(n=("pnl_r","size"),r=("pnl_r","sum"))
        if (daily.n>2).any():violations.append("MORE_THAN_TWO_TRADES_PER_DAY")
        if (daily.r<-2.0-1e-8).any():violations.append("DAILY_LOSS_BELOW_MINUS_2R")
    return {"trades":len(trades),"violations":sorted(set(violations))}

def run(source,out):
    out.mkdir(parents=True,exist_ok=True);m1,src=load_source(source)
    m5=m1.resample("5min",origin="epoch",label="left",closed="left").agg({"open":"first","high":"max","low":"min","close":"last"})
    m5=m5.loc[m1.resample("5min",origin="epoch",label="left",closed="left").close.count()==5].dropna()
    signals,sa=build_signals(m1,m5);trades=[];equity=[];metrics=[]
    for family in FAMILIES:
        fs=[x for x in signals if x["family"]==family]
        for target in TARGETS_R:
            for split in SPLITS:
                t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
    td=pd.DataFrame(trades);qa=validate_trades_m1(td)
    if qa["violations"]:raise RuntimeError("M23_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    td.to_csv(out/"trades.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False);pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_M23_OPENING_RANGE","method":"London/NY Opening Range Breakout and failed-break reversal",
      "source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
      "source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":sa,"trade_qa":qa,
      "signal_timeframe":"M1","execution_timeframe":"M1","session_anchors_ET":{"london":"02:00 (chosen research anchor, not exchange open)","ny_am":"07:00 (chosen research anchor, not exchange open)"},
      "opening_windows_minutes":list(WINDOWS),"families":list(FAMILIES),"targets_R":list(TARGETS_R),"splits":SPLITS,
      "risk_per_trade":0.005,"lockbox_2025_plus_used":False,"costs_included":False,"ask_available":False,
      "limitations":["Spot gold trades nearly 24h; London 02:00 ET and NY 07:00 ET are the user's session-window anchors, not official centralized exchange opens.",
       "Only complete observed M1 opening windows are eligible; no synthetic bars or missing-bar fill.",
       "Breakout uses first M1 close beyond the frozen range; failed break is close back inside within five bars.",
       "BID-only zero-spread proxy; no Ask verification, calibrated costs or scheduled-news exclusions.",
       "The opening-range method is a session-based strategy family, not a standalone named price-action school; it overlaps with breakout/failure families."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# M23 Opening Range Breakout\n\nTwelve independent session/window/failure families across London and NY research anchors. See audit.json for exact boundaries.\n",encoding="utf-8")
    return audit

def self_test():
    idx=pd.date_range("2024-01-02T12:00:00Z",periods=300,freq="min")
    base=np.full(300,2000.);o=base.copy();h=base+0.3;l=base-0.3;c=base.copy()
    # NY opening range (07:00 ET is 12:00 UTC on this winter test date): 15m,
    # then a confirmed close above the frozen 15m range.
    local=idx.tz_convert(TZ)
    start=pd.Timestamp("2024-01-02 07:00",tz=TZ)
    for i,t in enumerate(local):
        if t>=start+timedelta(minutes=15) and t<start+timedelta(minutes=16):
            o[i]=2000.2;c[i]=2001.0;h[i]=2001.2;l[i]=2000.1
    m1=pd.DataFrame({"open":o,"high":h,"low":l,"close":c},index=idx)
    m5=m1.resample("5min",origin="epoch",label="left",closed="left").agg({"open":"first","high":"max","low":"min","close":"last"})
    m5=m5.loc[m1.resample("5min",origin="epoch",label="left",closed="left").close.count()==5].dropna()
    s,a=build_signals(m1,m5)
    assert set(x["family"] for x in s).issubset(set(FAMILIES))
    changed=m1.copy();changed.loc[idx[200]:,["open","high","low","close"]]+=100
    ss,_=build_signals(changed,m5)
    assert [x for x in s if x["signal_time"]<idx[200]]==[x for x in ss if x["signal_time"]<idx[200]]
    print("SELF_TEST_PASS",a)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["total_signals"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

#!/usr/bin/env python3
"""Causal single-BID structural SL/TP simulator for LiteFinance pattern events.

This is an idealized single-price research simulation, NOT executable PnL:
the source has BID OHLC only, so ASK-side long entries and all spread,
slippage and commission cannot be reconstructed.
"""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

TF_SECONDS={"M1":60,"M5":300,"M15":900,"M30":1800,"H1":3600,"H4":14400,"D1":86400}
NY=ZoneInfo("America/New_York")

def load_m1(root):
    paths=sorted(Path(root).glob("M1_20??_??.csv"))
    paths=[p for p in paths if re.fullmatch(r"M1_(201[6-9]|202[0-4])_(0[1-9]|1[0-2])",p.stem)]
    if len(paths)!=108: raise RuntimeError(f"Expected 108 DEV/VAL months, got {len(paths)}")
    parts=[]
    for p in paths:
        x=pd.read_csv(p,usecols=["time","open","high","low","close"])
        z=pd.DataFrame({"timestamp":pd.to_datetime(pd.to_numeric(x.time,errors="coerce"),unit="s",utc=True,errors="coerce")})
        for c in ("open","high","low","close"): z[c]=pd.to_numeric(x[c],errors="coerce")
        z=z.dropna().sort_values("timestamp")
        valid=(z.high>=z[["open","close","low"]].max(axis=1))&(z.low<=z[["open","close","high"]].min(axis=1))
        parts.append(z.loc[valid])
    d=pd.concat(parts,ignore_index=True).sort_values("timestamp")
    dup=d[d.timestamp.duplicated(keep=False)]
    for t,g in dup.groupby("timestamp"):
        if len(g[["open","high","low","close"]].drop_duplicates())>1: raise RuntimeError(f"Conflicting duplicate {t}")
    d=d.drop_duplicates("timestamp").reset_index(drop=True)
    if d.timestamp.max()>=pd.Timestamp("2025-01-01",tz="UTC"): raise RuntimeError("Lockbox contamination")
    return d

def prepare_events(path):
    e=pd.read_csv(path)
    need={"pattern","direction","timeframe","split","pivot_prices","breakout_found","breakout_time","atr","quality_heuristic"}
    if not need.issubset(e.columns): raise RuntimeError(f"Missing event columns {sorted(need-set(e.columns))}")
    e=e[(e.breakout_found==True)&e.direction.isin(["LONG","SHORT"])].copy()
    e["breakout_time"]=pd.to_datetime(e.breakout_time,utc=True,errors="coerce")
    e=e.dropna(subset=["breakout_time","atr"])
    e=e[e.timeframe.isin(["M1","M5","M30"])]
    e["pivot_key"]=e.pivot_prices.astype(str)
    key=["pattern","direction","timeframe","split","breakout_time","pivot_key"]
    e=e.sort_values("quality_heuristic",ascending=False).drop_duplicates(key,keep="first")
    return e.sort_values(["timeframe","split","breakout_time"]).reset_index(drop=True)

def simulate_one(events,m1,buffer_atr,tp_r,mode,max_hold=240):
    # Independent portfolio for each pattern/timeframe/split/parameter tuple.
    ts=m1.timestamp.to_numpy(dtype="datetime64[ns]")
    o=m1.open.to_numpy(float); h=m1.high.to_numpy(float); l=m1.low.to_numpy(float); c=m1.close.to_numpy(float)
    results=[]; last_exit=-1; day_count={}; day_pnl={}
    for ev in events.itertuples(index=False):
        duration=TF_SECONDS[ev.timeframe]
        trigger_close=ev.breakout_time+pd.Timedelta(seconds=duration)
        entry_i=int(np.searchsorted(ts,trigger_close.to_datetime64(),side="left"))
        if entry_i>=len(m1): continue
        # A trigger cannot be filled after a market closure or a long data gap.
        if (ts[entry_i]-trigger_close.to_datetime64())/np.timedelta64(1,"s")>180: continue
        entry_time=m1.timestamp.iloc[entry_i]
        local_day=entry_time.tz_convert(NY).date()
        if entry_i<=last_exit or day_count.get(local_day,0)>=2 or day_pnl.get(local_day,0.0)<=-2.0: continue
        try: piv=np.asarray([float(x) for x in str(ev.pivot_prices).split(";")],dtype=float)
        except Exception: continue
        if not len(piv) or not np.isfinite(piv).all(): continue
        side=1 if ev.direction=="LONG" else -1
        entry=float(o[entry_i]); atr=float(ev.atr)
        if not np.isfinite(atr) or atr<=0: continue
        stop=(float(np.min(piv))-buffer_atr*atr) if side==1 else (float(np.max(piv))+buffer_atr*atr)
        risk=side*(entry-stop)
        if not np.isfinite(risk) or risk<=0: continue
        target=entry+side*tp_r*risk
        active_stop=stop; hit_one_r=False; exit_price=None; exit_reason=None; exit_i=None
        end=min(len(m1),entry_i+max_hold)
        for j in range(entry_i,end):
            local=m1.timestamp.iloc[j].tz_convert(NY)
            # Do not carry a position across missing M1 data / market closures.
            if j>entry_i and (ts[j]-ts[j-1])/np.timedelta64(1,"s")>180:
                exit_price=float(c[j-1]); exit_reason="DATA_GAP_EXIT"; exit_i=j-1; break
            if local.hour>16 or (local.hour==16 and local.minute>=0):
                exit_price=float(o[j]); exit_reason="NY_1600_TIME_EXIT"; exit_i=j; break
            # Gap-aware stop first. A stop crossed at the open fills at the open.
            stop_hit=(l[j]<=active_stop) if side==1 else (h[j]>=active_stop)
            if stop_hit:
                exit_price=float(min(o[j],active_stop) if side==1 else max(o[j],active_stop))
                exit_reason="STOP"; exit_i=j; break
            tp_hit=(h[j]>=target) if side==1 else (l[j]<=target)
            if tp_hit:
                exit_price=float(target); exit_reason="TP"; exit_i=j; break
            # Only completed-bar information can alter the stop for the next bar.
            favorable=(h[j]>=entry+risk) if side==1 else (l[j]<=entry-risk)
            if favorable: hit_one_r=True
            if hit_one_r and mode=="BREAKEVEN_1R":
                active_stop=max(active_stop,entry) if side==1 else min(active_stop,entry)
            elif hit_one_r and mode=="TRAIL_5_M1_STRUCTURE":
                a=max(entry_i,j-4)
                trail=(float(np.min(l[a:j+1]))-0.05*atr) if side==1 else (float(np.max(h[a:j+1]))+0.05*atr)
                active_stop=max(active_stop,trail) if side==1 else min(active_stop,trail)
        if exit_i is None:
            exit_i=end-1
            if exit_i<entry_i: continue
            exit_price=float(c[exit_i]); exit_reason="MAX_HOLD_EXIT"
        r=side*(exit_price-entry)/risk
        exit_time=m1.timestamp.iloc[exit_i]
        day=entry_time.tz_convert(NY).date()
        day_count[day]=day_count.get(day,0)+1
        day_pnl[day]=day_pnl.get(day,0.0)+r
        last_exit=exit_i
        results.append({"pattern":ev.pattern,"timeframe":ev.timeframe,"split":ev.split,"direction":ev.direction,
          "entry_time":str(entry_time),"exit_time":str(exit_time),"entry":entry,"exit":exit_price,
          "initial_stop":stop,"final_stop":active_stop,"target":target,"risk_price":risk,"R":r,
          "exit_reason":exit_reason,"mode":mode,"TP_R":tp_r,"buffer_ATR":buffer_atr,
          "one_R_reached":hit_one_r,"bars_held":exit_i-entry_i+1})
    return results

def summarize(g):
    r=g.R.to_numpy(float); wins=r[r>0]; losses=r[r<0]
    eq=np.r_[0,np.cumsum(r)]; dd=float(np.max(np.maximum.accumulate(eq)-eq))
    gross_win=float(wins.sum()); gross_loss=float(-losses.sum())
    # Deterministic trade-level bootstrap; overlapping market regimes remain a caveat.
    rng=np.random.default_rng(20261228); boots=[]
    if len(r)>=20:
        for _ in range(1000): boots.append(float(rng.choice(r,size=len(r),replace=True).mean()))
    return {"trades":len(r),"win_rate":float(np.mean(r>0)),"expectancy_R":float(np.mean(r)),
      "PF":gross_win/gross_loss if gross_loss>0 else None,"max_DD_R":dd,
      "mean_win_R":float(wins.mean()) if len(wins) else None,"mean_loss_R":float(losses.mean()) if len(losses) else None,
      "expectancy_ci95_low":float(np.quantile(boots,.025)) if boots else None,
      "expectancy_ci95_high":float(np.quantile(boots,.975)) if boots else None}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-root",required=True); ap.add_argument("--events",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    m1=load_m1(a.m1_root); ev=prepare_events(a.events)
    all_trades=[]
    for (pattern,tf,split),g in ev.groupby(["pattern","timeframe","split"],sort=False):
      for buf in (.25,):
       for tp in (1.0,1.5,2.0,3.0):
        for mode in ("FIXED","BREAKEVEN_1R","TRAIL_5_M1_STRUCTURE"):
         all_trades.extend(simulate_one(g,m1,buf,tp,mode))
    trades=pd.DataFrame(all_trades)
    if trades.empty: raise RuntimeError("No trades simulated; inspect breakout coverage and entry mapping")
    trades.to_csv(out/"structural_sl_tp_trades.csv",index=False)
    rows=[]
    for keys,g in trades.groupby(["pattern","timeframe","split","mode","TP_R","buffer_ATR"],sort=False):
      rows.append({**dict(zip(["pattern","timeframe","split","mode","TP_R","buffer_ATR"],keys)),**summarize(g)})
    summary=pd.DataFrame(rows)
    summary.to_csv(out/"structural_sl_tp_summary.csv",index=False)
    audit={"status":"COMPLETED_IDEALIZED_SINGLE_BID_SIMULATION","source_rows_M1":len(m1),
      "breakout_events_after_dedup":len(ev),"trade_rows":len(trades),
      "parameter_grid":{"buffer_ATR":[.25],"TP_R":[1,1.5,2,3],"modes":["FIXED","BREAKEVEN_1R","TRAIL_5_M1_STRUCTURE"]},
      "risk_policy":"0.5% risk per trade represented in R units; max 2 trades per NY day; daily stop -2R; one open position per pattern/timeframe/parameter portfolio.",
      "execution_limitations":["BID-only single-price proxy; no ASK, spread, slippage or commission.",
      "No real broker fills can be claimed. Long entry at BID open is optimistic.",
      "No lockbox 2025+; DEV/VAL exploratory, not nested walk-forward.",
      "Trade bootstrap is not a day/block bootstrap and does not correct multiple testing.",
      "No M30-to-M5-to-M1 confluence yet; each timeframe is independent." ]}
    (out/"trade_simulation_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(json.dumps({"status":audit["status"],"events":len(ev),"trades":len(trades),"summary_rows":len(summary)},indent=2))

if __name__=="__main__": main()

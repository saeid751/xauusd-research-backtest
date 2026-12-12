#!/usr/bin/env python3
"""Auditable M15 EMA-cross baseline on a checksum-verified yearly XAUUSD bundle.

Execution: next M1 open; long enters Ask/exits Bid, short enters Bid/exits Ask.
Stops/targets use executable-side M1 extremes; same-bar ambiguity is stop-first.
This is a research baseline, not an ICT strategy or a profitability claim.
"""
from __future__ import annotations
import argparse, hashlib, json, math, tarfile, tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd

NY=ZoneInfo("America/New_York")
OHLC=["open","high","low","close"]

def sha256(data: bytes)->str: return hashlib.sha256(data).hexdigest()

def load_bundle(path: Path):
    with tarfile.open(path,"r:gz") as tf:
        members={m.name:m for m in tf.getmembers() if m.isfile()}
        if "manifest.json" not in members: raise ValueError("manifest.json missing")
        mf=tf.extractfile(members["manifest.json"])
        manifest=json.load(mf)
        if manifest.get("status")!="QC_PASSED" or not manifest.get("research_eligible",False):
            raise ValueError("yearly bundle is not QC_PASSED/research_eligible")
        frames={}
        for side in ("bid","ask"):
            name=f"parquet/xauusd_{side}_m1.parquet"
            if name not in members: raise ValueError(f"{name} missing")
            raw=tf.extractfile(members[name]).read()
            record=manifest["timeframes"].get(f"xauusd_{side}_m1")
            if not record or sha256(raw)!=record["sha256"] or len(raw)!=record["bytes"]:
                raise ValueError(f"{name} checksum/size mismatch")
            import io
            df=pd.read_parquet(io.BytesIO(raw))
            if "timestamp" in df.columns: df["timestamp"]=pd.to_datetime(df["timestamp"],utc=True); df=df.set_index("timestamp")
            else: df.index=pd.to_datetime(df.index,utc=True)
            df=df.sort_index()
            if df.index.has_duplicates or not df.index.is_monotonic_increasing: raise ValueError(f"{side}: invalid M1 index")
            if "is_complete" in df and not df["is_complete"].fillna(False).all(): raise ValueError(f"{side}: incomplete M1 bars")
            frames[side]=df
    if not frames["bid"].index.equals(frames["ask"].index): raise ValueError("Bid/Ask M1 timestamps are not aligned")
    return manifest,frames["bid"],frames["ask"]

def make_signals(bid: pd.DataFrame, ask: pd.DataFrame):
    mid=(bid["close"].astype(float)+ask["close"].astype(float))/2
    grouped=mid.resample("15min",label="left",closed="left")
    m15=grouped.ohlc()
    source_counts=grouped.count()
    # Only full 15-minute bars may generate a signal; partial session-edge bars are excluded.
    m15=m15.loc[source_counts.eq(15)].dropna()
    fast=m15["close"].ewm(span=20,adjust=False,min_periods=20).mean()
    slow=m15["close"].ewm(span=50,adjust=False,min_periods=50).mean()
    prev=(fast.shift(1)-slow.shift(1))
    curr=(fast-slow)
    tr=pd.concat([m15["high"]-m15["low"],(m15["high"]-m15["close"].shift()).abs(),
                  (m15["low"]-m15["close"].shift()).abs()],axis=1).max(axis=1)
    atr=tr.rolling(14,min_periods=14).mean()
    sig=pd.DataFrame({"signal":0,"atr":atr},index=m15.index)
    sig.loc[(prev<=0)&(curr>0),"signal"]=1
    sig.loc[(prev>=0)&(curr<0),"signal"]=-1
    # Signal becomes actionable at the close timestamp, never at the bar's opening timestamp.
    sig.index=sig.index+pd.Timedelta(minutes=15)
    return sig

def in_killzone(ts):
    local=ts.tz_convert(NY)
    minutes=local.hour*60+local.minute
    return 120<=minutes<300 or 420<=minutes<600

def simulate(bid,ask,signals, risk_fraction=0.005, stop_atr=1.5, target_r=2.0,
             max_trades_per_day=2, slippage=0.0):
    idx=bid.index
    trades=[]; day_counts={}
    position=None
    signal_map=signals.to_dict("index")
    # Pre-extract arrays for fast indexing (avoids slow .iloc per bar).
    b_low=bid["low"].to_numpy(dtype=float); b_high=bid["high"].to_numpy(dtype=float)
    b_open=bid["open"].to_numpy(dtype=float); b_close=bid["close"].to_numpy(dtype=float)
    a_low=ask["low"].to_numpy(dtype=float); a_high=ask["high"].to_numpy(dtype=float)
    a_open=ask["open"].to_numpy(dtype=float); a_close=ask["close"].to_numpy(dtype=float)
    n=len(idx)
    for i in range(1,n):
        ts=idx[i]
        bl=b_low[i]; bh=b_high[i]; bo=b_open[i]
        al=a_low[i]; ah=a_high[i]; ao=a_open[i]
        closed_this_bar=False
        if position:
            side=position["side"]
            if side==1:
                stop_hit=bl<=position["stop"]; target_hit=bh>=position["target"]
            else:
                stop_hit=ah>=position["stop"]; target_hit=al<=position["target"]
            if stop_hit or target_hit:
                reason="stop" if stop_hit else "target"
                raw_exit=position["stop"] if stop_hit else position["target"]
                exit_px=raw_exit-(slippage if side==1 else -slippage)
                pnl=(exit_px-position["entry_price"])*side
                r_mult=pnl/position["risk_per_unit"]
                trades.append({**position,"exit_time":ts.isoformat(),"exit_price":exit_px,
                               "exit_reason":reason,"pnl_price":pnl,"r_multiple":r_mult})
                position=None
                closed_this_bar=True
        if closed_this_bar:
            continue
        if position is None:
            sig=signal_map.get(ts)
            if not sig or int(sig["signal"])==0 or not math.isfinite(float(sig["atr"])): continue
            if not in_killzone(ts): continue
            day=ts.tz_convert(NY).date().isoformat()
            if day_counts.get(day,0)>=max_trades_per_day: continue
            side=int(sig["signal"]); atr=float(sig["atr"])
            entry=float(ao if side==1 else bo)
            entry += slippage if side==1 else -slippage
            risk=stop_atr*atr
            if not math.isfinite(risk) or risk<=0: continue
            stop=entry-risk*side
            target=entry+risk*target_r*side
            position={"side":side,"entry_time":ts.isoformat(),"entry_price":entry,
                      "stop":stop,"target":target,"risk_per_unit":risk,
                      "signal_bar":(ts-pd.Timedelta(minutes=15)).isoformat(),"atr":atr}
            day_counts[day]=day_counts.get(day,0)+1
            if side==1:
                stop_hit=bl<=stop; target_hit=bh>=target
            else:
                stop_hit=ah>=stop; target_hit=al<=target
            if stop_hit or target_hit:
                reason="stop" if stop_hit else "target"
                raw_exit=stop if stop_hit else target
                exit_px=raw_exit-(slippage if side==1 else -slippage)
                pnl=(exit_px-entry)*side
                trades.append({**position,"exit_time":ts.isoformat(),"exit_price":exit_px,
                               "exit_reason":reason,"pnl_price":pnl,
                               "r_multiple":pnl/risk})
                position=None
    if position:
        ts=idx[-1]; px=float(b_close[-1] if position["side"]==1 else a_close[-1])
        px -= slippage if position["side"]==1 else -slippage
        pnl=(px-position["entry_price"])*position["side"]
        trades.append({**position,"exit_time":ts.isoformat(),"exit_price":px,
                       "exit_reason":"end_of_data","pnl_price":pnl,
                       "r_multiple":pnl/position["risk_per_unit"]})
    return pd.DataFrame(trades)


def metrics(trades):
    if trades.empty: return {"trades":0,"win_rate":0.0,"expectancy_r":0.0,"profit_factor":0.0,"max_drawdown_r":0.0}
    r=trades["r_multiple"].astype(float)
    wins=float(r[r>0].sum()); losses=float(-r[r<0].sum())
    equity=r.cumsum(); peak=equity.cummax().clip(lower=0.0); dd=equity-peak
    return {"trades":int(len(r)),"win_rate":float((r>0).mean()),
            "expectancy_r":float(r.mean()),"profit_factor":float(wins/losses) if losses else (None if wins else 0.0),
            "max_drawdown_r":float(dd.min()),"net_r":float(r.sum()),
            "median_r":float(r.median()),"average_hold_minutes":float(
                (pd.to_datetime(trades["exit_time"])-pd.to_datetime(trades["entry_time"])).dt.total_seconds().mean()/60)}

def run_backtest(bundle:Path, output:Path):
    output.parent.mkdir(parents=True,exist_ok=True)
    manifest,bid,ask=load_bundle(bundle)
    signals=make_signals(bid,ask)
    scenarios={}
    for name,slip in (("base",0.0),("slippage_0_05",0.05),("slippage_0_10",0.10)):
        trades=simulate(bid,ask,signals,slippage=slip)
        scenarios[name]=metrics(trades)
        if name=="base": trades.to_csv(output.with_suffix(".trades.csv"),index=False)
    report={"status":"COMPLETED","strategy":"M15 EMA20/EMA50 crossover, ATR14 stop 1.5x, target 2R",
            "execution":"next M1 open; long Ask/Bid, short Bid/Ask; SL-first; no synthetic bars",
            "filters":"New York London/NY killzones; max 2 entries per NY day; one open position",
            "risk_model":"0.5% nominal risk per trade; results reported in R, no account compounding",
            "dataset":{"start":manifest.get("start"),"end_exclusive":manifest.get("end_exclusive"),
                       "bundle_status":manifest.get("status"),"bid_rows":len(bid),"ask_rows":len(ask)},
            "scenarios":scenarios,
            "limitations":["One-year sample only; not sufficient to establish robust edge.",
                           "No economic-news blackout, commissions or broker-specific slippage calibration.",
                           "EMA crossover is a baseline comparator, not an ICT setup."]}
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle",type=Path,required=True); p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(); result=run_backtest(a.bundle,a.output); print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__": main()

#!/usr/bin/env python3
"""Bid-only Ichimoku diagnostic. Never label this as executable/profitable."""
from pathlib import Path
import csv, gzip, json, math, tarfile, urllib.request
import numpy as np
import pandas as pd

ROOT=Path("work"); RAW=ROOT/"extract"/"raw"/"M1"; OUT=ROOT/"ichimoku"
URL="https://github.com/saeid751/xauusd-research-backtest/releases/download/litefinance-xauusd-l-20261228/LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz"
EXPECTED="adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"
TZ="America/New_York"
TFS={"M1":1,"M5":5,"M15":15,"M30":30,"H1":60,"H4":240}
FAMILIES=("A_CLOUD_BREAK","B_TK_CROSS","C_KIJUN_PULLBACK")
TPS=(1.0,2.0,3.0)

def ensure_source():
    if not RAW.exists() or len(list(RAW.glob("M1_*.csv"))) != 188:
        ROOT.mkdir(exist_ok=True)
        arc=ROOT/"litefinance.tar.gz"
        urllib.request.urlretrieve(URL,arc)
        import hashlib
        h=hashlib.sha256(arc.read_bytes()).hexdigest()
        if h != EXPECTED: raise RuntimeError(f"archive SHA mismatch: {h}")
        (ROOT/"extract").mkdir(exist_ok=True)
        with tarfile.open(arc,"r:gz") as tf:
            for m in tf.getmembers():
                p=Path(m.name)
                if p.is_absolute() or ".." in p.parts: raise RuntimeError("unsafe archive path")
            tf.extractall(ROOT/"extract")
    files=sorted(RAW.glob("M1_*.csv"))
    if len(files)!=188: raise RuntimeError(f"expected 188 monthly M1 files, got {len(files)}")
    return files

def load_m1():
    frames=[]
    for f in ensure_source():
        d=pd.read_csv(f)
        required={"time","open","high","low","close","spread"}
        if not required.issubset(d.columns): raise RuntimeError(f"bad columns: {f.name}")
        d["time"]=pd.to_datetime(d["time"],unit="s",utc=True)
        frames.append(d[["time","open","high","low","close","tick_volume","spread"]])
    x=pd.concat(frames,ignore_index=True).sort_values("time")
    dup=x[x.time.duplicated(keep=False)]
    dup_rows=int(x.time.duplicated(keep="first").sum())
    if len(dup):
        conflicts=dup.groupby("time",dropna=False).nunique(dropna=False).gt(1).any(axis=1)
        if conflicts.any():
            bad=list(conflicts[conflicts].index[:5])
            raise RuntimeError(f"conflicting duplicate M1 timestamps across source files: {bad}")
        x=x.drop_duplicates(subset=["time"],keep="first")
    x=x.set_index("time")
    if not x.index.is_monotonic_increasing: raise RuntimeError("M1 timestamps not monotonic")
    x.attrs["duplicate_boundary_rows_removed"]=dup_rows
    for c in ["open","high","low","close"]: x[c]=pd.to_numeric(x[c],errors="raise")
    return x

def make_tf(m1,minutes):
    if minutes==1: return m1.copy()
    rule=f"{minutes}min"
    g=m1.resample(rule,origin="epoch",label="left",closed="left")
    out=g.agg({"open":"first","high":"max","low":"min","close":"last","tick_volume":"sum","spread":"mean"})
    count=g["close"].count()
    # Keep only complete bars made from consecutive M1 timestamps; never fill gaps.
    out=out[count==minutes].dropna(subset=["open","high","low","close"])
    return out

def add_indicators(d):
    h,l,c=d.high,d.low,d.close
    ten=(h.rolling(9,min_periods=9).max()+l.rolling(9,min_periods=9).min())/2
    kij=(h.rolling(26,min_periods=26).max()+l.rolling(26,min_periods=26).min())/2
    sa=((ten+kij)/2).shift(26)
    sb=((h.rolling(52,min_periods=52).max()+l.rolling(52,min_periods=52).min())/2).shift(26)
    prev=c.shift(1)
    tr=pd.concat([h-l,(h-prev).abs(),(l-prev).abs()],axis=1).max(axis=1)
    atr=tr.rolling(14,min_periods=14).mean()
    z=d.copy()
    z["ten"],z["kij"],z["cloud_hi"],z["cloud_lo"],z["atr"]=ten,kij,pd.concat([sa,sb],axis=1).max(axis=1),pd.concat([sa,sb],axis=1).min(axis=1),atr
    z["swing_lo"]=l.rolling(10,min_periods=10).min()
    z["swing_hi"]=h.rolling(10,min_periods=10).max()
    z["chikou_up"]=c>c.shift(26); z["chikou_dn"]=c<c.shift(26)
    z["A_L"]=(c.shift(1)<=z.cloud_hi.shift(1))&(c>z.cloud_hi)&(ten>kij)&z.chikou_up
    z["A_S"]=(c.shift(1)>=z.cloud_lo.shift(1))&(c<z.cloud_lo)&(ten<kij)&z.chikou_dn
    z["B_L"]=(ten.shift(1)<=kij.shift(1))&(ten>kij)&(c>z.cloud_hi)&z.chikou_up
    z["B_S"]=(ten.shift(1)>=kij.shift(1))&(ten<kij)&(c<z.cloud_lo)&z.chikou_dn
    z["C_L"]=(c>z.cloud_hi)&(ten>kij)&(l<=kij)&(c>z.open)&(c>c.shift(1))&z.chikou_up
    z["C_S"]=(c<z.cloud_lo)&(ten<kij)&(h>=kij)&(c<z.open)&(c<c.shift(1))&z.chikou_dn
    return z

def session_ok(ts):
    et=ts.tz_convert(TZ)
    m=et.hour*60+et.minute
    return 120<=m<300 or 420<=m<600

def run_trades(z,tf,family,direction,tp,split):
    sig=z[f"{family[0]}_{direction}"].fillna(False).to_numpy()
    idx=z.index; n=len(z); rows=[]; daily={}
    start=pd.Timestamp("2016-01-01",tz="UTC") if split=="DEV" else pd.Timestamp("2023-01-01",tz="UTC")
    end=pd.Timestamp("2023-01-01",tz="UTC") if split=="DEV" else pd.Timestamp("2025-01-01",tz="UTC")
    candidates=np.flatnonzero(sig)
    if len(candidates):
        candidates=candidates[(idx[candidates]>=start)&(idx[candidates]<end)&(candidates<n-1)]
    p=0
    while p<len(candidates):
        i=int(candidates[p]); ts=idx[i]
        if not session_ok(ts):
            p+=1; continue
        et=ts.tz_convert(TZ); day=et.date()
        st=daily.setdefault(day,{"count":0,"r":0.0})
        if st["count"]>=2 or st["r"]<=-2.0:
            p+=1; continue
        e=i+1
        if int(z.segment_id.iloc[e])!=int(z.segment_id.iloc[i]):
            p+=1; continue
        entry=float(z.open.iloc[e]); atr=float(z.atr.iloc[i])
        if not math.isfinite(atr) or atr<=0:
            p+=1; continue
        if direction=="L":
            stop=float(z.swing_lo.iloc[i]-0.1*atr); risk=entry-stop
        else:
            stop=float(z.swing_hi.iloc[i]+0.1*atr); risk=stop-entry
        if not math.isfinite(risk) or risk<0.5*atr or risk>2.0*atr:
            p+=1; continue
        target=entry+(1 if direction=="L" else -1)*risk*tp
        exit_i=None; exit_px=None; reason=None; j=e
        segment_id=int(z.segment_id.iloc[i])
        while j<n:
            if int(z.segment_id.iloc[j])!=segment_id:
                exit_i=j-1; exit_px=float(z.close.iloc[exit_i]); reason="DATA_GAP_EXIT"; break
            tj=idx[j].tz_convert(TZ)
            if tj.date()!=day or (tj.hour*60+tj.minute)>=960:
                exit_i=j-1 if j>e else j
                exit_px=float(z.close.iloc[exit_i]); reason="TIME_1600_ET"; break
            hi=float(z.high.iloc[j]); lo=float(z.low.iloc[j])
            hit_sl=(lo<=stop) if direction=="L" else (hi>=stop)
            hit_tp=(hi>=target) if direction=="L" else (lo<=target)
            if hit_sl:
                exit_i=j; exit_px=stop; reason="SL"; break
            if hit_tp:
                exit_i=j; exit_px=target; reason="TP"; break
            j+=1
        if exit_i is None:
            exit_i=n-1; exit_px=float(z.close.iloc[exit_i]); reason="END_OF_DATA"
        r=((exit_px-entry)/risk)*(1 if direction=="L" else -1)
        rows.append({"timeframe":tf,"family":family,"direction":direction,"tp_r":tp,"split":split,"signal_time_utc":ts.isoformat(),"entry_time_utc":idx[e].isoformat(),"exit_time_utc":idx[exit_i].isoformat(),"entry_bid":entry,"exit_bid":exit_px,"stop_bid":stop,"target_bid":target,"risk_price":risk,"result_r_gross_bid_only":r,"exit_reason":reason})
        st["count"]+=1; st["r"]+=r
        p=int(np.searchsorted(candidates,max(exit_i+1,e+1),side="left"))
    return rows

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    m1=load_m1()
    # Keep the original downloaded M1 series and derive only complete higher-timeframe bars.
    m1.to_csv(OUT/"M1.csv.gz",compression={"method":"gzip","compresslevel":1})
    tf_data={tf:make_tf(m1,mins) for tf,mins in TFS.items() if tf!="M1"}
    all_rows=[]; coverage=[]
    for tf,d0 in tf_data.items():
        # Do not reset indicators at normal daily/weekly market closures.
        # Reset only after a prolonged data outage (>7 calendar days); never fill gaps.
        gap_values=d0.index.to_series().diff().iloc[1:].to_numpy()
        breaks=np.r_[0,np.flatnonzero(gap_values>pd.Timedelta(days=7))+1,len(d0)]
        parts=[]
        for seg_id,(a,b) in enumerate(zip(breaks[:-1],breaks[1:])):
            seg=d0.iloc[a:b]
            if len(seg)<100: continue
            z=add_indicators(seg)
            z["segment_id"]=seg_id
            parts.append(z)
        if not parts: continue
        z_all=pd.concat(parts).sort_index()
        for family in FAMILIES:
            for direction in ("L","S"):
                for split in ("DEV","VALIDATION"):
                    for tp in TPS:
                        all_rows.extend(run_trades(z_all,tf,family,direction,tp,split))
        coverage.append({"timeframe":tf,"bars":len(d0),"indicator_segments":len(parts),"indicator_reset_gap_days":7,"first_utc":d0.index.min().isoformat() if len(d0) else None,"last_utc":d0.index.max().isoformat() if len(d0) else None})
        print("FINISHED_TF",tf,"bars",len(d0),"segments",len(parts),flush=True)
        d0.to_csv(OUT/f"{tf}.csv.gz",compression={"method":"gzip","compresslevel":1})
    trades=pd.DataFrame(all_rows)
    trades.to_csv(OUT/"trades_bid_only_diagnostic.csv",index=False)
    if len(trades):
        summaries=[]
        keys=["timeframe","family","direction","tp_r","split"]
        for k,g in trades.groupby(keys,dropna=False):
            r=g.result_r_gross_bid_only.astype(float)
            summaries.append(dict(zip(keys,k))|{"trades":len(g),"win_rate":float((r>0).mean()),"expectancy_r_gross":float(r.mean()),"profit_factor_gross":float(r[r>0].sum()/abs(r[r<0].sum())) if (r<0).any() else None,"max_drawdown_r":float((r.cumsum()-r.cumsum().cummax()).min()),"note":"BID_ONLY_GROSS_DIAGNOSTIC_NO_ASK_NO_COSTS"})
        pd.DataFrame(summaries).to_csv(OUT/"summary_bid_only_diagnostic.csv",index=False)
    (OUT/"coverage.json").write_text(json.dumps({"symbol":"LiteFinance XAUUSD_l","source_archive_sha256":EXPECTED,"raw_m1_month_files":188,"m1_rows":len(m1),"identical_duplicate_boundary_rows_removed":m1.attrs.get("duplicate_boundary_rows_removed",0),"timeframes":coverage,"ask_available":False,"status":"EXPLORATORY_BID_ONLY_DIAGNOSTIC","lockbox_opened":False,"caveats":["Archive manifest provenance is UNVERIFIED","No historical LiteFinance Ask OHLC in GitHub archive","No spread conversion, commission or slippage applied","No profitability/validation claim"]},indent=2),encoding="utf-8")
    print("BID_ONLY_DIAGNOSTIC_COMPLETE",len(m1),"M1 rows",len(trades),"trade rows",flush=True)
    print(pd.DataFrame(coverage).to_string(index=False),flush=True)

if __name__=="__main__": main()

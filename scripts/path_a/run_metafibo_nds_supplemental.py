#!/usr/bin/env python3
"""MetaFibo source methods + explicitly labeled NDS-inspired proxies.

Uses the currently available 2016-2024 LiteFinance BID-only M1 archive.
G4 v3 supplies two-sided execution semantics; Ask is reconstructed as Bid
(zero-spread baseline). Fixed 26/62-point costs are handled in global stress.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"research-hub"/"metafibo"))
sys.path.insert(0,str(ROOT/"research-hub"/"simulator"))

from scripts.path_a.run_independent_hypothesis_screen import load_source, resample, SPLITS
from scripts.path_a.run_brooks_price_action_study import atr_series, confirmed_pivots
from meta_fibo_source_methods import mf_causal_entry_signal, mf_setup
from strategy_proxies import mf_squeeze_signal, mf_engulfing_signal
from g4_execution_v3 import Signal, simulate_trade

NY=ZoneInfo("America/New_York")
FIXED_TARGETS=(1.0,2.0,3.0)
FAMILIES={
 "metafibo_public_source_long":(0.0,),
 "mf_squeeze_h4_proxy":FIXED_TARGETS,
 "mf_engulfing_h4_proxy":FIXED_TARGETS,
 "nds_inspired_123_proxy":FIXED_TARGETS,
 "nds_inspired_flag_proxy":FIXED_TARGETS,
 "nds_inspired_node_to_node_proxy":FIXED_TARGETS,
}

def _bar_records(df, duration):
    out=[]
    for ts,row in df.iterrows():
        out.append({"timestamp":ts+duration,"open":float(row.open),"high":float(row.high),
                    "low":float(row.low),"close":float(row.close)})
    return out


def _resample_daily_utc_modal(m1):
    """Build UTC 00:00 D1 bars from observed M1 rows only.

    LiteFinance M1 has a recurring daily market-closure interval, so exact
    1440-row filtering drops every day. The modal active-day count is treated
    as the expected session length; only days within one M1 row of that mode
    are accepted. Missing-minute concentration is audited to distinguish a
    stable closure window from scattered data loss. No bars are filled.
    """
    grouped=m1.resample("24h",origin="epoch",label="left",closed="left")
    counts=grouped["close"].count()
    active=counts[counts>0]
    if active.empty:raise RuntimeError("NO_ACTIVE_UTC_DAYS_FOR_D1")
    mode=int(active.mode().iloc[0])
    if mode<1368 or mode>1440:raise RuntimeError(f"UNSAFE_D1_MODAL_COVERAGE:{mode}")
    threshold=max(1368,mode-1)
    agg=grouped.agg({"open":"first","high":"max","low":"min","close":"last"})
    day_index=pd.DatetimeIndex(m1.index.floor("D").unique()).sort_values()
    codes=pd.factorize(m1.index.floor("D"),sort=True)[0]
    minute=(m1.index.hour*60+m1.index.minute).to_numpy(int)
    present=np.zeros((len(day_index),1440),dtype=bool)
    present[codes,minute]=True
    day_counts=counts.reindex(day_index).fillna(0).to_numpy(int)
    accepted=day_counts>=threshold
    if not accepted.any():raise RuntimeError("NO_D1_DAYS_PASS_MODAL_COVERAGE")
    missing=(~present[accepted]).sum(axis=0)
    total_missing=int(missing.sum())
    if total_missing:
        doubled=np.r_[missing,missing[:119]]
        window=np.convolve(doubled,np.ones(120,dtype=int),mode="valid")[:1440]
        wstart=int(np.argmax(window));concentration=float(window[wstart]/total_missing)
    else:
        wstart=0;concentration=1.0
    if total_missing and concentration<0.70:
        raise RuntimeError(f"D1_MISSING_MINUTES_NOT_CONCENTRATED_IN_CLOSURE:{concentration:.3f}")
    bars=agg.reindex(day_index)
    bars=bars.loc[accepted,["open","high","low","close"]]
    hist=active.value_counts().sort_index()
    max_ratio=float((bars["high"].rolling(60,min_periods=60).max()/
                     bars["low"].rolling(60,min_periods=60).min()).max())
    audit={"boundary":"UTC 00:00 24h buckets","modal_observed_M1_count":mode,
        "minimum_accepted_count":threshold,"active_utc_days":int(len(active)),
        "accepted_utc_days":int(len(bars)),"rejected_utc_days":int(len(active)-len(bars)),
        "coverage_fraction_modal":mode/1440.0,"missing_minute_total_on_accepted_days":total_missing,
        "missing_minutes_top_120m_concentration":concentration,
        "top_missing_window_utc_start":f"{wstart//60:02d}:{wstart%60:02d}",
        "top_missing_window_utc_end":f"{((wstart+120)%1440)//60:02d}:{((wstart+120)%1440)%60:02d}",
        "active_day_count_histogram":{str(int(k)):int(v) for k,v in hist.sort_values(ascending=False).head(12).items()},
        "max_rolling_60d_high_low_ratio":max_ratio,
        "policy":"Observed M1 only; no fill-forward; UTC D1 proxy; modal session coverage with 1-row tolerance."}
    return bars,audit

def _segments(index, max_gap_hours):
    if len(index)==0:return []
    cuts=np.flatnonzero(np.diff(index.asi8)>pd.Timedelta(hours=max_gap_hours).value)+1
    starts=np.r_[0,cuts]; ends=np.r_[cuts,len(index)]
    return [(int(a),int(b)) for a,b in zip(starts,ends)]

def _pivot_state(df):
    highs,lows,last_hi,last_lo=confirmed_pivots(df)
    n=len(df); hi_i=np.full(n,-1,dtype=int);lo_i=np.full(n,-1,dtype=int)
    hi_v=np.full(n,np.nan);lo_v=np.full(n,np.nan)
    events=[]
    for conf,piv,val in highs:events.append((int(conf),int(piv),float(val),"H"))
    for conf,piv,val in lows:events.append((int(conf),int(piv),float(val),"L"))
    events.sort(key=lambda x:(x[0],x[1],x[3]))
    ch=cl=None;p=0
    for i in range(n):
        while p<len(events) and events[p][0]<=i:
            _,pi,v,k=events[p]
            if k=="H":ch=(pi,v)
            else:cl=(pi,v)
            p+=1
        if ch:hi_i[i],hi_v[i]=ch
        if cl:lo_i[i],lo_v[i]=cl
    return highs,lows,last_hi,last_lo,hi_i,hi_v,lo_i,lo_v,events

def _ema(s,period):
    return s.ewm(span=period,adjust=False,min_periods=1).mean()

def _mf_squeeze_vector(h4):
    c=h4.close.astype(float);h=h4.high.astype(float);l=h4.low.astype(float)
    prev=c.shift(1)
    tr=pd.concat([(h-l),(h-prev).abs(),(l-prev).abs()],axis=1).max(axis=1)
    atr=tr.rolling(14,min_periods=14).mean()
    emas=[_ema(c,p) for p in (5,9,13,21,34)]
    mx=pd.concat(emas,axis=1).max(axis=1);mn=pd.concat(emas,axis=1).min(axis=1)
    squeeze=(mx-mn)<=0.6*atr
    up=(c>mx+0.5*atr)&(emas[0]>emas[1])
    dn=(c<mn-0.5*atr)&(emas[0]<emas[1])
    had=squeeze.rolling(7,min_periods=1).max().fillna(False).astype(bool)
    sig=np.zeros(len(h4),dtype=np.int8)
    u=up.fillna(False).to_numpy();d=dn.fillna(False).to_numpy();hs=had.to_numpy()
    for i in range(119,len(h4)):
        if hs[i] and u[i] and not u[i-1]:sig[i]=1
        elif hs[i] and d[i] and not d[i-1]:sig[i]=-1
    return sig,atr.to_numpy(float)

def _mf_engulf_vector(h4):
    o=h4.open.to_numpy(float);h=h4.high.to_numpy(float);l=h4.low.to_numpy(float);c=h4.close.to_numpy(float)
    sig=np.zeros(len(h4),dtype=np.int8)
    for i in range(1,len(h4)):
        po,pc,ph,pl=o[i-1],c[i-1],h[i-1],l[i-1]
        co,cc,ch,cl=o[i],c[i],h[i],l[i]
        if not (ch>=ph and cl<=pl):continue
        pb,body=abs(pc-po),abs(cc-co);tol=pc*0.0002
        if not (pb>(ph-pl)*0.15 and body>pb*1.1):continue
        if pc<po and cc>co and co<=pc+tol and cc>=po:sig[i]=1
        elif pc>po and cc<co and co>=pc-tol and cc<=po:sig[i]=-1
    return sig

def _nds_signals(m5):
    n=len(m5);o,h,l,c=(m5[k].to_numpy(float) for k in ("open","high","low","close"))
    atr=atr_series(m5).to_numpy(float)
    _,_,last_hi,last_lo,hi_i,hi_v,lo_i,lo_v,events=_pivot_state(m5)
    out={k:[] for k in ("nds_inspired_123_proxy","nds_inspired_flag_proxy","nds_inspired_node_to_node_proxy")}
    # Causal confirmed-pivot 1-2-3. Point 3 must be confirmed before point-2 break.
    seq=[];p=0;emitted=set()
    for i in range(n):
        while p<len(events) and events[p][0]<=i:
            _,pi,v,kind=events[p]
            if seq and seq[-1][3]==kind:
                if (kind=="H" and v>seq[-1][2]) or (kind=="L" and v<seq[-1][2]):seq[-1]=(events[p])
            else:seq.append(events[p])
            if len(seq)>3:seq=seq[-3:]
            p+=1
        if len(seq)==3 and np.isfinite(atr[i]) and atr[i]>0:
            a,b,d=seq;key=(a[1],b[1],d[1])
            if key not in emitted and [a[3],b[3],d[3]]==["L","H","L"] and d[2]>a[2] and c[i]>b[2]:
                out["nds_inspired_123_proxy"].append({"i":i,"direction":1,"stop":d[2]-0.1*atr[i],"atr":atr[i]});emitted.add(key)
            elif key not in emitted and [a[3],b[3],d[3]]==["H","L","H"] and d[2]<a[2] and c[i]<b[2]:
                out["nds_inspired_123_proxy"].append({"i":i,"direction":-1,"stop":d[2]+0.1*atr[i],"atr":atr[i]});emitted.add(key)
    # Flag: 5-bar impulse, 3-10 bar bounded retracement, then close breakout.
    used=set()
    for i in range(20,n):
        if not np.isfinite(atr[i]) or atr[i]<=0:continue
        found=False
        for k in range(3,11):
            s=i-k-5;e=i-k-1
            if s<0:continue
            fh=h[i-k:i];fl=l[i-k:i]
            if len(fh)!=k:continue
            impulse=c[e]-c[s]
            width=float(np.max(fh)-np.min(fl))
            if impulse>=1.5*atr[e] and (c[e]-float(np.min(fl)))<=0.5*impulse and width<=1.0*atr[i] and c[i]>float(np.max(fh)):
                key=(s,e,1)
                if key not in used:out["nds_inspired_flag_proxy"].append({"i":i,"direction":1,"stop":float(np.min(fl))-0.1*atr[i],"atr":atr[i]});used.add(key)
                found=True;break
            if impulse<=-1.5*atr[e] and (float(np.max(fh))-c[e])<=0.5*abs(impulse) and width<=1.0*atr[i] and c[i]<float(np.min(fl)):
                key=(s,e,-1)
                if key not in used:out["nds_inspired_flag_proxy"].append({"i":i,"direction":-1,"stop":float(np.max(fh))+0.1*atr[i],"atr":atr[i]});used.add(key)
                found=True;break
    # Node-to-node: >=2 ATR swing displacement, 38.2-61.8% retrace, then 3-bar reclaim.
    prev_hi=pd.Series(h,index=m5.index).rolling(3,min_periods=3).max().shift(1).to_numpy(float)
    prev_lo=pd.Series(l,index=m5.index).rolling(3,min_periods=3).min().shift(1).to_numpy(float)
    for i in range(n):
        if not np.isfinite(atr[i]) or atr[i]<=0:continue
        if hi_i[i]>=0 and lo_i[i]>=0 and hi_i[i]>lo_i[i] and hi_v[i]>lo_v[i]:
            disp=hi_v[i]-lo_v[i];ret=(hi_v[i]-c[i])/disp
            if disp>=2*atr[i] and 0.382<=ret<=0.618 and c[i]>prev_hi[i]:
                out["nds_inspired_node_to_node_proxy"].append({"i":i,"direction":1,"stop":lo_v[i]-0.1*atr[i],"atr":atr[i]})
        if hi_i[i]>=0 and lo_i[i]>=0 and lo_i[i]>hi_i[i] and hi_v[i]>lo_v[i]:
            disp=hi_v[i]-lo_v[i];ret=(c[i]-lo_v[i])/disp
            if disp>=2*atr[i] and 0.382<=ret<=0.618 and c[i]<prev_lo[i]:
                out["nds_inspired_node_to_node_proxy"].append({"i":i,"direction":-1,"stop":hi_v[i]+0.1*atr[i],"atr":atr[i]})
    return out

def _signals(m1,m5,h4,d1):
    signals=[];counts={}
    # MetaFibo public source: process H4 segments independently; D1 data is causal.
    h4_records_all=_bar_records(h4,pd.Timedelta(hours=4))
    d1_records_all=_bar_records(d1,pd.Timedelta(days=1))
    h4_ends=pd.DatetimeIndex([x["timestamp"] for x in h4_records_all])
    d1_ends=pd.DatetimeIndex([x["timestamp"] for x in d1_records_all])
    meta_count=0
    meta_diag={"zone_setups":0,"buy_bar_found":0,"target_available":0,"target_missing":0,
        "buy_bar_just_confirmed":0,"causal_wrapper_emitted":0}
    for a,b in _segments(h4.index,96):
        hs=h4_records_all[a:b];hidx=h4_ends[a:b]
        if len(hs)<112:continue
        # D1 bars available by each H4 confirmation; no future daily candle is passed.
        for i in range(111,len(hs)):
            dpos=np.searchsorted(d1_ends.asi8,hidx[i].value,side="right")-1
            if dpos<20:continue
            daily_prefix=d1_records_all[:dpos+1]
            intraday_prefix=hs[:i+1]
            raw_setup=mf_setup(intraday_prefix,daily_prefix)
            if not raw_setup:continue
            meta_diag["zone_setups"]+=1
            if raw_setup["buy_bar"] is not None:meta_diag["buy_bar_found"]+=1
            if raw_setup["target"] is not None:meta_diag["target_available"]+=1
            else:meta_diag["target_missing"]+=1
            if raw_setup["buy_bar"] is None or raw_setup["target"] is None:continue
            if raw_setup["buy_timestamp"]!=intraday_prefix[-2].get("timestamp"):continue
            meta_diag["buy_bar_just_confirmed"]+=1
            setup=mf_causal_entry_signal(intraday_prefix,daily_prefix)
            if not setup:continue
            meta_diag["causal_wrapper_emitted"]+=1
            close_ts=setup["confirmation_timestamp"]
            meta_count+=1
            atr=float(np.mean([x["high"]-x["low"] for x in hs[max(0,i-29):i+1]]))
            signals.append({"family":"metafibo_public_source_long","target_r":0.0,"signal_time":setup["event_timestamp"],
                "signal_close_time":close_ts,"direction":1,"stop":float(setup["stop"]),
                "atr":atr,"source_target":float(setup["target"]),"source":"public_mf_zone_mf_tp"})
    counts["metafibo_public_source_long"]=meta_count
    counts["metafibo_diagnostics"]=meta_diag

    # MF Squeeze and MF Engulfing: source-faithful H4 alert logic, execution proxy.
    sq, sq_atr=_mf_squeeze_vector(h4)
    eg=_mf_engulf_vector(h4)
    _,_,h4_hi,h4_lo=confirmed_pivots(h4)
    for i,direction in enumerate(sq):
        if direction and np.isfinite(sq_atr[i]) and sq_atr[i]>0:
            stop=(h4_lo[i]-0.1*sq_atr[i]) if direction==1 else (h4_hi[i]+0.1*sq_atr[i])
            if np.isfinite(stop):
                signals.append({"family":"mf_squeeze_h4_proxy","target_r":None,"signal_time":h4.index[i],
                    "signal_close_time":h4.index[i]+pd.Timedelta(hours=4),"direction":int(direction),
                    "stop":float(stop),"atr":float(sq_atr[i]),"source_target":None,"source":"public_mf_squeeze"})
    for i,direction in enumerate(eg):
        if direction:
            # Pattern invalidation is the engulfing candle's opposite extreme.
            atr=float(sq_atr[i]) if np.isfinite(sq_atr[i]) and sq_atr[i]>0 else np.nan
            if not np.isfinite(atr):continue
            stop=(float(h4.low.iloc[i])-0.1*atr) if direction==1 else (float(h4.high.iloc[i])+0.1*atr)
            signals.append({"family":"mf_engulfing_h4_proxy","target_r":None,"signal_time":h4.index[i],
                "signal_close_time":h4.index[i]+pd.Timedelta(hours=4),"direction":int(direction),
                "stop":stop,"atr":atr,"source_target":None,"source":"public_mf_engulfing"})
    counts["mf_squeeze_h4_proxy"]=int(np.count_nonzero(sq))
    counts["mf_engulfing_h4_proxy"]=int(np.count_nonzero(eg))

    # NDS-inspired proxies: exact original NDS text/rules were not recoverable.
    nds=_nds_signals(m5)
    for family,rows in nds.items():
        for x in rows:
            i=x["i"]
            signals.append({"family":family,"target_r":None,"signal_time":m5.index[i],
                "signal_close_time":m5.index[i]+pd.Timedelta(minutes=5),"direction":x["direction"],
                "stop":float(x["stop"]),"atr":float(x["atr"]),"source_target":None,"source":"nds_inspired_proxy"})
        counts[family]=len(rows)
    return signals,counts

def _metrics(trades,families):
    rows=[]
    for family,targets in families.items():
        for target in targets:
            for split in SPLITS:
                g=[x for x in trades if x["family"]==family and x["target_r"]==target and x["split"]==split]
                r=np.asarray([x["pnl_r"] for x in g],float)
                if len(r):
                    eq=np.cumsum(r);peak=np.maximum.accumulate(np.r_[0.0,eq]);dd=peak[1:]-eq
                    gains=r[r>0].sum();loss=-r[r<0].sum()
                    pf=float(gains/loss) if loss>0 else (float("inf") if gains>0 else None)
                    wr=float((r>0).mean());mean=float(r.mean());med=float(np.median(r));mdd=float(dd.max())
                else:pf=None;wr=mean=med=mdd=None
                rows.append({"split":split,"family":family,"target_r":target,"trades":len(r),
                    "win_rate":wr,"mean_r":mean,"median_r":med,"profit_factor":pf,
                    "max_drawdown_r":mdd,"total_r":float(r.sum()) if len(r) else 0.0})
    return pd.DataFrame(rows)

def _execute(m1,signals,family,target,split):
    start,end=SPLITS[split]
    idx=m1.index
    o,h,l,c=(m1[k].to_numpy(float) for k in ("open","high","low","close"))
    local=idx.tz_convert(NY)
    days=np.asarray(local.date)
    eod_map={}
    for day in set(days):
        eod=pd.Timestamp(day).tz_localize(NY)+pd.Timedelta(hours=16)
        eod_map[day]=int(idx.searchsorted(eod.tz_convert("UTC"),side="left")-1)
    trades=[];last_exit=-1;daily_n={};daily_r={}
    for s in sorted(signals,key=lambda x:x["signal_close_time"]):
        if s["family"]!=family:continue
        close_ts=pd.Timestamp(s["signal_close_time"])
        # Entry is the first observed M1 bar at/after the confirmed signal close.
        entry_idx=int(idx.searchsorted(close_ts,side="left"))
        if entry_idx<=0 or entry_idx>=len(idx):continue
        entry_time=idx[entry_idx]
        if entry_time.tz_convert("UTC")<pd.Timestamp(start,tz="UTC") or entry_time.tz_convert("UTC")>=pd.Timestamp(end,tz="UTC")+pd.Timedelta(days=1):continue
        lt=entry_time.tz_convert(NY);hour=lt.hour
        if not (2<=hour<5 or 7<=hour<10):continue
        day=lt.date();eod_idx=eod_map.get(day,-1)
        if eod_idx<entry_idx or entry_idx<=last_exit:continue
        if daily_n.get(day,0)>=2 or daily_r.get(day,0.0)<=-2.0:continue
        confirm_idx=entry_idx-1
        if idx[confirm_idx]+pd.Timedelta(minutes=1)!=entry_time:continue
        stop=float(s["stop"]);atr=float(s["atr"]);direction=int(s["direction"])
        entry=float(o[entry_idx])
        risk=abs(entry-stop)
        if not np.isfinite(risk+atr) or atr<=0 or risk<0.5*atr or risk>2.0*atr:continue
        if direction==1 and not stop<entry:continue
        if direction==-1 and not stop>entry:continue
        if target==0.0:
            target_price=float(s["source_target"])
            if direction==1 and not target_price>entry:continue
            if direction==-1 and not target_price<entry:continue
        else:
            target_price=entry+direction*float(target)*risk
        local_bars=[]
        for j in range(confirm_idx,eod_idx+1):
            bo,bh,bl,bc=o[j],h[j],l[j],c[j]
            local_bars.append({"bid_open":bo,"bid_high":bh,"bid_low":bl,"bid_close":bc,
                "ask_open":bo,"ask_high":bh,"ask_low":bl,"ask_close":bc})
        if len(local_bars)<2:continue
        sig=Signal(event_key=f"{family}|{close_ts.isoformat()}|{direction}",confirmation_bar=0,side="long" if direction==1 else "short",
            stop=stop,target=target_price,expiry_bar=len(local_bars)-1)
        result=simulate_trade(local_bars,sig,tick_size=0.01,entry_slippage_ticks=0,stop_slippage_ticks=0,time_exit_slippage_ticks=0)
        if result is None:continue
        exit_idx=confirm_idx+int(result["exit_bar"])
        row={"family":family,"target_r":float(target),"split":split,"signal_time_utc":pd.Timestamp(s["signal_time"]).isoformat(),
            "signal_close_time_utc":close_ts.isoformat(),"entry_time_utc":entry_time.isoformat(),
            "exit_time_utc":idx[exit_idx].isoformat(),"new_york_day":str(day),"direction":direction,
            "entry_price":float(result["entry"]),"exit_price":float(result["exit"]),"stop_price":stop,
            "target_price":target_price,"risk_price":float(result["risk_points"]),"pnl_r":float(result["pnl_r"]),
            "exit_reason":result["reason"],"risk_atr":risk/atr,"entry_quote_side":result["entry_quote_side"],
            "exit_quote_side":result["exit_quote_side"],"engine":"G4_v3_zero_spread_bid_ask_proxy"}
        trades.append(row);last_exit=exit_idx;daily_n[day]=daily_n.get(day,0)+1;daily_r[day]=daily_r.get(day,0.0)+row["pnl_r"]
    return trades


def _trade_qa(trades):
    violations=[]
    if not trades:return {"trades":0,"violations":[]}
    d=pd.DataFrame(trades).copy()
    for col in ("signal_close_time_utc","entry_time_utc","exit_time_utc"):
        d[col]=pd.to_datetime(d[col],utc=True)
    if (d.entry_time_utc<d.signal_close_time_utc).any():violations.append("ENTRY_BEFORE_CONFIRMATION")
    if (d.exit_time_utc<d.entry_time_utc).any():violations.append("EXIT_BEFORE_ENTRY")
    if (~d.risk_atr.between(0.5,2.0)).any():violations.append("RISK_ATR_OUT_OF_RANGE")
    if (d.pnl_r.isna()|~np.isfinite(d.pnl_r)).any():violations.append("NONFINITE_PNL")
    if d.duplicated(["family","target_r","split","signal_close_time_utc","direction"]).any():violations.append("DUPLICATE_SIGNAL_TRADE")
    local_entry=d.entry_time_utc.dt.tz_convert(NY)
    session=((local_entry.dt.hour>=2)&(local_entry.dt.hour<5))|((local_entry.dt.hour>=7)&(local_entry.dt.hour<10))
    if not session.all():violations.append("ENTRY_OUTSIDE_SESSION")
    local_exit=d.exit_time_utc.dt.tz_convert(NY)
    if (local_exit.dt.hour>16).any()|((local_exit.dt.hour==16)&(local_exit.dt.minute>0)).any():violations.append("EXIT_AFTER_1600_NY")
    for (fam,target,split),g in d.sort_values("entry_time_utc").groupby(["family","target_r","split"]):
        if (g.entry_time_utc.iloc[1:].to_numpy()<=g.exit_time_utc.iloc[:-1].to_numpy()).any():
            violations.append(f"OVERLAP:{fam}:{target}:{split}")
        daily=g.groupby("new_york_day").pnl_r.agg(["sum","count"])
        if (daily["count"]>2).any():violations.append(f"DAILY_TRADE_LIMIT:{fam}:{target}:{split}")
        # A -2R daily stop blocks subsequent entries; a gap-through fill can
        # legitimately make realized daily loss worse than -2R.
        for day,day_trades in g.groupby("new_york_day"):
            cum=0.0;halted=False
            for row in day_trades.sort_values("entry_time_utc").itertuples(index=False):
                if halted:violations.append(f"TRADE_AFTER_DAILY_STOP:{fam}:{target}:{split}:{day}")
                cum+=float(row.pnl_r)
                if cum<=-2.0:halted=True
    return {"trades":len(d),"violations":sorted(set(violations)),
            "daily_loss_breach_days":int((d.groupby(["family","target_r","split","new_york_day"]).pnl_r.sum()<-2.0).sum()),
            "worst_daily_R":float(d.groupby(["family","target_r","split","new_york_day"]).pnl_r.sum().min())}

def run(source:Path,out:Path):
    out.mkdir(parents=True,exist_ok=True)
    m1,audit=load_source(source)
    m5=resample(m1,"5min");h4=resample(m1,"4h");d1,d1_audit=_resample_daily_utc_modal(m1)
    max_m5_gap=float(m5.index.to_series().diff().dt.total_seconds().div(3600).max()) if len(m5)>1 else 0.0
    max_h4_gap=float(h4.index.to_series().diff().dt.total_seconds().div(3600).max()) if len(h4)>1 else 0.0
    max_d1_gap=float(d1.index.to_series().diff().dt.total_seconds().div(3600).max()) if len(d1)>1 else 0.0
    if max_m5_gap>96 or max_h4_gap>96 or max_d1_gap>120:
        raise RuntimeError(f"NONCONTIGUOUS_WARMUP_GAP m5={max_m5_gap}h h4={max_h4_gap}h d1={max_d1_gap}h")
    signals,counts=_signals(m1,m5,h4,d1)
    family_targets={k:tuple(v) for k,v in FAMILIES.items()}
    # The source-defined MetaFibo target is a single source target; zero is a sentinel, not 0R.
    for fam in FAMILIES:
        targets=family_targets[fam]
        for target in targets:
            for split in SPLITS:
                pass
    trades=[]
    for family,targets in family_targets.items():
        for target in targets:
            for split in SPLITS:
                trades.extend(_execute(m1,signals,family,target,split))
    td=pd.DataFrame(trades)
    if td.empty:
        td=pd.DataFrame(columns=["family","target_r","split","new_york_day","pnl_r","risk_price","signal_time_utc","signal_close_time_utc","entry_time_utc","exit_time_utc"])
    metrics=_metrics(trades,family_targets)
    td.to_csv(out/"trades.csv",index=False);metrics.to_csv(out/"metrics.csv",index=False)
    qa=_trade_qa(trades)
    qa.update({"entry_after_confirmation":True,"quote_sides":"G4 v3 Ask long entry/Bid long exit; Bid short entry/Ask short exit; Ask reconstructed equal to Bid",
        "zero_spread_base":True,"daily_limits":"max 2 trades; block future entries once cumulative daily PnL <= -2R; a gap-through fill may breach -2R","sessions":"02-05 and 07-10 America/New_York","eod":"16:00 America/New_York",
        "risk_atr":"0.5-2.0","stop_first":True})
    if qa["violations"]:raise RuntimeError("META_NDS_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    result={"status":"COMPLETED_EXPLORATORY_METAFIBO_NDS_PROXY","experiment_id":"PA-MF-NDS-EXP0001",
        "source_archive_sha256_expected":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
        "data":{"months":108,"period":"2016-01..2024-12","side":"BID_ONLY","m1_rows":len(m1),"m5_bars":len(m5),"h4_bars":len(h4),"d1_bars":len(d1),"max_m5_gap_hours":max_m5_gap,"max_h4_gap_hours":max_h4_gap,"max_d1_gap_hours":max_d1_gap,"d1_construction_audit":d1_audit},
        "source_audit":{k:v for k,v in audit.items() if k!="files"},"signal_counts":counts,
        "families":family_targets,"meta_fibo_source":"public visible mfbZone/mfbTP; unchanged source port; app XAUUSD status coming soon",
        "mf_squeeze_engulfing":"public Binance BASEUSDT indicator rules transferred to XAUUSD as H4 proxies; not complete source strategies",
        "nds":"original source/rule text not recovered; three explicit NDS-inspired proxies only, not source-faithful NDS",
        "engine":"G4 execution v3; zero-spread BID/ASK reconstruction; no historical Ask OHLC",
        "lockbox_used":False,"news_exclusion":False,"costs_included":False,"trade_qa":qa,
        "limitations":["The 142-month BID/ASK Parquet branch required by the archived MetaFibo workflow is absent from the current repository.",
        "Current test uses the available 188-month BID-only archive, restricted to 108 months 2016-2024.",
        "Ask is reconstructed equal to Bid for the base run; fixed 26/62-point cost stress is applied separately.",
        "MF Squeeze/Engulfing source alerts were designed for Binance BASEUSDT, not XAUUSD.",
        "NDS source text is unavailable; proxies must not be represented as the original NDS method.",
        "G4 v3 is a single-trade execution component; portfolio sequencing is implemented in this runner and still needs independent audit.",
        "No profitability claim; no Lockbox use."]}
    (out/"audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

def self_test():
    # Validate exact public-source detector parity against the vectorized H4 implementations.
    idx=pd.date_range("2024-01-01",periods=500,freq="4h",tz="UTC")
    x=np.arange(500);base=2000+0.15*x+2*np.sin(x/7)+0.5*np.sin(x/2)
    h4=pd.DataFrame({"open":base-0.2,"high":base+0.8,"low":base-0.8,"close":base},index=idx)
    sq,atr=_mf_squeeze_vector(h4);eg=_mf_engulf_vector(h4)
    rec=_bar_records(h4,pd.Timedelta(hours=4))
    for i in range(120,len(h4),17):
        s=mf_squeeze_signal(rec[:i+1],index=i)
        expected=0 if not s or s["type"] not in ("bull","bear") else (1 if s["type"]=="bull" else -1)
        assert int(sq[i])==expected,("SQUEEZE_PARITY",i,int(sq[i]),expected)
    for i in range(1,len(h4),13):
        e=mf_engulfing_signal(rec[:i+1],index=i)
        expected=0 if not e else (1 if e["type"]=="bull" else -1)
        assert int(eg[i])==expected,("ENGULF_PARITY",i,int(eg[i]),expected)
    assert len(FAMILIES)==6
    print("SELF_TEST_PASS_METAFIBO_NDS_PROXY")

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true")
    a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out)
        print(json.dumps({"status":r["status"],"signal_counts":r["signal_counts"],"trades":r["trade_qa"]["trades"]},indent=2))

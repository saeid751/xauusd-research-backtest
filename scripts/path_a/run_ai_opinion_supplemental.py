#!/usr/bin/env python3
"""Supplemental, causal tests for unrepresented XAUUSD price-action opinions.

All rules are explicit proxies. This is not a faithful reproduction of discretionary
Elliott/ICT/Harmonic/volume-profile trading. M5 signals, next-observed M1 execution.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.path_a.run_independent_hypothesis_screen import load_source, resample, SPLITS
from scripts.path_a.run_brooks_price_action_study import (
    TARGETS_R, atr_series, confirmed_pivots, simulate_candidate, summarize
)
from scripts.path_a.run_price_action_portfolio_screen import validate_trades

EXPECTED_SHA256 = "adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"
NY = ZoneInfo("America/New_York")
FAMILIES = (
    "op_judas_sweep_reclaim",
    "op_vwap_tick_activity_reversion",
    "op_fibonacci_618_786_continuation",
    "op_harmonic_gartley",
    "op_harmonic_bat",
    "op_three_line_break_proxy",
    "op_mtf_structure_continuation",
    "op_pin_engulfing_keylevel",
    "op_atr_squeeze_breakout",
    "op_causal_motif_knn",
    "op_ict_sweep_bos_fvg_retest",
)

def load_tick_volume(source: Path, m1: pd.DataFrame) -> pd.Series:
    frames = []
    for year in range(2016, 2025):
        for month in range(1, 13):
            p = source / f"M1_{year}_{month:02d}.csv"
            d = pd.read_csv(p, usecols=["time", "tick_volume"])
            t = pd.to_numeric(d.time, errors="coerce")
            v = pd.to_numeric(d.tick_volume, errors="coerce")
            if t.isna().any() or v.isna().any() or (v < 0).any():
                raise ValueError(f"INVALID_TICK_VOLUME:{p.name}")
            frames.append(pd.Series(v.to_numpy(float),
                index=pd.to_datetime(t, unit="s", utc=True), name="tick_volume"))
    vol = pd.concat(frames).sort_index()
    if vol.index.has_duplicates:
        grouped = vol.groupby(level=0)
        if (grouped.nunique() > 1).any():
            raise ValueError("CONFLICTING_DUPLICATE_TICK_VOLUME")
        vol = vol[~vol.index.duplicated(keep="first")]
    if not vol.index.equals(m1.index):
        raise ValueError("TICK_VOLUME_TIMESTAMP_ALIGNMENT_FAILED")
    return vol

def complete_tf_with_volume(m1: pd.DataFrame, rule: str, expected: int) -> pd.DataFrame:
    out = resample(m1, rule)
    vol = m1["tick_volume"].resample(rule, origin="epoch", label="left", closed="left").sum()
    count = m1["close"].resample(rule, origin="epoch", label="left", closed="left").count()
    out["tick_volume"] = vol.reindex(out.index)
    if (count.reindex(out.index) != expected).any():
        raise ValueError(f"INCOMPLETE_BUCKETS:{rule}")
    return out

def pivot_state(d: pd.DataFrame):
    highs, lows, last_hi, last_lo = confirmed_pivots(d)
    n = len(d)
    hi_idx = np.full(n, -1, dtype=int); lo_idx = np.full(n, -1, dtype=int)
    hi_val = np.full(n, np.nan); lo_val = np.full(n, np.nan)
    events = []
    for conf, piv, val in highs:
        events.append((int(conf), int(piv), float(val), "H"))
    for conf, piv, val in lows:
        events.append((int(conf), int(piv), float(val), "L"))
    events.sort(key=lambda x: (x[0], x[1], x[3]))
    cur_hi = cur_lo = None
    p = 0
    for i in range(n):
        while p < len(events) and events[p][0] <= i:
            _, piv, val, kind = events[p]
            if kind == "H": cur_hi = (piv, val)
            else: cur_lo = (piv, val)
            p += 1
        if cur_hi:
            hi_idx[i], hi_val[i] = cur_hi
        if cur_lo:
            lo_idx[i], lo_val[i] = cur_lo
    return highs, lows, last_hi, last_lo, hi_idx, hi_val, lo_idx, lo_val, events

def align_completed(source_index, duration, target_close_ns):
    available = (source_index + duration).asi8
    return np.searchsorted(available, target_close_ns, side="right") - 1

def build_signals(m1: pd.DataFrame, m5: pd.DataFrame, m15: pd.DataFrame, h1: pd.DataFrame):
    required = {"open", "high", "low", "close", "tick_volume"}
    if not required.issubset(m1.columns) or not required.issubset(m5.columns):
        raise ValueError("OHLC_AND_TICK_VOLUME_REQUIRED")
    if any(d.index.has_duplicates or not d.index.is_monotonic_increasing for d in (m1,m5,m15,h1)):
        raise ValueError("NON_MONOTONIC_OR_DUPLICATE_INDEX")
    idx = m5.index
    n = len(m5)
    o,h,l,c = (m5[k].to_numpy(float) for k in ("open","high","low","close"))
    atr = atr_series(m5).to_numpy(float)
    m5_end = (idx + pd.Timedelta(minutes=5)).asi8
    hpos = align_completed(h1.index, pd.Timedelta(hours=1), m5_end)
    mpos = align_completed(m15.index, pd.Timedelta(minutes=15), m5_end)
    h1e20 = h1.close.ewm(span=20,adjust=False,min_periods=20).mean().to_numpy(float)
    h1e50 = h1.close.ewm(span=50,adjust=False,min_periods=50).mean().to_numpy(float)
    m15e20 = m15.close.ewm(span=20,adjust=False,min_periods=20).mean().to_numpy(float)
    m15e50 = m15.close.ewm(span=50,adjust=False,min_periods=50).mean().to_numpy(float)
    htrend = np.zeros(n,dtype=np.int8)
    mtrend = np.zeros(n,dtype=np.int8)
    valid_h = hpos >= 1
    valid_m = mpos >= 1
    htrend[valid_h & (h1e20[np.maximum(hpos,0)] > h1e50[np.maximum(hpos,0)])] = 1
    htrend[valid_h & (h1e20[np.maximum(hpos,0)] < h1e50[np.maximum(hpos,0)])] = -1
    mtrend[valid_m & (m15e20[np.maximum(mpos,0)] > m15e50[np.maximum(mpos,0)])] = 1
    mtrend[valid_m & (m15e20[np.maximum(mpos,0)] < m15e50[np.maximum(mpos,0)])] = -1
    _,_,m5_hi,m5_lo,m5_hi_i,m5_hi_v,m5_lo_i,m5_lo_v,piv_events = pivot_state(m5)
    _,_,m15_hi,m15_lo,m15_hi_i,m15_hi_v,m15_lo_i,m15_lo_v,_ = pivot_state(m15)
    map_hi_i = np.where(valid_m, m15_hi_i[np.maximum(mpos,0)], -1)
    map_lo_i = np.where(valid_m, m15_lo_i[np.maximum(mpos,0)], -1)
    map_hi_v = np.where(valid_m, m15_hi_v[np.maximum(mpos,0)], np.nan)
    map_lo_v = np.where(valid_m, m15_lo_v[np.maximum(mpos,0)], np.nan)
    out = {f: np.zeros(n,dtype=np.int8) for f in FAMILIES}
    stop_override = {}
    audit = {"m5_bars":n,"families":list(FAMILIES),"signals_by_family":{}}
    prior_hi = pd.Series(h,index=idx).rolling(20,min_periods=20).max().shift(1).to_numpy(float)
    prior_lo = pd.Series(l,index=idx).rolling(20,min_periods=20).min().shift(1).to_numpy(float)
    prev3_hi = pd.Series(h,index=idx).rolling(3,min_periods=3).max().shift(1).to_numpy(float)
    prev3_lo = pd.Series(l,index=idx).rolling(3,min_periods=3).min().shift(1).to_numpy(float)
    local = idx.tz_convert(NY)
    local_dates = np.asarray(local.date)

    # 1) Judas swing: sweep and reclaim of the completed 00:00-02:00 NY range
    # during London (02-05) or NY AM (07-10), with DST-aware local timestamps.
    for day in sorted(set(local_dates)):
        day_ix = np.flatnonzero(local_dates == day)
        times = local[day_ix]
        asia = day_ix[(times.hour >= 0) & (times.hour < 2)]
        if len(asia) < 20: continue
        ah = float(np.max(h[asia])); al = float(np.min(l[asia]))
        used = set()
        for i in day_ix:
            hour = local[i].hour
            if not (2 <= hour < 5 or 7 <= hour < 10): continue
            if not np.isfinite(atr[i]) or atr[i] <= 0: continue
            if "L" not in used and l[i] < al - 0.10*atr[i] and c[i] > al:
                out["op_judas_sweep_reclaim"][i] = 1
                stop_override[("op_judas_sweep_reclaim",i)] = float(l[i]-0.10*atr[i])
                used.add("L")
            elif "H" not in used and h[i] > ah + 0.10*atr[i] and c[i] < ah:
                out["op_judas_sweep_reclaim"][i] = -1
                stop_override[("op_judas_sweep_reclaim",i)] = float(h[i]+0.10*atr[i])
                used.add("H")

    # 2) Anchored VWAP using broker tick_volume only (activity proxy, not traded volume).
    typical = (m1.high+m1.low+m1.close)/3.0
    dates = np.asarray(m1.index.tz_convert(NY).date)
    pv = typical.to_numpy(float)*m1.tick_volume.to_numpy(float)
    vv = m1.tick_volume.to_numpy(float)
    cum_pv = pd.Series(pv,index=m1.index).groupby(dates).cumsum()
    cum_v = pd.Series(vv,index=m1.index).groupby(dates).cumsum().replace(0,np.nan)
    vwap_m1 = cum_pv/cum_v
    vwap_m5 = vwap_m1.resample("5min",origin="epoch",label="left",closed="left").last().reindex(idx).to_numpy(float)
    z = (c-vwap_m5)/atr
    for i in range(2,n):
        if not np.isfinite(z[i-1]+z[i]) or not np.isfinite(atr[i]) or atr[i] <= 0: continue
        if z[i-1] < -1.5 and z[i] > z[i-1] and c[i] > c[i-1]:
            out["op_vwap_tick_activity_reversion"][i] = 1
        elif z[i-1] > 1.5 and z[i] < z[i-1] and c[i] < c[i-1]:
            out["op_vwap_tick_activity_reversion"][i] = -1

    # 3) Fibonacci 61.8%-78.6% pullback in the direction of a completed M15 swing
    # and H1 trend; the M5 trigger is a close beyond the prior 3-bar extreme.
    for i in range(n):
        if not valid_m[i] or not np.isfinite(atr[i]) or atr[i] <= 0: continue
        hi_i,lo_i,hi_v,lo_v = map_hi_i[i],map_lo_i[i],map_hi_v[i],map_lo_v[i]
        if hi_i < 0 or lo_i < 0 or not np.isfinite(hi_v+lo_v) or hi_v <= lo_v: continue
        span = hi_v-lo_v
        if hi_i > lo_i and htrend[i] == 1:
            retr = (hi_v-c[i])/span
            if 0.618 <= retr <= 0.786 and c[i] > prev3_hi[i]:
                out["op_fibonacci_618_786_continuation"][i] = 1
        elif lo_i > hi_i and htrend[i] == -1:
            retr = (c[i]-lo_v)/span
            if 0.618 <= retr <= 0.786 and c[i] < prev3_lo[i]:
                out["op_fibonacci_618_786_continuation"][i] = -1

    # 4-5) Harmonic Gartley/Bat. A pattern is signalled only when the D pivot
    # is confirmed (right=2 bars later); all X-A-B-C-D pivots are past-only.
    def harmonic_match(seq, kind):
        typ=[x[3] for x in seq]
        if typ not in (["L","H","L","H","L"],["H","L","H","L","H"]): return 0
        x,a,b,cc,d=[x[2] for x in seq]
        xa=abs(a-x); ab=abs(a-b); bc=abs(cc-b); cd=abs(cc-d); ad=abs(a-d)
        if min(xa,ab,bc,cd,ad) <= 0: return 0
        r1,r2,r3,r4=ab/xa,bc/ab,cd/bc,ad/xa
        if kind=="gartley":
            ok=abs(r1-.618)<=.08 and .382<=r2<=.886 and 1.272<=r3<=1.618 and abs(r4-.786)<=.08
        else:
            ok=.382<=r1<=.50 and .382<=r2<=.886 and 1.618<=r3<=2.618 and abs(r4-.886)<=.08
        if not ok: return 0
        return 1 if typ[0]=="L" else -1
    events=[]
    for conf,piv,val in _pivot_events(m5):
        events.append((conf,piv,val,"H"))
    for conf,piv,val in _pivot_events(m5,low=True):
        events.append((conf,piv,val,"L"))
    events.sort(key=lambda x:(x[0],x[1],x[3]))
    seq=[]
    for conf,piv,val,kind in events:
        if seq and seq[-1][3]==kind:
            if (kind=="H" and val>seq[-1][2]) or (kind=="L" and val<seq[-1][2]):
                seq[-1]=(conf,piv,val,kind)
        else:
            seq.append((conf,piv,val,kind))
        if len(seq)>5: seq=seq[-5:]
        if len(seq)==5 and conf<n and np.isfinite(atr[conf]) and atr[conf]>0:
            for family,kind_name in (("op_harmonic_gartley","gartley"),("op_harmonic_bat","bat")):
                direction=harmonic_match(seq,kind_name)
                if direction:
                    out[family][conf]=direction
                    dprice=seq[-1][2]
                    stop_override[(family,conf)] = float(dprice-direction*0.10*atr[conf])

    # 6) Three-line-break-style close breakout proxy: three-bar rolling line
    # boundary, explicitly not a native chart-construction replication.
    for i in range(n):
        if htrend[i] == 1 and np.isfinite(prev3_hi[i]) and c[i] > prev3_hi[i]:
            out["op_three_line_break_proxy"][i] = 1
        elif htrend[i] == -1 and np.isfinite(prev3_lo[i]) and c[i] < prev3_lo[i]:
            out["op_three_line_break_proxy"][i] = -1

    # 7) MTF continuation: completed H1/M15 trend alignment, pullback to M15 EMA20,
    # then M5 close-confirmed break of prior 3-bar high/low.
    m15ema20_aligned = np.where(valid_m,m15e20[np.maximum(mpos,0)],np.nan)
    for i in range(n):
        if not np.isfinite(atr[i]) or atr[i]<=0 or not np.isfinite(m15ema20_aligned[i]): continue
        if htrend[i]==1 and mtrend[i]==1 and abs(l[i]-m15ema20_aligned[i])<=0.5*atr[i] and c[i]>prev3_hi[i]:
            out["op_mtf_structure_continuation"][i]=1
        elif htrend[i]==-1 and mtrend[i]==-1 and abs(h[i]-m15ema20_aligned[i])<=0.5*atr[i] and c[i]<prev3_lo[i]:
            out["op_mtf_structure_continuation"][i]=-1

    # 8) Pin/engulfing only at a confirmed M15 swing level and in H1 direction.
    body=np.maximum(np.abs(c-o),1e-12)
    lower=np.minimum(o,c)-l
    upper=h-np.maximum(o,c)
    rng=np.maximum(h-l,1e-12)
    prev_o=np.r_[np.nan,o[:-1]]; prev_c=np.r_[np.nan,c[:-1]]
    bull_eng=(c>o)&(prev_c<prev_o)&(o<=prev_c)&(c>=prev_o)
    bear_eng=(c<o)&(prev_c>prev_o)&(o>=prev_c)&(c<=prev_o)
    bull_pin=(lower>=2*body)&((h-c)/rng<=0.25)
    bear_pin=(upper>=2*body)&((c-l)/rng<=0.25)
    near_low=np.isfinite(map_lo_v)&(np.abs(l-map_lo_v)<=0.25*atr)
    near_high=np.isfinite(map_hi_v)&(np.abs(h-map_hi_v)<=0.25*atr)
    out["op_pin_engulfing_keylevel"][(bull_pin|bull_eng)&near_low&(htrend==1)]=1
    out["op_pin_engulfing_keylevel"][(bear_pin|bear_eng)&near_high&(htrend==-1)]=-1

    # 9) ATR/Bollinger squeeze then expansion breakout, with rolling thresholds
    # shifted one bar to avoid using the current observation in its own cutoff.
    mid=pd.Series(c,index=idx).rolling(20,min_periods=20).mean()
    sd=pd.Series(c,index=idx).rolling(20,min_periods=20).std(ddof=0)
    width=(4*sd/mid.replace(0,np.nan))
    q20=width.rolling(200,min_periods=100).quantile(.20).shift(1)
    prev_width=width.shift(1)
    expanding=width>prev_width*1.10
    squeeze=prev_width<q20
    squeeze_arr = squeeze.fillna(False).to_numpy(dtype=bool)
    expanding_arr = expanding.fillna(False).to_numpy(dtype=bool)
    out["op_atr_squeeze_breakout"][(squeeze_arr & expanding_arr) & (c>prior_hi) & (htrend==1)]=1
    out["op_atr_squeeze_breakout"][(squeeze_arr & expanding_arr) & (c<prior_lo) & (htrend==-1)]=-1

    # 10) Causal shape-first motif KNN. Every 10th M5 bar compares a five-return
    # normalized shape only with historical motifs whose 5-bar outcome is complete.
    # Fixed 300-motif lookback, k=10, min 70% directional agreement.
    logc=np.log(np.maximum(c,1e-12))
    rets=np.diff(logc,prepend=np.nan)
    norm=np.where(np.isfinite(atr)&(atr>0),atr/np.maximum(c,1e-12),np.nan)
    feat=np.full((n,5),np.nan)
    for i in range(5,n):
        feat[i]=rets[i-4:i+1]/norm[i]
    for i in range(1000,n,10):
        cur=feat[i]
        if not np.isfinite(cur).all(): continue
        hist=np.arange(max(10,i-3000),i-5,10,dtype=int)
        hist=hist[np.isfinite(feat[hist]).all(axis=1)]
        if len(hist)<30: continue
        dist=np.sqrt(np.sum((feat[hist]-cur)**2,axis=1))
        order=np.argsort(dist)[:10]
        near=hist[order]
        future=(c[near+5]-c[near])/np.maximum(atr[near],1e-12)
        if not np.isfinite(future).all(): continue
        avg=float(np.mean(future))
        agree=float(np.mean(future>0)) if avg>0 else float(np.mean(future<0))
        if avg>=0.30 and agree>=0.70: out["op_causal_motif_knn"][i]=1
        elif avg<=-0.30 and agree>=0.70: out["op_causal_motif_knn"][i]=-1

    # 11) ICT composite proxy: sweep -> displacement -> FVG -> first retest.
    zones=[]
    for i in range(4,n):
        zones=[z for z in zones if i<=z["expiry"] and not z["used"]]
        for z in zones:
            if i<=z["born"]: continue
            touched=(l[i]<=z["high"] and h[i]>=z["low"])
            if touched:
                if z["direction"]==1 and c[i]>z["high"]:
                    out["op_ict_sweep_bos_fvg_retest"][i]=1; z["used"]=True
                elif z["direction"]==-1 and c[i]<z["low"]:
                    out["op_ict_sweep_bos_fvg_retest"][i]=-1; z["used"]=True
        # Bullish sweep at i-3, bullish displacement/FVG at i-2.
        j=i-3; k=i-2
        if np.isfinite(atr[j]+atr[k]) and atr[j]>0 and atr[k]>0:
            bull_sweep=l[j]<prior_lo[j]-0.10*atr[j] and c[j]>prior_lo[j]
            bear_sweep=h[j]>prior_hi[j]+0.10*atr[j] and c[j]<prior_hi[j]
            bull_disp=c[k]>o[k] and (c[k]-o[k])>=1.5*atr[k] and l[k]>h[k-2]
            bear_disp=c[k]<o[k] and (o[k]-c[k])>=1.5*atr[k] and h[k]<l[k-2]
            if bull_sweep and bull_disp and htrend[i]==1:
                zones.append({"direction":1,"low":float(h[k-2]),"high":float(l[k]),"born":k,"expiry":i+20,"used":False})
            if bear_sweep and bear_disp and htrend[i]==-1:
                zones.append({"direction":-1,"low":float(h[k]),"high":float(l[k-2]),"born":k,"expiry":i+20,"used":False})

    for family,values in out.items():
        audit["signals_by_family"][family]=int(np.count_nonzero(values))
    audit["total_signals"]=int(sum(audit["signals_by_family"].values()))
    return {k:pd.Series(v,index=idx,dtype="int8") for k,v in out.items()},audit,stop_override

def _pivot_events(d, low=False):
    highs,lows,_,_=confirmed_pivots(d)
    return lows if low else highs

def build_execution_signals(m5: pd.DataFrame, m1: pd.DataFrame, m15: pd.DataFrame, h1: pd.DataFrame):
    families,audit,overrides=build_signals(m1,m5,m15,h1)
    _,_,last_hi,last_lo=confirmed_pivots(m5)
    atr=atr_series(m5).to_numpy(float); idx=m5.index
    out=[]
    for family,series in families.items():
        for i in np.flatnonzero(series.to_numpy(dtype=np.int8)):
            direction=int(series.iloc[i]); a=float(atr[i]) if np.isfinite(atr[i]) else np.nan
            stop=overrides.get((family,int(i)),last_lo[i] if direction==1 else last_hi[i])
            if not np.isfinite(a) or a<=0 or not np.isfinite(stop): continue
            out.append({"family":family,"tag":family,"direction":direction,"signal_time":idx[i],
                "signal_close_time":idx[i]+pd.Timedelta(minutes=5),"atr":a,"structural_stop":float(stop),
                "h1_regime":0,"m15_structure":0})
    out.sort(key=lambda x:(x["signal_close_time"],x["family"],x["direction"]))
    audit["eligible_signals_with_confirmed_stop"]=len(out)
    return out,audit

def run(source: Path, out: Path):
    out.mkdir(parents=True,exist_ok=True)
    m1,source_audit=load_source(source)
    m1["tick_volume"]=load_tick_volume(source,m1)
    m5=complete_tf_with_volume(m1,"5min",5)
    m15=resample(m1,"15min")
    h1=resample(m1,"1h")
    signals,signal_audit=build_execution_signals(m5,m1,m15,h1)
    all_trades=[];all_equity=[];metrics=[]
    for family in FAMILIES:
        fs=[s for s in signals if s["family"]==family]
        for target in TARGETS_R:
            for split in SPLITS:
                t,e=simulate_candidate(m1,fs,family,target,split)
                all_trades.extend(t);all_equity.extend(e);metrics.append(summarize(t,split,family,target))
    td=pd.DataFrame(all_trades);qa=validate_trades(td)
    if qa["violations"]: raise RuntimeError("OPINION_SUPPLEMENTAL_TRADE_QA_FAILED:"+",".join(qa["violations"]))
    td.to_csv(out/"trades.csv",index=False)
    pd.DataFrame(all_equity).to_csv(out/"equity_curve.csv",index=False)
    pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_OPINION_SUPPLEMENTAL_SCREEN","experiment_id":"PA-OP-EXP0001",
      "symbol":"LiteFinance XAUUSD_l","source_archive_sha256_expected":EXPECTED_SHA256,
      "source_side":"BID_ONLY","source_audit":{k:v for k,v in source_audit.items() if k!="files"},
      "tick_volume":"broker quote-activity proxy only; not consolidated traded volume",
      "signal_audit":signal_audit,"splits":SPLITS,"timeframes":{"H1":"context","M15":"structure","M5":"signals","M1":"execution"},
      "targets_R":list(TARGETS_R),"risk_per_trade":0.005,"stop":"confirmed structural swing or pattern invalidation; 0.5-2.0 ATR",
      "execution":{"one_position_per_candidate":True,"max_trades_per_day":2,"daily_stop_R":-2,
        "sessions":["02:00-05:00","07:00-10:00 America/New_York"],"eod":"16:00 America/New_York","same_bar":"STOP_FIRST"},
      "trade_qa":qa,"costs_included":False,"news_exclusion_applied":False,"ask_available":False,
      "lockbox_2025_plus_used":False,"multiple_testing_correction_in_this_run":False,
      "families":list(FAMILIES),"limitations":[
        "Every new family is a deterministic proxy of an opinion, not a faithful reproduction of discretionary teaching.",
        "BID-only zero-spread execution baseline; use combined global analysis and 26/62-point fixed-spread sensitivity; not broker-net.",
        "Tick-volume VWAP is an activity proxy; true OTC volume profile/order flow is unavailable in this archive.",
        "Harmonic Gartley/Bat are pivot-ratio proxies; Elliott Wave is not included because no non-subjective causal counting contract was supplied.",
        "Three-line-break is a three-bar close-break proxy, not a native line-break chart.",
        "No scheduled-news exclusions or exact Ask/tick replay; 2025+ lockbox untouched."
      ]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    return audit

def self_test():
    idx=pd.date_range("2024-01-01",periods=2400,freq="5min",tz="UTC")
    base=2000+0.03*np.arange(len(idx))+1.2*np.sin(np.arange(len(idx))/17)
    m5=pd.DataFrame({"open":base-.05,"high":base+.35,"low":base-.35,"close":base,"tick_volume":np.full(len(idx),100.)},index=idx)
    m1idx=pd.date_range(idx[0],periods=len(idx)*5,freq="min",tz="UTC")
    m1base=np.repeat(base,5)
    m1=pd.DataFrame({"open":m1base-.02,"high":m1base+.1,"low":m1base-.1,"close":m1base,"tick_volume":np.full(len(m1idx),20.)},index=m1idx)
    m15=m1[["open","high","low","close"]].resample("15min").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
    h1=m1[["open","high","low","close"]].resample("1h").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
    s,a,_=build_signals(m1,m5,m15,h1)
    assert tuple(s)==FAMILIES and len(s)==len(FAMILIES)
    for name,v in s.items(): assert set(v.unique()).issubset({-1,0,1}),name
    cut=1500
    changed=m5.copy();changed.loc[idx[cut]:,["open","high","low","close"]]+=100
    changed_m1=m1.copy();changed_m1.loc[m1idx[cut*5]:,["open","high","low","close"]]+=100
    changed_m15=changed_m1[["open","high","low","close"]].resample("15min").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
    changed_h1=changed_m1[["open","high","low","close"]].resample("1h").agg({"open":"first","high":"max","low":"min","close":"last"}).dropna()
    ss,_,_=build_signals(changed_m1,changed,changed_m15,changed_h1)
    for name in s: pd.testing.assert_series_equal(s[name].iloc[:cut],ss[name].iloc[:cut],check_names=False)
    bad=m5.copy();bad.index=pd.DatetimeIndex(list(bad.index[:10])+list(bad.index[9:-1]))
    try: build_signals(m1,bad,m15,h1)
    except ValueError: pass
    else: raise AssertionError("duplicate M5 timestamps accepted")
    print("SELF_TEST_PASS_OPINION_SUPPLEMENTAL")

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true")
    a=ap.parse_args()
    if a.self_test:self_test()
    else:
        if not a.source or not a.out:ap.error("--source and --out required")
        r=run(a.source,a.out)
        print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["total_signals"],
          "eligible_signals":r["signal_audit"]["eligible_signals_with_confirmed_stop"],"trades":r["trade_qa"]["trades"],
          "violations":r["trade_qa"]["violations"]},indent=2))

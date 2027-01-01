#!/usr/bin/env python3
"""Causal Elliott and wave-free Fibonacci study for XAUUSD. Research only."""
from __future__ import annotations
import argparse, hashlib, json, math, os
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import ttest_1samp

ROOT_NAME = "XAUUSD_BACKTEST_READY_2026-12-21/XAUUSD_RESEARCH_CLEAN_V2"
TF = {
    "M1": ("1min", 1, 1, 48),
    "M5": ("5min", 5, 1, 48),
    "M15": ("15min", 15, 1, 48),
    "M30": ("30min", 30, 1, 48),
    "H1": ("1h", 60, 0.90, 48),
    "H4": ("4h", 240, 0.80, 96),
    "D1": ("1D", 1440, 0.55, 240),
    "W1": ("W-MON", 10080, 0.45, 480),
    "MN1": ("MS", 43200, 0.35, 1080),
}
RETRACE = (0.236, 0.382, 0.500, 0.618, 0.786, 1.000)
EXTEND = (0.618, 1.000, 1.272, 1.618, 2.000, 2.618)
PIVOT_STRENGTHS = (3, 5, 10, 20)
TOLERANCE = 0.025
MAX_HOLD = 200

def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()

def load_dataset(root: Path, verify: bool=True):
    manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    if manifest.get("dataset_fingerprint_sha256") != "6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c":
        raise RuntimeError("DATASET_FINGERPRINT_MISMATCH")
    frames=[]
    checked=0
    for m in manifest["months"]:
        if m.get("status")!="PASS": continue
        bid_path=root/m["bid"]["path"]; ask_path=root/m["ask"]["path"]
        if not bid_path.is_file() or not ask_path.is_file(): raise FileNotFoundError(f"MISSING:{m['month']}")
        if verify:
            if sha256(bid_path)!=m["bid"]["sha256"] or sha256(ask_path)!=m["ask"]["sha256"]:
                raise RuntimeError(f"SHA256_MISMATCH:{m['month']}")
        b=pd.read_parquet(bid_path); a=pd.read_parquet(ask_path); checked+=2
        if len(b)!=m["bid"]["rows"] or len(a)!=m["ask"]["rows"]:
            raise RuntimeError(f"ROW_COUNT_MISMATCH:{m['month']}")
        if not b["timestamp_utc"].equals(a["timestamp_utc"]):
            raise RuntimeError(f"BID_ASK_TIMESTAMP_MISMATCH:{m['month']}")
        ts=pd.to_datetime(b["timestamp_utc"],utc=True)
        z=pd.DataFrame({"time":ts})
        for col in ("open","high","low","close"):
            z["bid_"+col]=b[col].to_numpy(dtype=np.float64)
            z["ask_"+col]=a[col].to_numpy(dtype=np.float64)
            z["mid_"+col]=(z["bid_"+col].to_numpy()+z["ask_"+col].to_numpy())/2
        frames.append(z)
    x=pd.concat(frames,ignore_index=True).sort_values("time")
    if x["time"].duplicated().any(): raise RuntimeError("DUPLICATE_M1_TIMESTAMPS")
    x=x.set_index("time")
    return x,manifest,checked

def build_tf(m1: pd.DataFrame, name: str):
    if name=="M1": return m1.copy()
    rule,minutes,minfrac,_=TF[name]
    g=m1.resample(rule,origin="start_day",label="left",closed="left")
    out=pd.DataFrame(index=g.size().index)
    for side in ("bid","ask","mid"):
        for col,agg in (("open","first"),("high","max"),("low","min"),("close","last")):
            out[f"{side}_{col}"]=getattr(g[f"{side}_{col}"],agg)()
    out["n_m1"]=g["mid_close"].count()
    min_count=max(1,int(minutes*minfrac))
    out=out[out.n_m1>=min_count].dropna(subset=["mid_open","mid_high","mid_low","mid_close"])
    out.index=pd.DatetimeIndex(out.index)
    return out

def indicators(d: pd.DataFrame, gap_hours: int):
    d=d.copy()
    for seg in segments(d.index,gap_hours):
        z=d.iloc[seg]
        c=z["mid_close"]; delta=c.diff()
        gain=delta.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
        loss=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
        rs=gain/loss.replace(0,np.nan)
        d.loc[z.index,"rsi"]=100-100/(1+rs)
        ema12=c.ewm(span=12,adjust=False,min_periods=12).mean()
        ema26=c.ewm(span=26,adjust=False,min_periods=26).mean()
        macd=ema12-ema26
        d.loc[z.index,"macd_hist"]=macd-macd.ewm(span=9,adjust=False,min_periods=9).mean()
        prev=c.shift(1)
        tr=pd.concat([z.mid_high-z.mid_low,(z.mid_high-prev).abs(),(z.mid_low-prev).abs()],axis=1).max(axis=1)
        d.loc[z.index,"atr"]=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    return d

def segments(index: pd.DatetimeIndex, gap_hours: int):
    ns=index.view("i8")
    cuts=np.where(np.diff(ns)>gap_hours*3600*1_000_000_000)[0]+1
    return np.split(np.arange(len(index)),cuts)

def get_pivots(d: pd.DataFrame, strength: int, gap_hours: int):
    h=d.mid_high.to_numpy(); l=d.mid_low.to_numpy()
    idx=d.index
    out=[]
    for seg in segments(idx,gap_hours):
        if len(seg)<2*strength+5: continue
        hs=pd.Series(h[seg]); ls=pd.Series(l[seg])
        hmax=hs.rolling(2*strength+1,center=True,min_periods=2*strength+1).max().to_numpy()
        lmin=ls.rolling(2*strength+1,center=True,min_periods=2*strength+1).min().to_numpy()
        cand=[]
        for j in range(strength,len(seg)-strength):
            # strict one-bar edge avoids multi-pivot plateaus; full window confirms the pivot.
            if h[seg[j]]==hmax[j] and h[seg[j]]>h[seg[j]-1] and h[seg[j]]>=h[seg[j]+1]:
                cand.append((j,"H",h[seg[j]]))
            if l[seg[j]]==lmin[j] and l[seg[j]]<l[seg[j]-1] and l[seg[j]]<=l[seg[j]+1]:
                cand.append((j,"L",l[seg[j]]))
        cand.sort()
        seq=[]
        for j,typ,price in cand:
            gi=int(seg[j]); ci=int(seg[min(j+strength,len(seg)-1)])
            if seq and seq[-1]["type"]==typ:
                better=price>seq[-1]["price"] if typ=="H" else price<seq[-1]["price"]
                if better:
                    seq[-1]={"idx":gi,"confirm_idx":ci,"type":typ,"price":float(price)}
                continue
            if seq and seq[-1]["idx"]==gi: continue
            seq.append({"idx":gi,"confirm_idx":ci,"type":typ,"price":float(price)})
        for p in seq:
            i=p["idx"]
            p.update(time=idx[i],confirm_time=idx[p["confirm_idx"]],
                     rsi=float(d.rsi.iloc[i]) if pd.notna(d.rsi.iloc[i]) else np.nan,
                     macd=float(d.macd_hist.iloc[i]) if pd.notna(d.macd_hist.iloc[i]) else np.nan,
                     atr=float(d.atr.iloc[i]) if pd.notna(d.atr.iloc[i]) else np.nan,
                     strength=strength)
            out.append(p)
    out.sort(key=lambda p:p["idx"])
    return out

def div_flags(pivots, i):
    p=pivots[i]; q=pivots[i-2] if i>=2 and pivots[i-2]["type"]==p["type"] else None
    result={"rsi_regular":False,"rsi_hidden":False,"macd_regular":False,"macd_hidden":False}
    if not q: return result
    if not np.isfinite(p["rsi"]) or not np.isfinite(q["rsi"]) or not np.isfinite(p["macd"]) or not np.isfinite(q["macd"]): return result
    if p["type"]=="L":
        result["rsi_regular"]=p["price"]<q["price"] and p["rsi"]>q["rsi"]
        result["rsi_hidden"]=p["price"]>q["price"] and p["rsi"]<q["rsi"]
        result["macd_regular"]=p["price"]<q["price"] and p["macd"]>q["macd"]
        result["macd_hidden"]=p["price"]>q["price"] and p["macd"]<q["macd"]
    else:
        result["rsi_regular"]=p["price"]>q["price"] and p["rsi"]<q["rsi"]
        result["rsi_hidden"]=p["price"]<q["price"] and p["rsi"]>q["rsi"]
        result["macd_regular"]=p["price"]>q["price"] and p["macd"]<q["macd"]
        result["macd_hidden"]=p["price"]<q["price"] and p["macd"]>q["macd"]
    return result

def fib_band(ratio, levels, tol=TOLERANCE):
    if not np.isfinite(ratio): return ""
    hits=[v for v in levels if abs(ratio-v)<=tol]
    return "|".join(f"{v:.3f}" for v in hits)

def wave_free_tables(d,pivots,tf,strength):
    legs=[]; retr=[]; ext=[]; divs=[]; confluences=[]
    for i,p in enumerate(pivots):
        if i:
            q=pivots[i-1]
            legs.append({"tf":tf,"strength":strength,"from_time":q["time"],"to_time":p["time"],"direction":"UP" if p["price"]>q["price"] else "DOWN","length":abs(p["price"]-q["price"]),"bars":p["idx"]-q["idx"],"from_type":q["type"],"to_type":p["type"]})
        f=div_flags(pivots,i)
        if any(f.values()):
            divs.append({"tf":tf,"strength":strength,"time":p["time"],"type":p["type"],"price":p["price"],**f})
    for i in range(2,len(pivots)):
        a,b,c=pivots[i-2:i+1]
        ab=b["price"]-a["price"]; bc=c["price"]-b["price"]
        if ab*bc>=0 or ab==0: continue
        ratio=abs(bc/ab)
        retr.append({"tf":tf,"strength":strength,"a_time":a["time"],"b_time":b["time"],"c_time":c["time"],"direction":"UP" if ab>0 else "DOWN","impulse":abs(ab),"correction":abs(bc),"retracement":ratio,"near_fib":fib_band(ratio,RETRACE),"c_confirm":c["confirm_time"],"c_idx":c["idx"],"confirm_idx":c["confirm_idx"],"pivot_price":c["price"],"atr":c["atr"],"rsi_regular":div_flags(pivots,i)["rsi_regular"],"rsi_hidden":div_flags(pivots,i)["rsi_hidden"],"macd_regular":div_flags(pivots,i)["macd_regular"],"macd_hidden":div_flags(pivots,i)["macd_hidden"]})
    for i in range(3,len(pivots)):
        a,b,c,e=pivots[i-3:i+1]
        ab=b["price"]-a["price"]; cd=e["price"]-c["price"]
        if ab*cd<=0 or ab==0: continue
        ratio=abs(cd/ab)
        ext.append({"tf":tf,"strength":strength,"a_time":a["time"],"b_time":b["time"],"c_time":c["time"],"d_time":e["time"],"direction":"UP" if ab>0 else "DOWN","reference":abs(ab),"extension":ratio,"near_fib":fib_band(ratio,EXTEND)})
    # ABC correction confluence: impulse P->A; correction A-B-C-D; retracement of P-A
    # must overlap a C-wave extension of A-B projected from C. D is known only after pivot confirmation.
    for i in range(4,len(pivots)):
        p,a,b,c,e=pivots[i-4:i+1]
        pa=a["price"]-p["price"]; ab=b["price"]-a["price"]; bc=c["price"]-b["price"]; cd=e["price"]-c["price"]
        if pa==0 or ab==0 or bc*pa<=0 or cd*ab<=0 or ab*pa>=0: continue
        atr=e["atr"] if np.isfinite(e["atr"]) and e["atr"]>0 else abs(pa)*0.01
        tol=max(0.15*atr,0.02*abs(pa))
        best=None
        for r in RETRACE:
            pr=a["price"]+(p["price"]-a["price"])*r
            for ex in (1.0,1.272,1.618,2.0):
                pe=c["price"]+(b["price"]-a["price"])*ex
                gap=abs(pr-pe)
                d1=abs(e["price"]-pr); d2=abs(e["price"]-pe)
                if gap<=tol and d1<=tol and d2<=tol:
                    score=max(gap,d1,d2)
                    if best is None or score<best["score"]:
                        best={"retracement_level":r,"extension_level":ex,"retracement_price":pr,"extension_price":pe,"score":score,"tolerance":tol}
        if best:
            flags=div_flags(pivots,i)
            confluences.append({"tf":tf,"strength":strength,"p_time":p["time"],"a_time":a["time"],"b_time":b["time"],"c_time":c["time"],"d_time":e["time"],"direction":"UP" if pa>0 else "DOWN","retracement":abs((e["price"]-a["price"])/pa),"c_to_a_extension":abs(cd/ab),"d_price":e["price"],"confirm_time":e["confirm_time"],"idx":e["idx"],"confirm_idx":e["confirm_idx"],"atr":atr,**best,**flags})
    return legs,retr,ext,divs,confluences

def elliott_counts(pivots,tf,strength):
    counts=[]; waves=[]
    for i in range(5,len(pivots)):
        q=pivots[i-5:i+1]; typ=[x["type"] for x in q]
        bull=typ==["L","H","L","H","L","H"]
        bear=typ==["H","L","H","L","H","L"]
        if not (bull or bear): continue
        x=[z["price"] for z in q]
        w=[abs(x[j+1]-x[j]) for j in range(5)]
        if min(w)<=0: continue
        if bull:
            valid=(x[2]>x[0] and w[2]>=min(w[0],w[4]) and x[4]>x[1])
            direction="UP"
            r2=w[1]/w[0]; r4=w[3]/w[2]; e3=w[2]/w[0]; e5=w[4]/w[0]
        else:
            valid=(x[2]<x[0] and w[2]>=min(w[0],w[4]) and x[4]<x[1])
            direction="DOWN"
            r2=w[1]/w[0]; r4=w[3]/w[2]; e3=w[2]/w[0]; e5=w[4]/w[0]
        if not valid: continue
        cid=f"{tf}-{strength}-{q[0]['time'].value}-{q[5]['time'].value}"
        counts.append({"count_id":cid,"tf":tf,"strength":strength,"direction":direction,"start":q[0]["time"],"wave1_end":q[1]["time"],"wave2_end":q[2]["time"],"wave3_end":q[3]["time"],"wave4_end":q[4]["time"],"wave5_end":q[5]["time"],"w2_retracement":r2,"w3_extension_vs_w1":e3,"w4_retracement":r4,"w5_extension_vs_w1":e5,"w5_vs_w3":w[4]/w[2],"w2_idx":q[2]["idx"],"w2_confirm_idx":q[2]["confirm_idx"],"w2_confirm_time":q[2]["confirm_time"],"w2_price":q[2]["price"],"w2_atr":q[2]["atr"],"w4_idx":q[4]["idx"],"w4_confirm_idx":q[4]["confirm_idx"],"w4_confirm_time":q[4]["confirm_time"],"w4_price":q[4]["price"],"w4_atr":q[4]["atr"]})
        for j in range(5):
            waves.append({"count_id":cid,"tf":tf,"strength":strength,"direction":direction,"wave":f"W{j+1}","start_time":q[j]["time"],"end_time":q[j+1]["time"],"start_price":x[j],"end_price":x[j+1],"length":w[j],"ratio_vs_w1":w[j]/w[0]})
    return counts,waves

def elliott_abc_after_impulses(pivots, counts, tf, strength):
    """Count A-B-C corrections immediately following each valid 5-wave impulse."""
    by_idx={p["idx"]:i for i,p in enumerate(pivots)}
    corrections=[]; legs=[]
    for count in counts:
        end_i=by_idx.get(next((p["idx"] for p in pivots if p["time"]==count["wave5_end"]),-1),-1)
        if end_i<0 or end_i+3>=len(pivots): continue
        q=pivots[end_i:end_i+4]
        if count["direction"]=="UP":
            if [p["type"] for p in q[1:]]!=["L","H","L"]: continue
            a_len=q[1]["price"]-q[0]["price"]
            b_retrace=(q[2]["price"]-q[1]["price"])/a_len if a_len else np.nan
            c_len=q[2]["price"]-q[3]["price"]
            valid=0<b_retrace<1.0 and q[3]["price"]<q[1]["price"]
            direction="DOWN"
        else:
            if [p["type"] for p in q[1:]]!=["H","L","H"]: continue
            a_len=q[0]["price"]-q[1]["price"]
            b_retrace=(q[1]["price"]-q[2]["price"])/a_len if a_len else np.nan
            c_len=q[3]["price"]-q[2]["price"]
            valid=0<b_retrace<1.0 and q[3]["price"]>q[1]["price"]
            direction="UP"
        if not valid or a_len<=0: continue
        cid=count["count_id"]+"-ABC"
        corrections.append({"correction_id":cid,"parent_count_id":count["count_id"],"tf":tf,"strength":strength,"prior_impulse_direction":count["direction"],"correction_direction":direction,"wave5_end":q[0]["time"],"waveA_end":q[1]["time"],"waveB_end":q[2]["time"],"waveC_end":q[3]["time"],"B_retracement_of_A":b_retrace,"C_extension_of_A":c_len/a_len})
        for j,label in enumerate(("A","B","C")):
            legs.append({"count_id":cid,"tf":tf,"strength":strength,"direction":direction if label in ("A","C") else count["direction"],"wave":label,"start_time":q[j]["time"],"end_time":q[j+1]["time"],"start_price":q[j]["price"],"end_price":q[j+1]["price"],"length":abs(q[j+1]["price"]-q[j]["price"]),"ratio_vs_waveA":abs(q[j+1]["price"]-q[j]["price"])/a_len})
    return corrections,legs

def trade_outcome(d,event,tf,strength,setup,variant,tp_r,side,stop_price):
    ci=int(event["confirm_idx"]); entry_i=ci+1
    if entry_i>=len(d): return None
    entry=float(d.iloc[entry_i]["ask_open"] if side=="LONG" else d.iloc[entry_i]["bid_open"])
    risk=(entry-stop_price) if side=="LONG" else (stop_price-entry)
    if not np.isfinite(risk) or risk<=0: return None
    target=entry+tp_r*risk if side=="LONG" else entry-tp_r*risk
    end=min(len(d),entry_i+MAX_HOLD)
    outcome=None; exit_i=None; exit_px=None
    for j in range(entry_i,end):
        row=d.iloc[j]
        if side=="LONG":
            hit_sl=row.bid_low<=stop_price
            hit_tp=row.bid_high>=target
        else:
            hit_sl=row.ask_high>=stop_price
            hit_tp=row.ask_low<=target
        if hit_sl:
            outcome=-1.0; exit_i=j; exit_px=stop_price; break
        if hit_tp:
            outcome=float(tp_r); exit_i=j; exit_px=target; break
    if outcome is None:
        exit_i=end-1
        exit_px=float(d.iloc[exit_i]["bid_close"] if side=="LONG" else d.iloc[exit_i]["ask_close"])
        outcome=((exit_px-entry)/risk) if side=="LONG" else ((entry-exit_px)/risk)
    t=d.index[entry_i]
    year=t.year
    split="DEV_2011_2018" if year<=2018 else "VAL_2019_2022" if year<=2022 else "OOS_2023_2024" if year<=2024 else "EXPLORATORY_2025_2026"
    return {"tf":tf,"strength":strength,"setup":setup,"variant":variant,"tp_r":tp_r,"side":side,"signal_time":event.get("confirm_time"),"entry_time":t,"exit_time":d.index[exit_i],"entry":entry,"stop":stop_price,"target":target,"risk_price":risk,"result_r":float(outcome),"bars_held":exit_i-entry_i+1,"split":split}

def make_trades(d,tf,strength,pivots,counts,confluences,retracements):
    trades=[]; seen=set()
    def add(event,setup,variant,side,stop):
        key=(event["confirm_idx"],setup,variant,side)
        if key in seen:return
        seen.add(key)
        for tp in (1,2,3):
            t=trade_outcome(d,event,tf,strength,setup,variant,tp,side,stop)
            if t: trades.append(t)
    # Elliott W2 and W4 continuation: use the validated impulse direction and structural pivot stop.
    pivot_index={z["idx"]:j for j,z in enumerate(pivots)}
    for c in counts:
        for wave_idx,wname in ((2,"EW_W2"),(4,"EW_W4")):
            prefix="w2" if wave_idx==2 else "w4"
            pidx=int(c[f"{prefix}_idx"])
            pprice=float(c[f"{prefix}_price"])
            atr=float(c[f"{prefix}_atr"]) if np.isfinite(c[f"{prefix}_atr"]) and c[f"{prefix}_atr"]>0 else pprice*0.001
            side="LONG" if c["direction"]=="UP" else "SHORT"
            stop=pprice-0.1*atr if side=="LONG" else pprice+0.1*atr
            ev={"confirm_idx":int(c[f"{prefix}_confirm_idx"]),"confirm_time":c[f"{prefix}_confirm_time"]}
            add(ev,wname,"BASE",side,stop)
            i=pivot_index.get(pidx,-1)
            f=div_flags(pivots,i) if i>=0 else {}
            if f["rsi_regular"]: add(ev,wname,"RSI_REGULAR",side,stop)
            if f["rsi_hidden"]: add(ev,wname,"RSI_HIDDEN",side,stop)
            if f["macd_regular"]: add(ev,wname,"MACD_REGULAR",side,stop)
            if f["macd_hidden"]: add(ev,wname,"MACD_HIDDEN",side,stop)
            if f["rsi_regular"] and f["macd_regular"]: add(ev,wname,"BOTH_REGULAR",side,stop)
    # Wave-free Fibonacci pullbacks: any confirmed counter-swing at a retracement band.
    for r in retracements:
        if not r["near_fib"]: continue
        side="LONG" if r["direction"]=="UP" else "SHORT"
        atr=r["atr"] if np.isfinite(r["atr"]) and r["atr"]>0 else r["pivot_price"]*0.001
        stop=r["pivot_price"]-0.1*atr if side=="LONG" else r["pivot_price"]+0.1*atr
        ev={"confirm_idx":r["confirm_idx"],"confirm_time":r["c_confirm"]}
        add(ev,"WAVE_FREE_FIB_RETRACE","BASE",side,stop)
        for flag,label in (("rsi_regular","RSI_REGULAR"),("rsi_hidden","RSI_HIDDEN"),("macd_regular","MACD_REGULAR"),("macd_hidden","MACD_HIDDEN")):
            if r[flag]: add(ev,"WAVE_FREE_FIB_RETRACE",label,side,stop)
        if r["rsi_regular"] and r["macd_regular"]: add(ev,"WAVE_FREE_FIB_RETRACE","BOTH_REGULAR",side,stop)
    # Wave-free ABC fib retracement/extension confluence.
    for c in confluences:
        side="LONG" if c["direction"]=="UP" else "SHORT"
        atr=c["atr"]
        stop=c["d_price"]-0.1*atr if side=="LONG" else c["d_price"]+0.1*atr
        ev={"confirm_idx":c["confirm_idx"],"confirm_time":c["confirm_time"]}
        add(ev,"WAVE_FREE_ABC_FIB_CONFLUENCE","BASE",side,stop)
        for flag,label in (("rsi_regular","RSI_REGULAR"),("rsi_hidden","RSI_HIDDEN"),("macd_regular","MACD_REGULAR"),("macd_hidden","MACD_HIDDEN")):
            if c[flag]: add(ev,"WAVE_FREE_ABC_FIB_CONFLUENCE",label,side,stop)
        if c["rsi_regular"] and c["macd_regular"]: add(ev,"WAVE_FREE_ABC_FIB_CONFLUENCE","BOTH_REGULAR",side,stop)
    return trades

def summarize(trades):
    if not trades:return pd.DataFrame()
    x=pd.DataFrame(trades)
    rows=[]
    for keys,g in x.groupby(["tf","strength","setup","variant","tp_r","split"],dropna=False):
        a=g.result_r.to_numpy()
        wins=a[a>0].sum(); losses=-a[a<0].sum()
        p=float(ttest_1samp(a,0,alternative="greater").pvalue) if len(a)>1 else 1.0
        rows.append(dict(zip(["tf","strength","setup","variant","tp_r","split"],keys),n=len(a),win_rate=float((a>0).mean()),expectancy_r=float(a.mean()),median_r=float(np.median(a)),profit_factor=float(wins/losses) if losses else np.inf,p_value=p))
    s=pd.DataFrame(rows)
    s["holm_p"]=np.nan
    for split,g in s.groupby("split"):
        order=g.p_value.sort_values().index.tolist(); m=len(order); running=0
        for rank,ix in enumerate(order):
            adj=min(1.0,(m-rank)*float(s.loc[ix,"p_value"]))
            running=max(running,adj); s.loc[ix,"holm_p"]=running
    return s.sort_values(["split","expectancy_r"],ascending=[True,False])

def level_summary(rows,field,levels):
    if not rows:return pd.DataFrame()
    x=pd.DataFrame(rows); out=[]
    for (tf,strength),g in x.groupby(["tf","strength"]):
        vals=g[field].to_numpy(dtype=float); vals=vals[np.isfinite(vals)]
        for lv in levels:
            out.append({"tf":tf,"strength":strength,"measure":field,"fib_level":lv,"n":len(vals),"within_2_5pp":int((np.abs(vals-lv)<=0.025).sum()),"rate_2_5pp":float((np.abs(vals-lv)<=0.025).mean()) if len(vals) else np.nan,"within_5pp":int((np.abs(vals-lv)<=0.05).sum()),"rate_5pp":float((np.abs(vals-lv)<=0.05).mean()) if len(vals) else np.nan,"median":float(np.median(vals)) if len(vals) else np.nan,"q25":float(np.quantile(vals,.25)) if len(vals) else np.nan,"q75":float(np.quantile(vals,.75)) if len(vals) else np.nan})
    return pd.DataFrame(out)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data-root",default=os.environ.get("XAUUSD_DATA_ROOT",""))
    ap.add_argument("--output",default="reports/elliott_fibonacci_allwaves/20270101")
    ap.add_argument("--skip-sha",action="store_true")
    args=ap.parse_args()
    if not args.data_root: raise SystemExit("XAUUSD_DATA_ROOT_REQUIRED")
    root=Path(args.data_root); out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    m1,manifest,checked=load_dataset(root,not args.skip_sha)
    all_legs=[]; all_retr=[]; all_ext=[]; all_div=[]; all_con=[]; all_counts=[]; all_waves=[]; all_abc=[]; all_abc_waves=[]; all_trades=[]; coverage=[]
    for tf in TF:
        d=indicators(build_tf(m1,tf),TF[tf][3])
        if len(d)<100: continue
        gap=TF[tf][3]
        for strength in PIVOT_STRENGTHS:
            piv=get_pivots(d,strength,gap)
            legs,retr,ext,divs,con=wave_free_tables(d,piv,tf,strength)
            counts,waves=elliott_counts(piv,tf,strength)
            abc,abc_waves=elliott_abc_after_impulses(piv,counts,tf,strength)
            tr=make_trades(d,tf,strength,piv,counts,con,retr)
            all_legs.extend(legs); all_retr.extend(retr); all_ext.extend(ext); all_div.extend(divs); all_con.extend(con); all_counts.extend(counts); all_waves.extend(waves); all_abc.extend(abc); all_abc_waves.extend(abc_waves); all_trades.extend(tr)
            coverage.append({"tf":tf,"bars":len(d),"first":str(d.index.min()),"last":str(d.index.max()),"pivot_strength":strength,"pivots":len(piv),"swing_legs":len(legs),"retracements":len(retr),"extensions":len(ext),"elliott_impulses":len(counts),"abc_confluences":len(con),"divergences":len(divs),"trade_signals":len(tr)//3})
        print(f"completed {tf}: bars={len(d)}")
    tables={
      "timeframe_coverage.csv":pd.DataFrame(coverage),
      "swing_legs.csv":pd.DataFrame(all_legs),
      "wave_free_retracements.csv":pd.DataFrame(all_retr),
      "wave_free_extensions.csv":pd.DataFrame(all_ext),
      "elliott_impulse_counts.csv":pd.DataFrame(all_counts),
      "elliott_wave_legs.csv":pd.DataFrame(all_waves),
      "elliott_abc_corrections.csv":pd.DataFrame(all_abc),
      "elliott_abc_wave_legs.csv":pd.DataFrame(all_abc_waves),
      "divergence_events.csv":pd.DataFrame(all_div),
      "abc_fib_confluence_events.csv":pd.DataFrame(all_con),
      "trade_results.csv":pd.DataFrame(all_trades),
      "trade_summary.csv":summarize(all_trades),
      "retracement_fib_level_stats.csv":level_summary(all_retr,"retracement",RETRACE),
      "extension_fib_level_stats.csv":level_summary(all_ext,"extension",EXTEND),
    }
    for name,df in tables.items():
        df.to_csv(out/name,index=False)
    summary={
      "experiment":"XAUUSD-ELLIOTT-FIB-ALLWAVES-20270101",
      "dataset":manifest["dataset"],"fingerprint":manifest["dataset_fingerprint_sha256"],
      "included_months":manifest["included_months_count"],"first_month":manifest["included_months"][0],"last_month":manifest["included_months"][-1],
      "bid_rows":manifest["total_rows"]["bid"],"ask_rows":manifest["total_rows"]["ask"],"parquet_files_sha_verified":checked,
      "timeframes":list(TF),"pivot_strengths":list(PIVOT_STRENGTHS),"max_holding_bars":MAX_HOLD,
      "split":{"DEV":"2011-2018","VAL":"2019-2022","OOS":"2023-2024","EXPLORATORY":"2025-2026"},
      "counts":{"swing_legs":len(all_legs),"retracements":len(all_retr),"extensions":len(all_ext),"elliott_impulses":len(all_counts),"elliott_wave_legs":len(all_waves),"elliott_abc_corrections":len(all_abc),"elliott_abc_wave_legs":len(all_abc_waves),"divergence_events":len(all_div),"abc_confluence_events":len(all_con),"trades":len(all_trades)},
      "limitations":["142 PASS months are non-contiguous; all gaps preserved; no synthetic candles.",
      "Mid-price OHLC is the average of corresponding Bid/Ask OHLC fields; execution uses Ask for longs and Bid for shorts, opposite quote for exits.",
      "Pivots are confirmed only after the configured right-side bars; entries use the next timeframe bar open.",
      "Elliott impulses apply the three strict rules; all five impulse legs are emitted individually. ABC corrections are counted after a valid impulse when a causal A-B-C pivot sequence is present; overlapping counts are retained and are not independent samples.",
      "Wave-free analysis does not impose Elliott rules. Fibonacci proximity tolerance is +/-2.5 percentage points.",
      "ABC confluence is defined as overlap of prior impulse retracement and projected C-wave extension, within max(0.15 ATR, 2% of impulse length).",
      "Divergence uses regular/hidden RSI14 and MACD-histogram pivot comparisons; values are sampled at the pivot, with entry delayed until confirmation.",
      "Trade horizon is capped at 200 bars; stop is beyond the structural pivot by 0.1 ATR; stop-first if SL and TP hit in same bar.",
      "Trade rows are event-level and may overlap; this is not a portfolio-level simulation. No session/news/daily-risk controls or commission/swap are applied.",
      "2025-2026 is exploratory only because it has been used in previous research; OOS 2023-2024 is not virgin lockbox.",
      "P-values are one-sample t-tests and Holm adjusted within split; serial dependence and overlapping event clusters mean they are descriptive, not definitive."
      ]
    }
    (out/"run_manifest.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    with (out/"SHA256SUMS.txt").open("w",encoding="utf-8") as f:
        for p in sorted(out.iterdir()):
            if p.is_file() and p.name!="SHA256SUMS.txt": f.write(f"{sha256(p)}  {p.name}\n")
    print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__": main()

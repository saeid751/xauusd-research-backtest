#!/usr/bin/env python3
import argparse, json, re
from pathlib import Path
import numpy as np
import pandas as pd
TP=(1,2,3,4,5)
MODES=("FIXED_PATTERN_SL","BREAK_EVEN_AT_1R","TRAIL_5_M1_STRUCTURE_AFTER_1R")
HOLD=240

def load(root):
    fs=sorted(p for p in Path(root).glob("M1_20??_??.csv") if (lambda m:m and 2016<=int(m.group(1))<=2024)(re.fullmatch(r"M1_(20\d{2})_(0[1-9]|1[0-2])",p.stem)))
    if len(fs)!=108: raise RuntimeError(f"Expected 108 DEV/VAL files, got {len(fs)}")
    a=[]
    for p in fs:
        d=pd.read_csv(p); x=pd.DataFrame({"timestamp":pd.to_datetime(pd.to_numeric(d.time,errors="coerce"),unit="s",utc=True,errors="coerce")})
        for c in ("open","high","low","close"): x[c]=pd.to_numeric(d[c],errors="coerce")
        x=x.dropna().sort_values("timestamp")
        x=x[(x.high>=x[["open","close","low"]].max(axis=1))&(x.low<=x[["open","close","high"]].min(axis=1))]
        a.append(x)
    m=pd.concat(a,ignore_index=True).sort_values("timestamp")
    dup=m[m.timestamp.duplicated(keep=False)]
    for t,g in dup.groupby("timestamp"):
        if len(g[["open","high","low","close"]].drop_duplicates())>1: raise RuntimeError(f"Conflicting duplicate {t}")
    return m.drop_duplicates("timestamp").reset_index(drop=True),len(fs)

def series(m):
    out={"M1":m[["timestamp","open","high","low","close"]].copy()}
    z=m.set_index("timestamp").resample("5min",label="left",closed="left").agg(open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),n=("close","count")).dropna()
    out["M5"]=z[z.n==5].reset_index()[["timestamp","open","high","low","close"]]
    return out

def shape(x):
    x=np.asarray(x,float); x=x-x[0]; s=np.std(np.diff(x)); return x/(s if s>1e-12 else 1)

def orient(p,x):
    a=shape(p); best=(-2,"flat")
    for v,n in ((x,"direct"),(x[::-1],"reverse"),(-x,"inverse"),((-x)[::-1],"reverse_inverse")):
        b=shape(v)
        if np.std(b)>1e-12:
            c=float(np.corrcoef(a,b)[0,1])
            if np.isfinite(c) and c>best[0]: best=(c,n)
    return best

def idx(ts,t):
    t=pd.Timestamp(t); i=int(ts.searchsorted(t)); return i if i<len(ts) and ts.iloc[i]==t else None

def sim(a,i,side,entry,sl,tp,mode):
    ts,op,hi,lo,cl=a; risk=abs(entry-sl); target=entry+side*risk*tp; stop=sl
    for j in range(i,min(len(ts),i+HOLD)):
        if j>i and (ts[j]-ts[j-1]).total_seconds()>14400: return cl[j-1],j-1,"DATA_GAP_EXIT",stop,target,risk
        o,h,l,c=map(float,(op[j],hi[j],lo[j],cl[j]))
        so=o<=stop if side>0 else o>=stop; st=l<=stop if side>0 else h>=stop
        to=o>=target if side>0 else o<=target; tt=h>=target if side>0 else l<=target
        if so: return o,j,"SL_GAP",stop,target,risk
        if st and tt: return stop,j,"SL_TP_SAME_BAR_SL_FIRST",stop,target,risk
        if st: return stop,j,"SL",stop,target,risk
        if to or tt: return target,j,"TP",stop,target,risk
        favorable=(h-entry) if side>0 else (entry-l)
        if favorable>=risk:
            if mode=="BREAK_EVEN_AT_1R": stop=max(stop,entry) if side>0 else min(stop,entry)
            elif mode=="TRAIL_5_M1_STRUCTURE_AFTER_1R":
                k=max(i,j-4); q=float(np.min(lo[k:j+1])) if side>0 else float(np.max(hi[k:j+1]))
                if side>0 and q<c and q>stop: stop=q
                if side<0 and q>c and q<stop: stop=q
    j=min(len(ts),i+HOLD)-1
    return cl[j],j,"TIME_EXIT",stop,target,risk

def stats(g):
    if not len(g): return {"n":0,"win_rate":np.nan,"expectancy_R":np.nan,"PF":np.nan,"max_DD_R":np.nan}
    r=g.R.to_numpy(float); w=r[r>0].sum(); l=-r[r<0].sum(); e=np.cumsum(r); dd=e-np.maximum.accumulate(e)
    return {"n":len(r),"win_rate":float((r>0).mean()),"expectancy_R":float(r.mean()),"PF":float(w/l) if l else np.inf,"max_DD_R":float(dd.min()),
            "TP":int((g.exit=="TP").sum()),"SL":int(g.exit.str.startswith("SL").sum()),"TIME":int((g.exit=="TIME_EXIT").sum())}

def main():
    p=argparse.ArgumentParser()
    for x in ("m1-root","occurrences","candidate-screen","out"): p.add_argument("--"+x,required=True)
    a=p.parse_args(); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    m,nfiles=load(a.m1_root); ss=series(m); occ=pd.read_csv(a.occurrences); cand=pd.read_csv(a.candidate_screen)
    cand["id"]=cand.timeframe.astype(str)+"|"+cand.length.astype(str)+"|"+cand.signature.astype(str)
    cand=cand[cand.timeframe.isin(["M1","M5"])]
    occ=occ[occ.candidate_id.isin(cand.id)]
    mt=pd.Series(m.timestamp); arr=(m.timestamp.tolist(),m.open.to_numpy(float),m.high.to_numpy(float),m.low.to_numpy(float),m.close.to_numpy(float))
    trades=[]; skips=[]
    for _,c in cand.iterrows():
        tf=c.timeframe; L=int(c.length); f=ss[tf]; ts=f.timestamp; pi=idx(ts,c.first_timestamp_DEV)
        if pi is None or pi+L+5>=len(f): skips.append((c.id,"NO_DEV_PROTOTYPE")); continue
        proto=f.close.to_numpy(float)[pi:pi+L]; pe=pi+L-1; pr=float(f.close.iloc[pe+5]/f.close.iloc[pe]-1)
        if not np.isfinite(pr) or abs(pr)<1e-12: skips.append((c.id,"ZERO_PROTO_H5")); continue
        base=1 if pr>0 else -1
        for _,o in occ[occ.candidate_id==c.id].iterrows():
            st=idx(ts,o.start_timestamp)
            if st is None or st+L>len(f): skips.append((c.id,"BAD_OCCURRENCE")); continue
            en=st+L-1
            if str(ts.iloc[en])!=str(pd.Timestamp(o.end_timestamp)): skips.append((c.id,"END_MISMATCH")); continue
            corr,ori=orient(proto,f.close.to_numpy(float)[st:st+L])
            if corr<.90: skips.append((c.id,"DEV_PROTO_CORR_LT_0.90")); continue
            side=base*(-1 if ori in ("inverse","reverse_inverse") else 1)
            pat=f.iloc[st:st+L]; lo0=float(pat.low.min()); hi0=float(pat.high.max()); ei=st+L
            if ei>=len(f): skips.append((c.id,"NO_NEXT_TF_BAR")); continue
            et=ts.iloc[ei]; mi=idx(mt,et)
            if mi is None: skips.append((c.id,"NO_M1_ENTRY")); continue
            entry=float(m.open.iloc[mi]); sl=lo0 if side>0 else hi0
            if side*(entry-sl)<=0: skips.append((c.id,"STRUCTURAL_SL_WRONG_SIDE")); continue
            for mode in MODES:
                for tp in TP:
                    px,xi,why,finalsl,target,risk=sim(arr,mi,side,entry,sl,tp,mode)
                    trades.append({"candidate":c.id,"tf":tf,"split":o.split,"entry_time":str(et),"side":side,"orientation":ori,"corr_DEV_proto":corr,
                        "pattern_low":lo0,"pattern_high":hi0,"entry":entry,"SL_pattern":sl,"final_SL":finalsl,"TP_R":tp,"mode":mode,
                        "exit":why,"exit_time":str(arr[0][xi]),"exit_price":float(px),"R":side*(float(px)-entry)/risk})
    t=pd.DataFrame(trades)
    if t.empty: raise RuntimeError("No trades simulated")
    rows=[]
    for (cid,tf,sp,mode,tp),g in t.groupby(["candidate","tf","split","mode","TP_R"]):
        rows.append({"candidate":cid,"tf":tf,"split":sp,"mode":mode,"TP_R":tp,**stats(g)})
    pd.DataFrame(rows).to_csv(out/"summary_by_candidate_split.csv",index=False)
    t.to_csv(out/"trades.csv",index=False); pd.DataFrame(skips,columns=["candidate","reason"]).to_csv(out/"skips.csv",index=False)
    audit={"status":"COMPLETED","source_months":nfiles,"M1_rows":len(m),"candidate_count":len(cand),"occurrences_input":len(occ),"trades":len(t),"skips":len(skips),
      "TP_R":list(TP),"SL":"Pattern window low for long; pattern window high for short; no ATR or fixed-distance stop.",
      "direction":"DEV prototype's next-five-timeframe-bar close return; inverse orientations reverse side; same DEV prototype used in VAL.",
      "entry":"Next timeframe bar's first M1 open.","management":list(MODES),"hold_M1_bars":HOLD,
      "execution":"Single BID OHLC; same-bar SL/TP resolves SL first; stop gaps at open; TP at limit; 4h data gaps exit at prior close; no ASK/spread/slippage/commission.",
      "caveats":["The 11 candidate screen used DEV and VAL; VAL is exploratory/selection-biased.","Only M1/M5 shortlisted signatures tested, not all common signatures.","M5 is derived from M1; only BID available.","No portfolio-level single-position conflicts or partial exits.","2025+ lockbox excluded. Not a validated strategy."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    print(json.dumps({"status":"COMPLETED","trades":len(t),"skips":len(skips),"candidates":len(cand),"output":str(out)},indent=2))
if __name__=="__main__": main()

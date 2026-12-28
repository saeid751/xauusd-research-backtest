#!/usr/bin/env python3
from __future__ import annotations
import argparse, hashlib, json, math, re
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd

RULES={"M5":"5min","M15":"15min","M30":"30min","H1":"1h","H4":"4h","D1":"1D","W1":"1W","MN1":"1MS"}
LENGTHS=("M1","M5","M15","M30","H1","H4","D1","W1","MN1")
MAX_WINDOWS=250_000
CORR_THRESHOLD=0.90
DEV_START,DEV_END="2016-01-01","2022-12-31 23:59:59.999999"
VAL_START,VAL_END="2023-01-01","2024-12-31 23:59:59.999999"

def sha256_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def load_m1(root):
    files=[]
    for p in sorted(Path(root).glob("M1_20??_??.csv")):
        m=re.fullmatch(r"M1_(20\d{2})_(0[1-9]|1[0-2])",p.stem)
        if m and 2016<=int(m.group(1))<=2024: files.append(p)
    if len(files)!=108: raise RuntimeError(f"Expected 108 DEV/VAL M1 files, found {len(files)}")
    frames=[]; manifest=[]
    for p in files:
        d=pd.read_csv(p,sep=",",engine="c",low_memory=False)
        ts=pd.to_datetime(pd.to_numeric(d["time"],errors="coerce"),unit="s",utc=True,errors="coerce")
        x=pd.DataFrame({"timestamp":ts})
        for c in ("open","high","low","close"): x[c]=pd.to_numeric(d[c],errors="coerce")
        x=x.dropna().sort_values("timestamp")
        ok=(x.high>=x[["open","close","low"]].max(axis=1))&(x.low<=x[["open","close","high"]].min(axis=1))
        x=x.loc[ok]; frames.append(x)
        manifest.append({"file":p.name,"bytes":p.stat().st_size,"sha256":sha256_file(p),"rows_valid":len(x)})
    m1=pd.concat(frames,ignore_index=True).sort_values("timestamp")
    dup=m1[m1.timestamp.duplicated(keep=False)]
    for stamp,g in dup.groupby("timestamp",sort=False):
        if len(g[["open","high","low","close"]].drop_duplicates())>1: raise RuntimeError(f"Conflicting OHLC duplicate at {stamp}")
    m1=m1.drop_duplicates("timestamp",keep="first").reset_index(drop=True)
    return m1,manifest

def build_series(m1):
    out={"M1":m1[["timestamp","open","high","low","close"]].copy()}
    base=m1.set_index("timestamp")
    for tf,rule in RULES.items():
        a=base.resample(rule,label="left",closed="left").agg(
            open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),n=("close","count")
        ).dropna(subset=["open","high","low","close"])
        if tf in ("M5","M15","M30","H1","H4"):
            a=a[a.n=={"M5":5,"M15":15,"M30":30,"H1":60,"H4":240}[tf]]
        elif tf=="D1": a=a[a.n>=600]
        elif tf=="W1": a=a[a.n>=1800]
        elif tf=="MN1": a=a[a.n>=6000]
        out[tf]=a.reset_index()[["timestamp","open","high","low","close"]]
    return out

def split_frame(df,split):
    lo,hi=(DEV_START,DEV_END) if split=="DEV" else (VAL_START,VAL_END)
    return df[(df.timestamp>=pd.Timestamp(lo,tz="UTC"))&(df.timestamp<=pd.Timestamp(hi,tz="UTC"))].reset_index(drop=True)

def contiguous_segments(df,tf):
    if len(df)<2: return []
    seconds={"M1":60,"M5":300,"M15":900,"M30":1800,"H1":3600,"H4":14400,"D1":86400,"W1":604800,"MN1":2419200}[tf]
    # Use timedelta arithmetic; int64 datetime units vary across pandas resolutions.
    ts=pd.to_datetime(df.timestamp,utc=True,errors="coerce")
    gaps=ts.diff().dt.total_seconds().to_numpy()
    gap_limit=seconds*1.75
    # H4/D1 bridge normal MT5 daily/weekend closures; no missing bars are synthesized.
    if tf=="H4": gap_limit=60*60*60
    elif tf=="D1": gap_limit=96*60*60
    cuts=np.where(gaps>gap_limit)[0]
    bounds=np.r_[0,cuts,len(df)]
    return [df.iloc[bounds[i]:bounds[i+1]].reset_index(drop=True)
      for i in range(len(bounds)-1) if bounds[i+1]-bounds[i]>=18]

def paa_codes(windows):
    n,L=windows.shape
    x=np.log(np.maximum(windows,1e-12)); x=x-x[:,0:1]
    scale=np.std(np.diff(x,axis=1),axis=1); scale=np.where(scale>1e-10,scale,1.0)
    x=x/scale[:,None]
    paa=np.stack([x[:,(i*L)//8:max((i+1)*L//8,(i*L)//8+1)].mean(axis=1) for i in range(8)],axis=1)
    q=np.digitize(paa,[-1.0,-0.35,0.35,1.0]).astype(np.uint8)
    variants=[q,q[:,::-1],4-q,(4-q)[:,::-1]]
    vals=[]
    for z in variants:
        code=np.zeros(n,dtype=np.uint64)
        for k in range(8): code=code*5+z[:,k].astype(np.uint64)
        vals.append(code)
    return np.min(np.stack(vals),axis=0)

def paa_codes_from_series(close, starts, length):
    """Vectorized, chunk-friendly equivalent of paa_codes for windows in one close series."""
    close=np.asarray(close,dtype=np.float64)
    starts=np.asarray(starts,dtype=np.int64)
    if len(starts)==0: return np.empty(0,dtype=np.uint64)
    logp=np.log(np.maximum(close,1e-12))
    windows=np.lib.stride_tricks.sliding_window_view(logp,int(length))[starts]
    x=windows-windows[:,0:1]
    scale=np.std(np.diff(x,axis=1),axis=1)
    scale=np.where(scale>1e-10,scale,1.0)
    x=x/scale[:,None]
    paa=np.stack([x[:,(i*length)//8:max((i+1)*length//8,(i*length)//8+1)].mean(axis=1) for i in range(8)],axis=1)
    q=np.digitize(paa,[-1.0,-0.35,0.35,1.0]).astype(np.uint8)
    variants=(q,q[:,::-1],4-q,(4-q)[:,::-1])
    vals=[]
    for z in variants:
        code=np.zeros(len(starts),dtype=np.uint64)
        for k in range(8): code=code*5+z[:,k].astype(np.uint64)
        vals.append(code)
    return np.min(np.stack(vals),axis=0)

def zshape(v):
    v=np.asarray(v,dtype=float); v=v-v[0]
    s=np.std(np.diff(v))
    return v/(s if s>1e-12 else 1.0)

def corr_orientation(proto,candidate):
    a=zshape(proto)
    if not np.isfinite(a).all() or np.std(a)<=1e-12: return 0.0,"flat"
    variants=[
      (candidate,"direct"),
      (candidate[::-1],"reverse"),
      (-candidate,"inverse"),
      ((-candidate)[::-1],"reverse_inverse")
    ]
    best=-2.0; label="direct"
    for v,name in variants:
        z=zshape(v)
        if np.std(z)<=1e-12: continue
        score=float(np.corrcoef(a,z)[0,1])
        if np.isfinite(score) and score>best: best=score; label=name
    return (best,label) if best>-2 else (0.0,"flat")

def locate_prototype(segments,target):
    target=pd.to_datetime(target,utc=True,errors="coerce")
    if pd.isna(target): return None
    for seg_no,seg in enumerate(segments):
        ts=seg.timestamp
        i=int(ts.searchsorted(target))
        if i<len(seg) and ts.iloc[i]==target:
            return seg_no,i
    return None

def candle_metrics(w):
    o=w.open.to_numpy(float); h=w.high.to_numpy(float); l=w.low.to_numpy(float); c=w.close.to_numpy(float)
    r=np.maximum(h-l,0); safe=np.where(r>1e-12,r,np.nan)
    b=c-o; up=h-np.maximum(o,c); dn=np.minimum(o,c)-l
    br=np.abs(b)/safe; ur=up/safe; dr=dn/safe
    d=np.sign(b); d=d[d!=0]; cd=np.sign(np.diff(c)); cd=cd[cd!=0]
    path=float(np.abs(np.diff(c)).sum()); start=float(c[0])
    def run(mask):
        best=cur=0
        for z in mask: cur=cur+1 if z else 0; best=max(best,cur)
        return best
    return {
      "window_net_return":float(c[-1]/start-1) if start else np.nan,
      "window_range_pct":float((h.max()-l.min())/start) if start else np.nan,
      "path_efficiency":float(abs(c[-1]-c[0])/path) if path>0 else 0.0,
      "max_favorable_excursion":float((h.max()-c[0])/start) if start else np.nan,
      "max_adverse_excursion":float((l.min()-c[0])/start) if start else np.nan,
      "mean_range_pct":float(np.nanmean(r/start)) if start else np.nan,
      "mean_body_to_range":float(np.nanmean(br)) if np.isfinite(br).any() else np.nan,
      "mean_upper_wick_to_range":float(np.nanmean(ur)) if np.isfinite(ur).any() else np.nan,
      "mean_lower_wick_to_range":float(np.nanmean(dr)) if np.isfinite(dr).any() else np.nan,
      "bullish_fraction":float(np.mean(b>0)),"bearish_fraction":float(np.mean(b<0)),
      "doji_fraction":float(np.nanmean(br<=0.10)),
      "candle_direction_changes":int(np.sum(d[1:]!=d[:-1])) if len(d)>1 else 0,
      "close_direction_changes":int(np.sum(cd[1:]!=cd[:-1])) if len(cd)>1 else 0,
      "max_bullish_run":run(b>0),"max_bearish_run":run(b<0)
    }

def write_partitioned_csv(df, out_dir, stem, rows_per_part=40000):
    """Write large occurrence evidence as bounded CSV parts with a verifiable manifest."""
    parts=[]
    for part_no,start in enumerate(range(0,len(df),rows_per_part),1):
        path=out_dir/f"{stem}.part-{part_no:04d}.csv"
        chunk=df.iloc[start:start+rows_per_part]
        chunk.to_csv(path,index=False)
        parts.append({"file":path.name,"rows":len(chunk),"bytes":path.stat().st_size,"sha256":sha256_file(path)})
    return {"format":"csv_parts","rows_total":len(df),"rows_per_part":rows_per_part,
            "part_count":len(parts),"parts":parts}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-root",required=True); ap.add_argument("--ranking",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    rank=pd.read_csv(a.ranking)
    required={"timeframe","length","signature","occurrences_DEV","occurrences_VAL","h5_n_DEV","h5_n_VAL",
      "h5_mean_DEV","h5_mean_VAL","h5_positive_fraction_DEV","h5_positive_fraction_VAL","first_timestamp_DEV","first_timestamp_VAL"}
    if not required.issubset(rank.columns): raise RuntimeError(f"Ranking CSV missing {sorted(required-set(rank.columns))}")
    # Evaluate the complete frozen 801-signature common DEV/VAL universe; do not preselect on forward returns.
    cand=rank.copy()
    if cand.empty: raise RuntimeError("No candidates passed the DEV/VAL exploratory screen")
    cand["signature"]=cand.signature.astype(str)
    cand["candidate_id"]=cand.timeframe.astype(str)+"|"+cand.length.astype(str)+"|"+cand.signature.astype(str)
    if len(cand)!=801: raise RuntimeError(f"Expected frozen 801 candidates, found {len(cand)}")
    if cand.candidate_id.nunique()!=len(cand): raise RuntimeError("Duplicate candidate_id in frozen ranking")
    if cand.duplicated(["timeframe","length","signature"]).any(): raise RuntimeError("Canonical signature collision within timeframe/length; refusing ambiguous mapping")
    m1,manifest=load_m1(Path(a.m1_root)); series=build_series(m1)
    occurrence_rows=[]; scan_stats={}
    for tf in LENGTHS:
      for split in ("DEV","VAL"):
        frame=split_frame(series[tf],split)
        segs=contiguous_segments(frame,tf)
        sub=cand[cand.timeframe==tf]
        if sub.empty: continue
        for L,gc in sub.groupby("length"):
          targets={int(s):cid for s,cid in zip(gc.signature,gc.candidate_id)}
          hits=defaultdict(list); total=sampled=0
          for seg_no,seg in enumerate(segs):
            close=seg.close.to_numpy(float); n=len(close)-int(L)+1
            if n<=0: continue
            stride=max(1,int(math.ceil(n/MAX_WINDOWS)))
            starts=np.arange(0,n,stride,dtype=np.int64)
            total+=n; sampled+=len(starts)
            for off in range(0,len(starts),20000):
              ss=starts[off:off+20000]
              codes=paa_codes_from_series(close,ss,int(L))
              for idx,code in zip(ss,codes):
                code=int(code)
                if code in targets: hits[code].append((seg_no,int(idx)))
          scan_stats[f"{tf}_{split}_L{L}"]={"segments":len(segs),"all_windows":total,"sampled_windows":sampled,"target_signatures":len(targets)}
          for code,locs in hits.items():
            cid=targets[code]
            candidate_row=cand[cand.candidate_id==cid].iloc[0]
            prototype_time=candidate_row[f"first_timestamp_{split}"]
            proto_loc=locate_prototype(segs,prototype_time)
            if proto_loc is None:
              raise RuntimeError(f"Stored discovery prototype timestamp not found for {cid}/{split}: {prototype_time}")
            proto_seg,proto_idx=proto_loc
            proto_segment=segs[proto_seg]
            if proto_idx+int(L)>len(proto_segment):
              raise RuntimeError(f"Stored prototype window is incomplete for {cid}/{split}")
            proto=proto_segment.close.to_numpy(float)[proto_idx:proto_idx+int(L)]
            proto_net=float(proto[-1]/proto[0]-1) if proto[0] else np.nan
            locs.sort()
            kept=[]; last_by_segment={}
            for seg_no,idx in locs:
              if idx-last_by_segment.get(seg_no,-int(L))>=int(L):
                kept.append((seg_no,idx)); last_by_segment[seg_no]=idx
            for seg_no,idx in kept:
              seg=segs[seg_no]; close=seg.close.to_numpy(float)
              window=seg.iloc[idx:idx+int(L)]
              corr,orientation=corr_orientation(proto,close[idx:idx+int(L)])
              if corr<CORR_THRESHOLD: continue
              row={"candidate_id":cid,"timeframe":tf,"split":split,"length":int(L),"signature":str(code),
                "segment":seg_no,"start_timestamp":str(seg.timestamp.iloc[idx]),
                "end_timestamp":str(seg.timestamp.iloc[idx+int(L)-1]),
                "correlation":corr,"orientation_to_prototype":orientation,
                "prototype_net_return":proto_net,"prototype_timestamp":str(proto_segment.timestamp.iloc[proto_idx]),"prototype_segment":proto_seg,"occurrence_net_direction":int(np.sign(float(window.close.iloc[-1]/window.close.iloc[0]-1)))}
              row.update(candle_metrics(window))
              base=float(close[idx+int(L)-1])
              for h in (1,3,5,10):
                row[f"forward_h{h}"]=float(close[idx+int(L)-1+h]/base-1) if idx+int(L)-1+h<len(close) else np.nan
              occurrence_rows.append(row)
    occ=pd.DataFrame(occurrence_rows)
    if occ.empty: raise RuntimeError("No exact-correlation candidate occurrences found")
    horizons=(1,3,5,10)
    features=["window_net_return","window_range_pct","path_efficiency","max_favorable_excursion","max_adverse_excursion",
      "mean_range_pct","mean_body_to_range","mean_upper_wick_to_range","mean_lower_wick_to_range",
      "bullish_fraction","bearish_fraction","doji_fraction","candle_direction_changes","close_direction_changes",
      "max_bullish_run","max_bearish_run","correlation"]
    summary=[]
    for (cid,tf,split),g in occ.groupby(["candidate_id","timeframe","split"]):
      r={"candidate_id":cid,"timeframe":tf,"split":split,"occurrences_found":len(g),
        "correlation_min":float(g.correlation.min()),"correlation_mean":float(g.correlation.mean()),
        "inverse_count":int((g.orientation_to_prototype=="inverse").sum()),
        "reverse_count":int((g.orientation_to_prototype=="reverse").sum()),
        "reverse_inverse_count":int((g.orientation_to_prototype=="reverse_inverse").sum()),
        "direct_count":int((g.orientation_to_prototype=="direct").sum()),
        "direction_positive_fraction":float((g.occurrence_net_direction>0).mean())}
      for f in features: r[f]=float(g[f].mean())
      for h in horizons:
        v=g[f"forward_h{h}"].dropna()
        r[f"h{h}_n"]=len(v); r[f"h{h}_mean"]=float(v.mean()) if len(v) else np.nan
        r[f"h{h}_median"]=float(v.median()) if len(v) else np.nan
        r[f"h{h}_positive_fraction"]=float((v>0).mean()) if len(v) else np.nan
      summary.append(r)
    sm=pd.DataFrame(summary)
    dev=sm[sm.split=="DEV"].drop(columns="split")
    val=sm[sm.split=="VAL"].drop(columns="split")
    both=dev.merge(val,on=["candidate_id","timeframe"],suffixes=("_DEV","_VAL"),how="inner")
    both["h5_positive_both"]=(both.h5_mean_DEV>0)&(both.h5_mean_VAL>0)
    both["h5_pos_fraction_both"]=(both.h5_positive_fraction_DEV>=0.55)&(both.h5_positive_fraction_VAL>=0.55)
    both["occurrences_10_each"]=(both.occurrences_found_DEV>=10)&(both.occurrences_found_VAL>=10)
    both=both.sort_values(["h5_positive_both","h5_pos_fraction_both","occurrences_found_VAL","occurrences_found_DEV"],ascending=False)
    occurrence_parts=write_partitioned_csv(occ,out,"all_candidate_occurrences",rows_per_part=40000)
    sm.to_csv(out/"candidate_occurrence_summary_by_split.csv",index=False)
    both.to_csv(out/"candidate_dev_val_full_occurrence_comparison.csv",index=False)
    (out/"all_candidate_occurrences_manifest.json").write_text(
      json.dumps(occurrence_parts,indent=2,ensure_ascii=False),encoding="utf-8")
    audit={"status":"FULL_OCCURRENCE_EXPANSION_COMPLETED","candidate_signatures":len(cand),
      "source_months_loaded":len(manifest),"source_rows_after_dedupe":len(m1),
      "source_first":str(m1.timestamp.min()),"source_last":str(m1.timestamp.max()),
      "derived_timeframes":list(series),"occurrence_rows":len(occ),
      "occurrence_parts":occurrence_parts,
      "candidates_with_occurrences":int(occ.candidate_id.nunique()),
      "scan_stats":scan_stats,"source_file_manifest":manifest,
      "note":"Full expansion is limited to the candidates passing the current DEV/VAL screen. It scans deterministic sampled windows with the same PAA signature, removes overlaps, verifies exact correlation >=0.90, records orientation and candle/forward-return metrics. 2025+ lockbox excluded. Single-quote OHLC only; not a cost-aware trading backtest."}
    (out/"full_occurrence_audit.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
    (out/"README.md").write_text(
      "# Path B LiteFinance — full occurrence expansion for 801 exploratory candidates\n\n"
      "This stage scans DEV and VAL for sampled windows whose canonical PAA signature matches the frozen 801-signature common DEV/VAL candidate universe, then verifies shape correlation at or above 0.90. It records accepted occurrences in deterministic CSV parts (40,000 rows maximum per file), with a SHA-256 manifest, the best orientation to the prototype, OHLC candle metrics, and forward close returns at 1/3/5/10 bars.\n\n"
      "The 801 candidates were pre-screened from DEV/VAL data, so this is still selection-biased exploratory research. The output is not an executable setup or validated backtest. The source is single-quote M1 OHLC; no Bid/Ask pairing, fills, SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or lockbox test is included. 2025+ remains excluded.\n",
      encoding="utf-8")
    print(json.dumps({"status":audit["status"],"shortlist_candidates":len(cand),
      "occurrence_rows":len(occ),"candidates_with_occurrences":audit["candidates_with_occurrences"],
      "occurrence_parts":occurrence_parts["part_count"],"out":str(out)},indent=2))

if __name__=="__main__": main()

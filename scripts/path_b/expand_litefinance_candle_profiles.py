#!/usr/bin/env python3
from __future__ import annotations
import argparse, ast, json, re, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

RULES={"M5":"5min","M15":"15min","M30":"30min","H1":"1h","H4":"4h","D1":"1D","W1":"1W","MN1":"1MS"}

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
    if len(files)!=108: raise RuntimeError(f"Expected 108 DEV/VAL files, found {len(files)}")
    frames=[]; manifest=[]
    for p in files:
        d=pd.read_csv(p,sep=",",engine="c",low_memory=False)
        if "time" not in d: raise RuntimeError(f"Missing Unix epoch time: {p.name}")
        x=pd.DataFrame({"timestamp":pd.to_datetime(pd.to_numeric(d["time"],errors="coerce"),unit="s",utc=True,errors="coerce")})
        for c in ("open","high","low","close"):
            if c not in d: raise RuntimeError(f"Missing {c}: {p.name}")
            x[c]=pd.to_numeric(d[c],errors="coerce")
        x=x.dropna().sort_values("timestamp")
        ok=(x.high>=x[["open","close","low"]].max(axis=1))&(x.low<=x[["open","close","high"]].min(axis=1))
        x=x.loc[ok]; frames.append(x)
        manifest.append({"file":p.name,"bytes":p.stat().st_size,"sha256":sha256_file(p),"rows_valid":len(x)})
    m1=pd.concat(frames,ignore_index=True).sort_values("timestamp")
    dup=m1[m1.timestamp.duplicated(keep=False)]
    for stamp,g in dup.groupby("timestamp",sort=False):
        if len(g[["open","high","low","close"]].drop_duplicates())>1: raise RuntimeError(f"Conflicting duplicate OHLC at {stamp}")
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

def event_obj(s):
    try: return ast.literal_eval(s) if isinstance(s,str) and s.strip() else {}
    except Exception: return {}

def weighted_event(g,h):
    vals=[]
    for s in g.forward_event_study:
        z=event_obj(s).get(h,{})
        n=int(z.get("n",0) or 0)
        if n>0 and z.get("mean_return") is not None:
            vals.append((n,float(z["mean_return"]),float(z.get("positive_fraction",np.nan))))
    n=sum(x[0] for x in vals)
    if not n: return (0,np.nan,np.nan)
    mean=sum(k*v for k,v,_ in vals)/n
    valid=[(k,p) for k,_,p in vals if np.isfinite(p)]
    pos=sum(k*p for k,p in valid)/sum(k for k,_ in valid) if valid else np.nan
    return n,mean,pos

def candidates_from_motifs(m):
    m=m.copy(); m["signature"]=m.signature.astype(str)
    m["first_timestamp"]=pd.to_datetime(m.first_timestamp,utc=True,errors="coerce")
    m["last_timestamp"]=pd.to_datetime(m.last_timestamp,utc=True,errors="coerce")
    rows=[]; keys=["timeframe","length","signature","split"]
    for k,g in m.groupby(keys,sort=False):
        r=dict(zip(keys,k)); r["occurrences"]=int(g.occurrences.sum())
        r["first_timestamp"]=g.first_timestamp.min(); r["last_timestamp"]=g.last_timestamp.max()
        for h in ("h1","h3","h5","h10"):
            n,mean,pos=weighted_event(g,h)
            r[h+"_n"]=n; r[h+"_mean"]=mean; r[h+"_positive_fraction"]=pos
        rows.append(r)
    grouped=pd.DataFrame(rows)
    d=grouped[grouped.split=="DEV"].drop(columns="split")
    v=grouped[grouped.split=="VAL"].drop(columns="split")
    both=d.merge(v,on=["timeframe","length","signature"],suffixes=("_DEV","_VAL"),how="inner")
    both["candidate_id"]=both.timeframe.astype(str)+"|"+both.length.astype(str)+"|"+both.signature.astype(str)
    both["h5_sign_consistent"]=np.sign(both.h5_mean_DEV)==np.sign(both.h5_mean_VAL)
    return grouped,both

def candle_metrics(w):
    o=w.open.to_numpy(float); h=w.high.to_numpy(float); l=w.low.to_numpy(float); c=w.close.to_numpy(float)
    r=np.maximum(h-l,0); safe=np.where(r>1e-12,r,np.nan)
    b=c-o; up=h-np.maximum(o,c); dn=np.minimum(o,c)-l
    br=np.abs(b)/safe; ur=up/safe; dr=dn/safe
    d=np.sign(b); d=d[d!=0]
    cd=np.sign(np.diff(c)); cd=cd[cd!=0]
    path=float(np.abs(np.diff(c)).sum()); start=float(c[0])
    def run(mask):
        best=cur=0
        for z in mask:
            cur=cur+1 if z else 0; best=max(best,cur)
        return best
    return {
      "bars":len(w),"net_return":float(c[-1]/start-1) if start else np.nan,
      "window_range_pct":float((h.max()-l.min())/start) if start else np.nan,
      "path_efficiency":float(abs(c[-1]-c[0])/path) if path>0 else 0.0,
      "max_favorable_excursion":float((h.max()-c[0])/start) if start else np.nan,
      "max_adverse_excursion":float((l.min()-c[0])/start) if start else np.nan,
      "mean_range_pct":float(np.nanmean(r/start)) if start else np.nan,
      "mean_body_to_range":float(np.nanmean(br)),
      "median_body_to_range":float(np.nanmedian(br)),
      "mean_upper_wick_to_range":float(np.nanmean(ur)),
      "mean_lower_wick_to_range":float(np.nanmean(dr)),
      "bullish_fraction":float(np.mean(b>0)),"bearish_fraction":float(np.mean(b<0)),
      "doji_fraction":float(np.nanmean(br<=0.10)),
      "upper_wick_dominant_fraction":float(np.nanmean(ur>dr)),
      "candle_direction_changes":int(np.sum(d[1:]!=d[:-1])) if len(d)>1 else 0,
      "close_direction_changes":int(np.sum(cd[1:]!=cd[:-1])) if len(cd)>1 else 0,
      "max_bullish_run":run(b>0),"max_bearish_run":run(b<0)
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-root",required=True); ap.add_argument("--motifs",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    m=pd.read_csv(a.motifs)
    need={"timeframe","split","length","signature","occurrences","first_timestamp","last_timestamp","forward_event_study"}
    if not need.issubset(m.columns): raise RuntimeError(f"Missing motif columns: {sorted(need-set(m.columns))}")
    m1,manifest=load_m1(Path(a.m1_root)); series=build_series(m1)
    grouped,cand=candidates_from_motifs(m)
    examples=[]
    for _,r in cand.iterrows():
        frame=series.get(r.timeframe)
        if frame is None: continue
        stamps=frame.timestamp
        for split in ("DEV","VAL"):
            for endpoint in ("first","last"):
                t=r[f"{endpoint}_timestamp_{split}"]
                if pd.isna(t): continue
                i=int(stamps.searchsorted(t))
                base={"candidate_id":r.candidate_id,"timeframe":r.timeframe,"length":int(r.length),
                      "signature":r.signature,"split":split,"endpoint":endpoint,"start_timestamp":str(t)}
                if i>=len(frame) or stamps.iloc[i]!=t:
                    examples.append({**base,"status":"TIMESTAMP_NOT_EXACT"}); continue
                j=i+int(r.length)
                if j>len(frame):
                    examples.append({**base,"status":"INSUFFICIENT_FOLLOWING_BARS"}); continue
                w=frame.iloc[i:j]
                examples.append({**base,"end_timestamp":str(w.timestamp.iloc[-1]),"status":"OK",**candle_metrics(w)})
    ex=pd.DataFrame(examples)
    valid=ex[ex.status=="OK"].copy()
    nonmetrics={"candidate_id","timeframe","length","signature","split","endpoint","start_timestamp","end_timestamp","status"}
    cols=[c for c in valid.columns if c not in nonmetrics]
    profiles=valid.groupby(["candidate_id","timeframe","length","signature","split"],as_index=False)[cols].mean()
    d=profiles[profiles.split=="DEV"].drop(columns="split")
    v=profiles[profiles.split=="VAL"].drop(columns="split")
    both=d.merge(v,on=["candidate_id","timeframe","length","signature"],suffixes=("_DEV","_VAL"),how="inner")
    report=cand.merge(both,on=["candidate_id","timeframe","length","signature"],how="left")
    report["candle_profile_available"]=report["mean_body_to_range_DEV"].notna()&report["mean_body_to_range_VAL"].notna()
    report["exploratory_rank"]=(
      report["h5_positive_fraction_VAL"].fillna(0)*0.45+
      report["h5_positive_fraction_DEV"].fillna(0)*0.25+
      report["h5_sign_consistent"].astype(float)*0.15+
      report["candle_profile_available"].astype(float)*0.15
    )
    report=report.sort_values(["exploratory_rank","occurrences_VAL","occurrences_DEV"],ascending=False)
    screen=report[(report.occurrences_DEV>=10)&(report.occurrences_VAL>=10)&
      (report.h5_n_DEV>=10)&(report.h5_n_VAL>=10)&
      (report.h5_mean_DEV>0)&(report.h5_mean_VAL>0)&
      (report.h5_positive_fraction_DEV>=0.55)&(report.h5_positive_fraction_VAL>=0.55)].copy()
    screen=screen.sort_values(["h5_positive_fraction_VAL","h5_mean_VAL","occurrences_VAL"],ascending=False)
    grouped.to_csv(out/"signature_split_summary.csv",index=False)
    cand.to_csv(out/"common_dev_val_signatures.csv",index=False)
    ex.to_csv(out/"candle_examples.csv",index=False)
    profiles.to_csv(out/"candle_profiles_by_split.csv",index=False)
    report.to_csv(out/"candidate_candle_ranking.csv",index=False)
    screen.to_csv(out/"candidate_screen.csv",index=False)
    table=["| Candidate | DEV / VAL occurrences | DEV / VAL H5 mean | DEV / VAL positive fraction |",
      "|---|---:|---:|---:|"]
    for _,z in screen.head(10).iterrows():
      table.append(f"| {z.candidate_id} | {int(z.occurrences_DEV)} / {int(z.occurrences_VAL)} | {z.h5_mean_DEV:.6f} / {z.h5_mean_VAL:.6f} | {z.h5_positive_fraction_DEV:.1%} / {z.h5_positive_fraction_VAL:.1%} |")
    screen_md=("# Exploratory DEV/VAL motif screen\n\n"
      f"Common signatures: {len(cand)}. Candidates passing the screen: {len(screen)}.\n\n"
      "Criteria: at least 10 occurrences and 10 sampled H5 observations in each split; positive H5 mean and at least 55% positive H5 outcomes in both DEV and VAL.\n\n"
      "This is a research shortlist only. It is not corrected for multiple testing and is not a trading signal. Forward event studies are capped by the discovery routine; candle profiles use representative first/last windows only. No Bid/Ask execution or cost-aware backtest.\n\n"
      + "\n".join(table)+"\n")
    (out/"candidate_screen.md").write_text(screen_md,encoding="utf-8")
    audit={"status":"CANDLE_PROFILE_EXPANSION_COMPLETED","source_months_loaded":len(manifest),
      "source_rows_after_dedupe":len(m1),"source_first":str(m1.timestamp.min()),"source_last":str(m1.timestamp.max()),
      "derived_timeframes":list(series),"source_file_manifest":manifest,"motif_rows":len(m),
      "unique_common_dev_val_signatures":len(cand),"exploratory_screen_candidates":len(screen),"candle_examples":len(ex),
      "valid_candle_examples":int((ex.status=="OK").sum()),"unmatched_examples":int((ex.status!="OK").sum()),
      "note":"Only first/last representative occurrences per signature/split are profiled. This is descriptive only, not a trading backtest. No Bid/Ask execution or multiple-testing correction. Prior motifs CSV did not persist per-match correlation_min values."}
    (out/"candle_expansion_audit.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
    (out/"README.md").write_text(
      "# Path B LiteFinance candle expansion\n\n"
      "Representative OHLC candle/path profiles for line-chart signatures common to DEV and VAL.\n\n"
      "- 2016-2024 M1 source only; 2025+ lockbox excluded.\n"
      "- M5 through MN1 derived from complete M1 bins only; no fill-forward.\n"
      "- First and last representative occurrence per signature/split only; not every occurrence.\n"
      "- Features: body/range, wick ratios, candle polarity, doji fraction, path efficiency, excursions, and direction changes.\n\n"
      "Limitations: descriptive motif expansion only, not an executable setup or validated backtest. Source has single-quote OHLC, no Bid/Ask pairing or fill simulation. No SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or profitability conclusion. Per-match correlation values were not persisted in the prior motifs CSV.\n",
      encoding="utf-8")
    print(json.dumps({"status":audit["status"],"months":len(manifest),"rows":len(m1),
      "motif_rows":len(m),"common_signatures":len(cand),"valid_examples":audit["valid_candle_examples"],
      "unmatched":audit["unmatched_examples"],"out":str(out)},indent=2))

if __name__=="__main__": main()

#!/usr/bin/env python3
"""Path B: line-chart-first recurring-shape discovery.

Read-only with respect to source candles. Writes reports only to --out.
Supports the PASS-only Dukascopy Parquet archive and local CSV/Parquet exports
(e.g. LiteFinance MT5). This is motif discovery / event study, not a trading
backtest and not evidence of profitability.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, os, re, subprocess, sys, tarfile, tempfile, time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import numpy as np
import pandas as pd

LENGTHS = (16, 24, 32, 48, 64, 96, 128)
TIMEFRAMES = {"M1":"1min","M5":"5min","M15":"15min","M30":"30min",
              "H1":"1h","H4":"4h","D1":"1D","W1":"1W","MN1":"1MS"}
DEV_START, DEV_END = "2016-01-01", "2022-12-31 23:59:59.999999"
VAL_START, VAL_END = "2023-01-01", "2024-12-31 23:59:59.999999"
MAX_WINDOWS = 250_000
MIN_OCCURRENCES = 3
CORR_THRESHOLD = 0.90

def sha256_file(p: Path) -> str:
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024), b""): h.update(b)
    return h.hexdigest()

def norm_name(s):
    return re.sub(r"[^a-z0-9]+","",str(s).lower())

def infer_tf(p: Path):
    s=(str(p.parent)+" "+p.name).upper()
    for tf in ("MN1","W1","D1","H4","H1","M30","M15","M5","M1"):
        if re.search(r"(^|[^A-Z0-9])"+tf+r"([^A-Z0-9]|$)",s): return tf
    return "M1"

def infer_side(p: Path):
    s=p.stem.lower()
    if re.search(r"(^|[_\-.])bid([_\-.]|$)",s): return "bid"
    if re.search(r"(^|[_\-.])ask([_\-.]|$)",s): return "ask"
    return "single"

def parse_to_utc(raw, source_tz, path):
    # MT5 LiteFinance export stores UTC Unix epoch seconds in the "time" column.
    # Detect epoch units explicitly; never reinterpret epoch integers as ns or guess a local timezone.
    numeric=pd.to_numeric(raw,errors="coerce")
    finite=numeric.dropna()
    if len(finite)==len(raw) and len(finite)>0:
        magnitude=abs(float(finite.median()))
        if 1e8 <= magnitude < 1e11:
            unit="s"
        elif 1e11 <= magnitude < 1e14:
            unit="ms"
        elif 1e14 <= magnitude < 1e17:
            unit="us"
        else:
            raise ValueError(f"Numeric timestamp is outside supported Unix epoch ranges in {path}: median={magnitude}")
        return pd.to_datetime(numeric,unit=unit,utc=True,errors="coerce")
    ts=pd.to_datetime(raw,errors="coerce")
    if getattr(ts.dt,"tz",None) is None:
        if not source_tz:
            raise ValueError(f"Naive timestamps in {path}; set --source-tz explicitly (no timezone is guessed)")
        ts=ts.dt.tz_localize(source_tz,ambiguous="NaT",nonexistent="NaT").dt.tz_convert("UTC")
    else:
        ts=ts.dt.tz_convert("UTC")
    return ts


def dedupe_timestamp(df, context):
    """Drop exact duplicate timestamp rows; reject conflicting OHLC at one timestamp."""
    if df.empty or not df.timestamp.duplicated(keep=False).any():
        return df
    dup=df[df.timestamp.duplicated(keep=False)]
    for stamp, grp in dup.groupby("timestamp", sort=False):
        if len(grp[["open","high","low","close"]].drop_duplicates()) > 1:
            raise RuntimeError(f"Conflicting OHLC rows at duplicate timestamp {stamp} in {context}")
    return df.drop_duplicates("timestamp", keep="first")

def read_frame(p: Path, source_tz=None):
    if p.suffix.lower()==".parquet":
        d=pd.read_parquet(p)
    else:
        d=pd.read_csv(p,sep=",",engine="c",low_memory=False)
    cols={norm_name(c):c for c in d.columns}
    if "date" in cols and "time" in cols:
        raw=d[cols["date"]].astype(str)+" "+d[cols["time"]].astype(str)
        ts=parse_to_utc(raw,source_tz,p)
        timecol=cols["date"]
    else:
        timecol=next((cols[k] for k in ("timestamputc","timestamp","datetime","date","time","timestampms") if k in cols),None)
        if timecol is None: raise ValueError(f"No recognizable timestamp column: {p}")
        raw=d[timecol]
        if norm_name(timecol)=="timestampms":
            ts=pd.to_datetime(pd.to_numeric(raw,errors="coerce"),unit="ms",utc=True,errors="coerce")
        else:
            ts=parse_to_utc(raw,source_tz,p)
    aliases={"open":("open","openprice"),"high":("high","highprice"),
             "low":("low","lowprice"),"close":("close","closeprice","last")}
    out=pd.DataFrame({"timestamp":ts})
    for target,keys in aliases.items():
        src=next((cols[k] for k in keys if k in cols),None)
        if src is None: raise ValueError(f"Missing {target} in {p}")
        out[target]=pd.to_numeric(d[src],errors="coerce")
    out=out.dropna(subset=["timestamp","open","high","low","close"])
    out=out.sort_values("timestamp")
    return out

def validate_manifest(root: Path):
    mp=root/"manifest.json"
    if not mp.is_file():
        return {"status":"NO_MANIFEST","note":"Local export: per-file SHA inventory will be generated; no PASS claim is inherited."}
    m=json.loads(mp.read_text(encoding="utf-8"))
    counts=m.get("dataset_status_counts",{})
    if counts.get("PASS")!=m.get("included_months_count"):
        raise RuntimeError("Manifest is not PASS-only or included_months_count is inconsistent")
    checked=0
    for month in m.get("months",[]):
        if month.get("status")!="PASS":
            raise RuntimeError(f"Non-PASS month present in PASS-only archive manifest: {month.get('month')}")
        for side in ("bid","ask"):
            item=month.get(side) or {}
            rel=item.get("path"); expected=item.get("sha256")
            if not rel or not expected: raise RuntimeError(f"Manifest lacks {side} path/SHA for {month.get('month')}")
            p=root/rel
            if not p.is_file(): raise RuntimeError(f"Manifest file missing: {rel}")
            actual=sha256_file(p)
            if actual.lower()!=expected.lower(): raise RuntimeError(f"Manifest SHA mismatch: {rel}")
            checked+=1
    return {"status":"PASS","dataset":m.get("dataset"),"included_months":m.get("included_months_count"),
            "files_sha256_verified":checked,"provider":m.get("provider"),"time_standard":m.get("time_standard")}

def file_year(p: Path):
    for part in p.parts:
        m=re.search(r"year=(20\d{2})",part,re.I)
        if m: return int(m.group(1))
    m=re.search(r"(20\d{2})[-_](0?[1-9]|1[0-2])",p.stem)
    return int(m.group(1)) if m else None

def load_sources(root: Path, source_tz=None):
    manifest_audit=validate_manifest(root)
    files=sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".parquet",".csv",".txt"))
    files=[p for p in files if not any(x in p.parts for x in (".git","outputs","reports","__pycache__"))]
    # Avoid loading pre-DEV data and the untouched 2025+ lockbox when filenames expose the year.
    files=[p for p in files if file_year(p) is None or 2011<=file_year(p)<=2024]
    if not files: raise RuntimeError(f"No DEV/VAL CSV/Parquet inputs under {root}")
    groups=defaultdict(lambda:defaultdict(list))
    file_records=[]
    for p in files:
        tf=infer_tf(p); side=infer_side(p)
        d=read_frame(p,source_tz)
        if d.empty: continue
        d=dedupe_timestamp(d, p)
        valid=(d.high>=d[["open","close","low"]].max(axis=1)) & (d.low<=d[["open","close","high"]].min(axis=1))
        d=d.loc[valid]
        groups[tf][side].append(d)
        file_records.append({"path":str(p.relative_to(root)),"bytes":p.stat().st_size,
                             "sha256":sha256_file(p),"rows_valid":int(len(d)),"timeframe":tf,"side":side})
    series={}
    pairing={}
    for tf, sides in groups.items():
        parts={}
        for side, frames in sides.items():
            if frames: parts[side]=dedupe_timestamp(pd.concat(frames,ignore_index=True).sort_values("timestamp"), f"{tf}/{side}")
        if "bid" in parts and "ask" in parts:
            b=parts["bid"].rename(columns={c:c+"_bid" for c in ("open","high","low","close")})
            a=parts["ask"].rename(columns={c:c+"_ask" for c in ("open","high","low","close")})
            m=b.merge(a,on="timestamp",how="inner",validate="one_to_one")
            for c in ("open","high","low","close"): m[c]=(m[c+"_bid"]+m[c+"_ask"])/2
            pairing[tf]={"bid_rows":len(b),"ask_rows":len(a),"exact_pairs":len(m),
                         "bid_only":len(b)-len(m),"ask_only":len(a)-len(m)}
            d=m[["timestamp","open","high","low","close"]]
        elif "single" in parts:
            d=parts["single"][["timestamp","open","high","low","close"]]
            pairing[tf]={"single_quote_rows":len(d),"bid_ask_pairing":"not_available"}
        else:
            continue
        d=dedupe_timestamp(d.sort_values("timestamp"), tf).reset_index(drop=True)
        series[tf]=d
    if not series: raise RuntimeError("No valid OHLC series found")
    # If only M1 is available, derive higher timeframes from actual M1 bars; no fill-forward.
    if "M1" in series:
        base=series["M1"].set_index("timestamp")
        for tf, rule in TIMEFRAMES.items():
            if tf=="M1" or tf in series: continue
            agg=base.resample(rule,label="left",closed="left").agg(
                open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),
                n=("close","count")).dropna(subset=["open","high","low","close"])
            if tf in ("M5","M15","M30","H1","H4"):
                expected={"M5":5,"M15":15,"M30":30,"H1":60,"H4":240}[tf]
                agg=agg[agg.n==expected]
            elif tf=="D1": agg=agg[agg.n>=600]
            elif tf=="W1": agg=agg[agg.n>=1800]
            elif tf=="MN1": agg=agg[agg.n>=6000]
            series[tf]=agg.reset_index()[["timestamp","open","high","low","close"]]
    return series,file_records,pairing,manifest_audit

def split_frame(df, split):
    if split=="HISTORICAL": lo,hi="2011-05-01","2015-12-31 23:59:59.999999"
    elif split=="DEV": lo,hi=DEV_START,DEV_END
    else: lo,hi=VAL_START,VAL_END
    x=df[(df.timestamp>=pd.Timestamp(lo,tz="UTC")) & (df.timestamp<=pd.Timestamp(hi,tz="UTC"))].copy()
    return x.reset_index(drop=True)

def contiguous_segments(df, tf):
    if len(df)<2: return []
    seconds={"M1":60,"M5":300,"M15":900,"M30":1800,"H1":3600,"H4":14400,
             "D1":86400,"W1":604800,"MN1":2419200}[tf]
    # Use timedelta arithmetic; int64 datetime units vary across pandas resolutions.
    ts=pd.to_datetime(df.timestamp,utc=True,errors="coerce")
    gaps=ts.diff().dt.total_seconds().to_numpy()
    gap_limit=seconds*1.75
    # Preserve genuine market-session continuity on H4/D1 across daily and weekend closures.
    # No bars are synthesized; long data outages still split the sequence.
    if tf=="H4": gap_limit=60*60*60
    elif tf=="D1": gap_limit=96*60*60
    cuts=np.where(gaps>gap_limit)[0]
    bounds=np.r_[0,cuts,len(df)]
    return [df.iloc[bounds[i]:bounds[i+1]].reset_index(drop=True)
            for i in range(len(bounds)-1) if bounds[i+1]-bounds[i]>=min(LENGTHS)+2]

def paa_codes(windows):
    # windows: N x L; shape is invariant to absolute price and scale.
    n,L=windows.shape
    x=np.log(np.maximum(windows,1e-12))
    x=x-x[:,0:1]
    scale=np.std(np.diff(x,axis=1),axis=1)
    scale=np.where(scale>1e-10,scale,1.0)
    x=x/scale[:,None]
    paa=np.stack([x[:,(i*L)//8:max((i+1)*L//8,(i*L)//8+1)].mean(axis=1) for i in range(8)],axis=1)
    q=np.digitize(paa,[-1.0,-0.35,0.35,1.0]).astype(np.uint8)
    # Canonical key covers direct/reversed and direction-inverted variants.
    variants=[q,q[:,::-1],4-q,(4-q)[:,::-1]]
    vals=[]
    for z in variants:
        code=np.zeros(n,dtype=np.uint64)
        for k in range(8): code=code*5+z[:,k].astype(np.uint64)
        vals.append(code)
    return np.min(np.stack(vals),axis=0)

def corr_shape(a,b):
    def z(v):
        v=np.asarray(v,dtype=float); v=v-v[0]
        s=np.std(np.diff(v))
        return v/(s if s>1e-12 else 1.0)
    aa=z(a)
    if not np.isfinite(aa).all() or np.std(aa)<=1e-12:
        return 0.0
    candidates=[z(b),z(b[::-1]),z(-b),z((-b)[::-1])]
    scores=[]
    for x in candidates:
        if np.std(x)<=1e-12:
            continue
        score=float(np.corrcoef(aa,x)[0,1])
        if np.isfinite(score):
            scores.append(score)
    return max(scores) if scores else 0.0

def forward_returns(close, idx, length):
    """Returns close-to-close moves exactly 1/3/5/10 bars after the motif's final bar."""
    end_idx=idx+length-1
    if end_idx+10>=len(close):
        return None
    base=float(close[end_idx])
    if not np.isfinite(base) or base==0:
        return None
    return {f"h{h}":float(close[end_idx+h]/base-1) for h in (1,3,5,10)}

def discover_one(df,tf,split):
    rows=[]; total_windows=0; sampled_windows=0
    segments=contiguous_segments(df,tf)
    for seg_no,seg in enumerate(segments):
        close=seg.close.to_numpy(dtype=float)
        ts=seg.timestamp.astype(str).to_numpy()
        for L in LENGTHS:
            n=len(close)-L+1
            if n<=0: continue
            stride=max(1,int(np.ceil(n/MAX_WINDOWS)))
            starts=np.arange(0,n,stride,dtype=np.int64)
            total_windows+=n; sampled_windows+=len(starts)
            # Build sampled window matrix in chunks to bound memory.
            buckets=defaultdict(list)
            for off in range(0,len(starts),20000):
                ss=starts[off:off+20000]
                w=np.stack([close[ss+j] for j in range(L)],axis=1)
                codes=paa_codes(w)
                for idx,code in zip(ss,codes):
                    buckets[int(code)].append(int(idx))
            for code,inds in buckets.items():
                if len(inds)<MIN_OCCURRENCES: continue
                # Avoid overlap; then verify exact shape similarity against a prototype.
                kept=[]
                for idx in inds:
                    if not kept or idx-kept[-1]>=L: kept.append(idx)
                if len(kept)<MIN_OCCURRENCES: continue
                proto=close[kept[0]:kept[0]+L]
                matches=[kept[0]]
                match_correlations=[1.0]
                for idx in kept[1:]:
                    c=corr_shape(proto,close[idx:idx+L])
                    if c>=CORR_THRESHOLD:
                        matches.append(idx); match_correlations.append(float(c))
                    if len(matches)>=30: break
                if len(matches)<MIN_OCCURRENCES: continue
                fwd=[]
                for idx in matches:
                    result=forward_returns(close,idx,L)
                    if result is not None: fwd.append(result)
                rec={"timeframe":tf,"split":split,"segment":seg_no,"length":L,
                     "signature":str(code),"occurrences":len(matches),
                     "first_timestamp":ts[matches[0]],"last_timestamp":ts[matches[-1]],
                     "correlation_min":float(min(match_correlations)),"forward_event_study":{}}
                if fwd:
                    for h in ("h1","h3","h5","h10"):
                        v=np.array([z[h] for z in fwd])
                        rec["forward_event_study"][h]={"n":len(v),"mean_return":float(v.mean()),
                            "median_return":float(np.median(v)),"positive_fraction":float((v>0).mean())}
                rows.append(rec)
    rows.sort(key=lambda r:(-r["occurrences"],r["timeframe"],r["length"]))
    return rows,{"segments":len(segments),"all_window_positions":total_windows,"sampled_positions":sampled_windows,
                 "sampling_note":"deterministic stride only when a timeframe/length exceeds 250,000 windows"}

def run_discovery(series,out):
    out.mkdir(parents=True,exist_ok=True)
    all_motifs=[]; stats={}
    for tf,df in sorted(series.items(),key=lambda z:list(TIMEFRAMES).index(z[0])):
        for split in ("HISTORICAL","DEV","VAL"):
            part=split_frame(df,split)
            if part.empty: stats[f"{tf}_{split}"]={"rows":0,"motifs":0}; continue
            motifs,scan=discover_one(part,tf,split)
            all_motifs.extend(motifs)
            stats[f"{tf}_{split}"]={"rows":len(part),"first":str(part.timestamp.iloc[0]),
                "last":str(part.timestamp.iloc[-1]),"motifs":len(motifs),**scan}
    if all_motifs:
        pd.DataFrame(all_motifs).to_csv(out/"motifs.csv",index=False)
    summary={"status":"COMPLETED_DIAGNOSTIC_DISCOVERY","created_utc":datetime.now(timezone.utc).isoformat(),
      "method":"Line-close normalized log-price subsequence; 8-point PAA canonical signature; exact correlation confirmation",
      "timeframes":list(series),"window_lengths":list(LENGTHS),"correlation_threshold":CORR_THRESHOLD,
      "min_occurrences":MIN_OCCURRENCES,"splits":{"HISTORICAL_EXPLORATORY":["2011-05-01","2015-12-31 23:59:59.999999"],"DEV":[DEV_START,DEV_END],"VAL":[VAL_START,VAL_END],
      "LOCKBOX":"2025 onward excluded from motif discovery and event-study calculations"},
      "segment_gap_policy_seconds":{"H4":216000,"D1":345600,"other_timeframes":"1.75 x nominal bar interval"},
      "scan":stats,"motif_count":len(all_motifs),
      "limitations":["This is unsupervised motif recurrence plus descriptive forward event study, not an executable setup.",
        "No Bid/Ask fill simulation, SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE.",
        "Derived timeframes are aggregated from available M1 only; incomplete bins are excluded where a fixed count is meaningful.",
        "A positive forward mean is not evidence of tradable edge or profitability."]}
    (out/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    return summary

def upload_release(root:Path, archive:Path, repo:str, token:str, tag:str):
    api=f"https://api.github.com/repos/{repo}/releases"
    headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json",
             "X-GitHub-Api-Version":"2022-11-28","User-Agent":"XAUUSD-PathB-Transfer"}
    payload=json.dumps({"tag_name":tag,"name":tag,"body":"LiteFinance MT5 XAUUSD_l raw export; uploaded by Path B transfer script. Source files preserved in archive; see embedded SHA256 manifest.","draft":False,"prerelease":True}).encode()
    req=Request(api,data=payload,headers={**headers,"Content-Type":"application/json"},method="POST")
    try:
        with urlopen(req,timeout=60) as r: release=json.load(r)
    except HTTPError as e:
        raise RuntimeError(f"GitHub release creation failed: HTTP {e.code}: {e.read(2000).decode(errors='replace')}")
    upload_url=release["upload_url"].split("{")[0]+"?name="+archive.name
    # curl streams the archive; never load a large dataset into Python memory.
    cmd=["curl","--fail","--silent","--show-error","--request","POST",upload_url,
         "--header",f"Authorization: Bearer {token}","--header","Accept: application/vnd.github+json",
         "--header","Content-Type: application/gzip","--data-binary",f"@{archive}"]
    p=subprocess.run(cmd,capture_output=True,text=True)
    if p.returncode: raise RuntimeError("Release asset upload failed: "+p.stderr[-3000:])
    result=json.loads(p.stdout)
    if int(result.get("size",-1))!=archive.stat().st_size:
        raise RuntimeError(f"Uploaded asset size mismatch: local={archive.stat().st_size}, remote={result.get('size')}")
    local_digest="sha256:"+sha256_file(archive)
    remote_digest=result.get("digest")
    if remote_digest and remote_digest.lower()!=local_digest.lower():
        raise RuntimeError(f"Remote SHA-256 mismatch: local={local_digest}, remote={remote_digest}")
    return {"release_url":release.get("html_url"),"tag":tag,"asset":result.get("name"),
            "bytes":result.get("size"),"asset_id":result.get("id"),"local_sha256":local_digest,
            "remote_digest":remote_digest,"remote_digest_verified":bool(remote_digest and remote_digest.lower()==local_digest.lower())}

def make_archive(root:Path,out:Path):
    files=sorted(p for p in root.rglob("*") if p.is_file() and not any(x in p.parts for x in (".git","__pycache__","outputs","reports")))
    manifest=[]
    for p in files:
        manifest.append({"path":str(p.relative_to(root)),"bytes":p.stat().st_size,"sha256":sha256_file(p)})
    out.parent.mkdir(parents=True,exist_ok=True)
    with tarfile.open(out,"w:gz",compresslevel=5) as tar:
        for p in files: tar.add(p,arcname=str(p.relative_to(root)),recursive=False)
        raw=json.dumps({"source_root":str(root),"created_utc":datetime.now(timezone.utc).isoformat(),
                        "file_count":len(manifest),"files":manifest},ensure_ascii=False,indent=2).encode()
        import io
        info=tarfile.TarInfo("TRANSFER_SHA256_MANIFEST.json"); info.size=len(raw); info.mtime=int(time.time())
        tar.addfile(info,io.BytesIO(raw))
    return manifest

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",required=True,help="Freebuff workspace/data root OR checked-out archive root")
    ap.add_argument("--out",default="path_b_output")
    ap.add_argument("--source-tz",default=None,help="IANA timezone for naive MT5 timestamps, e.g. Europe/Helsinki; never guessed")
    ap.add_argument("--upload-release",action="store_true",help="upload raw LiteFinance export as a GitHub Release asset")
    ap.add_argument("--repo",default=os.getenv("GH_REPOSITORY","saeid751/xauusd-research-backtest"))
    ap.add_argument("--tag",default="")
    ap.add_argument("--self-test",action="store_true")
    args=ap.parse_args()
    root=Path(args.root).expanduser().resolve()
    if not root.is_dir(): raise SystemExit(f"Input directory not found: {root}")
    if args.self_test:
        base=np.exp(np.cumsum(np.sin(np.arange(32)/5)*0.001))
        a=base.copy(); b=base.copy()
        assert corr_shape(a,b)>0.999
        assert corr_shape(np.ones(32),np.ones(32))==0.0
        assert np.isfinite(corr_shape(a,np.ones(32)))
        h4_stamps=[]
        for monday in pd.date_range("2020-01-06",periods=4,freq="W-MON",tz="UTC"):
            for day in pd.date_range(monday,periods=5,freq="D"):
                for hour in (0,4,8,12,16,20): h4_stamps.append(day+pd.Timedelta(hours=hour))
        h4=pd.DataFrame({"timestamp":h4_stamps})
        assert len(contiguous_segments(h4,"H4"))==1, "H4 must bridge normal overnight/weekend closures"
        d1_stamps=[]
        for monday in pd.date_range("2020-01-06",periods=4,freq="W-MON",tz="UTC"):
            d1_stamps.extend(pd.date_range(monday,periods=5,freq="D"))
        d1=pd.DataFrame({"timestamp":d1_stamps})
        assert len(contiguous_segments(d1,"D1"))==1, "D1 must bridge normal weekend closures"
        toy=np.arange(1,40,dtype=float)
        got=forward_returns(toy,3,5)
        assert got is not None
        assert got["h1"]==float(toy[8]/toy[7]-1)
        assert got["h3"]==float(toy[10]/toy[7]-1)
        assert got["h5"]==float(toy[12]/toy[7]-1)
        assert got["h10"]==float(toy[17]/toy[7]-1)
        assert forward_returns(toy,30,5) is None
        print("SELF_TEST_PASS_SESSION_GAPS_AND_EXACT_FORWARD_HORIZONS")
        return
    out=Path(args.out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    transfer=None
    transfer_error=None
    # Transfer is independent of timestamp interpretation; preserve the raw export
    # even if motif analysis later correctly refuses naive timestamps without a timezone.
    if args.upload_release:
        try:
            token=os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
            if not token:
                try: token=subprocess.check_output(["gh","auth","token"],text=True).strip()
                except Exception: raise RuntimeError("--upload-release requires GH_TOKEN/GITHUB_TOKEN or authenticated gh CLI")
            tag=args.tag or "litefinance-xauusd-l-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            archive=out.parent/(tag+".tar.gz")
            manifest=make_archive(root,archive)
            transfer=upload_release(root,archive,args.repo,token,tag)
            transfer["manifest_file_count"]=len(manifest)
            (out/"transfer_result.json").write_text(json.dumps(transfer,indent=2,ensure_ascii=False),encoding="utf-8")
        except Exception as e:
            transfer_error=f"{type(e).__name__}: {e}"
            (out/"transfer_error.json").write_text(json.dumps({"status":"FAILED","error":transfer_error},indent=2,ensure_ascii=False),encoding="utf-8")
    series,files,pairing,manifest_audit=load_sources(root,args.source_tz)
    summary=run_discovery(series,out)
    (out/"input_manifest.json").write_text(json.dumps({"files":files,"pairing":pairing,"manifest_audit":manifest_audit},indent=2,ensure_ascii=False),encoding="utf-8")
    summary["input_files"]=len(files); summary["pairing"]=pairing; summary["manifest_audit"]=manifest_audit
    if transfer: summary["transfer"]=transfer
    if transfer_error: summary["transfer_error"]=transfer_error
    (out/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({"status":summary["status"],"timeframes":summary["timeframes"],
        "motif_count":summary["motif_count"],"report_dir":str(out),"transfer":transfer,"transfer_error":transfer_error,
        "note":"Motif discovery is diagnostic only; not a validated trading backtest."},indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()

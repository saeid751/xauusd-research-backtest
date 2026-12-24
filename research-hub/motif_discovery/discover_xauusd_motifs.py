#!/usr/bin/env python3
"""Causal, train-only motif discovery for audited XAUUSD CLEAN_V2. No downloads."""
from __future__ import annotations
import argparse, hashlib, json, os
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
import pandas as pd

EXPECTED_FP = "6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c"
DEV_START, DEV_END = "2016-01-01", "2023-01-01"
PERIODS = [("dev", DEV_START, DEV_END), ("val", "2023-01-01", "2025-01-01"), ("lock", "2025-01-01", "2027-01-01")]
LENGTHS = (8, 16, 32)
HORIZONS = (3, 5, 10, 20)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_clean_v2(root: Path) -> pd.DataFrame:
    """Strictly load the existing 142-month CLEAN_V2; never repair or fill data."""
    manifest = json.loads((root / "manifest.json").read_text())
    if manifest.get("dataset_fingerprint_sha256") != EXPECTED_FP:
        raise ValueError("Dataset fingerprint mismatch; refusing to analyze.")
    if manifest.get("dataset") != "XAUUSD_RESEARCH_CLEAN_V2" or manifest.get("version") != "v2":
        raise ValueError("Expected XAUUSD_RESEARCH_CLEAN_V2 v2.")
    months = manifest.get("months", [])
    if len(months) != 142 or manifest.get("total_rows", {}).get("bid") != 5192118 or manifest.get("total_rows", {}).get("ask") != 5192118:
        raise ValueError("Manifest row/month totals differ from the approved fingerprint contract.")
    checksum_path = next((p for p in (root / "SHA256SUMS.txt", root / "SHA256SUMS") if p.exists()), None)
    if checksum_path is None:
        raise FileNotFoundError("Missing SHA256SUMS.txt/SHA256SUMS.")
    checksums = {}
    for line in checksum_path.read_text().splitlines():
        if line.strip():
            digest, rel = line.split(maxsplit=1)
            checksums[rel.lstrip("* ./")] = digest
    parts = []
    for month in months:
        if month.get("status") != "PASS":
            raise ValueError(f"Non-PASS month in CLEAN_V2 manifest: {month.get('month')}")
        sides = []
        for side in ("bid", "ask"):
            spec = month[side]
            path = root / spec["path"]
            got = sha256(path)
            if got != spec["sha256"] or checksums.get(spec["path"]) != got:
                raise ValueError(f"SHA256 mismatch: {path}")
            frame = pd.read_parquet(path)
            if len(frame) != spec["rows"]:
                raise ValueError(f"Row-count mismatch: {path}")
            ts = pd.to_datetime(frame["timestamp_utc"], utc=True)
            if not ts.is_monotonic_increasing or ts.duplicated().any():
                raise ValueError(f"Timestamp order/uniqueness failure: {path}")
            for col in ("open", "high", "low", "close"):
                if not np.isfinite(frame[col].to_numpy(dtype=float)).all() or (frame[col].to_numpy(dtype=float) <= 0).any():
                    raise ValueError(f"Invalid {col} values: {path}")
            if (frame.high < frame[["open", "close"]].max(axis=1)).any() or (frame.low > frame[["open", "close"]].min(axis=1)).any() or (frame.high < frame.low).any():
                raise ValueError(f"OHLC geometry failure: {path}")
            sides.append((ts.reset_index(drop=True), frame.reset_index(drop=True)))
        (bt, bid), (at, ask) = sides
        if not bt.equals(at):
            raise ValueError(f"BID/ASK timestamp mismatch in {month.get('month')}")
        for col in ("open", "high", "low", "close"):
            if (ask[col].to_numpy(dtype=float) < bid[col].to_numpy(dtype=float)).any():
                raise ValueError(f"ASK below BID in {month.get('month')} ({col})")
        x = pd.DataFrame({"timestamp": bt})
        for c in ("open", "high", "low", "close"):
            x["b" + c] = bid[c].to_numpy(dtype="float64")
            x["a" + c] = ask[c].to_numpy(dtype="float64")
            x["m" + c] = (x["b" + c] + x["a" + c]) / 2
        parts.append(x)
    d = pd.concat(parts, ignore_index=True).sort_values("timestamp").reset_index(drop=True)
    if d.timestamp.duplicated().any() or len(d) != 5192118:
        raise ValueError("Combined timestamp uniqueness/row count failure.")
    ns = d.timestamp.astype("int64").to_numpy()
    d["ns"] = ns
    d["seg"] = (pd.Series(ns).diff().fillna(0).to_numpy() > 72 * 3600 * 10**9).cumsum().astype("int32")
    return d


def make_bars(d: pd.DataFrame, tf: int) -> pd.DataFrame:
    """M1/M5/M15 bars; higher frames require every constituent M1 minute."""
    if tf == 1:
        b = d[["timestamp", "ns", "seg", "mopen", "mhigh", "mlow", "mclose"]].copy()
        b.columns = ["timestamp", "ns", "seg", "open", "high", "low", "close"]
        b["end_ns"] = b.ns + 60 * 10**9
    else:
        x = d[["timestamp", "ns", "seg", "mopen", "mhigh", "mlow", "mclose"]].copy()
        x["bucket"] = (x.ns // (tf * 60 * 10**9)) * (tf * 60 * 10**9)
        rows = []
        for (seg, bucket), g in x.groupby(["seg", "bucket"], sort=True):
            t = g.ns.to_numpy()
            if len(g) != tf or np.any(np.diff(t) != 60 * 10**9):
                continue
            rows.append((seg, bucket, bucket + tf * 60 * 10**9, g.mopen.iloc[0], g.mhigh.max(), g.mlow.min(), g.mclose.iloc[-1]))
        b = pd.DataFrame(rows, columns=["seg", "ns", "end_ns", "open", "high", "low", "close"])
        b["timestamp"] = pd.to_datetime(b.ns, utc=True)
    b = b.reset_index(drop=True)
    step_ns = tf * 60 * 10**9
    b["motif_seg"] = (b.ns.diff().fillna(step_ns).to_numpy() != step_ns).cumsum().astype("int32")
    return b


def motif_signature(window: pd.DataFrame, bins: int = 8, quantum: float = 0.75) -> bytes | None:
    """Scale-normalized close path + candle morphology, encoded as a stable key."""
    c = window.close.to_numpy(dtype=np.float64)
    o = window.open.to_numpy(dtype=np.float64)
    h = window.high.to_numpy(dtype=np.float64)
    l = window.low.to_numpy(dtype=np.float64)
    ret = np.diff(np.log(np.maximum(c, 1e-12)))
    scale = np.std(ret)
    if not np.isfinite(scale) or scale < 1e-10:
        return None
    path = np.r_[0.0, np.cumsum(ret)]
    path = (path - path.mean()) / (scale * np.sqrt(max(1, len(ret))))
    rng = np.maximum(h - l, 1e-12)
    body = (c - o) / rng
    upper = (h - np.maximum(c, o)) / rng
    lower = (np.minimum(c, o) - l) / rng
    close_pos = (c - l) / rng
    vec = np.r_[_paa(path, bins), _paa(body, 4), _paa(upper, 4), _paa(lower, 4), _paa(close_pos, 4)]
    q = np.clip(np.rint(vec / quantum), -127, 127).astype(np.int8)
    return q.tobytes()


def _paa(a: np.ndarray, bins: int) -> np.ndarray:
    return np.array([v.mean() for v in np.array_split(a, bins)], dtype=np.float32)


def _signature_keys_for_segment(g: pd.DataFrame, length: int, stride: int, block_size: int = 50000):
    """Vectorized signature extraction in bounded-memory blocks."""
    o=g.open.to_numpy(dtype=np.float64); h=g.high.to_numpy(dtype=np.float64)
    l=g.low.to_numpy(dtype=np.float64); c=g.close.to_numpy(dtype=np.float64)
    if len(g)<length: return []
    ow=np.lib.stride_tricks.sliding_window_view(o,length)[::stride]
    hw=np.lib.stride_tricks.sliding_window_view(h,length)[::stride]
    lw=np.lib.stride_tricks.sliding_window_view(l,length)[::stride]
    cw=np.lib.stride_tricks.sliding_window_view(c,length)[::stride]
    result=[]
    for lo in range(0,len(cw),block_size):
        hi=min(len(cw),lo+block_size); oo,hh,ll,cc=ow[lo:hi],hw[lo:hi],lw[lo:hi],cw[lo:hi]
        ret=np.diff(np.log(np.maximum(cc,1e-12)),axis=1); scale=ret.std(axis=1)
        good=np.isfinite(scale)&(scale>=1e-10)
        path=np.concatenate([np.zeros((len(cc),1)),np.cumsum(ret,axis=1)],axis=1)
        path=(path-path.mean(axis=1,keepdims=True))/(np.maximum(scale,1e-12)[:,None]*np.sqrt(length-1))
        rng=np.maximum(hh-ll,1e-12); body=(cc-oo)/rng; upper=(hh-np.maximum(cc,oo))/rng
        lower=(np.minimum(cc,oo)-ll)/rng; closepos=(cc-ll)/rng
        feats=[]
        for a,bins in ((path,8),(body,4),(upper,4),(lower,4),(closepos,4)):
            for ix in np.array_split(np.arange(a.shape[1]),bins):
                feats.append(a[:,ix].mean(axis=1))
        q=np.clip(np.rint(np.column_stack(feats)/0.75),-127,127).astype(np.int8)
        result.extend(q[j].tobytes() if good[j] else None for j in range(len(q)))
    return result


def discover_keys(b: pd.DataFrame, length: int, tf: int, min_occ: int = 4, max_patterns: int = 400, stride: int = 2):
    """Learn recurring signatures from DEV only; overlapping repeats are de-duplicated."""
    counts = Counter()
    occurrences = defaultdict(list)
    times = b.timestamp.astype("int64").to_numpy()
    seg = b.motif_seg.to_numpy()
    dev_lo, dev_hi = pd.Timestamp(DEV_START, tz="UTC").value, pd.Timestamp(DEV_END, tz="UTC").value
    for s in np.unique(seg):
        ix = np.flatnonzero(seg == s)
        ix = ix[(times[ix] >= dev_lo) & (times[ix] < dev_hi)]
        if len(ix) < length: continue
        g=b.iloc[ix].reset_index(drop=True)
        keys=_signature_keys_for_segment(g,length,stride)
        ends=ix[np.arange(length-1,len(ix),stride)]
        for key,end_i in zip(keys,ends):
            if key is None: continue
            counts[key] += 1
            occurrences[key].append((int(end_i-length+1),int(end_i)))
    valid=[]
    for key in counts:
        kept=[]; last=-length
        for a,z in occurrences[key]:
            if a>last: kept.append((a,z)); last=z
        if len(kept)>=min_occ: valid.append((key,len(kept),kept))
    valid.sort(key=lambda z:(-z[1],z[0])); valid=valid[:max_patterns]
    return {key:{"pattern_id":f"M{tf}-L{length:02d}-P{rank:04d}","train_occurrences":n,"train_indices":kept}
            for rank,(key,n,kept) in enumerate(valid,1)}


def find_occurrences(b: pd.DataFrame, length: int, trained: dict, stride: int = 2):
    times=b.timestamp.astype("int64").to_numpy(); seg=b.motif_seg.to_numpy()
    found=defaultdict(list); dev_hi=pd.Timestamp(DEV_END,tz="UTC").value
    for s in np.unique(seg):
        ix=np.flatnonzero(seg==s); ix=ix[times[ix]>=dev_hi]
        if len(ix)<length: continue
        g=b.iloc[ix].reset_index(drop=True); keys=_signature_keys_for_segment(g,length,stride)
        starts=ix[np.arange(0,len(ix)-length+1,stride)]; ends=starts+length-1
        for key,a,z in zip(keys,starts,ends):
            if key in trained: found[key].append((int(a),int(z)))
    out=[]
    for key,seq in found.items():
        last=-length
        for a,z in seq:
            if a<=last: continue
            last=z; out.append((trained[key]["pattern_id"],a,z,key.hex()[:24]))
    return out


def event_study(d: pd.DataFrame, b: pd.DataFrame, tf: int, occurrences: list):
    m1_ns=d.ns.to_numpy(); m1_seg=d.seg.to_numpy(); b_end=b.end_ns.to_numpy()
    rows=[]; candle_rows=[]
    for pid,start_i,end_i,sig in occurrences:
        entry_i=int(np.searchsorted(m1_ns,b_end[end_i],side="left"))
        if entry_i>=len(d) or m1_ns[entry_i]!=b_end[end_i] or m1_seg[entry_i]!=int(b.seg.iloc[end_i]): continue
        signal_time=b.timestamp.iloc[end_i]
        ctx_start=max(0,start_i-5); ctx_end=min(len(b)-1,end_i+20)
        for wi in range(ctx_start,ctx_end+1):
            if int(b.motif_seg.iloc[wi])!=int(b.motif_seg.iloc[end_i]): break
            oo,hh,ll,cc=(float(b[c].iloc[wi]) for c in ("open","high","low","close"))
            rr=max(hh-ll,1e-12); phase="pre" if wi<start_i else ("pattern" if wi<=end_i else "post")
            candle_rows.append({"pattern_id":pid,"tf":f"M{tf}","signature":sig,"occurrence_start":str(b.timestamp.iloc[start_i]),
              "occurrence_end":str(signal_time),"bar_time":str(b.timestamp.iloc[wi]),"phase":phase,"offset_from_start":wi-start_i,
              "open":oo,"high":hh,"low":ll,"close":cc,"body":cc-oo,"range":hh-ll,"upper_wick":hh-max(oo,cc),
              "lower_wick":min(oo,cc)-ll,"close_location":(cc-ll)/rr})
        period=next((p for p,lo,hi in PERIODS if lo<=str(signal_time)[:10]<hi),"outside")
        if period=="outside": continue
        for horizon in HORIZONS:
            exit_i=entry_i+horizon*tf-1
            if exit_i>=len(d) or m1_seg[exit_i]!=m1_seg[entry_i]: continue
            if not np.all(np.diff(m1_ns[entry_i:exit_i+1])==60*10**9): continue
            long_pnl=float(d.bclose.iloc[exit_i]-d.aopen.iloc[entry_i])
            short_pnl=float(d.bopen.iloc[entry_i]-d.aclose.iloc[exit_i])
            rows.append({"pattern_id":pid,"signature":sig,"tf":f"M{tf}","period":period,"signal_time":str(signal_time),
              "window_start_time":str(b.timestamp.iloc[start_i]),"window_end_time":str(signal_time),"window_bars":end_i-start_i+1,
              "entry_time":str(d.timestamp.iloc[entry_i]),"horizon_bars":horizon,"long_pnl_price":long_pnl,"short_pnl_price":short_pnl,
              "entry_spread":float(d.aopen.iloc[entry_i]-d.bopen.iloc[entry_i]),"exit_spread":float(d.aclose.iloc[exit_i]-d.bclose.iloc[exit_i])})
    return rows,candle_rows


def summarize(events: pd.DataFrame) -> pd.DataFrame:
    if events.empty: return pd.DataFrame()
    rows=[]
    for (pid,tf,period,h),g in events.groupby(["pattern_id","tf","period","horizon_bars"]):
        for side in ("long","short"):
            v=g[f"{side}_pnl_price"].to_numpy(dtype=float); se=float(v.std(ddof=1)/np.sqrt(len(v))) if len(v)>1 else float("nan")
            rows.append({"pattern_id":pid,"tf":tf,"period":period,"horizon_bars":h,"side":side,"events":len(v),
              "mean_pnl_price":float(v.mean()),"median_pnl_price":float(np.median(v)),"win_rate":float((v>0).mean()),
              "ci95_low":float(v.mean()-1.96*se) if np.isfinite(se) else None,"ci95_high":float(v.mean()+1.96*se) if np.isfinite(se) else None})
    return pd.DataFrame(rows)


def run(data_root: Path, outdir: Path, min_occ: int=4, max_patterns: int=400):
    d=load_clean_v2(data_root); all_events=[]; all_candles=[]; pattern_rows=[]
    for tf in (1,5,15):
        b=make_bars(d,tf)
        for length in LENGTHS:
            stride=5 if tf==1 else (2 if tf==5 else 1)
            trained=discover_keys(b,length,tf,min_occ=min_occ,max_patterns=max_patterns,stride=stride)
            occ=[]
            for key,meta in trained.items():
                occ.extend((meta["pattern_id"],a,z,key.hex()[:24]) for a,z in meta["train_indices"])
            fresh=find_occurrences(b,length,trained,stride=stride)
            dev_end=pd.Timestamp(DEV_END,tz="UTC").value
            occ.extend(x for x in fresh if b.timestamp.astype("int64").iloc[x[2]]>=dev_end)
            occ=sorted(set(occ),key=lambda x:(x[1],x[0]))
            events,candles=event_study(d,b,tf,occ)
            all_events.extend(events); all_candles.extend(candles)
            for key,meta in trained.items():
                pattern_rows.append({"pattern_id":meta["pattern_id"],"tf":f"M{tf}","window_bars":length,
                  "train_occurrences":meta["train_occurrences"],"signature":key.hex()})
    outdir.mkdir(parents=True,exist_ok=True)
    ev=pd.DataFrame(all_events); sm=summarize(ev)
    ev.to_csv(outdir/"motif_occurrences_event_study.csv",index=False)
    pd.DataFrame(all_candles).to_csv(outdir/"motif_candles.csv",index=False)
    sm.to_csv(outdir/"motif_metrics.csv",index=False)
    pd.DataFrame(pattern_rows).to_csv(outdir/"motif_catalog.csv",index=False)
    candidates=[]
    if not sm.empty:
        for _,r in sm[sm.period.eq("val")].iterrows():
            if r.events>=30 and r.mean_pnl_price>0 and pd.notna(r.ci95_low) and r.ci95_low>0:
                candidates.append({k:(v.item() if hasattr(v,"item") else v) for k,v in r.to_dict().items()})
    result={"status":"MOTIF_SCAN_COMPLETED" if not ev.empty else "NO_MATCHED_MOTIFS","dataset_fingerprint":EXPECTED_FP,
      "months":142,"timeframes":["M1","M5","M15"],"window_lengths_bars":list(LENGTHS),"patterns_trained":len(pattern_rows),
      "marked_occurrences_event_rows":len(ev),"validation_event_candidates":candidates,
      "files":["motif_catalog.csv","motif_occurrences_event_study.csv","motif_candles.csv","motif_metrics.csv"],
      "interpretation":"Forward event study only. No stop/target execution simulation, clustered confidence interval, multiple-testing correction, nested walk-forward or lockbox promotion is implemented; no row is a validated profitable setup."}
    (outdir/"report.json").write_text(json.dumps(result,indent=2,default=str))
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--data-root",default=os.getenv("XAUUSD_DATA_ROOT"))
    p.add_argument("--output",default="reports/xauusd-motif-discovery"); p.add_argument("--min-occurrences",type=int,default=4)
    p.add_argument("--max-patterns",type=int,default=400); a=p.parse_args()
    if not a.data_root: raise SystemExit("Set XAUUSD_DATA_ROOT to the already-existing CLEAN_V2 folder. No data download is performed.")
    print(json.dumps(run(Path(a.data_root),Path(a.output),a.min_occurrences,a.max_patterns),indent=2,default=str))

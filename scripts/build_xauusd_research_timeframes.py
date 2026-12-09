#!/usr/bin/env python3
"""Build UTC M1/M5/M15/H1/H4/D1/W1 backtest bars from 12 verified session-only archives.
No missing bars are filled and incomplete intraday bars are excluded.
"""
from __future__ import annotations
import argparse, hashlib, io, json, tarfile, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts import build_xauusd_research_session_dataset as research
from market_sessions import session_open_minute_series

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def group_keys(index, timeframe):
    if timeframe=="D1": return index.normalize()
    if timeframe=="W1": return index.normalize()-pd.to_timedelta(index.weekday,unit="D")
    rules={"M5":"5min","M15":"15min","H1":"1h","H4":"4h"}
    return index.floor(rules[timeframe])

def build(input_dir,output_dir,report):
    bundles=sorted(input_dir.rglob("xauusd-*-session-research-v2.tar.gz"))
    months=pd.period_range("2025-12","2026-11",freq="M").astype(str).tolist()
    if len(bundles)!=12: raise ValueError(f"expected 12 monthly research archives, found {len(bundles)}")
    by_month={}
    for bundle in bundles:
        month=bundle.name.split("-session-research-v2.tar.gz")[0].replace("xauusd-","")
        if month in by_month: raise ValueError(f"duplicate research archive for {month}")
        by_month[month]=bundle
    if sorted(by_month)!=months: raise ValueError(f"monthly archive set mismatch: {sorted(by_month)}")
    frames={"bid":[],"ask":[]}; lineage={}
    for month in months:
        bundle=by_month[month]; manifest=research.verify(bundle,month)
        lineage[month]={"bundle":bundle.name,"bundle_sha256":sha256(bundle.read_bytes()),
            "raw_bid_sha256":manifest["files"]["bid"]["source_sha256"],
            "raw_ask_sha256":manifest["files"]["ask"]["source_sha256"]}
        with tarfile.open(bundle,"r:gz") as archive:
            for side in ("bid","ask"):
                name=manifest["files"][side]["research_file"]
                stream=archive.extractfile(f"{side}/{name}")
                if stream is None: raise ValueError(f"{month} {side}: missing research CSV")
                frame=pd.read_csv(io.BytesIO(stream.read()))
                frame["timestamp"]=pd.to_datetime(frame["timestamp"],unit="ms",utc=True)
                frames[side].append(frame)
    start=pd.Timestamp("2025-12-01",tz="UTC"); end=pd.Timestamp("2026-12-01",tz="UTC")
    session=session_open_minute_series(start,end); expected=session.index[session.astype(bool)]
    output_dir.mkdir(parents=True,exist_ok=True)
    sources={}
    for side in ("bid","ask"):
        frame=pd.concat(frames[side],ignore_index=True).sort_values("timestamp")
        idx=pd.DatetimeIndex(frame["timestamp"])
        if idx.has_duplicates or not idx.is_monotonic_increasing: raise ValueError(f"{side}: duplicate or unordered M1")
        if not idx.isin(expected).all(): raise ValueError(f"{side}: non-session M1 timestamp")
        sources[side]=frame.set_index("timestamp")[["open","high","low","close","volume"]]
    bid_idx=sources["bid"].index; ask_idx=sources["ask"].index
    if not bid_idx.equals(ask_idx): raise ValueError("Bid/Ask M1 timestamps do not align")
    spread=sources["ask"]["close"]-sources["bid"]["close"]
    if (spread<0).any(): raise ValueError("negative in-session Ask-minus-Bid spread")
    missing=expected.difference(bid_idx); coverage=len(bid_idx)/max(len(expected),1)
    if len(missing):
        sizes=missing.to_series().groupby((missing.to_series().diff().dt.total_seconds().ne(60)).cumsum()).size()
        longest=int(sizes.max())
    else: longest=0
    if coverage<0.995 or longest>10: raise ValueError(f"annual coverage/gap gate failed: {coverage:.6%}, longest={longest}")
    manifest={"schema_version":1,"dataset_type":"xauusd_backtest_timeframes","instrument":"XAUUSD","timezone":"UTC",
        "period_start_inclusive":"2025-12-01","period_end_exclusive":"2026-12-01","source_months":lineage,
        "expected_session_m1":len(expected),"observed_session_m1":len(bid_idx),"missing_expected_m1":len(missing),
        "longest_missing_run_minutes":longest,"session_coverage":coverage,"bid_ask_timestamp_match_ratio":1.0,
        "negative_in_session_spread_rows":int((spread<0).sum()),"timeframes":{},"files":{}}
    specs={"M1":None,"M5":5,"M15":15,"H1":60,"H4":240,"D1":"D1","W1":"W1"}
    for side,source in sources.items():
        for tf,period in specs.items():
            if tf=="M1": result=source.copy()
            else:
                actual_keys=group_keys(source.index,tf); expected_keys=group_keys(expected,tf)
                expected_counts=pd.Series(1,index=expected_keys).groupby(level=0).sum()
                actual_counts=pd.Series(1,index=actual_keys).groupby(level=0).sum()
                full=actual_counts.eq(expected_counts.reindex(actual_counts.index)).fillna(False)
                if isinstance(period,int): full &= expected_counts.reindex(actual_counts.index).eq(period)
                valid=set(full[full].index)
                selected=source.loc[[key in valid for key in actual_keys]]
                selected_keys=group_keys(selected.index,tf)
                result=selected.groupby(selected_keys).agg(open=("open","first"),high=("high","max"),
                    low=("low","min"),close=("close","last"),volume=("volume","sum"))
                result.index.name="timestamp"
            path=output_dir/f"xauusd-{side}-{tf}-2025-12-01-2026-12-01.parquet"
            result.to_parquet(path,compression="zstd")
            payload=path.read_bytes()
            manifest["timeframes"].setdefault(tf,{})[side]=len(result)
            manifest["files"][path.name]={"bytes":len(payload),"sha256":sha256(payload)}
    manifest["status"]="BACKTEST_READY"
    (output_dir/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    archive_path=output_dir/"xauusd-backtest-2025-12-2026-11-v1.tar.gz"
    with tarfile.open(archive_path,"w:gz") as archive:
        for path in sorted(output_dir.glob("*.parquet")): archive.add(path,arcname=path.name)
        archive.add(output_dir/"manifest.json",arcname="manifest.json")
    manifest["bundle"]={"file":archive_path.name,"bytes":archive_path.stat().st_size,"sha256":sha256(archive_path.read_bytes())}
    report.parent.mkdir(parents=True,exist_ok=True)
    lines=["# XAUUSD one-year backtest dataset QC","",f"**{manifest['status']}**","",
        "- Period: 2025-12-01 through 2026-11-30 UTC",f"- Expected session M1: {len(expected):,}",
        f"- Observed session M1: {len(bid_idx):,}",f"- Missing expected M1: {len(missing):,}",
        f"- Longest missing run: {longest} minute(s)",f"- Coverage: {coverage:.6%}",
        "- Bid/Ask timestamp match: 100%",f"- Negative in-session spread rows: {int((spread<0).sum())}","",
        "| Timeframe | Bid bars | Ask bars |","|---|---:|---:|"]
    for tf in specs: lines.append(f"| {tf} | {manifest['timeframes'][tf]['bid']:,} | {manifest['timeframes'][tf]['ask']:,} |")
    lines += ["",f"- Bundle SHA-256: {manifest['bundle']['sha256']}",""]
    report.write_text("\n".join(lines),encoding="utf-8")
    return manifest

def verify_archive(path):
    with tarfile.open(path,"r:gz") as archive:
        members={}
        for item in archive.getmembers():
            if not item.isfile() or item.name.startswith("/") or ".." in Path(item.name).parts or item.name in members:
                raise ValueError(f"unsafe/duplicate archive member: {item.name}")
            stream=archive.extractfile(item)
            if stream is None: raise ValueError(f"cannot read {item.name}")
            members[item.name]=stream.read()
    manifest=json.loads(members["manifest.json"])
    for name,details in manifest["files"].items():
        if name not in members or len(members[name])!=details["bytes"] or sha256(members[name])!=details["sha256"]:
            raise ValueError(f"archive checksum/size mismatch: {name}")
    if manifest.get("status")!="BACKTEST_READY": raise ValueError("archive is not BACKTEST_READY")
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input-dir",type=Path,required=True); p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True); p.add_argument("--verify-archive",type=Path)
    a=p.parse_args()
    if a.verify_archive: print(json.dumps(verify_archive(a.verify_archive),ensure_ascii=False,indent=2))
    else: print(json.dumps(build(a.input_dir,a.output_dir,a.report),ensure_ascii=False,indent=2))
if __name__=="__main__": main()

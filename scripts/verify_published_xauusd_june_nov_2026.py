#!/usr/bin/env python3
"""Independent read-only certification of the June-November 2026 XAUUSD raw v2 Releases."""
from __future__ import annotations
import csv, hashlib, io, json, math, os, subprocess, tarfile, tempfile
from datetime import datetime, timezone
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from market_sessions import session_open_minute_series, provider_boundary_partial_m1_slots

REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "saeid751/xauusd-research-backtest")
MONTHS = [
 ("2026-06", 1011456, "32801009d0b521d9834eeea24e0fb65d970377926785a51023f392855266ce66"),
 ("2026-07", 1009066, "f664eb6c43bf8fe6254c362386a27be9cc36ab93065480a487aea84bc36bfc7e"),
 ("2026-08", 954991, "1a6b86f3f0fdf614aacc447424004582cbfbc189c0fa1dd33aed1aa2d0306a2c"),
 ("2026-09", 994700, "f9b8ff2320242d8223a5bd49a28d40ce7d3f3baa617865c4906422b72d958794"),
 ("2026-10", 994952, "e2383d765cc03908153d9cbd8d6961665d2d9b332a611db8a335e0f497bce3ca"),
 ("2026-11", 1032273, "d15d0f13f42efff8fabd871db4be07362b8d302516b584af4debed67f866f34c"),
]

def run(*args):
    return subprocess.run(args, check=True, text=True, capture_output=True).stdout

def sha(data):
    return hashlib.sha256(data).hexdigest()

def parse_csv(payload, label, month):
    reader = csv.DictReader(io.StringIO(payload.decode("utf-8-sig", errors="strict")))
    if reader.fieldnames != ["timestamp","open","high","low","close","volume"]:
        raise RuntimeError(f"{label}: unexpected CSV header {reader.fieldnames}")
    year, mon = map(int, month.split("-"))
    start = pd.Timestamp(datetime(year, mon, 1, tzinfo=timezone.utc))
    end = pd.Timestamp(datetime(year + (mon == 12), mon % 12 + 1, 1, tzinfo=timezone.utc))
    rows, stamps = [], []
    for n, row in enumerate(reader, 2):
        try:
            ms = int(row["timestamp"])
            vals = tuple(float(row[k]) for k in ("open","high","low","close","volume"))
        except Exception as exc:
            raise RuntimeError(f"{label}: malformed row {n}: {exc}") from exc
        if ms % 60000: raise RuntimeError(f"{label}: timestamp not aligned to UTC minute at row {n}")
        if not all(math.isfinite(v) for v in vals): raise RuntimeError(f"{label}: non-finite value at row {n}")
        op, hi, lo, cl, vol = vals
        if min(op,hi,lo,cl)<=0 or vol<0 or hi<max(op,cl,lo) or lo>min(op,cl,hi):
            raise RuntimeError(f"{label}: OHLC/volume invariant failed at row {n}")
        dt=pd.Timestamp(ms,unit="ms",tz="UTC")
        if not start<=dt<end: raise RuntimeError(f"{label}: timestamp outside month: {dt}")
        stamps.append(ms//60000); rows.append((ms//60000,op,hi,lo,cl,vol))
    if not rows: raise RuntimeError(f"{label}: empty CSV")
    if any(b<=a for a,b in zip(stamps,stamps[1:])): raise RuntimeError(f"{label}: timestamps not strictly increasing/unique")
    return rows,stamps

def audit_bundle(path,month):
    with tarfile.open(path,"r:gz") as tf:
        payloads={}; names=set()
        for m in tf.getmembers():
            p=Path(m.name)
            if not m.isfile() or p.is_absolute() or ".." in p.parts or m.name in names:
                raise RuntimeError(f"{month}: unsafe or duplicate tar member {m.name}")
            names.add(m.name); stream=tf.extractfile(m)
            if stream is None: raise RuntimeError(f"{month}: unreadable member {m.name}")
            payloads[m.name]=stream.read()
    manifests=[json.loads(v.decode("utf-8")) for k,v in payloads.items() if Path(k).name=="manifest.json"]
    csvs=[(k,v) for k,v in payloads.items() if k.lower().endswith(".csv")]
    if len(manifests)!=1 or len(csvs)!=2: raise RuntimeError(f"{month}: expected one manifest and two CSVs")
    bid=[(k,v) for k,v in csvs if Path(k).name.startswith("xauusd-m1-bid-")]
    ask=[(k,v) for k,v in csvs if Path(k).name.startswith("xauusd-m1-ask-")]
    if len(bid)!=1 or len(ask)!=1: raise RuntimeError(f"{month}: cannot identify Bid/Ask CSVs")
    b,bt=parse_csv(bid[0][1],"Bid",month); a,at=parse_csv(ask[0][1],"Ask",month)
    if bt!=at: raise RuntimeError(f"{month}: Bid/Ask timestamp arrays differ")
    if any(av[4]<bv[4] for bv,av in zip(b,a)): raise RuntimeError(f"{month}: negative Ask-Bid close spread")
    manifest=manifests[0]
    if manifest.get("instrument")!="XAUUSD" or manifest.get("timeframe")!="M1" or manifest.get("month")!=month:
        raise RuntimeError(f"{month}: manifest identity mismatch")
    if manifest.get("status")!="QC_PASSED": raise RuntimeError(f"{month}: manifest status {manifest.get('status')!r}, not QC_PASSED")
    for side,pair in (("bid",bid[0]),("ask",ask[0])):
        meta=manifest.get("files",{}).get(side,{})
        if meta.get("sha256")!=sha(pair[1]) or meta.get("rows")!=len(b) or meta.get("bytes")!=len(pair[1]):
            raise RuntimeError(f"{month}: {side} manifest hash/rows/bytes mismatch")
    year,mon=map(int,month.split("-"))
    start=pd.Timestamp(datetime(year,mon,1,tzinfo=timezone.utc))
    end=pd.Timestamp(datetime(year+(mon==12),mon%12+1,1,tzinfo=timezone.utc))
    slots=session_open_minute_series(start,end); expected=slots.index[slots.astype(bool)]
    expected_set={int(x.value//60_000_000_000) for x in expected}
    observed=set(bt); missing=sorted(expected_set-observed); outside=sorted(observed-expected_set)
    outside_set=set(outside)
    boundary_slots=provider_boundary_partial_m1_slots(start,end)
    boundary_set={int(x.value//60_000_000_000) for x in boundary_slots}
    observed_boundary=outside_set & boundary_set
    for side_name,rows in (("Bid",b),("Ask",a)):
        bad=[r for r in rows if r[0] in outside_set and r[0] not in boundary_set and not (r[1]==r[2]==r[3]==r[4] and r[5]==0)]
        if bad:
            details=[{"utc":pd.Timestamp(r[0]*60000,unit="ms",tz="UTC").isoformat(),"ohlcv":r[1:]} for r in bad[:10]]
            raise RuntimeError(f"{month}: {side_name} has {len(bad)} unexplained non-flat/nonzero out-of-session rows: {json.dumps(details)}")
    # The only permitted non-flat out-of-session source rows are M1 slots
    # intersected by an official provider break beginning at second 59.
    boundary_rows_by_side=[]
    for rows in (b,a):
        boundary_rows_by_side.append({r[0] for r in rows if r[0] in observed_boundary and not (r[1]==r[2]==r[3]==r[4] and r[5]==0)})
    if boundary_rows_by_side[0] != boundary_rows_by_side[1]:
        raise RuntimeError(f"{month}: Bid/Ask provider-boundary partial-bar exceptions differ")
    runs=[]
    for m in missing:
        if not runs or m!=runs[-1][-1]+1: runs.append([m])
        else: runs[-1].append(m)
    longest=max((len(x) for x in runs),default=0)
    coverage=(len(expected_set)-len(missing))/max(1,len(expected_set))
    if coverage<.995 or longest>10: raise RuntimeError(f"{month}: coverage {coverage:.5%}, longest missing run {longest}m")
    pair=manifest.get("bid_ask",{})
    if pair.get("common_timestamps")!=len(bt) or pair.get("timestamp_match_ratio")!=1 or pair.get("negative_spread_rows")!=0:
        raise RuntimeError(f"{month}: manifest Bid/Ask QC mismatch")
    for side in ("bid","ask"):
        meta=manifest["files"][side]
        for key,val in {"expected_open_minutes":len(expected_set),"missing_expected_open_minutes":len(missing),
                        "out_of_session_rows":len(outside),"out_of_session_flat_zero_volume_rows":len(outside)-len(boundary_rows_by_side[0])}.items():
            if meta.get(key)!=val: raise RuntimeError(f"{month}: {side} manifest {key}={meta.get(key)} != measured {val}")
    return {"month":month,"rows_per_side":len(b),"bytes_per_side":[len(bid[0][1]),len(ask[0][1]),
      ],"expected_session_minutes":len(expected_set),"observed_session_minutes":len(expected_set)-len(missing),
      "missing_expected_minutes":len(missing),"longest_missing_run_minutes":longest,
      "session_coverage_pct":round(coverage*100,6),"out_of_session_flat_zero_volume_rows_per_side":len(outside)-len(boundary_rows_by_side[0]),
      "provider_boundary_partial_rows_per_side":len(boundary_rows_by_side[0]),
      "provider_boundary_partial_timestamps_utc":[pd.Timestamp(m*60000,unit="ms",tz="UTC").isoformat() for m in sorted(boundary_rows_by_side[0])],
      "bid_ask_alignment":"100%","negative_spread_rows":0,"status":"PASS"}

def main():
    results=[]
    with tempfile.TemporaryDirectory(prefix="xauusd-jun-nov-audit-") as td:
        for month,size,expected_sha in MONTHS:
            year,mon=map(int,month.split("-"))
            end_month=mon%12+1
            tag=f"xauusd-data-{month}-{month}-01-{year+(mon==12)}-{end_month:02d}-01-v2"
            asset=f"xauusd-{month}-v2.tar.gz"
            release=json.loads(run("gh","api",f"repos/{REPOSITORY}/releases/tags/{tag}"))
            if release.get("draft") or release.get("prerelease"): raise RuntimeError(f"{tag}: not published")
            found=[x for x in release.get("assets",[]) if x.get("name")==asset]
            if len(found)!=1: raise RuntimeError(f"{tag}: expected exactly one {asset}")
            meta=found[0]
            if meta.get("size")!=size or (meta.get("digest") and meta["digest"]!="sha256:"+expected_sha):
                raise RuntimeError(f"{tag}: GitHub asset size/digest metadata mismatch")
            folder=Path(td)/month; folder.mkdir()
            run("gh","release","download",tag,"--repo",REPOSITORY,"--pattern",asset,"--dir",str(folder))
            path=folder/asset; raw=path.read_bytes()
            if len(raw)!=size or sha(raw)!=expected_sha: raise RuntimeError(f"{tag}: downloaded bytes/SHA mismatch")
            results.append({"release_tag":tag,"asset":asset,"asset_bytes":size,"asset_sha256":expected_sha,**audit_bundle(path,month)})
    report={"repository":REPOSITORY,"scope":"2026-06 through 2026-11 raw v2 Releases","release_count":len(results),"status":"PASS","results":results}
    rendered=json.dumps(report,ensure_ascii=False,indent=2); print(rendered)
    summary=os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary,"a",encoding="utf-8") as f:
            f.write("# XAUUSD June-November 2026 raw v2 independent audit\n\n")
            f.write("| Month | Rows/side | Session coverage | Missing | Longest gap | Out-of-session flat/zero rows per side | Result |\n|---|---:|---:|---:|---:|---:|---|\n")
            for x in results:
                f.write(f"| {x['month']} | {x['rows_per_side']:,} | {x['session_coverage_pct']:.4f}% | {x['missing_expected_minutes']} | {x['longest_missing_run_minutes']}m | {x['out_of_session_flat_zero_volume_rows_per_side']:,} | {x['status']} |\n")
    return 0

if __name__=="__main__": raise SystemExit(main())

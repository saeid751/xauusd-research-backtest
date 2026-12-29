#!/usr/bin/env python3
"""Prepare immutable LiteFinance M1 epoch-second CSVs for Path-B shape discovery."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd

def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""): h.update(block)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    src=Path(args.source); out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    expected=[f"M1_{y}_{m:02d}.csv" for y in range(2016,2025) for m in range(1,13)]
    records=[]
    for name in expected:
        p=src/name
        if not p.is_file(): raise SystemExit(f"SOURCE_MONTH_MISSING: {name}")
        d=pd.read_csv(p,usecols=["time","open","high","low","close"])
        raw=pd.to_numeric(d["time"],errors="coerce")
        if raw.isna().any(): raise SystemExit(f"INVALID_EPOCH_SECONDS: {name}")
        ts=pd.to_datetime(raw,unit="s",utc=True,errors="coerce")
        if ts.isna().any(): raise SystemExit(f"INVALID_TIMESTAMP: {name}")
        x=pd.DataFrame({"timestamp":ts})
        for c in ("open","high","low","close"): x[c]=pd.to_numeric(d[c],errors="coerce")
        numeric=x[["open","high","low","close"]].to_numpy(dtype=float)
        if not np.isfinite(numeric).all(): raise SystemExit(f"NONFINITE_OHLC: {name}")
        valid=(x.high>=x[["open","close","low"]].max(axis=1))&(x.low<=x[["open","close","high"]].min(axis=1))
        if not valid.all(): raise SystemExit(f"INVALID_OHLC_ROWS: {name} count={int((~valid).sum())}")
        if x.timestamp.duplicated().any(): raise SystemExit(f"DUPLICATE_TIMESTAMPS: {name}")
        if not x.timestamp.is_monotonic_increasing: raise SystemExit(f"NONMONOTONIC_TIMESTAMPS: {name}")
        if len(x)==0: raise SystemExit(f"EMPTY_MONTH: {name}")
        target=out/name
        x.to_csv(target,index=False,date_format="%Y-%m-%dT%H:%M:%S%z")
        records.append({"source_file":name,"source_bytes":p.stat().st_size,"source_sha256":sha256(p),
          "rows":len(x),"first_utc":x.timestamp.iloc[0].isoformat(),"last_utc":x.timestamp.iloc[-1].isoformat(),
          "prepared_file":name,"prepared_sha256":sha256(target)})
    if len(records)!=108: raise SystemExit(f"EXPECTED_108_MONTHS_GOT_{len(records)}")
    manifest={"status":"PASS","symbol":"LiteFinance XAUUSD_l","source_time_encoding":"Unix epoch seconds, UTC",
      "months":len(records),"rows":sum(x["rows"] for x in records),"records":records,
      "policy":"Read-only source; no fill-forward, synthetic bars, or source modification."}
    (out/"source_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps({"status":"PREPARED_PASS","months":len(records),"rows":manifest["rows"]},indent=2))

if __name__=="__main__": main()

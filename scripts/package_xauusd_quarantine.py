#!/usr/bin/env python3
"""Preserve a failed monthly XAUUSD raw extract in an explicitly non-research quarantine Release."""
from __future__ import annotations
import argparse, csv, hashlib, json, tarfile
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def month_bounds(month: str):
    y,m=map(int,month.split("-"))
    nxt=date(y+(m==12),1 if m==12 else m+1,1)
    return date(y,m,1),nxt

def locate_side(root: Path, month: str, side: str) -> Path:
    candidates=[p for p in root.rglob("*.csv") if month in p.name and side in p.name.lower()]
    if len(candidates)!=1:
        raise ValueError(f"expected exactly one {side} CSV for {month}; found {len(candidates)}")
    return candidates[0]

def inspect_csv(path: Path):
    with path.open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        required={"timestamp","open","high","low","close","volume"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path.name}: required columns missing")
        rows=list(reader)
    stamps=[int(r["timestamp"]) for r in rows]
    ordered=all(a<b for a,b in zip(stamps,stamps[1:]))
    timestamp_sequence_sha256=digest("\\n".join(map(str,stamps)).encode())
    bad_ohlc=0
    for r in rows:
        o,h,l,c=map(float,(r["open"],r["high"],r["low"],r["close"]))
        if h<max(o,c,l) or l>min(o,c,h): bad_ohlc+=1
    return {"rows":len(rows),"first_timestamp_ms":stamps[0] if stamps else None,
            "last_timestamp_ms":stamps[-1] if stamps else None,
            "timestamp_sequence_sha256":timestamp_sequence_sha256,
            "strictly_increasing_unique":ordered,"bad_ohlc_rows":bad_ohlc}

def build(month: str, raw_root: Path, diagnostics: Path|None, output: Path):
    start,end=month_bounds(month)
    files={side:locate_side(raw_root,month,side) for side in ("bid","ask")}
    records={}
    for side,path in files.items():
        data=path.read_bytes()
        records[side]={"archive_name":f"raw/{side}/{path.name}","bytes":len(data),
                       "sha256":digest(data),**inspect_csv(path)}
    diag=json.loads(diagnostics.read_text()) if diagnostics and diagnostics.exists() else None
    manifest={"schema_version":1,"instrument":"XAUUSD","month":month,
              "start_utc_inclusive":start.isoformat(),"end_utc_exclusive":end.isoformat(),
              "status":"QC_FAILED_QUARANTINE","research_eligible":False,
              "purpose":"Preserve source bytes for audit; not approved for strategy research or backtesting.",
              "sides":records,
              "bid_ask_timestamps_aligned":(records["bid"]["rows"]==records["ask"]["rows"] and
                  records["bid"]["timestamp_sequence_sha256"]==records["ask"]["timestamp_sequence_sha256"]),
              "diagnostics":diag,
              "certification":"FAILED_OR_NOT_CERTIFIED"}
    output.parent.mkdir(parents=True,exist_ok=True)
    with tarfile.open(output,"w:gz") as tf:
        for side,path in files.items():
            tf.add(path,arcname=f"raw/{side}/{path.name}")
        info=tarfile.TarInfo("manifest.json")
        payload=(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n").encode()
        info.size=len(payload)
        import io
        tf.addfile(info,io.BytesIO(payload))
        if diagnostics and diagnostics.exists():
            tf.add(diagnostics,arcname="diagnostics.json")
    print(json.dumps(manifest,indent=2,ensure_ascii=False))
    return manifest

def verify(archive: Path):
    with tarfile.open(archive,"r:gz") as tf:
        m=tf.extractfile("manifest.json")
        if m is None: raise ValueError("manifest.json missing")
        manifest=json.loads(m.read())
        if manifest.get("status")!="QC_FAILED_QUARANTINE" or manifest.get("research_eligible") is not False:
            raise ValueError("quarantine manifest status is unsafe or ambiguous")
        for side,rec in manifest["sides"].items():
            f=tf.extractfile(rec["archive_name"])
            if f is None: raise ValueError(f"{side} raw file missing")
            data=f.read()
            if len(data)!=rec["bytes"] or digest(data)!=rec["sha256"]:
                raise ValueError(f"{side} raw bytes/hash mismatch")
    print(json.dumps({"status":"QUARANTINE_ARCHIVE_VERIFIED","research_eligible":False,
                      "month":manifest["month"],"sides":manifest["sides"]},indent=2))
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--month",required=True); p.add_argument("--raw-root",type=Path,required=True)
    p.add_argument("--output",type=Path); p.add_argument("--diagnostics",type=Path)
    p.add_argument("--verify-archive",type=Path)
    a=p.parse_args()
    if a.verify_archive: verify(a.verify_archive)
    else:
        if not a.output: p.error("--output is required unless --verify-archive is used")
        build(a.month,a.raw_root,a.diagnostics,a.output)
if __name__=="__main__": main()

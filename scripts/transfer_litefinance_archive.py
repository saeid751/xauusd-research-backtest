#!/usr/bin/env python3
"""Find, audit, package and publish existing LiteFinance XAUUSD_l CSV exports.

No market-data download, source mutation, Git-history data commit, or silent
replacement of an existing GitHub Release is performed.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, hashlib, json, os, re, subprocess, sys
import tarfile, urllib.error, urllib.parse, urllib.request
from pathlib import Path

REPO = "saeid751/xauusd-research-backtest"
BRANCH = "data/litefinance-mt5-separate-20261226"
TAG = "litefinance-xauusd-l-20261228"
ASSET = "LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz"
TF_RE = re.compile(r"(?<![A-Z0-9])(MN1|M1|M5|M15|M30|H1|H4|D1|W1)(?![A-Z0-9])", re.I)
TIME_KEYS = {"time","timestamp","datetime","date","date_time","time_msc","timestamp_msc","utc","gmt"}
OHLC = {"open":{"open","o","<open>"},"high":{"high","h","<high>"},"low":{"low","l","<low>"},"close":{"close","c","<close>"}}

def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def roots(extra):
    candidates=[
      r"C:\Users\kbpl7\AppData\Local\MT5HistoryAudit\FULL_BACKTEST_20261225T114909Z\monthly_data",
      "/mnt/c/Users/kbpl7/AppData/Local/MT5HistoryAudit/FULL_BACKTEST_20261225T114909Z/monthly_data",
      "/workspace","/workspaces","/workspace/chats","/mnt/data",str(Path.home())]
    candidates += extra
    out=[]; seen=set()
    for x in candidates:
        p=Path(os.path.expandvars(os.path.expanduser(x)))
        try:p=p.resolve()
        except Exception:pass
        if p.is_dir() and str(p).lower() not in seen: out.append(p);seen.add(str(p).lower())
    return out

def discover(root_list, limit=200000):
    found=[]; errors=[]; seen=set(); scanned=0
    skip={".git","node_modules",".cache","__pycache__","venv",".venv","site-packages","proc","sys","dev"}
    for root in root_list:
        for base,dirs,files in os.walk(root,topdown=True,onerror=lambda e:errors.append(str(e))):
            dirs[:]=[d for d in dirs if d.lower() not in skip and not d.startswith(".")]
            for name in files:
                if not name.lower().endswith(".csv"): continue
                p=Path(base)/name
                try:
                    rp=str(p.resolve())
                    if rp in seen:continue
                    seen.add(rp);scanned+=1
                    if scanned>limit:return found,scanned,errors+[f"scan cap reached: {limit}"]
                    low=(rp+" "+name).lower()
                    if "xauusd_l" in low and p.stat().st_size>=64:found.append(p)
                except OSError as e:errors.append(f"{p}: {e}")
    return found,scanned,errors

def timestamp(s):
    s=(s or "").strip()
    if not s:return None
    if re.fullmatch(r"\d{10,16}(?:\.\d+)?",s):
        n=float(s)
        if n>1e14:n/=1e6
        elif n>1e11:n/=1e3
        return dt.datetime.fromtimestamp(n,dt.timezone.utc)
    try:
        x=dt.datetime.fromisoformat(s.replace("Z","+00:00"))
        return x.replace(tzinfo=dt.timezone.utc) if x.tzinfo is None else x.astimezone(dt.timezone.utc)
    except ValueError:
        for fmt in ("%Y.%m.%d %H:%M","%Y.%m.%d %H:%M:%S","%Y-%m-%d %H:%M:%S","%Y-%m-%d"):
            try:return dt.datetime.strptime(s,fmt).replace(tzinfo=dt.timezone.utc)
            except ValueError:pass
    return None

def audit(p):
    r={"path":str(p),"name":p.name,"bytes":p.stat().st_size,"sha256":digest(p),"status":"FAIL","errors":[]}
    m=TF_RE.search((str(p)+" "+p.name).upper());r["timeframe"]=m.group(1).upper() if m else "UNKNOWN"
    try:
        with p.open("r",encoding="utf-8-sig",newline="") as f:
            sample=f.read(8192);f.seek(0)
            try:dialect=csv.Sniffer().sniff(sample,delimiters=",;\t")
            except csv.Error:dialect=csv.excel
            rd=csv.DictReader(f,dialect=dialect)
            if not rd.fieldnames:raise ValueError("CSV header missing")
            norm={re.sub(r"[^a-z0-9_<>]","",x.strip().lower()):x for x in rd.fieldnames if x}
            tc=next((norm[k] for k in TIME_KEYS if k in norm),None)
            oc={k:next((norm[a] for a in aliases if a in norm),None) for k,aliases in OHLC.items()}
            if not tc or not all(oc.values()):raise ValueError(f"timestamp/OHLC columns not identified: {rd.fieldnames}")
            n=bad_t=dups=nonmono=bad_ohlc=0;first=last=prev=None;seen=set()
            for row in rd:
                if not row or not any((v or "").strip() for v in row.values()):continue
                n+=1;t=timestamp(row.get(tc))
                if t is None:bad_t+=1
                else:
                    if first is None:first=t
                    key=t.isoformat()
                    if key in seen:dups+=1
                    if prev is not None and t<=prev:nonmono+=1
                    seen.add(key);prev=t;last=t
                try:
                    v={k:float(row[c]) for k,c in oc.items()}
                    if not all(map(lambda z:z==z and abs(z)!=float("inf"),v.values())) or min(v.values())<=0 or v["high"]<max(v["open"],v["close"],v["low"]) or v["low"]>min(v["open"],v["close"],v["high"]):bad_ohlc+=1
                except Exception:bad_ohlc+=1
            r.update(rows=n,first_utc=first.isoformat() if first else None,last_utc=last.isoformat() if last else None,bad_timestamps=bad_t,duplicate_timestamps=dups,non_monotonic_timestamps=nonmono,bad_ohlc_rows=bad_ohlc,columns=rd.fieldnames)
            if not n:r["errors"].append("empty CSV")
            if bad_t or dups or nonmono or bad_ohlc:r["errors"].append("structural validation failed")
            r["provenance"]="UNVERIFIED; MT5 source/native-vs-derived status must be confirmed"
            if n and not r["errors"]:r["status"]="PASS_STRUCTURAL"
    except Exception as e:r["errors"].append(str(e))
    return r

def token_from_git():
    try:
        p=subprocess.run(["git","credential","fill"],input="protocol=https\nhost=github.com\n\n",text=True,capture_output=True,timeout=15)
        if p.returncode==0:
            d=dict(x.split("=",1) for x in p.stdout.splitlines() if "=" in x)
            if d.get("password"):return d["password"]
    except Exception:pass
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

def request(token,method,url,data=None,raw=None,content_type="application/json"):
    h={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"LiteFinance-MT5-Archive"}
    if data is not None:h["Content-Type"]="application/json";body=json.dumps(data).encode()
    else:h["Content-Type"]=content_type;body=raw
    req=urllib.request.Request(url,data=body,headers=h,method=method)
    with urllib.request.urlopen(req,timeout=240) as res:return res.read()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",action="append",default=[],help="additional search root (repeatable)")
    ap.add_argument("--output",default="litefinance_transfer_staging")
    ap.add_argument("--no-upload",action="store_true")
    ap.add_argument("--self-test",action="store_true")
    a=ap.parse_args();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True)
    if a.self_test:
        p=out/"selftest.csv";p.write_text("Time,Open,High,Low,Close\n2026-01-01 00:00:00,1,2,0.5,1.5\n2026-01-01 00:01:00,1.5,2,1,1.7\n",encoding="utf-8")
        r=audit(p);assert r["status"]=="PASS_STRUCTURAL",r;p.unlink()
        print("SELF_TEST_PASS",r["rows"],r["sha256"]);return 0
    rs=roots(a.root);files,scanned,errors=discover(rs)
    print("SEARCH_ROOTS",json.dumps([str(x) for x in rs],ensure_ascii=False))
    print("SCANNED_CSV",scanned,"XAUUSD_L_CANDIDATES",len(files))
    rows=[audit(p) for p in files]
    report={"repo":REPO,"branch":BRANCH,"symbol":"XAUUSD_l","generated_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"roots":[str(x) for x in rs],"scanned_csv":scanned,"scan_errors":errors,"files":rows,"status":"INVENTORY_ONLY"}
    (out/"discovery_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    keys=sorted({k for r in rows for k in r})
    with (out/"manifest.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
    (out/"SHA256SUMS.txt").write_text("".join(f'{r["sha256"]}  {Path(r["path"]).name}\n' for r in rows),encoding="utf-8")
    if not files:print("BLOCKED_NO_SOURCE: no clearly named XAUUSD_l CSV is accessible; no upload attempted.");return 2
    if any(r["status"]!="PASS_STRUCTURAL" for r in rows):print("BLOCKED_QA: one or more files failed; inspect discovery_report.json; no upload.");return 3
    tfs=sorted({r["timeframe"] for r in rows})
    archive=out/ASSET
    with tarfile.open(archive,"w:gz",compresslevel=6) as tar:
        for p,r in zip(files,rows):tar.add(p,arcname=f'raw/{r["timeframe"]}/{p.name}',recursive=False)
        for name in ("manifest.csv","SHA256SUMS.txt","discovery_report.json"):tar.add(out/name,arcname="manifests/"+name)
    local_sha=digest(archive);size=archive.stat().st_size
    report.update(status="PACKAGED_NOT_UPLOADED",timeframes=tfs,archive={"name":ASSET,"bytes":size,"sha256":local_sha})
    (out/"discovery_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print("PACKAGE_READY",json.dumps({"files":len(files),"timeframes":tfs,"bytes":size,"sha256":local_sha},ensure_ascii=False))
    if a.no_upload:print("NO_UPLOAD requested");return 0
    token=token_from_git()
    if not token:print("BLOCKED_GITHUB_AUTH: no existing git credential or GITHUB_TOKEN/GH_TOKEN; token not printed.");return 4
    base="https://api.github.com/repos/"+REPO
    try:request(token,"GET",base+"/releases/tags/"+urllib.parse.quote(TAG,safe=""));print("BLOCKED_RELEASE_EXISTS: refusing to overwrite existing release.");return 5
    except urllib.error.HTTPError as e:
        if e.code!=404:raise
    rel=json.loads(request(token,"POST",base+"/releases",{"tag_name":TAG,"target_commitish":BRANCH,"name":"LiteFinance XAUUSD_l MT5 exports","body":"Existing LiteFinance MT5 XAUUSD_l exports, preserved byte-for-byte. See attached manifests. Structural validation is not a broker-provenance or backtest-readiness certification.","draft":True,"prerelease":False}))
    up=rel["upload_url"].split("{")[0]+"?name="+urllib.parse.quote(ASSET)
    with archive.open("rb") as f:
        # Keep memory use bounded while creating a single request body for urllib.
        raw=f.read()
    uploaded=json.loads(request(token,"POST",up,raw=raw,content_type="application/gzip"))
    fresh=json.loads(request(token,"GET",base+f'/releases/{rel["id"]}'))
    assets=[x for x in fresh.get("assets",[]) if x.get("name")==ASSET]
    if len(assets)!=1:raise RuntimeError(f"release read-back asset count={len(assets)}")
    req=urllib.request.Request(assets[0]["browser_download_url"],headers={"User-Agent":"LiteFinance-MT5-Archive"})
    with urllib.request.urlopen(req,timeout=240) as res:downloaded=res.read()
    remote_sha=hashlib.sha256(downloaded).hexdigest()
    if len(downloaded)!=size or remote_sha!=local_sha:raise RuntimeError(f"read-back mismatch: bytes={len(downloaded)} sha256={remote_sha}")
    final=json.loads(request(token,"PATCH",base+f'/releases/{rel["id"]}',{"draft":False}))
    report.update(status="TRANSFER_VERIFIED",release_url=final.get("html_url"),release_id=rel["id"],asset_id=uploaded.get("id"),readback_bytes=len(downloaded),readback_sha256=remote_sha)
    (out/"discovery_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print("TRANSFER_VERIFIED",json.dumps({"release":final.get("html_url"),"files":len(files),"timeframes":tfs,"bytes":size,"sha256":remote_sha},ensure_ascii=False))
    return 0

if __name__=="__main__":
    try:sys.exit(main())
    except Exception as e:print("FAILED",type(e).__name__,str(e),file=sys.stderr);sys.exit(10)

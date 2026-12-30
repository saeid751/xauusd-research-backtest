#!/usr/bin/env python3
import argparse,csv,hashlib,json,math,pathlib,tarfile
from collections import Counter
from datetime import datetime,timezone

EXPECTED="adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"
HINTS=("volume","tick_volume","tickvolume","real_volume","realvolume","vol","ticks")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
def norm(s): return "".join(x for x in s.strip().lower() if x.isalnum() or x=="_")
def audit_csv(p):
 with open(p,encoding="utf-8-sig",newline="") as f:
  r=csv.DictReader(f); cols=r.fieldnames or []
  if not {"time","open","high","low","close"}.issubset(cols): raise ValueError("BAD_OHLC_SCHEMA:"+p.name+":"+str(cols))
  cand=[c for c in cols if any(h in norm(c) for h in HINTS)]
  st={c:{"nonempty":0,"numeric":0,"positive":0,"zero":0,"negative":0,"min":None,"max":None} for c in cand}
  n=bad=nonmono=dups=0; first=last=prev=None
  for row in r:
   n+=1
   try:
    t=int(float(row["time"]))
    if first is None:first=t
    if prev is not None:
     nonmono+=t<prev; dups+=t==prev
    prev=last=t
   except: bad+=1
   for c in cand:
    v=(row.get(c) or "").strip()
    if not v: continue
    q=st[c];q["nonempty"]+=1
    try:
     x=float(v)
     if not math.isfinite(x):continue
     q["numeric"]+=1
     if x>0:q["positive"]+=1
     elif x==0:q["zero"]+=1
     else:q["negative"]+=1
     q["min"]=x if q["min"] is None else min(q["min"],x)
     q["max"]=x if q["max"] is None else max(q["max"],x)
    except:pass
 return {"file":p.name,"sha256":sha(p),"columns":cols,"rows":n,"first_epoch":first,"last_epoch":last,"bad_time_rows":bad,"nonmonotonic_rows":nonmono,"duplicate_adjacent_timestamps":dups,"volume_candidates":st}
def run(archive,out):
 out.mkdir(parents=True,exist_ok=True)
 with tarfile.open(archive,"r:gz") as tf:
  ms=[]
  for m in tf.getmembers():
   pp=pathlib.PurePosixPath(m.name)
   if pp.is_absolute() or ".." in pp.parts:raise ValueError("UNSAFE_ARCHIVE_PATH")
   if m.isfile() and m.name.startswith("raw/M1/") and m.name.endswith(".csv"):ms.append(m)
  if len(ms)!=188:raise ValueError("EXPECTED_188_M1_FILES_GOT_"+str(len(ms)))
  rows=[]
  for m in sorted(ms,key=lambda z:z.name):
   f=tf.extractfile(m); p=pathlib.Path("/tmp/pa-volume-audit-source")/pathlib.Path(m.name).name
   p.parent.mkdir(parents=True,exist_ok=True)
   with open(p,"wb") as w:
    while True:
     b=f.read(1048576)
     if not b:break
     w.write(b)
   rows.append(audit_csv(p))
 ah=sha(archive)
 if ah!=EXPECTED:raise ValueError("ARCHIVE_SHA256_MISMATCH:"+ah)
 cf=Counter(c for r in rows for c in r["columns"])
 names=sorted({c for r in rows for c in r["volume_candidates"]}); agg={}
 for c in names:
  agg[c]={k:sum(r["volume_candidates"].get(c,{}).get(k,0) or 0 for r in rows) for k in ("nonempty","numeric","positive","zero","negative")}
  lo=[r["volume_candidates"].get(c,{}).get("min") for r in rows if r["volume_candidates"].get(c,{}).get("min") is not None]
  hi=[r["volume_candidates"].get(c,{}).get("max") for r in rows if r["volume_candidates"].get(c,{}).get("max") is not None]
  agg[c].update({"min":min(lo) if lo else None,"max":max(hi) if hi else None,"files_with_column":sum(c in r["columns"] for r in rows)})
 report={"generated_utc":datetime.now(timezone.utc).isoformat(),"archive":{"name":archive.name,"bytes":archive.stat().st_size,"sha256":ah},"file_count":len(rows),"total_rows":sum(r["rows"] for r in rows),"column_frequency":dict(cf),"volume_candidates":agg,"files_with_any_volume_candidate":sum(bool(r["volume_candidates"]) for r in rows),"files":rows}
 (out/"SOURCE_VOLUME_AUDIT.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 with open(out/"MONTH_MANIFEST.csv","w",newline="",encoding="utf-8") as f:
  w=csv.writer(f);w.writerow(["file","sha256","rows","first_epoch","last_epoch","bad_time_rows","nonmonotonic_rows","duplicate_adjacent_timestamps","columns"])
  for r in rows:w.writerow([r[k] for k in ("file","sha256","rows","first_epoch","last_epoch","bad_time_rows","nonmonotonic_rows","duplicate_adjacent_timestamps")]+[";".join(r["columns"])])
 md=["# LiteFinance M1 source volume audit","",f"- Archive SHA-256: {ah}",f"- Files: {len(rows)}/188",f"- Total rows: {report['total_rows']:,}",f"- Columns: {', '.join(cf)}",f"- Volume candidates: {', '.join(names) if names else 'NONE'}",""]
 for c,v in agg.items():md += [f"## {c}",f"- Present in {v['files_with_column']}/188 files",f"- Nonempty/numeric/positive/zero/negative: {v['nonempty']:,}/{v['numeric']:,}/{v['positive']:,}/{v['zero']:,}/{v['negative']:,}",f"- Min/max: {v['min']} / {v['max']}",""]
 md += ["## Interpretation","Tick volume is broker tick activity, not centralized exchange volume. real_volume semantics must be verified before treating it as traded volume. This audit establishes field availability and numeric integrity, not strategy profitability."]
 (out/"SOURCE_VOLUME_AUDIT.md").write_text("\n".join(md)+"\n",encoding="utf-8")
 print(json.dumps({k:report[k] for k in ("file_count","total_rows","column_frequency","volume_candidates")},indent=2))
def selftest():
 import tempfile
 with tempfile.TemporaryDirectory() as td:
  p=pathlib.Path(td)/"x.csv";p.write_text("time,open,high,low,close,tick_volume,real_volume\n1,1,2,0,1,12,0\n2,1,2,0,1,0,4\n")
  r=audit_csv(p);assert r["volume_candidates"]["tick_volume"]["positive"]==1;assert r["volume_candidates"]["real_volume"]["zero"]==1
 print("SELF_TEST_PASS")
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--archive",type=pathlib.Path);a.add_argument("--out",type=pathlib.Path);a.add_argument("--self-test",action="store_true");x=a.parse_args()
 if x.self_test:selftest()
 else:run(x.archive,x.out)

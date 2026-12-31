#!/usr/bin/env python3
import argparse,csv,hashlib,json,math,pathlib,tarfile
from collections import Counter
from datetime import datetime,timezone

EXPECTED="adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"
HINTS=("volume","tick_volume","tickvolume","real_volume","realvolume","vol","ticks")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def norm(s):return "".join(x for x in s.strip().lower() if x.isalnum() or x=="_")
def spread_key(x):
 return str(int(x)) if float(x).is_integer() else repr(float(x))
def audit_csv(p):
 with open(p,encoding="utf-8-sig",newline="") as f:
  r=csv.DictReader(f);cols=r.fieldnames or []
  if not {"time","open","high","low","close","spread"}.issubset(cols):raise ValueError("BAD_OHLC_OR_SPREAD_SCHEMA:"+p.name+":"+str(cols))
  cand=[c for c in cols if any(h in norm(c) for h in HINTS)]
  st={c:{"nonempty":0,"numeric":0,"positive":0,"zero":0,"negative":0,"min":None,"max":None} for c in cand}
  sp={"nonempty":0,"numeric":0,"positive":0,"zero":0,"negative":0,"non_integer":0,"min":None,"max":None}
  sp_freq=Counter();sp_thresholds=Counter();sp_outliers=[];prev_row=None;pending_outliers=[]
  price_precision={c:Counter() for c in ("open","high","low","close")}
  n=bad=nonmono=dups=0;first=last=prev=None
  for row in r:
   if pending_outliers:
    for rec in pending_outliers:
     rec.update({"next_time":row.get("time",""),"next_open":row.get("open",""),"next_high":row.get("high",""),"next_low":row.get("low",""),"next_close":row.get("close",""),"next_spread_points":row.get("spread","")})
    pending_outliers.clear()
   n+=1
   try:
    t=int(float(row["time"]))
    if first is None:first=t
    if prev is not None:
     nonmono+=t<prev;dups+=t==prev
    prev=last=t
   except:bad+=1
   for pc in price_precision:
    rawp=(row.get(pc) or "").strip()
    if rawp:
     decimals=len(rawp.split(".",1)[1].rstrip("0")) if "." in rawp else 0
     price_precision[pc][str(decimals)]+=1
   for c in cand:
    v=(row.get(c) or "").strip()
    if not v:continue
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
   raw=(row.get("spread") or "").strip()
   if raw:
    sp["nonempty"]+=1
    try:
     x=float(raw)
     if math.isfinite(x):
      sp["numeric"]+=1
      if x>0:sp["positive"]+=1
      elif x==0:sp["zero"]+=1
      else:sp["negative"]+=1
      if not x.is_integer():sp["non_integer"]+=1
      sp["min"]=x if sp["min"] is None else min(sp["min"],x)
      sp["max"]=x if sp["max"] is None else max(sp["max"],x)
      sp_freq[spread_key(x)]+=1
      for th in (100,200,500,1000,10000,100000):
       if x>th:sp_thresholds[str(th)]+=1
      if x>1000:
       rec={"time":row.get("time",""),"open":row.get("open",""),"high":row.get("high",""),
        "low":row.get("low",""),"close":row.get("close",""),"tick_volume":row.get("tick_volume",""),
        "spread_points":x,"real_volume":row.get("real_volume",""),
        "prev_time":prev_row.get("time","") if prev_row else "",
        "prev_open":prev_row.get("open","") if prev_row else "",
        "prev_high":prev_row.get("high","") if prev_row else "",
        "prev_low":prev_row.get("low","") if prev_row else "",
        "prev_close":prev_row.get("close","") if prev_row else "",
        "prev_spread_points":prev_row.get("spread","") if prev_row else "",
        "next_time":"","next_open":"","next_high":"","next_low":"","next_close":"","next_spread_points":""}
       sp_outliers.append(rec);pending_outliers.append(rec)
    except:pass
   prev_row=row.copy()
 return {"file":p.name,"sha256":sha(p),"columns":cols,"rows":n,"first_epoch":first,"last_epoch":last,
         "bad_time_rows":bad,"nonmonotonic_rows":nonmono,"duplicate_adjacent_timestamps":dups,
         "volume_candidates":st,"spread_stats":sp,"spread_frequency":dict(sp_freq),
         "spread_threshold_counts":dict(sp_thresholds),"spread_outliers":sp_outliers,
         "price_precision":{k:dict(v) for k,v in price_precision.items()}}
def quantile(freq,q,total):
 target=q*(total-1);cum=0
 for key,count in sorted(freq.items(),key=lambda kv:float(kv[0])):
  if cum+count>target:return float(key)
  cum+=count
 return None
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
   f=tf.extractfile(m);p=pathlib.Path("/tmp/pa-volume-audit-source")/pathlib.Path(m.name).name;p.parent.mkdir(parents=True,exist_ok=True)
   with open(p,"wb") as w:
    while True:
     b=f.read(1048576)
     if not b:break
     w.write(b)
   rows.append(audit_csv(p))
 ah=sha(archive)
 if ah!=EXPECTED:raise ValueError("ARCHIVE_SHA256_MISMATCH:"+ah)
 cf=Counter(c for r in rows for c in r["columns"])
 names=sorted({c for r in rows for c in r["volume_candidates"]});agg={}
 for c in names:
  agg[c]={k:sum(r["volume_candidates"].get(c,{}).get(k,0) or 0 for r in rows) for k in ("nonempty","numeric","positive","zero","negative")}
  lo=[r["volume_candidates"].get(c,{}).get("min") for r in rows if r["volume_candidates"].get(c,{}).get("min") is not None]
  hi=[r["volume_candidates"].get(c,{}).get("max") for r in rows if r["volume_candidates"].get(c,{}).get("max") is not None]
  agg[c].update({"min":min(lo) if lo else None,"max":max(hi) if hi else None,"files_with_column":sum(c in r["columns"] for r in rows)})
 spfreq=Counter()
 for r in rows:spfreq.update(r["spread_frequency"])
 nsp=sum(spfreq.values())
 spread_agg={k:sum(r["spread_stats"].get(k,0) or 0 for r in rows) for k in ("nonempty","numeric","positive","zero","negative","non_integer")}
 spread_agg.update({"min":min((r["spread_stats"]["min"] for r in rows if r["spread_stats"]["min"] is not None),default=None),
  "max":max((r["spread_stats"]["max"] for r in rows if r["spread_stats"]["max"] is not None),default=None),
  "files_with_column":sum("spread" in r["columns"] for r in rows),
  "unique_values":len(spfreq),"p50":quantile(spfreq,.50,nsp),"p75":quantile(spfreq,.75,nsp),
  "p90":quantile(spfreq,.90,nsp),"p95":quantile(spfreq,.95,nsp),"p99":quantile(spfreq,.99,nsp),
  "threshold_counts":{str(th):sum(r["spread_threshold_counts"].get(str(th),0) for r in rows) for th in (100,200,500,1000,10000,100000)},
  "top_values":[{"points":float(k),"rows":v} for k,v in spfreq.most_common(20)]})
 price_precision={k:Counter() for k in ("open","high","low","close")}
 outliers=[]
 for r in rows:
  for k,v in r["price_precision"].items():price_precision[k].update(v)
  outliers.extend({"file":r["file"],**x} for x in r["spread_outliers"])
 outliers.sort(key=lambda x:float(x["spread_points"]),reverse=True)
 report={"generated_utc":datetime.now(timezone.utc).isoformat(),"archive":{"name":archive.name,"bytes":archive.stat().st_size,"sha256":ah},
  "file_count":len(rows),"total_rows":sum(r["rows"] for r in rows),"column_frequency":dict(cf),
  "volume_candidates":agg,"spread_units":"MqlRates.spread is an integer count of points; price conversion requires the symbol's SYMBOL_POINT.",
  "spread_point_size":"NOT_VERIFIED_FROM_CSV; must be read from LiteFinance MT5 XAUUSD_l SYMBOL_POINT metadata.",
  "spread_aggregate":spread_agg,"spread_frequency":dict(spfreq),
  "price_precision":{k:dict(v) for k,v in price_precision.items()},
  "spread_outlier_rows_over_1000_points":len(outliers),
  "files_with_any_volume_candidate":sum(bool(r["volume_candidates"]) for r in rows),"files":rows}
 (out/"SOURCE_VOLUME_AUDIT.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 with open(out/"SPREAD_OUTLIERS_OVER_1000_POINTS.csv","w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=["file","time","open","high","low","close","tick_volume","spread_points","real_volume","prev_time","prev_open","prev_high","prev_low","prev_close","prev_spread_points","next_time","next_open","next_high","next_low","next_close","next_spread_points"])
  w.writeheader();w.writerows(outliers)
 (out/"PRICE_PRECISION.json").write_text(json.dumps(report["price_precision"],indent=2),encoding="utf-8")
 with open(out/"MONTH_MANIFEST.csv","w",newline="",encoding="utf-8") as f:
  w=csv.writer(f);w.writerow(["file","sha256","rows","first_epoch","last_epoch","bad_time_rows","nonmonotonic_rows","duplicate_adjacent_timestamps","spread_nonempty","spread_numeric","spread_zero","spread_positive","spread_non_integer","spread_min","spread_max","columns"])
  for r in rows:
   sp=r["spread_stats"]
   w.writerow([r[k] for k in ("file","sha256","rows","first_epoch","last_epoch","bad_time_rows","nonmonotonic_rows","duplicate_adjacent_timestamps")]+[sp[k] for k in ("nonempty","numeric","zero","positive","non_integer","min","max")]+[";".join(r["columns"])])
 md=["# LiteFinance M1 source spread and volume audit","",f"- Archive SHA-256: {ah}",f"- Files: {len(rows)}/188",f"- Total rows: {report['total_rows']:,}",
  f"- Columns: {', '.join(cf)}",f"- Volume candidates: {', '.join(names) if names else 'NONE'}","",
  "## Historical MqlRates spread field","- Unit: integer points (MQL5 MqlRates.spread).",
  "- XAUUSD_l SYMBOL_POINT: NOT VERIFIED from the CSV; do not convert points to price until MT5 symbol metadata is confirmed.",
  f"- Rows with numeric spread: {spread_agg['numeric']:,}",f"- Zero / positive / negative: {spread_agg['zero']:,} / {spread_agg['positive']:,} / {spread_agg['negative']:,}",
  f"- Min / p50 / p75 / p90 / p95 / p99 / max points: {spread_agg['min']} / {spread_agg['p50']} / {spread_agg['p75']} / {spread_agg['p90']} / {spread_agg['p95']} / {spread_agg['p99']} / {spread_agg['max']}",
  f"- Unique spread values: {spread_agg['unique_values']}",f"- Threshold counts (>100/>200/>500/>1000/>10000/>100000 points): {spread_agg['threshold_counts']}",
  f"- Rows >1000 points exported for review: {len(outliers):,}",f"- Price decimal precision: {report['price_precision']}",
  f"- Most frequent values: {spread_agg['top_values']}","",
  "## Volume field statistics",""]
 for c,v in agg.items():
  md += [f"### {c}",f"- Present in {v['files_with_column']}/188 files",
   f"- Nonempty/numeric/positive/zero/negative: {v['nonempty']:,}/{v['numeric']:,}/{v['positive']:,}/{v['zero']:,}/{v['negative']:,}",
   f"- Min/max: {v['min']} / {v['max']}",""]
 md += ["## Interpretation","The MQL5 MqlRates structure defines spread as an integer point count. The CSV alone does not identify the symbol's point size, so this audit reports points and does not convert to price.",
  "Tick volume is broker tick activity, not centralized exchange volume. real_volume semantics remain unverified. This audit measures stored historical spread points, not intrabar Ask paths or execution slippage."]
 (out/"SOURCE_VOLUME_AUDIT.md").write_text("\n".join(md)+"\n",encoding="utf-8")
 print(json.dumps({"file_count":len(rows),"total_rows":report["total_rows"],"spread_aggregate":spread_agg,
  "spread_outlier_rows_over_1000_points":len(outliers),"price_precision":report["price_precision"],"volume_candidates":agg},indent=2))
def selftest():
 import tempfile
 with tempfile.TemporaryDirectory() as td:
  p=pathlib.Path(td)/"x.csv"
  p.write_text("time,open,high,low,close,tick_volume,real_volume,spread\n1,1,2,0,1,12,0,0\n2,1,2,0,1,0,4,5\n",encoding="utf-8")
  r=audit_csv(p)
  assert r["volume_candidates"]["tick_volume"]["positive"]==1
  assert r["volume_candidates"]["real_volume"]["zero"]==1
  assert r["spread_stats"]["zero"]==1 and r["spread_stats"]["positive"]==1
  assert r["spread_frequency"]=={"0":1,"5":1}
 print("SELF_TEST_PASS")
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--archive",type=pathlib.Path);a.add_argument("--out",type=pathlib.Path);a.add_argument("--self-test",action="store_true");x=a.parse_args()
 if x.self_test:selftest()
 else:run(x.archive,x.out)

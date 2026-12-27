#!/usr/bin/env python3
"""Derive calendar MN1 OHLCV from the archived LiteFinance XAUUSD_l M1 export.
Raw M1 files are read-only; no missing bars are filled or fabricated.
"""
import argparse,csv,datetime as dt,hashlib,io,json,re,sqlite3,tarfile,tempfile
from decimal import Decimal
from pathlib import Path
SOURCE_SHA="adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"
SOURCE_BYTES=79310569
OUTPUT="LITEFINANCE_XAUUSD_L_MN1_DERIVED_FROM_M1_2011-05_2026-12.csv"
TIME_KEYS={"time","timestamp","datetime","date","date_time","utc","gmt"}
ALIASES={"open":{"open","o","<open>"},"high":{"high","h","<high>"},"low":{"low","l","<low>"},"close":{"close","c","<close>"},"tick_volume":{"tick_volume","tickvol","volume","<tickvol>"},"real_volume":{"real_volume","realvol","<vol>"},"spread":{"spread","<spread>"}}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def timestamp(s):
 s=(s or "").strip()
 if re.fullmatch(r"\d{10,16}",s):
  n=int(s)
  if n>10**14:n=n/10**6
  elif n>10**11:n=n/10**3
  return dt.datetime.fromtimestamp(n,dt.timezone.utc)
 try:return dt.datetime.fromisoformat(s.replace("Z","+00:00"))
 except ValueError:pass
 for fmt in ("%Y.%m.%d %H:%M:%S","%Y.%m.%d %H:%M","%Y-%m-%d %H:%M:%S","%Y-%m-%d %H:%M","%Y-%m-%d"):
  try:return dt.datetime.strptime(s,fmt)
  except ValueError:pass
 raise ValueError("unrecognized timestamp "+repr(s))
def number(s,required=True):
 s=(s or "").strip()
 if not s:
  if required:raise ValueError("missing numeric field")
  return None
 x=Decimal(s)
 if not x.is_finite():raise ValueError("non-finite numeric field")
 return x
def columns(headers):
 n={re.sub(r"[^a-z0-9_<>]","",x.strip().lower()):x for x in headers if x}
 t=next((n[k] for k in TIME_KEYS if k in n),None)
 c={k:next((n[a] for a in v if a in n),None) for k,v in ALIASES.items()}
 if not t or not all(c[k] for k in ("open","high","low","close")):raise ValueError("timestamp/OHLC columns missing "+repr(headers))
 return t,c
def build(archive,out):
 archive=Path(archive);out=Path(out);out.mkdir(parents=True,exist_ok=True)
 if archive.stat().st_size!=SOURCE_BYTES or sha(archive)!=SOURCE_SHA:raise ValueError("source archive byte-size/SHA256 mismatch")
 with tarfile.open(archive,"r:gz") as tar:
  members=[]
  for m in tar.getmembers():
   if not m.isfile():continue
   p=Path(m.name)
   if p.is_absolute() or ".." in p.parts:raise ValueError("unsafe archive path "+m.name)
   if len(p.parts)>=3 and p.parts[0]=="raw" and p.parts[1].upper()=="M1" and p.suffix.lower()==".csv":members.append(m)
  if len(members)!=188:raise ValueError("expected 188 M1 files, found "+str(len(members)))
  db=sqlite3.connect(str(out/"_mn1_timestamps.sqlite"))
  db.execute("PRAGMA journal_mode=OFF");db.execute("PRAGMA synchronous=OFF");db.execute("DROP TABLE IF EXISTS ts");db.execute("CREATE TABLE ts(t TEXT PRIMARY KEY,fp TEXT,src TEXT)")
  agg={};total=0;unique_total=0;identical_duplicates=0;nonmono=0;inventory=[]
  for m in sorted(members,key=lambda z:z.name):
   f=tar.extractfile(m);s=io.TextIOWrapper(f,encoding="utf-8-sig",newline="")
   sample=s.read(8192);s.seek(0)
   try:d=csv.Sniffer().sniff(sample,delimiters=",;\t")
   except csv.Error:d=csv.excel
   rd=csv.DictReader(s,dialect=d)
   if not rd.fieldnames:raise ValueError("missing header "+m.name)
   tc,cc=columns(rd.fieldnames);n=0;first=last=prev=None
   for row in rd:
    if not row or not any((v or "").strip() for v in row.values()):continue
    n+=1;total+=1;t=timestamp(row.get(tc))
    if prev is not None and t<=prev:nonmono+=1
    prev=t;first=first or t;last=t
    o=number(row.get(cc["open"]));h=number(row.get(cc["high"]));l=number(row.get(cc["low"]));c=number(row.get(cc["close"]))
    if min(o,h,l,c)<=0 or h<max(o,l,c) or l>min(o,h,c):raise ValueError("invalid OHLC "+m.name+" row "+str(n))
    tv=number(row.get(cc["tick_volume"]),False) if cc["tick_volume"] else None
    rv=number(row.get(cc["real_volume"]),False) if cc["real_volume"] else None
    sp=number(row.get(cc["spread"]),False) if cc["spread"] else None
    fp=json.dumps([format(x,"f") if x is not None else None for x in (o,h,l,c,tv,rv,sp)])
    try:db.execute("INSERT INTO ts VALUES (?,?,?)",(t.isoformat(),fp,m.name))
    except sqlite3.IntegrityError:
     old=db.execute("SELECT fp,src FROM ts WHERE t=?",(t.isoformat(),)).fetchone()
     if old[0]!=fp:raise ValueError("CONFLICTING duplicate M1 timestamp "+t.isoformat()+" in "+old[1]+" and "+m.name)
     identical_duplicates+=1
     continue
    unique_total+=1
    k=(t.year,t.month);a=agg.get(k)
    if a is None:
     a={"start":t,"end":t,"open":o,"high":h,"low":l,"close":c,"rows":0,"tv":Decimal(0),"rv":Decimal(0),"has_tv":False,"has_rv":False,"spread_last":None,"spread_max":None}
     agg[k]=a
    if t<a["start"]:a["start"]=t;a["open"]=o
    if t>a["end"]:a["end"]=t;a["close"]=c
    a["high"]=max(a["high"],h);a["low"]=min(a["low"],l);a["rows"]+=1
    if tv is not None:a["tv"]+=tv;a["has_tv"]=True
    if rv is not None:a["rv"]+=rv;a["has_rv"]=True
    if sp is not None:
     if t==a["end"]:a["spread_last"]=sp
     a["spread_max"]=sp if a["spread_max"] is None else max(a["spread_max"],sp)
   inventory.append({"path":m.name,"rows":n,"first":first.isoformat() if first else None,"last":last.isoformat() if last else None})
  db.commit();db.close()
 if nonmono:raise ValueError("non-monotonic timestamps in source files: "+str(nonmono))
 if not agg or not total:raise ValueError("no M1 observations")
 dest=out/OUTPUT
 fields=["time","open","high","low","close","tick_volume","real_volume","spread_last","spread_max","source_m1_rows","source_first_timestamp","source_last_timestamp"]
 fmt=lambda x:format(x,"f") if x is not None else ""
 with dest.open("w",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for (y,mo),a in sorted(agg.items()):
   w.writerow({"time":dt.datetime(y,mo,1).strftime("%Y-%m-%d 00:00:00"),"open":fmt(a["open"]),"high":fmt(a["high"]),"low":fmt(a["low"]),"close":fmt(a["close"]),"tick_volume":fmt(a["tv"]) if a["has_tv"] else "","real_volume":fmt(a["rv"]) if a["has_rv"] else "","spread_last":fmt(a["spread_last"]),"spread_max":fmt(a["spread_max"]),"source_m1_rows":a["rows"],"source_first_timestamp":a["start"].isoformat(),"source_last_timestamp":a["end"].isoformat()})
 report={"status":"DERIVED_MN1_CREATED_QA_LIMITED","symbol":"XAUUSD_l","timeframe":"MN1","provenance":"DERIVED_FROM_LITEFINANCE_MT5_M1_NOT_BROKER_NATIVE","source_archive_sha256":SOURCE_SHA,"source_archive_bytes":SOURCE_BYTES,"source_m1_files":len(members),"source_m1_rows":total,"unique_m1_rows":unique_total,"duplicate_timestamps":identical_duplicates,"mn1_rows":len(agg),"first_month":"%04d-%02d"%min(agg),"last_month":"%04d-%02d"%max(agg),"non_monotonic_rows":nonmono,"missing_m1_bars_filled":False,"timezone":"Inherited from source export; not independently verified; no conversion applied","aggregation":"Open=first observed M1 open; High=max M1 high; Low=min M1 low; Close=last observed M1 close; tick/real volume summed only if source fields exist","spread":"last/max observed M1 spread, not claimed broker-native MN1 spread","limitations":["M1 session/calendar completeness and unexplained gaps not certified here","No absent M1 bars or absent months fabricated","Derived MN1, not broker-native MN1"],"output_file":dest.name,"output_bytes":dest.stat().st_size,"output_sha256":sha(dest),"source_file_inventory":inventory}
 rp=out/"MN1_DERIVATION_REPORT.json";rp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 bundle=out/"LITEFINANCE_XAUUSD_L_MN1_DERIVED_BUNDLE.tar.gz"
 with tarfile.open(bundle,"w:gz",compresslevel=6) as tar:
  tar.add(dest,arcname="derived/MN1/"+dest.name);tar.add(rp,arcname="reports/MN1_DERIVATION_REPORT.json")
 print(json.dumps({"report":report,"bundle_bytes":bundle.stat().st_size,"bundle_sha256":sha(bundle)},indent=2,ensure_ascii=False))
def selftest():
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/"test.tar.gz";b=b"Time,Open,High,Low,Close,Tick volume\n2026.01.01 00:00:00,10,12,9,11,2\n2026.01.01 00:01:00,11,13,10,12,4\n"
  with tarfile.open(p,"w:gz") as t:
   i=tarfile.TarInfo("raw/M1/test.csv");i.size=len(b);t.addfile(i,io.BytesIO(b))
  with tarfile.open(p,"r:gz") as t:
   f=io.TextIOWrapper(t.extractfile("raw/M1/test.csv"),encoding="utf-8");r=csv.DictReader(f);tc,cc=columns(r.fieldnames);rows=list(r)
   assert timestamp(rows[0][tc]).month==1 and number(rows[1][cc["high"]])==Decimal("13")\n  assert timestamp("1304215200").year==2011
 print("SELF_TEST_PASS")
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--archive");p.add_argument("--out",default="mn1_output");a=p.parse_args()
 if a.self_test:selftest()
 elif a.archive:build(a.archive,a.out)
 else:p.error("provide --self-test or --archive")

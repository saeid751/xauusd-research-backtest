#!/usr/bin/env python3
"""GitHub-hosted audit of the immutable LiteFinance XAUUSD_l release archive."""
from pathlib import Path
import hashlib, json, tarfile, urllib.request, csv, io, os
URL="https://github.com/saeid751/xauusd-research-backtest/releases/download/litefinance-xauusd-l-20261228/LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz"
EXPECTED="adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"
ROOT=Path("work"); ROOT.mkdir(exist_ok=True)
archive=ROOT/"litefinance.tar.gz"
urllib.request.urlretrieve(URL, archive)
h=hashlib.sha256(archive.read_bytes()).hexdigest()
if h != EXPECTED: raise SystemExit(f"ARCHIVE_SHA256_MISMATCH expected={EXPECTED} actual={h}")
extract=ROOT/"extract"; extract.mkdir(exist_ok=True)
with tarfile.open(archive,"r:gz") as tf:
    for m in tf.getmembers():
        p=Path(m.name)
        if p.is_absolute() or ".." in p.parts: raise SystemExit(f"UNSAFE_ARCHIVE_PATH {m.name}")
    tf.extractall(extract)
files=[]
for p in sorted(extract.rglob("*")):
    if p.is_file():
        row={"path":str(p.relative_to(extract)),"bytes":p.stat().st_size,"suffix":p.suffix.lower()}
        if p.suffix.lower() in (".csv",".txt"):
            try:
                raw=p.open("rb").read(4096)
                text=raw.decode("utf-8-sig",errors="replace")
                lines=[x for x in text.splitlines() if x.strip()]
                delim=";" if lines and lines[0].count(";")>lines[0].count(",") else ","
                row["delimiter"]=delim
                row["header"]=next(csv.reader([lines[0]],delimiter=delim)) if lines else []
                row["sample"]=next(csv.reader([lines[1]],delimiter=delim)) if len(lines)>1 else []
            except Exception as e: row["read_error"]=str(e)
        files.append(row)
out={"symbol":"XAUUSD_l","source_url":URL,"archive_sha256":h,"archive_bytes":archive.stat().st_size,"file_count":len(files),"files":files}
(ROOT/"inventory.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
lines=["# LiteFinance XAUUSD_l archive inventory","",f"- SHA-256: `{h}`",f"- Archive bytes: {archive.stat().st_size}",f"- Files: {len(files)}",""]
for f in files:
    lines += [f"## {f['path']}",f"- bytes: {f['bytes']}"]
    if "header" in f: lines += [f"- delimiter: {f.get('delimiter')}",f"- header: `{f['header']}`",f"- sample: `{f.get('sample')}`"]
(ROOT/"INVENTORY.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(f"PASS archive SHA256; files={len(files)}; bytes={archive.stat().st_size}")
for f in files:
    print(f"{f['path']} | {f['bytes']} | {f.get('header','')}")

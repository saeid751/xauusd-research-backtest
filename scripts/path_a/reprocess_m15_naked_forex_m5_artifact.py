#!/usr/bin/env python3
"""Namespace M5 Naked Forex family IDs in a frozen result artifact; no strategy rerun."""
import json
from pathlib import Path
import pandas as pd

def registered(name):
 return "naked_m5_"+str(name).removeprefix("naked_")

def run(root:Path):
 for name in ("trades.csv","metrics.csv","equity_curve.csv"):
  p=root/name
  if p.exists():
   d=pd.read_csv(p)
   if "family" in d.columns:
    d["family"]=d["family"].map(registered)
    d.to_csv(p,index=False)
 p=root/"audit.json";a=json.loads(p.read_text())
 a["families"]=[registered(x) for x in a.get("families",[])]
 sa=a.get("signal_audit",{})
 if "signals_by_family" in sa:
  sa["signals_by_family"]={registered(k):v for k,v in sa["signals_by_family"].items()}
 a["method_id"]="M15_NAKED_FOREX"
 a["experiment_id"]="PA-M15-EXP0003"
 a["family_id_namespace"]="naked_m5_*; distinct from the M15 H1 experiment family IDs"
 p.write_text(json.dumps(a,indent=2),encoding="utf-8")
 (root/"FAMILY_NAMESPACE_NOTE.md").write_text(
  "# M15 M5 family namespace correction\n\n"
  "The M5 strategy rules and trade rows are unchanged. Only the family identifiers are prefixed with naked_m5_ so the global multiple-testing engine treats M5 variants as distinct hypotheses from the similarly named H1 variants.\n",
  encoding="utf-8")
 print("FAMILY_NAMESPACE_REPROCESS_PASS")
if __name__=="__main__":
 import argparse
 ap=argparse.ArgumentParser();ap.add_argument("--root",type=Path,required=True);a=ap.parse_args();run(a.root)

#!/usr/bin/env python3
"""Revalidate exported H1-signal trades using actual one-hour signal close."""
import argparse,json
from pathlib import Path
import pandas as pd
from scripts.path_a.run_m14_m16_price_action import validate_h1_trades

def run(path:Path):
 d=pd.read_csv(path)
 if not d.empty:
  d["atr_h1"]=d["atr_m5"]
  d["signal_close_time_utc"]=(pd.to_datetime(d.signal_time_utc,utc=True)+pd.Timedelta(hours=1)).astype(str)
 qa=validate_h1_trades(d)
 d.to_csv(path,index=False)
 out=path.parent/"H1_TRADE_QA.json"
 out.write_text(json.dumps(qa,indent=2),encoding="utf-8")
 if qa["violations"]:raise RuntimeError("H1_TRADE_QA_FAILED:"+",".join(qa["violations"]))
 print(json.dumps(qa,indent=2))
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--trades",type=Path,required=True);a=ap.parse_args();run(a.trades)

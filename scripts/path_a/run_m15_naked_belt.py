#!/usr/bin/env python3
"""M15 Naked Forex Belt gap-reversal setup, separately tested on H1/M1."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np,pandas as pd
from scripts.path_a.run_m10_tick_volume_pa import load_source_with_tick_volume
from scripts.path_a.run_m14_m16_price_action import resample_exact
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,confirmed_pivots,simulate_candidate,summarize
from scripts.path_a.run_price_action_portfolio_screen import validate_trades
FAMILY="naked_belt"
TRADE_COLUMNS=["split","family","tag","target_r","direction","signal_time_utc","entry_time_utc","exit_time_utc","entry","stop","target","exit","risk_price","atr_m5","pnl_r","pnl_cash","exit_reason","new_york_day","h1_regime","m15_structure"]
def build_signals(h1):
 d=h1.copy();o,h,l,c=(d[k].to_numpy(float) for k in ("open","high","low","close"))
 atr=atr_series(d).to_numpy(float);_,_,last_hi,last_lo=confirmed_pivots(d)
 signals=[]
 for i in range(30,len(d)-1):
  a=float(atr[i]) if np.isfinite(atr[i]) else np.nan
  if not np.isfinite(a) or a<=0:continue
  rng=max(h[i]-l[i],1e-12);pos=(c[i]-l[i])/rng;gap=o[i]-c[i-1]
  # Belt: a material opening gap followed by a strong candle closing back
  # against the gap at an already confirmed support/resistance zone.
  if gap<=-0.5*a and c[i]>o[i] and pos>=0.70 and np.isfinite(last_lo[i]) and abs(l[i]-last_lo[i])<=0.25*a:
   stop=float(l[i])
   if 0.5*a<=o[i]-stop<=2.0*a:
    signals.append({"family":FAMILY,"tag":FAMILY,"direction":1,"signal_time":d.index[i],
      "signal_close_time":d.index[i]+pd.Timedelta(hours=1),"atr":a,"structural_stop":stop,"h1_regime":9,"m15_structure":0})
  if gap>=0.5*a and c[i]<o[i] and pos<=0.30 and np.isfinite(last_hi[i]) and abs(h[i]-last_hi[i])<=0.25*a:
   stop=float(h[i])
   if 0.5*a<=stop-o[i]<=2.0*a:
    signals.append({"family":FAMILY,"tag":FAMILY,"direction":-1,"signal_time":d.index[i],
      "signal_close_time":d.index[i]+pd.Timedelta(hours=1),"atr":a,"structural_stop":stop,"h1_regime":9,"m15_structure":0})
 return sorted(signals,key=lambda x:(x["signal_close_time"],x["direction"]))

def run(source,out):
 out.mkdir(parents=True,exist_ok=True)
 m1,source_audit=load_source_with_tick_volume(source);h1=resample_exact(m1,60);signals=build_signals(h1)
 trades=[];equity=[];metrics=[]
 for target in TARGETS_R:
  for split in SPLITS:
   t,e=simulate_candidate(m1,signals,FAMILY,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,FAMILY,target))
 td=pd.DataFrame(trades,columns=TRADE_COLUMNS);md=pd.DataFrame(metrics);qa=validate_trades(td) if not td.empty else {"trades":0,"violations":[]}
 if qa["violations"]:raise RuntimeError("TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);md.to_csv(out/"metrics.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_M15_BELT","family":FAMILY,"signals":len(signals),"source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5","source_audit":{k:v for k,v in source_audit.items() if k!="files"},"signal_timeframe":"H1","execution_timeframe":"M1","trade_qa":qa,"targets_R":list(TARGETS_R),"splits":SPLITS,"risk_per_trade":0.005,"lockbox_2025_plus_used":False,"limitations":["Mechanical H1 proxy of the Belt gap-reversal concept; gap threshold 0.5 ATR and zone tolerance 0.25 ATR are frozen operational definitions.","BID-only zero-spread execution proxy; no Ask verification, calibrated costs or scheduled-news exclusion.","Spot gold trades nearly continuously during the week; gap opportunities may be sparse. No profitability claim."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# M15 Naked Forex Belt setup\n\nIndependent H1 gap-reversal proxy; M1 BID-only execution. See audit.json for limitations.\n",encoding="utf-8")
 print(json.dumps({"status":audit["status"],"signals":len(signals),"trade_qa":qa},indent=2));return audit
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",required=True,type=Path);ap.add_argument("--out",required=True,type=Path);a=ap.parse_args();run(a.source,a.out)

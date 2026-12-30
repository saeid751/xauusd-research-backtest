#!/usr/bin/env python3
"""M19 classical supply/demand base-departure-first-retest price-action experiment."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_m10_tick_volume_pa import load_source_with_tick_volume
from scripts.path_a.run_m14_m16_price_action import resample_exact,validate_h1_trades
from scripts.path_a.run_brooks_price_action_study import SPLITS,TARGETS_R,atr_series,simulate_candidate,summarize

FAMILIES=("sd_demand_first_retest","sd_supply_first_retest")

def build_signals(h1):
 atr=atr_series(h1);signals=[];audit={"base_candidates":0,"zones_created":0,"zones_expired":0,"zones_invalidated":0,"first_retests":0,"signals_by_family":{f:0 for f in FAMILIES}}
 i=3;n=len(h1)
 while i<n-24:
  a=float(atr.iloc[i]) if np.isfinite(atr.iloc[i]) else np.nan
  if not np.isfinite(a) or a<=0:i+=1;continue
  chosen=None
  for length in (3,2,1):
   if i-length<0:continue
   base=h1.iloc[i-length:i]
   b_hi=float(base.high.max());b_lo=float(base.low.min())
   ranges=(base.high-base.low).to_numpy(float)
   if float(np.mean(ranges))<=0.8*a and (b_hi-b_lo)<=1.5*a:
    chosen=(length,base,b_hi,b_lo);break
  if chosen is None:i+=1;continue
  audit["base_candidates"]+=1
  length,base,b_hi,b_lo=chosen
  departure=None;direction=0
  for d in range(i,min(i+4,n)):
   da=float(atr.iloc[d]) if np.isfinite(atr.iloc[d]) else np.nan
   if not np.isfinite(da) or da<=0:continue
   rng=float(h1.high.iloc[d]-h1.low.iloc[d])
   if rng<1.5*da:continue
   close_pos=(float(h1.close.iloc[d])-float(h1.low.iloc[d]))/max(rng,1e-12)
   if close_pos>=0.8 and float(h1.close.iloc[d])>b_hi:
    departure=d;direction=1;break
   if close_pos<=0.2 and float(h1.close.iloc[d])<b_lo:
    departure=d;direction=-1;break
  if departure is None:i+=1;continue
  if direction==1:
   family=FAMILIES[0];zone_low=b_lo;zone_high=float(np.maximum(base.open,base.close).max());stop_buffer=0.1
  else:
   family=FAMILIES[1];zone_low=float(np.minimum(base.open,base.close).min());zone_high=b_hi;stop_buffer=0.1
  audit["zones_created"]+=1;found=False;invalid=False
  for k in range(departure+1,min(departure+21,n)):
   ka=float(atr.iloc[k]) if np.isfinite(atr.iloc[k]) else np.nan
   if not np.isfinite(ka) or ka<=0:continue
   if direction==1 and float(h1.low.iloc[k])<=zone_high:
    found=True
    if float(h1.low.iloc[k])>zone_low and float(h1.close.iloc[k])>zone_high:
     signals.append({"family":family,"tag":family,"direction":1,"signal_time":h1.index[k],
      "signal_close_time":h1.index[k]+pd.Timedelta(hours=1),"atr":ka,
      "structural_stop":zone_low-stop_buffer*ka,"h1_regime":9,"m15_structure":0,
      "zone_low":zone_low,"zone_high":zone_high,"base_length":length,"departure_time":h1.index[departure]})
     audit["first_retests"]+=1;audit["signals_by_family"][family]+=1
    else:invalid=True
    break
   if direction==-1 and float(h1.high.iloc[k])>=zone_low:
    found=True
    if float(h1.high.iloc[k])<zone_high and float(h1.close.iloc[k])<zone_low:
     signals.append({"family":family,"tag":family,"direction":-1,"signal_time":h1.index[k],
      "signal_close_time":h1.index[k]+pd.Timedelta(hours=1),"atr":ka,
      "structural_stop":zone_high+stop_buffer*ka,"h1_regime":9,"m15_structure":0,
      "zone_low":zone_low,"zone_high":zone_high,"base_length":length,"departure_time":h1.index[departure]})
     audit["first_retests"]+=1;audit["signals_by_family"][family]+=1
    else:invalid=True
    break
  if not found:audit["zones_expired"]+=1
  if invalid:audit["zones_invalidated"]+=1
  i=departure+1
 signals.sort(key=lambda s:(s["signal_close_time"],s["family"],s["direction"]))
 return signals,audit

def run(source,out):
 out.mkdir(parents=True,exist_ok=True);m1,src=load_source_with_tick_volume(source);h1=resample_exact(m1,60)
 signals,sa=build_signals(h1);trades=[];equity=[];metrics=[]
 for family in FAMILIES:
  fs=[s for s in signals if s["family"]==family]
  for target in TARGETS_R:
   for split in SPLITS:
    t,e=simulate_candidate(m1,fs,family,target,split);trades.extend(t);equity.extend(e);metrics.append(summarize(t,split,family,target))
 td=pd.DataFrame(trades);md=pd.DataFrame(metrics)
 if not td.empty:
  td["atr_h1"]=td["atr_m5"]
  td["signal_close_time_utc"]=(pd.to_datetime(td["signal_time_utc"],utc=True)+pd.Timedelta(hours=1)).astype(str)
 qa=validate_h1_trades(td)
 if qa["violations"]:raise RuntimeError("M19_H1_TRADE_QA_FAILED:"+",".join(qa["violations"]))
 td.to_csv(out/"trades.csv",index=False);pd.DataFrame(equity).to_csv(out/"equity_curve.csv",index=False);md.to_csv(out/"metrics.csv",index=False)
 audit={"status":"COMPLETED_PROVISIONAL_M19_SUPPLY_DEMAND","method":"Classical supply/demand base-departure-first-retest","source_archive_sha256":"adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5",
  "source_audit":{k:v for k,v in src.items() if k!="files"},"signal_audit":{"h1_bars":len(h1),**sa},"trade_qa":qa,
  "signal_timeframe":"H1","execution_timeframe":"M1","families":list(FAMILIES),"targets_R":list(TARGETS_R),"splits":SPLITS,
  "risk_per_trade":0.005,"lockbox_2025_plus_used":False,
  "limitations":["Supply/demand zones are deterministic base/departure/fresh-first-retest proxies, not discretionary Sam Seiden replication.",
   "Entry occurs at the next M1 open after the completed H1 first-retest rejection, not a resting limit at the proximal zone edge.",
   "BID-only zero-spread execution proxy; no Ask verification, commission, slippage, latency or scheduled-news exclusions.",
   "Method-level diagnostics are separate; global family-wise correction and lockbox validation are still required."]}
 (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
 (out/"README.md").write_text("# M19 classical supply/demand first-retest PA experiment\n\nTwo independent demand/supply families; H1 completed-bar rejection and M1 execution. See audit.json for boundaries.\n",encoding="utf-8")
 return audit

def self_test():
 idx=pd.date_range("2024-01-01",periods=60,freq="h",tz="UTC")
 base=np.full(60,100.0);o=base.copy();h=base+0.5;l=base-0.5;c=base+0.1
 # Three-bar demand base, followed by strong departure and a fresh first rejection.
 for j in (20,21,22):o[j]=100.0;c[j]=100.05;h[j]=100.2;l[j]=99.8
 o[23]=100.0;h[23]=103.0;l[23]=99.9;c[23]=102.8
 for j in (24,25):o[j]=102.0;h[j]=102.5;l[j]=101.5;c[j]=102.2
 o[26]=100.2;h[26]=100.6;l[26]=99.9;c[26]=100.3
 d=pd.DataFrame({"open":o,"high":h,"low":l,"close":c},index=idx)
 s,a=build_signals(d)
 assert any(x["family"]==FAMILIES[0] and x["signal_time"]==idx[26] for x in s),a
 print("SELF_TEST_PASS",len(s),a)
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--source",type=Path);ap.add_argument("--out",type=Path);ap.add_argument("--self-test",action="store_true");a=ap.parse_args()
 if a.self_test:self_test()
 else:
  if not a.source or not a.out:ap.error("--source and --out required")
  r=run(a.source,a.out);print(json.dumps({"status":r["status"],"signals":r["signal_audit"]["first_retests"],"trades":r["trade_qa"]["trades"],"violations":r["trade_qa"]["violations"]},indent=2))

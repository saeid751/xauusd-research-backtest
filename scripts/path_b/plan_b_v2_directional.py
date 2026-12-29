#!/usr/bin/env python3
"""Directional robustness stage for Plan B v2; direction is selected on DEV only."""
from __future__ import annotations
import argparse, importlib.util, json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
SPEC=importlib.util.spec_from_file_location("plan_b_v2_base",ROOT/"scripts/path_b/plan_b_v2_discovery.py")
base=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(base)
DIRECTIONS=("LONG","SHORT")

def candidate_specs():
    rows=[]
    for family in base.FAMILIES:
        for lb in base.FAMILY_LOOKBACKS[family]:
            for regime in base.REGIMES:
                for direction in DIRECTIONS:
                    for tp in base.TP_RS:
                        cid=f"{family}|LB{lb}|{regime}|{direction}|TP{tp:g}R"
                        rows.append({"candidate_id":cid,"family":family,"lookback":lb,
                            "regime_filter":regime,"direction":direction,"tp_r":tp})
    return rows

def direction_subset(events,direction):
    if direction not in DIRECTIONS: raise ValueError(f"Invalid direction: {direction}")
    return events.loc[events.direction.eq(direction)].copy()

def run(m1_root,out):
    m1,source_manifest=base.load_m1(Path(m1_root))
    m1["atr14"]=base.atr_series(m1,14)
    m5=base.resample_ohlc(m1,"5min",5); m30=base.resample_ohlc(m1,"30min",30)
    events=base.make_events(m5,m30)
    if events.empty: raise RuntimeError("NO_SETUP_EVENTS_GENERATED")
    events["split"]=np.where(events.known_at<=base.DEV_END,"DEV",
        np.where((events.known_at>=base.VAL_START)&(events.known_at<=base.VAL_END),"VAL","EXCLUDED"))
    dev=events[events.split=="DEV"]; val=events[events.split=="VAL"]
    specs=candidate_specs(); metrics_rows=[]
    for spec in specs:
        sd=dev[(dev.family==spec["family"])&(dev.lookback==spec["lookback"])&
               (dev.regime_filter==spec["regime_filter"])&
               (dev.direction==spec["direction"])]
        trades=base.simulate(sd,m1,spec["tp_r"]); met=base.metrics(trades)
        yearly={}
        for year in range(2019,2023):
            y=sd[pd.to_datetime(sd.known_at,utc=True).dt.year==year]
            yearly[str(year)]=base.metrics(base.simulate(y,m1,spec["tp_r"]))
        positive_years=sum(1 for v in yearly.values() if v["trades"]>=5 and
            v["expectancy_R"] is not None and v["expectancy_R"]>0)
        metrics_rows.append({**spec,**met,"dev_positive_years_2019_2022":positive_years,
                             "dev_yearly":json.dumps(yearly,sort_keys=True)})
    cand=pd.DataFrame(metrics_rows)
    eligible=cand[(cand.trades>=30)&(cand.expectancy_R>0)&
        (cand.profit_factor.fillna(0)>1.0)&cand.bootstrap_lcb_95_R.notna()&
        (cand.dev_positive_years_2019_2022>=2)].copy()
    eligible=eligible.sort_values(["bootstrap_lcb_95_R","expectancy_R","profit_factor"],ascending=False)
    frozen=eligible.head(10).candidate_id.tolist()
    val_rows=[]; val_cost=[]; val_year=[]; dev_trades=[]; val_trades=[]
    for cid in frozen:
        spec=cand[cand.candidate_id==cid].iloc[0]
        sd=dev[(dev.family==spec.family)&(dev.lookback==spec.lookback)&
               (dev.regime_filter==spec.regime_filter)&(dev.direction==spec.direction)]
        sv=val[(val.family==spec.family)&(val.lookback==spec.lookback)&
               (val.regime_filter==spec.regime_filter)&(val.direction==spec.direction)]
        dt=base.simulate(sd,m1,float(spec.tp_r)); vt=base.simulate(sv,m1,float(spec.tp_r))
        dev_trades.extend({"candidate_id":cid,**x} for x in dt)
        val_trades.extend({"candidate_id":cid,**x} for x in vt)
        val_rows.append({"candidate_id":cid,**base.metrics(vt)})
        for year in (2023,2024):
            yr=[x for x in vt if pd.Timestamp(x["entry_time"]).year==year]
            val_year.append({"candidate_id":cid,"year":year,**base.metrics(yr)})
        for cost in (0.02,0.05,0.10):
            adj=[{**x,"R":float(x["R"])-cost} for x in vt]
            val_cost.append({"candidate_id":cid,"hypothetical_cost_R_per_trade":cost,**base.metrics(adj)})
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    cand.to_csv(out/"directional_dev_candidate_metrics.csv",index=False)
    pd.DataFrame(val_rows).to_csv(out/"directional_frozen_val_metrics.csv",index=False)
    pd.DataFrame(val_cost).to_csv(out/"directional_val_cost_stress.csv",index=False)
    pd.DataFrame(val_year).to_csv(out/"directional_val_yearly_metrics.csv",index=False)
    pd.DataFrame(dev_trades).to_csv(out/"directional_frozen_dev_trades.csv",index=False)
    pd.DataFrame(val_trades).to_csv(out/"directional_frozen_val_trades.csv",index=False)
    audit={"status":"COMPLETED","symbol":"LiteFinance XAUUSD_l","source_months":len(source_manifest),
      "source_manifest":source_manifest,"M1_rows":len(m1),"first_utc":m1.timestamp.min().isoformat(),
      "last_utc":m1.timestamp.max().isoformat(),"M5_rows":len(m5),"M30_rows":len(m30),
      "events":len(events),"split_event_counts":events.split.value_counts().to_dict(),
      "candidate_universe":len(cand),"unique_candidate_ids":int(cand.candidate_id.nunique()),
      "duplicate_candidate_ids":int(len(cand)-cand.candidate_id.nunique()),
      "frozen_dev_selected":frozen,"DEV":"2016-01-01 through 2022-12-31",
      "VAL":"2023-01-01 through 2024-12-31","LOCKBOX":"2025-01 onward excluded and not loaded",
      "directional_variants":list(DIRECTIONS),
      "selection_policy":"DEV only: >=30 trades, positive expectancy, PF>1, block-bootstrap 95% LCB available, >=2 of 4 DEV validation years positive; top 10 frozen before VAL",
      "execution_inherited_from":"scripts/path_b/plan_b_v2_discovery.py",
      "not_applied":["NFP/CPI/FOMC blackout: verified historical event calendar unavailable",
        "ASK quote, spread, slippage, commissions, swap and tick-level fills",
        "cash-equity sizing and broker-specific contract/volume rounding"],
      "limitations":["Direction-specific candidate variants are selected on DEV; VAL is evaluated only after freezing.",
        "No DSR, PBO, WFE, Romano-Wolf or family-wise correction is performed in this stage.",
        "The source is single-quote OHLC; this is exploratory research, not broker-execution proof."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2,default=str),encoding="utf-8")
    (out/"README.md").write_text("# Plan B v2 directional robustness\n\nLONG and SHORT variants are separate hypotheses. Selection is DEV-only; frozen variants are evaluated once on VAL. 2025+ lockbox excluded. Single-quote OHLC exploratory research, not a validated strategy.\n",encoding="utf-8")
    files=sorted(p for p in out.iterdir() if p.is_file() and p.name!="output_manifest.json")
    (out/"output_manifest.json").write_text(json.dumps({"status":"PASS","files":[
        {"path":p.name,"bytes":p.stat().st_size,"sha256":base.sha256_file(p)} for p in files]},indent=2),encoding="utf-8")
    print(json.dumps({"status":"COMPLETED","candidate_universe":len(cand),
        "dev_eligible":len(eligible),"frozen_dev_selected":frozen,"val_results":val_rows},indent=2,default=str))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-root",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); run(a.m1_root,a.out)

if __name__=="__main__": main()

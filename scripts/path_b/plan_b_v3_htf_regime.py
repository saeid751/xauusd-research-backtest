#!/usr/bin/env python3
"""Plan B v3: causal M30/H1/H4 context for M5 setups; DEV-only gates."""
from __future__ import annotations
import argparse, importlib.util, json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module
base=load_module("plan_b_v2_base",Path("scripts/path_b/plan_b_v2_discovery.py"))
stat=load_module("plan_b_v2_stat",Path("scripts/path_b/plan_b_v2_statistical_audit.py"))

FAMILIES=("SWEEP_RECLAIM","BREAKOUT_RETEST","COMPRESSION_EXPANSION","TREND_PULLBACK")
CONTEXTS=("ANY","M30_ALIGN","H1_ALIGN","H4_ALIGN","H1_H4_ALIGN","M30_H1_ALIGN")
DIRECTIONS=("LONG","SHORT")
TP_RS=(1.0,2.0,3.0)

def candidate_specs():
    rows=[]
    for family in FAMILIES:
        for lb in base.FAMILY_LOOKBACKS[family]:
            for context in CONTEXTS:
                for direction in DIRECTIONS:
                    for tp in TP_RS:
                        cid=f"{family}|LB{lb}|{context}|{direction}|TP{tp:g}R"
                        rows.append({"candidate_id":cid,"family":family,"lookback":lb,
                            "context_filter":context,"direction":direction,"tp_r":tp})
    return rows

def build_tf_regime(df,minutes):
    x=df.copy()
    x["ema20"]=x.close.ewm(span=20,adjust=False,min_periods=20).mean()
    x["ema50"]=x.close.ewm(span=50,adjust=False,min_periods=50).mean()
    x["atr"]=base.atr_series(x,14)
    x["spread_atr"]=(x.ema20-x.ema50).abs()/x.atr.replace(0,np.nan)
    ready=x[["ema20","ema50","atr","spread_atr"]].notna().all(axis=1)&(x.atr>0)
    td=np.where((x.ema20>x.ema50)&(x.ema20>x.ema20.shift(3)),1,
       np.where((x.ema20<x.ema50)&(x.ema20<x.ema20.shift(3)),-1,0))
    x["trend_dir"]=pd.Series(td,index=x.index).where(ready,np.nan)
    x["regime"]=pd.Series(np.where(x.spread_atr>=0.25,"TREND","RANGE"),index=x.index).where(ready,None)
    x["known_at"]=x.timestamp+pd.Timedelta(minutes=minutes)
    return x[["known_at","trend_dir","regime"]]

def attach_context(events,m30,h1,h4):
    x=events.drop(columns=["m30_regime","m30_trend_dir"],errors="ignore").sort_values("known_at")
    for prefix,df,mins in (("m30",m30,30),("h1",h1,60),("h4",h4,240)):
        r=build_tf_regime(df,mins).rename(columns={
            "known_at":f"{prefix}_known_at","trend_dir":f"{prefix}_trend_dir","regime":f"{prefix}_regime"})
        x=pd.merge_asof(x.sort_values("known_at"),r.sort_values(f"{prefix}_known_at"),
            left_on="known_at",right_on=f"{prefix}_known_at",direction="backward",
            tolerance=pd.Timedelta(minutes=mins),allow_exact_matches=True)
        x[f"{prefix}_age_minutes"]=(x.known_at-x[f"{prefix}_known_at"]).dt.total_seconds()/60
    return x

def context_subset(events,context):
    if context=="ANY":
        mask=events.m30_regime.notna()
    elif context=="M30_ALIGN":
        mask=(events.m30_regime=="TREND")&(events.m30_trend_dir==events.direction_sign)
    elif context=="H1_ALIGN":
        mask=(events.h1_regime=="TREND")&(events.h1_trend_dir==events.direction_sign)
    elif context=="H4_ALIGN":
        mask=(events.h4_regime=="TREND")&(events.h4_trend_dir==events.direction_sign)
    elif context=="H1_H4_ALIGN":
        mask=(events.h1_regime=="TREND")&(events.h1_trend_dir==events.direction_sign)&(events.h4_regime=="TREND")&(events.h4_trend_dir==events.direction_sign)
    elif context=="M30_H1_ALIGN":
        mask=(events.m30_regime=="TREND")&(events.m30_trend_dir==events.direction_sign)&(events.h1_regime=="TREND")&(events.h1_trend_dir==events.direction_sign)
    else: raise ValueError(f"Unknown context: {context}")
    return events.loc[mask].copy()

def run(m1_root,out):
    m1,manifest=stat.load_dev_m1(Path(m1_root))
    m1["atr14"]=base.atr_series(m1,14)
    m5=base.resample_ohlc(m1,"5min",5)
    m30=base.resample_ohlc(m1,"30min",30)
    h1=base.resample_ohlc(m1,"60min",60)
    h4=base.resample_ohlc(m1,"240min",240)
    # Start from one unfiltered signal inventory; attach each causal context with a freshness bound.
    events=base.make_events(m5,m30)
    events=events[(events.regime_filter=="ANY")&(events.known_at<=base.DEV_END)].copy()
    events=attach_context(events,m30,h1,h4)
    events=events[events.m30_regime.notna()].copy()
    specs=candidate_specs(); candidates=[s["candidate_id"] for s in specs]
    all_trades=[]; metric_rows=[]
    context_events={ctx:context_subset(events,ctx) for ctx in CONTEXTS}
    for spec in specs:
        e=context_events[spec["context_filter"]]
        sub=e[(e.family==spec["family"])&(e.lookback==spec["lookback"])&
              (e.direction==spec["direction"])]
        trades=base.simulate(sub,m1,float(spec["tp_r"]))
        for t in trades: all_trades.append({"candidate_id":spec["candidate_id"],**t})
        met=base.metrics(trades)
        yearly={}
        for year in range(2016,2023):
            yr=[t for t in trades if pd.Timestamp(t["entry_time"]).year==year]
            yearly[str(year)]=base.metrics(yr)
        positive_years=sum(1 for y in range(2019,2023) if yearly[str(y)]["trades"]>=30 and
            yearly[str(y)]["expectancy_R"] is not None and yearly[str(y)]["expectancy_R"]>0)
        min_year_trades=min(yearly[str(y)]["trades"] for y in range(2019,2023))
        metric_rows.append({**spec,**met,"dev_positive_years_2019_2022":positive_years,
            "dev_min_year_trades_2019_2022":min_year_trades,"dev_yearly":json.dumps(yearly,sort_keys=True)})
    trades_df=pd.DataFrame(all_trades); cand=pd.DataFrame(metric_rows)
    year_matrix=stat.candidate_year_matrix(candidates,trades_df)
    pbo,pbo_rows=stat.compute_pbo(candidates,trades_df,min_is_trades=50,min_oos_trades=50)
    wfo=stat.expanding_wfo(candidates,year_matrix,min_train_trades=100,min_test_trades=30)
    # Strict DEV-only selection; no threshold is relaxed if no candidate qualifies.
    eligible=cand[(cand.trades>=300)&(cand.expectancy_R>0.05)&(cand.profit_factor.fillna(0)>1.1)&
        (cand.bootstrap_lcb_95_R>0)&(cand.dev_positive_years_2019_2022>=3)&
        (cand.dev_min_year_trades_2019_2022>=30)].copy()
    eligible=eligible.sort_values(["bootstrap_lcb_95_R","expectancy_R","profit_factor"],ascending=False)
    top10=eligible.head(10)
    if top10.empty:
        diagnostic=cand.sort_values(["bootstrap_lcb_95_R","expectancy_R","profit_factor"],ascending=False).head(10)
        target_row=diagnostic.iloc[0]
        selection_status="NO_CANDIDATE_PASSED_STRICT_DEV_GATES"
    else:
        diagnostic=top10; target_row=top10.iloc[0]; selection_status="DEV_CANDIDATE_FOUND_PENDING_DSR_PBO_WFE"
    target=str(target_row.candidate_id)
    target_trades=trades_df[trades_df.candidate_id==target].copy()
    active_days=pd.Series(pd.to_datetime(m1.timestamp,utc=True).dt.tz_convert(base.NY).dt.date.unique())
    daily=target_trades.groupby("ny_day").R.sum(); daily.index=daily.index.astype(str)
    daily_returns=daily.reindex(active_days.astype(str),fill_value=0.0).to_numpy(float)
    dsr=stat.deflated_sharpe(daily_returns,trials=len(candidates))
    target_wfe=stat.fixed_candidate_wfe(year_matrix,target)
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    cand.to_csv(out/"dev_htf_candidate_metrics.csv",index=False)
    trades_df.to_csv(out/"all_htf_dev_trades.csv",index=False)
    year_matrix.to_csv(out/"dev_htf_candidate_year_matrix.csv",index=False)
    pbo_rows.to_csv(out/"htf_cscv_pbo_splits.csv",index=False)
    wfo.to_csv(out/"htf_expanding_wfo_universe.csv",index=False)
    target_wfe.to_csv(out/"htf_target_candidate_wfo.csv",index=False)
    target_trades.to_csv(out/"htf_target_candidate_dev_trades.csv",index=False)
    top10.to_csv(out/"strict_dev_eligible_candidates.csv",index=False)
    audit={"status":"COMPLETED","scope":"DEV_ONLY_M30_H1_H4_CONTEXT_RESEARCH",
      "source_months":len(manifest),"source_manifest":manifest,"M1_rows":len(m1),
      "M5_rows":len(m5),"M30_rows":len(m30),"H1_rows":len(h1),"H4_rows":len(h4),
      "causal_event_inventory":len(events),"candidate_universe":len(cand),
      "unique_candidate_ids":int(cand.candidate_id.nunique()),"strict_dev_eligible":len(eligible),
      "selection_status":selection_status,"diagnostic_target":target,
      "target_DEV_metrics":{k:target_row[k] for k in ("trades","expectancy_R","profit_factor","net_R","max_drawdown_R","bootstrap_lcb_95_R","dev_positive_years_2019_2022","dev_min_year_trades_2019_2022")},
      "target_DSR":dsr,"CSCV_PBO":{"value":pbo,"blocks":stat.HALFYEARS,"splits":len(pbo_rows),
        "method":"14 half-year DEV blocks; 7/7 CSCV; >=50 trades in both IS and OOS"},
      "expanding_WFO":{"folds":wfo.to_dict(orient="records"),
        "mean_WFE_ratio":float(wfo.WFE_ratio.mean()) if len(wfo) and wfo.WFE_ratio.notna().any() else None},
      "target_fixed_WFO":target_wfe.to_dict(orient="records"),
      "contexts":list(CONTEXTS),"families":list(FAMILIES),"directions":list(DIRECTIONS),
      "lookbacks":base.LOOKBACKS,"tp_variants":list(TP_RS),
      "VAL_NOT_LOADED_OR_USED":True,"LOCKBOX_2025_PLUS_NOT_LOADED":True,
      "acceptance_gates":{"trades_min":300,"expectancy_R_min":0.05,"profit_factor_min":1.1,
        "bootstrap_LCB_min":0,"positive_years_min":3,"trades_each_2019_2022_min":30,
        "DSR_min":0.95,"PBO_max":0.25,"WFE_min":0.5},
      "limitations":["Single-quote BID OHLC; no ASK, spread, slippage, commissions, swap or tick fills.",
        "No verified NFP/CPI/FOMC blackout calendar or cash-equity volume sizing.",
        "This is a finite predeclared hypothesis grid, not exhaustive pattern discovery.",
        "No candidate is promoted unless strict DEV gates and DSR/PBO/WFE all pass."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2,default=str),encoding="utf-8")
    (out/"README.md").write_text("# Plan B v3 — causal M30/H1/H4 context, DEV-only\n\nM5 setups are filtered by causal, freshness-bounded M30/H1/H4 regime context. Only 2016–2022 DEV data is loaded. VAL and lockbox are not used. Strict DEV gates are not relaxed.\n",encoding="utf-8")
    files=sorted(p for p in out.iterdir() if p.is_file() and p.name!="output_manifest.json")
    (out/"output_manifest.json").write_text(json.dumps({"status":"PASS","files":[
        {"path":p.name,"bytes":p.stat().st_size,"sha256":base.sha256_file(p)} for p in files]},indent=2),encoding="utf-8")
    print(json.dumps({"status":"COMPLETED","candidate_universe":len(cand),
      "strict_dev_eligible":len(eligible),"selection_status":selection_status,
      "diagnostic_target":target,"DSR":dsr,"PBO":pbo,
      "WFO_mean":audit["expanding_WFO"]["mean_WFE_ratio"]},indent=2,default=str))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-root",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); run(a.m1_root,a.out)

if __name__=="__main__": main()

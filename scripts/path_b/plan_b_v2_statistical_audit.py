#!/usr/bin/env python3
"""DEV-only statistical audit: DSR, CSCV PBO and expanding walk-forward efficiency."""
from __future__ import annotations
import argparse, importlib.util, itertools, json, math
from pathlib import Path
from statistics import NormalDist
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
BASE_SPEC=importlib.util.spec_from_file_location("plan_b_v2_base",ROOT/"scripts/path_b/plan_b_v2_discovery.py")
base=importlib.util.module_from_spec(BASE_SPEC); BASE_SPEC.loader.exec_module(base)
DIR_SPEC=importlib.util.spec_from_file_location("plan_b_v2_directional",ROOT/"scripts/path_b/plan_b_v2_directional.py")
directional=importlib.util.module_from_spec(DIR_SPEC); DIR_SPEC.loader.exec_module(directional)
TARGET="TREND_PULLBACK|LB20|ANY|LONG|TP3R"
HALFYEARS=[f"{y}-H{h}" for y in range(2016,2023) for h in (1,2)]

def load_dev_m1(root: Path):
    records=[]; frames=[]
    for year in range(2016,2023):
        for month in range(1,13):
            name=f"M1_{year}_{month:02d}.csv"; p=root/name
            if not p.is_file(): raise RuntimeError(f"SOURCE_MONTH_MISSING:{name}")
            d=pd.read_csv(p,usecols=["time","open","high","low","close"])
            ts=pd.to_datetime(pd.to_numeric(d.time,errors="coerce"),unit="s",utc=True,errors="coerce")
            x=pd.DataFrame({"timestamp":ts})
            for col in ("open","high","low","close"): x[col]=pd.to_numeric(d[col],errors="coerce")
            if x.isna().any().any(): raise RuntimeError(f"INVALID_DATA:{name}")
            valid=(x.high>=x[["open","close","low"]].max(axis=1))&(x.low<=x[["open","close","high"]].min(axis=1))
            if not valid.all(): raise RuntimeError(f"INVALID_OHLC:{name}")
            if x.timestamp.duplicated().any() or not x.timestamp.is_monotonic_increasing:
                raise RuntimeError(f"DUPLICATE_OR_UNSORTED:{name}")
            records.append({"file":name,"rows":len(x),"bytes":p.stat().st_size,
                "sha256":base.sha256_file(p),"first_utc":x.timestamp.iloc[0].isoformat(),
                "last_utc":x.timestamp.iloc[-1].isoformat()})
            frames.append(x)
    m1=pd.concat(frames,ignore_index=True).sort_values("timestamp",kind="stable")
    dup=m1[m1.timestamp.duplicated(keep=False)]
    for stamp,g in dup.groupby("timestamp",sort=False):
        if len(g[["open","high","low","close"]].drop_duplicates())>1:
            raise RuntimeError(f"CONFLICTING_MONTH_BOUNDARY_DUPLICATE:{stamp}")
    m1=m1.drop_duplicates("timestamp",keep="first").reset_index(drop=True)
    if m1.timestamp.min()<base.DEV_START or m1.timestamp.max()>base.DEV_END:
        raise RuntimeError("DEV_INPUT_CONTAINS_OUT_OF_SPLIT_ROWS")
    return m1,records

def candidate_year_matrix(candidates,trades):
    x=trades.copy()
    if x.empty: return pd.DataFrame(index=candidates)
    x["year"]=pd.to_datetime(x.entry_time,utc=True).dt.year
    g=x.groupby(["candidate_id","year"]).R.agg(net_R="sum",trades="size")
    idx=pd.MultiIndex.from_product([candidates,range(2016,2023)],names=["candidate_id","year"])
    g=g.reindex(idx,fill_value=0).reset_index()
    g["expectancy_R"]=np.where(g.trades>0,g.net_R/g.trades,np.nan)
    return g

def compute_pbo(candidates,trades,min_is_trades=50,min_oos_trades=50):
    x=trades.copy()
    x["ts"]=pd.to_datetime(x.entry_time,utc=True)
    x["block"]=x.ts.dt.year.astype(str)+"-H"+np.where(x.ts.dt.month<=6,"1","2")
    agg=x.groupby(["candidate_id","block"]).R.agg(net_R="sum",trades="size")
    sums=np.zeros((len(candidates),len(HALFYEARS)),dtype=float)
    counts=np.zeros_like(sums)
    ix={c:i for i,c in enumerate(candidates)}; bx={b:i for i,b in enumerate(HALFYEARS)}
    for (cid,block),row in agg.iterrows():
        if cid in ix and block in bx:
            sums[ix[cid],bx[block]]=float(row.net_R); counts[ix[cid],bx[block]]=int(row.trades)
    rows=[]
    for is_idx in itertools.combinations(range(len(HALFYEARS)),len(HALFYEARS)//2):
        is_idx=np.asarray(is_idx,dtype=int)
        oos_idx=np.asarray([i for i in range(len(HALFYEARS)) if i not in set(is_idx)],dtype=int)
        is_sum=sums[:,is_idx].sum(axis=1); is_n=counts[:,is_idx].sum(axis=1)
        os_sum=sums[:,oos_idx].sum(axis=1); os_n=counts[:,oos_idx].sum(axis=1)
        valid=(is_n>=min_is_trades)&(os_n>=min_oos_trades)
        if not valid.any(): continue
        is_exp=is_sum[valid]/is_n[valid]; os_exp=os_sum[valid]/os_n[valid]
        valid_ids=np.asarray(candidates,dtype=object)[valid]
        winner_i=int(np.argmax(is_exp)); winner=valid_ids[winner_i]
        rank=float(pd.Series(os_exp).rank(method="average",pct=True).iloc[winner_i])
        rows.append({"IS_blocks":";".join(HALFYEARS[i] for i in is_idx),
          "OOS_blocks":";".join(HALFYEARS[i] for i in oos_idx),
          "eligible_candidates":int(valid.sum()),"IS_winner":str(winner),
          "IS_expectancy_R":float(is_exp[winner_i]),"OOS_expectancy_R":float(os_exp[winner_i]),
          "OOS_percentile":rank,"overfit":bool(rank<=0.5)})
    pbo=float(np.mean([r["overfit"] for r in rows])) if rows else None
    return pbo,pd.DataFrame(rows)

def expanding_wfo(candidates,year_matrix,min_train_trades=100,min_test_trades=30):
    g=year_matrix.set_index(["candidate_id","year"])
    rows=[]
    for test_year in range(2019,2023):
        train_years=list(range(2016,test_year))
        is_net=sum(g.loc[(c,yr),"net_R"] for c in candidates for yr in train_years)
        # Build vectorized candidate aggregates.
        train_net=np.array([sum(g.loc[(c,yr),"net_R"] for yr in train_years) for c in candidates],float)
        train_n=np.array([sum(g.loc[(c,yr),"trades"] for yr in train_years) for c in candidates],float)
        test_n=np.array([g.loc[(c,test_year),"trades"] for c in candidates],float)
        test_net=np.array([g.loc[(c,test_year),"net_R"] for c in candidates],float)
        valid=(train_n>=min_train_trades)&(test_n>=min_test_trades)
        if not valid.any(): continue
        is_exp=train_net/train_n
        test_exp=np.divide(test_net,test_n,out=np.full_like(test_net,np.nan),where=test_n>0)
        inds=np.where(valid)[0]; win=inds[int(np.argmax(is_exp[valid]))]
        rows.append({"train_years":f"2016-{test_year-1}","test_year":test_year,
          "eligible_candidates":int(valid.sum()),"selected_candidate":candidates[win],
          "IS_expectancy_R":float(is_exp[win]),"OOS_expectancy_R":float(test_exp[win]),
          "WFE_ratio":float(test_exp[win]/is_exp[win]) if is_exp[win]!=0 else None,
          "OOS_trades":int(test_n[win])})
    return pd.DataFrame(rows)

def fixed_candidate_wfe(year_matrix,target):
    q=year_matrix[year_matrix.candidate_id==target].set_index("year")
    rows=[]
    for test_year in range(2019,2023):
        train=q.loc[list(range(2016,test_year))]
        train_n=int(train.trades.sum()); train_net=float(train.net_R.sum())
        test=q.loc[test_year]
        is_exp=train_net/train_n if train_n else np.nan
        os_exp=float(test.net_R/test.trades) if test.trades else np.nan
        rows.append({"train_years":f"2016-{test_year-1}","test_year":test_year,
          "IS_trades":train_n,"IS_expectancy_R":is_exp,"OOS_trades":int(test.trades),
          "OOS_expectancy_R":os_exp,"WFE_ratio":os_exp/is_exp if pd.notna(is_exp) and is_exp!=0 and pd.notna(os_exp) else None})
    return pd.DataFrame(rows)

def deflated_sharpe(daily_returns,trials=126):
    x=pd.Series(daily_returns,dtype=float).dropna()
    n=len(x)
    if n<30: return {"status":"INSUFFICIENT_DAYS","n_days":n}
    sr=float(x.mean()/x.std(ddof=1))
    skew=float(x.skew()); kurt=float(x.kurt()+3)
    var=(1-skew*sr+((kurt-1)/4)*sr**2)/(n-1)
    if not np.isfinite(var) or var<=0: return {"status":"INVALID_VARIANCE","n_days":n}
    gamma=0.5772156649015329; nd=NormalDist()
    zstar=(1-gamma)*nd.inv_cdf(1-1/trials)+gamma*nd.inv_cdf(1-1/(trials*math.e))
    sr_star=math.sqrt(var)*zstar
    dsr=nd.cdf((sr-sr_star)/math.sqrt(var))
    return {"status":"COMPLETED","n_days":n,"daily_sharpe":sr,"skew":skew,
      "pearson_kurtosis":kurt,"variance_sharpe":var,"expected_max_sharpe":sr_star,
      "trials":trials,"DSR":float(dsr)}

def run(m1_root,out):
    m1,manifest=load_dev_m1(Path(m1_root))
    m1["atr14"]=base.atr_series(m1,14)
    m5=base.resample_ohlc(m1,"5min",5); m30=base.resample_ohlc(m1,"30min",30)
    events=base.make_events(m5,m30)
    events=events[events.known_at<=base.DEV_END].copy()
    specs=directional.candidate_specs(); candidates=[s["candidate_id"] for s in specs]
    all_trades=[]; metric_rows=[]
    for spec in specs:
        sub=events[(events.family==spec["family"])&(events.lookback==spec["lookback"])&
          (events.regime_filter==spec["regime_filter"])&(events.direction==spec["direction"])]
        trades=base.simulate(sub,m1,float(spec["tp_r"]))
        for t in trades: all_trades.append({"candidate_id":spec["candidate_id"],**t})
        met=base.metrics(trades)
        yearly={}
        for year in range(2016,2023):
            yr=[t for t in trades if pd.Timestamp(t["entry_time"]).year==year]
            yearly[str(year)]=base.metrics(yr)
        positive_years=sum(1 for y in range(2019,2023) if yearly[str(y)]["trades"]>=5 and
            yearly[str(y)]["expectancy_R"] is not None and yearly[str(y)]["expectancy_R"]>0)
        metric_rows.append({**spec,**met,"dev_positive_years_2019_2022":positive_years,
                            "dev_yearly":json.dumps(yearly,sort_keys=True)})
    trades_df=pd.DataFrame(all_trades)
    cand=pd.DataFrame(metric_rows)
    if TARGET not in set(cand.candidate_id): raise RuntimeError("TARGET_CANDIDATE_NOT_IN_GRID")
    eligible=cand[(cand.trades>=30)&(cand.expectancy_R>0)&(cand.profit_factor.fillna(0)>1)&
      cand.bootstrap_lcb_95_R.notna()&(cand.dev_positive_years_2019_2022>=2)]
    top10=eligible.sort_values(["bootstrap_lcb_95_R","expectancy_R","profit_factor"],ascending=False).head(10)
    if TARGET not in set(top10.candidate_id): raise RuntimeError("TARGET_NOT_REPRODUCED_IN_DEV_TOP10")
    year_matrix=candidate_year_matrix(candidates,trades_df)
    pbo,pbo_rows=compute_pbo(candidates,trades_df)
    wfo=expanding_wfo(candidates,year_matrix)
    target_wfe=fixed_candidate_wfe(year_matrix,TARGET)
    target_trades=trades_df[trades_df.candidate_id==TARGET].copy()
    target_trades["ny_day"]=target_trades.ny_day.astype(str)
    active_days=pd.Series(pd.to_datetime(m1.timestamp,utc=True).dt.tz_convert(base.NY).dt.date.unique())
    daily=target_trades.groupby("ny_day").R.sum()
    daily.index=daily.index.astype(str)
    daily_returns=daily.reindex(active_days.astype(str),fill_value=0.0).to_numpy(float)
    dsr=deflated_sharpe(daily_returns,trials=len(candidates))
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    cand.to_csv(out/"dev_directional_candidate_metrics.csv",index=False)
    trades_df.to_csv(out/"all_directional_dev_trades.csv",index=False)
    year_matrix.to_csv(out/"dev_candidate_year_matrix.csv",index=False)
    pbo_rows.to_csv(out/"cscv_pbo_splits.csv",index=False)
    wfo.to_csv(out/"expanding_wfo_universe.csv",index=False)
    target_wfe.to_csv(out/"target_candidate_wfo.csv",index=False)
    target_trades.to_csv(out/"target_candidate_dev_trades.csv",index=False)
    target_metrics=cand[cand.candidate_id==TARGET].iloc[0].to_dict()
    audit={"status":"COMPLETED","scope":"DEV_ONLY_STATISTICAL_AUDIT","target_candidate":TARGET,
      "source_months":len(manifest),"source_manifest":manifest,"M1_rows":len(m1),
      "first_utc":m1.timestamp.min().isoformat(),"last_utc":m1.timestamp.max().isoformat(),
      "M5_rows":len(m5),"M30_rows":len(m30),"events":len(events),
      "candidate_universe":len(cand),"unique_candidate_ids":int(cand.candidate_id.nunique()),
      "target_candidate_DEV_metrics":{k:target_metrics[k] for k in ("trades","expectancy_R","profit_factor","net_R","max_drawdown_R","bootstrap_lcb_95_R","dev_positive_years_2019_2022")},
      "target_candidate_DSR":dsr,
      "CSCV_PBO":{"value":pbo,"blocks":HALFYEARS,"splits":len(pbo_rows),
        "min_trades_per_IS_and_OOS":50,"method":"14 half-year DEV blocks; 7/7 combinatorial symmetric splits; winner by pooled mean R; overfit if OOS percentile <= 0.5"},
      "expanding_WFO":{"folds":wfo.to_dict(orient="records"),
        "mean_WFE_ratio":float(wfo.WFE_ratio.mean()) if len(wfo) and wfo.WFE_ratio.notna().any() else None,
        "method":"expanding train 2016..t-1, select best of 126 DEV candidates; test year t; minimum 100 train and 30 test trades"},
      "target_fixed_candidate_WFO":target_wfe.to_dict(orient="records"),
      "VAL_NOT_LOADED_OR_USED":True,"LOCKBOX_2025_PLUS_NOT_LOADED":True,
      "limitations":["DSR uses daily net R on DEV market days, 126 tested variants and the standard skew/kurtosis correction; it remains an estimate.",
        "PBO uses 14 half-year blocks and 3432 possible 7/7 splits; trades within blocks may remain dependent.",
        "WFO is an expanding annual diagnostic; not a full nested parameter-optimization study.",
        "This stage does not evaluate VAL or 2025+ lockbox; prior VAL metrics are stored separately.",
        "No ASK, spread, slippage, commissions, swap or historical news blackout is modeled."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2,default=str),encoding="utf-8")
    (out/"README.md").write_text("# Plan B v2 DEV-only statistical audit\n\nDSR, CSCV PBO and expanding walk-forward diagnostics for the frozen directional candidate. This run uses DEV 2016-2022 only; VAL and 2025+ lockbox are not loaded or used.\n",encoding="utf-8")
    files=sorted(p for p in out.iterdir() if p.is_file() and p.name!="output_manifest.json")
    (out/"output_manifest.json").write_text(json.dumps({"status":"PASS","files":[
      {"path":p.name,"bytes":p.stat().st_size,"sha256":base.sha256_file(p)} for p in files]},indent=2),encoding="utf-8")
    print(json.dumps({"status":"COMPLETED","target":TARGET,"DSR":dsr,"PBO":pbo,
      "WFO_mean":audit["expanding_WFO"]["mean_WFE_ratio"],
      "target_WFO":target_wfe.to_dict(orient="records")},indent=2,default=str))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-root",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); run(a.m1_root,a.out)

if __name__=="__main__": main()

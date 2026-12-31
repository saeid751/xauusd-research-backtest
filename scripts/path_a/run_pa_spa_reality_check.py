#!/usr/bin/env python3
"""White Reality Check / Hansen SPA on daily strategy R series.

The input is a candidate-by-day return matrix built from executed DEV trades.
This is a stationary-bootstrap return-series test, not a full market-path re-execution.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from arch.bootstrap import SPA

def run(trades_path:Path, market_days_path:Path, candidates_path:Path, out:Path,
        reps:int=2000, block_size:int=5, seed:int=20261231):
    trades=pd.read_csv(trades_path)
    days=pd.read_csv(market_days_path)["new_york_day"].astype(str)
    days=sorted(set(days[(days>="2016-01-01")&(days<="2022-12-31")]))
    cand=pd.read_csv(candidates_path)[["family","target_r"]].drop_duplicates()
    cand=cand.sort_values(["family","target_r"]).reset_index(drop=True)
    keys=[(str(r.family),float(r.target_r)) for r in cand.itertuples(index=False)]
    if len(days)<3 or not keys:raise ValueError("INSUFFICIENT_DAYS_OR_CANDIDATES")
    day_ix={d:i for i,d in enumerate(days)}
    key_ix={k:i for i,k in enumerate(keys)}
    matrix=np.zeros((len(days),len(keys)),dtype=np.float64)
    dev=trades[trades["split"].astype(str)=="DEV"].copy()
    dev["new_york_day"]=dev["new_york_day"].astype(str)
    for r in dev.itertuples(index=False):
        k=(str(r.family),float(r.target_r));d=str(r.new_york_day)
        if k in key_ix and d in day_ix:
            matrix[day_ix[d],key_ix[k]]+=float(r.pnl_r)
    # arch uses losses where smaller is better; negate daily R so positive R is lower loss.
    spa=SPA(np.zeros(len(days),dtype=np.float64),-matrix,block_size=block_size,
            reps=reps,bootstrap="stationary",studentize=True,nested=False,seed=seed)
    spa.compute()
    p=spa.pvalues
    means=matrix.mean(axis=0);totals=matrix.sum(axis=0)
    order=np.argsort(means)[::-1][:20]
    top=[{"family":keys[i][0],"target_r":keys[i][1],"mean_daily_R":float(means[i]),
          "total_R":float(totals[i]),"active_days":int((matrix[:,i]!=0).sum())} for i in order]
    out.mkdir(parents=True,exist_ok=True)
    result={"method":"arch.bootstrap.SPA (Hansen 2005; upper p-value is White Reality Check recentering)",
      "bootstrap":"stationary","block_size":block_size,"reps":reps,"seed":seed,
      "benchmark":"zero daily R","loss_definition":"negative daily strategy R; smaller is better",
      "dev_market_days":len(days),"candidate_hypotheses":len(keys),"trades_used":len(dev),
      "pvalues":{str(k):float(v) for k,v in p.items()},
      "interpretation":{"consistent":"Hansen SPA consistent p-value","upper":"White Reality Check upper p-value","lower":"lower-recentering SPA p-value"},
      "top_20_by_mean_daily_R":top,
      "limitations":["Uses daily executed trade R series with zero on no-trade market days.",
        "Stationary bootstrap preserves dependence in daily return vectors but does not re-run signals on synthetic M1 paths.",
        "Results are conditional on the candidate universe and execution assumptions in the input trades."]}
    (out/"spa_reality_check.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    pd.DataFrame([{"candidate_index":i,"family":k[0],"target_r":k[1]} for i,k in enumerate(keys)]).to_csv(out/"candidate_index.csv",index=False)
    pd.DataFrame(matrix,index=days,columns=[f"{k[0]}|{k[1]}" for k in keys]).to_csv(out/"daily_returns_matrix.csv",index_label="new_york_day")
    return result

def self_test():
    rng=np.random.default_rng(123)
    t,k=80,8
    models=rng.normal(0,1,(t,k))
    spa=SPA(np.zeros(t),-models,block_size=5,reps=50,bootstrap="stationary",seed=123)
    spa.compute()
    assert set(spa.pvalues.index)=={"lower","consistent","upper"}
    assert np.all((spa.pvalues.to_numpy()>=0)&(spa.pvalues.to_numpy()<=1))
    print("SELF_TEST_PASS_SPA")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--trades",type=Path);p.add_argument("--market-days",type=Path);p.add_argument("--candidates",type=Path)
    p.add_argument("--out",type=Path);p.add_argument("--reps",type=int,default=2000)
    p.add_argument("--block-size",type=int,default=5);p.add_argument("--seed",type=int,default=20261231)
    p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:self_test()
    else:
        for name in ("trades","market_days","candidates","out"):
            if getattr(a,name) is None:p.error(f"--{name.replace('_','-')} required")
        print(json.dumps(run(a.trades,a.market_days,a.candidates,a.out,a.reps,a.block_size,a.seed),indent=2))

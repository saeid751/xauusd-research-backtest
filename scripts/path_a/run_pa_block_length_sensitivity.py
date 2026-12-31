#!/usr/bin/env python3
"""Block-length sensitivity for Romano-Wolf using data-driven Politis-White estimates."""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parent))
from arch.bootstrap import optimal_block_length
from run_pa_robustness_diagnostics import build_daily_matrices, romano_wolf_stepdown

def _optimal_columns(x):
    opt=optimal_block_length(np.asarray(x,dtype=float))
    stationary="stationary" if "stationary" in opt.columns else ("b_sb" if "b_sb" in opt.columns else None)
    circular="circular" if "circular" in opt.columns else ("b_cb" if "b_cb" in opt.columns else None)
    if stationary is None:raise RuntimeError(f"UNKNOWN_OPTIMAL_BLOCK_LENGTH_COLUMNS:{list(opt.columns)}")
    return opt[stationary].to_numpy(float), opt[circular].to_numpy(float) if circular else np.full(len(opt),np.nan)

def run(trades_path:Path,out:Path,reps:int=2000):
    trades=pd.read_csv(trades_path)
    candidates,days,rmat,nmat=build_daily_matrices(trades)
    raw,raw_circ=_optimal_columns(rmat.T)
    sq,sq_circ=_optimal_columns((rmat.T**2))
    valid_raw=raw[np.isfinite(raw)&(raw>0)]
    valid_sq=sq[np.isfinite(sq)&(sq>0)]
    if not len(valid_raw):raise RuntimeError("NO_FINITE_AUTO_BLOCK_LENGTH_FOR_RAW_DAILY_R")
    p75=float(np.percentile(valid_raw,75))
    auto=int(max(2,math.ceil(p75)))
    max_allowed=max(2,len(days)//4)
    capped=auto>max_allowed
    auto_used=min(auto,max_allowed)
    blocks=sorted(set([3,5,10,20,auto_used]))
    summaries=[];details=[]
    for block in blocks:
        rw=romano_wolf_stepdown(candidates,rmat,nmat,reps=reps,block=block,seed=20261231+block)
        survivors=rw[rw.romano_wolf_stepdown_p<0.05]
        summaries.append({"block_days":block,"is_auto_p75_raw":block==auto_used,
            "romano_wolf_survivors":len(survivors),"min_adjusted_p":float(rw.romano_wolf_stepdown_p.min()),
            "top_family":str(rw.iloc[0].family),"top_target_r":float(rw.iloc[0].target_r),
            "top_adjusted_p":float(rw.iloc[0].romano_wolf_stepdown_p)})
        rw["block_days"]=block;details.append(rw)
    out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(summaries).to_csv(out/"block_length_sensitivity.csv",index=False)
    pd.concat(details,ignore_index=True).to_csv(out/"romano_wolf_by_block.csv",index=False)
    pd.DataFrame({"candidate_index":np.arange(len(candidates)),
        "family":[x[0] for x in candidates],"target_r":[x[1] for x in candidates],
        "optimal_stationary_raw_R":raw,"optimal_circular_raw_R":raw_circ,
        "optimal_stationary_squared_R":sq,"optimal_circular_squared_R":sq_circ}).to_csv(out/"optimal_block_length_by_candidate.csv",index=False)
    result={"candidates":len(candidates),"dev_business_days":len(days),"reps_per_block":reps,
        "raw_return_stationary_block_p75":p75,"auto_block_ceil":auto,"auto_block_used":auto_used,
        "auto_block_capped_to_quarter_sample":capped,
        "squared_return_stationary_block_p75":float(np.percentile(valid_sq,75)) if len(valid_sq) else None,
        "block_lengths_tested":blocks,"summary":summaries,
        "method":"arch.bootstrap.optimal_block_length (Politis-White) across candidate daily-R series; p75 of stationary block estimates selects automatic mean-return block; sensitivity at 3/5/10/20 days.",
        "limitations":["Block-length selection is estimated from the same DEV daily return series and is reported as sensitivity, not treated as an independent test.",
            "The block-length estimator can be unstable for sparse/zero-heavy strategies; per-candidate estimates are retained.",
            "This does not replace full path re-execution or signal-time block permutation."]}
    (out/"BLOCK_LENGTH_REVIEW.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--trades",required=True);p.add_argument("--out",required=True)
    p.add_argument("--reps",type=int,default=2000);a=p.parse_args()
    print(json.dumps(run(Path(a.trades),Path(a.out),a.reps),indent=2))

#!/usr/bin/env python3
"""DEV-only Romano-Wolf, Deflated Sharpe and CSCV PBO diagnostics for PA candidates."""
from __future__ import annotations
import argparse
from itertools import combinations
from pathlib import Path
from statistics import NormalDist
import numpy as np
import pandas as pd

START = "2016-01-01"
END = "2022-12-31"
BLOCK_DAYS = 5
BOOTSTRAPS = 2000
CSCV_BLOCKS = 10
MIN_IS_TRADES = 100
MIN_OOS_TRADES = 50
MIN_INFERENTIAL_TRADES = 300

def build_daily_matrices(trades: pd.DataFrame):
    d = trades[trades.split == "DEV"].copy()
    d["day"] = pd.to_datetime(d.new_york_day).dt.strftime("%Y-%m-%d")
    days = pd.date_range(START, END, freq="B").strftime("%Y-%m-%d")
    candidates = sorted(set(zip(d.family.astype(str), d.target_r.astype(float))))
    rmat = np.zeros((len(candidates), len(days)), dtype=float)
    nmat = np.zeros((len(candidates), len(days)), dtype=float)
    day_index = {day:i for i,day in enumerate(days)}
    for ci,(family,target) in enumerate(candidates):
        g=d[(d.family==family)&(d.target_r==target)]
        grouped=g.groupby("day").pnl_r.agg(["sum","count"])
        for day,row in grouped.iterrows():
            j=day_index.get(day)
            if j is not None:
                rmat[ci,j]=float(row["sum"])
                nmat[ci,j]=float(row["count"])
    return candidates, days, rmat, nmat

def moving_block_indices(n_days:int, block:int, reps:int, seed:int=20261230)->np.ndarray:
    rng=np.random.default_rng(seed)
    nblocks=int(np.ceil(n_days/block))
    starts=rng.integers(0,n_days,size=(reps,nblocks))
    offsets=np.arange(block)
    idx=(starts[:,:,None]+offsets[None,None,:])%n_days
    return idx.reshape(reps,-1)[:,:n_days]

def romano_wolf_stepdown(candidates, rmat, nmat, reps=BOOTSTRAPS, block=BLOCK_DAYS, seed=20261230):
    total_n=nmat.sum(axis=1)
    observed=np.divide(rmat.sum(axis=1),total_n,out=np.zeros(len(candidates)),where=total_n>0)
    idx=moving_block_indices(rmat.shape[1],block,reps,seed)
    boot_t=np.full((reps,len(candidates)),np.nan,dtype=float)
    se=np.full(len(candidates),np.nan,dtype=float)
    for i in range(len(candidates)):
        if total_n[i] < MIN_INFERENTIAL_TRADES:
            continue
        centered=rmat[i]-observed[i]*nmat[i]
        sampled_r=centered[idx].sum(axis=1)
        sampled_n=nmat[i][idx].sum(axis=1)
        valid=sampled_n>0
        boot_mean=np.full(reps,np.nan,dtype=float)
        boot_mean[valid]=sampled_r[valid]/sampled_n[valid]
        se[i]=float(np.nanstd(boot_mean,ddof=1))
        if np.isfinite(se[i]) and se[i]>0:
            boot_t[:,i]=boot_mean/se[i]
    observed_t=np.divide(observed,se,out=np.full(len(candidates),-np.inf),where=np.isfinite(se)&(se>0))
    order=np.argsort(-observed_t)
    adjusted=np.ones(len(candidates),dtype=float)
    running=0.0
    for rank,idx_candidate in enumerate(order):
        remaining=order[rank:]
        max_boot=np.nanmax(boot_t[:,remaining],axis=1)
        max_boot=np.where(np.isfinite(max_boot),max_boot,-np.inf)
        p=(1.0+float((max_boot>=observed_t[idx_candidate]).sum()))/(1.0+reps)
        running=max(running,p)
        adjusted[idx_candidate]=running
    rows=[]
    for i,(family,target) in enumerate(candidates):
        rows.append({"family":family,"target_r":target,"dev_trades":int(total_n[i]),
                     "dev_mean_r":float(observed[i]),"bootstrap_se":None if not np.isfinite(se[i]) else float(se[i]),
                     "observed_t":None if not np.isfinite(observed_t[i]) else float(observed_t[i]),
                     "romano_wolf_stepdown_p":float(adjusted[i])})
    return pd.DataFrame(rows).sort_values("romano_wolf_stepdown_p")

def estimate_effective_trials(rmat):
    """Eigenvalue-based N_eff proxies from candidate daily-return dependence.

    Returns participation-ratio and Li-Ji-style effective counts. The larger
    value is used for DSR so the expected-maximum Sharpe adjustment is not
    weakened by choosing the smaller estimate.
    """
    x=np.asarray(rmat,dtype=float)
    if x.ndim!=2:raise ValueError("rmat must be candidates x days")
    sd=np.std(x,axis=1,ddof=1) if x.shape[1]>1 else np.zeros(x.shape[0])
    active=x[np.isfinite(sd)&(sd>1e-12)]
    k=len(active)
    if k<=1:return {"active_candidates":k,"n_eff_pr":float(k),"n_eff_lj":float(k),"n_eff_used":float(max(1,k))}
    corr=np.corrcoef(active)
    corr=np.nan_to_num((corr+corr.T)/2.0,nan=0.0,posinf=0.0,neginf=0.0)
    np.fill_diagonal(corr,1.0)
    eig=np.clip(np.linalg.eigvalsh(corr),0.0,None)
    total=float(eig.sum())
    pr=float(total*total/np.square(eig).sum()) if np.square(eig).sum()>0 else 1.0
    lj=float(np.minimum(eig,1.0).sum())
    used=float(min(k,max(1.0,pr,lj)))
    return {"active_candidates":k,"n_eff_pr":pr,"n_eff_lj":lj,"n_eff_used":used}

def _dsr_value(x,ndays,trials):
    norm=NormalDist();gamma=0.5772156649015329
    if trials<=1.0:zmax=0.0
    else:zmax=(1-gamma)*norm.inv_cdf(1-1/trials)+gamma*norm.inv_cdf(1-1/(trials*np.e))
    sd=float(np.std(x,ddof=1))
    if sd<=0 or not np.isfinite(sd):return 0.0,0.0,0.0,3.0
    sr=float(np.mean(x)/sd)
    centered=x-np.mean(x)
    m2=float(np.mean(centered**2))
    skew=float(np.mean(centered**3)/(m2**1.5)) if m2>0 else 0.0
    kurt=float(np.mean(centered**4)/(m2**2)) if m2>0 else 3.0
    var_sr=(1-skew*sr+((kurt-1)/4)*(sr**2))/(ndays-1)
    var_sr=max(float(var_sr),1e-12)
    sr_star=np.sqrt(var_sr)*zmax
    dsr=NormalDist().cdf((sr-sr_star)/np.sqrt(var_sr))
    return float(dsr),sr,skew,kurt

def deflated_sharpe(candidates,rmat,nmat,n_trials=None):
    registered_trials=float(n_trials or len(candidates))
    eff=estimate_effective_trials(rmat)
    ndays=rmat.shape[1]
    rows=[]
    for i,(family,target) in enumerate(candidates):
        x=rmat[i]
        trade_count=int(nmat[i].sum())
        eligible=trade_count>=MIN_INFERENTIAL_TRADES
        dsr_eff,sr,skew,kurt=_dsr_value(x,ndays,eff["n_eff_used"])
        dsr_raw,_,_,_=_dsr_value(x,ndays,registered_trials)
        rows.append({"family":family,"target_r":target,"dev_trades":trade_count,
                     "dsr_eligible":bool(eligible),"daily_sharpe_unannualized":sr,"daily_skew":skew,"daily_kurtosis":kurt,
                     "registered_trials":int(registered_trials),"active_candidates_for_neff":eff["active_candidates"],
                     "n_eff_pr":eff["n_eff_pr"],"n_eff_lj":eff["n_eff_lj"],"n_eff_used":eff["n_eff_used"],
                     "dsr_raw_registered_count":float(dsr_raw) if eligible else np.nan,
                     "dsr":float(dsr_eff) if eligible else np.nan})
    return pd.DataFrame(rows).sort_values("dsr",ascending=False),eff

def cscv_pbo(candidates, rmat, nmat, blocks=CSCV_BLOCKS,
             min_is_trades=MIN_IS_TRADES,min_oos_trades=MIN_OOS_TRADES):
    segments=np.array_split(np.arange(rmat.shape[1]),blocks)
    all_idx=np.arange(rmat.shape[1])
    rows=[]
    for chosen in combinations(range(blocks),blocks//2):
        is_idx=np.concatenate([segments[k] for k in chosen])
        mask=np.zeros(rmat.shape[1],dtype=bool);mask[is_idx]=True
        oos_idx=all_idx[~mask]
        is_n=nmat[:,is_idx].sum(axis=1)
        is_r=rmat[:,is_idx].sum(axis=1)
        is_mean=np.divide(is_r,is_n,out=np.full(len(candidates),-np.inf),where=is_n>=min_is_trades)
        if not np.isfinite(is_mean).any():
            continue
        selected=int(np.argmax(is_mean))
        oos_n=nmat[:,oos_idx].sum(axis=1)
        oos_r=rmat[:,oos_idx].sum(axis=1)
        oos_mean=np.divide(oos_r,oos_n,out=np.full(len(candidates),-np.inf),where=oos_n>=min_oos_trades)
        valid=np.isfinite(oos_mean)
        if valid.sum()<2 and valid[selected]:
            continue
        rank=0.0 if not valid[selected] else float(pd.Series(oos_mean).rank(method="average",ascending=True,pct=True).iloc[selected])
        selected_oos_mean=None if not valid[selected] else float(oos_mean[selected])
        rows.append({"is_blocks":";".join(map(str,chosen)),"selected_family":candidates[selected][0],
                     "selected_target_r":candidates[selected][1],"is_trades":int(is_n[selected]),
                     "is_mean_r":float(is_mean[selected]),"oos_trades":int(oos_n[selected]),
                     "oos_mean_r":selected_oos_mean,"oos_rank_pct":rank,
                     "overfit_below_median":bool(rank<=0.5)})
    detail=pd.DataFrame(rows)
    pbo=float(detail.overfit_below_median.mean()) if len(detail) else float("nan")
    return detail,pbo

def run(trade_paths:list[Path],out:Path,reps:int=BOOTSTRAPS,block:int=BLOCK_DAYS,n_trials:int|None=None)->dict:
    trades=pd.concat([pd.read_csv(p) for p in trade_paths],ignore_index=True)
    candidates,days,rmat,nmat=build_daily_matrices(trades)
    rw=romano_wolf_stepdown(candidates,rmat,nmat,reps=reps,block=block)
    trials=int(n_trials or len(candidates))
    if trials < len(candidates): raise ValueError("n_trials cannot be smaller than active candidates")
    dsr,neff=deflated_sharpe(candidates,rmat,nmat,n_trials=trials)
    pbo_detail,pbo=cscv_pbo(candidates,rmat,nmat)
    out.mkdir(parents=True,exist_ok=True)
    rw.to_csv(out/"romano_wolf_stepdown.csv",index=False)
    dsr.to_csv(out/"deflated_sharpe_by_candidate.csv",index=False)
    pbo_detail.to_csv(out/"cscv_pbo_combinations.csv",index=False)
    dsr_top=dsr[dsr.dsr_eligible].head(10)
    rw_sig=rw[rw.romano_wolf_stepdown_p<0.05]
    lines=[
        "# Plan A — DEV-only Robustness Diagnostics",
        "",
        f"- Active return-matrix candidates: {len(candidates)} family/target variants; DEV 2016–2022 only.",
        f"- DSR registered hypotheses: {trials}; active return series for N_eff: {neff['active_candidates']}; N_eff participation-ratio={neff['n_eff_pr']:.2f}, Li-Ji={neff['n_eff_lj']:.2f}; conservative N_eff used={neff['n_eff_used']:.2f}.",
        f"- Inferential eligibility: minimum {MIN_INFERENTIAL_TRADES} DEV trades for Romano–Wolf and DSR; lower-sample variants are retained descriptively but cannot be inferential survivors.",
        f"- Romano–Wolf: {reps} common circular moving-block resamples, {block} business-day blocks; same sampled date blocks preserve cross-candidate dependence.",
        f"- Romano–Wolf stepdown p<0.05: {len(rw_sig)} candidates.",
        f"- CSCV PBO: {pbo:.4f} across {len(pbo_detail)} valid 5-of-10 block combinations; in-sample minimum {MIN_IS_TRADES} trades and OOS minimum {MIN_OOS_TRADES}.",
        "- DSR uses an eigenvalue-based N_eff proxy from the candidate daily-return correlation matrix (the larger of participation-ratio and Li-Ji estimates), with raw registered-count DSR retained as a sensitivity column. N_eff is itself an estimate, not a uniquely identified truth; this remains an approximate daily-R Sharpe, not broker-net equity Sharpe.",
        "- PBO measures family/target selection overfitting among the tested fixed candidates; it does not account for undocumented parameter searches or prior external experimentation.",
        "- VAL 2023–2024 and 2025+ lockbox were excluded.",
        "",
        "## Romano–Wolf survivors",
        "",
        "| Family | TP | DEV n | DEV mean R | Stepdown p |",
        "|---|---:|---:|---:|---:|",
    ]
    for _,r in rw_sig.iterrows():
        lines.append(f"| {r.family} | {r.target_r:.0f}R | {r.dev_trades} | {r.dev_mean_r:.3f} | {r.romano_wolf_stepdown_p:.4f} |")
    lines += ["","## Highest DSR estimates","","| Family | TP | Daily Sharpe | DSR |","|---|---:|---:|---:|"]
    for _,r in dsr_top.iterrows():
        lines.append(f"| {r.family} | {r.target_r:.0f}R | {r.daily_sharpe_unannualized:.4f} | {r.dsr:.4f} |")
    lines += ["","## Interpretation","",
              "These are DEV-only research diagnostics. Romano–Wolf controls cross-candidate dependence through common block resampling; DSR uses an approximate daily-R Sharpe construction; CSCV PBO uses ten contiguous time blocks. None of these diagnostics substitutes for calibrated Ask/Bid execution, commission/slippage, news exclusions, full parameter-level nested walk-forward or an untouched lockbox.",
              "No profitability approval is implied."]
    (out/"ROBUSTNESS_REVIEW.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    return {"candidates":len(candidates),"romano_wolf_survivors":len(rw_sig),"pbo":pbo,"pbo_combinations":len(pbo_detail),"n_eff":neff}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--trades",required=True)
    ap.add_argument("--extra-trades",action="append",default=[])
    ap.add_argument("--out",required=True)
    ap.add_argument("--reps",type=int,default=BOOTSTRAPS)
    ap.add_argument("--block",type=int,default=BLOCK_DAYS)
    ap.add_argument("--n-trials",type=int,default=None)
    a=ap.parse_args()
    print(run([Path(a.trades)]+[Path(x) for x in a.extra_trades],Path(a.out),a.reps,a.block,a.n_trials))

if __name__=="__main__":
    main()

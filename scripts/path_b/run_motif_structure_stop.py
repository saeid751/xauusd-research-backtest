#!/usr/bin/env python3
"""Causal holdout replay using the recurring line-shape itself as stop geometry.

DEV discovers recurring signatures and fixes each signature's direction from its
DEV post-pattern H5 median. VAL only tests those frozen signatures/directions.
The stop anchor is the actual OHLC envelope of each completed matched shape:
LONG=min(Low in shape), SHORT=max(High in shape), plus/minus 0.25 same-TF ATR.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from scripts.path_b import run_path_b as discovery
from scripts.path_b.portfolio_simulator import PortfolioConfig, simulate_portfolio
from scripts.path_b.run_strict_confluence_portfolio import metrics, load_m1

TF_SECONDS={"M1":60,"M5":300,"M15":900,"M30":1800,"H1":3600,"H4":14400,"D1":86400,"W1":604800,"MN1":2592000}

def corr_with_score(a,b):
    """Signed, time-ordered shape correlation; never equate inverse/reversed motifs."""
    def z(v):
        v=np.asarray(v,dtype=float); v=v-v[0]
        s=np.std(np.diff(v)); return v/(s if s>1e-12 else 1.0)
    aa=z(a); bb=z(b)
    if (not np.isfinite(aa).all() or not np.isfinite(bb).all()
            or np.std(aa)<=1e-12 or np.std(bb)<=1e-12):
        return 0.0
    c=float(np.corrcoef(aa,bb)[0,1])
    return c if np.isfinite(c) else 0.0

def shape_stop_anchor(shape_low,shape_high,direction):
    """Use the completed occurrence's actual OHLC boundary as invalidation."""
    lo=float(shape_low); hi=float(shape_high)
    if not np.isfinite([lo,hi]).all() or lo<=0 or hi<lo:
        raise ValueError("Invalid motif OHLC envelope")
    if direction=="LONG": return lo
    if direction=="SHORT": return hi
    raise ValueError("Direction must be LONG or SHORT")

def atr_wilder(seg):
    h=seg.high.to_numpy(float); l=seg.low.to_numpy(float); c=seg.close.to_numpy(float)
    prev=np.r_[np.nan,c[:-1]]
    tr=np.maximum(h-l,np.maximum(np.abs(h-prev),np.abs(l-prev)))
    return pd.Series(tr).ewm(alpha=1/14,adjust=False,min_periods=14).mean().to_numpy()

def discover_detailed(df,tf,split):
    occ=[]; total=0; sampled=0
    for seg_no,seg in enumerate(discovery.contiguous_segments(df,tf)):
        close=seg.close.to_numpy(float); hi=seg.high.to_numpy(float); lo=seg.low.to_numpy(float)
        ts=seg.timestamp.astype(str).to_numpy(); atr=atr_wilder(seg)
        for L in discovery.LENGTHS:
            n=len(close)-L+1
            if n<=0: continue
            stride=max(1,int(np.ceil(n/discovery.MAX_WINDOWS)))
            starts=np.arange(0,n,stride,dtype=np.int64); total+=n; sampled+=len(starts)
            buckets=defaultdict(list)
            for off in range(0,len(starts),20000):
                ss=starts[off:off+20000]
                w=np.stack([close[ss+j] for j in range(L)],axis=1)
                codes=discovery.paa_codes(w)
                for idx,code in zip(ss,codes): buckets[int(code)].append(int(idx))
            for code,inds in buckets.items():
                if len(inds)<discovery.MIN_OCCURRENCES: continue
                kept=[]
                for idx in inds:
                    if not kept or idx-kept[-1]>=L: kept.append(idx)
                if len(kept)<discovery.MIN_OCCURRENCES: continue
                proto=close[kept[0]:kept[0]+L]
                matches=[kept[0]]
                for idx in kept[1:]:
                    if corr_with_score(proto,close[idx:idx+L])>=discovery.CORR_THRESHOLD:
                        matches.append(idx)
                    if len(matches)>=30: break
                if len(matches)<discovery.MIN_OCCURRENCES: continue
                for idx in matches:
                    end=idx+L-1
                    if end+5>=len(close) or not np.isfinite(atr[end]) or atr[end]<=0: continue
                    occ.append({"timeframe":tf,"split":split,"segment":seg_no,"length":L,
                      "signature":str(code),"start_index":idx,"end_index":end,
                      "start_time":ts[idx],"end_time":ts[end],"occurrences_in_bucket":len(matches),
                      "shape_low":float(np.min(lo[idx:end+1])),"shape_high":float(np.max(hi[idx:end+1])),
                      "atr_at_completion":float(atr[end]),"forward_h5":float(close[end+5]/close[end]-1.0)})
    return occ,{"all_window_positions":total,"sampled_positions":sampled}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,required=True,help="Prepared 2016-2024 M1 CSV directory")
    ap.add_argument("--m1-dir",type=Path,required=True,help="Raw M1 files with Unix epoch seconds")
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--archive-sha256",required=True)
    args=ap.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    series,files,pairing,manifest_audit=discovery.load_sources(args.root)
    all_occ=[]; scan={}
    for tf,df in sorted(series.items(),key=lambda z:list(discovery.TIMEFRAMES).index(z[0])):
        for split in ("DEV","VAL"):
            part=discovery.split_frame(df,split)
            if part.empty: continue
            rows,stats_scan=discover_detailed(part,tf,split)
            all_occ.extend(rows); scan[f"{tf}_{split}"]={"bars":len(part),"occurrences":len(rows),**stats_scan}
    occ=pd.DataFrame(all_occ)
    if occ.empty: raise SystemExit("NO_RECURRING_OCCURRENCES")
    occ.to_csv(args.out/"motif_occurrences_detailed.csv",index=False)
    dev=occ[occ.split.eq("DEV")]
    val=occ[occ.split.eq("VAL")]
    keys=["timeframe","length","signature"]
    stats=dev.groupby(keys).agg(dev_occurrences=("forward_h5","size"),
       dev_median_h5=("forward_h5","median"),
       dev_positive_fraction=("forward_h5",lambda x:float((x>0).mean()))).reset_index()
    stats["direction"]=np.where(stats.dev_median_h5>0,"LONG",
                         np.where(stats.dev_median_h5<0,"SHORT","FLAT"))
    stats=stats[stats.direction.ne("FLAT") & stats.dev_occurrences.ge(3)]
    stats.to_csv(args.out/"dev_motif_direction_map.csv",index=False)
    val=val.merge(stats[keys+["direction","dev_occurrences","dev_median_h5","dev_positive_fraction"]],
                  on=keys,how="inner",validate="many_to_one")
    val_counts=val.groupby(keys).size().rename("val_occurrences").reset_index()
    val=val.merge(val_counts,on=keys,how="left",validate="many_to_one")
    val=val[val.val_occurrences.ge(3)].copy()
    val["motif_key"]=val[keys].astype(str).agg(":".join,axis=1)
    if val.empty: raise SystemExit("NO_DEV_LEARNED_MOTIFS_RECURRING_IN_VAL")
    events=[]
    for r in val.itertuples(index=False):
        anchor=shape_stop_anchor(r.shape_low,r.shape_high,r.direction)
        events.append({"candidate_id":f"{r.timeframe}:{r.length}:{r.signature}:{r.end_time}",
          "split":"VAL","direction":r.direction,"breakout_time":r.end_time,"timeframe":r.timeframe,
          "pivot_prices":f"{anchor:.10f}","atr":float(r.atr_at_completion),
          "motif_key":r.motif_key,"shape_low":r.shape_low,"shape_high":r.shape_high,
          "dev_median_h5":r.dev_median_h5,"dev_positive_fraction":r.dev_positive_fraction,
          "dev_occurrences":int(r.dev_occurrences),"val_occurrences":int(r.val_occurrences)})
    event_df=pd.DataFrame(events)
    event_df.to_csv(args.out/"val_motif_shape_stop_events.csv",index=False)
    m1,source_manifest,dup=load_m1(args.m1_dir)
    from scripts.path_b import portfolio_simulator as simulator
    simulator.TF_SECONDS.update(TF_SECONDS)
    summaries=[]; trades_all=[]; skips_all=[]
    for tp in (1.0,2.0,3.0):
        cfg=PortfolioConfig(buffer_atr=0.25,tp_r=tp,max_hold_m1_bars=240,max_trades_per_ny_day=2,
          daily_stop_r=-2.0,entry_delay_seconds=180,close_hour_ny=16,min_stop_atr=0.5,max_stop_atr=2.0)
        trades,skips=simulate_portfolio(event_df,m1,cfg)
        for x in trades: x.update({"split":"VAL","tp_r":tp})
        for x in skips: x.update({"split":"VAL","tp_r":tp})
        summaries.append({"split":"VAL","tp_r":tp,"candidate_motif_signals":len(event_df),
          "eligible_motifs":int(event_df.motif_key.nunique()),**metrics(trades),
          "skipped_signals":len(skips),
          "skip_reasons":json.dumps(pd.Series([x["reason"] for x in skips]).value_counts().to_dict(),sort_keys=True),
          "stop_definition":"completed recurring-shape OHLC envelope: LONG=min Low; SHORT=max High; +/-0.25 same-TF ATR",
          "risk_gate":"0.5-2.0 same-TF ATR; not widened","execution":"BID-only M1 OHLC, next M1 open, stop-first"})
        trades_all.extend(trades); skips_all.extend(skips)
    pd.DataFrame(summaries).to_csv(args.out/"motif_shape_stop_summary.csv",index=False)
    pd.DataFrame(trades_all).to_csv(args.out/"motif_shape_stop_trades.csv",index=False)
    pd.DataFrame(skips_all).to_csv(args.out/"motif_shape_stop_skips.csv",index=False)
    audit={"status":"COMPLETED_MOTIF_SHAPE_STOP_HOLDOUT","source_symbol":"LiteFinance XAUUSD_l","source_side":"BID",
      "archive_sha256":args.archive_sha256,"source_months":len(source_manifest),"source_m1_rows":len(m1),
      "duplicate_audit":dup,"source_manifest_audit":manifest_audit,"input_files":len(files),"timeframes":list(series),
      "scan":scan,"all_occurrence_rows":len(occ),"dev_learned_motif_keys":int(len(stats)),
      "val_recurring_motif_keys":int(val.motif_key.nunique()),"val_occurrence_signals":len(event_df),
      "direction_rule":"DEV-only median close return 5 bars after motif completion; fixed before VAL",
      "shape_correlation_rule":"signed direct time-ordered correlation only; reversed and direction-inverted windows are not accepted as matches",
      "val_rule":"same timeframe/length/PAA bucket and signed time-ordered correlation >= threshold; independently recur >=3 times in VAL",
      "stop_rule":"LONG stop anchor = lowest Low inside that exact completed matched motif window; SHORT = highest High inside window; buffer 0.25 same-timeframe Wilder ATR",
      "entry_rule":"first eligible M1 open at or after completion of the final motif bar; max 180s delay",
      "risk_gate":"0.5-2.0 same-timeframe ATR inclusive; no relaxation","tp_grid_R":[1,2,3],
      "account_limits":{"one_global_position":True,"max_trades_per_ny_day":2,"daily_stop_R":-2.0,"forced_exit_new_york":"16:00"},
      "lockbox_2025_plus_used":False,"ask_available":False,"spread_slippage_commission_swap_modelled":False,
      "nested_walk_forward":False,"multiple_testing_correction":False,"profitability_claim":False,
      "limitations":["DEV motif selection and direction are not multiple-testing corrected.",
       "VAL is one holdout and cannot be reused for tuning or TP selection.",
       "Single BID OHLC; no ASK, spread, slippage, commissions, swap or tick path.",
       "Session windows and news exclusions are not applied."]}
    (args.out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (args.out/"README.md").write_text(
      "# Plan B recurring-motif structural-stop holdout\\n\\n"
      "DEV learns motif signature direction from its median H5 forward return. Matching uses signed direct time-ordered correlation; inverse/reversed motifs are rejected. "
      "VAL tests only frozen DEV signatures/directions when the same motif recurs at least three times. "
      "Stop anchor is the actual OHLC boundary of each completed motif occurrence, not a generic pivot. "
      "0.5-2.0 ATR risk gate unchanged. BID-only diagnostic; no profitability claim.\\n",
      encoding="utf-8")
    print(json.dumps({"status":audit["status"],"dev_motif_keys":len(stats),
      "val_motif_keys":int(val.motif_key.nunique()),"val_events":len(event_df),
      "summaries":summaries,"output_dir":str(args.out)},indent=2))
if __name__=="__main__": main()

#!/usr/bin/env python3
"""Controlled M1/M5/M30 structural-stop comparison on frozen 767 Plan B chains."""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from scripts.path_b.portfolio_simulator import PortfolioConfig, simulate_portfolio

ARCHIVE_SHA = "adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"
FROZEN_SHA = "98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb"
CLASSIC_EVENTS_ARTIFACT_ID = 18063278630
CLASSIC_EVENTS_ARTIFACT_SHA256 = "4d67506715446780445cc2b4ccd66eefb5320dbf99096485886be835b63fc603"
EXPECTED_SPLITS = {"DEV": 596, "VAL": 171}
TF_RULES = {"M5": ("5min", 5), "M30": ("30min", 30)}

def sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def load_m1(root):
    paths=sorted(p for p in Path(root).glob("M1_20??_??.csv")
                 if re.fullmatch(r"M1_(201[6-9]|202[0-4])_(0[1-9]|1[0-2])",p.stem))
    if len(paths)!=108: raise RuntimeError(f"Expected 108 DEV/VAL M1 files, got {len(paths)}")
    chunks=[]; manifest=[]; duplicate_groups=0; duplicate_excess=0
    for p in paths:
        z=pd.read_csv(p,usecols=["time","open","high","low","close"])
        d=pd.DataFrame({"timestamp":pd.to_datetime(pd.to_numeric(z.time,errors="coerce"),unit="s",utc=True,errors="coerce")})
        for c in ("open","high","low","close"): d[c]=pd.to_numeric(z[c],errors="coerce")
        d=d.dropna().sort_values("timestamp",kind="stable")
        if not ((d.high>=d[["open","close","low"]].max(axis=1)) &
                (d.low<=d[["open","close","high"]].min(axis=1))).all():
            raise RuntimeError(f"Invalid OHLC envelope in {p.name}")
        chunks.append(d)
        manifest.append({"file":p.name,"rows":len(d),"sha256":sha256(p)})
    m=pd.concat(chunks,ignore_index=True).sort_values("timestamp",kind="stable").reset_index(drop=True)
    dup=m[m.timestamp.duplicated(keep=False)]
    for ts,g in dup.groupby("timestamp",sort=False):
        if len(g[["open","high","low","close"]].drop_duplicates())>1:
            raise RuntimeError(f"Conflicting cross-file duplicate at {ts}")
        duplicate_groups+=1; duplicate_excess+=len(g)-1
    m=m.drop_duplicates("timestamp",keep="first").reset_index(drop=True)
    if len(m)!=3211071: raise RuntimeError(f"M1 row count mismatch: {len(m)}")
    if m.timestamp.min()!=pd.Timestamp("2016-01-01 02:00:00",tz="UTC"): raise RuntimeError("Unexpected M1 start")
    if m.timestamp.max()!=pd.Timestamp("2024-12-31 21:59:00",tz="UTC"): raise RuntimeError("Unexpected M1 end")
    return m,manifest,{"duplicate_groups":duplicate_groups,"duplicate_excess_rows":duplicate_excess}

def resample_tf(m1, rule, expected_n):
    d=m1.set_index("timestamp").resample(rule,label="left",closed="left").agg(
        open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),n=("close","count"))
    d=d[d.n==expected_n].dropna(subset=["open","high","low","close"]).reset_index()
    return d[["timestamp","open","high","low","close"]]

def stop_from_anchor(anchor, side, atr_value, buffer_atr=0.25):
    if side not in (-1, 1) or not np.isfinite(atr_value) or atr_value <= 0 or buffer_atr < 0:
        raise ValueError("Invalid stop inputs")
    return float(anchor - side * buffer_atr * atr_value)

def atr_sma14(bars):
    h=bars.high.to_numpy(float); l=bars.low.to_numpy(float); c=bars.close.to_numpy(float)
    pc=np.r_[np.nan,c[:-1]]
    tr=np.maximum(h-l,np.maximum(np.abs(h-pc),np.abs(l-pc)))
    return pd.Series(tr).rolling(14,min_periods=14).mean().to_numpy(float)

def metrics(trades):
    if not trades: return {"trades":0,"win_rate":None,"expectancy_R":None,"PF":None,"total_R":0.0,"max_DD_R":0.0}
    r=np.asarray([float(x["R"]) for x in trades]); wins=r[r>0].sum(); losses=-r[r<0].sum()
    eq=np.cumsum(r); dd=eq-np.maximum.accumulate(np.r_[0.0,eq])[1:]
    return {"trades":len(r),"win_rate":float((r>0).mean()),"expectancy_R":float(r.mean()),
            "PF":float(wins/losses) if losses else None,"total_R":float(r.sum()),
            "max_DD_R":float(dd.min())}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-dir",required=True,type=Path)
    ap.add_argument("--chains",required=True,type=Path)
    ap.add_argument("--anchors",required=True,type=Path)
    ap.add_argument("--archive-sha256",required=True)
    ap.add_argument("--out",required=True,type=Path)
    a=ap.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    if a.archive_sha256!=ARCHIVE_SHA: raise RuntimeError("Source archive SHA mismatch")
    if sha256(a.chains)!=FROZEN_SHA: raise RuntimeError("Frozen 767-chain SHA mismatch")
    chains=pd.read_csv(a.chains)
    if len(chains)!=767 or chains.candidate_id.duplicated().any(): raise RuntimeError("Frozen universe identity failure")
    if chains.split.value_counts().to_dict()!=EXPECTED_SPLITS: raise RuntimeError("Frozen split count failure")
    chains["m1_breakout_time"]=pd.to_datetime(chains.m1_breakout_time,utc=True,errors="coerce")
    chains["entry_time"]=pd.to_datetime(chains.entry_time,utc=True,errors="coerce")
    if chains[["m1_breakout_time","entry_time"]].isna().any().any(): raise RuntimeError("Invalid frozen trigger/entry time")
    if not (chains.entry_time==chains.m1_breakout_time+pd.Timedelta(minutes=1)).all():
        raise RuntimeError("Frozen entry is not next M1 open")
    if (chains.entry_time>=pd.Timestamp("2025-01-01",tz="UTC")).any(): raise RuntimeError("Lockbox contamination")

    anchors=pd.read_csv(a.anchors)
    if len(anchors)!=767 or anchors.row_id.tolist()!=list(range(767)): raise RuntimeError("Anchor table row/order mismatch")
    if not np.array_equal(anchors.row_id.to_numpy(),np.arange(767)): raise RuntimeError("Anchor IDs not contiguous")
    if not np.array_equal(chains.direction.astype(str).to_numpy(), anchors.get("direction",chains.direction).astype(str).to_numpy()):
        raise RuntimeError("Anchor direction mismatch")

    m1,manifest,dups=load_m1(a.m1_dir)
    tfs={"M1":m1}
    for tf,(rule,n) in TF_RULES.items(): tfs[tf]=resample_tf(m1,rule,n)
    expected_counts={"M1":3211071,"M5":640570,"M30":104711}
    for tf,n in expected_counts.items():
        if len(tfs[tf])!=n: raise RuntimeError(f"{tf} bar count mismatch: {len(tfs[tf])} != {n}")
    atrs={tf:atr_sma14(df) for tf,df in tfs.items()}
    idxs={tf:pd.Index(df.timestamp) for tf,df in tfs.items()}
    m1_index=pd.Index(m1.timestamp); m1_open=m1.open.to_numpy(float)

    # Map each fixed chain to its TF-specific structural extreme and event-time ATR.
    signal_rows=[]; eligibility=[]
    for i,c in chains.iterrows():
        ar=anchors.iloc[i]
        trigger=pd.Timestamp(c.m1_breakout_time)
        entry_time=pd.Timestamp(c.entry_time)
        entry_i=int(m1_index.searchsorted(entry_time,side="left"))
        if entry_i<len(m1):
            actual_entry_time=m1.timestamp.iloc[entry_i]
            entry_delay=(actual_entry_time-entry_time).total_seconds()
        else:
            actual_entry_time=None; entry_delay=float("inf")
        entry_available=entry_i<len(m1) and 0<=entry_delay<=180
        entry=float(m1_open[entry_i]) if entry_available else np.nan
        side=1 if c.direction=="LONG" else -1
        m1_trigger_i=m1_index.get_indexer([trigger])[0]
        if m1_trigger_i<0: raise RuntimeError(f"M1 trigger bar missing for frozen chain row {i}: {trigger}")
        atr_m1_at_trigger=float(atrs["M1"][m1_trigger_i])
        for tf in ("M1","M5","M30"):
            breakout=pd.to_datetime(ar[f"{tf}_breakout"],utc=True,errors="coerce")
            anchor=float(ar[f"{tf}_anchor"])
            if pd.isna(breakout) or breakout>trigger: raise RuntimeError(f"{tf} anchor is not known by M1 trigger for row {i}")
            ix=idxs[tf].get_indexer([breakout])[0]
            if ix<0: raise RuntimeError(f"{tf} breakout bar missing for frozen chain row {i}: {breakout}")
            av=float(atrs[tf][ix])
            if not np.isfinite(av) or av<=0: raise RuntimeError(f"Invalid {tf} event-time ATR at {breakout}")
            stop=stop_from_anchor(anchor,side,av,0.25)
            risk=side*(entry-stop) if entry_available else np.nan
            if not entry_available: status="NO_ENTRY_WITHIN_180S"
            elif not np.isfinite(risk) or risk<=0: status="WRONG_SIDE"
            elif risk/av<0.5: status="BELOW_MIN_OWN_TF_ATR"
            elif risk/av>2.0: status="ABOVE_MAX_OWN_TF_ATR"
            else: status="ELIGIBLE"
            eligibility.append({"row_id":i,"candidate_id":c.candidate_id,"split":c.split,"direction":c.direction,
                "stop_tf":tf,"anchor_price":anchor,"anchor_breakout_time":str(breakout),"atr_tf_event":av,
                "expected_entry_time":str(entry_time),"actual_entry_time":str(actual_entry_time) if actual_entry_time is not None else None,
                "entry_delay_seconds":entry_delay,"entry_price":entry,"stop_price":stop,"risk_price":risk,
                "risk_atr_own_tf":risk/av if entry_available else np.nan,
                "risk_atr_m1":risk/atr_m1_at_trigger if entry_available and np.isfinite(atr_m1_at_trigger) and atr_m1_at_trigger>0 else np.nan,
                "eligibility":status})
            signal_rows.append({"candidate_id":c.candidate_id,"split":c.split,"direction":c.direction,
                "breakout_time":trigger,"timeframe":"M1","pivot_prices":str(anchor),"atr":av,
                "stop_tf":tf,"anchor_price":anchor,"atr_tf_event":av,"entry_time_expected":entry_time})
    elig=pd.DataFrame(eligibility); sig=pd.DataFrame(signal_rows)
    if len(sig)!=2301 or len(elig)!=2301: raise RuntimeError("Expected 767 x 3 stop variants")
    elig.to_csv(a.out/"stop_anchor_eligibility.csv",index=False)

    all_trades=[]; all_skips=[]; summaries=[]
    for tf in ("M1","M5","M30"):
        for split in ("DEV","VAL"):
            subset=sig[(sig.stop_tf==tf)&(sig.split==split)].copy()
            for tp in (1.0,2.0,3.0):
                cfg=PortfolioConfig(buffer_atr=0.25,tp_r=tp,max_hold_m1_bars=240,
                    max_trades_per_ny_day=2,daily_stop_r=-2.0,entry_delay_seconds=180,
                    close_hour_ny=16,min_stop_atr=0.5,max_stop_atr=2.0)
                trades,skips=simulate_portfolio(subset,m1,cfg)
                for x in trades:
                    x.update({"split":split,"stop_tf":tf,"tp_r":tp})
                    all_trades.append(x)
                for x in skips:
                    x.update({"split":split,"stop_tf":tf,"tp_r":tp})
                    all_skips.append(x)
                sums=metrics(trades)
                sums.update({"split":split,"stop_tf":tf,"tp_r":tp,"input_signals":len(subset),
                    "pre_portfolio_eligible":int((elig[(elig.stop_tf==tf)&(elig.split==split)].eligibility=="ELIGIBLE").sum()),
                    "skipped_signals":len(skips)})
                summaries.append(sums)
    trades_df=pd.DataFrame(all_trades); skips_df=pd.DataFrame(all_skips)
    trades_df.to_csv(a.out/"portfolio_trades.csv",index=False)
    skips_df.to_csv(a.out/"portfolio_skips.csv",index=False)
    pd.DataFrame(summaries).to_csv(a.out/"portfolio_summary.csv",index=False)

    audit={"status":"COMPLETED_CONTROLLED_STOP_ANCHOR_REPLAY","symbol":"LiteFinance XAUUSD_l",
      "source_archive_sha256":ARCHIVE_SHA,"source_months":len(manifest),"m1_rows":len(m1),
      "timeframe_rows":{k:len(v) for k,v in tfs.items()},"cross_month_duplicate_audit":dups,
      "frozen_chain_sha256":FROZEN_SHA,"frozen_chain_rows":len(chains),"split_counts":EXPECTED_SPLITS,
      "selected_event_anchor_rows":len(anchors),"selected_source_event_count":1371,
      "classic_events_artifact_id":CLASSIC_EVENTS_ARTIFACT_ID,"classic_events_artifact_sha256":CLASSIC_EVENTS_ARTIFACT_SHA256,
      "compact_anchor_input_sha256":sha256(a.anchors),"stop_variants": ["M1","M5","M30"],
      "stop_contract":"TF-specific structural extreme from the corresponding confluence event, buffered by 0.25 x ATR(14) of that same timeframe sampled at that event's breakout-bar close; eligibility 0.5-2.0 of the same TF ATR.",
      "entry_contract":"All variants use the unchanged frozen M1 breakout and next M1 open entry.",
      "portfolio_contract":"Each stop variant is replayed independently per split; one global position; max 2 trades per NY day; daily stop -2R; 16:00 NY exit; max hold 240 M1 bars; stop-first and gap-aware BID OHLC.",
      "atr_definition":"SMA(14) of True Range, no backfill; event-time ATR sampled on the timeframe breakout candle close.",
      "lockbox_2025_plus_used":False,"bid_only":True,"ask_reconstructed":False,
      "spread_slippage_commission_swap_modelled":False,"profitability_claim":False,
      "limitations":["BID-only OHLC; no ASK, spread, slippage, commissions, swap or tick path.",
       "No partial exits or broker-specific execution; results are research proxies.",
       "VAL remains descriptive and is not used to select a preferred stop or TP.",
       "No nested walk-forward, bootstrap confidence intervals, DSR, PBO, WFE or multiple-testing correction.",
       "Risk is expressed in R; 0.5% position sizing and account-currency conversion are not applied."]}
    (a.out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (a.out/"README.md").write_text("Controlled M1/M5/M30 protective swing-stop comparison on the frozen 767 Plan B chains. Each stop uses the matching timeframe's event-time ATR. BID-only research proxy; not a validated profitable strategy.\n",encoding="utf-8")
    print(json.dumps({"status":audit["status"],"m1_rows":len(m1),"timeframe_rows":audit["timeframe_rows"],
      "duplicate_audit":dups,"summary":summaries},indent=2))
if __name__=="__main__": main()

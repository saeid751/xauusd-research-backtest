#!/usr/bin/env python3
"""Plan A: independent, hypothesis-driven XAUUSD event study.

This is a screening stage, not a profitability-certified execution backtest.
It uses only LiteFinance XAUUSD_l BID M1 OHLC, derives UTC bars without
forward filling, freezes hypotheses before VAL, and excludes 2025+ lockbox.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd

SPLITS = {"DEV": ("2016-01-01", "2023-01-01"), "VAL": ("2023-01-01", "2025-01-01")}
TF_RULES = {"M1": None, "M5": "5min", "M15": "15min", "H1": "1h"}

def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def load_source(source: Path) -> tuple[pd.DataFrame, dict]:
    frames=[]; manifest=[]
    for y in range(2016,2025):
        for m in range(1,13):
            p=source/f"M1_{y}_{m:02d}.csv"
            if not p.is_file(): raise ValueError(f"SOURCE_MONTH_MISSING:{p.name}")
            d=pd.read_csv(p)
            needed={"time","open","high","low","close"}
            if not needed.issubset(d.columns): raise ValueError(f"MISSING_COLUMNS:{p.name}")
            t=pd.to_numeric(d.time,errors="coerce")
            if t.isna().any(): raise ValueError(f"INVALID_TIME:{p.name}")
            d["timestamp"]=pd.to_datetime(t,unit="s",utc=True)
            for c in ("open","high","low","close"): d[c]=pd.to_numeric(d[c],errors="coerce")
            if not np.isfinite(d[["open","high","low","close"]].to_numpy(float)).all(): raise ValueError(f"NONFINITE:{p.name}")
            valid=(d.high>=d[["open","close","low"]].max(axis=1))&(d.low<=d[["open","close","high"]].min(axis=1))
            if not valid.all(): raise ValueError(f"INVALID_OHLC:{p.name}")
            if d.timestamp.duplicated().any() or not d.timestamp.is_monotonic_increasing: raise ValueError(f"BAD_ORDER_OR_DUPLICATES:{p.name}")
            frames.append(d[["timestamp","open","high","low","close"]])
            manifest.append({"file":p.name,"rows":len(d),"sha256":sha256(p),"first":d.timestamp.iloc[0].isoformat(),"last":d.timestamp.iloc[-1].isoformat()})
    x=pd.concat(frames,ignore_index=True).sort_values("timestamp")
    dup=x.duplicated("timestamp",keep=False)
    conflict=0; removed=0
    if dup.any():
        for _,g in x.loc[dup].groupby("timestamp"):
            if len(g)>1 and len(g[["open","high","low","close"]].drop_duplicates())>1: conflict+=1
        if conflict: raise ValueError(f"CONFLICTING_CROSS_MONTH_DUPLICATES:{conflict}")
        before=len(x); x=x.drop_duplicates("timestamp",keep="first"); removed=before-len(x)
    if x.timestamp.duplicated().any(): raise ValueError("DUPLICATES_REMAIN")
    x=x.set_index("timestamp").sort_index()
    return x,{"months":len(manifest),"rows_after_identical_dedup":len(x),"identical_cross_month_rows_removed":removed,"conflicting_duplicate_groups":conflict,"files":manifest}

def resample(x: pd.DataFrame, rule: str|None) -> pd.DataFrame:
    if rule is None: return x.copy()
    # Keep only complete buckets with every expected observed M1 row.
    # Never manufacture missing minutes or treat partial buckets as full candles.
    expected = int(pd.Timedelta(rule) / pd.Timedelta(minutes=1))
    grouped = x.resample(rule,origin="epoch",label="left",closed="left")
    out = grouped.agg({"open":"first","high":"max","low":"min","close":"last"})
    observed = grouped["close"].count()
    return out.loc[observed == expected].dropna()

def build_signals(d: pd.DataFrame) -> dict[str,pd.Series]:
    c,h,l,o=d.close,d.high,d.low,d.open
    prev_hi=h.rolling(20,min_periods=20).max().shift(1)
    prev_lo=l.rolling(20,min_periods=20).min().shift(1)
    ema20=c.ewm(span=20,adjust=False,min_periods=20).mean()
    ema50=c.ewm(span=50,adjust=False,min_periods=50).mean()
    mean=c.rolling(20,min_periods=20).mean()
    sd=c.rolling(20,min_periods=20).std(ddof=0).replace(0,np.nan)
    z=(c-mean)/sd
    tr=pd.concat([(h-l),(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    # Causal order-block retest: a displacement closes beyond the prior 20-bar
    # extreme with body >= 1.5 ATR; zone is the last opposite candle in prior 5 bars.
    # A later first retest that closes beyond the zone in displacement direction signals.
    ob=np.zeros(len(d),dtype=np.int8)
    oo=o.to_numpy(float); cc=c.to_numpy(float); hh=h.to_numpy(float); ll=l.to_numpy(float)
    aa=atr.shift(1).to_numpy(float); ph=prev_hi.to_numpy(float); pl=prev_lo.to_numpy(float)
    ob_zones=[]
    for i in range(len(d)):
        ob_zones=[zone for zone in ob_zones if i<=zone["expiry"] and not zone["used"]]
        long_hit=False; short_hit=False
        for zone in ob_zones:
            if i<=zone["born"]: continue
            touched=(ll[i]<=zone["high"] and hh[i]>=zone["low"])
            if not touched: continue
            if zone["direction"]==1 and cc[i]>zone["high"] and cc[i]>oo[i]:
                long_hit=True; zone["used"]=True
            elif zone["direction"]==-1 and cc[i]<zone["low"] and cc[i]<oo[i]:
                short_hit=True; zone["used"]=True
        if long_hit != short_hit: ob[i]=1 if long_hit else -1
        if not np.isfinite(aa[i]) or aa[i]<=0: continue
        bull=np.isfinite(ph[i]) and cc[i]>ph[i] and cc[i]>oo[i] and (cc[i]-oo[i])>=1.5*aa[i]
        bear=np.isfinite(pl[i]) and cc[i]<pl[i] and cc[i]<oo[i] and (oo[i]-cc[i])>=1.5*aa[i]
        if bull or bear:
            direction=1 if bull else -1
            opposite=[k for k in range(max(0,i-5),i) if (cc[k]<oo[k] if direction==1 else cc[k]>oo[k])]
            if opposite:
                k=opposite[-1]
                ob_zones.append({"direction":direction,"low":ll[k],"high":hh[k],"born":i,"expiry":i+20,"used":False})
    # Two additional causal classical price-action hypotheses.
    prev_o=o.shift(1); prev_c=c.shift(1)
    bull_engulf=(c>o)&(prev_c<prev_o)&(o<=prev_c)&(c>=prev_o)
    bear_engulf=(c<o)&(prev_c>prev_o)&(o>=prev_c)&(c<=prev_o)
    inside=(h.shift(1)<h.shift(2))&(l.shift(1)>l.shift(2))
    inside_break_up=inside&(c>h.shift(2))
    inside_break_down=inside&(c<l.shift(2))
    # Additional independently named price-action hypotheses.
    body=(c-o).abs()
    bar_range=(h-l).replace(0,np.nan)
    lower_wick=pd.concat([o,c],axis=1).min(axis=1)-l
    upper_wick=h-pd.concat([o,c],axis=1).max(axis=1)
    bull_pin=(lower_wick>=2.0*body)&(upper_wick<=0.75*body)&(c>=l+0.70*bar_range)&(bar_range>=0.8*atr)
    bear_pin=(upper_wick>=2.0*body)&(lower_wick<=0.75*body)&(c<=l+0.30*bar_range)&(bar_range>=0.8*atr)
    mother_hi=h.shift(2); mother_lo=l.shift(2)
    inside_prev=(h.shift(1)<mother_hi)&(l.shift(1)>mother_lo)
    bull_fakey=inside_prev&(l<mother_lo)&(c>mother_lo)&(c>o)
    bear_fakey=inside_prev&(h>mother_hi)&(c<mother_hi)&(c<o)
    path20=c.diff().abs().rolling(20,min_periods=20).sum().replace(0,np.nan)
    efficiency20=(c-c.shift(20)).abs()/path20
    spring=(l<prev_lo)&(c>prev_lo)&(efficiency20<0.25)
    upthrust=(h>prev_hi)&(c<prev_hi)&(efficiency20<0.25)
    recent_long_test=((l<=ema20)&(c>=ema20)).rolling(4,min_periods=1).max().astype(bool)
    recent_short_test=((h>=ema20)&(c<=ema20)).rolling(4,min_periods=1).max().astype(bool)
    ytc_long=(ema20>ema50)&(c>ema50)&recent_long_test&(c>h.shift(1))&(c>o)
    ytc_short=(ema20<ema50)&(c<ema50)&recent_short_test&(c<l.shift(1))&(c<o)
    two_leg_down=sum((c.shift(k)<c.shift(k+1)).astype(int) for k in range(1,5))>=2
    two_leg_up=sum((c.shift(k)>c.shift(k+1)).astype(int) for k in range(1,5))>=2
    mack_h2=(ema20>ema50)&two_leg_down&(c>h.shift(1))&(c>o)
    mack_l2=(ema20<ema50)&two_leg_up&(c<l.shift(1))&(c<o)
    break_up=(c>prev_hi)&(c>o); break_dn=(c<prev_lo)&(c<o)
    recent_up=break_up.shift(1).rolling(5,min_periods=1).max().fillna(0).astype(bool)
    recent_dn=break_dn.shift(1).rolling(5,min_periods=1).max().fillna(0).astype(bool)
    last_up_level=prev_hi.where(break_up).ffill().shift(1)
    last_dn_level=prev_lo.where(break_dn).ffill().shift(1)
    sr_long=recent_up&(l<=last_up_level+0.15*atr)&(c>last_up_level)&(c>o)
    sr_short=recent_dn&(h>=last_dn_level-0.15*atr)&(c<last_dn_level)&(c<o)
    fvg_up=(l>h.shift(2))&((c.shift(1)-o.shift(1))>=atr.shift(2))
    fvg_dn=(h<l.shift(2))&((o.shift(1)-c.shift(1))>=atr.shift(2))
    choch_up=(c>prev_hi)&(ema20<ema50)
    choch_dn=(c<prev_lo)&(ema20>ema50)
    # Bob Volman M1 proxies: first break after an impulse/pullback, and tipping-point compression.
    impulse_up=(c.shift(3)-c.shift(6))>=1.2*atr.shift(6)
    impulse_dn=(c.shift(6)-c.shift(3))>=1.2*atr.shift(6)
    pullback_down=(c.shift(1)<c.shift(2))&(c.shift(2)<c.shift(3))
    pullback_up=(c.shift(1)>c.shift(2))&(c.shift(2)>c.shift(3))
    volman_fb_long=(ema20>ema50)&impulse_up&pullback_down&(c>h.shift(1))&(c>o)
    volman_fb_short=(ema20<ema50)&impulse_dn&pullback_up&(c<l.shift(1))&(c<o)
    cluster_hi=h.shift(1).rolling(6,min_periods=6).max()-h.shift(1).rolling(6,min_periods=6).min()
    cluster_lo=l.shift(1).rolling(6,min_periods=6).max()-l.shift(1).rolling(6,min_periods=6).min()
    rising_floor=l.shift(1)>l.shift(6)
    falling_ceiling=h.shift(1)<h.shift(6)
    volman_tip_long=(cluster_hi<=0.25*atr)&rising_floor&(c>prev_hi)&(c>o)
    volman_tip_short=(cluster_lo<=0.25*atr)&falling_ceiling&(c<prev_lo)&(c<o)
    # The Strat bar types are defined only by the current range versus the previous bar.
    strat_1=(h<=h.shift(1))&(l>=l.shift(1))
    strat_2u=(h>h.shift(1))&(l>=l.shift(1))
    strat_2d=(l<l.shift(1))&(h<=h.shift(1))
    strat_3=(h>h.shift(1))&(l<l.shift(1))
    strat_212_cont_long=strat_2u.shift(2)&strat_1.shift(1)&strat_2u
    strat_212_cont_short=strat_2d.shift(2)&strat_1.shift(1)&strat_2d
    strat_212_rev_long=strat_2d.shift(2)&strat_1.shift(1)&strat_2u
    strat_212_rev_short=strat_2u.shift(2)&strat_1.shift(1)&strat_2d
    strat_312_long=strat_3.shift(2)&strat_1.shift(1)&strat_2u
    strat_312_short=strat_3.shift(2)&strat_1.shift(1)&strat_2d
    strat_122_long=strat_1.shift(2)&strat_2d.shift(1)&strat_2u
    strat_122_short=strat_1.shift(2)&strat_2u.shift(1)&strat_2d    # All signals are known only after the current bar closes.
    return {
      "market_structure_break": pd.Series(np.select([c>prev_hi,c<prev_lo],[1,-1],default=0),index=d.index),
      "liquidity_sweep_reversal": pd.Series(np.select([(l<prev_lo)&(c>prev_lo),(h>prev_hi)&(c<prev_hi)],[1,-1],default=0),index=d.index),
      "trend_pullback": pd.Series(np.select([(c>ema50)&(l<=ema20)&(c>ema20),(c<ema50)&(h>=ema20)&(c<ema20)],[1,-1],default=0),index=d.index),
      "mean_reversion_z2": pd.Series(np.select([z<=-2,z>=2],[1,-1],default=0),index=d.index),
      "fvg_continuation": pd.Series(np.select([l>h.shift(2),h<l.shift(2)],[1,-1],default=0),index=d.index),
      "volatility_expansion": pd.Series(np.select([(tr>atr*1.5)&(c>o),(tr>atr*1.5)&(c<o)],[1,-1],default=0),index=d.index),
      "engulfing_reversal": pd.Series(np.select([bull_engulf,bear_engulf],[1,-1],default=0),index=d.index),
      "inside_bar_breakout": pd.Series(np.select([inside_break_up,inside_break_down],[1,-1],default=0),index=d.index),
      "order_block_retest": pd.Series(ob,index=d.index),
      "nial_fuller_pin_bar": pd.Series(np.select([bull_pin,bear_pin],[1,-1],default=0),index=d.index),
      "nial_fuller_fakey": pd.Series(np.select([bull_fakey,bear_fakey],[1,-1],default=0),index=d.index),
      "wyckoff_spring_upthrust_proxy": pd.Series(np.select([spring,upthrust],[1,-1],default=0),index=d.index),
      "ytc_trend_pullback": pd.Series(np.select([ytc_long,ytc_short],[1,-1],default=0),index=d.index),
      "mack_second_entry_proxy": pd.Series(np.select([mack_h2,mack_l2],[1,-1],default=0),index=d.index),
      "support_resistance_break_retest": pd.Series(np.select([sr_long,sr_short],[1,-1],default=0),index=d.index),
      "ict_displacement_fvg": pd.Series(np.select([fvg_up,fvg_dn],[1,-1],default=0),index=d.index),
      "smc_choch_proxy": pd.Series(np.select([choch_up,choch_dn],[1,-1],default=0),index=d.index),
      "volman_first_break_m1_proxy": pd.Series(np.select([volman_fb_long,volman_fb_short],[1,-1],default=0),index=d.index),
      "volman_tipping_point_m1_proxy": pd.Series(np.select([volman_tip_long,volman_tip_short],[1,-1],default=0),index=d.index),
      "strat_212_continuation": pd.Series(np.select([strat_212_cont_long,strat_212_cont_short],[1,-1],default=0),index=d.index),
      "strat_212_reversal": pd.Series(np.select([strat_212_rev_long,strat_212_rev_short],[1,-1],default=0),index=d.index),
      "strat_312": pd.Series(np.select([strat_312_long,strat_312_short],[1,-1],default=0),index=d.index),
      "strat_122_revstrat": pd.Series(np.select([strat_122_long,strat_122_short],[1,-1],default=0),index=d.index),
    }

def session_bucket_mask(entry_time: pd.Series, bucket: str) -> pd.Series:
    # Convert UTC entry timestamps to America/New_York so EST/EDT transitions are handled.
    et=pd.to_datetime(entry_time,utc=True).dt.tz_convert("America/New_York")
    mins=et.dt.hour*60+et.dt.minute
    london=(mins>=120)&(mins<300)       # 02:00–05:00 New York local time
    ny_am=(mins>=420)&(mins<600)         # 07:00–10:00 New York local time
    if bucket=="LONDON": return london
    if bucket=="NY_AM": return ny_am
    if bucket=="OTHER": return ~(london|ny_am)
    raise ValueError(f"UNKNOWN_SESSION_BUCKET:{bucket}")

def event_metrics(d: pd.DataFrame, sig: pd.Series, split: str, tf: str, family: str, session_bucket: str|None=None) -> list[dict]:
    start,end=SPLITS[split]
    mask=(d.index>=pd.Timestamp(start,tz="UTC"))&(d.index<pd.Timestamp(end,tz="UTC"))
    # Entry is the next observed bar open; horizon H exits at the close of the Hth
    # observed bar after entry (index i+H, where i is the signal bar).
    entry=d.open.shift(-1)
    entry_time=pd.Series(d.index,index=d.index).shift(-1)
    rows=[]
    split_start=pd.Timestamp(start,tz="UTC")
    split_end=pd.Timestamp(end,tz="UTC")
    for horizon in (5,10,20):
        exit_close=d.close.shift(-horizon)
        exit_time=pd.Series(d.index,index=d.index).shift(-horizon)
        ret=(exit_close-entry)/entry
        # Both entry and exit must remain within this split; never consume the next split.
        in_split=(entry_time>=split_start)&(entry_time<split_end)&(exit_time>=split_start)&(exit_time<split_end)
        active=mask & in_split & (sig!=0) & entry.notna() & exit_close.notna() & ret.notna()
        if session_bucket is not None: active=active & session_bucket_mask(entry_time,session_bucket)
        signed=ret*sig
        v=signed.loc[active]
        rows.append({"split":split,"timeframe":tf,"family":family,"session_bucket":session_bucket or "ALL","horizon_bars":horizon,
          "events":int(len(v)),"long_events":int((sig.loc[active]==1).sum()),"short_events":int((sig.loc[active]==-1).sum()),
          "mean_signed_return":float(v.mean()) if len(v) else None,
          "median_signed_return":float(v.median()) if len(v) else None,
          "win_rate":float((v>0).mean()) if len(v) else None,
          "std_signed_return":float(v.std(ddof=1)) if len(v)>1 else None,
          "overlap_warning":True,"execution_costs_included":False})
    return rows

def run(source: Path,out: Path) -> dict:
    out.mkdir(parents=True,exist_ok=True)
    m1,source_audit=load_source(source)
    all_rows=[]; session_rows=[]; coverage=[]
    for tf,rule in TF_RULES.items():
        d=resample(m1,rule)
        for split,(start,end) in SPLITS.items():
            n=int(((d.index>=pd.Timestamp(start,tz="UTC"))&(d.index<pd.Timestamp(end,tz="UTC"))).sum())
            coverage.append({"timeframe":tf,"split":split,"bars":n})
        for family,sig in build_signals(d).items():
            for split in SPLITS:
                all_rows.extend(event_metrics(d,sig,split,tf,family))
                for bucket in ("LONDON","NY_AM","OTHER"):
                    session_rows.extend(event_metrics(d,sig,split,tf,family,bucket))
    result=pd.DataFrame(all_rows)
    result.to_csv(out/"independent_hypothesis_results.csv",index=False)
    pd.DataFrame(session_rows).to_csv(out/"session_conditioned_results.csv",index=False)
    pd.DataFrame(coverage).to_csv(out/"timeframe_split_coverage.csv",index=False)
    # A hypothesis is retained for next-stage validation using DEV only: at least 100 DEV events
    # and positive DEV mean for the same TF/horizon. VAL is descriptive and never selects candidates.
    grouped=result.pivot_table(index=["timeframe","family","horizon_bars"],columns="split",values=["events","mean_signed_return"],aggfunc="first")
    candidates=[]
    for idx,row in grouped.iterrows():
        devn=row.get(("events","DEV"),0); valn=row.get(("events","VAL"),0)
        devm=row.get(("mean_signed_return","DEV"),np.nan); valm=row.get(("mean_signed_return","VAL"),np.nan)
        candidates.append({"timeframe":idx[0],"family":idx[1],"horizon_bars":idx[2],"dev_events":int(devn or 0),"val_events":int(valn or 0),
          "dev_mean":None if pd.isna(devm) else float(devm),"val_mean":None if pd.isna(valm) else float(valm),
          "screen_flag":bool(devn>=100 and devm>0)})
    pd.DataFrame(candidates).to_csv(out/"screen_flags_not_strategy_approval.csv",index=False)
    audit={"status":"COMPLETED_PLAN_A_INDEPENDENT_EVENT_SCREEN","symbol":"LiteFinance XAUUSD_l","side":"BID",
      "source_audit":source_audit,"splits":SPLITS,"timeframes":list(TF_RULES),"families":list(build_signals(resample(m1,"15min"))),
      "horizons_bars":[5,10,20],"session_buckets":{"LONDON":"02:00-05:00 America/New_York","NY_AM":"07:00-10:00 America/New_York","OTHER":"all remaining entry times"},"entry":"next observed bar open after signal bar closes","exit":"close of the horizon-th observed bar after entry; exact horizon alignment",
      "lockbox_2025_plus_used":False,"ask_available":False,"costs_modelled":False,"sl_tp_simulated":False,
      "multiple_testing_correction":False,"nested_walk_forward":False,
      "interpretation":"Independent hypothesis screening only. Candidate screen flags use DEV only; VAL is descriptive holdout and is never used for selection. Signals overlap; forward returns are not a portfolio backtest and cannot establish profitability.",
      "limitations":["BID-only OHLC; ASK/spread/slippage/commission/swap absent.","No intrabar stop/target path simulation.","Overlapping events are not independent observations.","No multiple-testing correction or nested walk-forward.","Further OB/FVG variants, full-data session-stratified evaluation, and sourced news-event exclusions remain future work."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# Plan A independent hypothesis screen\n\nBID-only event-study screening on LiteFinance XAUUSD_l. This is not a profitability claim or portfolio backtest. DEV=2016-2022, VAL=2023-2024; 2025+ lockbox excluded. See audit.json for limitations.\n",encoding="utf-8")
    return audit

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); audit=run(Path(a.source),Path(a.out))
    print(json.dumps({"status":audit["status"],"months":audit["source_audit"]["months"],"rows":audit["source_audit"]["rows_after_identical_dedup"]},indent=2))
if __name__=="__main__": main()

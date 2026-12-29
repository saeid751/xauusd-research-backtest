#!/usr/bin/env python3
"""Plan B v2: causal regime + setup + trigger discovery on LiteFinance XAUUSD_l.

Exploratory research only. Candidate rules are declared before VAL; ranking is DEV-only.
The source is single-quote OHLC, so this is not broker-execution proof.
"""
from __future__ import annotations
import argparse, hashlib, json, math, re
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

NY=ZoneInfo("America/New_York")
DEV_START=pd.Timestamp("2016-01-01",tz="UTC")
DEV_END=pd.Timestamp("2022-12-31 23:59:59",tz="UTC")
VAL_START=pd.Timestamp("2023-01-01",tz="UTC")
VAL_END=pd.Timestamp("2024-12-31 23:59:59",tz="UTC")
LOCKBOX_START=pd.Timestamp("2025-01-01",tz="UTC")
TP_RS=(1.0,2.0,3.0)
LOOKBACKS=(20,50)
FAMILIES=("SWEEP_RECLAIM","BREAKOUT_RETEST","COMPRESSION_EXPANSION","TREND_PULLBACK")
# Trend pullback has no breakout-range lookback parameter; keep one baseline
# instead of duplicating identical events under LB20 and LB50 labels.
FAMILY_LOOKBACKS={family:((20,) if family=="TREND_PULLBACK" else LOOKBACKS) for family in FAMILIES}
REGIMES=("ANY","TREND_ONLY","RANGE_ONLY")

def sha256_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()

def load_m1(root: Path):
    expected=[f"M1_{y}_{m:02d}.csv" for y in range(2016,2025) for m in range(1,13)]
    records=[]; frames=[]
    for name in expected:
        p=root/name
        if not p.is_file(): raise RuntimeError(f"SOURCE_MONTH_MISSING:{name}")
        d=pd.read_csv(p,usecols=["time","open","high","low","close"])
        ts=pd.to_datetime(pd.to_numeric(d.time,errors="coerce"),unit="s",utc=True,errors="coerce")
        x=pd.DataFrame({"timestamp":ts})
        for c in ("open","high","low","close"): x[c]=pd.to_numeric(d[c],errors="coerce")
        if x.isna().any().any(): raise RuntimeError(f"INVALID_DATA:{name}")
        if not ((x.high>=x[["open","close","low"]].max(axis=1))&(x.low<=x[["open","close","high"]].min(axis=1))).all():
            raise RuntimeError(f"INVALID_OHLC:{name}")
        if x.timestamp.duplicated().any() or not x.timestamp.is_monotonic_increasing:
            raise RuntimeError(f"DUPLICATE_OR_UNSORTED:{name}")
        records.append({"file":name,"rows":len(x),"sha256":sha256_file(p),
                        "first_utc":x.timestamp.iloc[0].isoformat(),"last_utc":x.timestamp.iloc[-1].isoformat()})
        frames.append(x)
    d=pd.concat(frames,ignore_index=True).sort_values("timestamp",kind="stable")
    dup=d[d.timestamp.duplicated(keep=False)]
    for stamp,g in dup.groupby("timestamp",sort=False):
        if len(g[["open","high","low","close"]].drop_duplicates())>1:
            raise RuntimeError(f"CONFLICTING_MONTH_BOUNDARY_DUPLICATE:{stamp}")
    d=d.drop_duplicates("timestamp",keep="first").reset_index(drop=True)
    if d.timestamp.min()<DEV_START or d.timestamp.max()>=LOCKBOX_START:
        raise RuntimeError("SOURCE_OUTSIDE_APPROVED_2016_2024_WINDOW")
    return d,records

def resample_ohlc(m1, rule, expected):
    base=m1.set_index("timestamp")
    a=base.resample(rule,label="left",closed="left").agg(
        open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),
        n=("close","count"),first_ts=("close",lambda x:x.index.min()),
        last_ts=("close",lambda x:x.index.max()))
    # Exact expected bar count and exact first/last minute prevent synthetic or partial bars.
    a=a[(a.n==expected)&(a.first_ts==a.index)&(a.last_ts==a.index+pd.Timedelta(minutes=expected-1))]
    return a.reset_index()[["timestamp","open","high","low","close"]]

def atr_series(df, period=14):
    prev=df.close.shift(1)
    tr=pd.concat([df.high-df.low,(df.high-prev).abs(),(df.low-prev).abs()],axis=1).max(axis=1)
    return tr.rolling(period,min_periods=period).mean()

def build_regime(m30):
    x=m30.copy()
    x["ema20"]=x.close.ewm(span=20,adjust=False,min_periods=20).mean()
    x["ema50"]=x.close.ewm(span=50,adjust=False,min_periods=50).mean()
    x["atr30"]=atr_series(x,14)
    x["spread_atr"]=(x.ema20-x.ema50).abs()/x.atr30.replace(0,np.nan)
    ready=x[["ema20","ema50","atr30","spread_atr"]].notna().all(axis=1)&(x.atr30>0)
    trend=np.where((x.ema20>x.ema50)&(x.ema20>x.ema20.shift(3)),1,
           np.where((x.ema20<x.ema50)&(x.ema20<x.ema20.shift(3)),-1,0))
    x["trend_dir"]=pd.Series(trend,index=x.index).where(ready,np.nan)
    x["regime"]=pd.Series(np.where(x.spread_atr>=0.25,"TREND","RANGE"),index=x.index).where(ready,None)
    # Regime is only knowable at M30 close.
    x["known_at"]=x.timestamp+pd.Timedelta(minutes=30)
    return x[["known_at","trend_dir","regime"]]

def make_events(m5,m30):
    x=m5.copy().reset_index(drop=True)
    x["atr5"]=atr_series(x,14)
    x["prior_high_20"]=x.high.rolling(20,min_periods=20).max().shift(1)
    x["prior_low_20"]=x.low.rolling(20,min_periods=20).min().shift(1)
    x["prior_high_50"]=x.high.rolling(50,min_periods=50).max().shift(1)
    x["prior_low_50"]=x.low.rolling(50,min_periods=50).min().shift(1)
    # A retest is a later bar after a prior close beyond the prior range.
    # This avoids inferring an intrabar high/low sequence from OHLC.
    x["prev_close"]=x.close.shift(1)
    x["prev_prior_high_20"]=x.prior_high_20.shift(1)
    x["prev_prior_low_20"]=x.prior_low_20.shift(1)
    x["prev_prior_high_50"]=x.prior_high_50.shift(1)
    x["prev_prior_low_50"]=x.prior_low_50.shift(1)
    x["range20"]=x.high.rolling(20,min_periods=20).max().shift(1)-x.low.rolling(20,min_periods=20).min().shift(1)
    x["range50"]=x.high.rolling(50,min_periods=50).max().shift(1)-x.low.rolling(50,min_periods=50).min().shift(1)
    x["range_ratio"]=x.range20/x.range50.replace(0,np.nan)
    # A compression threshold is estimated from trailing history only.
    x["compression_cut"]=x.range_ratio.rolling(200,min_periods=100).quantile(0.20).shift(1)
    x["ema20"]=x.close.ewm(span=20,adjust=False,min_periods=20).mean()
    x["ema50"]=x.close.ewm(span=50,adjust=False,min_periods=50).mean()
    x["known_at"]=x.timestamp+pd.Timedelta(minutes=5)
    reg=build_regime(m30)
    # backward as-of on known-at timestamps; no M30 candle that has not closed can enter.
    joined=pd.merge_asof(x.sort_values("known_at"),reg.sort_values("known_at"),
                         on="known_at",direction="backward",allow_exact_matches=True)
    rows=[]
    for i,r in joined.iterrows():
        if pd.isna(r.atr5) or r.atr5<=0 or pd.isna(r.trend_dir): continue
        for lb in LOOKBACKS:
            ph=r[f"prior_high_{lb}"]; pl=r[f"prior_low_{lb}"]
            if pd.isna(ph) or pd.isna(pl): continue
            candidates=[]
            if r.low<pl and r.close>pl:
                candidates.append(("SWEEP_RECLAIM","LONG",float(r.low),lb))
            if r.high>ph and r.close<ph:
                candidates.append(("SWEEP_RECLAIM","SHORT",float(r.high),lb))
            # Previous M5 candle closed outside its then-prior range;
            # this later candle retests that frozen boundary and closes back outside.
            pph=r[f"prev_prior_high_{lb}"]; ppl=r[f"prev_prior_low_{lb}"]
            if pd.notna(r.prev_close) and pd.notna(pph) and r.prev_close>pph and r.low<=pph and r.close>pph:
                candidates.append(("BREAKOUT_RETEST","LONG",float(r.low),lb))
            if pd.notna(r.prev_close) and pd.notna(ppl) and r.prev_close<ppl and r.high>=ppl and r.close<ppl:
                candidates.append(("BREAKOUT_RETEST","SHORT",float(r.high),lb))
            # Compression followed by close outside the prior range.
            if pd.notna(r.range_ratio) and pd.notna(r.compression_cut) and r.range_ratio<=r.compression_cut:
                if r.close>ph: candidates.append(("COMPRESSION_EXPANSION","LONG",float(r.low),lb))
                if r.close<pl: candidates.append(("COMPRESSION_EXPANSION","SHORT",float(r.high),lb))
            # Pullback to the M5 EMA in the direction of the M5 trend.
            # This family has no breakout-range lookback; emit once under LB20.
            if lb==20 and r.ema20>r.ema50 and r.low<=r.ema20 and r.close>r.ema20:
                candidates.append(("TREND_PULLBACK","LONG",float(r.low),lb))
            if lb==20 and r.ema20<r.ema50 and r.high>=r.ema20 and r.close<r.ema20:
                candidates.append(("TREND_PULLBACK","SHORT",float(r.high),lb))
            for family,side,anchor,lookback in candidates:
                direction=1 if side=="LONG" else -1
                trend_dir=int(r.trend_dir)
                regime=str(r.regime)
                for regime_filter in REGIMES:
                    if regime_filter=="TREND_ONLY" and (regime!="TREND" or trend_dir!=direction): continue
                    if regime_filter=="RANGE_ONLY" and regime!="RANGE": continue
                    rows.append({"signal_time":r.timestamp,"known_at":r.known_at,
                        "family":family,"lookback":lookback,"regime_filter":regime_filter,
                        "direction":side,"direction_sign":direction,"stop_anchor":anchor,
                        "setup_bar_high":float(r.high),"setup_bar_low":float(r.low),
                        "m30_regime":regime,"m30_trend_dir":trend_dir,
                        "m5_close":float(r.close)})
    return pd.DataFrame(rows)

def ny_session_ok(ts):
    local=ts.tz_convert(NY)
    h=local.hour+local.minute/60
    return (2<=h<5) or (7<=h<10)

def simulate(events,m1,tp_r):
    if events.empty: return []
    bars=m1.reset_index(drop=True)
    ts=bars.timestamp
    ts_np=ts.to_numpy(dtype="datetime64[ns]")
    op,hi,lo,cl=(bars[c].to_numpy(float) for c in ("open","high","low","close"))
    atr=(bars["atr14"] if "atr14" in bars.columns else atr_series(bars,14)).to_numpy(float)
    ordered=events.sort_values("known_at",kind="stable")
    trades=[]; skips=[]; last_exit=-1; day_count={}; day_r={}
    for _,ev in ordered.iterrows():
        entry_i=int(np.searchsorted(ts_np,np.datetime64(ev.known_at.tz_localize(None)),side="left"))
        if entry_i>=len(bars): skips.append("NO_ENTRY_BAR"); continue
        delay=(ts.iloc[entry_i]-ev.known_at).total_seconds()
        if delay<0 or delay>60 or ts.iloc[entry_i]!=ev.known_at:
            skips.append("NO_EXACT_NEXT_M1_OPEN"); continue
        if not ny_session_ok(ts.iloc[entry_i]): skips.append("OUTSIDE_LONDON_NY_WINDOWS"); continue
        if entry_i<=last_exit: skips.append("POSITION_OCCUPIED"); continue
        local=ts.iloc[entry_i].tz_convert(NY); day=local.date()
        if local.hour>=16: skips.append("AFTER_1600_NY"); continue
        if day_count.get(day,0)>=2: skips.append("DAILY_TRADE_CAP"); continue
        if day_r.get(day,0.0)<=-2.0: skips.append("DAILY_STOP"); continue
        atr_i=entry_i-1
        if atr_i<0 or not np.isfinite(atr[atr_i]) or atr[atr_i]<=0:
            skips.append("ATR_UNAVAILABLE"); continue
        entry=float(op[entry_i]); side=int(ev.direction_sign)
        stop=float(ev.stop_anchor)-side*0.10*atr[atr_i]
        risk=side*(entry-stop)
        if not np.isfinite(risk) or risk<=0: skips.append("STOP_WRONG_SIDE"); continue
        risk_atr=risk/atr[atr_i]
        if risk_atr<0.5 or risk_atr>2.0: skips.append("STOP_OUTSIDE_0.5_2_ATR"); continue
        target=entry+side*tp_r*risk
        exit_i=None; exit_price=None; reason=None
        end=min(len(bars),entry_i+240)
        for j in range(entry_i,end):
            local_j=ts.iloc[j].tz_convert(NY)
            if j>entry_i and (ts.iloc[j]-ts.iloc[j-1]).total_seconds()>60:
                exit_i=j-1; exit_price=float(cl[j-1]); reason="DATA_GAP_EXIT"; break
            if local_j.hour>=16:
                exit_i=j; exit_price=float(op[j]); reason="NY_1600_EXIT"; break
            stop_hit=lo[j]<=stop if side>0 else hi[j]>=stop
            target_hit=hi[j]>=target if side>0 else lo[j]<=target
            if stop_hit:
                exit_i=j; exit_price=float(min(op[j],stop) if side>0 else max(op[j],stop))
                reason="STOP_GAP" if (op[j]<stop if side>0 else op[j]>stop) else "STOP"; break
            if target_hit:
                exit_i=j; exit_price=float(max(op[j],target) if side>0 else min(op[j],target))
                reason="TARGET"; break
        if exit_i is None:
            exit_i=end-1
            if exit_i<entry_i: skips.append("EMPTY_HOLD"); continue
            exit_price=float(cl[exit_i]); reason="MAX_HOLD"
        realized=side*(exit_price-entry)/risk
        day_count[day]=day_count.get(day,0)+1; day_r[day]=day_r.get(day,0.0)+realized
        last_exit=exit_i
        trades.append({"entry_time":ts.iloc[entry_i].isoformat(),"exit_time":ts.iloc[exit_i].isoformat(),
            "direction":ev.direction,"family":ev.family,"lookback":int(ev.lookback),
            "regime_filter":ev.regime_filter,"entry":entry,"stop":stop,"target":target,
            "exit":exit_price,"R":float(realized),"exit_reason":reason,"ny_day":str(day)})
    return trades

def metrics(trades):
    r=np.asarray([x["R"] for x in trades],dtype=float)
    if not len(r): return {"trades":0,"win_rate":None,"expectancy_R":None,"profit_factor":None,
                           "net_R":0.0,"max_drawdown_R":0.0,"bootstrap_lcb_95_R":None}
    wins=r[r>0].sum(); losses=-r[r<0].sum()
    eq=np.r_[0,np.cumsum(r)]; dd=eq-np.maximum.accumulate(eq)
    rng=np.random.default_rng(20261229+len(r))
    # Moving-block bootstrap retains short-range dependence better than IID resampling.
    boots=[]
    if len(r)>=20:
        n=len(r); block=max(2,int(round(n**(1/3))))
        for _ in range(500):
            sample=[]
            while len(sample)<n:
                start=int(rng.integers(0,n))
                sample.extend(r[(start+np.arange(block))%n].tolist())
            boots.append(float(np.mean(sample[:n])))
        lcb=float(np.quantile(boots,0.05))
    else: lcb=None
    return {"trades":len(r),"win_rate":float(np.mean(r>0)),
            "expectancy_R":float(np.mean(r)),
            "profit_factor":float(wins/losses) if losses>0 else (None if wins==0 else float("inf")),
            "net_R":float(r.sum()),"max_drawdown_R":float(dd.min()),
            "bootstrap_lcb_95_R":lcb}

def run(root,out):
    m1,source_manifest=load_m1(root)
    # Cache the prior completed M1 ATR once; candidate simulations reuse it.
    m1["atr14"]=atr_series(m1,14)
    m5=resample_ohlc(m1,"5min",5); m30=resample_ohlc(m1,"30min",30)
    events=make_events(m5,m30)
    if events.empty: raise RuntimeError("NO_SETUP_EVENTS_GENERATED")
    events["split"]=np.where(events.known_at<=DEV_END,"DEV",
                      np.where((events.known_at>=VAL_START)&(events.known_at<=VAL_END),"VAL","EXCLUDED"))
    dev=events[events.split=="DEV"]; val=events[events.split=="VAL"]
    candidate_rows=[]; frozen=[]
    for family in FAMILIES:
      for lb in FAMILY_LOOKBACKS[family]:
       for regime in REGIMES:
        subdev=dev[(dev.family==family)&(dev.lookback==lb)&(dev.regime_filter==regime)]
        subval=val[(val.family==family)&(val.lookback==lb)&(val.regime_filter==regime)]
        for tp in TP_RS:
          tr=simulate(subdev,m1,tp); met=metrics(tr)
          years={}
          for year in range(2019,2023):
            yev=subdev[pd.to_datetime(subdev.known_at,utc=True).dt.year==year]
            years[str(year)]=metrics(simulate(yev,m1,tp))
          positive_years=sum(1 for v in years.values() if v["trades"]>=5 and v["expectancy_R"] is not None and v["expectancy_R"]>0)
          row={"candidate_id":f"{family}|LB{lb}|{regime}|TP{tp:g}R","family":family,"lookback":lb,
               "regime_filter":regime,"tp_r":tp,**met,"dev_positive_years_2019_2022":positive_years,
               "dev_yearly":json.dumps(years,sort_keys=True)}
          candidate_rows.append(row)
    cand=pd.DataFrame(candidate_rows)
    # Selection is DEV-only; VAL rows are never used to rank or alter a rule.
    eligible=cand[(cand.trades>=30)&(cand.expectancy_R>0)&
                  (cand.profit_factor.fillna(0)>1.0)&
                  (cand.bootstrap_lcb_95_R.notna())&
                  (cand.dev_positive_years_2019_2022>=2)].copy()
    eligible=eligible.sort_values(["bootstrap_lcb_95_R","expectancy_R","profit_factor"],ascending=False)
    frozen=eligible.head(10).candidate_id.tolist()
    val_rows=[]; dev_trade_rows=[]; val_trade_rows=[]
    val_year_rows=[]; val_side_rows=[]; cost_rows=[]
    for cid in frozen:
        row=cand[cand.candidate_id==cid].iloc[0]
        subdev=dev[(dev.family==row.family)&(dev.lookback==row.lookback)&(dev.regime_filter==row.regime_filter)]
        subval=val[(val.family==row.family)&(val.lookback==row.lookback)&(val.regime_filter==row.regime_filter)]
        dtr=simulate(subdev,m1,float(row.tp_r)); vtr=simulate(subval,m1,float(row.tp_r))
        for t in dtr: dev_trade_rows.append({"candidate_id":cid,**t})
        for t in vtr: val_trade_rows.append({"candidate_id":cid,**t})
        val_rows.append({"candidate_id":cid,**metrics(vtr)})
        for year in (2023,2024):
            yr=[t for t in vtr if pd.Timestamp(t["entry_time"]).year==year]
            val_year_rows.append({"candidate_id":cid,"year":year,**metrics(yr)})
        for side in ("LONG","SHORT"):
            sd=[t for t in vtr if t["direction"]==side]
            val_side_rows.append({"candidate_id":cid,"direction":side,**metrics(sd)})
        # Hypothetical per-trade friction stress, not a claim about actual broker costs.
        for cost_r in (0.02,0.05,0.10):
            adjusted=[{**t,"R":float(t["R"])-cost_r} for t in vtr]
            cost_rows.append({"candidate_id":cid,"hypothetical_cost_R_per_trade":cost_r,**metrics(adjusted)})
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    cand.to_csv(out/"dev_candidate_metrics.csv",index=False)
    pd.DataFrame(val_rows).to_csv(out/"frozen_val_metrics.csv",index=False)
    pd.DataFrame(dev_trade_rows).to_csv(out/"frozen_dev_trades.csv",index=False)
    pd.DataFrame(val_trade_rows).to_csv(out/"frozen_val_trades.csv",index=False)
    pd.DataFrame(val_year_rows).to_csv(out/"frozen_val_yearly_metrics.csv",index=False)
    pd.DataFrame(val_side_rows).to_csv(out/"frozen_val_side_metrics.csv",index=False)
    pd.DataFrame(cost_rows).to_csv(out/"frozen_val_cost_stress.csv",index=False)
    events.to_csv(out/"signal_event_inventory.csv",index=False)
    audit={"status":"COMPLETED","symbol":"LiteFinance XAUUSD_l",
      "source_months":len(source_manifest),"source_manifest":source_manifest,
      "M1_rows":len(m1),"first_utc":m1.timestamp.min().isoformat(),"last_utc":m1.timestamp.max().isoformat(),
      "M5_rows":len(m5),"M30_rows":len(m30),"events":len(events),
      "split_event_counts":events.split.value_counts().to_dict(),
      "candidate_universe":len(cand),"unique_candidate_ids":int(cand.candidate_id.nunique()),
      "duplicate_candidate_ids":int(len(cand)-cand.candidate_id.nunique()),"frozen_dev_selected":frozen,
      "DEV":"2016-01-01 through 2022-12-31","VAL":"2023-01-01 through 2024-12-31",
      "LOCKBOX":"2025-01 onward excluded and not loaded",
      "predeclared_families":list(FAMILIES),"lookbacks":list(LOOKBACKS),
      "regime_filters":list(REGIMES),"tp_variants":list(TP_RS),
      "execution":{"entry":"exact M1 open at M5 close timestamp; no delayed entry",
        "sessions":"02:00-05:00 and 07:00-10:00 America/New_York",
        "stop":"setup structural anchor +/- 0.10 prior M1 ATR; risk distance 0.5-2.0 prior M1 ATR",
        "risk":"1R normalized per trade; account sizing equivalent to fixed fractional risk not calculated in cash currency",
        "max_positions":1,"max_trades_per_ny_day":2,"daily_stop_R":-2,
        "max_hold_m1_bars":240,"forced_exit":"16:00 America/New_York","same_bar":"stop-first"},
      "hypothetical_cost_stress_R_per_trade":[0.02,0.05,0.10],
      "not_applied":["NFP/CPI/FOMC blackout: a verified historical event calendar is not present in this workflow",
        "ASK quote, spread, slippage, commissions, swap and tick-level fills",
        "cash-equity sizing and broker-specific contract/volume rounding"],
      "selection_policy":"DEV only: >=30 trades, positive expectancy, PF>1, moving-block bootstrap 95% lower bound available, >=2 of 4 DEV validation years positive; top 10 frozen before VAL",
      "limitations":["Signal universe is an explicit hypothesis set, not exhaustive pattern discovery.",
        "M5 and M30 bars are built only from complete M1 buckets; no fill-forward or synthetic bars.",
        "VAL is evaluated once for DEV-frozen candidates; no parameter selection on VAL.",
        "No candidate passing DEV gates is a valid outcome; no thresholds are relaxed to force a winner.",
        "This is exploratory, single-quote OHLC research, not a profitability claim."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2,default=str),encoding="utf-8")
    (out/"README.md").write_text("# Plan B v2 causal regime/setup/trigger discovery\n\nDEV-only candidate selection; frozen candidates evaluated once on VAL. Trend-pullback has one lookback label because the setup rule itself does not use a range lookback. Hypothetical per-trade cost stress is not actual broker cost. 2025+ lockbox excluded. Single-quote OHLC exploratory research, not a validated strategy. See audit.json and CSV outputs.\n",encoding="utf-8")
    output_files=sorted(p for p in out.iterdir() if p.is_file() and p.name!="output_manifest.json")
    output_manifest={"status":"PASS","files":[{"path":p.name,"bytes":p.stat().st_size,"sha256":sha256_file(p)} for p in output_files]}
    (out/"output_manifest.json").write_text(json.dumps(output_manifest,indent=2),encoding="utf-8")
    print(json.dumps({"status":"COMPLETED","events":len(events),"candidate_universe":len(cand),
      "dev_eligible":len(eligible),"frozen_dev_selected":frozen,
      "val_results":val_rows},indent=2,default=str))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--m1-root",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); run(Path(a.m1_root),Path(a.out))

if __name__=="__main__": main()

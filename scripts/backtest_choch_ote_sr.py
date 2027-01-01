#!/usr/bin/env python3
"""Causal XAUUSD_l CHoCH + OTE + FVG/OB backtest with H4/H1 S/R context.

Research proxy only: historical source is BID M1 OHLC + spread points, not ASK/ticks.
All signals are confirmed at bar close; M1 limit touch is evaluated on later bars.
"""
from __future__ import annotations
import argparse, json, re, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

TF_MIN = {"M1":1, "M5":5, "M15":15, "M30":30, "H1":60, "H4":240}
LEFT = RIGHT = 3


def load_m1(root: str, start_year=2016, end_year=2024):
    paths=sorted(Path(root).glob("M1_20??_??.csv"))
    paths=[p for p in paths if re.fullmatch(r"M1_(20\d{2})_(0[1-9]|1[0-2])",p.stem)
           and start_year<=int(p.stem[3:7])<=end_year]
    expected=(end_year-start_year+1)*12
    if len(paths)!=expected: raise RuntimeError(f"EXPECTED_{expected}_MONTHS_GOT_{len(paths)}")
    parts=[]
    for p in paths:
        d=pd.read_csv(p, usecols=lambda c:c in {"time","open","high","low","close","spread"})
        need={"time","open","high","low","close","spread"}
        if not need.issubset(d.columns): raise RuntimeError(f"MISSING_COLUMNS:{p.name}:{sorted(need-set(d.columns))}")
        z=pd.DataFrame({"timestamp":pd.to_datetime(pd.to_numeric(d.time,errors="coerce"),unit="s",utc=True,errors="coerce")})
        for c in ("open","high","low","close","spread"): z[c]=pd.to_numeric(d[c],errors="coerce")
        z=z.dropna().sort_values("timestamp")
        valid=(z.high>=z[["open","close","low"]].max(axis=1))&(z.low<=z[["open","close","high"]].min(axis=1))&(z.spread>=0)
        parts.append(z.loc[valid])
    m=pd.concat(parts,ignore_index=True).sort_values("timestamp")
    dup=m[m.timestamp.duplicated(keep=False)]
    for ts,g in dup.groupby("timestamp"):
        if len(g[["open","high","low","close","spread"]].drop_duplicates())>1:
            raise RuntimeError(f"CONFLICTING_DUPLICATE:{ts}")
    m=m.drop_duplicates("timestamp").reset_index(drop=True)
    if m.timestamp.min() < pd.Timestamp(f"{start_year}-01-01",tz="UTC") or m.timestamp.max() >= pd.Timestamp(f"{end_year+1}-01-01",tz="UTC"):
        raise RuntimeError("DATE_RANGE_MISMATCH")
    return m, len(paths)


def aggregate(m1, minutes):
    x=m1.set_index("timestamp")
    rule=f"{minutes}min"
    z=x.resample(rule,label="left",closed="left",origin="start_day").agg(
        open=("open","first"),high=("high","max"),low=("low","min"),close=("close","last"),
        n=("close","count"),spread=("spread","median"))
    z=z[z.n==minutes].dropna().reset_index()
    return z[["timestamp","open","high","low","close","spread"]].copy()


def atr(df, n=14):
    prev=df.close.shift(1)
    tr=pd.concat([(df.high-df.low),(df.high-prev).abs(),(df.low-prev).abs()],axis=1).max(axis=1)
    return tr.rolling(n,min_periods=n).mean()


def pivots(df, left=LEFT, right=RIGHT):
    h=df.high.to_numpy(float); l=df.low.to_numpy(float)
    out=[]
    for i in range(left, len(df)-right):
        wh=h[i-left:i+right+1]; wl=l[i-left:i+right+1]
        if h[i] == np.max(wh) and np.sum(wh==h[i])==1:
            out.append((i, i+right, "R", float(h[i])))
        if l[i] == np.min(wl) and np.sum(wl==l[i])==1:
            out.append((i, i+right, "S", float(l[i])))
    return sorted(out,key=lambda q:q[1])


def build_sr(df, tf):
    ps=pivots(df)
    a=atr(df).to_numpy(float)
    rows=[]
    for pi,ci,kind,price in ps:
        if ci>=len(df) or not np.isfinite(a[ci]) or a[ci]<=0: continue
        rows.append({"confirmed_at":df.timestamp.iloc[ci]+pd.Timedelta(minutes=TF_MIN[tf]),
                     "price":price,"kind":kind,"atr":float(a[ci]),"pivot_at":df.timestamp.iloc[pi]})
    return pd.DataFrame(rows)


def levels_near(sr, ts, price, kind, atr_now, max_age_days, max_dist_atr=0.65):
    if sr.empty or not np.isfinite(atr_now) or atr_now<=0: return None
    confirmed=sr.confirmed_at.to_numpy(dtype="datetime64[ns]")
    t=np.datetime64(ts.tz_localize(None))
    hi=int(np.searchsorted(confirmed,t,side="right"))
    lo=int(np.searchsorted(confirmed,t-np.timedelta64(max_age_days,"D"),side="left"))
    if hi<=lo: return None
    kinds=sr.kind.to_numpy()[lo:hi]
    local=np.flatnonzero(kinds==kind)
    if not len(local): return None
    ids=lo+local; prices=sr.price.to_numpy(float)[ids]
    d=prices-price; j=int(np.argmin(np.abs(d))); row=sr.iloc[int(ids[j])]
    if abs(d[j])>max_dist_atr*atr_now: return None
    return {"price":float(row.price),"distance_atr":float(abs(d[j])/atr_now),"pivot_at":str(row.pivot_at),"confirmed_at":str(row.confirmed_at)}


def trend_and_events(df, tf):
    ps=pivots(df); highs=[]; lows=[]; p=0; used_lows=set(); used_highs=set()
    a=atr(df).to_numpy(float); events=[]
    for i in range(len(df)):
        while p<len(ps) and ps[p][1] <= i:
            pi,ci,k,v=ps[p]
            (highs if k=="R" else lows).append((pi,ci,v))
            p+=1
        if len(highs)<2 or len(lows)<2 or not np.isfinite(a[i]) or a[i]<=0: continue
        hh=highs[-1][2]>highs[-2][2]; hl=lows[-1][2]>lows[-2][2]
        lh=highs[-1][2]<highs[-2][2]; ll=lows[-1][2]<lows[-2][2]
        row=df.iloc[i]
        if hh and hl and row.close < lows[-1][2] and i>lows[-1][1] and lows[-1][0] not in used_lows:
            prev_highs=[q for q in highs if q[1]<i]
            if not prev_highs: continue
            origin=prev_highs[-1]
            events.append({"tf":tf,"side":-1,"i":i,"time":row.timestamp+pd.Timedelta(minutes=TF_MIN[tf]),
                "swing_level":lows[-1][2],"origin_idx":origin[0],"origin_confirm_idx":origin[1],
                "origin_price":origin[2],"choch_extreme":float(row.low),"atr":float(a[i]),"trend":"UP_TO_DOWN"})
            used_lows.add(lows[-1][0])
        elif lh and ll and row.close > highs[-1][2] and i>highs[-1][1] and highs[-1][0] not in used_highs:
            prev_lows=[q for q in lows if q[1]<i]
            if not prev_lows: continue
            origin=prev_lows[-1]
            events.append({"tf":tf,"side":1,"i":i,"time":row.timestamp+pd.Timedelta(minutes=TF_MIN[tf]),
                "swing_level":highs[-1][2],"origin_idx":origin[0],"origin_confirm_idx":origin[1],
                "origin_price":origin[2],"choch_extreme":float(row.high),"atr":float(a[i]),"trend":"DOWN_TO_UP"})
            used_highs.add(highs[-1][0])
    return events


def zone_components(df, ev):
    i=ev["i"]; side=ev["side"]; origin=ev["origin_idx"]
    if origin>=i: return None
    hi=float(ev["origin_price"] if side<0 else ev["choch_extreme"])
    lo=float(ev["choch_extreme"] if side<0 else ev["origin_price"])
    if not hi>lo: return None
    if side<0: ote_lo=lo+0.618*(hi-lo); ote_hi=lo+0.786*(hi-lo)
    else: ote_lo=hi-0.786*(hi-lo); ote_hi=hi-0.618*(hi-lo)
    if side<0 and float(df.close.iloc[i])>=ote_lo: return None
    if side>0 and float(df.close.iloc[i])<=ote_hi: return None
    start=max(0,i-12); fvg=None; ob=None
    for k in range(i, max(1,i-8)-1, -1):
        if k<2: continue
        if side<0 and df.high.iloc[k] < df.low.iloc[k-2]:
            fvg=(float(df.high.iloc[k]),float(df.low.iloc[k-2])); break
        if side>0 and df.low.iloc[k] > df.high.iloc[k-2]:
            fvg=(float(df.high.iloc[k-2]),float(df.low.iloc[k])); break
    for k in range(i-1, max(start,origin-1)-1, -1):
        bullish=df.close.iloc[k]>df.open.iloc[k]
        bearish=df.close.iloc[k]<df.open.iloc[k]
        if (side<0 and bullish) or (side>0 and bearish):
            ob=(float(df.low.iloc[k]),float(df.high.iloc[k])); break
    def clip(z):
        if z is None: return None
        a=max(ote_lo,z[0]); b=min(ote_hi,z[1])
        return (a,b) if a<b else None
    return {"ote":(ote_lo,ote_hi),"fvg":clip(fvg),"ob":clip(ob),"raw_fvg":fvg,"raw_ob":ob}


def combine_zones(z, mode):
    f,o=z["fvg"],z["ob"]
    if mode=="FVG_ONLY": return [f] if f is not None else []
    if mode=="OB_ONLY": return [o] if o is not None else []
    if mode=="OVERLAP":
        if f is None or o is None: return []
        a=max(f[0],o[0]); b=min(f[1],o[1]); return [(a,b)] if a<b else []
    if mode=="EITHER":
        q=[]
        for x in (f,o):
            if x is not None and x not in q: q.append(x)
        return q
    raise ValueError(mode)


def sr_context(ev, setup_price, sr1, sr4, atr1, atr4, variant):
    kind="R" if ev["side"]<0 else "S"
    l1=levels_near(sr1,ev["time"],setup_price,kind,atr1,45)
    l4=levels_near(sr4,ev["time"],setup_price,kind,atr4,180)
    if variant=="H1": ok=l1 is not None
    elif variant=="H4": ok=l4 is not None
    elif variant=="H1_H4": ok=(l1 is not None and l4 is not None and abs(l1["price"]-l4["price"])<=0.65*max(atr1,atr4))
    elif variant=="NO_SR": ok=True
    else: raise ValueError(variant)
    return ok,l1,l4


def find_entry_and_sim(m1, ev, zone, setup_df, max_wait_bars=96):
    side=ev["side"]; zlo,zhi=zone
    ts=m1.timestamp.to_numpy(dtype="datetime64[ns]")
    start=int(np.searchsorted(ts,np.datetime64(ev["time"].tz_localize(None)),side="left"))
    if start>=len(m1): return None
    tfm=TF_MIN[ev["tf"]]; end=min(len(m1),start+max_wait_bars*tfm)
    touch_i=None; confirm_i=None
    for j in range(start,end-1):
        if touch_i is None:
            if side<0 and m1.high.iloc[j]>=zlo: touch_i=j
            elif side>0 and m1.low.iloc[j]<=zhi: touch_i=j
        if touch_i is not None:
            if side<0 and m1.close.iloc[j]<zlo:
                confirm_i=j; break
            if side>0 and m1.close.iloc[j]>zhi:
                confirm_i=j; break
    if confirm_i is None: return None
    entry_i=confirm_i+1
    entry=float(m1.open.iloc[entry_i])
    if side<0: sl=float(m1.high.iloc[touch_i:confirm_i+1].max())
    else: sl=float(m1.low.iloc[touch_i:confirm_i+1].min())
    risk=abs(entry-sl)
    if not np.isfinite(risk) or risk<=0 or side*(entry-sl)<=0: return None
    return {"entry_i":entry_i,"entry":entry,"sl":sl,"risk":risk,"side":side,
            "spread_points_entry":float(m1.spread.iloc[entry_i]),"wait_m1":entry_i-start,
            "touch_i":touch_i,"confirm_i":confirm_i}


def simulate(m1, entry, tp_r, max_hold=1440):
    i=entry["entry_i"]; side=entry["side"]; px=entry["entry"]; sl=entry["sl"]; risk=entry["risk"]
    tp=px+side*tp_r*risk
    stop=sl; end=min(len(m1),i+max_hold)
    for j in range(i,end):
        if j>i and (m1.timestamp.iloc[j]-m1.timestamp.iloc[j-1]).total_seconds()>180:
            exit_px=float(m1.close.iloc[j-1]); reason="DATA_GAP_EXIT"; xj=j-1; break
        o=float(m1.open.iloc[j]); h=float(m1.high.iloc[j]); l=float(m1.low.iloc[j])
        stop_gap=(o<=stop if side>0 else o>=stop)
        if stop_gap: exit_px=o; reason="SL_GAP"; xj=j; break
        stop_hit=(l<=stop if side>0 else h>=stop)
        tp_hit=(h>=tp if side>0 else l<=tp)
        if stop_hit and tp_hit: exit_px=stop; reason="SL_TP_SAME_BAR_SL_FIRST"; xj=j; break
        if stop_hit: exit_px=stop; reason="SL"; xj=j; break
        if tp_hit: exit_px=tp; reason="TP"; xj=j; break
    else:
        xj=end-1; exit_px=float(m1.close.iloc[xj]); reason="MAX_HOLD_EXIT"
    r=side*(exit_px-px)/risk
    return {"exit_i":xj,"exit":exit_px,"exit_reason":reason,"R":float(r),"target":tp}


def summarize(g):
    r=g.R.to_numpy(float); wins=r[r>0]; losses=r[r<0]
    eq=np.r_[0,np.cumsum(r)]; dd=float(np.max(np.maximum.accumulate(eq)-eq))
    rng=np.random.default_rng(20270101); boot=[]
    if len(r)>=20:
        for _ in range(2000): boot.append(float(rng.choice(r,size=len(r),replace=True).mean()))
    gw=float(wins.sum()); gl=float(-losses.sum())
    return {"trades":int(len(r)),"win_rate":float(np.mean(r>0)),"expectancy_R":float(np.mean(r)),
      "PF":float(gw/gl) if gl>0 else None,"max_DD_R":dd,
      "mean_win_R":float(wins.mean()) if len(wins) else None,"mean_loss_R":float(losses.mean()) if len(losses) else None,
      "expectancy_CI95_low":float(np.quantile(boot,.025)) if boot else None,
      "expectancy_CI95_high":float(np.quantile(boot,.975)) if boot else None}


def run(m1, out):
    tfs={tf:aggregate(m1,mins) for tf,mins in TF_MIN.items() if tf!="M1"}
    sr1=build_sr(tfs["H1"],"H1"); sr4=build_sr(tfs["H4"],"H4")
    sr_rows=[]
    for tf,sr in (("H1",sr1),("H4",sr4)):
        for _,r in sr.iterrows(): sr_rows.append({"timeframe":tf,**r.to_dict()})
    pd.DataFrame(sr_rows).to_csv(out/"h1_h4_confirmed_support_resistance.csv",index=False)
    trades=[]; event_rows=[]; skipped=[]
    for tf in ("M5","M15","M30"):
        df=tfs[tf]
        evs=trend_and_events(df,tf)
        a1=atr(tfs["H1"]).to_numpy(float); a4=atr(tfs["H4"]).to_numpy(float)
        h1_closed=tfs["H1"].timestamp+pd.Timedelta(hours=1)
        h4_closed=tfs["H4"].timestamp+pd.Timedelta(hours=4)
        for ev in evs:
            i=ev["i"]; price=float(df.close.iloc[i])
            h1idx=int(h1_closed.searchsorted(ev["time"],side="right")-1)
            h4idx=int(h4_closed.searchsorted(ev["time"],side="right")-1)
            atr1=a1[h1idx] if 0<=h1idx<len(a1) else np.nan
            atr4=a4[h4idx] if 0<=h4idx<len(a4) else np.nan
            z=zone_components(df,ev)
            if z is None: skipped.append({"tf":tf,"time":str(ev["time"]),"reason":"NO_OTE"}); continue
            for sr_mode in ("NO_SR","H1","H4","H1_H4"):
                ok,l1,l4=sr_context(ev,price,sr1,sr4,atr1,atr4,sr_mode)
                event_rows.append({"tf":tf,"time":str(ev["time"]),"direction":"SELL" if ev["side"]<0 else "BUY",
                  "trend_transition":ev["trend"],"sr_filter":sr_mode,"sr_pass":ok,
                  "H1_level":None if l1 is None else l1["price"],"H1_distance_ATR":None if l1 is None else l1["distance_atr"],
                  "H4_level":None if l4 is None else l4["price"],"H4_distance_ATR":None if l4 is None else l4["distance_atr"],
                  "OTE_low":z["ote"][0],"OTE_high":z["ote"][1],"FVG_OTE":z["fvg"],"OB_OTE":z["ob"]})
                if not ok: continue
                for zone_mode in ("FVG_ONLY","OB_ONLY","OVERLAP","EITHER"):
                    for zone in combine_zones(z,zone_mode):
                        entry=find_entry_and_sim(m1,ev,zone,df)
                        if entry is None: continue
                        for tp in (1,2,3):
                            x=simulate(m1,entry,tp)
                            et=m1.timestamp.iloc[entry["entry_i"]]
                            split="DEV" if et.year<=2022 else "VAL"
                            trades.append({"tf":tf,"split":split,"direction":"SELL" if ev["side"]<0 else "BUY",
                              "trend_transition":ev["trend"],"sr_filter":sr_mode,"zone_mode":zone_mode,"TP_R":tp,
                              "choch_time":str(ev["time"]),"entry_time":str(et),"exit_time":str(m1.timestamp.iloc[x["exit_i"]]),
                              "entry":entry["entry"],"SL_last_retracement_extreme":entry["sl"],"risk_price":entry["risk"],
                              "zone_low":zone[0],"zone_high":zone[1],"spread_points_entry":entry["spread_points_entry"],
                              "wait_M1_bars":entry["wait_m1"],"touch_time":str(m1.timestamp.iloc[entry["touch_i"]]),
                              "confirm_time":str(m1.timestamp.iloc[entry["confirm_i"]]),"exit":x["exit"],"exit_reason":x["exit_reason"],"R":x["R"]})
    evdf=pd.DataFrame(event_rows); evdf.to_csv(out/"choch_events_sr_context.csv",index=False)
    tr=pd.DataFrame(trades)
    if tr.empty: raise RuntimeError("NO_TRADES: check detector definitions, S/R filters and zone intersections")
    tr.to_csv(out/"trades.csv",index=False)
    rows=[]
    keys=["tf","split","direction","sr_filter","zone_mode","TP_R"]
    for k,g in tr.groupby(keys,dropna=False): rows.append({**dict(zip(keys,k)),**summarize(g)})
    sm=pd.DataFrame(rows); sm.to_csv(out/"performance_summary.csv",index=False)
    baseline=sm[sm.sr_filter=="NO_SR"].copy()
    baseline.to_csv(out/"no_sr_baseline.csv",index=False)
    join_keys=["tf","split","direction","zone_mode","TP_R"]
    base_cols=baseline[join_keys+["trades","expectancy_R","PF"]].rename(columns={"trades":"baseline_trades","expectancy_R":"baseline_expectancy_R","PF":"baseline_PF"})
    lift=sm[sm.sr_filter!="NO_SR"].merge(base_cols,on=join_keys,how="left")
    lift["delta_expectancy_R"]=lift.expectancy_R-lift.baseline_expectancy_R
    lift["delta_trades"]=lift.trades-lift.baseline_trades
    lift.to_csv(out/"sr_filter_incremental_value.csv",index=False)
    audit={"status":"COMPLETED_IDEALIZED_BID_PROXY","source":"LiteFinance XAUUSD_l M1; BID OHLC plus spread points column",
      "months":108,"M1_rows":len(m1),"first_utc":str(m1.timestamp.min()),"last_utc":str(m1.timestamp.max()),
      "timeframes_setup":["M5","M15","M30"],"context_timeframes":["H1","H4"],"entry_execution":"first M1 touch of OTE zone, then completed M1 rejection close; enter next M1 open",
      "support_resistance":{"method":"confirmed 3-left/3-right swing pivots; available only after right bars close",
        "H1_lookback_days":45,"H4_lookback_days":180,"max_distance_ATR":0.65,"filters":["H1","H4","H1_H4","NO_SR"]},
      "trend":"HH+HL then close below last confirmed swing low => SELL; LH+LL then close above last confirmed swing high => BUY",
      "OTE":"61.8%-78.6% retracement of CHoCH displacement leg, from latest confirmed opposing pivot to CHoCH extreme",
      "zones":"causal bearish/bullish three-candle FVG and last opposite-colour candle OB; clipped to OTE; FVG_ONLY/OB_ONLY/OVERLAP/EITHER",
      "SL":"highest M1 high (SELL) / lowest M1 low (BUY) from first zone-touch through completed rejection candle; entry next M1 open",
      "TP_R":[1,2,3],"same_bar":"SL-first","data_gaps":"exit at previous close if M1 gap exceeds 180 seconds",
      "splits":{"DEV":"2016-01..2022-12","VAL":"2023-01..2024-12","LOCKBOX":"2025+ excluded"},
      "costs":"NOT_APPLIED; spread points retained for audit but point-size/Ask path not verified. Results are idealized BID-only and cannot establish net profitability.",
      "limitations":["No ASK OHLC/tick path; long/short execution costs not fully modeled.","Pivot confirmation is delayed by three bars; no repaint after confirmation.",
       "H1/H4 zones are pivot-derived proxies, not discretionary zones.","No portfolio-level position overlap, risk sizing, daily cap or session/news filter.",
       "M1 OHLC cannot resolve intraminute path; SL-first on ambiguous bars.","VAL is exploratory and must not be used to retune parameters."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2,default=str),encoding="utf-8")
    lines=[]
    for p in sorted(out.iterdir()):
        if p.is_file() and p.name!="SHA256SUMS": lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}")
    (out/"SHA256SUMS").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"status":audit["status"],"M1_rows":len(m1),"events":len(evdf),"trades":len(tr),"summary_rows":len(sm)},indent=2))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--m1-root",required=True); p.add_argument("--out",required=True)
    a=p.parse_args(); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    m,n=load_m1(a.m1_root)
    run(m,out)

if __name__=="__main__": main()

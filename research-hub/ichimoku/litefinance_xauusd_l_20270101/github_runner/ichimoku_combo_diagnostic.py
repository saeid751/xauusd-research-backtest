#!/usr/bin/env python3
"""Compare Ichimoku baseline with EMA/RSI/ADX confluence filters. Bid-only diagnostic."""
from pathlib import Path
import importlib.util, json
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
BASE=HERE/"ichimoku_bid_diagnostic.py"
spec=importlib.util.spec_from_file_location("ich_base",BASE)
base=importlib.util.module_from_spec(spec); spec.loader.exec_module(base)

def extra_indicators(z):
    c,h,l=z.close,z.high,z.low
    z=z.copy()
    z["ema50"]=c.ewm(span=50,adjust=False,min_periods=50).mean()
    z["ema200"]=c.ewm(span=200,adjust=False,min_periods=200).mean()
    delta=c.diff()
    gain=delta.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    loss=(-delta.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    rs=gain/loss.replace(0,np.nan)
    z["rsi14"]=100-(100/(1+rs))
    prev=c.shift(1)
    tr=pd.concat([(h-l),(h-prev).abs(),(l-prev).abs()],axis=1).max(axis=1)
    up=h.diff(); dn=-l.diff()
    plus=np.where((up>dn)&(up>0),up,0.0)
    minus=np.where((dn>up)&(dn>0),dn,0.0)
    atr=tr.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    pdi=100*pd.Series(plus,index=z.index).ewm(alpha=1/14,adjust=False,min_periods=14).mean()/atr
    mdi=100*pd.Series(minus,index=z.index).ewm(alpha=1/14,adjust=False,min_periods=14).mean()/atr
    dx=100*(pdi-mdi).abs()/(pdi+mdi).replace(0,np.nan)
    z["adx14"]=dx.ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    z["pdi14"],z["mdi14"]=pdi,mdi
    return z

def filters(z,direction):
    long=direction=="L"
    ema=(z.ema50>z.ema200)&(z.close>z.ema200) if long else (z.ema50<z.ema200)&(z.close<z.ema200)
    rsi=(z.rsi14.between(50,70,inclusive="neither")) if long else z.rsi14.between(30,50,inclusive="neither")
    adx=(z.adx14>=20)&((z.pdi14>z.mdi14) if long else (z.mdi14>z.pdi14))
    return {"BASE":pd.Series(True,index=z.index),"EMA200":ema,"RSI_50_70_30_50":rsi,
            "ADX20_DI":adx,"EMA_ADX":ema&adx,"EMA_RSI":ema&rsi,"EMA_RSI_ADX":ema&rsi&adx}

def main():
    out=Path("work/ichimoku_combo"); out.mkdir(parents=True,exist_ok=True)
    m1=base.load_m1()
    rows=[]; coverage=[]
    for tf,mins in base.TFS.items():
        if tf=="M1": continue
        d0=base.make_tf(m1,mins)
        if d0.empty: continue
        gaps=d0.index.to_series().diff().iloc[1:].to_numpy()
        cuts=np.r_[0,np.flatnonzero(gaps>pd.Timedelta(days=7))+1,len(d0)]
        segments=[]
        for sid,(a,b) in enumerate(zip(cuts[:-1],cuts[1:])):
            seg=d0.iloc[a:b]
            if len(seg)<250: continue
            z=extra_indicators(base.add_indicators(seg))
            z["segment_id"]=sid
            segments.append(z)
        if not segments: continue
        zall=pd.concat(segments).sort_index()
        for family in base.FAMILIES:
          for direction in ("L","S"):
            key=f"{family[0]}_{direction}"
            for combo_name in ("BASE","EMA200","RSI_50_70_30_50","ADX20_DI","EMA_ADX","EMA_RSI","EMA_RSI_ADX"):
              for split in ("DEV","VALIDATION"):
                for tp in base.TPS:
                  zz=zall.copy()
                  zz[key]=zall[key].fillna(False)&filters(zall,direction)[combo_name].fillna(False)
                  trade_rows=base.run_trades(zz,tf,family,direction,tp,split)
                  for row in trade_rows:
                    row["filter_combo"]=combo_name
                    rows.append(row)
        coverage.append({"timeframe":tf,"bars":len(d0),"segments":len(segments)})
        print("COMBO_TF_DONE",tf,len(d0),flush=True)
    tr=pd.DataFrame(rows)
    tr.to_csv(out/"combo_trades_bid_only.csv",index=False)
    if not tr.empty:
      keys=["timeframe","family","direction","filter_combo","tp_r","split"]
      summaries=[]
      for k,g in tr.groupby(keys,dropna=False):
        r=g.result_r_gross_bid_only.astype(float)
        summaries.append(dict(zip(keys,k))|{"trades":len(g),"win_rate":float((r>0).mean()),
          "expectancy_r":float(r.mean()),"profit_factor":float(r[r>0].sum()/abs(r[r<0].sum())) if (r<0).any() else None,
          "max_drawdown_r":float((r.cumsum()-r.cumsum().cummax()).min()),
          "status":"EXPLORATORY_BID_ONLY_NO_COSTS"})
      pd.DataFrame(summaries).to_csv(out/"combo_summary_bid_only.csv",index=False)
    (out/"coverage.json").write_text(json.dumps({"symbol":"LiteFinance XAUUSD_l","source_sha256":base.EXPECTED,
      "timeframes":coverage,"filter_definitions":{"EMA200":"EMA50>EMA200 and Close>EMA200 (inverse short)",
      "RSI":"Long 50<RSI14<70; Short 30<RSI14<50","ADX":"ADX14>=20 and DI direction",
      "combined":["EMA_ADX","EMA_RSI","EMA_RSI_ADX"]},
      "caveats":["Bid-only gross diagnostic; no Ask, commission, slippage or calendar filter",
      "source manifest provenance UNVERIFIED","no Lockbox access","no VALIDATED/PROFITABLE claims"]},indent=2),encoding="utf-8")
    print("COMBO_DIAGNOSTIC_COMPLETE",len(tr),flush=True)

if __name__=="__main__": main()

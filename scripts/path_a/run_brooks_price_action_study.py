#!/usr/bin/env python3
"""M01 Al Brooks-inspired causal price-action execution study.

This is a transparent operationalization of selected Brooks concepts, not a
claim to reproduce discretionary judgement or establish profitability.
"""
from __future__ import annotations
import argparse, hashlib, json
from collections import deque
from pathlib import Path
import numpy as np
import pandas as pd

SPLITS = {"DEV": ("2016-01-01", "2023-01-01"), "VAL": ("2023-01-01", "2025-01-01")}
NY = "America/New_York"
SESSIONS = ((2, 5, "LONDON"), (7, 10, "NY_AM"))
TARGETS_R = (1.0, 2.0, 3.0)
EXPECTED_SHA256 = "adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5"

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def load_m1(source: Path) -> tuple[pd.DataFrame, dict]:
    frames, manifest = [], []
    for y in range(2016, 2025):
        for m in range(1, 13):
            p = source / f"M1_{y}_{m:02d}.csv"
            if not p.is_file():
                raise ValueError(f"SOURCE_MONTH_MISSING:{p.name}")
            d = pd.read_csv(p)
            needed = {"time", "open", "high", "low", "close"}
            if not needed.issubset(d.columns):
                raise ValueError(f"MISSING_COLUMNS:{p.name}")
            t = pd.to_numeric(d.time, errors="coerce")
            if t.isna().any():
                raise ValueError(f"INVALID_TIME:{p.name}")
            d["timestamp"] = pd.to_datetime(t, unit="s", utc=True)
            for c in ("open", "high", "low", "close"):
                d[c] = pd.to_numeric(d[c], errors="coerce")
            a = d[["open", "high", "low", "close"]].to_numpy(float)
            if not np.isfinite(a).all():
                raise ValueError(f"NONFINITE_OHLC:{p.name}")
            valid = (d.high >= d[["open", "close", "low"]].max(axis=1)) & (d.low <= d[["open", "close", "high"]].min(axis=1))
            if not valid.all():
                raise ValueError(f"INVALID_OHLC:{p.name}")
            if d.timestamp.duplicated().any() or not d.timestamp.is_monotonic_increasing:
                raise ValueError(f"BAD_ORDER_OR_DUPLICATES:{p.name}")
            frames.append(d[["timestamp", "open", "high", "low", "close"]])
            manifest.append({"file": p.name, "rows": len(d), "sha256": sha256(p),
                             "first": d.timestamp.iloc[0].isoformat(), "last": d.timestamp.iloc[-1].isoformat()})
    x = pd.concat(frames, ignore_index=True).sort_values("timestamp")
    dup = x.duplicated("timestamp", keep=False)
    removed = 0
    if dup.any():
        for ts, g in x.loc[dup].groupby("timestamp"):
            if len(g[["open", "high", "low", "close"]].drop_duplicates()) > 1:
                raise ValueError(f"CONFLICTING_CROSS_MONTH_DUPLICATE:{ts}")
        before = len(x)
        x = x.drop_duplicates("timestamp", keep="first")
        removed = before - len(x)
    x = x.set_index("timestamp").sort_index()
    return x, {"months": len(manifest), "rows": len(x), "identical_duplicate_rows_removed": removed,
               "first": x.index[0].isoformat(), "last": x.index[-1].isoformat(), "files": manifest}

def resample_complete(m1: pd.DataFrame, rule: str, expected: int) -> pd.DataFrame:
    grouped = m1.resample(rule, origin="epoch", label="left", closed="left")
    out = grouped.agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    count = grouped["close"].count()
    # Incomplete buckets are dropped; no synthetic or forward-filled bars.
    return out.loc[count == expected].dropna()

def atr_series(d: pd.DataFrame, period: int = 14) -> pd.Series:
    tr = pd.concat([(d.high-d.low), (d.high-d.close.shift()).abs(),
                    (d.low-d.close.shift()).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1/period, adjust=False, min_periods=period).mean()

def confirmed_pivots(d: pd.DataFrame, left: int = 2, right: int = 2):
    highs, lows, last_hi, last_lo = [], [], np.full(len(d), np.nan), np.full(len(d), np.nan)
    h, l = d.high.to_numpy(float), d.low.to_numpy(float)
    current_hi = current_lo = np.nan
    for i in range(len(d)):
        k = i - right
        if k >= left:
            wh, wl = h[k-left:k+right+1], l[k-left:k+right+1]
            if h[k] == np.max(wh) and np.count_nonzero(wh == h[k]) == 1:
                highs.append((i, k, float(h[k])))
                current_hi = float(h[k])
            if l[k] == np.min(wl) and np.count_nonzero(wl == l[k]) == 1:
                lows.append((i, k, float(l[k])))
                current_lo = float(l[k])
        last_hi[i], last_lo[i] = current_hi, current_lo
    return highs, lows, last_hi, last_lo

def regime_h1(h1: pd.DataFrame) -> pd.DataFrame:
    d = h1.copy()
    atr = atr_series(d)
    prior_hi = d.high.rolling(20, min_periods=20).max().shift(1)
    prior_lo = d.low.rolling(20, min_periods=20).min().shift(1)
    delta = d.close - d.close.shift(10)
    path = d.close.diff().abs().rolling(10, min_periods=10).sum()
    efficiency = delta.abs() / path.replace(0, np.nan)
    # A range must show both low directional efficiency and persistent bar overlap.
    intersection = (np.minimum(d.high, d.high.shift(1)) - np.maximum(d.low, d.low.shift(1))).clip(lower=0)
    union = np.maximum(d.high, d.high.shift(1)) - np.minimum(d.low, d.low.shift(1))
    overlap_jaccard = intersection / union.replace(0, np.nan)
    overlap10 = overlap_jaccard.rolling(10, min_periods=10).mean()
    range_regime = efficiency.notna() & (efficiency < 0.20) & (overlap10 > 0.25)
    expansion = (d.high-d.low) > 1.2*atr
    up_break = (d.close > prior_hi) & expansion
    dn_break = (d.close < prior_lo) & expansion
    bull = (delta > 0.8*atr) & (efficiency > 0.25)
    bear = (delta < -0.8*atr) & (efficiency > 0.25)
    # 2/-2 breakout, 1/-1 trend/channel, 0 overlapping trading range, 9 uncertain.
    d["regime"] = np.select([up_break, dn_break, bull, bear, range_regime],
                            [2, -2, 1, -1, 0], default=9).astype(int)
    d["available_time"] = d.index + pd.Timedelta(hours=1)
    return d[["regime", "available_time"]].reset_index(drop=True)

def structure_m15(m15: pd.DataFrame) -> pd.DataFrame:
    highs, lows, _, _ = confirmed_pivots(m15)
    out = np.zeros(len(m15), dtype=int)
    hi_seen, lo_seen = [], []
    hi_by_confirm, lo_by_confirm = {}, {}
    for c, p, v in highs: hi_by_confirm.setdefault(c, []).append((p, v))
    for c, p, v in lows: lo_by_confirm.setdefault(c, []).append((p, v))
    for i in range(len(m15)):
        hi_seen.extend(hi_by_confirm.get(i, [])); lo_seen.extend(lo_by_confirm.get(i, []))
        if len(hi_seen) >= 2 and len(lo_seen) >= 2:
            hh = hi_seen[-1][1] > hi_seen[-2][1]
            hl = lo_seen[-1][1] > lo_seen[-2][1]
            lh = hi_seen[-1][1] < hi_seen[-2][1]
            ll = lo_seen[-1][1] < lo_seen[-2][1]
            if hh and hl: out[i] = 1
            elif lh and ll: out[i] = -1
    return pd.DataFrame({"structure": out, "available_time": m15.index + pd.Timedelta(minutes=15)}).reset_index(drop=True)

def align_context(m5: pd.DataFrame, h1: pd.DataFrame, m15: pd.DataFrame) -> pd.DataFrame:
    base = m5.reset_index().rename(columns={"timestamp": "bar_time"})
    if "bar_time" not in base: base = base.rename(columns={base.columns[0]: "bar_time"})
    base["signal_close_time"] = base.bar_time + pd.Timedelta(minutes=5)
    hr = regime_h1(h1).sort_values("available_time")
    sr = structure_m15(m15).sort_values("available_time")
    x = pd.merge_asof(base.sort_values("signal_close_time"), hr, left_on="signal_close_time",
                      right_on="available_time", direction="backward")
    x = x.rename(columns={"regime": "h1_regime"}).drop(columns=["available_time"])
    x = pd.merge_asof(x.sort_values("signal_close_time"), sr, left_on="signal_close_time",
                      right_on="available_time", direction="backward")
    return x.drop(columns=["available_time"]).sort_values("bar_time").reset_index(drop=True)

def build_signals(m5: pd.DataFrame, h1: pd.DataFrame, m15: pd.DataFrame) -> tuple[list[dict], dict]:
    x = align_context(m5, h1, m15)
    d = x.set_index("bar_time")
    atr = atr_series(d)
    highs, lows, last_hi, last_lo = confirmed_pivots(d)
    hi_map, lo_map = {}, {}
    for c,p,v in highs: hi_map.setdefault(c, []).append((p,v))
    for c,p,v in lows: lo_map.setdefault(c, []).append((p,v))
    hi_recent, lo_recent = deque(), deque()
    h, l, o, c = (d[k].to_numpy(float) for k in ("high","low","open","close"))
    prev_hi = d.high.rolling(20, min_periods=20).max().shift(1).to_numpy(float)
    prev_lo = d.low.rolling(20, min_periods=20).min().shift(1).to_numpy(float)
    regime = d.h1_regime.fillna(9).to_numpy(int)
    structure = d.structure.fillna(0).to_numpy(int)
    av = atr.to_numpy(float)
    signals = []
    for i in range(25, len(d)):
        hi_recent.extend(hi_map.get(i, [])); lo_recent.extend(lo_map.get(i, []))
        while hi_recent and i-hi_recent[0][0] > 35: hi_recent.popleft()
        while lo_recent and i-lo_recent[0][0] > 35: lo_recent.popleft()
        if not np.isfinite(av[i]) or av[i] <= 0: continue
        bull_bar, bear_bar = c[i] > o[i], c[i] < o[i]
        ph, pl = prev_hi[i], prev_lo[i]
        candidates = []
        # H1/H2 and L1/L2: first/second pullback attempt in an established H1 trend.
        down_closes = sum(c[j] < c[j-1] for j in range(max(1,i-5), i))
        up_closes = sum(c[j] > c[j-1] for j in range(max(1,i-5), i))
        if regime[i] in (1,2) and structure[i] >= 0 and bull_bar and c[i] > h[i-1] and c[i-1] < c[i-2]:
            candidates.append(("brooks_h1_h2", 1, "H1" if down_closes <= 1 else "H2"))
        if regime[i] in (-1,-2) and structure[i] <= 0 and bear_bar and c[i] < l[i-1] and c[i-1] > c[i-2]:
            candidates.append(("brooks_l1_l2", -1, "L1" if up_closes <= 1 else "L2"))
        # Breakout failure: excursion beyond the prior 20-bar boundary, close back inside.
        if np.isfinite(ph) and h[i] > ph and c[i] < ph and bear_bar:
            candidates.append(("failed_breakout_reversal", -1, "failed_high_breakout"))
        if np.isfinite(pl) and l[i] < pl and c[i] > pl and bull_bar:
            candidates.append(("failed_breakout_reversal", 1, "failed_low_breakout"))
        # Trend breakout/follow-through.
        if regime[i] in (1,2) and structure[i] >= 0 and np.isfinite(ph) and c[i] > ph and bull_bar:
            candidates.append(("trend_breakout", 1, "bull_breakout"))
        if regime[i] in (-1,-2) and structure[i] <= 0 and np.isfinite(pl) and c[i] < pl and bear_bar:
            candidates.append(("trend_breakout", -1, "bear_breakout"))
        # Double top/bottom: two confirmed, separated pivots and neckline break.
        recent_hi = list(hi_recent)
        if len(recent_hi) >= 2:
            a,b = recent_hi[-2],recent_hi[-1]
            if b[0]-a[0] >= 5 and abs(b[1]-a[1]) <= 0.25*av[i]:
                neck = np.min(l[a[0]:b[0]+1])
                if c[i] < neck and bear_bar: candidates.append(("double_top_bottom", -1, "double_top"))
        recent_lo = list(lo_recent)
        if len(recent_lo) >= 2:
            a,b = recent_lo[-2],recent_lo[-1]
            if b[0]-a[0] >= 5 and abs(b[1]-a[1]) <= 0.25*av[i]:
                neck = np.max(h[a[0]:b[0]+1])
                if c[i] > neck and bull_bar: candidates.append(("double_top_bottom", 1, "double_bottom"))
        # Wedge/three-push exhaustion: three rising/falling confirmed pivots with deceleration.
        if len(recent_hi) >= 3:
            a,b,z = recent_hi[-3:]
            d1,d2 = b[1]-a[1],z[1]-b[1]
            if d1 > 0 and d2 > 0 and d2 < d1 and c[i] < l[i-1] and bear_bar:
                candidates.append(("wedge_three_push", -1, "three_push_high"))
        if len(recent_lo) >= 3:
            a,b,z = recent_lo[-3:]
            d1,d2 = a[1]-b[1],b[1]-z[1]
            if d1 > 0 and d2 > 0 and d2 < d1 and c[i] > h[i-1] and bull_bar:
                candidates.append(("wedge_three_push", 1, "three_push_low"))
        # Trading-range edge reversal; only when H1 range regime is already available.
        if regime[i] == 0 and np.isfinite(ph) and np.isfinite(pl):
            if l[i] <= pl + 0.25*av[i] and c[i] > h[i-1] and bull_bar:
                candidates.append(("trading_range_edge_reversal", 1, "range_low_reversal"))
            if h[i] >= ph - 0.25*av[i] and c[i] < l[i-1] and bear_bar:
                candidates.append(("trading_range_edge_reversal", -1, "range_high_reversal"))
        # Confirmed structural invalidation is required; no arbitrary stop fallback.
        for family,direction,tag in candidates:
            stop = last_lo[i] if direction == 1 else last_hi[i]
            if not np.isfinite(stop): continue
            signals.append({"family":family,"tag":tag,"direction":direction,
                            "signal_time":d.index[i],"signal_close_time":d.index[i]+pd.Timedelta(minutes=5),
                            "atr":float(av[i]),"structural_stop":float(stop),"h1_regime":int(regime[i]),
                            "m15_structure":int(structure[i])})
    signals.sort(key=lambda z:(z["signal_close_time"],z["family"],z["direction"]))
    return signals, {"m5_bars":len(d),"signals":len(signals),"families":sorted({s["family"] for s in signals}),
                     "signals_by_family":{str(k):int(v) for k,v in pd.Series([s["family"] for s in signals]).value_counts().items()},
                     "h1_regime_counts":{str(k):int(v) for k,v in pd.Series(regime).value_counts().items()}}

def in_session(ts: pd.Timestamp) -> bool:
    et = ts.tz_convert(NY)
    return any(a <= et.hour < b for a,b,_ in SESSIONS)

def split_for(ts: pd.Timestamp) -> str | None:
    for name,(a,b) in SPLITS.items():
        if pd.Timestamp(a,tz="UTC") <= ts < pd.Timestamp(b,tz="UTC"): return name
    return None

def simulate_candidate(m1: pd.DataFrame, signals: list[dict], family: str, target_r: float, split: str) -> tuple[list[dict], list[dict]]:
    start,end = (pd.Timestamp(v,tz="UTC") for v in SPLITS[split])
    idx = m1.index
    trades, equity_curve = [], []
    equity, daily_r, daily_n = 100000.0, {}, {}
    next_free = 0
    for s in signals:
        if s["family"] != family or not (start <= s["signal_close_time"] < end): continue
        entry_i = int(idx.searchsorted(s["signal_close_time"],side="left"))
        if entry_i >= len(idx): continue
        entry_time = idx[entry_i]
        if not (start <= entry_time < end) or not in_session(entry_time): continue
        et = entry_time.tz_convert(NY)
        day = et.date().isoformat()
        if entry_i < next_free or daily_n.get(day,0) >= 2 or daily_r.get(day,0.0) <= -2.0: continue
        entry = float(m1.open.iloc[entry_i])
        stop = float(s["structural_stop"])
        direction = int(s["direction"])
        risk = entry-stop if direction == 1 else stop-entry
        if risk <= 0 or risk < 0.5*s["atr"] or risk > 2.0*s["atr"]: continue
        target = entry + direction*target_r*risk
        # New York 16:00 close; include the final M1 bar beginning before 16:00.
        eod_local = pd.Timestamp(f"{day} 16:00:00",tz=NY)
        eod_utc = eod_local.tz_convert("UTC")
        end_i = int(idx.searchsorted(eod_utc,side="left"))
        end_i = min(max(end_i,entry_i+1),len(idx))
        exit_i, exit_price, reason = None, None, None
        for j in range(entry_i,end_i):
            bar = m1.iloc[j]
            sl_hit = (bar.low <= stop) if direction==1 else (bar.high >= stop)
            tp_hit = (bar.high >= target) if direction==1 else (bar.low <= target)
            if sl_hit: exit_i,exit_price,reason=j,stop,"SL" ; break
            if tp_hit: exit_i,exit_price,reason=j,target,"TP"; break
        if exit_i is None:
            valid_end = end_i-1
            if valid_end < entry_i: continue
            exit_i,exit_price,reason=valid_end,float(m1.close.iloc[valid_end]),"TIME"
        pnl_r = direction*(float(exit_price)-entry)/risk
        # 0.5% equity risk per trade; zero-spread proxy is explicit because source is BID-only.
        pnl_cash = equity*0.005*pnl_r
        equity += pnl_cash
        daily_r[day] = daily_r.get(day,0.0)+pnl_r
        daily_n[day] = daily_n.get(day,0)+1
        trades.append({"split":split,"family":family,"tag":s["tag"],"target_r":target_r,"direction":direction,
                       "signal_time_utc":s["signal_time"].isoformat(),"entry_time_utc":entry_time.isoformat(),
                       "exit_time_utc":idx[exit_i].isoformat(),"entry":entry,"stop":stop,"target":target,
                       "exit":float(exit_price),"risk_price":risk,"atr_m5":s["atr"],"pnl_r":pnl_r,
                       "pnl_cash":pnl_cash,"exit_reason":reason,"new_york_day":day,
                       "h1_regime":s["h1_regime"],"m15_structure":s["m15_structure"]})
        next_free = exit_i+1
        equity_curve.append({"split":split,"family":family,"target_r":target_r,"time_utc":idx[exit_i].isoformat(),
                             "equity":equity,"cum_r":sum(t["pnl_r"] for t in trades)})
    return trades,equity_curve

def summarize(trades: list[dict], split: str, family: str, target_r: float) -> dict:
    r = np.array([t["pnl_r"] for t in trades],dtype=float)
    wins = r[r>0].sum(); losses = -r[r<0].sum()
    cum = np.cumsum(r) if len(r) else np.array([])
    peak = np.maximum.accumulate(np.r_[0.0,cum])[1:] if len(r) else np.array([])
    dd = peak-cum if len(r) else np.array([])
    return {"split":split,"family":family,"target_r":target_r,"trades":len(r),
            "win_rate":float((r>0).mean()) if len(r) else None,
            "mean_r":float(r.mean()) if len(r) else None,
            "median_r":float(np.median(r)) if len(r) else None,
            "profit_factor":float(wins/losses) if losses>0 else (None if wins==0 else float("inf")),
            "max_drawdown_r":float(dd.max()) if len(dd) else 0.0,
            "total_r":float(r.sum()) if len(r) else 0.0}

def run(source: Path,out: Path) -> dict:
    out.mkdir(parents=True,exist_ok=True)
    m1,source_audit=load_m1(source)
    m5=resample_complete(m1,"5min",5)
    m15=resample_complete(m1,"15min",15)
    h1=resample_complete(m1,"1h",60)
    signals,signal_audit=build_signals(m5,h1,m15)
    all_trades,all_equity,metrics=[],[],[]
    families=sorted({s["family"] for s in signals})
    for family in families:
        for target in TARGETS_R:
            for split in SPLITS:
                trades,curve=simulate_candidate(m1,signals,family,target,split)
                all_trades.extend(trades); all_equity.extend(curve)
                metrics.append(summarize(trades,split,family,target))
    pd.DataFrame(all_trades).to_csv(out/"trades.csv",index=False)
    pd.DataFrame(all_equity).to_csv(out/"equity_curve.csv",index=False)
    pd.DataFrame(metrics).to_csv(out/"metrics.csv",index=False)
    audit={"status":"COMPLETED_PROVISIONAL_BROOKS_STYLE_EXECUTION_STUDY","symbol":"LiteFinance XAUUSD_l",
           "source_side":"BID_ONLY","source_archive_sha256_expected":EXPECTED_SHA256,
           "source_audit":source_audit,"signal_audit":signal_audit,
           "regime_contract":{"h1_breakout":"close beyond prior 20-bar high/low with range >1.2 ATR",
             "h1_trend":"10-bar close change >0.8 ATR in direction and directional efficiency >0.25",
             "h1_trading_range":"10-bar directional efficiency <0.20 AND 10-pair rolling mean adjacent-bar range Jaccard overlap >0.25",
             "range_overlap_measure":"intersection_length([Low,High] current/prior H1 bars) divided by union_length"},
           "splits":SPLITS,"timeframes":{"H1":"regime/context","M15":"confirmed swing structure",
           "M5":"setup recognition","M1":"execution path"},
           "families":families,"targets_R":TARGETS_R,"risk_per_trade":0.005,"max_trades_per_new_york_day":2,
           "daily_stop_R":-2.0,"stop_distance_atr":[0.5,2.0],
           "sessions_new_york":{"LONDON":"02:00-05:00","NY_AM":"07:00-10:00"},
           "end_of_day":"16:00 America/New_York","same_M1_bar_collision":"STOP_FIRST",
           "entry":"first observed M1 open at or after completed M5 signal close",
           "spread_assumption":"ZERO_SPREAD_PROXY based on user's stated broker setting; BID-only archive does not independently verify ASK",
           "news_exclusion_applied":False,"costs_included":False,"lockbox_2025_plus_used":False,
           "interpretation":"Provisional research simulation only. This is a causal operationalization of selected Brooks concepts, not a complete reproduction of discretionary Brooks methodology or a profitability certification.",
           "limitations":["BID-only OHLC; zero-spread proxy is not independently verified ASK data.",
           "NFP/CPI/FOMC ±15-minute exclusion is not applied because no sourced calendar is included in this run.",
           "No commission, slippage, swap or latency model.",
           "No nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.",
           "Pattern definitions are explicit approximations and require expert review before candidate freeze.",
           "M1 OHLC cannot resolve the true tick sequence within a minute; stop-first is conservative for same-bar SL/TP collisions."]}
    (out/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    (out/"README.md").write_text("# M01 Al Brooks-style execution study\n\nProvisional, causal operationalization. See audit.json for limitations. No profitability claim.\n",encoding="utf-8")
    return audit

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source",required=True); ap.add_argument("--out",required=True)
    args=ap.parse_args()
    audit=run(Path(args.source),Path(args.out))
    print(json.dumps({"status":audit["status"],"months":audit["source_audit"]["months"],
                      "m1_rows":audit["source_audit"]["rows"],"signals":audit["signal_audit"]["signals"],
                      "families":audit["families"]},indent=2))
if __name__=="__main__": main()

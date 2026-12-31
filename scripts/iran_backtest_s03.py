#!/usr/bin/env python3
"""Iran equities backtest: S00 (Breakout-55) + S03 (RS + 52W high + turnover)."""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
import numpy as np
import pandas as pd

DATA = Path("/tmp/iran_data")
OUT = Path("/tmp/iran_output_s03")

SPLITS = (("development","2011-01-01","2018-12-31"),
          ("validation","2019-01-01","2022-12-31"),
          ("holdout","2023-01-01","2026-12-31"))
FAMILIES = ("breakout55","s03_rs52h")
TRADE_COLUMNS = ("symbol","insCode","signal_date","entry_date","exit_date","entry","exit",
    "gross_return","net_return","r_multiple","exit_reason","holding_rows","setup",
    "legal_flow_filter","split")

def read(p):
    if not p.exists(): raise FileNotFoundError(f"Missing: {p}")
    return pd.read_parquet(p)

def build_market_index(prices):
    p = prices.copy()
    p["insCode"] = p["insCode"].astype(str)
    p["date_dt"] = pd.to_datetime(p["date_iso"], errors="coerce")
    p = p[p.close > 0]
    p = p.sort_values(["insCode","date_iso"])
    p["ret"] = p.groupby("insCode")["close"].pct_change()
    idx = p.groupby("date_iso")["ret"].mean().reset_index()
    idx.columns = ["date_iso","mkt_ret"]
    idx["date_dt"] = pd.to_datetime(idx["date_iso"], errors="coerce")
    idx = idx.sort_values("date_dt")
    idx["mkt_index"] = (1 + idx["mkt_ret"].fillna(0)).cumprod()
    return idx[["date_iso","date_dt","mkt_index","mkt_ret"]]

def build_sector_index(prices, inst):
    p = prices.copy()
    p["insCode"] = p["insCode"].astype(str)
    inst_map = inst[["insCode","sector_code"]].drop_duplicates("insCode")
    inst_map["insCode"] = inst_map["insCode"].astype(str)
    p = p.merge(inst_map, on="insCode", how="left")
    p["date_dt"] = pd.to_datetime(p["date_iso"], errors="coerce")
    p = p[p.close > 0]
    p = p.sort_values(["insCode","date_iso"])
    p["ret"] = p.groupby("insCode")["close"].pct_change()
    idx = p.groupby(["sector_code","date_iso"])["ret"].mean().reset_index()
    idx.columns = ["sector_code","date_iso","sec_ret"]
    idx["date_dt"] = pd.to_datetime(idx["date_iso"], errors="coerce")
    idx = idx.sort_values(["sector_code","date_dt"])
    idx["sec_index"] = idx.groupby("sector_code")["sec_ret"].transform(
        lambda x: (1 + x.fillna(0)).cumprod())
    return idx[["sector_code","date_iso","date_dt","sec_index","sec_ret"]]

def indicators(raw, mkt_idx):
    g = raw.sort_values("date_iso", kind="stable").copy()
    for c in ("first_price","high","low","close","trades","volume","value"):
        g[c] = pd.to_numeric(g[c], errors="coerce")
    g["date_dt"] = pd.to_datetime(g["date_iso"], errors="coerce")
    g = g[(g.date_dt.notna()) & (g.close>0) & (g.high>0) & (g.low>0) &
          (g.high>=g.low) & (g.volume>0) & (g.trades>0)]
    g = g.drop_duplicates(["insCode","date_iso"], keep=False).sort_values("date_iso", kind="stable").reset_index(drop=True)
    g["gap_days"] = g.date_dt.diff().dt.days
    if len(g) < 220:
        return g.iloc[:0].copy()
    c, h, l = g.close, g.high, g.low
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rs = up / dn.replace(0, np.nan)
    rsi = 100 - 100/(1+rs)
    rsi = rsi.mask((up==0)&(dn==0), 50).mask((dn==0)&(up>0), 100).mask((up==0)&(dn>0), 0)
    g["rsi14"] = rsi
    g["sma50"] = c.rolling(50, min_periods=50).mean()
    g["sma200"] = c.rolling(200, min_periods=200).mean()
    g["ema20"] = c.ewm(span=20, adjust=False, min_periods=20).mean()
    e12 = c.ewm(span=12, adjust=False, min_periods=26).mean()
    e26 = c.ewm(span=26, adjust=False, min_periods=26).mean()
    g["macd"] = e12 - e26
    g["macd_signal"] = g.macd.ewm(span=9, adjust=False, min_periods=9).mean()
    pc = c.shift(1)
    tr = pd.concat([h-l, (h-pc).abs(), (l-pc).abs()], axis=1).max(axis=1)
    g["atr14"] = tr.rolling(14, min_periods=14).mean()
    g["volume_ratio20"] = g.volume / g.volume.shift(1).rolling(20, min_periods=20).mean()
    g["prior_high20"] = h.shift(1).rolling(20, min_periods=20).max()
    g["prior_high55"] = h.shift(1).rolling(55, min_periods=55).max()
    g["prev_close"] = pc
    g["prev_ema20"] = g.ema20.shift(1)

    # S03 features
    g["high_252"] = h.rolling(252, min_periods=126).max()
    g["pth"] = c / g["high_252"].replace(0, np.nan)
    g["turnover_median20"] = g["value"].rolling(20, min_periods=10).median()
    g["turnover_ratio20"] = g["value"] / g["turnover_median20"].replace(0, np.nan)
    g["turnover_median60"] = g["value"].rolling(60, min_periods=30).median()
    g["turnover_ratio60"] = g["value"] / g["turnover_median60"].replace(0, np.nan)
    # Merge market index
    g = g.merge(mkt_idx[["date_iso","mkt_index"]], on="date_iso", how="left")
    g = g.sort_values("date_iso", kind="stable").reset_index(drop=True)
    # Stock returns
    for n in (20, 60, 120, 240):
        g[f"stock_ret_{n}"] = c.pct_change(n)
    # Market returns
    for n in (20, 60, 120, 240):
        g[f"mkt_ret_{n}"] = g["mkt_index"].pct_change(n)
    # RS = excess return
    for n in (20, 60, 120, 240):
        g[f"rs_{n}"] = g[f"stock_ret_{n}"] - g[f"mkt_ret_{n}"]
    g["rs_composite"] = (g["rs_20"].fillna(0) + g["rs_60"].fillna(0) +
                         g["rs_120"].fillna(0) + g["rs_240"].fillna(0)) / 4
    return g

def merge_flow(g, flow):
    g = g.copy()
    g["legal_net5_ratio"] = np.nan
    if flow is None or flow.empty:
        return g
    f = flow.copy()
    for c in ("buy_institutional_value","sell_institutional_value"):
        f[c] = pd.to_numeric(f[c], errors="coerce")
    f["net_legal"] = f.buy_institutional_value - f.sell_institutional_value
    f = f.drop_duplicates(["insCode","date_iso"], keep=False).sort_values(["insCode","date_iso"])
    g = g.merge(f[["insCode","date_iso","net_legal"]], on=["insCode","date_iso"], how="left")
    g["net5"] = g.net_legal.rolling(5, min_periods=5).sum()
    traded_value = pd.to_numeric(g.value, errors="coerce")
    denominator = traded_value.rolling(5, min_periods=5).sum()
    g["legal_net5_ratio"] = g.net5 / denominator.replace(0, np.nan)
    return g.drop(columns=["net_legal","net5"], errors="ignore")

def signal(g, family, flow_filter):
    gap_ok = g.gap_days.rolling(200, min_periods=200).max().le(10)
    trend = (g.close > g.sma200) & (g.sma50 > g.sma200) & gap_ok
    if family == "breakout55":
        s = trend & (g.close > g.prior_high55) & g.rsi14.between(45, 78) & (g.volume_ratio20 >= 1.0)
    elif family == "s03_rs52h":
        near_high = g["pth"] > 0.9
        positive_rs = g["rs_composite"] > 0
        high_turnover = g["turnover_ratio20"] > 1.0
        s = trend & near_high & positive_rs & high_turnover
    else:
        raise ValueError(family)
    if flow_filter:
        s = s & (g.legal_net5_ratio > 0)
    return s.fillna(False).to_numpy()

def backtest(g, family, flow_filter, fee_bps, split_name=None, split_start=None, split_end=None):
    sig = signal(g, family, flow_filter)
    x = g.reset_index(drop=True)
    out = []
    i = 0
    date_text = x.date_dt.dt.strftime("%Y-%m-%d")
    split_end_i = (int(np.flatnonzero((date_text <= split_end).to_numpy())[-1])
                   if split_end is not None and (date_text <= split_end).any() else len(x)-1)
    while i < len(x)-1:
        if not sig[i]:
            i += 1
            continue
        signal_day = str(x.at[i, "date_iso"])
        if split_end is not None and signal_day > split_end:
            break
        en_i = i + 1
        entry_day = str(x.at[en_i, "date_iso"])
        if split_start is not None and entry_day < split_start:
            i += 1
            continue
        if split_end is not None and entry_day > split_end:
            i += 1
            continue
        entry = float(x.at[en_i, "first_price"])
        atr = float(x.at[i, "atr14"])
        if (x.at[en_i, "date_dt"] - x.at[i, "date_dt"]).days > 10:
            i += 1
            continue
        entry_low = float(x.at[en_i, "low"])
        entry_high = float(x.at[en_i, "high"])
        if not (math.isfinite(entry) and entry > 0 and math.isfinite(atr) and atr > 0 and
                math.isfinite(entry_low) and math.isfinite(entry_high) and entry_low <= entry <= entry_high):
            i += 1
            continue
        stop = entry - 2*atr
        risk = entry - stop
        target = entry + 2*risk
        if stop <= 0:
            i += 1
            continue
        end = min(len(x)-1, en_i+19, split_end_i)
        censored = (split_end is not None and split_end_i < en_i+19)
        ex = px = why = None
        for j in range(en_i, end+1):
            if j > en_i and (x.at[j, "date_dt"] - x.at[j-1, "date_dt"]).days > 10:
                gap_fill = float(x.at[j, "first_price"])
                if not (math.isfinite(gap_fill) and gap_fill > 0):
                    gap_fill = float(x.at[j, "close"])
                ex, px, why = j, gap_fill, "gap_exit"
                break
            if float(x.at[j, "low"]) <= stop:
                fp = float(x.at[j, "first_price"])
                valid_fp = math.isfinite(fp) and float(x.at[j, "low"]) <= fp <= float(x.at[j, "high"])
                fill = min(stop, fp) if valid_fp else min(stop, float(x.at[j, "low"]))
                ex, px, why = j, fill, "stop"
                break
            if float(x.at[j, "high"]) >= target:
                ex, px, why = j, target, "target"
                break
        if ex is None and censored:
            i = split_end_i + 1
            continue
        if ex is None:
            ex, px, why = end, float(x.at[end, "close"]), "time_exit"
        gross = px / entry - 1
        net = gross - 2*fee_bps/10000
        out.append({"symbol": str(x.at[i, "symbol"]), "insCode": str(x.at[i, "insCode"]),
            "signal_date": str(x.at[i, "date_iso"]), "entry_date": str(x.at[en_i, "date_iso"]),
            "exit_date": str(x.at[ex, "date_iso"]), "entry": entry, "exit": px,
            "gross_return": gross, "net_return": net, "r_multiple": (px-entry)/risk,
            "exit_reason": why, "holding_rows": ex-en_i+1, "setup": family,
            "legal_flow_filter": flow_filter, "split": split_name})
        i = ex + 1
    return out

def metrics(t):
    if t.empty:
        return {"trades": 0, "win_rate": None, "mean_net_return": None,
                "median_net_return": None, "profit_factor": None,
                "worst_trade_return": None, "stop_share": None, "target_share": None}
    r = t.net_return.astype(float)
    w = r[r > 0].sum()
    loss = -r[r < 0].sum()
    return {"trades": int(len(r)), "win_rate": float((r > 0).mean()),
            "mean_net_return": float(r.mean()), "median_net_return": float(r.median()),
            "profit_factor": float(w/loss) if loss else None,
            "worst_trade_return": float(r.min()),
            "stop_share": float((t.exit_reason == "stop").mean()),
            "target_share": float((t.exit_reason == "target").mean())}

def eligible_universe(inst, prices):
    required = {"insCode", "isin_y"}
    if required - set(inst.columns):
        raise ValueError(f"instruments missing: {sorted(required - set(inst.columns))}")
    it = inst.copy()
    it["insCode"] = it.insCode.astype(str)
    it["isin_y"] = it.isin_y.fillna("").astype(str).str.strip().str.upper()
    equity_prefixes = ("IRO1", "IRO3", "IRO5", "IRO7")
    equity_mask = it.isin_y.str.startswith(equity_prefixes)
    it = it[equity_mask].copy()
    if "flow" in it:
        it = it[pd.to_numeric(it.flow, errors="coerce").isin([1, 2, 4])]
    counts = prices.assign(insCode=prices.insCode.astype(str)).groupby("insCode").size()
    it["_price_rows"] = it.insCode.map(counts).fillna(0).astype(int)
    duplicate_isins = int(it.isin_y.duplicated(keep=False).sum())
    it = it.sort_values(["_price_rows", "insCode"], ascending=[False, True], kind="stable")
    it = it.drop_duplicates("isin_y", keep="first").drop(columns="_price_rows")
    return it, {"equity_instrument_rows_before_isin_dedup": int(equity_mask.sum()),
                "duplicate_isin_instrument_rows": duplicate_isins,
                "eligible_unique_equity_isins": int(it.isin_y.nunique()),
                "excluded_non_equity_instruments": int((~equity_mask).sum())}

def run(data_dir, output_dir, fee_bps):
    prices = read(data_dir / "daily_prices.parquet")
    input_price_rows = len(prices)
    inst = read(data_dir / "instruments.parquet")
    try:
        flow = read(data_dir / "client_type.parquet")
    except FileNotFoundError:
        flow = None
    flow_required = {"insCode", "date_iso", "buy_institutional_value", "sell_institutional_value"}
    if flow is not None and flow_required - set(flow.columns):
        flow = None
    req = {"insCode", "symbol", "date_iso", "first_price", "high", "low", "close", "trades", "volume", "value"}
    if req - set(prices.columns):
        raise ValueError(f"daily_prices missing: {sorted(req - set(prices.columns))}")
    prices["insCode"] = prices.insCode.astype(str)
    it, universe_diag = eligible_universe(inst, prices)
    prices = prices[prices.insCode.isin(set(it.insCode))]
    if flow is not None:
        flow["insCode"] = flow.insCode.astype(str)
    flow_by_code = {}
    if flow is not None:
        fcols = [c for c in ("insCode", "date_iso", "buy_institutional_value", "sell_institutional_value") if c in flow.columns]
        if len(fcols) == 4:
            flow_by_code = {str(k): v for k, v in flow.groupby("insCode", sort=False)}

    mkt_idx = build_market_index(prices)

    trades = []
    codes = list(prices.groupby("insCode", sort=False))
    for _si, (code, raw) in enumerate(codes):
        if _si % 50 == 0:
            print(f"progress {_si}/{len(codes)}", flush=True)
        g = indicators(raw, mkt_idx)
        if g.empty:
            continue
        g = merge_flow(g, flow_by_code.get(str(code)))
        for split, start, end in SPLITS:
            for family in ("breakout55", "s03_rs52h"):
                for ff in (False, True):
                    trades.extend(backtest(g, family, ff, fee_bps, split_name=split,
                                          split_start=start, split_end=end))
    t = pd.DataFrame(trades, columns=TRADE_COLUMNS)
    output_dir.mkdir(parents=True, exist_ok=True)
    t.to_csv(output_dir / "trades.csv", index=False, encoding="utf-8-sig")
    sums = []
    for family in FAMILIES:
        for ff in (False, True):
            grp = t[(t.setup == family) & (t.legal_flow_filter == ff)]
            for split, start, end in SPLITS:
                z = grp[grp.split == split]
                sums.append({"setup": family, "legal_flow_filter": bool(ff),
                             "split": split, "fee_bps_each_side": fee_bps, **metrics(z)})
    report = {"status": "EXPLORATORY_NOT_VALIDATED", "fee_bps_each_side": fee_bps,
              "data_cutoff": str(prices.date_iso.max()) if len(prices) else None,
              "diagnostics": {"input_price_rows": int(input_price_rows), **universe_diag,
                  "eligible_current_snapshot_instruments": int(len(it)),
                  "symbols_with_price_data": int(prices.insCode.nunique())},
              "summaries": sums}
    (output_dir / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    pd.DataFrame(sums).to_csv(output_dir / "summary.csv", index=False, encoding="utf-8-sig")
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", type=Path, default=DATA)
    p.add_argument("--output-dir", type=Path, default=OUT)
    p.add_argument("--fee-bps-each-side", type=float, default=10.0)
    a = p.parse_args()
    if a.fee_bps_each_side < 0:
        p.error("fee must be >= 0")
    report = run(a.data_dir, a.output_dir, a.fee_bps_each_side)
    print(json.dumps(report, ensure_ascii=False, indent=2))

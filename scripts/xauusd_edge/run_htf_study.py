#!/usr/bin/env python3
"""Higher-timeframe XAUUSD Bid/Ask edge study (H4 / D1) on Dukascopy V2 bars.

Small pre-registered set of trend/breakout/mean-reversion hypotheses. Uses the
same execution conventions as run_edge_study.py but allows multi-day holds.
TEST (2025-2026) is not printed until the candidate rules are frozen.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

SPLITS = {
    "PAST": ("2011-01-01", "2020-01-01"),
    "DEV": ("2020-01-01", "2023-01-01"),
    "VAL": ("2023-01-01", "2025-01-01"),
    "TEST": ("2025-01-01", "2027-01-01"),
}


def features(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    o, h, l, c = d["bid_open"], d["bid_high"], d["bid_low"], d["bid_close"]
    pc = c.shift(1)
    tr = pd.concat([(h - l), (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    d["atr"] = tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    d["ema20"] = c.ewm(span=20, adjust=False, min_periods=20).mean()
    d["ema50"] = c.ewm(span=50, adjust=False, min_periods=50).mean()
    d["ema200"] = c.ewm(span=200, adjust=False, min_periods=200).mean()
    d["p20h"] = h.shift(1).rolling(20, min_periods=20).max()
    d["p20l"] = l.shift(1).rolling(20, min_periods=20).min()
    d["p55h"] = h.shift(1).rolling(55, min_periods=55).max()
    d["p55l"] = l.shift(1).rolling(55, min_periods=55).min()
    d["hh12"] = h.shift(1).rolling(12, min_periods=12).max()
    d["ll12"] = l.shift(1).rolling(12, min_periods=12).min()
    w = d["hh12"] - d["ll12"]
    d["width_pct"] = w.rolling(500, min_periods=100).rank(pct=True)
    d["hh40"] = h.shift(1).rolling(40, min_periods=40).max()
    d["ll40"] = l.shift(1).rolling(40, min_periods=40).min()
    diff = c.diff().abs()
    d["er20"] = (c - c.shift(20)).abs() / diff.rolling(20, min_periods=20).sum().replace(0, np.nan)
    return d


def dedup(cond: np.ndarray, cooldown: int = 5) -> np.ndarray:
    idx = np.flatnonzero(cond)
    keep = []
    last = -10**9
    for i in idx:
        if i - last >= cooldown:
            keep.append(i); last = i
    return np.asarray(keep, dtype=np.int64)


def signals(d: pd.DataFrame) -> dict[str, dict[str, tuple[np.ndarray, np.ndarray, int]]]:
    o = d["bid_open"].to_numpy(float); h = d["bid_high"].to_numpy(float)
    l = d["bid_low"].to_numpy(float); c = d["bid_close"].to_numpy(float)
    atr = d["atr"].to_numpy(float)
    e20, e50, e200 = (d[x].to_numpy(float) for x in ("ema20", "ema50", "ema200"))
    p20h, p20l = d["p20h"].to_numpy(float), d["p20l"].to_numpy(float)
    p55h, p55l = d["p55h"].to_numpy(float), d["p55l"].to_numpy(float)
    hh12, ll12, wp = d["hh12"].to_numpy(float), d["ll12"].to_numpy(float), d["width_pct"].to_numpy(float)
    hh40, ll40 = d["hh40"].to_numpy(float), d["ll40"].to_numpy(float)
    er = d["er20"].to_numpy(float)
    out = {}
    # donchian20
    long = (c > p20h) & (c > o); short = (c < p20l) & (c < o)
    out["donchian20"] = {
        "LONG": (dedup(long), np.where(long, c - 2.0 * atr, np.nan), 20),
        "SHORT": (dedup(short), np.where(short, c + 2.0 * atr, np.nan), 20),
    }
    # donchian55
    long = (c > p55h) & (c > o); short = (c < p55l) & (c < o)
    out["donchian55"] = {
        "LONG": (dedup(long), np.where(long, c - 2.0 * atr, np.nan), 40),
        "SHORT": (dedup(short), np.where(short, c + 2.0 * atr, np.nan), 40),
    }
    # EMA 50/200 cross
    cross_up = (e50 > e200) & (np.r_[False, e50[:-1] <= e200[:-1]]) & np.isfinite(e200)
    cross_dn = (e50 < e200) & (np.r_[False, e50[:-1] >= e200[:-1]]) & np.isfinite(e200)
    out["ema_cross"] = {
        "LONG": (dedup(cross_up), np.where(cross_up, c - 2.0 * atr, np.nan), 30),
        "SHORT": (dedup(cross_dn), np.where(cross_dn, c + 2.0 * atr, np.nan), 30),
    }
    # trend pullback
    long = (e20 > e50) & (e50 > e200) & (l <= e20) & (c > e20) & (c > o) & ((hh12 - l) <= 4.0 * atr)
    short = (e20 < e50) & (e50 < e200) & (h >= e20) & (c < e20) & (c < o) & ((h - ll12) <= 4.0 * atr)
    out["trend_pullback"] = {
        "LONG": (dedup(long), np.where(long, l - 0.5 * atr, np.nan), 20),
        "SHORT": (dedup(short), np.where(short, h + 0.5 * atr, np.nan), 20),
    }
    # compression breakout
    long = (wp <= 0.20) & (c > hh12) & (c > o)
    short = (wp <= 0.20) & (c < ll12) & (c < o)
    out["compression_breakout"] = {
        "LONG": (dedup(long), np.where(long, l - 0.5 * atr, np.nan), 20),
        "SHORT": (dedup(short), np.where(short, h + 0.5 * atr, np.nan), 20),
    }
    # range mean reversion
    w40 = hh40 - ll40
    ok = np.isfinite(w40) & (w40 > 0) & (er < 0.25)
    prev_h = np.r_[np.nan, h[:-1]]; prev_l = np.r_[np.nan, l[:-1]]
    long = ok & (l <= ll40 + 0.10 * w40) & (c > o) & (c > prev_h)
    short = ok & (h >= hh40 - 0.10 * w40) & (c < o) & (c < prev_l)
    out["range_mr"] = {
        "LONG": (dedup(long), np.where(long, ll40 - 0.5 * atr, np.nan), 20),
        "SHORT": (dedup(short), np.where(short, hh40 + 0.5 * atr, np.nan), 20),
    }
    return out


def simulate(d: pd.DataFrame, idx: np.ndarray, stops: np.ndarray, direction: str, max_hold: int,
             targets=(1.0, 2.0, 3.0), max_gap_days: float = 5.0) -> pd.DataFrame:
    n = len(d); ts = d.index
    o = d["ask_open"].to_numpy(float) if direction == "LONG" else d["bid_open"].to_numpy(float)
    opp_o = d["bid_open"].to_numpy(float) if direction == "LONG" else d["ask_open"].to_numpy(float)
    hi = d["bid_high"].to_numpy(float) if direction == "LONG" else d["ask_high"].to_numpy(float)
    lo = d["bid_low"].to_numpy(float) if direction == "LONG" else d["ask_low"].to_numpy(float)
    cl = d["bid_close"].to_numpy(float) if direction == "LONG" else d["ask_close"].to_numpy(float)
    spread = d["spread"].to_numpy(float); atr = d["atr"].to_numpy(float)
    ns = ts.asi8 if hasattr(ts, "asi8") else ts.view("int64")
    gap_lim = int(max_gap_days * 86400 * 1e9)
    rows = []
    for i in idx:
        j0 = i + 1
        if j0 >= n: continue
        entry = o[j0]; stop = stops[i]; a = atr[i]
        if not (np.isfinite(entry) and np.isfinite(stop) and np.isfinite(a) and a > 0): continue
        risk = entry - stop if direction == "LONG" else stop - entry
        if risk <= 0 or risk > 3.5 * a: continue
        tps = {r: entry + r * risk if direction == "LONG" else entry - r * risk for r in targets}
        hit = {r: None for r in targets}
        stop_exit = None; exit_idx = None; reason = None
        max_j = min(j0 + max_hold - 1, n - 1)
        for j in range(j0, max_j + 1):
            if j > j0 and (ns[j] - ns[j - 1]) > gap_lim:
                exit_idx = j - 1; reason = "gap"; break
            if direction == "LONG":
                if opp_o[j] <= stop: stop_exit = opp_o[j]; exit_idx = j; reason = "stop_gap"; break
                if lo[j] <= stop: stop_exit = stop; exit_idx = j; reason = "stop"; break
            else:
                if opp_o[j] >= stop: stop_exit = opp_o[j]; exit_idx = j; reason = "stop_gap"; break
                if hi[j] >= stop: stop_exit = stop; exit_idx = j; reason = "stop"; break
            for r in targets:
                if hit[r] is not None: continue
                if direction == "LONG":
                    if opp_o[j] >= tps[r]: hit[r] = (j, opp_o[j], "target_gap")
                    elif hi[j] >= tps[r]: hit[r] = (j, tps[r], "target")
                else:
                    if opp_o[j] <= tps[r]: hit[r] = (j, opp_o[j], "target_gap")
                    elif lo[j] <= tps[r]: hit[r] = (j, tps[r], "target")
        if exit_idx is None:
            exit_idx = max_j; reason = "time"
        base = {"signal_time": ts[i], "entry_time": ts[j0], "direction": direction, "entry": entry,
                "stop": stop, "risk": risk, "atr": a, "spread": spread[j0], "spread_R": spread[j0] / risk}
        for r in targets:
            if hit[r] is not None:
                ej, ep, er_ = hit[r]
            elif stop_exit is not None:
                ej, ep, er_ = exit_idx, stop_exit, reason
            else:
                ej, ep, er_ = exit_idx, cl[exit_idx], reason
            pnl = (ep - entry) / risk if direction == "LONG" else (entry - ep) / risk
            rows.append({**base, "target_R": r, "exit_time": ts[ej], "exit_price": ep,
                         "exit_reason": er_, "bars_held": ej - j0 + 1, "pnl_R": pnl})
    return pd.DataFrame(rows)


def summarize(t: pd.DataFrame) -> dict:
    if len(t) == 0:
        return {"n": 0, "mean_R": np.nan, "median_R": np.nan, "win_rate": np.nan, "PF": np.nan,
                "total_R": 0.0, "std_R": np.nan, "t_stat": np.nan}
    r = t["pnl_R"].to_numpy(float); wins = r[r > 0].sum(); losses = -r[r < 0].sum()
    return {"n": len(r), "mean_R": float(r.mean()), "median_R": float(np.median(r)),
            "win_rate": float((r > 0).mean()), "PF": float(wins / losses) if losses > 0 else float("inf"),
            "total_R": float(r.sum()), "std_R": float(r.std(ddof=1)) if len(r) > 1 else np.nan,
            "t_stat": float(r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))) if len(r) > 1 and r.std(ddof=1) > 0 else np.nan}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", default="htf")
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    all_rows = []
    for tf in ("h4", "d1"):
        df = pd.read_parquet(Path(args.dir) / f"{tf}.parquet")
        d = features(df)
        sig = signals(d)
        trades = []
        maxgap = 5.0 if tf == "h4" else 8.0
        for fam, sides in sig.items():
            for direction, (idx, stops, hold) in sides.items():
                t = simulate(d, idx, stops, direction, hold, max_gap_days=maxgap)
                if len(t):
                    t["family"] = fam; t["tf"] = tf
                    trades.append(t)
                    print(tf, fam, direction, "signals", len(idx), "trades", len(t), flush=True)
        if not trades:
            continue
        tr = pd.concat(trades, ignore_index=True)
        all_rows.append(tr)
    tr = pd.concat(all_rows, ignore_index=True)
    tr["gross_mid_R"] = tr["pnl_R"] + tr["spread_R"]
    tr.to_csv(out / f"{args.tag}_trades.csv", index=False)
    rows = []
    for split, (a, b) in SPLITS.items():
        m = (tr["entry_time"] >= pd.Timestamp(a, tz="UTC")) & (tr["entry_time"] < pd.Timestamp(b, tz="UTC"))
        sub = tr.loc[m]
        for (tf, fam, direction, target), g in sub.groupby(["tf", "family", "direction", "target_R"]):
            rows.append({"split": split, "tf": tf, "family": fam, "direction": direction,
                         "target_R": target, **summarize(g)})
    summ = pd.DataFrame(rows)
    summ.to_csv(out / f"{args.tag}_summary.csv", index=False)
    for split in ("PAST", "DEV", "VAL"):
        print(f"\n=== {split} ===")
        x = summ[summ.split == split].sort_values(["tf", "mean_R"], ascending=[True, False])
        print(x.to_string(index=False))
    print("total rows", len(tr))


if __name__ == "__main__":
    main()

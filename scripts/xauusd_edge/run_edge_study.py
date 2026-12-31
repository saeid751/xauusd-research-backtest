#!/usr/bin/env python3
"""Cost-aware XAUUSD M5 price-action edge study on Dukascopy Bid/Ask bars.

This implements a pre-registered, small set of mechanical hypotheses inspired by
the user's statistical-edge proposal (liquidity sweep/reclaim, failed breakout,
volatility compression breakout, trend pullback, NY opening-range breakout,
Donchian baseline, range mean reversion).

Execution:
- signals use closed bid M5 bars only;
- entry is the NEXT bar open (long at Ask, short at Bid);
- exits use opposite side (long exits at Bid, short exits at Ask);
- stop is structural with 0.5..2.0 ATR limits;
- targets 1R/2R/3R, time stop 24 bars (2h), forced flat at NY 16:00 / large gaps;
- intra-bar ambiguity is resolved STOP-FIRST.

Splits:
- DEV:   2020-01-01..2022-12-31
- VAL:   2023-01-01..2024-12-31
- TEST:  2025-01-01..2026-11-30 (LOCKBOX: do not inspect until rules are frozen)
- PAST:  2011-05..2019-12 (sparse, descriptive robustness only)

No parameter search is performed by this script.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

TARGETS = (1.0, 2.0, 3.0)
MAX_HOLD = 24  # M5 bars = 2 hours
COOLDOWN = 24  # same family/direction episode de-dup
SPLITS = {
    "PAST": ("2011-01-01", "2020-01-01"),
    "DEV": ("2020-01-01", "2023-01-01"),
    "VAL": ("2023-01-01", "2025-01-01"),
    "TEST": ("2025-01-01", "2027-01-01"),
}


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    idx = d.index
    ny = idx.tz_convert("America/New_York")
    lon = idx.tz_convert("Europe/London")
    ny_min = ny.hour * 60 + ny.minute
    lon_min = lon.hour * 60 + lon.minute
    in_ny = (ny_min >= 9 * 60 + 30) & (ny_min < 16 * 60)
    in_lon = (lon_min >= 8 * 60) & (lon_min < 16 * 60 + 30)
    in_asia = (idx.hour * 60 + idx.minute) < 6 * 60
    d["session"] = np.where(in_ny, "NY", np.where(in_lon, "LONDON", np.where(in_asia, "ASIA", "OTHER")))
    d["in_ny"] = in_ny
    d["in_lon"] = in_lon
    d["in_asia"] = in_asia
    ny_date = pd.Series(ny.date, index=idx)
    utc_date = pd.Series(idx.date, index=idx)
    d["ny_date"] = ny_date
    d["utc_date"] = utc_date
    d["ny_min"] = ny_min

    o, h, l, c = d["bid_open"], d["bid_high"], d["bid_low"], d["bid_close"]
    prev_c = c.shift(1)
    tr = pd.concat([(h - l), (h - prev_c).abs(), (l - prev_c).abs()], axis=1).max(axis=1)
    d["atr"] = tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    d["atr_pct"] = d["atr"].rolling(500, min_periods=200).rank(pct=True)
    diff = c.diff().abs()
    d["er20"] = (c - c.shift(20)).abs() / diff.rolling(20, min_periods=20).sum().replace(0, np.nan)
    d["ema20"] = c.ewm(span=20, adjust=False, min_periods=20).mean()
    d["ema50"] = c.ewm(span=50, adjust=False, min_periods=50).mean()
    d["ema200"] = c.ewm(span=200, adjust=False, min_periods=200).mean()

    # Previous UTC-day high/low (previous available trading day in data)
    daily = d.groupby("utc_date").agg(dh=("bid_high", "max"), dl=("bid_low", "min"))
    daily["pdh"] = daily["dh"].shift(1)
    daily["pdl"] = daily["dl"].shift(1)
    d["pdh"] = d["utc_date"].map(daily["pdh"])
    d["pdl"] = d["utc_date"].map(daily["pdl"])

    d["prev20_high"] = h.shift(1).rolling(20, min_periods=20).max()
    d["prev20_low"] = l.shift(1).rolling(20, min_periods=20).min()
    d["hh12"] = h.shift(1).rolling(12, min_periods=12).max()
    d["ll12"] = l.shift(1).rolling(12, min_periods=12).min()
    width12 = d["hh12"] - d["ll12"]
    d["width12_pct"] = width12.rolling(500, min_periods=200).rank(pct=True)
    d["hh40"] = h.shift(1).rolling(40, min_periods=40).max()
    d["ll40"] = l.shift(1).rolling(40, min_periods=40).min()
    d["hh20"] = h.shift(1).rolling(20, min_periods=20).max()

    # NY opening range: 08:30..08:59 NY local
    or_mask = (ny_min >= 8 * 60 + 30) & (ny_min < 9 * 60)
    or_bars = d.loc[or_mask].groupby("ny_date").agg(or_high=("bid_high", "max"), or_low=("bid_low", "min"))
    d["or_high"] = d["ny_date"].map(or_bars["or_high"])
    d["or_low"] = d["ny_date"].map(or_bars["or_low"])
    return d


def dedup_indices(cond: np.ndarray, cooldown: int) -> np.ndarray:
    idx = np.flatnonzero(cond)
    if len(idx) == 0:
        return idx
    keep = [idx[0]]
    last = idx[0]
    for i in idx[1:]:
        if i - last >= cooldown:
            keep.append(i)
            last = i
    return np.asarray(keep, dtype=np.int64)


def signal_sets(d: pd.DataFrame) -> dict[str, dict[str, tuple[np.ndarray, np.ndarray]]]:
    """Return family -> {LONG/SHORT: (signal_indices, stop_prices)}."""
    o, h, l, c = (d[x].to_numpy(float) for x in ("bid_open", "bid_high", "bid_low", "bid_close"))
    atr = d["atr"].to_numpy(float)
    atr_prev = np.r_[np.nan, atr[:-1]]
    pdh, pdl = d["pdh"].to_numpy(float), d["pdl"].to_numpy(float)
    p20h, p20l = d["prev20_high"].to_numpy(float), d["prev20_low"].to_numpy(float)
    hh12, ll12 = d["hh12"].to_numpy(float), d["ll12"].to_numpy(float)
    wpct = d["width12_pct"].to_numpy(float)
    ema20, ema50, ema200 = (d[x].to_numpy(float) for x in ("ema20", "ema50", "ema200"))
    hh20 = d["hh20"].to_numpy(float)
    rng = h - l
    body = np.abs(c - o)
    upper_close = np.where(rng > 0, (c - l) / rng, np.nan)
    lower_close = np.where(rng > 0, (h - c) / rng, np.nan)
    er = d["er20"].to_numpy(float)
    hh40, ll40 = d["hh40"].to_numpy(float), d["ll40"].to_numpy(float)
    orh, orl = d["or_high"].to_numpy(float), d["or_low"].to_numpy(float)
    ny_min = d["ny_min"].to_numpy(int)
    ny_date = d["ny_date"].to_numpy()

    out: dict[str, dict[str, tuple[np.ndarray, np.ndarray]]] = {}

    # F1: PDH/PDL liquidity sweep & reclaim
    dep_l = pdl - l
    dep_s = h - pdh
    long = (l < pdl) & (c > pdl) & (c > o) & (dep_l >= 0.10 * atr) & (dep_l <= 0.80 * atr) & np.isfinite(pdl)
    short = (h > pdh) & (c < pdh) & (c < o) & (dep_s >= 0.10 * atr) & (dep_s <= 0.80 * atr) & np.isfinite(pdh)
    out["pdhl_sweep"] = {
        "LONG": (dedup_indices(long, COOLDOWN), np.where(long, l - 0.15 * atr, np.nan)),
        "SHORT": (dedup_indices(short, COOLDOWN), np.where(short, h + 0.15 * atr, np.nan)),
    }

    # F2: prior-20-bar sweep & reclaim
    long = (l < p20l) & (c > p20l) & (c > o) & ((p20l - l) >= 0.10 * atr) & ((p20l - l) <= 0.80 * atr)
    short = (h > p20h) & (c < p20h) & (c < o) & ((h - p20h) >= 0.10 * atr) & ((h - p20h) <= 0.80 * atr)
    out["range20_sweep"] = {
        "LONG": (dedup_indices(long, COOLDOWN), np.where(long, l - 0.15 * atr, np.nan)),
        "SHORT": (dedup_indices(short, COOLDOWN), np.where(short, h + 0.15 * atr, np.nan)),
    }

    # F3: volatility compression breakout (12-bar range bottom 20%, strong breakout bar)
    long = (wpct <= 0.20) & (c > hh12) & (c > o) & (upper_close >= 0.75) & (rng >= 1.5 * atr_prev)
    short = (wpct <= 0.20) & (c < ll12) & (c < o) & (lower_close >= 0.75) & (rng >= 1.5 * atr_prev)
    out["compression_breakout"] = {
        "LONG": (dedup_indices(long, COOLDOWN), np.where(long, l - 0.10 * atr, np.nan)),
        "SHORT": (dedup_indices(short, COOLDOWN), np.where(short, h + 0.10 * atr, np.nan)),
    }

    # F4: trend pullback (EMA stack + pullback to EMA20 + bullish/bearish close)
    long = (ema20 > ema50) & (ema50 > ema200) & (l <= ema20) & (c > ema20) & (c > o) & ((hh20 - l) >= 0.5 * atr) & ((hh20 - l) <= 3.0 * atr)
    # short pullback distance measured from prior 20-bar low
    p20l_shift = d["bid_low"].shift(1).rolling(20, min_periods=20).min().to_numpy(float)
    short = (ema20 < ema50) & (ema50 < ema200) & (h >= ema20) & (c < ema20) & (c < o) & ((h - p20l_shift) >= 0.5 * atr) & ((h - p20l_shift) <= 3.0 * atr)
    out["trend_pullback"] = {
        "LONG": (dedup_indices(long, COOLDOWN), np.where(long, l - 0.15 * atr, np.nan)),
        "SHORT": (dedup_indices(short, COOLDOWN), np.where(short, h + 0.15 * atr, np.nan)),
    }

    # F5: NY opening range breakout (08:30-09:00 range, entry window 09:00-11:00 NY)
    win = (ny_min >= 9 * 60) & (ny_min < 11 * 60)
    long_cond = win & np.isfinite(orh) & (c > orh + 0.10 * atr) & (c > o) & (rng > 0) & (body / rng >= 0.60)
    short_cond = win & np.isfinite(orl) & (c < orl - 0.10 * atr) & (c < o) & (rng > 0) & (body / rng >= 0.60)
    # first signal per NY date per direction
    def first_per_day(cond):
        s = pd.Series(np.flatnonzero(cond), index=ny_date[cond])
        # keep first occurrence per date
        keep = []
        seen = set()
        for pos, dt in zip(np.flatnonzero(cond), ny_date[cond]):
            if dt not in seen:
                seen.add(dt); keep.append(pos)
        return np.asarray(keep, dtype=np.int64)
    mid = (orh + orl) / 2.0
    out["ny_orb"] = {
        "LONG": (first_per_day(long_cond), np.where(long_cond, mid, np.nan)),
        "SHORT": (first_per_day(short_cond), np.where(short_cond, mid, np.nan)),
    }

    # F6: Donchian 20 breakout baseline (stop = 2 ATR from signal close)
    long = (c > p20h) & (c > o)
    short = (c < p20l) & (c < o)
    out["donchian20"] = {
        "LONG": (dedup_indices(long, COOLDOWN), np.where(long, c - 2.0 * atr, np.nan)),
        "SHORT": (dedup_indices(short, COOLDOWN), np.where(short, c + 2.0 * atr, np.nan)),
    }

    # F7: range mean reversion (weak trend ER<0.25, 40-bar range, price in bottom/top 10%)
    width40 = hh40 - ll40
    in_range = np.isfinite(width40) & (width40 > 0) & (er < 0.25)
    long = in_range & (l <= ll40 + 0.10 * width40) & (c > o) & (c > d["bid_high"].shift(1).to_numpy(float))
    short = in_range & (h >= hh40 - 0.10 * width40) & (c < o) & (c < d["bid_low"].shift(1).to_numpy(float))
    out["range_mr"] = {
        "LONG": (dedup_indices(long, COOLDOWN), np.where(long, ll40 - 0.20 * atr, np.nan)),
        "SHORT": (dedup_indices(short, COOLDOWN), np.where(short, hh40 + 0.20 * atr, np.nan)),
    }
    return out


def simulate_side(d: pd.DataFrame, sig_idx: np.ndarray, stop_arr: np.ndarray, direction: str,
                  targets=TARGETS, max_hold=MAX_HOLD) -> pd.DataFrame:
    n = len(d)
    ts = d.index
    o = d["ask_open"].to_numpy(float) if direction == "LONG" else d["bid_open"].to_numpy(float)
    hi = d["bid_high"].to_numpy(float) if direction == "LONG" else d["ask_high"].to_numpy(float)
    lo = d["bid_low"].to_numpy(float) if direction == "LONG" else d["ask_low"].to_numpy(float)
    cl = d["bid_close"].to_numpy(float) if direction == "LONG" else d["ask_close"].to_numpy(float)
    op_opp = d["bid_open"].to_numpy(float) if direction == "LONG" else d["ask_open"].to_numpy(float)
    atr = d["atr"].to_numpy(float)
    ny_min = d["ny_min"].to_numpy(int)
    ny_date = d["ny_date"].to_numpy()
    session = d["session"].to_numpy()
    atr_pct = d["atr_pct"].to_numpy(float)
    er = d["er20"].to_numpy(float)
    spread = d["spread"].to_numpy(float)
    ns = ts.asi8 if hasattr(ts, "asi8") else ts.view("int64")

    rows = []
    for i in sig_idx:
        j0 = i + 1
        if j0 >= n:
            continue
        # skip if entry bar is separated by a long gap from signal bar
        if (ns[j0] - ns[i]) > 30 * 60 * 1_000_000_000:
            continue
        entry = o[j0]
        stop = stop_arr[i]
        a = atr[i]
        if not (np.isfinite(entry) and np.isfinite(stop) and np.isfinite(a) and a > 0):
            continue
        risk = (entry - stop) if direction == "LONG" else (stop - entry)
        if risk <= 0:
            continue
        if risk > 2.0 * a:
            continue
        if risk < 0.5 * a:
            risk = 0.5 * a
            stop = entry - risk if direction == "LONG" else entry + risk
        tps = {r: (entry + r * risk if direction == "LONG" else entry - r * risk) for r in targets}
        hit = {r: None for r in targets}
        exit_stop_price = None
        exit_close_price = None
        exit_idx = None
        exit_reason = None
        warmup = 14
        ny_entry_date = ny_date[j0]
        entry_ny_min = ny_min[j0]
        max_j = min(j0 + max_hold - 1, n - 1)
        for j in range(j0, max_j + 1):
            # gap / day boundary / NY 16:00 flat
            if j > j0:
                if (ns[j] - ns[j - 1]) > 2 * 3600 * 1_000_000_000:
                    exit_idx = j - 1; exit_reason = "gap"
                    break
                if ny_entry_date != ny_date[j] and entry_ny_min < 16 * 60:
                    exit_idx = j - 1; exit_reason = "day_end"
                    break
                if entry_ny_min < 16 * 60 and ny_min[j] >= 16 * 60:
                    exit_idx = j - 1; exit_reason = "ny_close"
                    break
            # stop check first (stop-first ambiguity rule)
            if direction == "LONG":
                if op_opp[j] <= stop:
                    exit_stop_price = op_opp[j]; exit_idx = j; exit_reason = "stop_gap"; break
                if lo[j] <= stop:
                    exit_stop_price = stop; exit_idx = j; exit_reason = "stop"; break
            else:
                if op_opp[j] >= stop:
                    exit_stop_price = op_opp[j]; exit_idx = j; exit_reason = "stop_gap"; break
                if hi[j] >= stop:
                    exit_stop_price = stop; exit_idx = j; exit_reason = "stop"; break
            # target checks
            for r in targets:
                if hit[r] is not None:
                    continue
                if direction == "LONG":
                    if op_opp[j] >= tps[r]:
                        hit[r] = (j, op_opp[j], "target_gap")
                    elif hi[j] >= tps[r]:
                        hit[r] = (j, tps[r], "target")
                else:
                    if op_opp[j] <= tps[r]:
                        hit[r] = (j, op_opp[j], "target_gap")
                    elif lo[j] <= tps[r]:
                        hit[r] = (j, tps[r], "target")
        if exit_stop_price is not None:
            final_stop = exit_stop_price
        else:
            final_stop = None
        # if loop ended by exhaustion
        if exit_idx is None:
            exit_idx = max_j
            exit_reason = "time"
        # time exit fill uses close of exit_idx; if stop/break happened earlier it's set above
        row_base = {
            "signal_time": ts[i], "entry_time": ts[j0], "direction": direction,
            "entry": entry, "stop": stop, "risk": risk, "atr": a,
            "session": session[j0], "atr_pct": atr_pct[i], "er20": er[i],
            "spread": spread[j0], "spread_R": spread[j0] / risk,
        }
        for r in targets:
            if hit[r] is not None:
                ex_j, ex_price, ex_reason = hit[r]
            elif final_stop is not None:
                ex_j, ex_price, ex_reason = exit_idx, final_stop, exit_reason
            else:
                ex_j, ex_price, ex_reason = exit_idx, cl[exit_idx], exit_reason
            pnl = (ex_price - entry) / risk if direction == "LONG" else (entry - ex_price) / risk
            rows.append({**row_base, "target_R": r, "exit_time": ts[ex_j], "exit_price": ex_price,
                         "exit_reason": ex_reason, "bars_held": ex_j - j0 + 1, "pnl_R": pnl})
    return pd.DataFrame(rows)


def summarize(t: pd.DataFrame) -> dict:
    if len(t) == 0:
        return {"n": 0, "mean_R": np.nan, "median_R": np.nan, "win_rate": np.nan, "PF": np.nan,
                "total_R": 0.0, "std_R": np.nan, "t_stat": np.nan}
    r = t["pnl_R"].to_numpy(float)
    wins = r[r > 0].sum()
    losses = -r[r < 0].sum()
    return {
        "n": len(r), "mean_R": float(r.mean()), "median_R": float(np.median(r)),
        "win_rate": float((r > 0).mean()), "PF": float(wins / losses) if losses > 0 else float("inf"),
        "total_R": float(r.sum()), "std_R": float(r.std(ddof=1)) if len(r) > 1 else np.nan,
        "t_stat": float(r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))) if len(r) > 1 and r.std(ddof=1) > 0 else np.nan,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--m5", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", default="edge")
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    df = pd.read_parquet(args.m5)
    print("bars", len(df), df.index.min(), df.index.max(), flush=True)
    d = build_features(df)
    print("features done", flush=True)
    sigs = signal_sets(d)
    trades = []
    for fam, sides in sigs.items():
        for direction, (idx, stops) in sides.items():
            t = simulate_side(d, idx, stops, direction)
            if len(t):
                t["family"] = fam
                trades.append(t)
                print(fam, direction, "signals", len(idx), "trades", len(t), flush=True)
    tr = pd.concat(trades, ignore_index=True)
    tr["year"] = tr["entry_time"].dt.year
    tr.to_csv(out / f"{args.tag}_trades.csv", index=False)
    tr.to_parquet(out / f"{args.tag}_trades.parquet")

    # summaries (do NOT print TEST)
    rows = []
    for split, (a, b) in SPLITS.items():
        m = (tr["entry_time"] >= pd.Timestamp(a, tz="UTC")) & (tr["entry_time"] < pd.Timestamp(b, tz="UTC"))
        sub = tr.loc[m]
        for (fam, direction, target), g in sub.groupby(["family", "direction", "target_R"]):
            s = summarize(g)
            rows.append({"split": split, "family": fam, "direction": direction, "target_R": target, **s})
    summ = pd.DataFrame(rows)
    summ.to_csv(out / f"{args.tag}_summary.csv", index=False)
    print("\n=== DEV summary (sorted by mean_R) ===")
    dev = summ[summ.split == "DEV"].sort_values("mean_R", ascending=False)
    print(dev.to_string(index=False))
    print("\n=== VAL summary (pre-registered split, no tuning) ===")
    val = summ[summ.split == "VAL"].sort_values("mean_R", ascending=False)
    print(val.to_string(index=False))
    print("\nrows", len(tr), "families", tr.family.nunique())


if __name__ == "__main__":
    main()

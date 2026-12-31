#!/usr/bin/env python3
"""Validation of the two surviving candidate families with Bid/Ask costs.

Candidates:
A) H4 trend pullback (EMA20>EMA50>EMA200, pullback to EMA20, close back above,
   stop = pullback low - 0.5 ATR, target 3R, max hold 20 H4 bars), both sides.
B) D1 Donchian-20 long breakout (close > prior 20-day high and up day,
   stop = signal close - 2 ATR, target 2R, max hold 20 D1 bars), long only.

Adds:
- split/period statistics (net Bid/Ask, spread stress);
- matched random-entry benchmark (local +/-window and global same split);
- parameter stability (targets, stop buffer / channel length);
- single-position portfolio simulation at 0.5% risk per trade vs buy & hold.

NOTE: 2025-2026 was already visible in exploratory output, so it is treated as
post-discovery confirmation, NOT as a virgin lockbox.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_htf_study as E  # noqa: E402

RNG_SEED = 20261231
SPLITS = {
    "PAST": ("2011-01-01", "2020-01-01"),
    "DEV": ("2020-01-01", "2023-01-01"),
    "VAL": ("2023-01-01", "2025-01-01"),
    "TEST": ("2025-01-01", "2027-01-01"),
}


def h4_candidate_trades(d: pd.DataFrame, direction: str, target=3.0, stop_buffer=0.5,
                        hold=20) -> pd.DataFrame:
    sig = E.signals(d)["trend_pullback"][direction]
    idx, stops, _ = sig
    # rebuild stop with requested buffer
    l = d["bid_low"].to_numpy(float); h = d["bid_high"].to_numpy(float)
    atr = d["atr"].to_numpy(float)
    stops2 = np.where(np.isfinite(stops), (l - stop_buffer * atr) if direction == "LONG" else (h + stop_buffer * atr), np.nan)
    return E.simulate(d, idx, stops2, direction, hold, targets=(1.0, 2.0, 3.0), max_gap_days=5.0)


def d1_candidate_trades(d: pd.DataFrame, direction="LONG", lookback=20, k=2.0, hold=20) -> pd.DataFrame:
    o = d["bid_open"].to_numpy(float); c = d["bid_close"].to_numpy(float)
    h = d["bid_high"].to_numpy(float); l = d["bid_low"].to_numpy(float); atr = d["atr"].to_numpy(float)
    if direction == "LONG":
        ph = pd.Series(h).shift(1).rolling(lookback, min_periods=lookback).max().to_numpy()
        cond = (c > ph) & (c > o)
        stops = np.where(cond, c - k * atr, np.nan)
    else:
        pl = pd.Series(l).shift(1).rolling(lookback, min_periods=lookback).min().to_numpy()
        cond = (c < pl) & (c < o)
        stops = np.where(cond, c + k * atr, np.nan)
    idx = E.dedup(cond, 5)
    return E.simulate(d, idx, stops, direction, hold, targets=(1.0, 2.0, 3.0), max_gap_days=8.0)


def stats(r: np.ndarray) -> dict:
    if len(r) == 0:
        return dict(n=0, mean_R=np.nan, median_R=np.nan, win_rate=np.nan, PF=np.nan, total_R=0.0, t_stat=np.nan)
    wins = r[r > 0].sum(); losses = -r[r < 0].sum()
    return dict(n=len(r), mean_R=float(r.mean()), median_R=float(np.median(r)),
                win_rate=float((r > 0).mean()), PF=float(wins / losses) if losses > 0 else float("inf"),
                total_R=float(r.sum()),
                t_stat=float(r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))) if len(r) > 1 and r.std(ddof=1) > 0 else np.nan)


def block_bootstrap_p(r: np.ndarray, block: int = 7, reps: int = 5000, seed=RNG_SEED) -> float:
    """One-sided moving-block bootstrap p-value for H0: mean <= 0."""
    rng = np.random.default_rng(seed)
    n = len(r)
    if n < 10:
        return np.nan
    nb = max(1, n // block)
    starts = np.arange(0, n)
    means = np.empty(reps)
    for b in range(reps):
        s = rng.choice(starts, size=nb, replace=True)
        idx = np.concatenate([np.arange(x, x + block) % n for x in s])[:n]
        means[b] = r.mean() if len(idx) == 0 else r[idx].mean()
    # centered bootstrap under H0
    centered = means - r.mean()
    p = (np.sum(centered >= r.mean()) + 1) / (reps + 1)
    # equivalent: P(boot_mean_centered >= observed)
    return float(p)


def simulate_random_entries(d: pd.DataFrame, n: int, direction: str, split: str, window_days: int,
                            risk_atr: float, target_R: float, hold: int, max_gap_days: float,
                            anchor_times=None, rng=None) -> float:
    """Return mean R of n random entries with same rules; anchor around actual trade dates if given."""
    o = d["ask_open"].to_numpy(float) if direction == "LONG" else d["bid_open"].to_numpy(float)
    opp_o = d["bid_open"].to_numpy(float) if direction == "LONG" else d["ask_open"].to_numpy(float)
    hi = d["bid_high"].to_numpy(float) if direction == "LONG" else d["ask_high"].to_numpy(float)
    lo = d["bid_low"].to_numpy(float) if direction == "LONG" else d["ask_low"].to_numpy(float)
    cl = d["bid_close"].to_numpy(float) if direction == "LONG" else d["ask_close"].to_numpy(float)
    atr = d["atr"].to_numpy(float)
    ts = d.index
    ns = ts.asi8 if hasattr(ts, "asi8") else ts.view("int64")
    gap_lim = int(max_gap_days * 86400 * 1e9)
    a, b = SPLITS[split]
    lo_t, hi_t = pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC")
    eligible = np.flatnonzero((ts >= lo_t) & (ts < hi_t) & np.isfinite(atr) & (atr > 0))
    if len(eligible) == 0:
        return np.nan
    res = []
    for k in range(n):
        if anchor_times is not None:
            t0 = anchor_times[k]
            near = eligible[(ts[eligible] >= t0 - pd.Timedelta(days=window_days)) &
                            (ts[eligible] <= t0 + pd.Timedelta(days=window_days))]
            pool = near if len(near) > 0 else eligible
        else:
            pool = eligible
        i = int(rng.choice(pool))
        j0 = i + 1
        if j0 >= len(d):
            continue
        entry = o[j0]; risk = risk_atr * atr[i]
        if not (np.isfinite(entry) and np.isfinite(risk) and risk > 0):
            continue
        stop = entry - risk if direction == "LONG" else entry + risk
        tp = entry + target_R * risk if direction == "LONG" else entry - target_R * risk
        hit = None; stop_exit = None; exit_idx = None; reason = None
        max_j = min(j0 + hold - 1, len(d) - 1)
        for j in range(j0, max_j + 1):
            if j > j0 and (ns[j] - ns[j - 1]) > gap_lim:
                exit_idx = j - 1; reason = "gap"; break
            if direction == "LONG":
                if opp_o[j] <= stop: stop_exit = opp_o[j]; exit_idx = j; reason = "stop_gap"; break
                if lo[j] <= stop: stop_exit = stop; exit_idx = j; reason = "stop"; break
                if opp_o[j] >= tp: hit = (j, opp_o[j]); break
                if hi[j] >= tp: hit = (j, tp); break
            else:
                if opp_o[j] >= stop: stop_exit = opp_o[j]; exit_idx = j; reason = "stop_gap"; break
                if hi[j] >= stop: stop_exit = stop; exit_idx = j; reason = "stop"; break
                if opp_o[j] <= tp: hit = (j, opp_o[j]); break
                if lo[j] <= tp: hit = (j, tp); break
        if hit is not None:
            ej, ep = hit
        elif stop_exit is not None:
            ej, ep = exit_idx, stop_exit
        else:
            ej = max_j; ep = cl[ej]
        pnl = (ep - entry) / risk if direction == "LONG" else (entry - ep) / risk
        res.append(pnl)
    return float(np.mean(res)) if res else np.nan


def portfolio_stats(trades: pd.DataFrame, risk_frac=0.005) -> dict:
    """Single-position sequential portfolio; trades are taken only if flat."""
    t = trades.sort_values("entry_time").drop_duplicates("entry_time")
    eq = 1.0; peak = 1.0; mdd = 0.0; taken = []
    last_exit = None
    for _, row in t.iterrows():
        if last_exit is not None and row["entry_time"] <= last_exit:
            continue
        r = float(row["pnl_R"])
        eq *= (1.0 + risk_frac * r)
        peak = max(peak, eq); mdd = min(mdd, eq / peak - 1.0)
        taken.append((row["entry_time"], row["exit_time"], r, eq))
        last_exit = row["exit_time"]
    if not taken:
        return dict(trades=0, total_R=0.0, final_equity=1.0, cagr=np.nan, maxDD=0.0, sharpe=np.nan)
    tt = pd.DataFrame(taken, columns=["entry_time", "exit_time", "R", "equity"])
    years = (tt["exit_time"].max() - tt["entry_time"].min()).days / 365.25
    cagr = eq ** (1 / years) - 1 if years > 0 and eq > 0 else np.nan
    rr = tt["R"].to_numpy(float)
    trades_per_year = len(rr) / years if years > 0 else np.nan
    sharpe = rr.mean() / rr.std(ddof=1) * np.sqrt(trades_per_year) if len(rr) > 1 and rr.std(ddof=1) > 0 else np.nan
    return dict(trades=len(tt), total_R=float(rr.sum()), final_equity=float(eq), cagr=float(cagr),
                maxDD=float(mdd), sharpe=float(sharpe))


def main() -> None:
    out = Path("/tmp/xau_edge")
    h4 = E.features(pd.read_parquet("/tmp/xau_edge/h4.parquet"))
    d1 = E.features(pd.read_parquet("/tmp/xau_edge/d1.parquet"))
    rng = np.random.default_rng(RNG_SEED)
    summary_rows = []
    random_rows = []

    # ---------------- Candidate A: H4 trend pullback ----------------
    h4_long = h4_candidate_trades(h4, "LONG")
    h4_short = h4_candidate_trades(h4, "SHORT")
    for direction, tr in (("LONG", h4_long), ("SHORT", h4_short)):
        for split, (a, b) in SPLITS.items():
            m = (tr.entry_time >= pd.Timestamp(a, tz="UTC")) & (tr.entry_time < pd.Timestamp(b, tz="UTC"))
            for target in (1.0, 2.0, 3.0):
                r = tr.loc[m & (tr.target_R == target), "pnl_R"].to_numpy(float)
                s = stats(r)
                s.update(family="h4_trend_pullback", direction=direction, split=split, target_R=target)
                s["bootstrap_p"] = block_bootstrap_p(r) if len(r) else np.nan
                summary_rows.append(s)
        # random benchmark for target 3R on DEV and VAL
        tr3 = tr[tr.target_R == 3.0]
        for split, (a, b) in SPLITS.items():
            m = (tr3.entry_time >= pd.Timestamp(a, tz="UTC")) & (tr3.entry_time < pd.Timestamp(b, tz="UTC"))
            r = tr3.loc[m, "pnl_R"].to_numpy(float)
            if len(r) < 10:
                continue
            risk_atr = float(np.median(tr3.loc[m, "risk"] / tr3.loc[m, "atr"]))
            for mode, window in (("local_10d", 10), ("global_split", 100000)):
                reps = 300
                means = [simulate_random_entries(h4, len(r), direction, split, window, risk_atr, 3.0, 20, 5.0,
                                                 anchor_times=tr3.loc[m, "entry_time"].to_list() if "local" in mode else None,
                                                 rng=rng) for _ in range(reps)]
                means = np.asarray([x for x in means if np.isfinite(x)])
                random_rows.append(dict(family="h4_trend_pullback", direction=direction, split=split,
                                        mode=mode, target_R=3.0, n=len(r), actual_mean=float(r.mean()),
                                        random_mean=float(means.mean()), random_p95=float(np.quantile(means, 0.95)),
                                        p_value=float((np.sum(means >= r.mean()) + 1) / (len(means) + 1))))

    # ---------------- Candidate B: D1 Donchian long ----------------
    d1_long = d1_candidate_trades(d1, "LONG", 20, 2.0, 20)
    for split, (a, b) in SPLITS.items():
        m = (d1_long.entry_time >= pd.Timestamp(a, tz="UTC")) & (d1_long.entry_time < pd.Timestamp(b, tz="UTC"))
        for target in (1.0, 2.0, 3.0):
            r = d1_long.loc[m & (d1_long.target_R == target), "pnl_R"].to_numpy(float)
            s = stats(r)
            s.update(family="d1_donchian20_long", direction="LONG", split=split, target_R=target)
            s["bootstrap_p"] = block_bootstrap_p(r) if len(r) else np.nan
            summary_rows.append(s)
    d1_2 = d1_long[d1_long.target_R == 2.0]
    for split, (a, b) in SPLITS.items():
        m = (d1_2.entry_time >= pd.Timestamp(a, tz="UTC")) & (d1_2.entry_time < pd.Timestamp(b, tz="UTC"))
        r = d1_2.loc[m, "pnl_R"].to_numpy(float)
        if len(r) < 10:
            continue
        risk_atr = float(np.median(d1_2.loc[m, "risk"] / d1_2.loc[m, "atr"]))
        for mode, window in (("local_60d", 60), ("global_split", 100000)):
            reps = 300
            means = [simulate_random_entries(d1, len(r), "LONG", split, window, risk_atr, 2.0, 20, 8.0,
                                             anchor_times=d1_2.loc[m, "entry_time"].to_list() if "local" in mode else None,
                                             rng=rng) for _ in range(reps)]
            means = np.asarray([x for x in means if np.isfinite(x)])
            random_rows.append(dict(family="d1_donchian20_long", direction="LONG", split=split,
                                    mode=mode, target_R=2.0, n=len(r), actual_mean=float(r.mean()),
                                    random_mean=float(means.mean()), random_p95=float(np.quantile(means, 0.95)),
                                    p_value=float((np.sum(means >= r.mean()) + 1) / (len(means) + 1))))

    summ = pd.DataFrame(summary_rows)
    summ.to_csv(out / "validation_summary.csv", index=False)
    rnd = pd.DataFrame(random_rows)
    rnd.to_csv(out / "validation_random_benchmark.csv", index=False)

    print("=== CANDIDATE SUMMARY (net Bid/Ask) ===")
    cols = ["family", "direction", "split", "target_R", "n", "mean_R", "median_R", "win_rate", "PF", "total_R", "t_stat", "bootstrap_p"]
    print(summ[cols].sort_values(["family", "direction", "target_R", "split"]).round(3).to_string(index=False))
    print("\n=== MATCHED RANDOM-ENTRY BENCHMARK ===")
    print(rnd.round(3).to_string(index=False))

    print("\n=== PORTFOLIO (0.5% risk/trade, one position) ===")
    for name, tr in (("h4_trend_pullback_LONG_3R", h4_long[h4_long.target_R == 3.0]),
                     ("h4_trend_pullback_SHORT_3R", h4_short[h4_short.target_R == 3.0]),
                     ("d1_donchian20_LONG_2R", d1_2)):
        for split, (a, b) in list(SPLITS.items()) + [("ALL", ("2011-01-01", "2027-01-01"))]:
            m = (tr.entry_time >= pd.Timestamp(a, tz="UTC")) & (tr.entry_time < pd.Timestamp(b, tz="UTC"))
            print(name, split, portfolio_stats(tr.loc[m]))
        # combined both sides for H4
    both = pd.concat([h4_long[h4_long.target_R == 3.0], h4_short[h4_short.target_R == 3.0]])
    for split, (a, b) in list(SPLITS.items()) + [("ALL", ("2011-01-01", "2027-01-01"))]:
        m = (both.entry_time >= pd.Timestamp(a, tz="UTC")) & (both.entry_time < pd.Timestamp(b, tz="UTC"))
        print("h4_trend_pullback_BOTH_3R", split, portfolio_stats(both.loc[m]))

    # buy & hold gold (D1 bid close) over 2020-2026 and full
    px = d1["bid_close"]
    for label, a, b in (("FULL", "2011-01-01", "2027-01-01"), ("2020_2026", "2020-01-01", "2027-01-01")):
        p = px.loc[SPLITS["PAST"][0] if label == "FULL" else "2020-01-01":]
        p = p.loc[: "2026-11-30"]
        ret = p.iloc[-1] / p.iloc[0] - 1
        dd = (p / p.cummax() - 1).min()
        years = (p.index[-1] - p.index[0]).days / 365.25
        print("buy_hold", label, dict(total_return=float(ret), cagr=float((1 + ret) ** (1 / years) - 1), maxDD=float(dd)))

    # parameter stability for D1
    print("\n=== D1 DONCHIAN PARAMETER STABILITY (2R, hold 20) ===")
    rows = []
    for L in (15, 20, 25, 30, 40, 55):
        for k in (1.5, 2.0, 2.5):
            tr = d1_candidate_trades(d1, "LONG", L, k, 20)
            r = tr[tr.target_R == 2.0]
            vals = {}
            for split, (a, b) in SPLITS.items():
                m = (r.entry_time >= pd.Timestamp(a, tz="UTC")) & (r.entry_time < pd.Timestamp(b, tz="UTC"))
                vals[f"n_{split}"] = int(m.sum()); vals[f"mean_{split}"] = float(r.loc[m, "pnl_R"].mean()) if m.sum() else np.nan
            rows.append(dict(lookback=L, stop_atr=k, **vals))
    print(pd.DataFrame(rows).round(3).to_string(index=False))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Full-history Elliott/Fibonacci Retracement+Extension confluence backtest for XAUUSD_o.

Task: EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102 (corrected symbol XAUUSD_o)
Research only. Reads local M1 parquet extracted from LiteFinance MT5 Demo. No orders.
"""
from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path("C:/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd")
OUT = ROOT / "reports/freebuff/xauusd_o_fib_confluence_full_history_20270102"
RAW = ROOT / "litefinance_transfer_staging" / "XAUUSD_O_M1_2004-06_2026-12.parquet"
OUT.mkdir(parents=True, exist_ok=True)

POINT = 0.01
TFS = {
    "M5": ("5min", 5, 0.60, 15),
    "M15": ("15min", 15, 0.60, 45),
    "M30": ("30min", 30, 0.60, 90),
    "H1": ("1h", 60, 0.60, 180),
    "H4": ("4h", 240, 0.50, 720),
    "D1": ("1D", 1440, 0.50, 4320),
    "W1": ("W-MON", 10080, 0.35, 30240),
}
KS = [3, 5]
TOLS = [0.10, 0.15, 0.20]
BUFFER_ATR = 0.5          # structural SL buffer, inside required 0.5..2.0 ATR
MAXH = 200
RISK_PCT = 0.5

RETR_W1 = [0.382, 0.5, 0.618, 0.786]
EXT_A = [0.618, 1.0, 1.272, 1.618, 2.0]
RETR_AB = [0.236, 0.382, 0.5, 0.618, 0.786]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def split_of(t: pd.Timestamp) -> str:
    if t <= pd.Timestamp("2015-12-31"):
        return "DEV"
    if t <= pd.Timestamp("2020-12-31"):
        return "VAL"
    return "HOLDOUT"


def load_m1() -> pd.DataFrame:
    d = pd.read_parquet(RAW)
    d["time"] = pd.to_datetime(d["time"])
    d = d.sort_values("time").set_index("time")
    d = d[~d.index.duplicated(keep="first")]
    return d


def resample(m1: pd.DataFrame, tf: str) -> pd.DataFrame:
    rule, mins, minfrac, _ = TFS[tf]
    g = m1.resample(rule, origin="start_day", label="left", closed="left")
    z = pd.DataFrame(index=g.size().index)
    z["open"] = g["open"].first()
    z["high"] = g["high"].max()
    z["low"] = g["low"].min()
    z["close"] = g["close"].last()
    z["spread"] = g["spread"].first()
    z["spread_max"] = g["spread"].max()
    z["n"] = g["close"].count()
    z = z[z["n"] >= max(1, int(mins * minfrac))].dropna(subset=["open", "high", "low", "close"])
    z["spread_entry"] = z["spread"].astype(float) * POINT
    z["spread_exit"] = z["spread_max"].astype(float) * POINT
    z["entry_ok"] = z["spread_entry"].notna() & (z["spread_entry"] >= 0)
    z["bar_ok"] = True
    return z


def segs(ix: pd.DatetimeIndex, gap_min: float) -> np.ndarray:
    dif = np.diff(ix.asi8)
    return np.r_[0, np.where(dif > gap_min * 60 * 1e9)[0] + 1, len(ix)]


def pivots(d: pd.DataFrame, k: int, gap_min: float) -> list[dict]:
    h = d["high"].to_numpy()
    l = d["low"].to_numpy()
    ix = d.index
    n = len(d)
    window = 2 * k + 1
    mh = pd.Series(h).rolling(window, center=True, min_periods=window).max().to_numpy()
    ml = pd.Series(l).rolling(window, center=True, min_periods=window).min().to_numpy()
    valid = np.zeros(n, bool)
    cuts = segs(ix, gap_min)
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a > 2 * k:
            valid[a + k:b - k] = True
    ph = valid & (h == mh) & (h > np.r_[h[0], h[:-1]]) & (h >= np.r_[h[1:], h[-1]])
    pl = valid & (l == ml) & (l < np.r_[l[0], l[:-1]]) & (l <= np.r_[l[1:], l[-1]])
    ids = np.flatnonzero(ph | pl)
    typ = np.where(ph[ids], 1, 0)
    pr = np.where(typ == 1, h[ids], l[ids])
    out = []
    for i, t, p in zip(ids, typ, pr):
        ci = int(i + k)
        if out and out[-1]["type"] == int(t):
            better = (p > out[-1]["price"]) if t == 1 else (p < out[-1]["price"])
            if better:
                out[-1] = {"i": int(i), "ci": ci, "type": int(t), "price": float(p),
                           "time": ix[i], "confirm_time": ix[ci]}
        else:
            out.append({"i": int(i), "ci": ci, "type": int(t), "price": float(p),
                        "time": ix[i], "confirm_time": ix[ci]})
    return out


def atr_series(d: pd.DataFrame, gap_min: float) -> np.ndarray:
    out = np.full(len(d), np.nan)
    ix = d.index
    cuts = segs(ix, gap_min)
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a < 15:
            continue
        z = d.iloc[a:b]
        prev = z["close"].shift(1)
        tr = pd.concat([z["high"] - z["low"], (z["high"] - prev).abs(), (z["low"] - prev).abs()], axis=1).max(axis=1)
        out[a:b] = tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean().to_numpy()
    return out


def build_levels(p0, p1, A, B, direction):
    L = abs(p1["price"] - p0["price"])
    LA = abs(A["price"] - p1["price"])
    LB = abs(B["price"] - A["price"])
    levels = []
    for r in RETR_W1:
        levels.append({"price": p1["price"] - direction * L * r, "family": "retracement",
                       "anchor": "RETR_W1", "ratio": r})
    for e in EXT_A:
        levels.append({"price": B["price"] - direction * LA * e, "family": "extension",
                       "anchor": "EXT_A", "ratio": e})
    for r in RETR_AB:
        levels.append({"price": B["price"] - direction * LB * r, "family": "retracement",
                       "anchor": "RETR_AB", "ratio": r})
    for i, lv in enumerate(levels):
        lv["id"] = i
    return levels


def find_cluster(levels, tol, atr, c_price, direction):
    """Return (best_candidate, all_candidates). Candidate = dict with class/zone info."""
    prices = np.array([l["price"] for l in levels])
    anchors = [l["anchor"] for l in levels]
    families = [l["family"] for l in levels]
    cands = {}
    n = len(levels)
    for i in range(n):
        lo = prices[i] - tol
        hi = prices[i] + tol
        idx = [j for j in range(n) if lo <= prices[j] <= hi]
        if len(idx) < 3:
            continue
        anchors_u = sorted(set(anchors[j] for j in idx))
        fams_u = sorted(set(families[j] for j in idx))
        if len(anchors_u) < 2 or len(fams_u) < 2 and len(anchors_u) < 3:
            continue
        if len(anchors_u) >= 3 and len(fams_u) >= 2:
            klass = "MULTI_STRONG"
        elif len(anchors_u) == 2 and len(fams_u) >= 2:
            klass = "MULTI_WEAK"
        elif len(anchors_u) >= 2 and len(fams_u) == 1:
            klass = "SINGLE_FAMILY"
        else:
            continue
        key = tuple(sorted(idx))
        if key in cands:
            continue
        lv = [levels[j] for j in key]
        pmin = min(x["price"] for x in lv)
        pmax = max(x["price"] for x in lv)
        center = float(np.mean([x["price"] for x in lv]))
        zlo = pmin - tol
        zhi = pmax + tol
        has_c = (zlo <= c_price <= zhi)
        cands[key] = {
            "klass": klass,
            "zone_low": float(zlo), "zone_high": float(zhi),
            "zone_mid": float((zlo + zhi) / 2), "zone_width": float(zhi - zlo),
            "level_center": center,
            "n_levels": len(lv),
            "n_anchors": len(anchors_u), "n_families": len(fams_u),
            "anchors": ",".join(anchors_u), "families": ",".join(fams_u),
            "ratios": ",".join(f"{x['anchor']}:{x['ratio']}" for x in lv),
            "level_prices": ",".join(f"{x['anchor']}:{x['ratio']}={x['price']:.2f}" for x in lv),
            "has_c": has_c,
            "width_atr": float((zhi - zlo) / atr) if atr > 0 else np.nan,
            "center_gap_atr": float(abs((zlo + zhi) / 2 - c_price) / atr) if atr > 0 else np.nan,
        }
    # choose best: strong first, then smallest width, then has_c (always true for chosen), then closest center
    prio = {"MULTI_STRONG": 0, "MULTI_WEAK": 1, "SINGLE_FAMILY": 2}
    valid = [c for c in cands.values()]
    if not valid:
        return None, []
    valid.sort(key=lambda c: (0 if c["has_c"] else 1, prio[c["klass"]], c["zone_width"], abs(c["zone_mid"] - c_price)))
    return valid[0], valid


def simulate(op, hi, lo, cl, sp_en, sp_ex, entry_ok, bar_ok, ei, side, stop, tp, maxh):
    n = len(op)
    if ei >= n or not entry_ok[ei] or not np.isfinite(sp_en[ei]):
        return None
    entry = op[ei] + sp_en[ei] if side == 1 else op[ei]
    risk = entry - stop if side == 1 else stop - entry
    if not np.isfinite(risk) or risk <= 0:
        return None
    target = entry + tp * risk if side == 1 else entry - tp * risk
    end = min(n, ei + maxh)
    mae = 0.0
    mfe = 0.0
    for j in range(ei, end):
        if not bar_ok[j]:
            continue
        if side == 1:
            mae = max(mae, (entry - lo[j]) / risk)
            mfe = max(mfe, (hi[j] - entry) / risk)
        else:
            mae = max(mae, (hi[j] + sp_ex[j] - entry) / risk)
            mfe = max(mfe, (entry - lo[j]) / risk)
        if j == ei:
            continue  # deferred: skip entry bar for TP/SL trigger
        if not np.isfinite(sp_ex[j]):
            continue
        if side == 1:
            sl = lo[j] <= stop
            hit = hi[j] >= target
        else:
            sl = hi[j] + sp_ex[j] >= stop
            hit = lo[j] + sp_ex[j] <= target
        if sl:
            return -1.0, j, entry, risk, 1, mae, mfe
        if hit:
            return float(tp), j, entry, risk, 2, mae, mfe
    j = end - 1
    close = cl[j] if side == 1 else cl[j] + sp_ex[j]
    r = (close - entry) / risk if side == 1 else (entry - close) / risk
    return float(r), j, entry, risk, 3, mae, mfe


def portfolio_stats(sub: pd.DataFrame):
    """Apply one-position, max 2/day, daily stop -2R, 0.5% risk compounding."""
    if len(sub) == 0:
        return None
    n_overlap = n_daycap = n_daystop = 0
    taken = []
    last_exit = None
    day = None
    day_count = 0
    day_r = 0.0
    for row in sub.itertuples(index=False):
        et = row.entry_ts if hasattr(row, 'entry_ts') else pd.Timestamp(row.entry_time)
        x_ts = row.exit_ts if hasattr(row, 'exit_ts') else pd.Timestamp(row.exit_time)
        if last_exit is not None and et < last_exit:
            n_overlap += 1
            continue
        d = et.date()
        if d != day:
            day = d
            day_count = 0
            day_r = 0.0
        if day_count >= 2:
            n_daycap += 1
            continue
        if day_r <= -2.0:
            n_daystop += 1
            continue
        taken.append(row)
        last_exit = x_ts
        day_count += 1
        day_r += float(row.result_r)
    if not taken:
        return {"n_exec": 0, "n_skip_overlap": n_overlap, "n_skip_daycap": n_daycap,
                "n_skip_daystop": n_daystop}
    r = np.array([float(x.result_r) for x in taken])
    eq = [1.0]
    peak = 1.0
    maxdd = 0.0
    for x in r:
        v = eq[-1] * (1.0 + (RISK_PCT / 100.0) * x)
        eq.append(v)
        peak = max(peak, v)
        maxdd = max(maxdd, 1.0 - v / peak)
    gross_win = float(r[r > 0].sum())
    gross_loss = float(-r[r < 0].sum())
    cum = np.cumsum(r)
    peak_r = np.maximum.accumulate(cum)
    dd_r = float(np.max(peak_r - cum)) if len(cum) else 0.0
    return {
        "n_exec": int(len(taken)),
        "n_skip_overlap": n_overlap, "n_skip_daycap": n_daycap, "n_skip_daystop": n_daystop,
        "net_R_exec": float(r.sum()), "expectancy_exec": float(r.mean()),
        "win_rate_exec": float((r > 0).mean()),
        "profit_factor_exec": float(gross_win / gross_loss) if gross_loss > 0 else np.nan,
        "maxdd_R_exec": dd_r, "maxdd_pct_exec": float(maxdd),
        "final_equity_exec": float(eq[-1]),
    }


def group_stats(g: pd.DataFrame, split_name: str) -> dict:
    r = g["result_r"].to_numpy(float)
    n = len(r)
    if n == 0:
        return {}
    wins = r[r > 0]
    losses = r[r < 0]
    gross_win = float(wins.sum())
    gross_loss = float(-losses.sum())
    sd = float(r.std(ddof=1)) if n > 1 else np.nan
    ci_lo = ci_hi = np.nan
    if n > 1 and sd > 0:
        ci_lo = float(r.mean() - 1.96 * sd / math.sqrt(n))
        ci_hi = float(r.mean() + 1.96 * sd / math.sqrt(n))
    srt = g.sort_values("entry_time")
    cum = np.cumsum(srt["result_r"].to_numpy(float))
    peak = np.maximum.accumulate(cum)
    dd_r = float(np.max(peak - cum)) if n else 0.0
    months = srt["entry_ts"].dt.to_period("M")
    mg = srt.groupby(months)["result_r"].agg(["count", "sum"])
    out = {
        "split": split_name,
        "n_trades": int(n),
        "n_buys": int((g["direction"] == "UP").sum()),
        "n_sells": int((g["direction"] == "DOWN").sum()),
        "win_rate": float((r > 0).mean()),
        "net_R": float(r.sum()),
        "expectancy_R": float(r.mean()),
        "profit_factor": float(gross_win / gross_loss) if gross_loss > 0 else np.nan,
        "maxdd_R": dd_r,
        "mean_win_R": float(wins.mean()) if len(wins) else np.nan,
        "median_win_R": float(np.median(wins)) if len(wins) else np.nan,
        "mean_loss_R": float(losses.mean()) if len(losses) else np.nan,
        "median_loss_R": float(np.median(losses)) if len(losses) else np.nan,
        "avg_MAE_R": float(g["mae_r"].mean()),
        "avg_MFE_R": float(g["mfe_r"].mean()),
        "ci95_lo_R": ci_lo, "ci95_hi_R": ci_hi,
        "tp_hit_rate": float((g["exit_reason"] == "TP").mean()),
        "sl_rate": float((g["exit_reason"] == "SL").mean()),
        "time_exit_rate": float((g["exit_reason"] == "TIME").mean()),
        "months_traded": int(len(mg)),
        "trades_per_month_avg": float(mg["count"].mean()) if len(mg) else np.nan,
        "monthly_R_median": float(mg["sum"].median()) if len(mg) else np.nan,
        "monthly_R_worst": float(mg["sum"].min()) if len(mg) else np.nan,
        "monthly_R_best": float(mg["sum"].max()) if len(mg) else np.nan,
        "pct_positive_months": float((mg["sum"] > 0).mean()) if len(mg) else np.nan,
    }
    ps = portfolio_stats(srt)
    out.update(ps or {})
    return out


def main() -> int:
    print("loading M1", flush=True)
    m1 = load_m1()
    print("m1 rows", len(m1), flush=True)

    events_list = []
    rejected_list = []
    clusters_list = []
    fibretr_list = []
    fibext_list = []
    tf_cov = []

    for tf, (rule, mins, minfrac, gap) in TFS.items():
        d = resample(m1, tf)
        atr = atr_series(d, gap)
        print("TF", tf, "bars", len(d), flush=True)
        op = d["open"].to_numpy(float)
        hi = d["high"].to_numpy(float)
        lo = d["low"].to_numpy(float)
        cl = d["close"].to_numpy(float)
        sp_en = d["spread_entry"].to_numpy(float)
        sp_ex = d["spread_exit"].to_numpy(float)
        entry_ok = d["entry_ok"].to_numpy(bool)
        bar_ok = d["bar_ok"].to_numpy(bool)
        n_bars = len(d)
        tf_cov.append({"tf": tf, "bars": n_bars, "first": str(d.index[0]), "last": str(d.index[-1])})

        for k in KS:
            pv = pivots(d, k, gap)
            n_pv = len(pv)
            print("  k", k, "pivots", n_pv, flush=True)
            if n_pv < 8:
                continue

            def handle_setup(wave, direction, p0, p1, A, B, C, extra):
                ci_idx = C["ci"]
                if ci_idx + 1 >= n_bars:
                    rejected_list.append({"tf": tf, "pivot_k": k, "wave": wave,
                                          "direction": "UP" if direction == 1 else "DOWN",
                                          "C_time": str(C["time"]), "reason": "no_next_bar"})
                    return
                atr_c = atr[ci_idx]
                if not np.isfinite(atr_c) or atr_c <= 0:
                    rejected_list.append({"tf": tf, "pivot_k": k, "wave": wave,
                                          "direction": "UP" if direction == 1 else "DOWN",
                                          "C_time": str(C["time"]), "reason": "invalid_atr"})
                    return
                levels = build_levels(p0, p1, A, B, direction)
                ei = ci_idx + 1
                for tol_atr in TOLS:
                    tol = tol_atr * atr_c
                    best, allc = find_cluster(levels, tol, atr_c, C["price"], direction)
                    if best is None:
                        rejected_list.append({"tf": tf, "pivot_k": k, "wave": wave,
                                              "direction": "UP" if direction == 1 else "DOWN",
                                              "C_confirm_time": str(C["confirm_time"]),
                                              "tol_atr": tol_atr, "reason": "no_cluster"})
                        continue
                    if not best["has_c"]:
                        rejected_list.append({"tf": tf, "pivot_k": k, "wave": wave,
                                              "direction": "UP" if direction == 1 else "DOWN",
                                              "C_confirm_time": str(C["confirm_time"]),
                                              "tol_atr": tol_atr, "reason": "C_not_in_zone"})
                        continue
                    # structural SL: p0 +/- BUFFER_ATR * ATR(C)
                    stop = p0["price"] - direction * BUFFER_ATR * atr_c
                    entry_open = op[ei] + (sp_en[ei] if direction == 1 else 0.0)
                    risk = (entry_open - stop) * direction
                    if not np.isfinite(risk) or risk <= 0 or not np.isfinite(sp_en[ei]) or not entry_ok[ei]:
                        rejected_list.append({"tf": tf, "pivot_k": k, "wave": wave,
                                              "direction": "UP" if direction == 1 else "DOWN",
                                              "C_confirm_time": str(C["confirm_time"]),
                                              "tol_atr": tol_atr, "reason": "invalid_structural_sl"})
                        continue
                    ev = {
                        "tf": tf, "pivot_k": k, "wave": wave,
                        "direction": "UP" if direction == 1 else "DOWN",
                        "tol_atr": tol_atr,
                        "cluster_class": best["klass"],
                        "p0_time": str(p0["time"]), "p1_time": str(p1["time"]),
                        "A_time": str(A["time"]), "B_time": str(B["time"]), "C_time": str(C["time"]),
                        "C_confirm_time": str(C["confirm_time"]),
                        "entry_time": str(d.index[ei]), "split": split_of(d.index[ei]),
                        "p0": p0["price"], "p1": p1["price"], "A": A["price"], "B": B["price"], "C": C["price"],
                        "atr_c": float(atr_c), "stop_buffer_atr": BUFFER_ATR,
                        "stop": float(stop), "entry_ref": float(entry_open), "risk_price": float(risk),
                        "zone_low": best["zone_low"], "zone_high": best["zone_high"],
                        "zone_mid": best["zone_mid"], "zone_width": best["zone_width"],
                        "zone_width_atr": best["width_atr"], "center_gap_atr": best["center_gap_atr"],
                        "n_levels": best["n_levels"], "n_anchors": best["n_anchors"],
                        "n_families": best["n_families"], "anchors": best["anchors"],
                        "families": best["families"], "ratios": best["ratios"],
                        "level_prices": best["level_prices"],
                    }
                    ev.update(extra)
                    events_list.append(ev)
                    clusters_list.append({kk: ev[kk] for kk in [
                        "tf", "pivot_k", "wave", "direction", "tol_atr", "cluster_class",
                        "C_time", "C_confirm_time", "entry_time", "split",
                        "zone_low", "zone_high", "zone_mid", "zone_width", "zone_width_atr",
                        "center_gap_atr", "n_levels", "n_anchors", "n_families",
                        "anchors", "families", "ratios", "level_prices"]})
                    for lv in levels:
                        if lv["price"] < best["zone_low"] or lv["price"] > best["zone_high"]:
                            continue
                        rec = {"tf": tf, "pivot_k": k, "wave": wave,
                               "direction": "UP" if direction == 1 else "DOWN",
                               "tol_atr": tol_atr, "cluster_class": best["klass"],
                               "anchor": lv["anchor"], "ratio": lv["ratio"],
                               "price": float(lv["price"]), "C_confirm_time": str(C["confirm_time"]),
                               "split": ev["split"]}
                        if lv["family"] == "retracement":
                            fibretr_list.append(rec)
                        else:
                            fibext_list.append(rec)

            # W2 + ABC-C from 5 pivots
            for ci in range(4, n_pv):
                C = pv[ci]
                p0, p1, A, B = pv[ci - 4:ci]
                seq = [p0["type"], p1["type"], A["type"], B["type"], C["type"]]
                if seq not in ([0, 1, 0, 1, 0], [1, 0, 1, 0, 1]):
                    continue
                direction = 1 if seq[0] == 0 else -1
                impulse = (p1["price"] - p0["price"]) * direction
                a_len = abs(A["price"] - p1["price"])
                b_len = (B["price"] - A["price"]) * direction
                if impulse <= 0 or a_len <= 0 or b_len <= 0:
                    continue
                # C must not break p0
                if (direction == 1 and C["price"] <= p0["price"]) or \
                   (direction == -1 and C["price"] >= p0["price"]):
                    continue
                b_retr = b_len / a_len
                if 0.236 <= b_retr <= 0.886 and np.isfinite(atr[B["i"]]) and atr[B["i"]] > 0:
                    handle_setup("W2", direction, p0, p1, A, B, C, {"B_retracement": b_retr})
                c_len = abs(C["price"] - B["price"])
                if c_len > 0:
                    c_ratio = c_len / a_len
                    if c_ratio >= 1.0:
                        handle_setup("ABC-C", direction, p0, p1, A, B, C, {"C_to_A_ratio": c_ratio})

            # W4 from 7 pivots
            for ci in range(6, n_pv):
                C = pv[ci]
                q0, q1, q2, q3 = pv[ci - 6:ci - 2]
                A4, B4 = pv[ci - 2:ci]
                seq4 = [q0["type"], q1["type"], q2["type"], q3["type"], A4["type"], B4["type"], C["type"]]
                if seq4 not in ([0, 1, 0, 1, 0, 1, 0], [1, 0, 1, 0, 1, 0, 1]):
                    continue
                direction = 1 if seq4[0] == 0 else -1
                w1 = abs(q1["price"] - q0["price"])
                w2 = abs(q2["price"] - q1["price"])
                w3 = abs(q3["price"] - q2["price"])
                a4 = abs(A4["price"] - q3["price"])
                b4 = (B4["price"] - A4["price"]) * direction
                if w1 <= 0 or a4 <= 0 or b4 <= 0:
                    continue
                w2r = w2 / w1
                b4r = b4 / a4
                w3ok = w3 >= w1
                no_overlap = (C["price"] > q1["price"]) if direction == 1 else (C["price"] < q1["price"])
                if not (0.236 <= w2r < 1.0 and 0.236 <= b4r <= 0.886 and w3ok and no_overlap):
                    continue
                if not (np.isfinite(atr[B4["i"]]) and atr[B4["i"]] > 0):
                    continue
                handle_setup("W4", direction, q2, q3, A4, B4, C,
                             {"W2_retracement": w2r, "B4_retracement": b4r})

        del d, op, hi, lo, cl, sp_en, sp_ex, atr

    ev = pd.DataFrame(events_list)
    rej = pd.DataFrame(rejected_list)
    cl_df = pd.DataFrame(clusters_list)
    print("events before dedupe", len(ev), "rejected", len(rej), flush=True)

    # dedupe identical signals across pivot strengths: keep smallest pivot_k
    if len(ev):
        ev["_key"] = (ev["tf"] + "|" + ev["wave"] + "|" + ev["direction"] + "|" +
                      ev["tol_atr"].astype(str) + "|" + ev["C_confirm_time"] + "|" +
                      ev["zone_mid"].round(2).astype(str) + "|" + ev["cluster_class"])
        ev = ev.sort_values(["tf", "pivot_k"]).drop_duplicates("_key", keep="first").drop(columns="_key")
        ev = ev.reset_index(drop=True)
        # propagate kept pivot_k back to clusters by matching all fields except k? simpler: keep clusters as generated
    print("events after dedupe", len(ev), flush=True)

    # simulate trades for each event and tp 1,2,3
    trades = []
    if len(ev):
        # need per-TF arrays; reload resampled TFs one by one and simulate by group to limit memory
        for tf, (rule, mins, minfrac, gap) in TFS.items():
            sub = ev[ev["tf"] == tf]
            if len(sub) == 0:
                continue
            d = resample(m1, tf)
            ix = d.index
            op = d["open"].to_numpy(float)
            hi = d["high"].to_numpy(float)
            lo = d["low"].to_numpy(float)
            cl = d["close"].to_numpy(float)
            sp_en = d["spread_entry"].to_numpy(float)
            sp_ex = d["spread_exit"].to_numpy(float)
            entry_ok = d["entry_ok"].to_numpy(bool)
            bar_ok = d["bar_ok"].to_numpy(bool)
            pos = {t: i for i, t in enumerate(ix)}
            for row in sub.itertuples(index=False):
                ei = pos.get(pd.Timestamp(row.entry_time))
                if ei is None or ei + 1 >= len(ix):
                    continue
                side = 1 if row.direction == "UP" else -1
                for tp in (1, 2, 3):
                    sim = simulate(op, hi, lo, cl, sp_en, sp_ex, entry_ok, bar_ok, ei, side,
                                   row.stop, tp, MAXH)
                    if sim is None:
                        continue
                    r, xi, entry, risk, reason, mae, mfe = sim
                    trades.append({
                        "tf": row.tf, "pivot_k": row.pivot_k, "wave": row.wave,
                        "direction": row.direction, "tol_atr": row.tol_atr,
                        "cluster_class": row.cluster_class,
                        "C_confirm_time": row.C_confirm_time, "entry_time": row.entry_time,
                        "exit_time": str(ix[xi]), "split": row.split,
                        "entry": float(entry), "stop": float(row.stop), "target_r": int(tp),
                        "target": float(entry + side * tp * risk), "risk_price": float(risk),
                        "result_r": float(r), "exit_reason": ["TIME", "SL", "TP", "TIME"][reason],
                        "bars_held": int(xi - ei + 1), "mae_r": float(mae), "mfe_r": float(mfe),
                        "zone_mid": row.zone_mid, "zone_width_atr": row.zone_width_atr,
                        "n_levels": row.n_levels, "n_anchors": row.n_anchors,
                        "anchors": row.anchors, "ratios": row.ratios,
                        "B_retracement": getattr(row, "B_retracement", np.nan),
                        "C_to_A_ratio": getattr(row, "C_to_A_ratio", np.nan),
                    })
            del d, op, hi, lo, cl, sp_en, sp_ex, entry_ok, bar_ok
            print("simulated tf", tf, "trades so far", len(trades), flush=True)

    tr = pd.DataFrame(trades)
    print("total trade rows", len(tr), flush=True)

    # write core tables
    ev.to_csv(OUT / "confluence_events.csv", index=False)
    if len(rej):
        rej.to_csv(OUT / "rejected_signals.csv", index=False)
    else:
        pd.DataFrame(columns=["tf", "wave", "direction", "reason"]).to_csv(OUT / "rejected_signals.csv", index=False)
    cl_df.to_csv(OUT / "overlap_clusters.csv", index=False)
    pd.DataFrame(fibretr_list).to_csv(OUT / "fib_frequency_retracement.csv", index=False)
    pd.DataFrame(fibext_list).to_csv(OUT / "fib_frequency_extension.csv", index=False)
    if len(fibretr_list):
        fr = pd.DataFrame(fibretr_list)
        fr.groupby(["tf", "wave", "direction", "anchor", "ratio", "split"]).size().reset_index(name="count") \
            .sort_values("count", ascending=False).to_csv(OUT / "fib_frequency_retracement_summary.csv", index=False)
    if len(fibext_list):
        fe = pd.DataFrame(fibext_list)
        fe.groupby(["tf", "wave", "direction", "anchor", "ratio", "split"]).size().reset_index(name="count") \
            .sort_values("count", ascending=False).to_csv(OUT / "fib_frequency_extension_summary.csv", index=False)
    pd.DataFrame(tf_cov).to_csv(OUT / "tf_coverage.csv", index=False)

    with gzip.open(OUT / "trades_raw.csv.gz", "wt", encoding="utf-8", newline="") as fh:
        tr.to_csv(fh, index=False)

    if len(tr) == 0:
        print("NO TRADES - abort aggregation")
        return 0

    tr["entry_ts"] = pd.to_datetime(tr["entry_time"])
    tr["exit_ts"] = pd.to_datetime(tr["exit_time"])
    tr = tr.sort_values(["entry_ts", "tf"]).reset_index(drop=True)

    # tolerance selection using DEV only (pooled strong trades across all tp)
    tol_rows = []
    for tol in TOLS:
        for cls in ["MULTI_STRONG", "MULTI_WEAK", "SINGLE_FAMILY"]:
            for split in ["DEV", "VAL", "HOLDOUT"]:
                g = tr[(tr["tol_atr"] == tol) & (tr["cluster_class"] == cls) & (tr["split"] == split)]
                if len(g) == 0:
                    continue
                r = g["result_r"].to_numpy(float)
                gw = float(r[r > 0].sum()); gl = float(-r[r < 0].sum())
                tol_rows.append({
                    "tol_atr": tol, "cluster_class": cls, "split": split, "n_trades": int(len(g)),
                    "expectancy_R": float(r.mean()), "win_rate": float((r > 0).mean()),
                    "net_R": float(r.sum()),
                    "profit_factor": float(gw / gl) if gl > 0 else np.nan,
                })
    tol_df = pd.DataFrame(tol_rows)
    tol_df.to_csv(OUT / "tolerance_sensitivity.csv", index=False)
    dev_strong = tol_df[(tol_df["split"] == "DEV") & (tol_df["cluster_class"] == "MULTI_STRONG")]
    if len(dev_strong):
        best_tol = float(dev_strong.sort_values(["expectancy_R", "n_trades"], ascending=[False, False]).iloc[0]["tol_atr"])
    else:
        best_tol = 0.15
    (OUT / "selected_tolerance.json").write_text(json.dumps({
        "selected_tolerance_atr": best_tol,
        "selection_rule": "max pooled DEV expectancy_R among MULTI_STRONG trades (all TFs, waves, directions, TP1-3 pooled)",
        "selected_on": "DEV only",
    }, indent=2), encoding="utf-8")
    print("selected tolerance", best_tol, flush=True)

    # group stats: full history and splits, all classes/tols/tp/combos
    group_cols = ["tf", "wave", "direction", "tol_atr", "target_r", "cluster_class", "split"]
    rows = []
    for key, g in tr.groupby(group_cols, sort=False):
        d = dict(zip(group_cols, key))
        st = group_stats(g, d["split"])
        d.update(st)
        rows.append(d)
    summ = pd.DataFrame(rows)

    # FULL rows (pooled over the three split periods) - recompute on all data per group
    full_rows = []
    fcols = ["tf", "wave", "direction", "tol_atr", "target_r", "cluster_class"]
    for key, g in tr.groupby(fcols, sort=False):
        d = dict(zip(fcols, key))
        st = group_stats(g, "FULL")
        st["split"] = "FULL"
        d.update(st)
        full_rows.append(d)
    full_df = pd.DataFrame(full_rows)
    allsumm = pd.concat([full_df, summ], ignore_index=True)
    allsumm.to_csv(OUT / "trade_summary.csv", index=False)

    # best/worst ranking (strong, selected tolerance), per split & tp
    rank_src = allsumm[(allsumm["cluster_class"] == "MULTI_STRONG") & (allsumm["tol_atr"] == best_tol)]
    rank_rows = []
    for (split, tp), g in rank_src.groupby(["split", "target_r"]):
        g = g[g["n_trades"] >= 20].copy()
        if len(g) == 0:
            continue
        g = g.sort_values("expectancy_R", ascending=False)
        top = g.head(10).copy(); top["rank_group"] = "BEST"
        bot = g.tail(10).copy(); bot["rank_group"] = "WORST"
        rank_rows.append(pd.concat([top, bot]))
    if rank_rows:
        rank = pd.concat(rank_rows, ignore_index=True)
        rank.to_csv(OUT / "best_worst_setups.csv", index=False)

    # multi-family comparison: pooled per class/split/tol/tp (selected tol emphasized)
    mf_rows = []
    for (cls, split, tol, tp), g in tr.groupby(["cluster_class", "split", "tol_atr", "target_r"]):
        r = g["result_r"].to_numpy(float)
        gw = float(r[r > 0].sum()); gl = float(-r[r < 0].sum())
        mf_rows.append({"cluster_class": cls, "split": split, "tol_atr": tol, "target_r": tp,
                        "n_trades": int(len(g)), "expectancy_R": float(r.mean()),
                        "win_rate": float((r > 0).mean()), "net_R": float(r.sum()),
                        "profit_factor": float(gw / gl) if gl > 0 else np.nan})
    mf = pd.DataFrame(mf_rows)
    mf.to_csv(OUT / "multi_family_comparison.csv", index=False)

    # monthly summary for MULTI_STRONG at selected tolerance
    strong_sel = tr[(tr["cluster_class"] == "MULTI_STRONG") & (tr["tol_atr"] == best_tol)].copy()
    strong_sel["month"] = strong_sel["entry_ts"].dt.to_period("M").astype(str)
    monthly = strong_sel.groupby(["tf", "wave", "direction", "target_r", "split", "month"])["result_r"] \
        .agg(["count", "sum"]).reset_index().rename(columns={"count": "n_trades", "sum": "net_R"})
    monthly.to_csv(OUT / "monthly_summary.csv", index=False)

    # monthly distribution summary per group (already partially in trade_summary) add explicit small table
    md_rows = []
    for key, g in strong_sel.groupby(["tf", "wave", "direction", "target_r", "split"]):
        mg = g.groupby("month")["result_r"].agg(["count", "sum"])
        md_rows.append({"tf": key[0], "wave": key[1], "direction": key[2], "target_r": key[3],
                        "split": key[4], "n_months": int(len(mg)),
                        "avg_trades_per_month": float(mg["count"].mean()),
                        "median_monthly_R": float(mg["sum"].median()),
                        "worst_month_R": float(mg["sum"].min()),
                        "best_month_R": float(mg["sum"].max()),
                        "pct_positive_months": float((mg["sum"] > 0).mean())})
    pd.DataFrame(md_rows).to_csv(OUT / "monthly_distribution_summary.csv", index=False)

    # equity curves & pnl distribution for headline: MULTI_STRONG, best tol, pooled across TFs
    eq_rows = []
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    dist_rows = []
    for tp in (1, 2, 3):
        g = strong_sel[strong_sel["target_r"] == tp].sort_values("entry_ts").copy()
        ps = portfolio_stats(g)
        # build executed sequence
        taken = []
        last_exit = None; day = None; day_count = 0; day_r = 0.0
        for row in g.itertuples(index=False):
            et = row.entry_ts
            if last_exit is not None and et < last_exit:
                continue
            dd = et.date()
            if dd != day:
                day = dd; day_count = 0; day_r = 0.0
            if day_count >= 2 or day_r <= -2.0:
                continue
            taken.append(row); last_exit = row.exit_ts; day_count += 1; day_r += float(row.result_r)
        eq = 1.0
        for row in taken:
            eq *= (1.0 + (RISK_PCT / 100.0) * float(row.result_r))
            eq_rows.append({"target_r": tp, "entry_time": str(row.entry_time), "result_r": float(row.result_r),
                            "cum_R": float(row.result_r), "equity": eq})
            dist_rows.append({"target_r": tp, "result_r": float(row.result_r)})
        ax = axes[0 if tp < 3 else 1, 0 if tp != 2 else 1]
        if taken:
            xs = [pd.Timestamp(x.entry_time) for x in taken]
            ys = [1.0]
            for x in taken:
                ys.append(ys[-1] * (1.0 + (RISK_PCT / 100.0) * float(x.result_r)))
            ax.plot(xs, ys[1:], lw=1)
        ax.set_title(f"Equity TP{tp} (strong, tol={best_tol}, exec n={len(taken)})")
        ax.set_ylabel("Equity (start=1, risk 0.5%)")
        ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUT / "equity_curves_selected.png", dpi=130)
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    dd_df = pd.DataFrame(dist_rows)
    for i, tp in enumerate((1, 2, 3)):
        rv = dd_df[dd_df["target_r"] == tp]["result_r"].to_numpy(float)
        if len(rv):
            axes[i].hist(rv, bins=40, color="steelblue", edgecolor="black", linewidth=0.3)
            axes[i].axvline(rv.mean(), color="red", ls="--", lw=1, label=f"mean={rv.mean():.3f}R")
            axes[i].legend(fontsize=8)
        axes[i].set_title(f"PnL distribution TP{tp} (n={len(rv)})")
        axes[i].set_xlabel("R")
        axes[i].grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUT / "pnl_distribution_selected.png", dpi=130)
    plt.close(fig)
    pd.DataFrame(eq_rows).to_csv(OUT / "equity_curve_selected.csv", index=False)
    pd.DataFrame(dist_rows).to_csv(OUT / "pnl_distribution_selected.csv", index=False)

    # manifest
    data_audit = json.loads((OUT / "data_audit.json").read_text(encoding="utf-8"))
    meta = {
        "task": "EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102",
        "symbol": "XAUUSD_o",
        "terminal": r"C:\Program Files\LiteFinance MT5 Terminal\terminal64.exe",
        "account_server": data_audit["account"]["server"],
        "account_is_demo": data_audit["account"]["is_demo"],
        "raw_m1_parquet": data_audit["raw_parquet"],
        "raw_m1_sha256": data_audit["raw_parquet_sha256"],
        "raw_rows": data_audit["rows_after_dedup"],
        "raw_first": data_audit["first_time"], "raw_last": data_audit["last_time"],
        "timeframes": list(TFS), "pivot_strengths": KS,
        "tolerances_atr": TOLS, "selected_tolerance_atr": best_tol,
        "selected_tolerance_rule": "max pooled DEV expectancy_R, MULTI_STRONG, TP1-3 pooled",
        "splits": {"DEV": "2004-06-11..2015-12-31", "VAL": "2016-01-01..2020-12-31",
                   "HOLDOUT": "2021-01-01..2026-12-31", "FULL": "2004-06-11..2026-12-31"},
        "fib_rules": {
            "retracement_anchor_RETR_W1": RETR_W1, "extension_anchor_EXT_A": EXT_A,
            "retracement_anchor_RETR_AB": RETR_AB,
            "strong_cluster": "n_levels>=3, n_anchors>=3 (one per anchor: RETR_W1, EXT_A, RETR_AB), n_families>=2",
            "weak_cluster": "n_levels>=3, n_anchors==2, n_families>=2 (diagnostic only)",
            "single_family": "n_levels>=3, n_anchors>=2, n_families==1 (diagnostic only)",
        },
        "entry_rule": "open of bar after confirmed C pivot (C.ci+1); pivots confirmed with k bars right window",
        "sl_rule": "wave origin p0 +/- 0.5 ATR(C) structural buffer (inside 0.5..2.0 ATR requirement)",
        "tp_rule": "separate TP at 1R, 2R, 3R; SL-first on same-bar SL/TP; exit from bar after entry",
        "risk_rules": "0.5% risk, one position, max 2 trades/day, daily stop -2R applied in *_exec columns/portfolio_stats",
        "cost_rule": "per-bar recorded MT5 spread applied to entry (buy) / exit (sell); no commission/swap data -> not modeled",
        "counts": {
            "events_dedup": int(len(ev)), "trade_rows": int(len(tr)),
            "rejected_rows": int(len(rej)), "clusters_rows": int(len(cl_df)),
            "fib_retracement_rows": int(len(fibretr_list)), "fib_extension_rows": int(len(fibext_list)),
        },
        "files_note": "trades_raw.csv.gz = all trade rows; trade_summary.csv = per-group stats FULL and splits",
    }
    (OUT / "run_manifest.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = []
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            lines.append(f"{sha256_file(p)}  {p.name}")
    (OUT / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("DONE", json.dumps(meta["counts"], ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

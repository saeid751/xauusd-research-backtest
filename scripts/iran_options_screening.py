#!/usr/bin/env python3
"""Daily screening for the OIE (Options-Insured Equity) setup.

Reads three inputs:
  1. underlying stock snapshot (one row per symbol per date) - must already carry
     a buy-setup flag (e.g. S00/S02/S05/S15) and liquidity flag.
  2. option chain snapshot (one row per contract per date) - puts/calls with
     bid/ask/volume/OI/strike/expiry/contract size/exercise style.
  3. warrant (تبعی) snapshot (one row per warrant per date) - offer price, buyer
     group, caps, holding requirement, exercise window, validity.

Applies the filters from research-hub OIE v0.1 section 5 and computes, per
candidate: insurance cost ratio, effective floor, max loss, breakeven, scenario
returns. Ranks and emits top N (default 5) plus a 'no coverage' list.

Backtest status for OIE is NOT_RUN (no historical option/warrant chain data).
This script is a SCREENING tool for the live market, not a backtest.

Usage:
  python scripts/iran_options_screening.py --demo --output /tmp/oie_demo.json
  python scripts/iran_options_screening.py --underlying u.csv --options o.csv \\
      --warrants w.csv --date 2026-12-31 --output out.json
"""
import argparse
import json
import os
import sys
from datetime import date, datetime

import numpy as np
import pandas as pd


# --------------------------------------------------------------------------- #
# Input loading
# --------------------------------------------------------------------------- #
def load_table(path):
    if path is None:
        return None
    if path.endswith(".parquet"):
        return pd.read_parquet(path)
    return pd.read_csv(path)


def parse_date(s):
    if s is None:
        return None
    if isinstance(s, (date, datetime, pd.Timestamp)):
        return pd.Timestamp(s).date()
    return pd.Timestamp(s).date()


# --------------------------------------------------------------------------- #
# Underlying filter: must pass a buy setup and be liquid
# --------------------------------------------------------------------------- #
def filter_underlying(df, as_of):
    if df is None or df.empty:
        return pd.DataFrame()
    d = df.copy()
    d["date"] = pd.to_datetime(d["date"]).dt.date
    d = d[d["date"] == as_of]
    # required columns
    for c in ("symbol", "date", "close", "setup_pass", "liquid"):
        if c not in d.columns:
            raise ValueError(f"underlying missing column: {c}")
    d = d[d["setup_pass"] == True]
    d = d[d["liquid"] == True]
    d = d[d["close"] > 0]
    return d


# --------------------------------------------------------------------------- #
# Put coverage (exchange-traded protective put)
# --------------------------------------------------------------------------- #
def screen_puts(und, opts, as_of, max_cost_ratio, min_tenor_days, scenarios):
    out = []
    if opts is None or opts.empty:
        return out
    o = opts.copy()
    o["date"] = pd.to_datetime(o["date"]).dt.date
    o = o[o["date"] == as_of]
    o = o[o["option_type"].str.lower() == "put"]
    for _, u in und.iterrows():
        sym = u["symbol"]
        s0 = float(u["close"])
        cands = o[o["underlying_symbol"] == sym]
        for _, c in cands.iterrows():
            ask = float(c["ask"])
            bid = float(c["bid"])
            size = int(c["contract_size"])
            strike = float(c["strike"])
            expiry = parse_date(c["expiry"])
            tenor_days = (expiry - as_of).days if expiry else 0
            if tenor_days < min_tenor_days:
                continue
            # executable price: use ask, not last trade
            if ask <= 0 or bid <= 0:
                continue
            spread_pct = (ask - bid) / ask if ask > 0 else 1.0
            if spread_pct > 0.25:  # too wide
                continue
            # cost per share
            prem_per_share = ask / size if size > 0 else ask
            cost_ratio = prem_per_share / s0
            if cost_ratio > max_cost_ratio:
                continue
            # scenario returns at expiry (approx, no time value)
            scen = {}
            for pct in scenarios:
                st = s0 * (1 + pct / 100.0)
                terminal = max(st, strike)
                net = terminal - s0 - prem_per_share
                scen[f"{pct:+d}%"] = round(net / s0 * 100, 2)
            floor_val = strike - prem_per_share
            max_loss = s0 - strike + prem_per_share  # if K < S0
            breakeven = s0 + prem_per_share
            out.append({
                "symbol": sym,
                "setup": str(u.get("setup", "NA")),
                "insurance": "put",
                "contract_id": str(c["contract_id"]),
                "strike": strike,
                "expiry": str(expiry),
                "tenor_days": tenor_days,
                "ask": ask,
                "bid": bid,
                "spread_pct": round(spread_pct * 100, 2),
                "cost_ratio": round(cost_ratio * 100, 3),
                "effective_floor_pct": round((floor_val - s0) / s0 * 100, 2),
                "max_loss_pct": round(max_loss / s0 * 100, 2),
                "breakeven_pct": round((breakeven - s0) / s0 * 100, 2),
                "scenario_returns": scen,
            })
    return out


# --------------------------------------------------------------------------- #
# Warrant coverage (issuer put warrant / تبعی)
# --------------------------------------------------------------------------- #
def screen_warrants(und, warr, as_of, max_cost_ratio, min_tenor_days, scenarios):
    out = []
    if warr is None or warr.empty:
        return out
    w = warr.copy()
    w["date"] = pd.to_datetime(w["date"]).dt.date
    w = w[w["date"] == as_of]
    for _, u in und.iterrows():
        sym = u["symbol"]
        s0 = float(u["close"])
        cands = w[w["underlying_symbol"] == sym]
        for _, c in cands.iterrows():
            if not bool(c.get("is_valid", True)):
                continue
            # buyer group check: only allow if buyer is allowed (retail allowed)
            group_ok = str(c.get("buyer_group", "all")).lower() in ("all", "retail", "real_person", "حقیقی")
            if not group_ok:
                continue
            offer = float(c["offer_price"])
            size = int(c.get("contract_size", 1)) if pd.notna(c.get("contract_size")) else 1
            # offer_price is per warrant; convert to per share if size given
            prem_per_share = offer / size if size > 0 else offer
            strike = float(c["strike"])
            expiry = parse_date(c["expiry"])
            tenor_days = (expiry - as_of).days if expiry else 0
            if tenor_days < min_tenor_days:
                continue
            cost_ratio = prem_per_share / s0
            if cost_ratio > max_cost_ratio:
                continue
            # holding requirement: if required, assume user will hold (flag)
            holding_req = bool(c.get("holding_required", False))
            cap_ok = True
            if pd.notna(c.get("per_code_cap")):
                cap_ok = int(c.get("per_code_cap", 0)) >= 1
            if not cap_ok:
                continue
            scen = {}
            for pct in scenarios:
                st = s0 * (1 + pct / 100.0)
                terminal = max(st, strike)
                net = terminal - s0 - prem_per_share
                scen[f"{pct:+d}%"] = round(net / s0 * 100, 2)
            floor_val = strike - prem_per_share
            max_loss = s0 - strike + prem_per_share
            breakeven = s0 + prem_per_share
            out.append({
                "symbol": sym,
                "setup": str(u.get("setup", "NA")),
                "insurance": "warrant",
                "contract_id": str(c["warrant_id"]),
                "strike": strike,
                "expiry": str(expiry),
                "tenor_days": tenor_days,
                "offer_price": offer,
                "cost_ratio": round(cost_ratio * 100, 3),
                "holding_required": holding_req,
                "effective_floor_pct": round((floor_val - s0) / s0 * 100, 2),
                "max_loss_pct": round(max_loss / s0 * 100, 2),
                "breakeven_pct": round((breakeven - s0) / s0 * 100, 2),
                "scenario_returns": scen,
            })
    return out


# --------------------------------------------------------------------------- #
# Ranking
# --------------------------------------------------------------------------- #
def rank_candidates(candidates, top_n=5):
    # prefer lower cost ratio, then higher effective floor, then longer tenor
    df = pd.DataFrame(candidates)
    if df.empty:
        return df
    df["_score"] = -df["cost_ratio"] + (df["effective_floor_pct"] / 100.0) * 0.5
    df = df.sort_values(["_score", "cost_ratio"], ascending=[False, True])
    df = df.drop(columns=["_score"]).head(top_n)
    return df


# --------------------------------------------------------------------------- #
# Demo data
# --------------------------------------------------------------------------- #
def make_demo(as_of):
    und = pd.DataFrame([
        {"symbol": "فولاد", "date": as_of, "close": 1000, "setup": "S00", "setup_pass": True, "liquid": True},
        {"symbol": "شپنا", "date": as_of, "close": 2000, "setup": "S05", "setup_pass": True, "liquid": True},
        {"symbol": "وبملت", "date": as_of, "close": 500, "setup": "S15", "setup_pass": True, "liquid": True},
        {"symbol": "خودرو", "date": as_of, "close": 300, "setup": "S02", "setup_pass": True, "liquid": False},
    ])
    opts = pd.DataFrame([
        {"underlying_symbol": "فولاد", "date": as_of, "contract_id": "PUT-FOLD-1", "option_type": "put",
         "strike": 900, "expiry": "2027-01-30", "bid": 28, "ask": 32, "volume": 100, "open_interest": 500,
         "contract_size": 1000, "exercise_style": "european"},
        {"underlying_symbol": "شپنا", "date": as_of, "contract_id": "PUT-SHPN-1", "option_type": "put",
         "strike": 1800, "expiry": "2027-02-28", "bid": 90, "ask": 110, "volume": 50, "open_interest": 200,
         "contract_size": 1000, "exercise_style": "european"},
    ])
    warr = pd.DataFrame([
        {"underlying_symbol": "وبملت", "date": as_of, "warrant_id": "W-WBMLT-1", "strike": 450,
         "expiry": "2027-01-15", "offer_price": 12, "buyer_group": "retail", "per_code_cap": 10000,
         "holding_required": True, "is_valid": True, "contract_size": 1},
    ])
    return und, opts, warr


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--underlying", help="CSV/parquet of underlying stock snapshot")
    ap.add_argument("--options", help="CSV/parquet of option chain snapshot")
    ap.add_argument("--warrants", help="CSV/parquet of warrant (تبعی) snapshot")
    ap.add_argument("--date", help="as-of date YYYY-MM-DD (default: today)")
    ap.add_argument("--max-cost-ratio", type=float, default=0.03, help="max insurance cost ratio (default 0.03)")
    ap.add_argument("--min-tenor-days", type=int, default=14, help="min days to expiry (default 14)")
    ap.add_argument("--top-n", type=int, default=5, help="number of candidates to emit (default 5)")
    ap.add_argument("--scenarios", default="-30,-20,-10,0,10,20,30", help="comma list of scenario pct")
    ap.add_argument("--output", help="output JSON path (default stdout)")
    ap.add_argument("--demo", action="store_true", help="run with synthetic demo data")
    args = ap.parse_args()

    scenarios = [int(x) for x in args.scenarios.split(",") if x.strip()]
    as_of = parse_date(args.date) if args.date else date.today()

    if args.demo:
        und, opts, warr = make_demo(as_of)
    else:
        und = load_table(args.underlying)
        opts = load_table(args.options)
        warr = load_table(args.warrants)

    und_f = filter_underlying(und, as_of)
    put_cands = screen_puts(und_f, opts, as_of, args.max_cost_ratio, args.min_tenor_days, scenarios)
    warr_cands = screen_warrants(und_f, warr, as_of, args.max_cost_ratio, args.min_tenor_days, scenarios)
    all_cands = put_cands + warr_cands
    ranked = rank_candidates(all_cands, top_n=args.top_n)

    covered_symbols = set(ranked["symbol"].tolist()) if not ranked.empty else set()
    no_coverage = sorted(set(und_f["symbol"].tolist()) - covered_symbols)

    result = {
        "run_date": str(as_of),
        "max_cost_ratio": args.max_cost_ratio,
        "min_tenor_days": args.min_tenor_days,
        "underlying_count": int(len(und_f)),
        "put_candidates": len(put_cands),
        "warrant_candidates": len(warr_cands),
        "total_candidates": len(all_cands),
        "top_n": args.top_n,
        "candidates": ranked.to_dict(orient="records") if not ranked.empty else [],
        "no_coverage": no_coverage,
        "status": "SCREENING_ONLY_NOT_BACKTESTED",
    }

    # Replace NaN/Infinity with None for valid JSON
    def _clean(o):
        if isinstance(o, float) and (o != o or o in (float('inf'), float('-inf'))):
            return None
        if isinstance(o, dict):
            return {k: _clean(v) for k, v in o.items()}
        if isinstance(o, list):
            return [_clean(x) for x in o]
        return o
    result = _clean(result)
    text = json.dumps(result, ensure_ascii=False, indent=2, default=str)
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        # also write a flat CSV of candidates
        csv_path = args.output.replace(".json", ".csv")
        if not ranked.empty:
            ranked.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"Wrote {args.output} and {csv_path}")
    else:
        print(text)


if __name__ == "__main__":
    main()
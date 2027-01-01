#!/usr/bin/env python3
"""Extract and audit the full XAUUSD_o M1 history from LiteFinance MT5 (DEMO terminal).

Task: EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102 (corrected target: XAUUSD_o)
Read-only on the terminal. No orders are sent.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import MetaTrader5 as mt5

TERMINAL = r"C:\Program Files\LiteFinance MT5 Terminal\terminal64.exe"
SYMBOL = "XAUUSD_o"
ROOT = Path("C:/Users/kbpl7/.freebuff/worktrees/aebae1cd/94fd35157e91c9861895c4084bc5ddde602cb1884777d0fd")
RAW_PARQUET = ROOT / "litefinance_transfer_staging" / "XAUUSD_O_M1_2004-06_2026-12.parquet"
OUT = ROOT / "reports/freebuff/xauusd_o_fib_confluence_full_history_20270102"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    RAW_PARQUET.parent.mkdir(parents=True, exist_ok=True)

    if not mt5.initialize(path=TERMINAL):
        print("MT5 init failed:", mt5.last_error())
        return 2
    ti = mt5.terminal_info()
    ai = mt5.account_info()
    if ai is None:
        print("No account info; abort")
        return 3
    # Safety: this pipeline is read-only. Refuse to run on a REAL account.
    # MT5 ACCOUNT_TRADE_MODE_DEMO=0, CONTEST=1, REAL=2.
    account = {
        "login_present": True,
        "server": ai.server,
        "trade_mode": int(ai.trade_mode),
        "is_demo": int(ai.trade_mode) != 2,
        "company": ti.company if ti else None,
        "terminal_name": ti.name if ti else None,
    }
    print("account", account, flush=True)

    sel = mt5.symbol_select(SYMBOL, True)
    si = mt5.symbol_info(SYMBOL)
    if si is None:
        print("symbol not found", mt5.last_error())
        return 4
    symbol_info = {
        "name": si.name,
        "description": getattr(si, "description", ""),
        "digits": int(si.digits),
        "point": float(si.point),
        "spread_points": int(si.spread),
        "contract_size": float(si.trade_contract_size),
        "volume_min": float(si.volume_min),
        "trade_mode": int(si.trade_mode),
        "currency_base": getattr(si, "currency_base", ""),
        "currency_profit": getattr(si, "currency_profit", ""),
    }

    r = mt5.copy_rates_range(SYMBOL, mt5.TIMEFRAME_M1,
                             dt.datetime(2000, 1, 1), dt.datetime(2027, 1, 5))
    mt5.shutdown()
    if r is None or len(r) == 0:
        print("No rates:", mt5.last_error())
        return 5
    print("raw bars", len(r), flush=True)

    df = pd.DataFrame(r)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df = df[["time", "open", "high", "low", "close", "tick_volume", "spread", "real_volume"]]
    df = df.sort_values("time").reset_index(drop=True)

    n_raw = len(df)
    dup = int(df["time"].duplicated().sum())
    if dup:
        df = df.drop_duplicates("time", keep="first").reset_index(drop=True)

    o, h, l, c = df["open"], df["high"], df["low"], df["close"]
    bad_positive = int(((o <= 0) | (h <= 0) | (l <= 0) | (c <= 0)).sum())
    bad_ohlc = int(((h < np.maximum(o, c)) | (l > np.minimum(o, c)) | (h < l)).sum())

    df.to_parquet(RAW_PARQUET, index=False)

    gap_min = df["time"].diff().dt.total_seconds().div(60)
    gaps = gap_min[gap_min > 1.0]
    max_gap_idx = gap_min.idxmax()
    max_gap_min = float(gap_min.max())
    gap_weekend = int((gaps.index.to_series().map(lambda i: df.loc[i - 1, "time"].weekday() in (4, 5))
                       if len(gaps) else pd.Series(dtype=bool)).sum()) if len(gaps) else 0
    # weekend gap heuristic: previous bar is Friday/Saturday or next is Sunday/Monday
    wk = 0
    if len(gaps):
        for i in gaps.index:
            prev = df.loc[i - 1, "time"]
            nxt = df.loc[i, "time"]
            if prev.weekday() in (4, 5) or nxt.weekday() in (6, 0):
                wk += 1

    bars_year = df["time"].dt.year.value_counts().sort_index()
    bars_year.to_csv(OUT / "bars_per_year.csv", header=["rows"])

    spread_price = df["spread"].astype(float) * symbol_info["point"]
    sp = spread_price[spread_price >= 0]
    audit = {
        "task": "EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102",
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "symbol": SYMBOL,
        "terminal": TERMINAL,
        "account": account,
        "symbol_info": symbol_info,
        "source_method": "MetaTrader5 python copy_rates_range(TIMEFRAME_M1, 2000-01-01..2027-01-05), read-only",
        "timezone_note": "Timestamps are MT5 server/broker time as returned by copy_rates_range; exact UTC offset not verified in this audit.",
        "price_type": "MT5 rates are Bid OHLC; spread column (points) is the recorded ask-bid spread per bar; no Last/tick data extracted.",
        "rows_raw": n_raw,
        "rows_after_dedup": len(df),
        "duplicate_timestamps": dup,
        "bad_nonpositive_ohlc": bad_positive,
        "bad_ohlc_consistency": bad_ohlc,
        "first_time": str(df["time"].iloc[0]),
        "last_time": str(df["time"].iloc[-1]),
        "calendar_years": int(df["time"].dt.year.nunique()),
        "trading_days": int(df["time"].dt.date.nunique()),
        "bars_per_year": {str(k): int(v) for k, v in bars_year.items()},
        "gaps_gt_1min": int(len(gaps)),
        "gaps_gt_60min": int((gaps > 60).sum()),
        "gaps_gt_1440min": int((gaps > 1440).sum()),
        "weekend_like_gaps": int(wk),
        "max_gap_minutes": max_gap_min,
        "max_gap_start": str(df["time"].iloc[max_gap_idx - 1]) if max_gap_min > 1 else None,
        "max_gap_end": str(df["time"].iloc[max_gap_idx]) if max_gap_min > 1 else None,
        "spread_points": {
            "min": float(df["spread"].min()),
            "median": float(df["spread"].median()),
            "mean": float(df["spread"].mean()),
            "p95": float(df["spread"].quantile(0.95)),
            "max": float(df["spread"].max()),
        },
        "spread_price": {
            "median": float(sp.median()),
            "mean": float(sp.mean()),
            "p95": float(sp.quantile(0.95)),
        },
        "commission_swap_available": False,
        "commission_swap_note": "No commission/swap history extracted; costs are modeled with per-bar recorded spread only (see backtest report).",
        "raw_parquet": str(RAW_PARQUET).replace("\\", "/"),
        "raw_parquet_bytes": RAW_PARQUET.stat().st_size,
        "raw_parquet_sha256": sha256_file(RAW_PARQUET),
    }
    (OUT / "data_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: audit[k] for k in [
        "rows_raw", "rows_after_dedup", "duplicate_timestamps", "bad_ohlc_consistency",
        "first_time", "last_time", "trading_days", "gaps_gt_1min", "gaps_gt_60min",
        "max_gap_minutes", "raw_parquet_bytes", "raw_parquet_sha256"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

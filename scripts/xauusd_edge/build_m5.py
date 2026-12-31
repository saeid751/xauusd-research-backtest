#!/usr/bin/env python3
"""Build complete M5 Bid/Ask bars from the audited Dukascopy XAUUSD V2 archive.

Rules:
- Source: XAUUSD_RESEARCH_CLEAN_V2 (142 PASS months, 2011-05..2026-11).
- Drop zero-volume flat M1 rows (closed-market fill rows).
- A M5 bar is kept only when all 5 expected M1 rows exist for BOTH bid and ask.
- No forward fill, no synthetic bars.

Usage:
  python scripts/xauusd_edge/build_m5.py --source /tmp/xau_work/.../XAUUSD_RESEARCH_CLEAN_V2 --out /tmp/xau_edge/m5.parquet
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def month_paths(root: Path) -> list[tuple[pd.Timestamp, Path, Path]]:
    out = []
    for ydir in sorted(root.glob("year=*")):
        y = int(ydir.name.split("=")[1])
        for mdir in sorted(ydir.glob("month=*")):
            m = int(mdir.name.split("=")[1])
            bid, ask = mdir / "bid.parquet", mdir / "ask.parquet"
            if bid.exists() and ask.exists():
                out.append((pd.Timestamp(year=y, month=m, day=1, tz="UTC"), bid, ask))
    return out


def read_side(path: Path) -> pd.DataFrame:
    d = pd.read_parquet(path, columns=["timestamp_utc", "open", "high", "low", "close", "volume"])
    d = d.loc[d["volume"] > 0].copy()
    d["timestamp_utc"] = pd.to_datetime(d["timestamp_utc"], utc=True)
    return d.sort_values("timestamp_utc")


def resample_complete(d: pd.DataFrame) -> pd.DataFrame:
    g = d.set_index("timestamp_utc").resample("5min", origin="epoch", label="left", closed="left")
    agg = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                close=("close", "last"), n=("close", "size"))
    return agg.loc[agg["n"] == 5].drop(columns="n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.source)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    chunks = []
    summary = []
    for _, bid_p, ask_p in month_paths(root):
        b = resample_complete(read_side(bid_p))
        a = resample_complete(read_side(ask_p))
        common = b.index.intersection(a.index)
        b, a = b.loc[common], a.loc[common]
        if len(b) == 0:
            continue
        x = pd.DataFrame({
            "bid_open": b["open"].to_numpy(), "bid_high": b["high"].to_numpy(),
            "bid_low": b["low"].to_numpy(), "bid_close": b["close"].to_numpy(),
            "ask_open": a["open"].to_numpy(), "ask_high": a["high"].to_numpy(),
            "ask_low": a["low"].to_numpy(), "ask_close": a["close"].to_numpy(),
        }, index=common)
        x["spread"] = x["ask_close"] - x["bid_close"]
        chunks.append(x)
        summary.append({"month": common[0].strftime("%Y-%m"), "m5_bars": len(x),
                        "first_utc": common[0].isoformat(), "last_utc": common[-1].isoformat()})
        print(summary[-1], flush=True)

    m5 = pd.concat(chunks).sort_index()
    m5 = m5[~m5.index.duplicated(keep="first")]
    # basic sanity
    for side in ("bid", "ask"):
        assert (m5[f"{side}_high"] >= m5[[f"{side}_open", f"{side}_close", f"{side}_low"]].max(axis=1)).all()
        assert (m5[f"{side}_low"] <= m5[[f"{side}_open", f"{side}_close", f"{side}_high"]].min(axis=1)).all()
    assert (m5["spread"] > 0).all(), "non-positive spread rows"
    m5.to_parquet(out)
    print("TOTAL", len(m5), m5.index.min(), m5.index.max(), "spread_median", m5["spread"].median())


if __name__ == "__main__":
    main()

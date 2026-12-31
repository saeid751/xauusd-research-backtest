#!/usr/bin/env python3
"""Build complete H1/H4/D1 Bid/Ask bars from the audited Dukascopy V2 M1 archive.

Drops zero-volume flat M1 rows (closed-market fill). Keeps a bucket only if both
Bid and Ask have at least --min-ratio of the median active M1 count for that TF.
No forward fill and no synthetic bars.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def month_paths(root: Path):
    out = []
    for ydir in sorted(root.glob("year=*")):
        y = int(ydir.name.split("=")[1])
        for mdir in sorted(ydir.glob("month=*")):
            m = int(mdir.name.split("=")[1])
            bid, ask = mdir / "bid.parquet", mdir / "ask.parquet"
            if bid.exists() and ask.exists():
                out.append((y, m, bid, ask))
    return out


def read_side(path: Path) -> pd.DataFrame:
    d = pd.read_parquet(path, columns=["timestamp_utc", "open", "high", "low", "close", "volume"])
    d = d.loc[d["volume"] > 0].copy()
    d["timestamp_utc"] = pd.to_datetime(d["timestamp_utc"], utc=True)
    return d.sort_values("timestamp_utc")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    root = Path(args.source)
    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    rules = {"H1": "1h", "H4": "4h", "D1": "1D"}
    frames = {k: [] for k in rules}
    counts = {k: [] for k in rules}
    for y, m, bp, ap_ in month_paths(root):
        b = read_side(bp).set_index("timestamp_utc")
        a = read_side(ap_).set_index("timestamp_utc")
        for name, rule in rules.items():
            gb = b.resample(rule, origin="epoch", label="left", closed="left")
            ga = a.resample(rule, origin="epoch", label="left", closed="left")
            bb = gb.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                        close=("close", "last"), n=("close", "size"))
            aa = ga.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                        close=("close", "last"), n=("close", "size"))
            frames[name].append((bb, aa))
            counts[name].append(pd.concat([bb["n"], aa["n"]]))
    for name, rule in rules.items():
        med = int(pd.concat(counts[name]).median())
        thresh = int(max(5, round(med * 0.50)))
        chunks = []
        for bb, aa in frames[name]:
            common = bb.index.intersection(aa.index)
            bb = bb.loc[common]; aa = aa.loc[common]
            keep = (bb["n"] >= thresh) & (aa["n"] >= thresh)
            bb = bb.loc[keep]; aa = aa.loc[keep]
            if len(bb) == 0:
                continue
            x = pd.DataFrame({
                "bid_open": bb["open"].to_numpy(), "bid_high": bb["high"].to_numpy(),
                "bid_low": bb["low"].to_numpy(), "bid_close": bb["close"].to_numpy(),
                "ask_open": aa["open"].to_numpy(), "ask_high": aa["high"].to_numpy(),
                "ask_low": aa["low"].to_numpy(), "ask_close": aa["close"].to_numpy(),
            }, index=bb.index)
            x["spread"] = x["ask_close"] - x["bid_close"]
            chunks.append(x)
        m = pd.concat(chunks).sort_index()
        m = m[~m.index.duplicated(keep="first")]
        assert (m["spread"] > 0).all()
        m.to_parquet(out / f"{name.lower()}.parquet")
        print(name, "median_count", med, "threshold", thresh, "bars", len(m), m.index.min(), m.index.max())


if __name__ == "__main__":
    main()

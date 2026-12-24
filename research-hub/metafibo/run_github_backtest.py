from __future__ import annotations

import hashlib
import json
import math
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from meta_fibo_source_methods import mf_causal_entry_signal
from g4_execution_v3 import Signal, simulate_trade

DATA_ROOT = Path(os.environ["XAUUSD_DATA_ROOT"])
OUT = Path(os.environ.get("OUTPUT_DIR", "backtest-output"))
OUT.mkdir(parents=True, exist_ok=True)
NY = ZoneInfo("America/New_York")
EXPECTED_FINGERPRINT = "6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c"
REPO_ROOT = Path(__file__).resolve().parents[2]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_and_load():
    manifest_path = DATA_ROOT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("dataset") != "XAUUSD_RESEARCH_CLEAN_V2":
        raise RuntimeError("wrong dataset identity")
    if manifest.get("version") != "v2":
        raise RuntimeError("wrong dataset version")
    if manifest.get("dataset_fingerprint_sha256") != EXPECTED_FINGERPRINT:
        raise RuntimeError("dataset fingerprint mismatch")
    months = manifest["months"]
    if len(months) != 142 or manifest["included_months_count"] != 142:
        raise RuntimeError("unexpected included-month count")
    sums = {}
    for line in (DATA_ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            digest, rel = line.split(maxsplit=1)
            sums[rel.lstrip("* ./")] = digest
    frames = []
    audit_rows = []
    for m in months:
        if m.get("status") != "PASS":
            raise RuntimeError(f"non-PASS month in dataset: {m.get('month')}")
        sides = []
        for side in ("bid", "ask"):
            rec = m[side]
            p = DATA_ROOT / rec["path"]
            if not p.is_file():
                raise RuntimeError(f"missing parquet: {p}")
            got_hash = sha256(p)
            expected_hash = rec["sha256"]
            if got_hash != expected_hash or sums.get(rec["path"]) != expected_hash:
                raise RuntimeError(f"SHA256 mismatch: {rec['path']}")
            df = pd.read_parquet(p, engine="pyarrow")
            if len(df) != rec["rows"]:
                raise RuntimeError(f"row count mismatch: {rec['path']}")
            if list(df.columns) != manifest["columns"]:
                raise RuntimeError(f"schema mismatch: {rec['path']}")
            df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True)
            if df["timestamp_utc"].duplicated().any() or not df["timestamp_utc"].is_monotonic_increasing:
                raise RuntimeError(f"timestamp order/duplicate failure: {rec['path']}")
            sides.append(df)
            audit_rows.append({
                "month": m["month"], "side": side, "rows": len(df),
                "bytes": p.stat().st_size, "sha256": got_hash,
                "first": str(df.timestamp_utc.iloc[0]),
                "last": str(df.timestamp_utc.iloc[-1]),
            })
        b, a = sides
        if not b["timestamp_utc"].reset_index(drop=True).equals(a["timestamp_utc"].reset_index(drop=True)):
            raise RuntimeError(f"BID/ASK timestamp mismatch: {m['month']}")
        merged = pd.DataFrame({"timestamp": b["timestamp_utc"]})
        for col in ("open", "high", "low", "close", "volume"):
            merged[f"bid_{col}"] = b[col].to_numpy()
            merged[f"ask_{col}"] = a[col].to_numpy()
        if (merged[[f"ask_{x}" for x in ("open","high","low","close")]].to_numpy()
            < merged[[f"bid_{x}" for x in ("open","high","low","close")]].to_numpy()).any():
            raise RuntimeError(f"crossed bid/ask quotes: {m['month']}")
        frames.append(merged)
    data = pd.concat(frames, ignore_index=True).sort_values("timestamp").reset_index(drop=True)
    if data["timestamp"].duplicated().any():
        raise RuntimeError("duplicate timestamps across monthly files")
    if len(data) != manifest["total_rows"]["bid"]:
        raise RuntimeError(f"unexpected total M1 rows: {len(data)}")
    if len(data) != 5_192_118:
        raise RuntimeError("BID/ASK total row count does not match V2 manifest")
    data["mid_open"] = (data.bid_open + data.ask_open) / 2
    data["mid_high"] = (data.bid_high + data.ask_high) / 2
    data["mid_low"] = (data.bid_low + data.ask_low) / 2
    data["mid_close"] = (data.bid_close + data.ask_close) / 2
    return manifest, data, audit_rows


def make_bars(data: pd.DataFrame):
    x = data.copy()
    x["segment"] = (x.timestamp.diff().dt.total_seconds().fillna(0) > 72 * 3600).cumsum()
    h4_parts, d1_parts = [], []
    for segment_id, (_, seg) in enumerate(x.groupby("segment", sort=True)):
        seg = seg.set_index("timestamp")
        # No synthetic/fill-forward candles: 4H bars require 240 consecutive M1 rows.
        h4 = seg[["mid_open","mid_high","mid_low","mid_close"]].resample(
            "4h", label="right", closed="right", origin="epoch"
        ).agg({"mid_open":"first","mid_high":"max","mid_low":"min","mid_close":"last"})
        counts = seg["mid_close"].resample("4h", label="right", closed="right", origin="epoch").count()
        h4 = h4[counts == 240].dropna().reset_index()
        if not h4.empty:
            h4["segment_id"] = segment_id
            h4_parts.append(h4.rename(columns={
                "mid_open":"open","mid_high":"high","mid_low":"low","mid_close":"close"
            }))
        # D1 candles use observed quotes only; require at least 20 hours of M1 data.
        d1 = seg[["mid_open","mid_high","mid_low","mid_close"]].resample(
            "1D", label="right", closed="right", origin="epoch"
        ).agg({"mid_open":"first","mid_high":"max","mid_low":"min","mid_close":"last"})
        dc = seg["mid_close"].resample("1D", label="right", closed="right", origin="epoch").count()
        d1 = d1[dc >= 1200].dropna().reset_index()
        if not d1.empty:
            d1["segment_id"] = segment_id
            d1_parts.append(d1.rename(columns={
                "mid_open":"open","mid_high":"high","mid_low":"low","mid_close":"close"
            }))
    if not h4_parts or not d1_parts:
        raise RuntimeError("insufficient complete 4H/D1 bars")
    h4 = pd.concat(h4_parts, ignore_index=True).sort_values("timestamp").reset_index(drop=True)
    d1 = pd.concat(d1_parts, ignore_index=True).sort_values("timestamp").reset_index(drop=True)
    return h4, d1


def summarize(trades):
    if not trades:
        return {"trades":0,"win_rate":None,"expectancy_r":None,"profit_factor":None,
                "net_r":0.0,"max_drawdown_r":0.0}
    rs = [float(t["pnl_r"]) for t in trades]
    wins = sum(r for r in rs if r > 0)
    losses = -sum(r for r in rs if r < 0)
    eq, peak, maxdd = 0.0, 0.0, 0.0
    for r in rs:
        eq += r
        peak = max(peak, eq)
        maxdd = max(maxdd, peak - eq)
    return {
        "trades":len(rs), "wins":sum(r>0 for r in rs), "losses":sum(r<0 for r in rs),
        "win_rate":sum(r>0 for r in rs)/len(rs), "expectancy_r":sum(rs)/len(rs),
        "profit_factor":wins/losses if losses else None, "net_r":sum(rs),
        "max_drawdown_r":maxdd,
    }


def run_backtest(data: pd.DataFrame, h4: pd.DataFrame, d1: pd.DataFrame):
    trades, rejected = [], defaultdict(int)
    last_exit = -1
    trades_per_day = defaultdict(int)
    daily_r = defaultdict(float)
    for segment_id, h4_seg in h4.groupby("segment_id", sort=True):
        d1_seg = d1[d1.segment_id == segment_id].sort_values("timestamp").reset_index(drop=True)
        h4_seg = h4_seg.sort_values("timestamp").reset_index(drop=True)
        h4_times = pd.to_datetime(h4_seg.timestamp, utc=True)
        d1_times = pd.to_datetime(d1_seg.timestamp, utc=True)
        h4_bars = [
            {"timestamp": t, "open":r.open, "high":r.high, "low":r.low, "close":r.close}
            for t, r in zip(h4_times, h4_seg.itertuples())
        ]
        d1_bars = [
            {"timestamp": t, "open":r.open, "high":r.high, "low":r.low, "close":r.close}
            for t, r in zip(d1_times, d1_seg.itertuples())
        ]
        for i in range(112, len(h4_bars)):
            bt = h4_times.iloc[i]
            d_end = int(d1_times.searchsorted(bt, side="right"))
            daily = d1_bars[:d_end]
            if len(daily) < 21:
                rejected["insufficient_completed_D1"] += 1
                continue
            sig = mf_causal_entry_signal(h4_bars[:i+1], daily)
            if not sig:
                continue
            confirm_ts = pd.Timestamp(sig["confirmation_timestamp"])
            confirm_idx = int(data.timestamp.searchsorted(confirm_ts, side="left"))
            if confirm_idx >= len(data) or data.iloc[confirm_idx].timestamp != confirm_ts:
                rejected["confirmation_not_in_M1"] += 1
                continue
            entry_idx = confirm_idx + 1
            if entry_idx >= len(data) or confirm_idx <= last_exit:
                rejected["position_or_missing_entry"] += 1
                continue
            local = confirm_ts.to_pydatetime().astimezone(NY)
            minute = local.hour * 60 + local.minute
            if not (120 <= minute < 300 or 420 <= minute < 600):
                rejected["outside_session"] += 1
                continue
            day = local.date().isoformat()
            if trades_per_day[day] >= 2 or daily_r[day] <= -2.0:
                rejected["daily_limit"] += 1
                continue
            entry = float(data.iloc[entry_idx].ask_open)
            stop, target = float(sig["stop"]), float(sig["target"])
            ranges = (h4_seg.iloc[max(0,i-29):i+1].high - h4_seg.iloc[max(0,i-29):i+1].low)
            atr = float(ranges.mean())
            if not (stop < entry < target) or atr <= 0:
                rejected["invalid_levels"] += 1
                continue
            risk_atr = (entry - stop) / atr
            if not (0.5 <= risk_atr <= 2.0):
                rejected["risk_atr_gate"] += 1
                continue
            flat_time = pd.Timestamp(datetime.combine(local.date(), datetime.min.time()).replace(hour=16), tz=NY)
            expiry = int(data.timestamp.searchsorted(flat_time.tz_convert("UTC"), side="left")) - 1
            expiry = min(expiry, len(data) - 1)
            if expiry < entry_idx:
                rejected["no_same_day_exit_quote"] += 1
                continue
            local_bars = data.iloc[confirm_idx:expiry + 1].to_dict("records")
            result = simulate_trade(
                local_bars,
                Signal(
                    event_key=str(sig["event_timestamp"]), confirmation_bar=0,
                    side="long", stop=stop, target=target, expiry_bar=expiry-confirm_idx,
                ),
                tick_size=0.01, conservative_intrabar=True,
            )
            if result is None:
                rejected["no_execution"] += 1
                continue
            global_entry = confirm_idx + int(result["entry_bar"])
            global_exit = confirm_idx + int(result["exit_bar"])
            result.update({
                "entry_bar":global_entry, "exit_bar":global_exit,
                "signal_confirmation_utc":str(confirm_ts),
                "entry_timestamp_utc":str(data.iloc[global_entry].timestamp),
                "exit_timestamp_utc":str(data.iloc[global_exit].timestamp),
                "entry_timestamp_ny":data.iloc[global_entry].timestamp.to_pydatetime().astimezone(NY).isoformat(),
                "session_day_ny":day, "risk_atr":risk_atr, "segment_id":int(segment_id),
            })
            trades.append(result)
            trades_per_day[day] += 1
            daily_r[day] += float(result["pnl_r"])
            last_exit = global_exit
    return trades, dict(rejected)

def main():
    manifest, data, audit_rows = audit_and_load()
    h4, d1 = make_bars(data)
    trades, rejected = run_backtest(data, h4, d1)
    periods = {
        "development_2016_2022": [t for t in trades if "2016-01-01" <= t["session_day_ny"] < "2023-01-01"],
        "validation_2023_2024": [t for t in trades if "2023-01-01" <= t["session_day_ny"] < "2025-01-01"],
        "lockbox_2025_2026": [t for t in trades if "2025-01-01" <= t["session_day_ny"] < "2027-01-01"],
        "all_included_data": trades,
    }
    report = {
        "status":"COMPLETED_EXPLORATORY_BACKTEST",
        "dataset":manifest["dataset"], "fingerprint":EXPECTED_FINGERPRINT,
        "months":len(manifest["months"]), "m1_bid_ask_rows_each":len(data),
        "m1_exact_timestamp_match":True, "sha256_verified_files":len(audit_rows),
        "m1_rows":len(data), "h4_complete_bars":len(h4), "d1_bars_min_1200_quotes":len(d1),
        "strategy":"META_FIBO_PUBLIC_SOURCE_LONG",
        "method_note":"Public-source formula port; H4/D1 signals from mid OHLC, Ask entry, Bid exits; no hidden server logic claimed.",
        "limitations":[
            "Non-contiguous 142-month dataset; no missing months synthesized.",
            "D1 candles require >=1200 observed M1 rows; H4 bars require exactly 240 consecutive M1 rows.",
            "News blackout calendar and broker commission/swap were not applied.",
            "This is a single exploratory pass, not nested walk-forward or multiple-testing-adjusted evidence.",
            "Only long setups are defined by the inspected public source routine."
        ],
        "overall":summarize(trades),
        "periods":{k:summarize(v) for k,v in periods.items()},
        "rejections":rejected,
        "trades":trades,
    }
    (OUT/"metafibo_backtest_report.json").write_text(json.dumps(report,indent=2,default=str),encoding="utf-8")
    pd.DataFrame(audit_rows).to_csv(OUT/"dataset_sha_audit.csv",index=False)
    pd.DataFrame(trades).to_csv(OUT/"trades.csv",index=False)
    print(json.dumps({k:v for k,v in report.items() if k!="trades"},indent=2,default=str))


if __name__ == "__main__":
    main()

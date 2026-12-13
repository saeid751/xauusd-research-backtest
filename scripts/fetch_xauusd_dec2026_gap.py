#!/usr/bin/env python3
"""Fill the December-2026 M1 gap from the primary Dukascopy tick feed.

Scope
-----
* Only the range after the current last candle (2026-12-10T19:45Z) is fetched.
* Every HTTP attempt is recorded: host, URL, attempt number, status, bytes,
  outcome and error text.
* Rate limits (429/503), timeouts and connection errors are retried with
  exponential backoff and several hosts.
* A 404 means the provider has no file for that hour. That is a valid "no
  data" answer and is recorded, not retried forever.
* Ticks are aggregated into M1 bars per side. No candle is invented: a minute
  with no tick stays absent.
* The raw archive in data/output/xauusd_all is only read. New candles are
  appended to the corrected copy in data/corrected/xauusd_m1.

Before appending, the script calibrates the tick aggregation against existing
M1 bars for the minutes just before the cut. If the prices do not match, it
refuses to append and records the mismatch.
"""
from __future__ import annotations

import argparse
import json
import lzma
import random
import struct
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CORRECTED = ROOT / "data" / "corrected" / "xauusd_m1"
REPORTS = ROOT / "reports" / "full_audit"
EVIDENCE = REPORTS / "xauusd_dec2026_fetch_attempts.json"
INSTRUMENT = "XAUUSD"
PRICE_SCALE = 1000.0
CUT = pd.Timestamp("2026-12-10T19:45:00Z")
FIRST_HOUR = pd.Timestamp("2026-12-10T19:00:00Z")
# The market closed on Friday 2026-12-11 at 21:59Z and the VM clock is before the
# Sunday open, so no tradeable hour exists after that. 22:00Z is probed to prove
# the closure. Weekend hours are not requested because they cannot hold ticks.
LAST_HOUR = pd.Timestamp("2026-12-11T22:00:00Z")
HOSTS = [
    "https://datafeed.dukascopy.com",
    "https://www.dukascopy.com",
    "http://datafeed.dukascopy.com",
]
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/120 Safari/537.36"),
    "Referer": "https://www.dukascopy.com/",
    "Accept": "*/*",
}
MAX_ATTEMPTS = 2
PASSES = 10
TIMEOUT = 10
GATE = {"next_allowed": 0.0}
CACHE = Path("/tmp/xauusd_dec2026_cache")


def url_for(host: str, hour: pd.Timestamp) -> str:
    # Dukascopy uses a zero-based month index in the datafeed path.
    return (f"{host}/datafeed/{INSTRUMENT}/{hour.year}/{hour.month - 1:02d}/"
            f"{hour.day:02d}/{hour.hour:02d}h_ticks.bi5")


def wait_for_gate() -> None:
    """Honour a global cooldown after a rate-limit or server error."""
    wait = GATE["next_allowed"] - time.monotonic()
    if wait > 0:
        time.sleep(wait)


def fetch_hour(hour: pd.Timestamp, log: list, pass_no: int = 0) -> tuple[bytes | None, str]:
    """Fetch one hour with the retry ladder.

    Returns (bytes, outcome) where outcome is OK, NO_DATA (HTTP 404) or FAILED.
    Successful downloads are cached so a later pass never refetches them.
    """
    CACHE.mkdir(parents=True, exist_ok=True)
    cached = CACHE / f"{hour:%Y%m%d%H}.bi5"
    if cached.exists():
        data = cached.read_bytes()
        log.append({"hour_utc": hour.isoformat(), "pass": pass_no, "attempt": 0,
                    "host": "cache", "url": str(cached), "http_status": 200,
                    "bytes": len(data), "outcome": "OK_CACHED",
                    "requested_at_utc": datetime.now(timezone.utc).isoformat()})
        return data, "OK"
    last_error = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        wait_for_gate()
        host = HOSTS[(attempt - 1) % len(HOSTS)]
        url = url_for(host, hour)
        record = {
            "hour_utc": hour.isoformat(),
            "pass": pass_no,
            "attempt": attempt,
            "host": host,
            "url": url,
            "requested_at_utc": datetime.now(timezone.utc).isoformat(),
        }
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=TIMEOUT) as response:
                data = response.read()
                record.update(http_status=response.status, bytes=len(data), outcome="OK")
                log.append(record)
                cached.write_bytes(data)
                return data, "OK"
        except urllib.error.HTTPError as exc:
            record.update(http_status=exc.code, bytes=0, outcome="HTTP_ERROR")
            if exc.code == 404:
                # No file for that hour. Record it once and stop retrying.
                record["outcome"] = "NO_DATA_404"
                log.append(record)
                return None, "NO_DATA"
            record["error"] = f"HTTP {exc.code} {exc.reason}"
            last_error = record["error"]
            GATE["next_allowed"] = time.monotonic() + 20.0
        except Exception as exc:  # noqa: BLE001 - timeouts and DNS errors
            record.update(http_status=None, bytes=0, outcome="CONNECTION_ERROR",
                          error=f"{type(exc).__name__}: {exc}")
            last_error = record["error"]
        log.append(record)
        delay = min(2 ** attempt, 8) + random.uniform(0, 1.0)
        print(f"  retry {hour:%Y-%m-%dT%H}h pass {pass_no} attempt {attempt}: {last_error} -> sleep {delay:.1f}s", flush=True)
        time.sleep(delay)
    return b"", "FAILED"


def decode_ticks(data: bytes, hour: pd.Timestamp) -> pd.DataFrame:
    raw = lzma.decompress(data)
    if not raw:
        return pd.DataFrame(columns=["bid", "ask", "bid_volume", "ask_volume"])
    dtype = np.dtype([("offset_ms", ">u4"), ("ask", ">u4"), ("bid", ">u4"),
                      ("ask_volume", ">f4"), ("bid_volume", ">f4")])
    records = np.frombuffer(raw, dtype=dtype)
    index = pd.DatetimeIndex(hour + pd.to_timedelta(records["offset_ms"].astype("int64"), unit="ms"))
    return pd.DataFrame({
        "ask": records["ask"] / PRICE_SCALE,
        "bid": records["bid"] / PRICE_SCALE,
        "ask_volume": records["ask_volume"].astype("float64"),
        "bid_volume": records["bid_volume"].astype("float64"),
    }, index=index)


def to_m1(ticks: pd.DataFrame, price_col: str, volume_col: str) -> pd.DataFrame:
    grouped = ticks.resample("1min", label="left", closed="left").agg({
        price_col: ["first", "max", "min", "last"], volume_col: "sum",
    })
    grouped.columns = ["open", "high", "low", "close", "volume"]
    return grouped.dropna(subset=["open"])


def read_corrected(side: str) -> pd.DataFrame:
    path = CORRECTED / f"XAUUSD_2026-12_M1_{side}.csv"
    frame = pd.read_csv(path)
    ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"), unit="ms", utc=True, errors="coerce")
    frame = frame[["open", "high", "low", "close", "volume"]].apply(pd.to_numeric, errors="coerce")
    frame.index = pd.DatetimeIndex(ts, name="timestamp")
    return frame


def calibrate(side: str, price_col: str, volume_col: str, log: list) -> dict:
    """Rebuild the hour that ends at the cut and compare with stored M1."""
    hour = pd.Timestamp("2026-12-10T19:00:00Z")
    data = None
    for check in range(1, 4):
        data, outcome = fetch_hour(hour, log, pass_no=f"calibration-{check}")
        if data:
            break
        if outcome == "NO_DATA":
            return {"status": "SKIPPED", "reason": "provider returned 404 for the calibration hour"}
        time.sleep(60 * check)
    if not data:
        return {"status": "SKIPPED", "reason": "calibration hour unreachable after 3 attempts"}
    m1 = to_m1(decode_ticks(data, hour), price_col, volume_col)
    stored = read_corrected(side)
    window = stored[(stored.index >= pd.Timestamp("2026-12-10T19:30:00Z")) & (stored.index <= CUT)]
    joined = window.join(m1, rsuffix="_tick", how="inner")
    if joined.empty:
        return {"status": "FAILED", "reason": "no overlapping minutes"}
    diffs = {}
    for col in ("open", "high", "low", "close"):
        diffs[col] = float((joined[col] - joined[f"{col}_tick"]).abs().max())
    volume_diff = float((joined["volume"] - joined["volume_tick"]).abs().max())
    ok = max(diffs.values()) <= 0.001
    return {
        "status": "PASS" if ok else "FAILED",
        "side": side,
        "minutes_compared": int(len(joined)),
        "max_price_diff": diffs,
        "max_volume_diff": volume_diff,
    }


def append_candles(side: str, new_bars: pd.DataFrame) -> dict:
    path = CORRECTED / f"XAUUSD_2026-12_M1_{side}.csv"
    stored = read_corrected(side)
    cutoff = stored.index.max()
    fresh = new_bars[new_bars.index > cutoff]
    if fresh.empty:
        return {"side": side, "appended": 0, "path": str(path),
                "last_utc": cutoff.isoformat(), "reason": "no candle after the cut"}
    if not fresh.index.is_monotonic_increasing or fresh.index.has_duplicates:
        raise ValueError("new candles are not ordered and unique")

    combined = pd.concat([stored, fresh])
    if combined.index.has_duplicates:
        raise ValueError("append would create duplicate timestamps")
    if not combined.index.is_monotonic_increasing:
        raise ValueError("append would break timestamp order")

    out = pd.DataFrame({
        "timestamp": (combined.index.asi8 // 10**6),
        "open": combined["open"].to_numpy(),
        "high": combined["high"].to_numpy(),
        "low": combined["low"].to_numpy(),
        "close": combined["close"].to_numpy(),
        "volume": combined["volume"].to_numpy(),
    })
    tmp = path.with_name(path.name + ".tmp")
    out.to_csv(tmp, index=False)
    check = pd.read_csv(tmp)
    if len(check) != len(combined):
        tmp.unlink(missing_ok=True)
        raise IOError("readback row count mismatch")
    tmp.replace(path)
    return {
        "side": side,
        "appended": int(len(fresh)),
        "path": str(path),
        "first_new_utc": fresh.index[0].isoformat(),
        "last_utc": fresh.index[-1].isoformat(),
        "rows_before": int(len(stored)),
        "rows_after": int(len(combined)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="fetch and calibrate, do not write M1")
    parser.add_argument("--start-hour", default=FIRST_HOUR.isoformat())
    parser.add_argument("--end-hour", default="")
    args = parser.parse_args()

    REPORTS.mkdir(parents=True, exist_ok=True)
    start = pd.Timestamp(args.start_hour)
    end = pd.Timestamp(args.end_hour) if args.end_hour else LAST_HOUR
    hours = list(pd.date_range(start, end, freq="1h"))
    evidence = {
        "report_type": "December 2026 M1 gap fetch from the primary tick feed",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "instrument": INSTRUMENT,
        "cut_utc": CUT.isoformat(),
        "hour_range": {"first": hours[0].isoformat(), "last": hours[-1].isoformat(), "count": len(hours)},
        "hosts": HOSTS,
        "max_attempts_per_hour": MAX_ATTEMPTS,
        "attempts": [],
        "hours_with_data": [],
        "hours_without_data": [],
        "hours_failed": [],
        "calibration": {},
        "append": {},
        "status": "RUNNING",
    }

    print("Calibrating tick aggregation against stored M1 ...", flush=True)
    for side, price_col, volume_col in (("BID", "bid", "bid_volume"), ("ASK", "ask", "ask_volume")):
        evidence["calibration"][side] = calibrate(side, price_col, volume_col, evidence["attempts"])
        print("  ", evidence["calibration"][side], flush=True)

    if any(rec.get("status") != "PASS" for rec in evidence["calibration"].values()):
        evidence["status"] = "BLOCKED_CALIBRATION_FAILED"
        EVIDENCE.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Calibration did not pass. No candle was appended.", flush=True)
        return 2

    per_side_bars = {"BID": [], "ASK": []}
    fetched: dict[pd.Timestamp, str] = {}
    for pass_no in range(PASSES):
        pending = [h for h in hours if h not in fetched]
        if not pending:
            break
        if pass_no:
            cooldown = 20 * pass_no
            print(f"pass {pass_no}: {len(pending)} failed hours, waiting {cooldown}s", flush=True)
            time.sleep(cooldown)
        for hour in pending:
            data, outcome = fetch_hour(hour, evidence["attempts"], pass_no=pass_no)
            if outcome == "FAILED":
                # No answer at all. Keep the hour pending for the next pass.
                continue
            if outcome == "NO_DATA":
                evidence["hours_without_data"].append(hour.isoformat())
                fetched[hour] = "NO_DATA"
                continue
            if not data:
                # HTTP 200 with an empty body means the hour exists but has no ticks.
                fetched[hour] = "EMPTY"
                evidence["hours_without_data"].append(hour.isoformat())
                continue
            ticks = decode_ticks(data, hour)
            if ticks.empty:
                fetched[hour] = "NO_DATA"
                evidence["hours_without_data"].append(hour.isoformat())
                continue
            fetched[hour] = "OK"
            evidence["hours_with_data"].append({"hour_utc": hour.isoformat(), "ticks": int(len(ticks)), "pass": pass_no})
            per_side_bars["BID"].append(to_m1(ticks, "bid", "bid_volume"))
            per_side_bars["ASK"].append(to_m1(ticks, "ask", "ask_volume"))
            print(f"  {hour:%Y-%m-%dT%H}h: {len(ticks)} ticks", flush=True)
            time.sleep(0.5)

    for side in ("BID", "ASK"):
        parts = [p for p in per_side_bars[side] if not p.empty]
        if not parts:
            evidence["append"][side] = {"appended": 0, "reason": "no tick data returned"}
            continue
        bars = pd.concat(parts).sort_index()
        bars = bars[~bars.index.duplicated(keep="first")]
        evidence["append"][side] = (
            {"appended": 0, "reason": "dry run", "available_new_rows": int((bars.index > CUT).sum())}
            if args.dry_run else append_candles(side, bars)
        )

    evidence["hours_failed"] = [h.isoformat() for h in hours if h not in fetched]
    appended = sum(int(v.get("appended", 0)) for v in evidence["append"].values())
    ok_hours = len(evidence["hours_with_data"])
    evidence["status"] = ("PASS" if appended else "PARTIAL_NO_NEW_DATA")
    if evidence["hours_failed"]:
        evidence["status"] = "PASS_WITH_UNREACHABLE_HOURS" if appended else "FAILED_ALL_HOURS_UNREACHABLE"
    evidence["appended_total"] = appended
    EVIDENCE.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary = {
        "status": evidence["status"],
        "attempts": len(evidence["attempts"]),
        "hours_with_data": ok_hours,
        "hours_without_data": len(evidence["hours_without_data"]),
        "hours_failed": len(evidence["hours_failed"]),
        "calibration": {k: v.get("status") for k, v in evidence["calibration"].items()},
        "append": evidence["append"],
        "evidence": str(EVIDENCE),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if evidence["status"] in ("PASS", "PARTIAL_NO_NEW_DATA", "PASS_WITH_UNREACHABLE_HOURS") else 2


if __name__ == "__main__":
    raise SystemExit(main())

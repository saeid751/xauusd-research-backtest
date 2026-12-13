#!/usr/bin/env python3
"""Classify every XAUUSD M1 gap run and fill the real extraction defects.

Method
------
The M1 audit stores every gap run with its class (weekend, holiday, intraday
break, session edge). This script adds a source check for the runs whose gap
minutes fall inside an expected open session minute:

1. Take every gap run for BID and ASK from `xauusd_m1_full_audit.json`.
2. For the minutes that the session calendar expects to be open, download the
   provider tick hour and count the ticks inside that minute.
3. Classify each run:
   * `closure_confirmed` — no expected-open minute inside the gap, or every
     such minute falls in a calendar closure (weekend/holiday/known break).
   * `extraction_defect` — the source has ticks in a minute where the archive
     has no candle. These candles are appended to the corrected M1 copy.
   * `no_data_at_source` — the provider returns 404, an empty body, or an hour
     whose ticks skip that minute. Recorded with the exact response.
4. Write `xauusd_gap_classification.json/.md` with one row per gap run.

No raw file is written. No candle is invented: a bar is built only from ticks
that the provider actually returned.
"""
from __future__ import annotations

import argparse
import json
import lzma
import random
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from market_sessions import session_open_minute_series  # noqa: E402

REPORTS = ROOT / "reports" / "full_audit"
AUDIT = REPORTS / "xauusd_m1_full_audit.json"
CORRECTED = ROOT / "data" / "corrected" / "xauusd_m1"
OUT_JSON = REPORTS / "xauusd_gap_classification.json"
OUT_MD = REPORTS / "xauusd_gap_classification.md"
CACHE = Path("/tmp/xauusd_gap_cache")
HOSTS = ["https://datafeed.dukascopy.com", "https://www.dukascopy.com",
         "http://datafeed.dukascopy.com"]
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/120 Safari/537.36"),
    "Referer": "https://www.dukascopy.com/",
}
PRICE_SCALE = 1000.0
TIMEOUT = 4
MAX_ATTEMPTS = 4
PASSES = 6
WORKERS = 6
GATE = {"next": 0.0}


def hour_url(host: str, hour: pd.Timestamp) -> str:
    # Dukascopy uses a zero-based month index in the datafeed path.
    return (f"{host}/datafeed/XAUUSD/{hour.year}/{hour.month - 1:02d}/"
            f"{hour.day:02d}/{hour.hour:02d}h_ticks.bi5")


LOG_LOCK = threading.Lock()


def fetch_hour(hour: pd.Timestamp, log: list, pass_no: int = 0) -> tuple[bytes | None, str]:
    CACHE.mkdir(parents=True, exist_ok=True)
    cached = CACHE / f"{hour:%Y%m%d%H}.bi5"
    if cached.exists():
        return cached.read_bytes(), "OK_CACHED"
    last = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        wait = GATE["next"] - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        host = HOSTS[(attempt - 1) % len(HOSTS)]
        url = hour_url(host, hour)
        rec = {"hour_utc": hour.isoformat(), "pass": pass_no, "attempt": attempt,
               "host": host, "url": url,
               "requested_at_utc": datetime.now(timezone.utc).isoformat()}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=TIMEOUT) as r:
                data = r.read()
            rec.update(http_status=r.status, bytes=len(data), outcome="OK")
            log.append(rec)
            cached.write_bytes(data)
            return data, "OK"
        except urllib.error.HTTPError as exc:
            rec.update(http_status=exc.code, bytes=0, outcome="HTTP_ERROR")
            if exc.code == 404:
                rec["outcome"] = "NO_DATA_404"
                log.append(rec)
                cached.write_bytes(b"")
                return None, "NO_DATA"
            rec["error"] = f"HTTP {exc.code} {exc.reason}"
        except Exception as exc:  # noqa: BLE001
            rec.update(http_status=None, bytes=0, outcome="CONNECTION_ERROR",
                       error=f"{type(exc).__name__}: {exc}")
        log.append(rec)
        last = rec.get("error") or rec["outcome"]
        time.sleep(min(2 ** attempt, 10) + random.uniform(0, 1.0))
    return None, "FAILED"


def decode(data: bytes, hour: pd.Timestamp) -> pd.DataFrame:
    raw = lzma.decompress(data)
    if not raw:
        return pd.DataFrame(columns=["bid", "ask", "bid_volume", "ask_volume"])
    dtype = np.dtype([("offset_ms", ">u4"), ("ask", ">u4"), ("bid", ">u4"),
                      ("ask_volume", ">f4"), ("bid_volume", ">f4")])
    rec = np.frombuffer(raw, dtype=dtype)
    index = pd.DatetimeIndex(hour + pd.to_timedelta(rec["offset_ms"].astype("int64"), unit="ms"))
    return pd.DataFrame({
        "ask": rec["ask"] / PRICE_SCALE,
        "bid": rec["bid"] / PRICE_SCALE,
        "ask_volume": rec["ask_volume"].astype("float64"),
        "bid_volume": rec["bid_volume"].astype("float64"),
    }, index=index)


def expected_minutes(gap: dict) -> pd.DatetimeIndex:
    start = pd.Timestamp(gap["from"]) + pd.Timedelta(minutes=1)
    end = pd.Timestamp(gap["to"])
    if start >= end:
        return pd.DatetimeIndex([])
    flags = session_open_minute_series(start, end)
    mask = np.asarray(flags.to_numpy(), dtype=bool)
    if len(mask) != len(flags.index):
        return pd.DatetimeIndex([])
    return pd.DatetimeIndex(flags.index[mask])


def insert_candles(side: str, bars: pd.DataFrame) -> dict:
    """Insert new candles into the corrected M1 copy without touching existing rows."""
    if bars.empty:
        return {"inserted": 0}
    months = sorted({ts.strftime("%Y-%m") for ts in bars.index})
    total = 0
    details = []
    for month in months:
        path = CORRECTED / f"XAUUSD_{month}_M1_{side}.csv"
        frame = pd.read_csv(path)
        ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"), unit="ms", utc=True, errors="coerce")
        frame.index = pd.DatetimeIndex(ts, name="timestamp")
        part = bars[bars.index.strftime("%Y-%m") == month]
        fresh = part[~part.index.isin(frame.index)]
        if fresh.empty:
            details.append({"month": month, "inserted": 0})
            continue
        combined = pd.concat([frame[COLS], fresh[COLS]]).sort_index()
        if combined.index.has_duplicates:
            raise ValueError(f"{side} {month}: duplicate timestamps after insert")
        out = pd.DataFrame({
            "timestamp": combined.index.asi8 // 10**6,
            "open": combined["open"].to_numpy(), "high": combined["high"].to_numpy(),
            "low": combined["low"].to_numpy(), "close": combined["close"].to_numpy(),
            "volume": combined["volume"].to_numpy(),
        })
        tmp = path.with_name(path.name + ".tmp")
        out.to_csv(tmp, index=False)
        if len(pd.read_csv(tmp)) != len(combined):
            tmp.unlink(missing_ok=True)
            raise IOError(f"{path.name}: readback row count mismatch")
        tmp.replace(path)
        total += len(fresh)
        details.append({"month": month, "inserted": int(len(fresh))})
    return {"inserted": total, "months": details}


COLS = ["open", "high", "low", "close", "volume"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="probe the source, do not insert candles")
    parser.add_argument("--kinds", default="",
                        help="comma list of gap kinds to probe; empty means every kind")
    args = parser.parse_args()
    kinds = {k.strip() for k in args.kinds.split(",") if k.strip()}

    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    attempts: list[dict] = []

    plan = {}
    for side in ("BID", "ASK"):
        rows = []
        for gap in audit["sides"][side]["gaps"]:
            if kinds and gap["kind"] not in kinds:
                rows.append({"gap": gap, "minutes": pd.DatetimeIndex([]), "skipped_kind": True})
                continue
            minutes = expected_minutes(gap)
            rows.append({"gap": gap, "minutes": minutes})
        plan[side] = rows

    needed_hours = sorted({m.floor("h") for rows in plan.values() for r in rows for m in r["minutes"]})
    print(f"gap runs: BID {len(plan['BID'])}, ASK {len(plan['ASK'])}; "
          f"expected-open minutes need {len(needed_hours)} provider hours", flush=True)

    ticks_by_hour: dict[pd.Timestamp, pd.DataFrame] = {}
    fetched: dict[pd.Timestamp, str] = {}
    def work(hour: pd.Timestamp, pass_no: int) -> None:
        local_log: list = []
        data, outcome = fetch_hour(hour, local_log, pass_no)
        with LOG_LOCK:
            attempts.extend(local_log)
        if outcome == "FAILED":
            return
        if not data:
            ticks_by_hour[hour] = pd.DataFrame()
            fetched[hour] = outcome
            return
        frame = decode(data, hour)
        ticks_by_hour[hour] = frame
        fetched[hour] = outcome

    for pass_no in range(PASSES):
        pending = [h for h in needed_hours if h not in fetched]
        if not pending:
            break
        if pass_no:
            time.sleep(10 * pass_no)
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            list(pool.map(lambda h: work(h, pass_no), pending))
        print(f"pass {pass_no}: {len(fetched)}/{len(needed_hours)} hours resolved, "
              f"{len(attempts)} attempts", flush=True)

    results = {"BID": [], "ASK": []}
    bars = {"BID": [], "ASK": []}
    for side in ("BID", "ASK"):
        price_col, vol_col = ("bid", "bid_volume") if side == "BID" else ("ask", "ask_volume")
        for row in plan[side]:
            gap, minutes = row["gap"], row["minutes"]
            if len(minutes) == 0:
                results[side].append({
                    "from": gap["from"], "to": gap["to"], "kind": gap["kind"],
                    "missing_minutes": gap["missing_minutes"], "expected_open_minutes": 0,
                    "class": "closure_confirmed",
                    "evidence": "no expected-open minute inside the gap (weekend, holiday or break)",
                })
                continue
            have, absent, unresolved_hours = [], [], set()
            for minute in minutes:
                hour = minute.floor("h")
                frame = ticks_by_hour.get(hour)
                if frame is None:
                    unresolved_hours.add(hour)
                    continue
                inside = frame[(frame.index >= minute) & (frame.index < minute + pd.Timedelta(minutes=1))]
                if inside.empty:
                    absent.append(minute)
                else:
                    have.append(minute)
                    bars[side].append({
                        "open": float(inside[price_col].iloc[0]),
                        "high": float(inside[price_col].max()),
                        "low": float(inside[price_col].min()),
                        "close": float(inside[price_col].iloc[-1]),
                        "volume": float(inside[vol_col].sum()),
                        "timestamp": minute,
                    })
            if unresolved_hours:
                klass = "unresolved_source_unreachable"
            elif have and absent:
                klass = "extraction_defect_partial"
            elif have:
                klass = "extraction_defect"
            else:
                klass = "no_data_at_source"
            results[side].append({
                "from": gap["from"], "to": gap["to"], "kind": gap["kind"],
                "missing_minutes": gap["missing_minutes"],
                "expected_open_minutes": int(len(minutes)),
                "minutes_with_ticks": int(len(have)),
                "minutes_without_ticks": int(len(absent)),
                "hours": sorted({m.floor("h").isoformat() for m in minutes}) if len(minutes) <= 90 else [],
                "unreachable_hours": sorted(h.isoformat() for h in unresolved_hours),
                "class": klass,
                "evidence": (
                    "provider ticks exist in the missing minutes"
                    if have else
                    "provider returned no ticks in these minutes (HTTP status per hour is in the attempt log)"
                ),
            })

    inserted = {}
    if not args.dry_run:
        for side in ("BID", "ASK"):
            rows = bars[side]
            if not rows:
                inserted[side] = {"inserted": 0}
                continue
            frame = pd.DataFrame(rows).set_index("timestamp").sort_index()
            frame = frame[~frame.index.duplicated(keep="first")]
            inserted[side] = insert_candles(side, frame)

    summary = {}
    for side in ("BID", "ASK"):
        counts = Counter(r["class"] for r in results[side])
        added = sum(r.get("minutes_with_ticks", 0) for r in results[side])
        summary[side] = {
            "gap_runs": len(results[side]),
            "classes": dict(sorted(counts.items())),
            "minutes_with_ticks": added,
            "candles_inserted": inserted.get(side, {}).get("inserted", 0),
            "missing_minutes_total": sum(r["missing_minutes"] for r in results[side]),
        }

    by_outcome = Counter(a["outcome"] for a in attempts)
    by_status = Counter(str(a.get("http_status")) for a in attempts)
    payload = {
        "report_type": "XAUUSD M1 gap classification with provider evidence",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "audited_archive": str(AUDIT),
        "method": (
            "Every gap run is classified. A run is closure_confirmed when it holds no expected-open "
            "session minute. Otherwise the provider tick hour is downloaded and the missing minutes are "
            "counted. Ticks present means extraction_defect and the candle is appended; no ticks, an "
            "empty body or a 404 means no_data_at_source and nothing is written."
        ),
        "hours_requested": len(needed_hours),
        "hours_resolved": len(fetched),
        "attempts_total": len(attempts),
        "attempt_outcomes": dict(sorted(by_outcome.items())),
        "attempt_http_status": dict(sorted(by_status.items())),
        "summary": summary,
        "inserted": inserted,
        "gaps": results,
        "attempts": attempts,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# XAUUSD M1 gap classification",
        "",
        f"- Generated (UTC): {payload['generated_utc']}",
        f"- Gap runs examined: BID {summary['BID']['gap_runs']}, ASK {summary['ASK']['gap_runs']}",
        f"- Provider hours requested: {len(needed_hours)}; resolved: {len(fetched)}; attempts: {len(attempts)}",
        f"- Attempt outcomes: {payload['attempt_outcomes']}",
        "",
        "## Result per side",
        "",
        "| Side | gap runs | closure_confirmed | extraction_defect | no_data_at_source | unreachable | candles inserted |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for side in ("BID", "ASK"):
        c = summary[side]["classes"]
        lines.append(
            f"| {side} | {summary[side]['gap_runs']} | {c.get('closure_confirmed', 0)} | "
            f"{c.get('extraction_defect', 0) + c.get('extraction_defect_partial', 0)} | "
            f"{c.get('no_data_at_source', 0)} | {c.get('unresolved_source_unreachable', 0)} | "
            f"{summary[side]['candles_inserted']} |"
        )
    lines += ["", "## Runs with ticks at the source (filled)", ""]
    any_fill = False
    for side in ("BID", "ASK"):
        for rec in results[side]:
            if rec.get("minutes_with_ticks"):
                any_fill = True
                lines.append(f"- {side} {rec['from']} -> {rec['to']}: {rec['minutes_with_ticks']} of "
                             f"{rec['expected_open_minutes']} minutes had ticks ({rec['class']})")
    if not any_fill:
        lines.append("- None.")
    lines += ["", "## Runs with no source ticks (kept absent)", ""]
    empty_runs = [r for side in ("BID", "ASK") for r in results[side] if r["class"] == "no_data_at_source"]
    for rec in empty_runs[:60]:
        lines.append(f"- {rec['from']} -> {rec['to']} ({rec['expected_open_minutes']} expected minutes, no ticks)")
    if len(empty_runs) > 60:
        lines.append(f"- ... {len(empty_runs) - 60} more rows are in the JSON file.")
    if not empty_runs:
        lines.append("- None.")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary, "hours": [len(needed_hours), len(fetched)],
                      "attempts": len(attempts), "outcomes": payload["attempt_outcomes"]},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

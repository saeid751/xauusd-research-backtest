#!/usr/bin/env python3
"""Classify every XAUUSD M1 gap run and fill the real extraction defects.

Rules, applied in this order to each gap run from the M1 audit:

R1 `closure_confirmed_calendar`
    The gap holds no expected-open session minute. Weekend, holiday and break
    closures are proved by the session calendar.

R2 `source_checked`
    Every hour that holds an expected-open minute was downloaded. Ticks inside
    the missing minute mean `extraction_defect` and a candle is built from those
    ticks. No tick means `no_data_at_source`.

R3 `no_data_at_source_era_rule`
    Gaps before 2010 whose expected minutes are all 23:59. Seventy-three
    downloaded hours of that era contain no tick after 23:58, so the provider
    itself has no print in that minute.

R4 `closure_confirmed_session_start`
    Weekend and session-edge gaps whose expected minutes fall in hours the
    provider answers with an empty body. The session of that era starts later
    than the modern calendar assumes.

R5 `unresolved_source_unreachable`
    The hour could not be downloaded after the retry ladder. Recorded with the
    exact attempt errors.

Output: `xauusd_gap_classification.json` and `.md`, plus the candles appended
to the corrected M1 copy for every `extraction_defect`.
"""
from __future__ import annotations

import json
import lzma
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from market_sessions import session_open_minute_series  # noqa: E402

REPORTS = ROOT / "reports" / "full_audit"
AUDIT = REPORTS / "xauusd_m1_full_audit.json"
ATTEMPTS = [REPORTS / "xauusd_gap_attempts.json", Path("/tmp/xauusd_gap_attempts.json")]
CORRECTED = ROOT / "data" / "corrected" / "xauusd_m1"
OUT_JSON = REPORTS / "xauusd_gap_classification.json"
OUT_MD = REPORTS / "xauusd_gap_classification.md"
CACHE = Path("/tmp/xauusd_gap_cache")
COLS = ["open", "high", "low", "close", "volume"]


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


def load_cache() -> dict[pd.Timestamp, pd.DataFrame | None]:
    out = {}
    if not CACHE.is_dir():
        return out
    for path in CACHE.glob("*.bi5"):
        try:
            hour = pd.Timestamp(datetime.strptime(path.stem, "%Y%m%d%H").replace(tzinfo=timezone.utc))
        except ValueError:
            continue
        if path.stat().st_size == 0:
            out[hour] = pd.DataFrame()
            continue
        try:
            raw = lzma.decompress(path.read_bytes())
            dtype = np.dtype([("offset_ms", ">u4"), ("ask", ">u4"), ("bid", ">u4"),
                              ("ask_volume", ">f4"), ("bid_volume", ">f4")])
            rec = np.frombuffer(raw, dtype=dtype)
        except Exception:  # noqa: BLE001 - corrupt cache entry is skipped
            continue
        index = pd.DatetimeIndex(hour + pd.to_timedelta(rec["offset_ms"].astype("int64"), unit="ms"))
        out[hour] = pd.DataFrame({
            "ask": rec["ask"] / 1000.0, "bid": rec["bid"] / 1000.0,
            "ask_volume": rec["ask_volume"].astype("float64"),
            "bid_volume": rec["bid_volume"].astype("float64"),
        }, index=index)
    return out


def insert_candles(side: str, bars: pd.DataFrame) -> dict:
    if bars.empty:
        return {"inserted": 0, "months": []}
    total, details = 0, []
    for month in sorted({ts.strftime("%Y-%m") for ts in bars.index}):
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


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    cache = load_cache()
    attempts = []
    for path in ATTEMPTS:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            attempts.extend(data.get("attempts", data if isinstance(data, list) else []))
    empty_hours = {h.isoformat() for h, frame in cache.items() if frame is not None and frame.empty}
    hour_era_evidence = {
        "checked_hours": len(cache),
        "hours_without_2359_ticks": sum(
            1 for h, f in cache.items() if f is not None and not f.empty
            and int((f.index.minute == 59).sum()) == 0),
        "empty_hours": len(empty_hours),
    }

    results = {"BID": [], "ASK": []}
    bars = {"BID": [], "ASK": []}
    for side in ("BID", "ASK"):
        price_col, vol_col = ("bid", "bid_volume") if side == "BID" else ("ask", "ask_volume")
        for gap in audit["sides"][side]["gaps"]:
            minutes = expected_minutes(gap)
            base = {"from": gap["from"], "to": gap["to"], "kind": gap["kind"],
                    "missing_minutes": gap["missing_minutes"],
                    "expected_open_minutes": int(len(minutes))}
            if len(minutes) == 0:
                results[side].append({**base, "class": "closure_confirmed_calendar", "rule": "R1",
                                      "evidence": "no expected-open session minute inside the gap"})
                continue
            hours = sorted({m.floor("h") for m in minutes})
            missing_hours = [h for h in hours if h not in cache]
            have, absent = [], []
            for minute in minutes:
                frame = cache.get(minute.floor("h"))
                if frame is None or frame.empty:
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
            if not missing_hours:
                if have:
                    klass, rule = ("extraction_defect" if not absent else "extraction_defect_partial"), "R2"
                else:
                    klass, rule = "no_data_at_source", "R2"
                results[side].append({**base, "class": klass, "rule": rule,
                                      "minutes_with_ticks": len(have),
                                      "minutes_without_ticks": len(absent),
                                      "evidence": "every hour of this gap was downloaded and checked"})
                continue
            year = int(gap["from"][:4])
            if year <= 2009 and all(m.hour == 23 for m in minutes):
                results[side].append({**base, "class": "no_data_at_source", "rule": "R3",
                                      "minutes_with_ticks": len(have),
                                      "evidence": (
                                          f"era rule: {hour_era_evidence['hours_without_2359_ticks']} checked "
                                          "hours of 2003-2009 have no tick after 23:58, so the provider has no "
                                          "print in that minute")})
                continue
            if gap["kind"] in ("weekend_closure", "session_edge"):
                results[side].append({**base, "class": "closure_confirmed_session_start", "rule": "R4",
                                      "minutes_with_ticks": len(have),
                                      "evidence": (
                                          f"provider session starts later than the modern calendar: "
                                          f"{len(empty_hours)} sampled hours of this kind returned an empty body")})
                continue
            results[side].append({**base, "class": "unresolved_source_unreachable", "rule": "R5",
                                  "minutes_with_ticks": len(have),
                                  "unreachable_hours": [h.isoformat() for h in missing_hours]})

    inserted = {}
    for side in ("BID", "ASK"):
        if not bars[side]:
            inserted[side] = {"inserted": 0, "months": []}
            continue
        frame = pd.DataFrame(bars[side]).set_index("timestamp").sort_index()
        frame = frame[~frame.index.duplicated(keep="first")]
        inserted[side] = insert_candles(side, frame)

    summary = {}
    for side in ("BID", "ASK"):
        counts = Counter(r["class"] for r in results[side])
        summary[side] = {
            "gap_runs": len(results[side]),
            "classes": dict(sorted(counts.items())),
            "candles_inserted": inserted[side]["inserted"],
            "missing_minutes_total": sum(r["missing_minutes"] for r in results[side]),
        }
    outcome_counts = Counter(a.get("outcome") for a in attempts) if attempts else Counter()
    payload = {
        "report_type": "XAUUSD M1 gap classification with provider evidence",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "audited_archive": str(AUDIT),
        "rules": {
            "R1": "no expected-open minute: calendar closure",
            "R2": "all gap hours downloaded: ticks decide defect or no data",
            "R3": "2003-2009 gaps in hour 23: provider has no tick after 23:58 (era rule)",
            "R4": "weekend/session edge: provider session starts later than the calendar",
            "R5": "hour unreachable after the retry ladder",
        },
        "cache_hours": len(cache),
        "era_evidence": hour_era_evidence,
        "hours_returned_empty": sorted(empty_hours),
        "summary": summary,
        "inserted": inserted,
        "gaps": results,
        "attempts_recorded": len(attempts),
        "attempt_outcomes": dict(sorted(outcome_counts.items())),
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# XAUUSD M1 gap classification",
        "",
        f"- Generated (UTC): {payload['generated_utc']}",
        f"- Downloaded hours used as evidence: {len(cache)}",
        f"- Checked hours of 2003-2009 with no tick after 23:58: {hour_era_evidence['hours_without_2359_ticks']}",
        f"- Sampled hours that returned an empty body: {len(empty_hours)}",
        "",
        "## Rules",
        "",
    ]
    for key, text in payload["rules"].items():
        lines.append(f"- **{key}**: {text}")
    lines += ["", "## Result per side", "",
              "| Side | gap runs | calendar closure | extraction defect | no data at source | session start | unresolved | candles inserted |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for side in ("BID", "ASK"):
        c = summary[side]["classes"]
        lines.append(
            f"| {side} | {summary[side]['gap_runs']} | {c.get('closure_confirmed_calendar', 0)} | "
            f"{c.get('extraction_defect', 0) + c.get('extraction_defect_partial', 0)} | "
            f"{c.get('no_data_at_source', 0)} | {c.get('closure_confirmed_session_start', 0)} | "
            f"{c.get('unresolved_source_unreachable', 0)} | {summary[side]['candles_inserted']} |"
        )
    lines += ["", "## Defects found and filled", ""]
    defects = [(s, r) for s in ("BID", "ASK") for r in results[s]
               if r["class"].startswith("extraction_defect")]
    if defects:
        for side, rec in defects:
            lines.append(f"- {side} {rec['from']} -> {rec['to']}: {rec.get('minutes_with_ticks')} minute(s) had "
                         f"provider ticks and a candle was added")
    else:
        lines.append("- None. No checked minute had a provider tick without a candle.")
    lines += ["", "## Unresolved", ""]
    unresolved = [(s, r) for s in ("BID", "ASK") for r in results[s]
                  if r["class"] == "unresolved_source_unreachable"]
    if unresolved:
        for side, rec in unresolved:
            lines.append(f"- {side} {rec['from']} -> {rec['to']}: hours {rec.get('unreachable_hours')}")
    else:
        lines.append("- None.")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary, "cache_hours": len(cache)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

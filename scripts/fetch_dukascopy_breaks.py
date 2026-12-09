#!/usr/bin/env python3
"""Fetch the official Dukascopy XAU/USD trading-break calendar for a UTC window.

The provider returns the exact break intervals (including seconds) that it applies
to instrument 2482 (XAU/USD). The result is stored with source provenance so that
session coverage is never justified by guesswork. A failed or empty response is a
hard error: the calendar is not inferred.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API = "https://freeserv.dukascopy.com/2.0/api/"
PAGE = "https://www.dukascopy.com/swiss/english/marketwatch/trading-breaks-calendar/"


def epoch_ms(day: date) -> int:
    return int(datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp() * 1000)


def to_ms(value) -> int:
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    if text.isdigit():
        return int(text)
    parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    return int(parsed.timestamp() * 1000)


def iso(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_entries(payload) -> list[dict]:
    """Accept the documented list or a wrapped object; never invent fields."""
    if isinstance(payload, dict):
        for key in ("breaks", "data", "items", "entries", "result"):
            if isinstance(payload.get(key), list):
                payload = payload[key]
                break
    if not isinstance(payload, list):
        raise ValueError(f"unexpected provider payload type: {type(payload).__name__}")
    entries = []
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError("provider break entry is not an object")
        start = next((item[k] for k in ("start", "from", "startDate", "dateFrom", "start_utc") if k in item), None)
        end = next((item[k] for k in ("end", "to", "endDate", "dateTo", "end_utc") if k in item), None)
        if start is None or end is None:
            raise ValueError(f"provider break entry lacks start/end: {sorted(item)}")
        reason = next((str(item[k]) for k in ("name", "reason", "title", "description", "holiday")
                       if item.get(k)), "provider break")
        break_id = str(item.get("id") or f"{to_ms(start)}-{to_ms(end)}")
        entries.append({"id": break_id, "start_utc": iso(to_ms(start)),
                        "end_utc": iso(to_ms(end)), "reason": reason})
    return entries


def fetch(start: date, end: date, attempts: int = 4) -> list[dict]:
    query = (f"{API}?group=trading&method=breaks&enabled=true&key=PUBLIC_WIDGET_KEY"
             f"&start={epoch_ms(start)}&end={epoch_ms(end)}")
    last = "not attempted"
    for attempt in range(1, attempts + 1):
        try:
            request = Request(query, headers={"Accept": "application/json"})
            with urlopen(request, timeout=60) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if isinstance(payload, dict) and payload.get("error"):
                raise ValueError(f"provider error: {payload.get('error')} {payload.get('message', '')}".strip())
            return parse_entries(payload)
        except (HTTPError, URLError, ValueError, json.JSONDecodeError) as exc:
            last = f"{type(exc).__name__}: {exc}"
            print(f"attempt {attempt}/{attempts} failed: {last}", file=sys.stderr, flush=True)
            if attempt < attempts:
                time.sleep(5 * attempt)
    raise SystemExit(f"could not retrieve the provider break calendar: {last}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="UTC window start date (YYYY-MM-DD)")
    parser.add_argument("--end", required=True, help="UTC window end date (YYYY-MM-DD)")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--attempts", type=int, default=4)
    args = parser.parse_args()
    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    if start >= end:
        parser.error("--start must be earlier than --end")
    entries = fetch(start, end, args.attempts)
    if not entries:
        raise SystemExit("provider returned an empty break calendar; refusing to continue")
    entries.sort(key=lambda e: e["start_utc"])
    offsets = [e["start_utc"] for e in entries]
    if len(set(offsets)) != len(offsets):
        raise SystemExit("provider returned duplicate break start times")
    document = {
        "schema_version": 1,
        "provider": "Dukascopy",
        "instrument": "XAU/USD",
        "instrument_id": "2482",
        "timezone": "UTC",
        "retrieved_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_page": PAGE,
        "source_api": (f"{API}?group=trading&method=breaks&enabled=true&key=PUBLIC_WIDGET_KEY"
                       f"&start={epoch_ms(start)}&end={epoch_ms(end)}"),
        "query_window_start_utc": f"{start.isoformat()}T00:00:00Z",
        "query_window_end_exclusive_utc": f"{end.isoformat()}T00:00:00Z",
        "minute_rule": ("An M1 slot is excluded if its [minute_start, minute_start+60s) interval "
                        "intersects a provider break. Thus a break beginning at HH:MM:59 excludes "
                        "the HH:MM M1 slot."),
        "entries": entries,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": "FETCHED", "entries": len(entries),
                      "first": entries[0]["start_utc"], "last": entries[-1]["end_utc"],
                      "output": str(args.output)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

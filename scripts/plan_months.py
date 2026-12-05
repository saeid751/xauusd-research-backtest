#!/usr/bin/env python3
"""Emit a GitHub Actions matrix of calendar months for xauusd-monthly-extraction.yml."""
from __future__ import annotations

import argparse
import json
from datetime import date


def months(start: date, end: date):
    y, m = start.year, start.month
    while date(y, m, 1) < end:
        first = date(y, m, 1)
        nxt = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
        a, b = max(first, start), min(nxt, end)
        if a < b:
            yield a, b
        y, m = nxt.year, nxt.month


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--sides", default="bid ask")
    p.add_argument("--max-months", type=int, default=60)
    a = p.parse_args()
    items = [{"from": s.isoformat(), "to": e.isoformat(), "label": f"{s.year}-{s.month:02d}",
              "sides": a.sides}
             for s, e in months(date.fromisoformat(a.start), date.fromisoformat(a.end))]
    if not items:
        raise SystemExit("no months in range")
    if len(items) > a.max_months:
        raise SystemExit(f"{len(items)} months requested, limit is {a.max_months}; split the range")
    print(json.dumps(items, separators=(",", ":")))


if __name__ == "__main__":
    main()

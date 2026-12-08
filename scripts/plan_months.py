#!/usr/bin/env python3
"""Emit a validated GitHub Actions matrix of calendar months for the XAUUSD archive."""
from __future__ import annotations

import argparse
import json
from datetime import date


ALLOWED_SIDES = {"bid", "ask"}


def months(start: date, end: date):
    """Yield non-overlapping [start, end) slices, one per calendar month."""
    if start >= end:
        raise ValueError("--start must be earlier than --end")
    y, m = start.year, start.month
    while date(y, m, 1) < end:
        first = date(y, m, 1)
        nxt = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
        a, b = max(first, start), min(nxt, end)
        if a < b:
            yield a, b
        y, m = nxt.year, nxt.month


def build_matrix(start: date, end: date, sides: str = "bid ask",
                 max_months: int = 60) -> list[dict[str, str]]:
    """Validate a requested extraction window and build its deterministic matrix."""
    if max_months < 1:
        raise ValueError("--max-months must be at least 1")
    requested_sides = sides.split()
    if not requested_sides or len(requested_sides) != len(set(requested_sides)):
        raise ValueError("--sides must contain bid and/or ask exactly once")
    unknown = set(requested_sides) - ALLOWED_SIDES
    if unknown:
        raise ValueError(f"unsupported side(s): {', '.join(sorted(unknown))}")
    windows = list(months(start, end))
    if not windows:
        raise ValueError("no months in range")
    if len(windows) > max_months:
        raise ValueError(
            f"{len(windows)} months requested, limit is {max_months}; split the range"
        )
    return [
        {
            "from": first.isoformat(),
            "to": last.isoformat(),
            "label": f"{first.year}-{first.month:02d}",
            "sides": " ".join(requested_sides),
        }
        for first, last in windows
    ]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--sides", default="bid ask")
    p.add_argument("--max-months", type=int, default=60)
    a = p.parse_args()
    try:
        items = build_matrix(
            date.fromisoformat(a.start), date.fromisoformat(a.end),
            sides=a.sides, max_months=a.max_months,
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps(items, separators=(",", ":")))


if __name__ == "__main__":
    main()

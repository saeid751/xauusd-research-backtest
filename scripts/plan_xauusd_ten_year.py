#!/usr/bin/env python3
"""Create and validate an exact 120-calendar-month XAUUSD extraction plan."""
from __future__ import annotations
import argparse, json
from datetime import date

def month_ranges(start: date, end: date):
    y, m = start.year, start.month
    while date(y, m, 1) < end:
        nxt = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
        yield max(start, date(y, m, 1)), min(end, nxt)
        y, m = nxt.year, nxt.month

def build_plan(start_text: str, end_text: str, exact_ten_years: bool = True):
    start, end = date.fromisoformat(start_text), date.fromisoformat(end_text)
    if start.day != 1 or end.day != 1 or start >= end:
        raise ValueError("start/end must be increasing first-of-month UTC dates")
    if start < date(2003, 5, 5):
        raise ValueError("XAUUSD M1 archive starts no earlier than 2003-05-05")
    items = [{"from": a.isoformat(), "to": b.isoformat(), "label": f"{a:%Y-%m}",
              "raw_tag_v2": f"xauusd-data-{a:%Y-%m}-{a.isoformat()}-{b.isoformat()}-v2",
              "raw_tag_v1": f"xauusd-data-{a:%Y-%m}-{a.isoformat()}-{b.isoformat()}-v1"}
             for a, b in month_ranges(start, end)]
    if exact_ten_years and len(items) != 120:
        raise ValueError(f"exactly 120 months required; received {len(items)}")
    if len(items) > 120:
        raise ValueError("maximum supported range is 120 calendar months")
    return items

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start",required=True); p.add_argument("--end",required=True)
    p.add_argument("--allow-short",action="store_true")
    a=p.parse_args()
    print(json.dumps(build_plan(a.start,a.end,not a.allow_short),separators=(",",":")))
if __name__=="__main__": main()

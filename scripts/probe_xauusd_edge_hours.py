#!/usr/bin/env python3
"""Probe the remaining post-2010 gap hours and the 2003 head edge.

Twenty-six hours decide the remaining gap classes:
* the 1-minute 23:59 gaps from 2010 to 2026,
* the two 2015-06-30 session-edge hours,
* the 2003-08-04 head edge hours.

Each hour is requested with a slow, patient ladder and the answer is cached in
/tmp/xauusd_gap_cache so the classification pass never requests it again.
"""
from __future__ import annotations

import json
import random
import time
import urllib.error
import urllib.request
from pathlib import Path

CACHE = Path("/tmp/xauusd_gap_cache")
CACHE.mkdir(parents=True, exist_ok=True)
HOSTS = ["https://datafeed.dukascopy.com", "https://www.dukascopy.com"]
HDR = {"User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/120 Safari/537.36"),
       "Referer": "https://www.dukascopy.com/"}
HOURS = [
    (2010, 12, 30, 23), (2012, 1, 1, 23), (2012, 12, 31, 23), (2013, 12, 31, 23),
    (2014, 12, 31, 23), (2015, 6, 30, 22), (2015, 6, 30, 23), (2019, 3, 10, 23),
    (2019, 4, 22, 23), (2020, 2, 18, 23), (2023, 8, 10, 23), (2024, 3, 11, 23),
    (2024, 10, 9, 23), (2024, 12, 11, 23), (2026, 12, 3, 23), (2026, 12, 6, 23),
    (2026, 12, 7, 23), (2026, 12, 8, 23), (2026, 12, 9, 23),
    (2003, 8, 4, 16), (2003, 8, 4, 17), (2003, 8, 4, 18), (2003, 8, 4, 19),
    (2003, 8, 4, 20), (2003, 8, 4, 21), (2003, 8, 4, 22), (2003, 8, 4, 23),
]
log = []

for year, month, day, hour in HOURS:
    target = CACHE / f"{year}{month:02d}{day:02d}{hour:02d}.bi5"
    if target.exists():
        continue
    done = False
    for attempt in range(1, 7):
        host = HOSTS[(attempt - 1) % len(HOSTS)]
        url = (f"{host}/datafeed/XAUUSD/{year}/{month - 1:02d}/{day:02d}/{hour:02d}h_ticks.bi5")
        rec = {"hour": f"{year}-{month:02d}-{day:02d}T{hour:02d}", "attempt": attempt,
               "host": host, "url": url}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=10) as r:
                data = r.read()
            target.write_bytes(data)
            rec.update(status=r.status, bytes=len(data), outcome="OK")
            log.append(rec)
            print(json.dumps(rec), flush=True)
            done = True
            break
        except urllib.error.HTTPError as exc:
            rec.update(status=exc.code, bytes=0, outcome="HTTP_ERROR")
            if exc.code == 404:
                target.write_bytes(b"")
                rec["outcome"] = "NO_DATA_404"
                log.append(rec)
                print(json.dumps(rec), flush=True)
                done = True
                break
        except Exception as exc:  # noqa: BLE001
            rec.update(status=None, bytes=0, outcome="CONNECTION_ERROR",
                       error=f"{type(exc).__name__}: {exc}")
        log.append(rec)
        print(json.dumps(rec), flush=True)
        time.sleep(5 + random.uniform(0, 3))
    if not done:
        print(f"hour {year}-{month:02d}-{day:02d}T{hour:02d}: all attempts failed", flush=True)

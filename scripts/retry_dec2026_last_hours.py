#!/usr/bin/env python3
"""Patient retry for the last two December hours (2026-12-11 13h and 22h)."""
import json, time, urllib.error, urllib.request, random
from pathlib import Path

CACHE = Path("/tmp/xauusd_dec2026_cache")
CACHE.mkdir(parents=True, exist_ok=True)
HOSTS = ["https://datafeed.dukascopy.com", "https://www.dukascopy.com",
         "http://datafeed.dukascopy.com"]
HDR = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/120 Safari/537.36",
       "Referer": "https://www.dukascopy.com/"}
log = []

for hour in (13, 22):
    target = CACHE / f"20261211{hour:02d}.bi5"
    if target.exists():
        continue
    done = False
    for attempt in range(1, 15):
        host = HOSTS[(attempt - 1) % len(HOSTS)]
        url = f"{host}/datafeed/XAUUSD/2026/11/11/{hour:02d}h_ticks.bi5"
        rec = {"hour": hour, "attempt": attempt, "host": host, "url": url}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=20) as r:
                data = r.read()
            target.write_bytes(data)
            rec.update(status=r.status, bytes=len(data), outcome="OK")
            log.append(rec)
            print(json.dumps(rec), flush=True)
            done = True
            break
        except urllib.error.HTTPError as e:
            rec.update(status=e.code, outcome="HTTP_ERROR")
            if e.code == 404:
                target.write_bytes(b"")
                rec["outcome"] = "NO_DATA_404"
                log.append(rec)
                print(json.dumps(rec), flush=True)
                done = True
                break
        except Exception as e:  # noqa: BLE001
            rec.update(status=None, outcome="CONNECTION_ERROR", error=f"{type(e).__name__}: {e}")
        log.append(rec)
        print(json.dumps(rec), flush=True)
        time.sleep(35 + random.uniform(0, 8))
    if not done:
        print(f"hour {hour}: all attempts failed", flush=True)

import csv
import os
from datetime import datetime, timezone
from collections import Counter

path = ".scratch/dukascopy-test/download/xauusd-m5-bid-2026-12-04-2026-12-04T21-14.csv"

print("File exists:", os.path.exists(path))

if not os.path.exists(path):
    print("ERROR: CSV not found in this workspace.")
else:
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print("Rows:", len(rows))
    print("Columns:", reader.fieldnames)

    timestamps = [int(r["timestamp"]) for r in rows]

    print("First UTC:", datetime.fromtimestamp(
        timestamps[0] / 1000, timezone.utc))
    print("Last UTC:", datetime.fromtimestamp(
        timestamps[-1] / 1000, timezone.utc))

    print("\nDuplicate timestamps:",
          len(timestamps) - len(set(timestamps)))

    print("Sorted:", timestamps == sorted(timestamps))

    gaps = [
        timestamps[i] - timestamps[i-1]
        for i in range(1, len(timestamps))
    ]

    print("\nGap distribution (minutes):")
    print(Counter(g / 60000 for g in gaps))

    print("Non-5-minute-multiple gaps:",
          sum(g % 300000 != 0 for g in gaps))

    flat = 0
    invalid = 0
    zero_volume = 0

    for r in rows:
        o, h, l, c, v = [
            float(r[k]) for k in
            ["open", "high", "low", "close", "volume"]
        ]

        if h == l:
            flat += 1

        if h < max(o, c) or l > min(o, c) or h < l:
            invalid += 1

        if v == 0:
            zero_volume += 1

    print("\nFlat candles:", flat)
    print("Invalid OHLC candles:", invalid)
    print("Zero-volume candles:", zero_volume)

    print("\nCurrent UTC:", datetime.now(timezone.utc))
    print("Validation completed.")

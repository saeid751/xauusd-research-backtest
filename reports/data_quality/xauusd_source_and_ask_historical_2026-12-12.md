# Bid source, specification, and Ask feasibility

## Bid source (as recovered)

- **Tool:** dukascopy-node **1.52.0** (npm), instrument **XAUUSD**.
- **Price type:** `bid`. **Timeframe:** `m1`. **Timezone:** UTC (`-utc 0`).
- **Flags used:** `-v` (volumes), `-fl` (include flats / zero-volume minutes), `-f csv`.
- **Timestamp:** Unix epoch **milliseconds** (UTC), first column.
- **Columns:** `timestamp,open,high,low,close,volume`.
- **Volume units:** CLI default (`millions`); not a central-market volume.
- **Coverage:** 2026-03-01 .. 2026-11-30, 9 monthly files, bid only.
- **Command template:**

```
node node_modules/.bin/dukascopy-node -i xauusd \
  -from YYYY-MM-01 -to <next-month>-01 -t m1 -p bid \
  -v -fl -f csv -dir <out> -r 3 --rate-limit-retries 5 --waf-mode off
```

## Ask from the same source: confirmed available

Same CLI, same instrument, `-p ask`. A real one-month probe was run:

| item | value |
|---|---|
| month | 2026-11 (ask) |
| rows | **36,824** |
| bytes | 2,072,023 |
| first / last UTC | 2026-11-01T00:00:00Z / 2026-11-30T23:58:00Z |
| bid rows for same month | 36,825 (last 2026-11-30T23:59:00Z) |
| common timestamps | 36,824 |
| OHLC violations | 0 |
| spread (ask.close - bid.close) | min 0.10 / median 0.549 / mean 0.681 / max 2.5 / negative 0 |

The only difference is the final minute: bid has 2026-11-30T23:59, ask ends at 23:58. This is a
source-side timing nuance, not a hole.

## Policy

- Bid and Ask are stored **separately**; they are **not merged** yet.
- When pairing is authorized, join on `timestamp` (intersection) and keep both raw sides.
- Ask must come from the same source (Dukascopy via dukascopy-node), never from a different feed.
- Ask for 2026-03..2026-11 has **not** been bulk-downloaded; only the 2026-11 probe exists.

# XAUUSD recovered data (2026-03 .. 2026-11)

Read-only recovery of the existing monthly XAUUSD data. **No file was re-downloaded.**
Source: Dukascopy via dukascopy-node. Timezone: **UTC**. Side: **bid only** (no ask in this set).
Timeframes: **M1** and **M5** (M5 built from M1, complete 5-minute buckets only).
CSV columns: `timestamp,open,high,low,close,volume`; `timestamp` is **Unix epoch milliseconds (UTC)**.

## Where the data lives

The CSV files (~41 MB: raw + clean + audit for 9 months) are not committed, because the
GitHub integration only accepts inline content and the 11 MB bundle could not be attached
as a release asset (project-scoped file key required). The exact local bundle is
`xauusd-2026-03_2026-11.tar.gz`, SHA-256
`866a067312f28328c4b57365d7cb9cd4ac2d0e4302e08a4edd41c8eee576eb52`.

## Inventory

See [`manifest.csv`](manifest.csv) for rows, UTC ranges, SHA-256 and status of every month.
Totals: clean M1 = **268,089**, clean M5 = **53,608**, raw M1 = **331,062**, raw M5 = **53,619**.

## The two repaired months

- **2026-07**: last bar `2026-07-31T20:59:00Z` (Friday), month cap `2026-08-01T00:00:00Z`
  (Saturday) -> 180 min of weekend closure. Audit `UNEXPECTED = 180`; now `unexpected = 0`.
- **2026-10**: last bar `2026-10-30T20:59:00Z` (Friday), month cap `2026-11-01T00:00:00Z`
  (Sunday) -> 1,620 min (27 h) of weekend closure. Audit `UNEXPECTED = 1620`; now `unexpected = 0`.

Neither is missing data, so no re-download was needed. The repair is: generate the missing
per-month manifests, reclassify the trailing weekend closure, and re-validate.

July M5 note: raw M5 has `2026-07-03T16:55:00Z` (a 4-bar partial bucket) that clean M5 drops;
hence 6,275 = (31,379 - 4) / 5.

## Next cycle

Recovered data ends `2026-11-30`. Calendar year 2027 has not started (2026-12-05), so all 12
months are `PENDING_NO_DATA` in [`2027-plan.json`](2027-plan.json). The immediate next month,
2026-12, was extracted with `scripts/monthly_extract.py`: M1 = 5,638 rows, M5 = 1,126 rows,
`2026-12-01T00:00Z` .. `2026-12-04T21:59Z`, 0 duplicates, 0 OHLC violations, resume verified.

## Committed raw month: 2026-03 (bid + ask)

March 2026 was extracted fresh from Dukascopy (bid and ask, M1) and committed under the
standard layout [`2026/03/`](2026/03/): 38,220 rows per side, `2026-03-01T00:00Z` ..
`2026-03-31T23:59Z`, 0 duplicates, 0 OHLC violations, 0 unexpected gap minutes, 0 negative
spreads. The bid file's SHA-256 (`bc499555…9821b`) is identical to the `raw_m1_sha256` for
2026-03 in `manifest.csv`, so the original recovered data is reproduced exactly.
Details: [`2026/03/manifest.json`](2026/03/manifest.json) and
[`reports/data_quality/xauusd_2026-03_qc.md`](../../reports/data_quality/xauusd_2026-03_qc.md).

# XAUUSD Current Data and Verification Status

**Snapshot date:** 2026-12-06  
**Evidence origin:** Freebuff workspace report pasted into the ChatGPT conversation. The workspace files themselves were not directly opened by this GitHub audit; therefore figures below are recorded as *reported*, not independently re-computed here.

## Overall status

- XAUUSD remains the reference market.
- Historical archive is **not yet complete**.
- A final profitability backtest must wait until the historical coverage is completed and audited.
- Strategy specifications, code preparation, and research infrastructure may proceed in parallel.
- No fresh extraction was authorized by this status note.

## Reported data inventory

Freebuff's latest summary reports:
- Total M1 Bid rows: 435,666.
- Total M1 Ask rows: 435,667.
- Reported first M1 date: 2003-05-05.
- Reported last data date: 2026-12-04.
- Current archive is sparse across large historical windows; it is not a continuous 10-year-per-period archive.
- Earlier source-coverage audit reported Bid/Ask M1 for 2003-05-05 through 2003-10-31, January 2025 sample, and 2026 data, with long missing periods between these windows.
- Historical D1 must be obtained directly from the source for dates before M1 begins. Do not synthesize pre-M1 D1 from unavailable M1.

## Latest reported verification

### Raw CSV vs processed Parquet
- Freebuff reports 659,595 raw 2026 CSV rows compared with processed Parquet and zero OHLC mismatches.
- March-November 2026 reported counts: Bid 268,081; Ask 268,080; common timestamps 268,080; one Bid-only timestamp.
- Earlier reports used a March-November count of 268,089 and described seven unidentified artifact rows. Latest report calls this a counting-methodology refinement. The exact reconciliation should remain documented with the filter/counting logic and timestamp-level evidence before this issue is considered fully closed.

### D1
- Reported 462 daily candles and 461 intervals.
- Reported interval distribution: 382 × 1 day, 67 × 2 days, 10 × 3 days, 1 × 335 days, 1 × 7,733 days.
- Reported large gaps: 2003-10-31 to 2025-01-01 (7,733 days), and 2025-01-31 to 2026-01-01 (335 days).
- These long gaps are archive-coverage gaps, not ordinary weekend closures.
- The previous statement that 94.6% of calendar days were missing because of weekends is incorrect and must not be repeated. Calendar-day absence must be decomposed into market closures, missing source archive, and other missing dates using an explicit trading calendar.

### Spread
- Reported calculation: Ask close minus Bid close on 435,665 common timestamps.
- Mean: 0.636306402855407.
- Median: 0.590000000000146.
- Min: approximately 0.001.
- Max: approximately 12.607.
- 25th percentile: 0.50; 75th: 0.72; 95th: 0.95.
- Zero and negative spread rows: 0.
- Treat this as Dukascopy-feed statistics, not LiteFinance spread. Outlier timestamps and market context still require review.

### W1
- Reported 80 weekly candles built from M1 with `resample("W-MON", label="left", closed="left", origin="start_day")`.
- Reported weekly interval: Monday 00:00 UTC through the following Monday boundary (end-exclusive).
- Reported 77 seven-day intervals and two abnormal gaps of 336 and 7,735 days.
- Full 80-week row-level table, source-bar counts, first/last timestamps, and partial-week flags should be retained as artifacts before W1 is treated as fully audited.

## GitHub and archive delivery

- The current Research Hub documentation is committed in this repository.
- The 31 MB ZIP was reported in Freebuff Workspace with SHA-256:
  `2e463be7bd6ac93af1d152ef907047661524171c6603ab294dfcc7ee88745c28`.
- This hash and ZIP contents have not been independently re-computed by the GitHub connector in this session.
- No Release asset URL has been verified. Therefore the data ZIP must **not** be described as uploaded to GitHub.
- GitHub text documentation is committed; binary asset upload remains a separate unresolved operation.

## Next gates

1. Complete historical source coverage for the approved XAUUSD date range, including the missing 2003-11 through 2024-12 windows where available.
2. Obtain direct D1 history before M1 begins.
3. Produce a complete source coverage manifest for Bid and Ask.
4. Audit all timeframes, W1 boundaries, partial bars, and gaps.
5. Store final raw/processed archive versions with checksums and verified Release/object-storage links.
6. Only then run formal strategy profitability backtests and out-of-sample selection.

## Status

`DATA_PARTIAL` — historical coverage is incomplete.  
`PROFITABILITY_BACKTEST` — blocked pending data completion and audit.  
`STRATEGY_SPECIFICATION` — may proceed in parallel.
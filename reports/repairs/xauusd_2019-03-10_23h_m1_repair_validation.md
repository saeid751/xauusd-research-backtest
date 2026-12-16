# XAUUSD 2019-03-10 23:00 UTC M1 Gap — Repair Evidence

**Status: PROVISIONAL SUPPLEMENT STAGED; IMMUTABLE RAW ARCHIVE NOT YET REPAIRED/CERTIFIED.**

## Gap

- Expected-open interval: 2019-03-10 23:00:00–23:59:00 UTC.
- Missing source candles: 60 BID + 60 ASK.
- The interval is within the scheduled session. A prior Dukascopy tick-file request succeeded and returned 1,505 records in this hour.

## Repair artifact

- `reports/repairs/xauusd_2019-03-10_23h_m1_bid_ask.csv`
- 120 rows: 60 BID and 60 ASK.
- SHA-256: `cf8ffed10810dbaf5f9d144527b588f96e1ea2bdfc409b961944bdac84086a5b`
- Timestamps are unique, minute-aligned and continuous on both sides.
- OHLC geometry passes; volume is nonnegative; BID/ASK timestamps match; ASK is above BID for each OHLC field.
- Tick count totals 1,505 on each side. Aggregated volume totals: BID 0.52585, ASK 0.48359.
- Close-spread range across the hour: 0.227–0.370.

## Source evidence and limitations

The earlier successful Dukascopy BI5 response was HTTP 200, 6,314 compressed bytes, 30,100 decompressed bytes, 20-byte records, 1,505 ticks; first tick 23:00:00.115 UTC and last tick 23:59:59.645 UTC. The raw BI5 payload was not retained, so its SHA-256 is unavailable. A later re-fetch returned HTTP 429.

A second March 2019 BID/ASK M1 archive from `kevingtlin/Market-Data-Lab` was used for cross-checking. Its README declares Dukascopy and `dukascopy-node@1.46.4`, so this is same-provider corroboration, not an independent source. It matches the overlay's OHLC exactly for 59 of 60 minutes per side. The only mismatch is 23:00 UTC: the reference M1 row is flat at the prior close, while the tick-derived overlay contains active OHLC. The cause remains unresolved; neither value is silently substituted.

The original raw March files are recorded in the archive manifest as:
- BID: 36,597 rows, 2,069,879 bytes, SHA-256 `51bbbb8f91406b4abc467cf00dfa01276b469a049cffc35ee9b036c2aeb5dc8e`.
- ASK: 36,597 rows, 2,070,549 bytes, SHA-256 `e07070b1bcbaa791ad576c9e860acd302519a7670c5cc391eddbd1c0580a7f61`.

Those exact raw CSV files were not present in the current Deepnote project runtime for a full raw-file read-back. They were not overwritten or modified.

## Builder integration test

Deepnote run `433b4cae-0d32-4f5c-ae34-b76d2d950849` completed successfully against a full-month test fixture built from the public March M1 reference files, with the target hour removed and the tick-derived overlay applied:

- Raw fixture gap before overlay: 120 missing side-minutes.
- Effective gap after overlay: 0.
- Overlay rows applied: 120.
- Target M5, M15 and H1 BID/ASK bars each passed exact source/expected minute-count checks.
- No builder errors.

This validates the overlay mechanism against a full-month fixture; it does **not** certify the original immutable archive. The fixture's external reference had no volume column, so zero volume was supplied for that test only. Do not treat its certification flag as the archive's certification.

## Safety and next gate

The PR branch builder supports `--repair-overlay`. The overlay is applied only as a separate derived-data supplement; raw M1 files remain immutable and raw archive certification remains tied to raw source files. Backtesting remains blocked until the original archive files are read back, the overlay is applied to those exact files, the 23:00 discrepancy is resolved or explicitly quarantined, and the complete Dev/Validation gates pass.

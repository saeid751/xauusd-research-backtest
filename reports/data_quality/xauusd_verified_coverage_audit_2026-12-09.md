# XAUUSD verified coverage audit — 2026-12-09

## Conclusion

The repository does **not** currently contain 21 complete, defect-free months. The verified continuous research range is exactly **12 complete months**:

- 2025-12-01 inclusive through 2026-12-01 exclusive.
- Immutable raw monthly Releases: 12 months (2025-12 through 2026-11).
- Session-only research Releases: 12 months (2025-12 through 2026-11).
- The yearly research Release is QC_PASSED and contains 355,549 Bid M1 and 355,549 Ask M1 rows.

## Why the extra months do not count

### 2025-01

Repository path `data/xauusd/2025/01/STATUS.json` explicitly marks the CSVs as `INVALID_SAMPLE_DO_NOT_USE`. Both Bid and Ask files are only 977 bytes with 20 data rows, are identical, and share the same Git blob SHA. This conflicts with the old commit message claiming 30,197 rows per side. These files must not be used in backtests.

### 2026-12

`data/xauusd/2026-12/manifest.json` contains only Bid M1/M5 data from 2026-12-01 through 2026-12-04. It is a partial-month snapshot, has no Ask side in that manifest, and is not a complete calendar month.

### Other repository CSV manifest entries

`data/xauusd/manifest.csv` records 2026-03 through 2026-11 as complete monthly snapshots, but those months are already within the verified 12-month yearly range; they do not add nine months beyond it.

## Backtest boundary

The EMA baseline backtest in `reports/backtests/xauusd_ema_baseline_2025-12_2026-11.md` used only the verified 12-month yearly Release. It did not use the invalid 2025-01 sample or partial 2026-12 snapshot.

## Ten-year extension

The ten-year extraction pipeline is a separate task, using 2016-12-01 through 2026-12-01 (120 months). It is not yet complete; every monthly job must pass QC and have a published, re-downloaded, checksum-verified immutable Release before the ten-year archive can be certified.

# Combined XAUUSD 10-year + 21-month archive backtest

The ten-year research window is 2016-12-01 inclusive to 2026-12-01 exclusive (120 calendar months). The recovered window is 2025-03-01 inclusive to 2026-12-01 exclusive (21 months), entirely nested within the ten-year window.

## Required durable inputs
- `data/recovery/xauusd_10y/bundles/`: 120 strict-QC monthly bundles.
- `data/recovery/xauusd_21m/bundles/`: 21 strict-QC monthly bundles.
- Every bundle must pass `package_xauusd_month.verify_bundle`; each source must have exact month coverage and exact Bid/Ask timestamp alignment.

## Run
```bash
python scripts/backtest_xauusd_archive_union.py \
  --ten-year-bundles data/recovery/xauusd_10y/bundles \
  --recovery-21m-bundles data/recovery/xauusd_21m/bundles \
  --output-dir reports/backtests/combined_10y_21m
```

The runner produces separate ten-year, 21-month and combined-union JSON reports and trade ledgers. Before the combined run, it compares every overlapping Bid and Ask timestamp and every OHLCV value across all 21 months. Any missing timestamp or price conflict aborts the run; no source is silently preferred. When exact equality is proven, the recovery archive is the recorded preferred provenance for the overlap and those timestamps are included once.

This script performs no download, upload, deletion or overwrite of source data. The existing ten-year extraction workflow remains responsible for monthly extraction, strict QC and immutable GitHub Release publication. Kaggle mirroring is a separate step and must verify uploaded file hashes before declaring success.

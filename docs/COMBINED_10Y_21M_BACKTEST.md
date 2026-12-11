# Unified XAUUSD M1 archive and multi-timeframe research

## Single source of truth
The current research branch stores the historical source in one flat directory:
`data/output/xauusd_all/`.

The audited Git tree contains 566 monthly M1 CSVs (BID and ASK for 283 calendar months, 2003-05 through 2026-11), alongside manifests, diagnostics and retained compressed artifacts. Use the M1 BID/ASK CSVs as the only candle source. The 120-month and 21-month periods are date filters over this same history, not separate archives or separate backtests.

The retired `data/archive/xauusd/monthly/` path is not canonical and must not be recreated. The older `scripts/backtest_xauusd_archive_union.py` bundle workflow expects a separate 120+21 tarball layout and is not the loader for this flat M1 archive; do not use it as-is for the current archive.

## Derived timeframe matrix
Build both BID and ASK independently from the same raw M1 source:

- M1: original source bars, with session-open classification retained.
- M5, M15, H1, H4, D1: UTC-aligned intraday/day aggregations.
- W1: UTC Monday-anchored weekly bars.
- MN1: UTC calendar-month bars, labeled at 00:00 UTC on the first day of each month (`MS`).

Higher-timeframe OHLCV uses only expected tradable-session M1 rows. Raw closure prints remain in M1 for audit but do not contaminate research bars. Each derived bar must record `source_m1_count`, `expected_m1_count`, and `is_complete`. Partial first/last bars must remain explicitly incomplete; never forward-fill or invent missing candles.

## Backtest rules
- Keep BID and ASK separate through signal generation and execution simulation; do not double-count spread.
- A multi-timeframe strategy must use a higher-timeframe bar only after its close is confirmed. Never expose a forming H1, D1, W1 or MN1 candle to an earlier M5/M15 decision (look-ahead bias).
- Run a single combined-history backtest over the unified source, with Dev/Validation/Lockbox date filters applied within that run. Do not concatenate overlapping 120-month and 21-month data twice.
- Before strategy results are certified, validate all 283 months for both sides, including file/hash inventory, gaps, OHLCV, duplicates, session calendar, UTC month/year boundaries, Monday week stitching, and incomplete-bar accounting.

## Current execution status
MN1 support has been added to `scripts/download_xauusd.py::resample_side` on branch `research/add-monthly-timeframe-2026-12-11`. Synthetic regression covers the March–April 2025 month boundary and both BID/ASK output paths. Full 283-month derived-output generation and certification are still pending because the existing flat archive is not mounted in the available execution environment; no re-download was started.

## Safety
Changes stay on a research branch. Do not modify raw M1 bytes, do not create a duplicate archive, do not incur paid storage/compute, and do not merge to `main` without explicit approval.

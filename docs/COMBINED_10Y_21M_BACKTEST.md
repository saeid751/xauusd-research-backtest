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


## Live archive audit update — 2026-12-11

The previous statement above that the archive was not mounted in the available execution environment is superseded for the current 10Y/21M work. The raw archive is now independently verified in GitHub and Kaggle:

- GitHub research branch: 566 M1 files, 283 months (2003-05..2026-11), 1,141,732,660 bytes; 283 manifest rows, all QC=PASS, names and sizes reconcile.
- Kaggle dataset `kbpl751/xauusd-historical-archive-20261210`: 697 source files / 1,254,594,690 bytes, plus its 112,713-byte transfer manifest. A private Kaggle CPU run previously verified all 697 source-file SHA-256 values, with zero missing/extra/size/hash mismatches. The live listing contains 698 entries including the manifest.
- The 10Y research window (2016-12..2026-11) has 195 missing expected-open M1 minutes across 81 runs. The nested 21M window (2025-03..2026-11) has zero missing expected-open M1 minutes. Do not synthesize missing minutes; incomplete bars remain quarantined.
- Two partial December 2026 M1 files are outside both research windows and are excluded.
- The existing full-history Kaggle output contains M5/M15/H1/H4/D1/W1, but not MN1; its 6,758 incomplete bars are not blanket-PASS. Use completeness flags.

A private, CPU-only, internet-disabled Kaggle kernel is running the 120-month flat builder (including MN1) and the EMA baseline separately for 10Y and the nested 21M window. Version 2 passed the 240-file raw preflight and produced the M5/M15/H1/H4/D1 BID/ASK Parquet outputs, then stopped because the compaction check expected 120 W1 parts while the Monday-anchored builder correctly emitted 121: the extra part contains the leading partial week labelled 2016-11-28. This is an orchestration assertion error, not a raw-data failure. Version 3 now allows that single leading W1 boundary part and explicitly checks that both the leading and terminal boundary bars are incomplete. Version 3 is submitted; its final completion, MN1 output, backtests and output hashes are still pending. The full 283-month derived build remains a separate future step.

The earlier 112/120 and 20/21 backtest reports use the retired monthly-tarball layout and are superseded; do not treat their metrics as current full-archive results. Use `scripts/backtest_xauusd_range.py` with `data/output/xauusd_all/` instead of the retired archive-union runner.

See the [current archive storage/readiness audit](../reports/storage/xauusd_archive_current_state_2026-12-11.md) and its [draft PR #22](https://github.com/saeid751/xauusd-research-backtest/pull/22). Raw data remains on the research branch; `main` is unchanged and no merge has occurred.


### Baseline metric interpretation

The EMA simulator reports R-multiple statistics. Its `simulate()` function accepts but does not apply the `risk_fraction` argument to position sizing or account-equity returns. Thus the 0.005 value passed by the orchestration is nominal metadata only; do not interpret the output as an applied 0.5%-risk or compounded account backtest. A separate position-sizing/equity layer is required for percentage-return reporting.


### Corrected engine requirement

The root `scripts/backtest_xauusd_range.py` / `scripts/backtest_xauusd_ema_baseline.py` path is not the final execution engine: the root EMA implementation builds M15 OHLC from M1 closes and lacks the event blackout, daily -2R and session/EOD flatten controls. Use the corrected `qa/scripts/backtest_xauusd_ema_baseline.py` engine (covered by `qa/tests/test_backtest_xauusd_ema_baseline_corrections.py`) for final simulation, with flat-archive BID/ASK loading and the source-linked BLS/Fed event calendar. Version 3's MTF build can be retained after read-back, but any root-engine trade metrics are diagnostic only. The corrected engine reports R multiples; position sizing/account-equity returns remain a separate layer.

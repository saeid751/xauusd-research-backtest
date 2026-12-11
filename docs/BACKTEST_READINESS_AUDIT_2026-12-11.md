# XAUUSD backtest-readiness audit — 2026-12-11

## Current decision

**Primary ICT/multi-timeframe backtest: BLOCKED pending the gates below.** The raw archive is available and the historical EMA run completed, but the currently stored research engine and the last full-history timeframe build have defects that must be corrected and revalidated first.

This is a non-destructive audit. No source candles were edited or deleted, no archive was re-downloaded, no Kaggle dataset version was published, and no change was merged to `main`.

## Findings confirmed by source inspection

### 1. EMA baseline engine defects

The previous `scripts/backtest_xauusd_ema_baseline.py` implementation and the corresponding Kaggle baseline notebook had these issues:

- M15 OHLC was derived from the resampled M1 close series. Consequently, M15 high/low were extrema of M1 closes, not the actual M1 high/low extremes. ATR could therefore be materially understated or otherwise distorted.
- Stop exits were filled at the stop price even when the executable Bid/Ask opening quote had gapped through the stop. This is optimistic execution.
- The `risk_fraction` parameter was not used for position sizing. Results are R-normalized and cannot be interpreted as a 0.5% account return or equity curve.
- The baseline did not enforce the project's 16:00 ET flatten or -2R daily stop.

The corrected engine now:
- builds M15 high/low from actual Bid M1 high/low and uses midpoint closes for EMA;
- only emits signals from complete 15-minute buckets;
- timestamps a signal at the completed M15 close, requiring an M1 execution row at that exact timestamp;
- fills a stop gap at the worse executable opening quote, retains conservative stop-first treatment when both levels are touched intrabar;
- supports explicit 16:00 ET flatten and daily realized-loss cutoff;
- documents that `risk_fraction` is compatibility-only and that the output is R-normalized, not account-sized.

Regression tests were added in `tests/test_backtest_xauusd_ema_baseline_corrections.py`. Final Deepnote regression rerun: **PASS — 7 tests, 0 failures, 0 errors** (run `d4004bf1-3690-46a6-98aa-4a7de3caef90`). Coverage includes M15 high/low ATR, incomplete M15 exclusion, long/short stop gaps, same-bar stop-first, daily loss stop, and 16:00 ET flatten.

### 2. Full-history Kaggle timeframe build

Kaggle notebook: `kbpl751/xauusd-full-history-research`.

The corrected Kaggle notebook run completed with **COMPLETE** status and the marker `XAUUSD_FULL_HISTORY_TIMEFRAME_BUILD: PASS` (kernel version 10). It processed all 283 months (2003-05 through 2026-11), generated 12 Bid/Ask M5/M15/H1/H4/D1/W1 files, and validated 4,840,912 output rows. The build took 304.842 seconds and checked each monthly source file's timestamp range against its manifest month.

The final output manifest records the 12 files, their byte counts, SHA-256 hashes, row counts, complete/incomplete counts, and the calendar module SHA-256. The 12 output files and both audit artifacts are present in the Kaggle notebook output. The small manifest (5,838 bytes) and incomplete-bar CSV (358,314 bytes) were downloaded for independent read-back; the CSV parsed successfully as a rectangular 6,758-row, 8-column file and reconciled exactly to the manifest. No source candles were downloaded again, modified, or republished.

The build contains 6,758 incomplete bars (3,379 per quote side): 578 M5, 611 M15, 616 H1, 621 H4, 622 D1, and 331 W1 per side. They are explicitly marked `is_complete=false`; the incomplete-bar CSV schema is now consistent for W1 and intraday rows. They remain excluded from signal generation pending the cause classification.

The incomplete bars are not all source corruption. They include:
- the first archive bucket on 2003-05-05, which is partial because the archive starts at 00:01 UTC;
- the terminal Monday-anchored W1 bucket beginning 2026-11-30, which is necessarily partial because the complete week extends beyond the archive end;
- other incomplete M5/M15/H1/H4/D1/W1 bars caused by missing expected-session M1 minutes or calendar-model uncertainty.

No synthetic candles have been inserted. The two known archive-boundary cases are being separated from the remaining unresolved M1-gap/calendar cases; all unresolved bars stay quarantined.

### 3. Historical session calendar and data gaps

The full-history EMA run recorded 11,149 missing minutes relative to the modeled expected-open calendar, out of 8,388,921 expected minutes. Some may be historical provider closures not fully represented by the proxy calendar; others are genuine archive gaps. The current model must not label all of them as data corruption or silently ignore them.

The calendar has provider-specific break coverage for only part of the archive and uses proxy rules outside that coverage. The remaining gap intervals need an explicit classification report. Trades that cross unclassified missing intervals must be flagged and excluded from the clean execution sample.

### 4. Previous baseline results are provisional

The previous full-history EMA metrics are preserved as historical output, but the engine defects above mean those metrics are **not a validated benchmark**. Re-run the baseline after the corrected engine passes regression tests. Do not compare future ICT results to the old EMA figures as if both used the same validated execution engine.

## Required completion gates

1. Correct and pass all engine regression tests, including true M15 range/ATR, signal-close timing, long and short gap stops, same-bar stop-first, daily loss stop, and 16:00 ET flatten.
2. Complete the incomplete-bar classification and M1 gap ledger. The Kaggle timeframe build and CSV schema now pass; the remaining incomplete bars must stay quarantined until classified.
3. Preserve the Kaggle output manifest and verify the 12 file hashes/row counts, monotonic unique timestamps, OHLC geometry, source/expected counts, and complete/incomplete reconciliation. The build manifest now provides these checks; a read-back of the manifest and incomplete CSV passed.
4. Finish classifying all 6,758 incomplete bars. Mark the first archive bucket and final partial W1 bar as range-boundary partials, not corrupt candles; leave all other bars unresolved/quarantined until the M1 gap ledger is reconciled. Do not use incomplete bars for signals.
5. Produce a complete gap ledger for the 11,149 missing expected-open M1 minutes, separating documented closures, proxy-calendar uncertainty, and unexplained source gaps.
6. Re-run the EMA comparator with the corrected engine and clearly state that it is an in-sample comparator, not an ICT edge test.
7. Before ICT strategy runs, implement and test the agreed event/confirmation-time rules, 16:00 ET flatten, -2R daily stop, one-position rule, and event blackout data where available. Record any unavailable historical news coverage rather than fabricating it.
8. Verify that derived timeframe files and reports are available from the Kaggle notebook output for reuse. Do not create a new Kaggle dataset version unless explicitly authorized.

## Branch and change control

- Working branch: `fix/backtest-engine-qa-2026-12-11`
- Base: `research/full-history-baseline-results`
- `main` was not changed.
- No merge has been performed.

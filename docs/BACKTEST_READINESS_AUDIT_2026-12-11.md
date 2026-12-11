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

The last recorded build processed all 283 months (2003-05 through 2026-11), generated 12 Bid/Ask M5/M15/H1/H4/D1/W1 files, and counted 4,840,912 output bars. It also classified 6,758 bars as incomplete.

However, the notebook's last recorded execution ended with **ERROR**, not PASS. The final validation attempted to unpack a two-dimensional array without transposing it (`oo,hh,ll,cc,vv=arr` rather than `arr.T`). The 12 files had been written before this error, but the final validation/manifest step was not reliably completed for that run.

A second defect exists in the incomplete-bar export: W1 rows include `ts_first` and `ts_last`, while intraday rows do not, so the appended CSV has inconsistent row widths. A standard CSV parser failed at line 3050. The custom reader could recover the rows, but the output schema itself must be fixed.

The incomplete bars are not all source corruption. They include:
- incomplete M5/M15/H1/H4/D1 bars caused by missing expected-session M1 minutes or calendar mismatches;
- W1 bars affected by holiday/calendar coverage;
- the final 2026-11-30 Monday-anchored W1 bar, which is necessarily partial because the complete week extends beyond the archive end.

They must be classified by cause and excluded from signal generation where incomplete; no synthetic candles may be inserted.

### 3. Historical session calendar and data gaps

The full-history EMA run recorded 11,149 missing minutes relative to the modeled expected-open calendar, out of 8,388,921 expected minutes. Some may be historical provider closures not fully represented by the proxy calendar; others are genuine archive gaps. The current model must not label all of them as data corruption or silently ignore them.

The calendar has provider-specific break coverage for only part of the archive and uses proxy rules outside that coverage. The remaining gap intervals need an explicit classification report. Trades that cross unclassified missing intervals must be flagged and excluded from the clean execution sample.

### 4. Previous baseline results are provisional

The previous full-history EMA metrics are preserved as historical output, but the engine defects above mean those metrics are **not a validated benchmark**. Re-run the baseline after the corrected engine passes regression tests. Do not compare future ICT results to the old EMA figures as if both used the same validated execution engine.

## Required completion gates

1. Correct and pass all engine regression tests, including true M15 range/ATR, signal-close timing, long and short gap stops, same-bar stop-first, daily loss stop, and 16:00 ET flatten.
2. Patch the Kaggle timeframe notebook's final validation and make the incomplete-bar CSV schema consistent; rerun the existing mounted archive without downloading or uploading the source data.
3. Re-read all 12 output files from disk/kernel output, verify row counts, monotonic unique timestamps, OHLC geometry, source/expected counts, SHA-256, and confirm the incomplete-bar manifest reconciles exactly to the output files.
4. Classify all 6,758 incomplete bars by cause. Mark the final partial W1 bar as an end-of-range partial, not a corrupt candle. Do not use incomplete bars for signals.
5. Produce a complete gap ledger for the 11,149 missing expected-open M1 minutes, separating documented closures, proxy-calendar uncertainty, and unexplained source gaps.
6. Re-run the EMA comparator with the corrected engine and clearly state that it is an in-sample comparator, not an ICT edge test.
7. Before ICT strategy runs, implement and test the agreed event/confirmation-time rules, 16:00 ET flatten, -2R daily stop, one-position rule, and event blackout data where available. Record any unavailable historical news coverage rather than fabricating it.
8. Verify that derived timeframe files and reports are available from the Kaggle notebook output for reuse. Do not create a new Kaggle dataset version unless explicitly authorized.

## Branch and change control

- Working branch: `fix/backtest-engine-qa-2026-12-11`
- Base: `research/full-history-baseline-results`
- `main` was not changed.
- No merge has been performed.

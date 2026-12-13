# XAUUSD historical holiday/calendar reconciliation — 2026-12-13

## Scope and safety

This is a data-calendar QA task only. No backtest was run. No raw M1 file was edited, overwritten, or synthesized.

A targeted subset of **23 months / 46 M1 CSV files** (BID and ASK) was retrieved from the existing private Kaggle archive to inspect 2011–2015 calendar anomalies. All 46 downloaded files matched the SHA-256 values in `TRANSFER_MANIFEST.json`. The subset was stored under `qa/kaggle_subset_2011_2015/`; it is a disposable QA copy, not a replacement for the canonical raw archive.

## Confirmed closure corrections

| Window (UTC) | Evidence from the raw archive | Calendar action |
|---|---|---|
| 2011-12-26 00:00–22:00 | 1,320 rows per side are flat and zero-volume; active quotes resume at the 22:00 boundary. | Added exact dated close window. |
| 2012-01-02 00:00–22:00 | 1,320 rows per side are flat and zero-volume; active quotes resume at the 22:00 boundary. | Added exact dated close window. |
| Good Friday 2013 | 1,320 rows per side inside the dated provider closure are flat and zero-volume; no active price movement. | Added exact dated closure 2013-03-28 21:00 to 2013-03-31 22:00. |
| Good Friday 2014 | 1,320 rows per side are flat OHLC; 1,319 are zero-volume and one is flat with non-zero volume. No active price movement. | Added exact dated closure 2014-04-17 21:00 to 2014-04-20 22:00. |
| Good Friday 2015 | Same: 1,320 flat, zero-volume rows per side. | Added exact dated closure 2015-04-02 21:00 to 2015-04-05 22:00. |
| New Year 2013–2014 | 1,380 rows per side during the closure are flat and zero-volume; Dukascopy's dated schedule specifies stop 22:00 UTC on Dec 31 and resume 23:00 UTC on Jan 1. | Added exact dated closure 2013-12-31 22:00 to 2014-01-01 23:00. |
| New Year 2014–2015 | 1,380 rows per side from 2015-01-01 00:00 through 22:59 are flat and zero-volume; first active BID row is at 23:00 UTC. | Added one archive-derived, year-specific closure 2014-12-31 22:00 to 2015-01-01 23:00. No general rule inferred. |

Official dated sources:
- 2011 Christmas/New Year schedule: https://www.dukascopy.com/swiss/english/about/ournews/-dbl199170
- 2013 Christmas/New Year schedule: https://www.dukascopy.com/swiss/cz/about/ournews/holiday-trading-hours-schedule-dbl199995?p=DFT
- 2013 Easter schedule: https://www.dukascopy.com/swiss/pt/about/ournews/easter-weekend-trading-hours-dbl199755/
- 2014 Easter schedule: https://www.dukascopy.com/europe/english/about/ournews/easter-weekend-trading-hours-dbl200038/
- 2015 Easter schedule: https://www.dukascopy.com/europe/deutsch/about/ournews/easter-holiday-news

## Unresolved source/calendar conflicts — do not silently classify

| Window | Raw BID/ASK evidence inside the cited official closure | Decision |
|---|---|---|
| 2012 Good Friday, 2012-04-05 21:00 to 2012-04-08 22:00 | 2,756 rows per side; 582 non-flat OHLC rows and 589 rows with non-zero volume. | Conflict between the dated notice and the archived feed. No closure override added. |
| 2012 Christmas Eve, 2012-12-24 18:30 onward | 28 rows per side from 18:30–18:57 UTC; 20 have non-flat OHLC and all 28 have non-zero volume, despite the published 18:30 close. | Existing official closure remains conservatively applied to research bars, but the override is marked `BLOCKED_CONFLICT`. These source rows are not certified. |
| 2012 New Year Eve, 2012-12-31 22:00 to 2013-01-01 23:00 | 1,498 rows per side; 26 rows have non-flat OHLC and non-zero volume inside the published closure window. | No closure override added. Source/feed provenance must be reconciled first. |

These are not ordinary missing-minute gaps. They are **observed candles during published closure windows**. The raw archive must remain immutable while the source/feed discrepancy is investigated.

## Remaining coverage issues

The prior full-archive calendar audit reported 4,966 unclassified expected-open missing M1 minutes per side. The confirmed 2013–2015 Good Friday windows account for 4,140 of those minutes; the 2013–2014 New Year windows account for another 120. Under the existing session model, the projected residual is therefore **706 minutes per side**, pending a fresh full-archive audit against the updated overrides.

The 2016–2024 research windows still have 196 minutes per side requiring source-level resolution (Dev: 139; Validation: 57). The 2025–2026 lockbox window had zero unclassified expected-open gaps in the prior audit. The 2011–2015 residual also includes short source gaps and 120-minute interruptions; no synthetic candles were created.

A special 2011 holiday Sunday opening-time statement remains ambiguous for XAUUSD specifically. No additional opening-hour assumption was added; the reported 706-minute residual is provisional under the existing session model.

## Other known data-quality item

The July 2015 diagnostic was repeated directly on the two SHA-256-verified monthly files. It found **17 consecutive zero-volume, non-flat M1 rows per side** from 2015-07-20 09:16 through 09:32 UTC. BID/ASK timestamps match exactly; all 17 rows have valid OHLC geometry; both sides have changing prices; the close spread is positive (0.222–0.333). This is a volume-field anomaly, not an OHLC geometry failure. Preserve raw volume=0, flag volume as unknown/unreliable for these rows, and block volume-dependent analysis until the source semantics are resolved.

## Additional targeted candle checks

The 22-month sample (805,723 rows per side) passed vectorized checks: zero timestamp-pair mismatches, zero unsorted/duplicate timestamps, zero OHLC geometry failures, zero invalid numeric rows, zero negative Bid/Ask spread values across open/high/low/close, zero negative volumes, and zero zero-volume/non-flat rows in those 22 months. Close-spread statistics for this sample: minimum 0.002, median 0.363, mean 0.4233, maximum 2.954; zero zero-spread rows.

The 31 focused market-session regression tests passed in Deepnote after the calendar changes. GitHub Actions did not execute the latest branch tests: the hosted runner was not allocated (runner ID 0, no steps/logs). This is an infrastructure block, not a test assertion failure.

## Status

- Transfer byte integrity: **PASS** (user-provided transfer report; 698/698 hashes matched).
- Targeted subset integrity: **PASS** (46/46 SHA-256 checks matched).
- Prior raw archive file/read/timestamp-pair audit: **PASS** (566 M1 side files, no file-integrity/read failures, BID/ASK timestamp mismatch count 0).
- Calendar regression tests: **PASS** (31/31 in Deepnote); GitHub Actions: **BLOCKED** before job start because no hosted runner was allocated.
- Calendar reconciliation: **PARTIAL** (dated closures added; three 2012 schedule/feed conflicts remain).
- Full candle-data certification: **BLOCKED**.
- Backtest: **NOT RUN**, as requested.

Next permitted work: run the full calendar audit against the updated overrides, complete the all-month OHLC/spread checks, then attempt only targeted provider re-fetches for confirmed missing intervals. Do not re-download the full archive, overwrite raw data, or merge this branch into `main`.

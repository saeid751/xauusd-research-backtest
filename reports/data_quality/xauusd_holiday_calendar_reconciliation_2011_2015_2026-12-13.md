# XAUUSD historical holiday/calendar reconciliation — 2026-12-13

## Scope and safety

This is a data-calendar QA task only. No backtest was run. No raw M1 file was edited, overwritten, or synthesized.

A targeted subset of **25 months / 50 M1 CSV files** (BID and ASK) was retrieved from the existing private Kaggle archive to inspect 2011–2015 calendar anomalies. All 50 downloaded files matched the SHA-256 values in `TRANSFER_MANIFEST.json`. The subset was stored under `qa/kaggle_subset_2011_2015/`; it is a disposable QA copy, not a replacement for the canonical raw archive.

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
- 2012 Easter schedule (XAU/XAG closed all day Friday 6 April): https://www.dukascopy.com/swiss/pt/about/ournews/trading-hours-during-easter-2012/
- 2012 Christmas/New Year schedule (Gold/Silver close 18:30/22:00 and resume 23:00): https://www.dukascopy.com/europe/english/about/ournews/holiday-trading-hours-schedule-dbl199690/

## Unresolved source/calendar conflicts — do not silently classify

| Window | Raw BID/ASK evidence inside the cited official closure | Decision |
|---|---|---|
| 2012 Good Friday, official XAU/XAG closure 2012-04-06 00:00–2012-04-07 00:00 UTC | 1,258 BID and 1,258 ASK rows inside the official full-day closure; 582 BID / 514 ASK rows have non-flat OHLC, and 589 BID / 518 ASK rows have non-zero volume. Active rows span 00:01–20:57 UTC. | Added the exact one-day official closure override, marked `BLOCKED_CONFLICT`; preserve raw rows and exclude them from derived research bars pending feed-provenance resolution. Do not extend the closure into Thursday or Sunday. |
| 2012 Christmas Eve, 2012-12-24 18:30 onward | 28 rows per side from 18:30–18:57 UTC; 20 have non-flat OHLC and all 28 have non-zero volume, despite the published 18:30 close. | Existing official closure remains conservatively applied to research bars, but the override is marked `BLOCKED_CONFLICT`. These source rows are not certified. |
| 2012 New Year Eve, 2012-12-31 22:00 to 2013-01-01 23:00 UTC | 1,498 rows per side; 26 rows per side have non-flat OHLC and non-zero volume, with active observations from 22:00 to 23:57 UTC on 31 December. | Added the exact official Gold/Silver closure override, marked `BLOCKED_CONFLICT`; preserve raw rows and exclude them from derived research bars pending feed-provenance resolution. |

These are not ordinary missing-minute gaps. They are **observed candles during published closure windows**. The raw archive must remain immutable while the source/feed discrepancy is investigated.

The derived timeframe builder was inspected: `scripts/build_xauusd_timeframes_flat.py::aggregate_month` applies the `expected_session_calendar` mask to raw rows before resampling. Therefore rows inside these documented closure windows are excluded from derived M5/M15/H1/H4/D1/W1/MN1 bars; the original raw rows remain unchanged and retained with conflict metadata. A real-data smoke test on the verified 2012-04, 2012-12, and 2013-01 BID/ASK files passed: no derived D1/M5 bars were emitted inside the 2012 Good Friday or 2012–2013 New Year closure windows (`DERIVED_BUILDER_CLOSURE_FILTER_PASS`).

## Remaining coverage issues

The prior full-archive calendar audit reported 4,966 unclassified expected-open missing M1 minutes per side. An exact overlap reclassification of that complete v16 gap-run inventory against the seven dated closure overrides that intersect expected-open gaps removes **4,264 minutes per side**, leaving **702 expected-open missing minutes per side**. This comprises 4,140 minutes from Good Friday 2013–2015, 120 minutes from New Year 2013–2015, plus two missing expected-open minutes inside the 2012 Good Friday closure and two inside the 2012–2013 New Year closure. The 2012 closure overrides also address observed raw candles inside official closure windows; those observed rows remain separate provenance conflicts. This is an exact reclassification of the existing gap inventory, and the fresh full-archive calendar audit v18 final v2 now confirms it. The final audit used source commit `7759a6fee6acd9d1eb2eb9ca18611ce466f2d5d9`, 115 calendar evidence sources, all 283 months, and completed in 503.8 seconds. BID/ASK gap lists are identical in all four windows.

Final window results:
- Full archive 2003-05–2026-11: 702 expected-open missing minutes per side across 98 runs; 889 unverified runs and 826,937 unverified minutes; verdict `NOT_READY_UNVERIFIED_SESSION_OR_GAPS`.
- Dev 2016–2022: 139 expected-open missing minutes per side across 78 runs; verdict `NOT_READY_UNVERIFIED_SESSION_OR_GAPS`.
- Validation 2023–2024: 57 expected-open missing minutes per side across 4 runs; verdict `NOT_READY_UNVERIFIED_SESSION_OR_GAPS`.
- Lockbox 2025–2026: zero expected-open missing minutes and zero unverified runs; verdict `PASS`.

Important distinction: `unverified_minutes` includes session-regime minutes that the current evidence cannot classify; it is not the same as missing expected-open M1 bars. The specific expected-open missing counts are 702 full archive, 139 Dev, 57 Validation, and 0 Lockbox. The data gate remains **BLOCKED** because Dev and Validation are not yet complete.

Machine-readable results: `reports/data_quality/xauusd_calendar_evidence_v18_final_summary_2026-12-13.json` and `reports/data_quality/xauusd_calendar_gap_reclassification_v18_2026-12-13.json`.

The 2016–2024 research windows remain unchanged by these pre-2016 closures: 196 minutes per side still require source-level resolution (Dev: 139; Validation: 57). The 2025–2026 lockbox window had zero unclassified expected-open gaps in the prior audit. The 2011–2015 residual also includes short source gaps and 120-minute interruptions; no synthetic candles were created. The fresh full-archive calendar audit v18 final v2 is complete and includes the exact 2012 Good Friday and 2012–2013 New Year closure overrides. The baseline v1 result (706 minutes per side) is superseded by the final v2 result (702 minutes per side).

A special 2011 holiday Sunday opening-time statement remains ambiguous for XAUUSD specifically. No additional opening-hour assumption was added; the reported 702-minute residual is provisional under the existing session model.

## Other known data-quality item

The July 2015 diagnostic was repeated directly on the two SHA-256-verified monthly files. It found **17 consecutive zero-volume, non-flat M1 rows per side** from 2015-07-20 09:16 through 09:32 UTC. BID/ASK timestamps match exactly; all 17 rows have valid OHLC geometry; both sides have changing prices; the close spread is positive (0.222–0.333). This is a volume-field anomaly, not an OHLC geometry failure. Preserve raw volume=0, flag volume as unknown/unreliable for these rows, and block volume-dependent analysis until the source semantics are resolved.

## Full-archive candle and spread audit

A separate read-only audit ran against the existing Kaggle archive (no full re-download and no raw writes): **283 months, 566 M1 side files, 10,364,649 BID rows and 10,364,649 ASK rows**, May 2003 through November 2026.

**Price-candle integrity: PASS**
- BID/ASK timestamp-pair mismatch months: 0.
- Unsorted or duplicate monthly files: 0 on both sides.
- Off-minute timestamps: 0.
- Invalid numeric rows: 0.
- OHLC geometry failures: 0.
- Non-positive OHLC prices: 0.
- Negative volume rows: 0.
- Negative or zero Bid/Ask spread observations: 0 across open/high/low/close.
- Raw archive modified: false.

**Volume semantics: UNRESOLVED**
- Exactly 17 zero-volume, non-flat OHLC rows per side, all in July 2015 (details above). No other such rows were found in the full 283-month scan.

**Close-spread distribution across all M1 rows**
- Minimum 0.001; median 0.404; mean 0.4644.
- P95 0.824; P99 1.867; P99.9 4.034; maximum 14.740.
- Active-price rows (7,995,809 timestamps where at least one side has non-flat OHLC): median 0.374; mean 0.4078; P95 0.660; P99 0.910; P99.9 2.057; maximum 14.740.
- No zero or negative spread observations.

**High-spread clusters flagged, not deleted**
- 2025-11-28 08:40–08:58 UTC: close spread reached 14.740 (maximum at 08:55).
- 2020-03-24: several high-spread clusters; maximum 14.424 in the inspected 08:15–12:20 window.
- 2020-03-29 22:01–22:03 UTC: close spread reached 14.527 around the Sunday reopen.
The inspected BID/ASK rows have valid OHLC geometry and positive spread. These are recorded high-spread observations, not proven data corruption; no independent second-source verification has yet been performed. Preserve them and account for them explicitly in any future cost model.

The older `xauusd_raw_archive_integrity.json` report marked the archive `BLOCKED` because its `read_month` validator aborts on the 17 zero-volume/non-flat rows. The new full scan separates the concerns correctly: **price OHLC integrity passes; volume semantics remain unresolved**. It also independently confirms full BID/ASK timestamp alignment, which the older report left null because it aborted.

The 22-month targeted sample (805,723 rows per side) separately passed vectorized checks: zero timestamp-pair mismatches, unsorted/duplicate timestamps, OHLC geometry failures, invalid numeric rows, negative spreads, negative volumes, or zero-volume/non-flat rows in those 22 months. The 2015-07 and 2020-03/2025-11 files were inspected separately; all 50 downloaded subset files matched their SHA-256 manifest entries.

The 32 focused market-session regression tests and 9 data-validator regression tests passed in Deepnote (41/41 total) after the 2012 Good Friday and New Year closure overrides. GitHub Actions did not execute the latest branch tests: the hosted runner was not allocated (runner ID 0, no steps/logs). This is an infrastructure block, not a test assertion failure.

## Status

- Transfer byte integrity: **PASS** (user-provided transfer report; 698/698 hashes matched).
- Targeted subset integrity: **PASS** (50/50 SHA-256 checks matched).
- Prior raw archive file/read audit: **PASS** for file inventory and file hashes (566 M1 side files; no manifest integrity mismatches). The new full scan independently confirms BID/ASK timestamp alignment and OHLC geometry.
- Full-archive price candle integrity: **PASS** (283 months; 10,364,649 rows per side; no timestamp, numeric, OHLC, or spread-sign failures).
- Spread quality: **PASS for sign/zero integrity; high-spread clusters flagged for second-source verification**.
- Volume semantics: **UNRESOLVED** (17 zero-volume/non-flat candles per side in July 2015).
- Calendar and data-validator regression tests: **PASS** (41/41 in Deepnote: 32 market-session + 9 validator); GitHub Actions: **BLOCKED** before job start because no hosted runner was allocated.
- Calendar reconciliation: **PARTIAL** (dated closures added; three 2012 schedule/feed conflicts remain, including 2012 Good Friday active raw rows inside the official full-day closure).
- Full candle-data certification: **BLOCKED**.
- Backtest: **NOT RUN**, as requested.

Next permitted work: rerun the full calendar audit against the updated overrides (including the exact 2012 Good Friday full-day closure) and reconcile the three 2012 schedule/feed conflicts. Only then attempt targeted provider re-fetches for confirmed missing intervals. The all-month OHLC/spread-sign audit is complete; do not re-download the full archive. Do not re-download the full archive, overwrite raw data, or merge this branch into `main`.

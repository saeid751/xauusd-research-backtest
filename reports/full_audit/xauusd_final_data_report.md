# XAUUSD data and candle mission report

- Generated (UTC): 2026-12-13T17:38:13.985292+00:00
- Scope: data and candles only. No Kaggle or GitHub transfer, no full re-download, no raw-file change.

## 1. M1 archive status

- Months: 284 (2003-05 .. 2026-12), BID and ASK for every month.

| Metric | BID | ASK |
|---|---:|---:|
| Rows | 10,377,230 | 10,377,230 |
| First candle (UTC) | 2003-05-05T00:01:00+00:00 | 2003-05-05T00:01:00+00:00 |
| Last candle (UTC) | 2026-12-10T19:45:00+00:00 | 2026-12-10T19:45:00+00:00 |
| Expected session minutes | 8,415,875 | 8,415,875 |
| Missing expected minutes (total) | 28,372 | 28,372 |
| Missing inside observed range | 4,484 | 4,484 |
| Missing before first / after last candle | 2,881 / 21,007 | 2,881 / 21,007 |
| Gap runs | 1638 | 1638 |
| Gap runs without closure evidence | 389 | 389 |
| Duplicate timestamps | 0 | 0 |
| OHLC geometry violations | 0 | 0 |
| Zero-volume non-flat candles | 17 | 17 |

BID/ASK: 284 of 284 months have identical timestamp sets; ask < bid on 0 rows.

### Gap classes (identical on both sides)

| Class | Runs | Minutes |
|---|---:|---:|
| holiday_closure | 21 | 61,764 |
| intraday_break | 396 | 1,739 |
| session_edge | 9 | 2,465 |
| weekend_closure | 1212 | 1,970,787 |

Market closures (weekend, holiday, session edge) are separated from real data defects. No gap is filled.

## 2. December 2026

- BID: 12,581 rows, last candle 2026-12-10T19:45:00+00:00.
- ASK plain raw file: 12,581 rows; corrected ASK: 12,586 rows; last candle 2026-12-10T19:45:00+00:00.
- Label stays **PARTIAL**.
- One-sided ASK minutes kept: 5 (2026-12-03, 12-06, 12-07, 12-09 at 23:59Z and 2026-12-10 19:46Z).
- Extension to the current date is **BLOCKED**: the Dukascopy tick endpoint returned HTTP 429 and then timed out. No full-history download was attempted and no candle was invented.
- MN1 for 2026-12 is written and flagged PARTIAL, never complete.

## 3. Corrections

- Corrected M1 copy: `/workspace/chats/3b58d5f04d7d532507bcbb08/data/corrected/xauusd_m1` (568 files).
- Files copied unchanged: 567.
- Files restored to the superset version: 1 (XAUUSD_2026-12_M1_ASK_PARTIAL.csv).
- The plain 2026-12 ASK file had lost five real candles; the superset file restored them. No raw file was edited.
- Zero-volume non-flat candles recorded: 34 (2015-07 BID and ASK, 17 each). Prices are untouched; volume is flagged as unreliable.
- Correction registry: `reports/full_audit/xauusd_corrections_registry.json`.

## 4. Timeframes

- Output: `/workspace/chats/3b58d5f04d7d532507bcbb08/data/corrected/xauusd_timeframes`
- Files: 3976 (284 months x 7 timeframes x 2 sides)
- Build status: **PASS_WITH_INCOMPLETE_BARS**

| TF | Files | Bars | Complete | Incomplete (in session) | Out of session |
|---|---:|---:|---:|---:|---:|
| M5 | 568 | 4,151,310 | 3,354,254 | 1,156 | 795,900 |
| M15 | 568 | 1,383,878 | 1,117,346 | 1,222 | 265,310 |
| H1 | 568 | 346,006 | 278,482 | 1,224 | 66,300 |
| H4 | 568 | 88,116 | 74,470 | 1,232 | 12,414 |
| D1 | 568 | 14,700 | 13,448 | 1,234 | 18 |
| W1 | 568 | 2,464 | 1,815 | 649 | 0 |
| MN1 | 568 | 568 | 318 | 250 | 0 |

- MN1 uses UTC month boundaries and one bar per month.
- W1 is Monday 00:00 UTC anchored and stitched across month boundaries.
- Partial months: 2003-05, 2026-12.

## 5. Validation

| Control | Checked | Failed |
|---|---:|---:|
| ohlcv_matches_m1 | 3410 | 0 |
| row_count_matches_m1 | 3408 | 0 |
| monotonic_unique_index | 3408 | 0 |
| utc_boundary_alignment | 2842 | 0 |
| month_partition_coverage | 3976 | 0 |

Overall verdict: **PASS**

## 6. Remaining defects

- 2026-12-11 onward is absent: the provider endpoint returned HTTP 429 and then timed out.
- Five one-sided ASK minutes exist in 2026-12 (2026-12-03/06/07/09 23:59Z and 2026-12-10 19:46Z); BID has no print there. They are kept and reported, not filled.
- 17 zero-volume non-flat minutes per side on 2015-07-20 09:16-09:32Z stay in the source with prices intact; their volume is unreliable and flagged in every derived bar.
- 389 gap runs (2127 minutes) have no closure-calendar evidence; the largest is 2013-12-31 21:59Z -> 2014-01-01 00:00Z (120 min) and similar New-Year edges.
- 4484 expected session minutes inside the observed range are absent on each side; 2127 of them are in gaps with no closure evidence.

## 7. Evidence files

- `reports/full_audit/xauusd_m1_full_audit.json` / `.md`
- `reports/full_audit/xauusd_corrections_registry.json`
- `reports/full_audit/xauusd_timeframe_build_manifest_corrected.json`
- `reports/full_audit/xauusd_timeframe_validation.json` / `.md`
- `reports/full_audit/xauusd_final_data_report.json`

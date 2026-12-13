# XAUUSD data and candle mission report

- Generated (UTC): 2026-12-13T23:37:23.504713+00:00
- Scope: data and candles only. No Kaggle or GitHub transfer, no full re-download, no raw-file change.

## 1. M1 archive status (corrected working copy)

- Months: 284 (2003-05 .. 2026-12), BID and ASK for every month.
- Raw archive rows: BID 10,377,230, ASK 10,377,230 (unchanged).
- Rows added from the primary tick feed: BID 1,514, ASK 1,513.

| Metric | BID | ASK |
|---|---:|---:|
| Rows | 10,378,862 | 10,378,862 |
| First candle (UTC) | 2003-05-05T00:01:00+00:00 | 2003-05-05T00:01:00+00:00 |
| Last candle (UTC) | 2026-12-11T21:59:00+00:00 | 2026-12-11T21:59:00+00:00 |
| Expected session minutes | 8,415,875 | 8,415,875 |
| Missing expected minutes (total) | 26,740 | 26,740 |
| Missing inside observed range | 4,366 | 4,366 |
| Missing before first / after last candle | 2,881 / 19,493 | 2,881 / 19,493 |
| Gap runs | 1634 | 1634 |
| Gap runs without closure evidence | 384 | 384 |
| Duplicate timestamps | 0 | 0 |
| OHLC geometry violations | 0 | 0 |
| Zero-volume non-flat candles | 17 | 17 |

BID/ASK: 284 of 284 months have identical timestamp sets; ask < bid on 0 rows.

### Gap classes (identical on both sides)

| Class | Runs | Minutes |
|---|---:|---:|
| holiday_closure | 20 | 60,022 |
| intraday_break | 392 | 1,735 |
| session_edge | 9 | 2,465 |
| weekend_closure | 1213 | 1,972,475 |

Market closures (weekend, holiday, session edge) are separated from real data defects. No gap is filled.

## 2. December 2026

- Before the retry: BID 12,581 rows, last candle 2026-12-10T19:45:00+00:00.
- After the retry: BID 14,100 rows (last 2026-12-11T21:59:00+00:00); ASK 14,100 rows (last 2026-12-11T21:59:00+00:00).
- Candles appended from the provider tick feed: BID 1,514, ASK 1,513.
- Fetch attempts recorded: 280; outcomes {'CONNECTION_ERROR': 156, 'HTTP_ERROR': 52, 'OK': 36, 'OK_CACHED': 36}.
- Tick aggregation was calibrated against stored M1 before the append: open/high/low/close difference 0.0 on 16 minutes per side, volume difference below 2e-9.
- Label stays **PARTIAL**: the month is not over. 2026-12-11 22:00Z returned an empty body, Saturday 2026-12-12 has no ticks, and the VM clock is before the Sunday open.
- One-sided ASK minutes kept: 0.
- MN1 for 2026-12 is recomputed from the extended M1 and flagged PARTIAL, never complete.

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
| M5 | 568 | 4,151,960 | 3,354,908 | 1,152 | 795,900 |
| M15 | 568 | 1,384,094 | 1,117,566 | 1,218 | 265,310 |
| H1 | 568 | 346,060 | 278,542 | 1,218 | 66,300 |
| H4 | 568 | 88,132 | 74,494 | 1,224 | 12,414 |
| D1 | 568 | 14,704 | 13,460 | 1,226 | 18 |
| W1 | 568 | 2,464 | 1,818 | 646 | 0 |
| MN1 | 568 | 568 | 318 | 250 | 0 |

- MN1 uses UTC month boundaries and one bar per month.
- W1 is Monday 00:00 UTC anchored and stitched across month boundaries.
- Partial months: 2003-05, 2026-12.

## 5. Gap reconciliation (0 unexplained versus 384 unresolved)

The two numbers measure different things. Both are correct.

- `unexplained_gap_runs = 0`: all 1,634 gap runs match a known class (weekend, holiday, intraday break, session edge).
- `unresolved_gap_runs = 384`: these runs still hold expected-open session minutes, so the calendar alone cannot close them.

| Class | BID | ASK | Meaning |
|---|---:|---:|---|
| closure_confirmed_calendar | 1016 | 1016 | no expected-open minute inside the gap |
| closure_confirmed_session_start | 228 | 228 | provider session of that era starts later than the calendar |
| no_data_at_source | 390 | 390 | provider returns no tick in the missing minutes |

Unresolved extraction defects: **0**.
Of the 384 unresolved runs, 383 are `no_data_at_source` and 1 is a provider session start (2015-06-30 22:00Z). No run is left without evidence.

## 6. Validation

| Control | Checked | Failed |
|---|---:|---:|
| ohlcv_matches_m1 | 3410 | 0 |
| row_count_matches_m1 | 3408 | 0 |
| monotonic_unique_index | 3408 | 0 |
| utc_boundary_alignment | 2842 | 0 |
| month_partition_coverage | 3976 | 0 |

Overall verdict: **PASS**

## 7. Remaining defects

- 2026-12 stays PARTIAL by design: the last provider candle is 2026-12-11 21:59Z. The market is closed after that and the VM clock is before the Sunday open.
- 0 ASK minute(s) in 2026-12 have no BID print (2026-12-03/06/07/09 23:59Z and 2026-12-10 19:46Z). They stay in the archive, are flagged as one-sided, and are not filled on the BID side.
- 17 zero-volume non-flat minutes per side on 2015-07-20 09:16-09:32Z stay in the source with prices intact; their volume is unreliable and is flagged in every derived bar.
- 384 gap runs (2063 minutes) hold expected-open minutes with no closure-calendar evidence. Every one is classified with provider evidence: the source returns no tick in those minutes, or the session of that era starts later than the modern calendar assumes. They are kept absent, not filled.
- 4366 expected session minutes inside the observed range are absent on each side; 2063 of them are in gaps with no closure evidence. They are reported, not filled.

## 8. Evidence files

- `reports/full_audit/xauusd_m1_full_audit.json` / `.md` (corrected M1, post-retry)
- `reports/full_audit/xauusd_m1_full_audit_raw.json` / `.md` (raw archive, read only)
- `reports/full_audit/xauusd_dec2026_fetch_attempts.json` (every fetch attempt)
- `reports/full_audit/xauusd_gap_classification.json` / `.md` (every gap run and its evidence)
- `reports/full_audit/xauusd_gap_attempts.json` (every gap probe attempt)
- `reports/full_audit/xauusd_status_tables.json` / `.md` (PASS/PARTIAL/FAIL per month and timeframe)
- `reports/full_audit/xauusd_corrections_registry.json`
- `reports/full_audit/xauusd_timeframe_build_manifest_corrected.json`
- `reports/full_audit/xauusd_timeframe_validation.json` / `.md`
- `reports/full_audit/xauusd_final_data_report.json`

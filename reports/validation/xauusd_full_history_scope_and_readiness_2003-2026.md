# XAUUSD full-history research scope and readiness

Date: 2026-12-11

## Scope decision

The only research window is the **entire verified archive**: 2003-05 through 2026-11 (283 calendar months). The former 10-year and 21-month windows are not separate backtest targets and must not be concatenated, compared as competing scopes, or used as the final result. Do not delete or rewrite immutable raw source data merely to retire those old labels.

Canonical source: private Kaggle dataset `kbpl751/xauusd-historical-archive-20261210`.

## Verified archive inventory

Evidence from the full-history Kaggle audit and `qa/kaggle_timeframe_audit/m1_gap_audit_summary_trimmed.json`:

- 283 monthly source partitions, 2003-05 through 2026-11.
- 566 raw M1 CSVs: 283 BID + 283 ASK; canonical GitHub manifest totals 10,364,649 rows per side (20,729,298 combined) and 1,141,732,660 raw CSV bytes.
- Kaggle transfer manifest: 697 source files, 1,254,594,690 bytes.
- Kaggle inventory and transfer manifest matched names and sizes; the saved remote-verification record explicitly says SHA-256 content verification was not requested. Do not describe the transfer as byte-for-byte SHA verified.
- Raw M1 rows: 10,364,649 per side.
- Session-filtered rows: 8,377,772 per side; 1,986,877 out-of-session rows per side.
- Expected open minutes: 8,388,921; observed open minutes: 8,377,772; 11,149 expected-open minutes missing, across 641 gap runs in 130 months.
- BID/ASK timestamp alignment was reported exact across all 283 monthly partitions in the prior preflight.

The archive starts at 2003-05-05 00:01 UTC and ends at 2026-11-30 23:59 UTC. December 2026 is not part of the complete-month archive and must not be added without verified complete source files.

## Existing full-history timeframe audit

The existing manifest `qa/kaggle_timeframe_audit/xauusd_full_history_timeframe_build_manifest.json` reports:

- `BUILD_PASS_WITH_INCOMPLETE_BARS` over 283 months.
- 12 derived outputs: M5, M15, H1, H4, D1 and W1, each BID and ASK.
- 4,840,912 total derived rows and 6,758 incomplete bars.
- The incomplete-bar classifier found 6,744 unresolved gap/calendar-proxy bars, 12 partial-start bars and 2 partial-terminal W1 bars. The 49,978 missing-M1 count is summed across derived timeframe bars; it is not the count of unique missing M1 timestamps.
- MN1 was not included in this full-history manifest. Do not claim all seven timeframes were built.

Incomplete bars remain in audit outputs but must not generate strategy signals. No synthetic or forward-filled candles are allowed.

## Previous full-history backtest is not the final result

The Kaggle notebook `kbpl751/xauusd-full-history-ema-baseline` completed a 283-month baseline run, but its execution model is obsolete for final research. It reported 3,237 trades, expectancy -0.279R, profit factor 0.633 and net -903R before slippage. Its own limitations state that it did not apply NFP/CPI/FOMC blackouts, the 16:00 ET flatten, or the daily -2R stop; it also did not model gap-through execution or LiteFinance-specific costs. Its ATR was calculated from resampled M15 midpoint bars rather than the corrected QA engine's actual BID M1 high/low. Preserve this as a historical comparator only; do not label it the corrected full-history backtest.

## Full-history execution changes

Branch: `research/full-history-backtest-2003-2026`.

The reusable corrected runner `qa/scripts/backtest_xauusd_flat_range.py` accepts arbitrary UTC start/end boundaries and can run the full archive without 10-year/21-month sub-windows. This branch adds `annotate_gap_exposure`: every trade spanning a missing expected-open M1 minute is flagged with the number of crossed missing minutes. Reports include both all-trade and gap-free metrics. Missing candles are never synthesized.

The GitHub regression workflow now includes `qa/**` and discovers both root and QA tests. Full-history execution itself must run against the Kaggle-mounted archive; GitHub Actions does not have the private Kaggle dataset mounted by default.

## Current verified readiness state (2026-12-11)

### Event calendar: PASS with disclosed inferred FOMC times

The full-range calendar is built and committed at:
- `data/calendar/us_high_impact_events_2003-05-01_2026-11-30.csv`
- `data/calendar/us_high_impact_events_2003-05-01_2026-11-30.json`
- Builder: `qa/scripts/build_us_high_impact_event_calendar.py`

Evidence:
- Status: `PASS_WITH_INFERRED_FOMC_TIMES`; 885 events; zero unresolved FOMC pages.
- BLS: 282 NFP + 282 CPI releases. Each series has one documented missing reference period, 2025-10, explicitly cancelled by BLS during the 2025 lapse. No unexplained missing, duplicate or unexpected reference periods remain.
- FOMC: 193 statements, 116 press conferences and 12 SEP events.
- 209 FOMC event times are inferred from documented historical release patterns; these are flagged in `time_status`, not represented as explicit timestamps.
- Three BLS revised dates are explicitly sourced from the official revised-release schedule: November 2025 CPI and January 2026 NFP/CPI. The 2025-10 NFP/CPI cancellations are recorded as exceptions.
- Event CSV SHA-256: `a752ae8e10e4c347eb9fee148076be90977da281c8d9464ce3038d41e53f5e12`.

### Code and test validation

- The corrected engine now supports the user's stated zero-spread execution assumption by filling both sides at the Bid/Ask midpoint. A separate source-Bid/Ask sensitivity preserves the Dukascopy variable spread exactly once. Commission is not modeled because no broker commission rate has been supplied.
- The runner verifies the event CSV against its metadata SHA-256.
- The runner now verifies raw BID/ASK files against the Kaggle transfer manifest (sizes and SHA where present) and against the canonical GitHub archive manifest (SHA-256, size, row count, first and last UTC timestamps) for all 566 files.
- Deepnote test run `df50694b-4341-454d-b5c5-71fd8b1c96e9`: 78 QA tests and 6 root timeframe tests passed.
- GitHub Actions still cannot provide a CI result: run #801 (ID `48872599584`) created two matrix jobs but both failed with empty step arrays, before any checkout/install/test step ran. This matches the account's spending/billing limit and is an execution-platform blocker, not a failing test result. The tests above were run directly in Deepnote. [Inspect GitHub Actions run](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48872599584).

### Kaggle full-history execution (2026-12-11)

- Notebook: `kbpl751/xauusd-full-history-corrected-backtest-2003-2026`
- URL: https://www.kaggle.com/code/kbpl751/xauusd-full-history-corrected-backtest-2003-2026
- Kernel ID: `151392649`; saved version: `2`.
- Version 1 stopped before raw-file loading/simulation because the root range-loader import path was incomplete and text serialization normalized CSV line endings. Version 2 fixes the import fallback and embeds all source files as base64 bytes; the notebook now checks the event CSV SHA before invoking the runner.
- No active one-year or ten-year workflow file exists on the working branch or on `main`. The old 10-year Kaggle notebook/release artifacts are preserved only as historical audit records; they are not used by this full-history run. Raw archive data has not been deleted.
- Latest Kaggle session status observed: `RUNNING`. At the last status check, no output files or logs had been published yet; the runner captures subprocess output and emits it after completion. No performance result is available yet.

### Remaining work before completion

1. Monitor Kaggle version 2 until it completes or returns an actionable error.
2. Confirm the 566-file reconciliation against both the Kaggle transfer manifest and GitHub canonical archive manifest before accepting any trade result; abort if any SHA, size, row count or timestamp bound differs.
3. Produce the primary zero-spread results plus source-Bid/Ask sensitivity, slippage cases, event-blackout sensitivities, trade ledgers and artifact hashes.
4. Report both all-trade and gap-free metrics. The current session audit flags 11,149 expected-open minutes across 641 gaps, but the pre-2016 calendar is a generic proxy rather than a complete historical Dukascopy provider calendar. Treat those gaps as quarantined exposure, not proven missing tradable minutes; do not synthesize candles.
5. Save the final report and trade ledgers in GitHub and retain the Kaggle notebook output. The EMA baseline is not an ICT setup and cannot establish an ICT edge.

## Acceptance rule

Do not mark the full-history backtest complete until the corrected 283-month run finishes, all source inputs are reconciled, all tests pass, event-calendar coverage and unresolved pages are disclosed, and the report plus trade ledger are saved. The baseline comparator is not an ICT setup and cannot establish an ICT edge.

# XAUUSD full-history research scope and readiness

Date: 2026-12-11

## Scope decision

The only research window is the **entire verified archive**: 2003-05 through 2026-11 (283 calendar months). The former 10-year and 21-month windows are not separate backtest targets and must not be concatenated, compared as competing scopes, or used as the final result. Do not delete or rewrite immutable raw source data merely to retire those old labels.

Canonical source: private Kaggle dataset `kbpl751/xauusd-historical-archive-20261210`.

## Verified archive inventory

Evidence from the full-history Kaggle audit and `qa/kaggle_timeframe_audit/m1_gap_audit_summary_trimmed.json`:

- 283 monthly source partitions, 2003-05 through 2026-11.
- 566 raw M1 CSVs: 283 BID + 283 ASK.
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

## Remaining blockers before a final full-history result

1. Generate and certify the complete NFP/CPI/FOMC calendar for 2003-05 through 2026-11. The original BLS hostname returned HTTP 403 from the Deepnote machine; the official BLS mirror `blsmon1.bls.gov` was reachable. The event-calendar script was corrected to use the mirror and to import its retry classes, but its full-range build is still being verified.
2. Run the corrected QA engine over all 283 months in one continuous window, not separate 10-year and 21-month slices.
3. Verify source file hashes against both the GitHub source manifest and Kaggle transfer manifest before the run; the existing size-only remote verification is insufficient for a final reproducibility claim.
4. Report full and gap-free metrics, exact gap exposure, event-calendar status, slippage sensitivity, trade ledger hashes, source/runtime versions and the exact UTC interval.
5. Run full tests and retain the CI job logs. A previous GitHub Actions run failed with empty job-step arrays before tests executed; this is not evidence of a code-test failure or pass.

## Acceptance rule

Do not mark the full-history backtest complete until the corrected 283-month run finishes, all source inputs are reconciled, all tests pass, event-calendar coverage and unresolved pages are disclosed, and the report plus trade ledger are saved. The baseline comparator is not an ICT setup and cannot establish an ICT edge.

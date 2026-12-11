# XAUUSD readiness audit and QA fixes — 2026-12-11

## Scope and safety

This audit was performed before starting the ICT/price-action backtest stage. The immutable Kaggle source archive was not re-downloaded, re-uploaded, or modified. No new Kaggle Dataset version was created. No changes were made to `main`; all changes in this audit are isolated on `research/readiness-fixes-2026-12-11`.

## Verified source archive

The private Kaggle dataset `kbpl751/xauusd-historical-archive-20261210` remains independently verified:

- 697 expected source files; 697 mounted files.
- Total bytes: 1,254,594,690.
- Full SHA-256 verification: 697/697 passed.
- 283 complete M1 calendar months: 2003-05 through 2026-11.
- December 2026 partial data remains quarantined and is not included in the 283-month research range.

## Issues found and corrected in the QA package

1. **QA session-calendar divergence.** The `qa/market_sessions.py` copy was behind the root module. It lacked `last_expected_open_minute_mask`, while the QA backtest engine imported and called it. It also lacked the current 2015 boundary-print override and a provider-calendar record. The QA calendar module and its calendar data files were synchronized to the currently audited root versions.
2. **Bid/Ask silent row dropping.** The QA range runner previously intersected Bid and Ask timestamps and silently discarded one-sided timestamps before signal calculation. It now fails closed if indexes are not identical, UTC-aware, unique, and increasing. This prevents a mismatched quote feed from silently changing the tested sample.
3. **Stale FOMC extension tests.** The extended test module expected two removed legacy functions. The current event-calendar implementation uses `derive_related_fomc_events` and `parse_fomc_statement_page`; the extension tests were rewritten to test the current public functions, including SEP/press-conference separation, emergency statement timing, fallback provenance, and unresolved timing.

## Test evidence

- Root project test suite: 100 tests passed in the full project run recorded on 2026-12-11.
- QA package test suite, run from its own package root to prevent import-path masking: 66 tests passed.
- Strict Bid/Ask tests: exact alignment passes; one-sided mismatch and naive timestamps are rejected.
- The 28-file Python compilation check passed.
- The first isolated QA run exposed four calendar failures and one stale test import; these were corrected. The subsequent complete QA suite completed with exit code 0.

## Data-quality items that remain explicitly unresolved

The full-history timeframe manifest is `BUILD_PASS_WITH_INCOMPLETE_BARS`:

- 12 derived files (Bid/Ask × M5/M15/H1/H4/D1/W1), 4,840,912 rows total.
- 6,758 incomplete bars are listed separately.
- 6,744 incomplete bars remain classified `UNRESOLVED_M1_GAP_OR_CALENDAR_PROXY`.
- 12 are known archive-start partials and 2 are terminal W1 partials.
- No synthetic bars were inserted; incomplete bars are quarantined.

The M1 gap audit reports 11,149 missing expected-open minutes across 641 runs in 130 months (99.8671% modeled expected-open coverage). This is not automatically equivalent to corrupted source data: some historical closures are not fully represented by the proxy calendar. These minutes must remain flagged, not filled synthetically or silently relabeled as holidays.

## Important backtest-engine discrepancy

The prior full-history EMA run on Kaggle kernel `151352127` used an earlier notebook-local implementation. That implementation did not include the current QA engine's full controls and limitations:

- ATR was calculated from M15 aggregates of midpoint M1 closes rather than the current engine's M1-derived M15 high/low.
- Stop-gap execution at the worse opening quote was not implemented.
- The run omitted scheduled-session-close flattening, 16:00 ET flattening, daily -2R controls, and the optional macro-event blackout.

Therefore the previously reported 3,237-trade EMA result is a **preliminary historical comparator only**. It must not be presented as the final result of the corrected engine. The corrected engine must be run against the exact 283-month Bid/Ask archive before the ICT strategy suite begins.

## Remaining readiness gates

1. Verify the 12 derived timeframe output files are persistently accessible from the saved Kaggle notebook output, including file names, byte sizes, and hashes; do not rebuild or upload the raw dataset.
2. Run the corrected QA engine on all 283 months using strict Bid/Ask alignment and the same approved research session calendar. Produce a reproducible report and trade ledger.
3. Report the 11,149 expected-open M1 gaps and the 6,744 unresolved incomplete higher-timeframe bars as explicit exclusions/limitations. Do not synthesize candles.
4. Only after the corrected baseline and output persistence checks pass, begin pre-registered ICT components and combinations.

This report records readiness fixes, not final authorization that all data-quality issues are resolved or that the ICT backtest stage has already started.

# XAUUSD timeframe validation status — 2026-12-11

## Scope and verdict

This is a code-level regression update, not a full-history archive certification.

**Synthetic timeframe matrix including MN1: PASS. Full 283-month M5/M15/H1/H4/D1/W1/MN1 validation: BLOCKED / NOT RUN.**

The connected Deepnote project does not contain the reported Freebuff flat source directory `data/output/xauusd_all/`, the 566 complete-month BID/ASK CSVs, or derived Parquet outputs. The live Kaggle dataset remains the previously audited six-file probe/metadata dataset, not the historical archive. The Freebuff filesystem is not exposed to this session. No market data was downloaded, altered, deleted, or re-extracted.

## Code inspected

Branch: `research/add-monthly-timeframe-2026-12-11`

The production resampler is `scripts/download_xauusd.py::resample_side`:
- M1 preserves source rows and tags `is_session_open`.
- M5/M15/H1/H4/D1/W1 aggregate only session-open M1 rows.
- Every higher-timeframe bar records `source_m1_count`, `expected_m1_count`, and `is_complete`.
- W1 is Monday-anchored (`W-MON`) and UTC-based.
- A previous fix excluded maintenance/holiday closure prints from higher-timeframe OHLCV while preserving them in M1 for audit.

## New regression coverage

Added `tests/test_all_timeframe_matrix.py` on this branch:
- exercises M1, M5, M15, H1, H4, D1, W1 and MN1;
- exercises both BID and ASK output paths;
- spans the US spring DST transition and multiple UTC weeks;
- injects an extreme maintenance-break M1 print and verifies that it remains in M1 but does not contaminate higher-timeframe OHLCV;
- checks monotonic/unique indexes, OHLC geometry, non-negative volume, source-row conservation, expected-vs-source counts, and complete/incomplete bar accounting.

The first full-suite attempt exposed an incorrect assertion in the new test: it assumed the H4 bar label containing a closure minute must be absent, even when other valid M1 minutes in the same H4 bucket exist. That test assumption was removed; the stronger contamination check (no extreme closure price in higher-timeframe highs) remains.

### Executed test evidence

- Deepnote run `acf550b4-ae93-4a54-965e-48d63e0a2e4f`: **PASS**, new all-timeframe synthetic test, 1 test / 0 failures.
- Earlier full-suite run `c1e7a9fa-aed9-4a64-8096-b98dffcbb793`: 94 tests discovered; 92 passed, 2 failures were the incorrect new-test assertion described above. Existing test cases passed.
- Earlier corrected full-suite rerun `538a35f6-aa42-45aa-957d-21ac8475cd86`: **PASS**, compileall exit 0; 94 tests / 0 failures / 0 errors (26.003 seconds).
- Latest follow-up run `c17c46f1-bce2-422d-910b-d9358b1e2d04`: **PASS**, compileall exit 0; 95 tests / 0 failures / 0 errors (16.502 seconds), including the new full-calendar-month MN1 completeness test.
- GitHub Actions run `48666031907`: initial attempt and retry both failed before executing any steps; the latest Python 3.11 and 3.12 job records again had empty step arrays. This is a runner/startup failure, not a test assertion result. Independent Deepnote compile + full suite is the executed test evidence.

## Full-history validation still required

Once the existing Freebuff source archive is accessible to the execution environment, run the memory-bounded validation across all 283 complete months and both sides. Do not re-download healthy source data. The report must include:
1. exact inventory and manifest month/side coverage;
2. parser rejected/skipped row count and exact file/timestamp list (zero unexplained skips);
3. M5/M15/H1/H4/D1/W1/MN1 build and validation for every month, both BID and ASK;
4. OHLCV invariants, monotonicity, uniqueness, source-count conservation, expected-session counts and incomplete-bar classification;
5. UTC month/year boundary and Monday W1 stitching checks, DST, weekends, maintenance breaks, provider holidays and partial end-of-window bars;
6. output file names, byte sizes, SHA-256, source commit, runtime and exact commands;
7. a combined-output audit after monthly/chunked processing.

Do not mark all timeframes or the archive backtest-ready based on synthetic fixtures. The existing resampler currently reads the full requested side into memory; the previously reported full-scale run died under memory pressure. A memory-bounded production build/validation path remains necessary before processing all 283 months on a constrained machine.


## MN1 extension — 2026-12-11

The follow-up branch `research/add-monthly-timeframe-2026-12-11` adds `MN1` to the production resampler using UTC calendar-month bins (`MS`). Expected-session minutes now cover the full first and last calendar months, so partial edge-month bars remain explicitly incomplete. Synthetic regression now covers (a) March–April boundary labels and source-row conservation, (b) partial first/last month bars remaining incomplete, (c) a fully populated March 2025 month marked complete, and (d) both BID/ASK output paths.

- Deepnote run `3e50d91a-024e-4acd-9089-b8803ff9abeb`: **PASS**, MN1-inclusive matrix, 1 test / 0 failures.
- Deepnote run `94528ff3-4b7d-4089-b657-12a9ee4549ac`: **PASS**, 94 tests / 0 failures / 0 errors.
- Deepnote run `d3c1d644-77ed-4b6d-9059-80a7237bea21`: **PASS**, `compileall` exit 0 and 94 tests / 0 failures / 0 errors.
- Deepnote run `c17c46f1-bce2-422d-910b-d9358b1e2d04`: **PASS**, `compileall` exit 0; 95 tests / 0 failures / 0 errors (16.502 seconds), including complete and partial MN1 month cases.
- GitHub Actions run `48710531862` and its preceding attempts failed before any step started (`runner_id=0`, empty step arrays). This is an Actions runner-startup failure, not a Python test failure; the complete compile/test run above executed successfully in Deepnote.

This is code-level and synthetic validation, not a full-history build or certification. The 283-month BID/ASK output remains unrun: the flat archive is not mounted in the available execution environment, and the production resampler currently reads from `data/raw/dukascopy/`. No heavy download, re-extraction, paid compute or raw-data modification was initiated.

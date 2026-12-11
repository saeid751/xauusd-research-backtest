# XAUUSD timeframe validation status — 2026-12-11

## Scope and verdict

This is a code-level regression update, not a full-history archive certification.

**Synthetic timeframe matrix before MN1 extension: PASS. MN1 implementation is added on the follow-up branch and requires a fresh test run. Full 283-month M5/M15/H1/H4/D1/W1/MN1 validation: BLOCKED / NOT RUN.**

The connected Deepnote project does not contain the reported Freebuff flat source directory `data/output/xauusd_all/`, the 566 complete-month BID/ASK CSVs, or derived Parquet outputs. The live Kaggle dataset remains the previously audited six-file probe/metadata dataset, not the historical archive. The Freebuff filesystem is not exposed to this session. No market data was downloaded, altered, deleted, or re-extracted.

## Code inspected

Branch: `research/combined-10y-21m-backtest-2026-12-10`

The production resampler is `scripts/download_xauusd.py::resample_side`:
- M1 preserves source rows and tags `is_session_open`.
- M5/M15/H1/H4/D1/W1 aggregate only session-open M1 rows.
- Every higher-timeframe bar records `source_m1_count`, `expected_m1_count`, and `is_complete`.
- W1 is Monday-anchored (`W-MON`) and UTC-based.
- A previous fix excluded maintenance/holiday closure prints from higher-timeframe OHLCV while preserving them in M1 for audit.

## New regression coverage

Added `tests/test_all_timeframe_matrix.py` on this branch:
- exercises M1, M5, M15, H1, H4, D1, W1; MN1 coverage is added in the follow-up implementation branch;
- exercises both BID and ASK output paths;
- spans the US spring DST transition and multiple UTC weeks;
- injects an extreme maintenance-break M1 print and verifies that it remains in M1 but does not contaminate higher-timeframe OHLCV;
- checks monotonic/unique indexes, OHLC geometry, non-negative volume, source-row conservation, expected-vs-source counts, and complete/incomplete bar accounting.

The first full-suite attempt exposed an incorrect assertion in the new test: it assumed the H4 bar label containing a closure minute must be absent, even when other valid M1 minutes in the same H4 bucket exist. That test assumption was removed; the stronger contamination check (no extreme closure price in higher-timeframe highs) remains.

### Executed test evidence

- Deepnote run `acf550b4-ae93-4a54-965e-48d63e0a2e4f`: **PASS**, new all-timeframe synthetic test, 1 test / 0 failures.
- Earlier full-suite run `c1e7a9fa-aed9-4a64-8096-b98dffcbb793`: 94 tests discovered; 92 passed, 2 failures were the incorrect new-test assertion described above. Existing test cases passed.
- Corrected full-suite rerun `538a35f6-aa42-45aa-957d-21ac8475cd86`: **PASS**, compileall exit 0; 94 tests / 0 failures / 0 errors (26.003 seconds).
- GitHub Actions run `48666031907`: initial attempt and retry both failed before executing any steps; the latest Python 3.11 and 3.12 job records again had empty step arrays. This is a runner/startup failure, not a test assertion result. Independent Deepnote compile + full suite is the executed test evidence.

## Full-history validation still required

Once the existing Freebuff source archive is accessible to the execution environment, run the memory-bounded validation across all 283 complete months and both sides. Do not re-download healthy source data. The report must include:
1. exact inventory and manifest month/side coverage;
2. parser rejected/skipped row count and exact file/timestamp list (zero unexplained skips);
3. M5/M15/H1/H4/D1/W1 build and validation for every month, both BID and ASK;
4. OHLCV invariants, monotonicity, uniqueness, source-count conservation, expected-session counts and incomplete-bar classification;
5. UTC month/year boundary and Monday W1 stitching checks, DST, weekends, maintenance breaks, provider holidays and partial end-of-window bars;
6. output file names, byte sizes, SHA-256, source commit, runtime and exact commands;
7. a combined-output audit after monthly/chunked processing.

Do not mark all timeframes or the archive backtest-ready based on synthetic fixtures. The existing resampler currently reads the full requested side into memory; the previously reported full-scale run died under memory pressure. A memory-bounded production build/validation path remains necessary before processing all 283 months on a constrained machine.


## MN1 extension — 2026-12-11

The follow-up branch `research/add-monthly-timeframe-2026-12-11` adds `MN1` to the production resampler using UTC calendar-month bins (`MS`). Expected-session minutes now cover the full first and last calendar months, so partial edge-month bars remain explicitly incomplete. The synthetic regression fixture is extended across March–April 2025 and asserts the two UTC month labels, source-row conservation, and incomplete edge-month status. This code change is not a full-history build or certification; the 283-month BID/ASK output remains unrun until the existing flat archive is available in an execution environment with sufficient resources.

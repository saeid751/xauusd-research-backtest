# XAUUSD timeframe validation status — 2026-12-11

## Scope and verdict

This is a code-level regression update, not a full-history archive certification.

**Synthetic matrix and flat-builder tests: PASS. Real March 2025 BID/ASK end-to-end sample: PASS. Full 283-month M5/M15/H1/H4/D1/W1/MN1 build: BLOCKED pending access/approval for the existing archive transfer.**

The connected Deepnote project does not contain the full reported Freebuff flat source directory `data/output/xauusd_all/` or its 566 completed-month BID/ASK CSVs. The live Kaggle dataset remains the previously audited six-file probe/metadata dataset, not the historical archive. The Freebuff filesystem is not exposed to this session. A single real month (March 2025, BID and ASK only; about 4.17 MB combined) was read from the existing GitHub archive into an isolated Deepnote sample folder for an end-to-end smoke test. No Dukascopy re-download or raw-source modification occurred.

## Code inspected

Branch: `research/add-monthly-timeframe-2026-12-11`

The original resampler is `scripts/download_xauusd.py::resample_side`; it remains a full-side in-memory path. The new recommended flat-archive path is `scripts/build_xauusd_timeframes_flat.py`:
- M1 source CSVs remain untouched.
- M5/M15/H1/H4/D1/W1/MN1 aggregate only expected session-open M1 rows.
- Each derived bar records `source_m1_count`, `expected_m1_count`, and `is_complete`.
- W1 is Monday-anchored (`W-MON`) and is stitched across calendar-month boundaries.
- MN1 is UTC calendar-month anchored (`MS`).
- Out-of-session closure prints are excluded from higher-timeframe OHLCV but retained in raw M1.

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

Do not mark all timeframes or the archive backtest-ready based on synthetic fixtures. The original `resample_side` still reads a full requested side into memory, but the new flat builder avoids that limitation by processing one monthly file at a time. Its unit and real-month smoke tests pass. The 283-month run itself remains unexecuted because the full source archive is not staged in the available environment.


## MN1 extension — 2026-12-11

The follow-up branch `research/add-monthly-timeframe-2026-12-11` adds `MN1` to the production resampler using UTC calendar-month bins (`MS`). Expected-session minutes now cover the full first and last calendar months, so partial edge-month bars remain explicitly incomplete. Synthetic regression now covers (a) March–April boundary labels and source-row conservation, (b) partial first/last month bars remaining incomplete, (c) a fully populated March 2025 month marked complete, and (d) both BID/ASK output paths.

- Deepnote run `3e50d91a-024e-4acd-9089-b8803ff9abeb`: **PASS**, MN1-inclusive matrix, 1 test / 0 failures.
- Deepnote run `94528ff3-4b7d-4089-b657-12a9ee4549ac`: **PASS**, 94 tests / 0 failures / 0 errors.
- Deepnote run `d3c1d644-77ed-4b6d-9059-80a7237bea21`: **PASS**, `compileall` exit 0 and 94 tests / 0 failures / 0 errors.
- Deepnote run `c17c46f1-bce2-422d-910b-d9358b1e2d04`: **PASS**, `compileall` exit 0; 95 tests / 0 failures / 0 errors (16.502 seconds), including complete and partial MN1 month cases.
- GitHub Actions run `48710531862` and its preceding attempts failed before any step started (`runner_id=0`, empty step arrays). This is an Actions runner-startup failure, not a Python test failure; the complete compile/test run above executed successfully in Deepnote.

This is code-level and synthetic validation, not a full-history build or certification. The 283-month BID/ASK output remains unrun: the flat archive is not mounted in the available execution environment, and the production resampler currently reads from `data/raw/dukascopy/`. No heavy download, re-extraction, paid compute or raw-data modification was initiated.

## Memory-bounded flat archive builder — 2026-12-11

Added `scripts/build_xauusd_timeframes_flat.py` and `tests/test_build_xauusd_timeframes_flat.py`.

- Processes one calendar-month M1 file at a time; it does not concatenate the full M1 history in RAM.
- Writes M5/M15/H1/H4/D1/MN1 outputs and stitched W1 outputs as flat Parquet files in the chosen output directory; raw M1 CSVs remain untouched.
- W1 bins are stitched across month boundaries and assigned to the month of the Monday label. The first/last archive-edge weekly bars remain incomplete.
- Missing expected intraday bars are retained with null OHLC and `is_complete=false`, not silently dropped or filled.
- Checks minute-aligned, ordered and unique source timestamps; BID/ASK timestamp alignment per month; source-row conservation; OHLCV invariants; expected-vs-source counts; Parquet read-back; and SHA-256 for each output.
- Out-of-range partial December 2026 source files are ignored by the specified completed-month range 2003-05 through 2026-11.

### Executed validation

- Final-code Deepnote full repository suite `6057cc44-624c-4f2f-8d52-5a0bdaf3f2a0`: **PASS**, compileall exit 0; **99 tests / 0 failures / 0 errors** (22.631 seconds), including rejection of non-minute-aligned M1 timestamps. One test intentionally logs a no-data ASK case; suite exit is 0.
- Final metadata-enabled, minute-alignment-checked March 2025 sample run `7ddbe2f4-47eb-4168-9a8e-bd5d9e56b43d`: **PASS** using the final builder version; 2 source files, 16 flat Parquet outputs, no missing files/errors. Every output SHA-256 was independently recomputed and matched the manifest; every Parquet was reopened and checked for row count, monotonicity and uniqueness. Both BID and ASK MN1 bars were marked complete.
- The sample manifest records builder SHA-256 `32bf85db488fd4f6d604bbc1e5b1b5b7c73c583deead18d7490968377280f9c6`, source commit `8db1cf7fac32208983c3ca9351316189cf1a80ee`, Python 3.13.18, pandas 2.2.3, NumPy 2.4.6 and PyArrow 24.0.0.
- Source SHA-256: BID `d9c7caf94c5362af84f8964a444606d5e4c039a1af5f6099df4852f1eb74b3f5`; ASK `d13e19c1a5cb0e2d72f0bb554acba855a967f2b8f3791818f9b64821f98fc123`.
- Final sample outputs were isolated under `data/sample_month/derived_v5` in Deepnote, not added to the canonical archive or GitHub.
- Full build command and file layout are documented in `docs/TIMEFRAME_BUILD_GUIDE.md`.
- Latest GitHub Actions run `48714087167` (for branch commit `8db1cf7fac32208983c3ca9351316189cf1a80ee`) failed before any step started; both matrix jobs had no runner ID/steps or logs. The preceding run `48714070668` and earlier runs `48713389815`/`48712874010` had the same runner-startup failure. This is not evidence of a Python test failure. Deepnote's independent full-suite run is the executed test evidence.

### Remaining certification gate

The 566 completed-month M1 BID/ASK CSVs total 1,141,732,660 bytes (about 1.14 GB decimal) and are not mounted in Deepnote. The two December 2026 partial CSVs are excluded from the 283-month build. Transferring it from the existing GitHub archive to Deepnote and running the 283-month build is a heavy transfer; it has not been started because explicit approval is required. Do not fetch candles again from Dukascopy. The full archive is not yet certified as multi-timeframe/backtest-ready.

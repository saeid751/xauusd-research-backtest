# XAUUSD cross-system acceptance audit — 2026-12-11

## Executive decision

**NOT CERTIFIED / NOT YET BACKTEST-READY.** The latest Freebuff report describes a 283-month flat M1 archive, but the complete six-timeframe validation, parser-drop audit, connection of the flat archive to the repository processing pipeline, and remote GitHub/Kaggle transfer have not been independently demonstrated. The currently accessible GitHub and Kaggle archives do not contain the reported 283-month source data.

This report distinguishes Freebuff-reported local evidence from directly inspected GitHub, Kaggle and Deepnote evidence. No raw market data was downloaded, deleted, overwritten or re-extracted during this audit.

## 1. Freebuff local archive — reported, not independently inspectable here

The latest user-supplied Freebuff validation report states:

- Flat root: `data/output/xauusd_all/`, with no subfolders.
- 283 complete months: 2003-05 through 2026-11; 283 BID + 283 ASK CSVs.
- Two additional December 2026 PARTIAL CSVs; five ASK-only timestamps remain documented.
- Manifest: 283 unique months, no duplicates/missing files; monthly QC reported 283 PASS.
- Fresh SHA-256 checks reportedly matched the manifest for all 566 full-month CSVs and both partial files.
- Full M1 Loader reportedly loaded 10,364,649 BID + 10,364,649 ASK rows, from 2003-05-05 00:01 UTC through 2026-11-30 23:59 UTC.
- M5/M15/H1/H4/D1/W1 were reportedly generated, but validation was run on only **five representative files**, not all 283 months.
- A deterministic EMA 12/26 smoke test on March 2020 reportedly produced 601 trades. This is a pipeline smoke test, not a full-archive or ICT strategy test.
- The parser was reportedly changed to accept epoch milliseconds and readable timestamps and to skip unparseable rows. The exact skipped-row count and affected file/timestamp list were not supplied.

Because the Freebuff filesystem is not exposed to this ChatGPT session, the above remains reported evidence. The 283-month M1 inventory and hashes have not been independently reproduced here.

## 2. Live GitHub repository audit

Repository: `saeid751/xauusd-research-backtest`  
Working branch: `research/combined-10y-21m-backtest-2026-12-10`  
PR #20 remains a draft research change; no merge to `main` was performed.

The branch's `data/archive/xauusd/monthly/` is **not** the reported Freebuff `xauusd_all/` archive. Its README and the live transfer audit describe only four entries: README, two zero-byte test placeholders, and one 103-byte unverified `xauusd-2016-12.tar.gz`. The branch's own README says **0 of 141 required source bundles are verified in this directory**. Do not treat the Freebuff local archive report as proof that the GitHub remote archive is populated.

The branch contains source code, tests, policies and backtest reports. The flat archive audit and union runner are designed to compare 120 ten-year source bundles with 21 overlapping recovery source bundles (141 temporary source inputs), then select one canonical source per month for a 120-month unique archive. This is a source-reconciliation stage, not 141 unique canonical months. The user's one-archive rule remains: one canonical monthly bundle per calendar month; the 21-month period is a slice of the same archive.

### Existing backtest reports are incomplete

The committed EMA baseline reports are explicitly marked `INCOMPLETE_DATA_COVERAGE_NOT_CERTIFIED`:

- Ten-year / combined union: 112 of 120 months; missing 2018-02, 2019-03, 2019-07, 2019-09, 2019-11, 2024-07, 2024-10 and 2026-11. Last timestamp: 2026-10-30 20:59 UTC. Base result: 1,285 trades, expectancy -0.1525R, PF 0.787.
- Recovery 21-month slice: 20 of 21 months; last timestamp 2026-10-30 20:59 UTC. Base result: 203 trades, expectancy -0.0985R, PF 0.859.

These incomplete EMA results are not valid full-window performance conclusions and are not an ICT/price-action edge test. They must not be relabelled as complete or used to claim OOS profitability.

## 3. Live Kaggle audit

Read-only Kaggle API listing succeeded from the connected Deepnote notebook:

- Dataset: `kbpl751/xauusd-historical-archive-20261210`
- Listing run: `a0709d3c-d5a1-4b80-adcb-67fc6d133ce1`
- Six files were returned; no next page:
  - `xauusd/2025/01/STATUS.json` — 1,355 bytes
  - `xauusd/2025/01/xauusd-m1-ask-2025-01-01-2025-02-01.csv` — 977 bytes
  - `xauusd/2025/01/xauusd-m1-bid-2025-01-01-2025-02-01.csv` — 977 bytes
  - `xauusd/2026-12/manifest.json` — 682 bytes
  - `xauusd/AUDIT_CONSISTENCY.md` — 1,535 bytes
  - `xauusd/manifest.csv` — 4,135 bytes

This live listing does not show the requested flat `xauusd_all/` directory or the 283 monthly BID/ASK files. The January 2025 files are the previously identified 20-row probe files and are not accepted as research data. The listing is not a successful archive transfer.

A small read-only attempt to inspect `xauusd/manifest.csv` returned HTTP 200 and 4,135 raw bytes, but the notebook code incorrectly treated the response as a ZIP and raised `BadZipFile`. No dataset was changed. A correct follow-up must parse the returned CSV bytes directly.

## 4. Deepnote execution environment audit

Project: `XAUUSD Research & Backtest`  
Project ID: `e76277dc-32f9-47d4-9b37-8b58ba50c077`  
Notebook ID: `0c781546d1af4f098456f3ef6db2af61`

The live project inventory contains source code, tests and calendar files, but no `data/output/xauusd_all/`, no monthly raw M1 CSV archive, no `data/processed/` timeframe Parquet outputs, and no monthly archive bundles. The project's Basic machine is 2 vCPU / 5 GiB RAM. Larger machine tiers were unavailable because the free machine quota was exhausted. This environment therefore cannot perform or verify the 283-month data build from files that are not present.

The notebook's prior test run had 81 passing tests. After the code fix below, the full compile + unit-test run completed successfully with **82 tests passed, 0 failures, 0 errors** (Deepnote run `3d178040-5e20-4b3e-a02c-be3e92aa5549`, Python 3.13 environment). This is code/test evidence only; it does not mean the market archive was loaded.

## 5. Code defect found and fixed on the research branch

The repository's `scripts/download_xauusd.py` already defines M1/M5/M15/H1/H4/D1/W1. Its previous `resample_side()` aggregated all rows into M5–W1, including source rows outside the DST-aware XAUUSD tradable-session calendar. That contradicted `docs/DATA_POLICY.md`: raw closure prints must remain preserved, but must not affect research bars.

The function has now been corrected:

- M1 output preserves all original rows and tags `is_session_open`.
- M5/M15/H1/H4/D1/W1 are aggregated only from M1 rows inside the expected tradable-session calendar.
- Each timeframe report records out-of-session M1 row count and research-input M1 row count.
- A regression test inserts an extreme maintenance-break candle and proves it remains visible in M1 for audit but does not enter M5/H1.

Commits on the research branch:
- Code fix: `fe53dd430ad8cb7f9ca8e423e1a302adeaad2ef2`
- Regression test added: `0bdbdda04eea88a3d9de0e612518b6af1a980589`
- Test isolation correction: `4859da6c0d6896db457fa6652393be8129925c28`

Deepnote copied the corrected script and test file into the existing project and ran the full compile/test notebook block. Result: `PIPELINE_COMPILE: PASS`, `UNITTEST_EXIT: 0`, 82 tests passed.

### Remaining pipeline integration mismatch

The repository script currently reads monthly M1 files from `data/raw/dukascopy/{bid,ask}/` and writes derived Parquet to `data/processed/`. It does **not** read the Freebuff flat CSV root `data/output/xauusd_all/` directly, nor does it place the derived timeframe files in the requested flat `xauusd_all/` destination. The reported Freebuff parser's readable-timestamp support is also not present in this repository script: its raw-file validator currently expects numeric Unix epoch milliseconds. The two pipelines must be reconciled before the generated timeframes can be certified as reproducible from the canonical flat archive.

## 6. GitHub Actions status

The push-triggered regression workflow for commit `4859da6c0d6896db457fa6652393be8129925c28` completed with failure. It created Python 3.11 and 3.12 jobs, but both returned empty step lists; job-log retrieval returned `BlobNotFound`. This is consistent with the previously observed runner/startup failure pattern and is **not evidence that the Python tests failed**. The independent Deepnote run of the same branch code passed all 82 tests.

## 7. Mandatory gates before final acceptance

The archive must not be declared finally accepted until every item below is evidenced:

1. **M1 parser audit:** exact count and list of skipped/unparseable rows by file and timestamp. Require zero unexplained skips; preserve raw bytes and quarantine exceptions. Confirm that the parser used by the Freebuff build is the same version committed to GitHub.
2. **283-month inventory:** independently enumerate all 283 BID and 283 ASK files, verify the one-flat-root layout, exact month coverage, no duplicate/missing month, full SHA-256, file sizes, row counts, UTC bounds, timestamp monotonicity/uniqueness, OHLCV invariants, Bid/Ask alignment and session-gap classification.
3. **All derived timeframes:** build M5, M15, H1, H4, D1 and W1 for both Bid and Ask from the verified M1 source. Validate the entire 283-month range in memory-bounded chunks, then verify the combined output. Record exact output files, row counts, hashes, source M1 counts, expected session-minute counts and complete/incomplete bars. No forward-fill or synthetic candles.
4. **Boundary and calendar tests:** verify month/year transitions, UTC day boundaries, Monday-anchored W1 boundaries, DST changes, weekends, maintenance breaks, official/provider holidays and partial end-of-range bars. Re-audit the previously observed W1 long-gap anomalies (7,735 days and 336 days) rather than assuming they are fixed.
5. **December 2026:** keep it PARTIAL and outside the complete-month manifest until Bid/Ask are properly reconciled; do not turn the five ASK-only timestamps into paired candles.
6. **Flat-root integration:** make the committed loader/resampler consume the exact `xauusd_all/` layout and put all required archive/manifest/QC/timeframe files directly in that root, with no nested directories. Preserve immutable M1 source files.
7. **Remote storage:** transfer the verified canonical data to the existing GitHub storage path and the existing private Kaggle dataset using free resources only. Verify remote file inventory, sizes and full SHA-256 against local manifests. Do not treat API listing success or matching filenames alone as proof of byte integrity.
8. **Remote execution:** run the actual loader and a deterministic smoke backtest against the remote Kaggle dataset; compare its inputs and outputs with the local staging result.
9. **Strategy research:** only after data gates pass, run the pre-registered ICT/price-action and baseline experiments with correct Bid/Ask execution, session/news controls, cost stress, Dev/Validation/Lockbox isolation, and the project's pre-registered statistical acceptance criteria. The single-month EMA smoke test and incomplete 112/120 or 20/21 reports do not satisfy this gate.
10. **Reproducibility:** record branch/commit SHA, source and output hashes, Python/Node versions, exact commands, parameters, random seeds where applicable, test output, CI status, failures and limitations.

## Current acceptance status

- Freebuff 283-month M1 archive: **REPORTED PASS; not independently reproduced in this session**.
- Full M1 parser skip audit: **OPEN**.
- Full-range M5/M15/H1/H4/D1/W1 validation: **OPEN; only five representative source files were tested in the supplied report**.
- Session-filter defect in repository resampler: **FIXED and regression-tested (82 tests pass in Deepnote)**.
- Freebuff flat-root ↔ committed pipeline integration: **OPEN**.
- GitHub data archive: **NOT PRESENT in the inspected archive directory (0/141 verified source bundles)**.
- Kaggle archive: **NOT PRESENT; six metadata/probe files only**.
- Full ten-year and 21-month strategy backtests: **NOT CERTIFIED; existing reports are incomplete**.
- Final project acceptance: **WITHHELD until every mandatory gate above passes**.

No data was deleted, overwritten or re-downloaded. No payment, billing change, paid machine, main-branch change or PR merge was performed.

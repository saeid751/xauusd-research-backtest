# Kaggle archive pipeline implementation — 2026-12-10

## Implemented on the research branch

Repository: `saeid751/xauusd-research-backtest`  
Branch: `research/combined-10y-21m-backtest-2026-12-10`

- Added `scripts/kaggle_archive_pipeline.py`.
  - GitHub file: https://github.com/saeid751/xauusd-research-backtest/blob/research/combined-10y-21m-backtest-2026-12-10/scripts/kaggle_archive_pipeline.py
  - GitHub commit: `77630b1bbebf0fe55a80299b5d15f9a80964a1ff`
  - Verified file blob SHA after date correction: `c995b06f984b060b2d3c6c33a4b063478e68be29`\n  - Follow-up correction commit: `78515b2fca39d14b84359ae0f6fb6a6d2cc4268a`
- Added `docs/KAGGLE_ARCHIVE_PIPELINE.md`.
  - GitHub file: https://github.com/saeid751/xauusd-research-backtest/blob/research/combined-10y-21m-backtest-2026-12-10/docs/KAGGLE_ARCHIVE_PIPELINE.md
  - GitHub commit: `10076db2bb8f6540939d51802537ca71ee1355ba`
  - Verified file blob SHA: `9043e42783c64b2551ae1df7c37d621ceaad1d24`
- Both files were also written to the existing Deepnote project `XAUUSD Research & Backtest`; pipeline script size is 9,975 bytes.

## Pipeline behavior

1. Requires strict PASS for exactly 120 ten-year + 21 recovery source bundles and overlap equivalence.
2. Runs the existing 10-year, 21-month and combined-union baseline backtests.
3. Publishes a new version of the existing private Kaggle dataset `kbpl751/xauusd-historical-archive-20261210`.
4. Verifies uploaded file names and byte counts through the Kaggle API.
5. Only after that succeeds, downloads/reuses earlier M1 history from 2003-05-05 through 2016-11-30, packages the monthly bundles with `.history.tgz` suffix into the same flat directory, then publishes and verifies a second Kaggle version.
6. Never merges to `main`, changes dataset visibility, or deletes source data.

## Validation and current blockers

- Python compilation of the new script: PASS in Deepnote.
- Existing project test suite: 81 tests passed in the last full run before this script was added. A post-addition full rerun was not completed because Deepnote returned a tool rate-limit error; do not treat that as a fresh 81-test pass.
- Current Deepnote runtime preflight: Kaggle credentials SET; Kaggle CLI NOT INSTALLED; Node/npm/npx NOT AVAILABLE.
- Deepnote project file inventory contains the source code and tests but no monthly `.tar.gz` bundles, no historical M1 CSV archive and no `data/archive/xauusd/monthly` directory.
- Last live Kaggle API listing: HTTP 200, six files only; January 2025 Bid/Ask CSVs are 977-byte invalid 20-row probes. No valid 141-bundle archive is present and no new Kaggle version was created.
- Consequently, no actual backtest, Kaggle archive upload, or older-history extraction was run. The orchestration script correctly gates these actions behind the missing archive and runtime prerequisites. No installation or paid action was attempted.

## Required continuation

The original 10-year + 21-month source bundles must be made accessible to an execution environment with Node/npm and Kaggle CLI. The current ChatGPT tool connection has no Freebuff workspace connector, and the connected Deepnote project does not contain those bundles. This report does not ask for a re-upload and does not claim the files do not exist in Freebuff; it records only that they are not accessible in the connected runtime checked here.

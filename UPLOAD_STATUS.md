# XAUUSD Upload Status — 2026-12-10

> **Evidence provenance:** This update records the latest execution summary pasted from the existing Freebuff workspace by the user on 2026-12-10. The connected GitHub tools can verify this documentation commit and repository metadata, but they do not expose the Freebuff filesystem. Therefore, the local bundle counts, hashes, QC outcomes, and backtest reproduction below are recorded as **Freebuff-reported results**, not independently re-hashed in this session.

## Executive status

- **Local archive reported:** 132 monthly `.tar.gz` bundles in the flat directory `data/archive/xauusd/monthly/`.
- **Source CSV inventory reported:** 120 Bid + 120 Ask CSV files, covering 2016-12 through 2026-11; latest timestamp reported: 2026-11-30 23:59:00 UTC.
- **Manifest integrity reported:** all 132 bundles match their respective manifests (SHA-256, byte size, and row count; zero mismatches).
- **Research readiness:** **NOT READY for a certified complete 10-year backtest**. Eight months remain unavailable or QC-failed, and the 21-month recovery slice contains one QC-failed month.
- **Kaggle upload:** NOT DONE. Kaggle CLI is installed in Freebuff, but credentials are absent; metadata exists for the intended dataset `saeid751/xauusd-10year-archive`.
- **GitHub Release upload:** NOT DONE. The draft Release has zero assets; Freebuff reports no `gh` CLI and no `GITHUB_TOKEN`.
- **Backtest reproduction:** a stored-data 21-month run reportedly reproduced the earlier result exactly: 203 trades, -20.0R, win rate 0.3005, PF 0.8592.
- **No evidence in this update that any bundle has been uploaded to Kaggle or attached to the GitHub Release.**

## Local archive inventory (Freebuff-reported)

Directory: `data/archive/xauusd/monthly/` (flat; no subdirectories)

| Source set | Bundles reported |
|---|---:|
| ten_year | 112 |
| recovery_21m | 20 |
| Total physical bundles | 132 |

Three manifests are reported:
- `manifest_ten_year.json` — 112 entries
- `manifest_recovery_21m.json` — 20 entries
- `shared_months_comparison.json`

The 20 overlapping months (2025-03 through 2026-10) reportedly have different archive SHA-256 values but identical internal Bid/Ask CSV contents. The report says all 132 bundles match their own manifests on SHA-256, byte size, and row count.

**Canonical archive rule remains unchanged:** the research archive must contain exactly one canonical bundle per month for 2016-12 through 2026-11 (120 months). The 21-month period 2025-03 through 2026-11 is a backtest slice of that same archive, not 21 additional canonical months. The two candidate sources must agree Bid/Ask timestamp-by-timestamp and OHLCV-by-OHLCV before one is selected. Keep alternates as provenance/quarantine, outside canonical backtest input. The supplied summary reports content equality for the 20 shared months, but this update does not independently verify those comparisons or establish that a 120-file canonical bundle set has been assembled.

## Coverage and QC

The latest Freebuff summary reports 120 Bid and 120 Ask source CSVs covering 2016-12 through 2026-11, but also reports eight months that cannot currently be accepted into the complete archive:

| Month | Reported condition |
|---|---|
| 2018-02 | Missing |
| 2019-03 | Missing |
| 2019-07 | Missing |
| 2019-09 | Missing |
| 2019-11 | Missing |
| 2024-07 | QC FAIL |
| 2024-10 | Missing |
| 2026-11 | QC FAIL |

These statements are not necessarily contradictory: a CSV may exist in a source inventory while its month bundle is absent, incomplete, or fails QC. However, the supplied summary does not give the per-month mapping between the 240 CSV files, the 132 bundles, and the eight rejected months. That mapping must be retained in the detailed inventory before any month is marked PASS.

- 10-year coverage accepted by the reported prior backtest: 112/120 months.
- 21-month slice 2025-03..2026-11: 20/21 months; 2026-11 QC FAIL.
- Therefore, neither the 120-month archive nor the 21-month slice is fully QC-certified.

## Backtest results (stored data)

| Run | Coverage | Trades | Net result | Win rate | PF | Certification |
|---|---:|---:|---:|---:|---:|---|
| 21-month reproduction | 20/21 months | 203 | -20.0R | 0.3005 | 0.8592 | Incomplete coverage; not a certified full-slice result |
| 10-year prior run | 112/120 months | 1,285 | -196.0R | Not supplied | Not supplied | Incomplete coverage; not a full 10-year result |

The reported 21-month reproduction matches the earlier reported result (203 trades; expectancy approximately -0.0985R/trade; PF approximately 0.859). These are negative partial results and do not establish a positive trading edge. The 10-year run must not be described as a complete 10-year backtest.

Files reported by Freebuff:
- `reports/backtests/archive_bundle_inventory.json`
- `reports/backtests/xauusd_archive_21m_from_stored_data.json`
- `reports/backtests/xauusd_archive_21m_from_stored_data.trades.csv`

The full-range loader was reportedly attempted but timed out; only a single-month loader test was reported as successful. No complete 120-month deterministic backtest was demonstrated.

## Upload destinations

### Kaggle

- Metadata file: `data/kaggle_dataset/dataset-metadata.json`
- Intended dataset ID: `saeid751/xauusd-10year-archive`
- Kaggle CLI: reportedly installed in Freebuff, with `six` installed.
- Authentication: blocked; neither `KAGGLE_USERNAME` / `KAGGLE_KEY` nor `$HOME/.kaggle/kaggle.json` was found by the supplied summary.
- Dataset creation/upload/version publication: **not completed**.

Do not paste API keys into chat or commit them. Authenticate inside the existing Freebuff workspace using its supported secret/credential mechanism, then verify the destination dataset identity and privacy before upload.

### GitHub

- Draft Release tag: `xauusd-archive-10year-2026-12-10`
- Release ID: `476967957`
- Assets: **0**
- Freebuff reports `gh` CLI absent and `GITHUB_TOKEN` absent in its shell.
- Release asset upload: **not completed**.

The connected GitHub app has repository access, but that does not imply the Freebuff shell has GitHub credentials. Do not expose tokens in chat or commit them. Do not change the spending limit or enable paid Actions.

## Required next steps

1. Preserve the existing local archive and all source files; do not re-download months already verified.
2. Produce a month-by-month reconciliation table linking each source CSV pair, each bundle, manifest entry, SHA-256, byte size, row count, Bid/Ask alignment, QC outcome, and canonical/quarantine decision.
3. Resolve the eight listed months; re-run strict monthly QC and regenerate only missing or failed bundles. Keep raw originals immutable.
4. Build and verify exactly one canonical monthly bundle for each of the 120 full months. Keep the 21-month period as a slice, not duplicate canonical data.
5. Add December 2026 as a separate partial-month bundle only through the latest fully closed UTC M1 candle, once the full-month archive is reconciled.
6. Authenticate Kaggle securely in the existing Freebuff environment; upload all verified data into one flat directory named `xauusd_all/` in a private dataset. Verify remote file inventory, byte sizes, and SHA-256 against local files.
7. For GitHub, use the connected GitHub app or an approved credential path to attach verified assets to the existing draft Release; do not assume Freebuff's shell shares the app's OAuth session. Verify every uploaded asset remotely.
8. Run the actual Kaggle loader and a deterministic smoke backtest against the uploaded files. Mark `BACKTEST_READY` only after remote hash verification, month QC, loader tests, and smoke test all pass.
9. Keep work on the existing research branch / draft PR. Do not merge to `main`, delete data, overwrite raw originals, incur costs, or change billing settings.

## Current decision

**Status: LOCAL ARCHIVE REPORTED / REMOTE UPLOAD BLOCKED / FULL-RANGE BACKTEST NOT CERTIFIED.**

The next blocker is credential setup inside Freebuff for Kaggle and a usable GitHub upload route. The eight-month coverage/QC defects are a separate data-quality blocker and must be resolved even after authentication succeeds.

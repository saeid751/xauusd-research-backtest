# XAUUSD GitHub + Kaggle live transfer audit — 2026-12-10

## Executive result

**The requested 141-bundle archive is not yet stored in either destination.** This audit used live GitHub API results, the connected Kaggle API, the current research branch tree, the committed backtest reports, and one existing Actions artifact. No new market-data extraction or bulk download was started.

## GitHub repository and branch

- Repository: `saeid751/xauusd-research-backtest` (private).
- Working branch: `research/combined-10y-21m-backtest-2026-12-10`.
- PR #20 is still open and Draft; it targets the PR #18 research branch, not `main`.
- `main` remains at `e7001eb75fdbaa528ab8be14cdc34e6c14c269f5`; no merge or main-branch modification was made.

### Flat archive folder

The live tree contains exactly four entries:
- `README.md`
- `test-direct.txt` — 0 bytes
- `test-upload.txt` — 0 bytes
- `xauusd-2016-12.tar.gz` — 103 bytes, not verified and not accepted as a source bundle

**Verified research bundles in the folder: 0 / 141.** The README was corrected in commit `fb1d45fe0c9d89c2fae4765425c7589e299702b8` so it no longer claims the directory contains only the README.

### GitHub Releases

Live Release inventory:
- 113 Release records in the repository.
- 88 raw-data-tag records matching `xauusd-data-*`.
- 74 unique calendar months represented by those raw/quarantine tags.
- 62 months have at least one non-quarantine raw Release asset.
- 12 months have quarantine-only assets.
- 46 of the 120 target months have no raw Release asset.

These are Release metadata counts, not a blanket QC certification of all payloads. The nine months 2025-03 through 2025-11 have no raw monthly Release assets.

The Release `xauusd-archive-10year-2026-12-10` contains only:
- `test-direct.txt` — 68 bytes
- `test-upload.txt` — 68 bytes
Both have the same SHA-256 digest; neither is market data.

The Release `xauusd-recovery-21m-2025-03_2026-11-v1` has zero assets.

### GitHub Actions

- Ten-year run #23: `48335021371`, 121 jobs total (one plan + 120 monthly jobs). Plan succeeded; 50 monthly jobs succeeded and 70 failed. Of the 70 failures, 12 failed at strict monthly QC and 58 failed before any step was recorded. This run did not complete the 120-month extraction.
- Latest regression run #623: `48607736578`, failed before useful execution. The account error supplied by the user states that recent payments failed or the spending limit must be increased. No billing or spending-limit change was made.
- GitHub Actions cannot currently be used to complete recovery/extraction under the free account state.

## Kaggle live audit

Dataset: `kbpl751/xauusd-historical-archive-20261210` (private).

Read-only Kaggle API result:
- HTTP 200
- exactly 6 files
- no next page

Files:
- `xauusd/2025/01/STATUS.json` — 1,355 bytes
- `xauusd/2025/01/xauusd-m1-ask-2025-01-01-2025-02-01.csv` — 977 bytes
- `xauusd/2025/01/xauusd-m1-bid-2025-01-01-2025-02-01.csv` — 977 bytes
- `xauusd/2026-12/manifest.json` — 682 bytes
- `xauusd/AUDIT_CONSISTENCY.md` — 1,535 bytes
- `xauusd/manifest.csv` — 4,135 bytes

The January 2025 Bid/Ask CSVs are invalid 20-row probes (byte-identical) and must not enter research. No monthly archive bundle is present in this Kaggle dataset. No dataset version was created or modified.

## Existing research and backtest evidence

The current branch contains partial-run reports, but their own coverage gates correctly reject them as complete:

| Report | Observed coverage | Status | Partial metrics (not full-range evidence) |
|---|---:|---|---|
| Ten-year, 2016-12..2026-11 | 112 / 120 months | `INCOMPLETE_DATA_COVERAGE_NOT_CERTIFIED` | 1,285 trades; expectancy -0.1525R; PF 0.787 |
| Recovery, 2025-03..2026-11 | 20 / 21 months | `INCOMPLETE_DATA_COVERAGE_NOT_CERTIFIED` | 203 trades; expectancy -0.0985R; PF 0.859 |
| Combined union, 2016-12..2026-11 | 112 / 120 months | `INCOMPLETE_DATA_COVERAGE_NOT_CERTIFIED` | 1,285 trades; expectancy -0.1525R; PF 0.787 |
| One-year baseline, 2025-12..2026-11 | 12-month report marked completed | `COMPLETED` | 110 trades; expectancy -0.2091R; PF 0.716 |

The ten-year report lists six missing months (`2018-02, 2019-03, 2019-07, 2019-09, 2019-11, 2024-10`) and two QC-failed months (`2024-07, 2026-11`). The recovery report lists `2026-11` as missing/QC-failed. None of these partial metrics qualifies as a full-range strategy result or demonstrates positive edge.

A 2025-12 Actions artifact (`xauusd-yearly-month-2025-12`, run `48271096026`, 1,916,491 bytes) was downloaded and inspected as a sample. It contains separate raw and session-research tarballs plus a month report with `PASS`, 30,103 expected session minutes, zero missing session minutes, and 100% session coverage. This verifies that one month artifact, not the 141-bundle archive.

## Execution workspace and tests

- Connected Deepnote project: `XAUUSD Research & Backtest`; project inventory contains scripts/reports but no monthly `.tar.gz` archive or full monthly candle CSV set.
- Kaggle read-only API authentication works from the existing notebook; the Kaggle CLI is not installed there.
- The current Deepnote unit-test run reported 81 passed; compile checks passed. These are code/unit tests, not proof of 141 real source bundles or full-range backtest readiness.
- The Freebuff filesystem is not exposed through the tools connected to this session. No Freebuff-local file listing, byte sizes, or SHA-256 inventory was returned here.

## Required next action and safety boundary

GitHub issue comment [#7574590850](https://github.com/saeid751/xauusd-research-backtest/issues/1#issuecomment-7574590850) already instructs Freebuff to run the read-only local source inventory for the nine months 2025-03..2025-11, and explicitly says to stop before a new historical download if no source is found. That inventory result is not present in the repository evidence reviewed here.

Therefore:
1. The existing Freebuff workspace must be inventoried first, without re-downloading already-staged data.
2. If source bundles are found, record each exact path, byte size, SHA-256, Bid/Ask validation, and QC result before transferring the existing files to the flat GitHub folder and private Kaggle dataset.
3. If no source is found, do not start the nine-month Dukascopy download until the user explicitly approves that specific extraction.
4. Do not publish a partial Kaggle version, do not merge PRs, do not change `main`, and do not increase GitHub spending limits.

## Actions performed in this audit

- Read the global assistant work protocol from branch `docs/assistant-global-work-protocol`.
- Inspected current GitHub branches, PR #20, Releases, 120-month workflow jobs, artifacts, and archive tree.
- Queried the private Kaggle dataset read-only.
- Downloaded and inspected one existing 2025-12 Actions artifact (1.9 MB) only.
- Updated the flat-folder README to report the actual placeholder inventory.
- No bulk download, new extraction, install, payment, Kaggle version, Release publication, deletion, or merge was performed.

## Follow-up handoff and post-audit CI (2026-12-10 17:55 UTC)

- A follow-up task was posted to GitHub issue #1 as comment [7595328278](https://github.com/saeid751/xauusd-research-backtest/issues/1#issuecomment-7595328278). It asks Freebuff to inventory the existing 112 + 20 source bundles read-only, verify actual archive contents, and transfer only verified existing bytes to the flat GitHub folder and private Kaggle dataset. It explicitly prohibits new downloads, payment, main-branch changes, merges, and deletion.
- The Freebuff inbox monitor run `48610094352` failed before runner allocation (`runner_id=0`, zero steps).
- Regression runs `48610039153` and `48609982334` also failed before runner allocation (`runner_id=0`, zero steps). These are runner-start failures, not evidence of Python test failures. The user-provided account error identifies the current GitHub Actions billing/spending restriction.
- Current research branch head after the documentation commits: `a892308ef9142eec512ff16af580f48375de5b36`. PR #20 remains open/Draft; `main` remains `e7001eb75fdbaa528ab8be14cdc34e6c14c269f5`.
- Freebuff's local workspace still has not returned a file inventory in the available connected tools. The issue comment is a handoff request, not proof that Freebuff executed it.


## Freebuff handoff state rechecked (2026-12-10)

- A prior user-reported local path to inspect is `data/recovery/xauusd_21m/bundles/`, described as containing 21 monthly `.tar.gz` bundles. This is retained as a **user-reported lead**, not an independently verified file inventory: no filenames, byte sizes, per-file SHA-256 values, or bundle QC output for those 21 files are available in the connected evidence.
- The PR #19 audit report independently says 12 months (2025-12..2026-11) are available from GitHub Actions artifacts and the earlier nine months (2025-03..2025-11) have no verified GitHub-hosted raw source. It explicitly requires the Freebuff local inventory before deciding whether those nine months already exist locally.
- Main's inbox state still reports `last_comment_id=7555961966` and `last_checked_utc=2026-12-09T15:22:01Z`. The follow-up task comment `7595328278` is therefore **not imported** into `reports/FREEBUFF_INBOX.md`.
- The issue-comment-triggered inbox monitor run `48610094352` failed with one job, `runner_id=0`, and zero steps. Thus posting the task did not cause Freebuff to execute it in this session.
- The available GitHub/Deepnote connectors do not expose the Freebuff filesystem or a Freebuff execution action. The prior 21-bundle path cannot be read or hashed from this session. No claim is made that the source files are absent from Freebuff.


## New explicit user authorization and Freebuff execution handoff (2026-12-10 18:18 UTC)

- The user explicitly authorized resuming the remaining XAUUSD extraction through the latest available fully closed UTC M1 candle, after first preserving and transferring all existing verified extracted data to the existing private Kaggle dataset.
- This supersedes the earlier stop-before-new-download restriction for the scoped XAUUSD historical extraction. It does **not** authorize payment, spending-limit increases, paid storage, deletion, overwriting originals, changes to `main`, or PR merges.
- New execution instructions were posted to GitHub Issue #1, comment [7595980820](https://github.com/saeid751/xauusd-research-backtest/issues/1#issuecomment-7595980820). They require: inventory and QC of all existing local source data; stage and upload all verified data into one flat Kaggle directory `xauusd_all/`; resume only missing/QC-failed periods through the latest fully closed UTC M1 candle; verify remote hashes; and run the actual Kaggle data loader plus a deterministic backtest smoke test before marking `BACKTEST_READY`.
- The comment was verified in the issue timeline. It is a handoff instruction, **not evidence that Freebuff has started or completed execution**. The available connected tools still expose no Freebuff execution/filesystem connector. Prior verified Freebuff behavior says an Issue comment does not automatically start a new Freebuff turn; the existing workspace must be opened and prompted manually.
- No extraction, Kaggle upload/version publication, installation, payment, deletion, or merge was performed by this session.


### Canonical archive architecture clarification (2026-12-10)

- Before finalizing the Freebuff handoff, the prior user decision in PR #20 comment [7575406386](https://github.com/saeid751/xauusd-research-backtest/pull/20#issuecomment-7575406386) was rechecked. It supersedes the older 141-source-slot draft: maintain **one canonical archive**, exactly one bundle per month for 2016-12..2026-11 (120 full months). The 21-month period 2025-03..2026-11 is a backtest slice of the same archive, not 21 additional duplicate canonical bundles.
- The 10-year and recovery candidate sources must be compared for every overlap month, Bid and Ask, timestamp-by-timestamp and OHLCV-by-OHLCV. Select one canonical bundle only after exact agreement; any alternate with a mismatch remains quarantined as provenance and is excluded from canonical backtest input. Never silently choose or double-count conflicting data.
- To satisfy the new latest-candle request, continue after the 120 full months with a separate partial-month bundle for 2026-12-01 through the latest fully closed UTC M1 candle at execution time.
- The Freebuff task comment [7595980820](https://github.com/saeid751/xauusd-research-backtest/issues/1#issuecomment-7595980820) was edited to encode this architecture; its previous conflicting instruction to keep duplicate overlap bundles in the canonical folder was removed.

# XAUUSD PR #23 — Deepnote/Kaggle validation checkpoint (2026-12-13)

## Scope and safety
- Repository: `saeid751/xauusd-research-backtest`
- PR: #23, branch `fix/xauusd-candle-gap-root-cause-2026-12-12`
- Base: `research/xauusd-backtest-ready-audit-2026-12-11`
- Validated branch head after this checkpoint's code correction: `04abb0fdfb00aaf992b2e2ec39c240f9abafe3bf`.
- PR remains open/draft and unmerged. No changes were made to `main`.
- No raw archive was re-downloaded, uploaded, overwritten, or deleted.

## Kaggle credential and private dataset access
Deepnote project: `9488a907-6355-4259-a061-964e9d708e5f`  
Notebook: `c96718bb220846daa4f3c975ef929ec0`

- Environment variable `KAGGLE_API_TOKEN` was present in the Python runtime; its value was never printed or logged.
- Token format check: `KGAT_` prefix present.
- Read-only authentication and private dataset listing: PASS.
- Dataset: `kbpl751/xauusd-historical-archive-20261210`.
- Remote listing: 698 files including `TRANSFER_MANIFEST.json`.
- Transfer manifest declares 697 archive files and 1,254,594,690 source bytes.
- Compared manifest entries to the live remote listing: 697/697 expected files present; zero missing files, zero size mismatches, zero unexpected extra files. Inventory status: PASS.
- This is a filename/size inventory check, not a fresh SHA-256 verification of all remote payloads.

## Code regression tests
Runtime: Python 3.12.16, pandas 2.2.3, NumPy 1.26.4, requests 2.34.2, PyArrow 24.0.0.

- 17 source modules compiled successfully.
- First `tests` run: 125 tests, one failure in `test_load_side_reports_zero_volume_nonflat_candles`.
- Root cause: `load_side()` collected per-file warning records but replaced them in the final statistics with an aggregate-only object, dropping the source filename.
- Correction: preserve the existing per-file `volume_warnings` list in `volume_semantics_warnings`.
- Targeted regression after correction: PASS (1/1).
- Full tracked `tests` suite after correction: PASS (125/125).
- The corrected `scripts/validate_existing_data.py` in the Deepnote project was confirmed byte-for-byte identical to the GitHub branch file at blob `93c35bcccf61aec53e549e51801afdad7bce5e30`.
- The correction was committed to the PR branch as `04abb0fdfb00aaf992b2e2ec39c240f9abafe3bf`; it was not merged.

## Auxiliary Deepnote QA folder — excluded from PR test result
The extra `qa/tests` folder in the isolated Deepnote project is not part of PR #23's changed-file list. Its 41-test run produced 34 passes, 4 failures, and 3 import errors:
- Three import errors arise from an incomplete/misaligned Deepnote copy: `scripts/backtest_xauusd_ema_baseline.py` exists on the PR branch but was omitted from the Deepnote project; `scripts.event_blackout` and `scripts.build_us_high_impact_event_calendar` are not present at those root paths (their QA copies are under `qa/scripts`).
- Four Good Friday/session-calendar expectations conflict with the current PR policy in `market_sessions.py`, which explicitly does not assume Good Friday is closed without a dated provider entry.
- These auxiliary failures are not counted as failures of the tracked PR `tests` suite and were not “fixed” by weakening the documented calendar policy.

## GitHub Actions
For commit `04abb0f...`, the Python 3.11 and 3.12 jobs both show failure within approximately 1–2 seconds. GitHub returned empty job-step lists; downloading each job log returned `404 BlobNotFound`. Therefore the CI failures cannot be attributed to test assertions or confirmed as a code failure. No CI pass is claimed.

## Still not certified
- The Deepnote project contains the manifest and source files but does not contain the 566 raw M1 BID/ASK CSV archive files.
- A full raw-history audit, exact BID/ASK timestamp reconciliation, and updated calendar-gap classification have **not** been run in this checkpoint.
- No archive download was attempted because the required method is to run the audit against the existing Kaggle dataset mount, not copy the 1.25 GB archive into Deepnote.
- Python 3.11 remains unverified locally; GitHub Actions logs are unavailable.
- MTF rebuild/reconciliation remains pending.
- No backtest data certification or permission to start ICT/backtest research is implied by these results.

## Next required step
Run the read-only raw-history/calendar audit inside a Kaggle Notebook with the existing private dataset attached, then reconcile every research-window post-launch gap and verify the resulting reports. Until that is complete, PR #23 remains NOT APPROVED for backtesting.


## Execution checkpoint addendum (2026-12-13, UTC)

### Exact source revision staged for Kaggle
- The source revision used for the fresh Kaggle audit is PR code head `b7979399dd2d75d886fb7454faba4f23ea43323f`.
- Seven required Python/calendar source files were compared byte-for-byte between the isolated Deepnote project and the PR branch before packaging.
- Their Git blob SHA-1 values were embedded in the Kaggle notebook bootstrap so the mounted execution can reject any source mismatch before reading the archive.
- No raw archive files were copied out of Kaggle or modified.

### Kaggle execution
- Existing private kernel: [XAUUSD Raw M1 Expected-Open Gap Audit 2003-2026](https://www.kaggle.com/code/kbpl751/xauusd-raw-m1-expected-open-gap-audit-2003-2026).
- Existing private Dataset source: `kbpl751/xauusd-historical-archive-20261210`.
- Existing kernel version 12 was inspected read-only and was stale relative to PR head `b7979399...`.
- Version 13 was accepted by Kaggle but failed at the bootstrap Git-blob check because the NUL-byte escape in the generated source was over-escaped. This was an orchestration-script defect, not an archive/data failure.
- The escape was corrected and Kaggle accepted version 14 (HTTP 200; no invalid Dataset sources). The request explicitly set `isPrivate=true`, `enableGpu=false`, and `enableInternet=false`, and attached the existing Dataset.
- Last confirmed status check for version 14: `RUNNING` at 2026-12-12 23:56:42 UTC. At that check, Kaggle had not yet published logs or output files. Therefore **no raw-audit or MTF result is claimed in this checkpoint**.
- Subsequent status polling through the Deepnote connector returned a rate-limit error. No further Deepnote run was started after that error. The Kaggle job was last observed running; its final state remains unverified until polling can resume.

### GitHub Actions runner allocation
- Workflow run: `49041463110`, current source head `b7979399...`.
- The first attempt failed in approximately two seconds. Both matrix jobs had `runner_id=0`, empty `runner_name`, and `steps=[]`; log retrieval returned `404 BlobNotFound`.
- One retry of the failed jobs was performed. Attempt 2 failed with the same pre-runner pattern: job IDs `150852766707` and `150852767007`, both with `runner_id=0`, empty runner names, and no steps.
- Workflow source uses the standard `ubuntu-latest` hosted runner. These observations do not establish a Python test failure; no test step ran.
- GitHub's official billing documentation states that private-repository hosted-runner usage draws from the account's included compute usage and that usage is blocked after the included amount is exhausted if there is no valid payment method. Account usage and billing restrictions are not exposed through the connected GitHub tools, so this is a possible cause, not a confirmed diagnosis:
  - https://docs.github.com/en/actions/concepts/billing-and-usage
  - https://docs.github.com/en/billing/concepts/product-billing/github-actions
- The public GitHub Status history did not show an Actions incident matching the 2026-12-12 23:40-23:55 UTC run window. This does not rule out an account- or repository-specific restriction.

### Current gate
- Kaggle version 14: running at last verified check; final audit output not yet available.
- Full raw M1 audit: pending.
- Dated calendar evidence audit: pending.
- New isolated MTF rebuild and Parquet hash verification: conditional on the raw/calendar research-window gates passing; not yet confirmed.
- Backtest data certification: **NOT APPROVED**.
- PR #23 remains open and draft. No merge to `main` was performed.


## GitHub-side auxiliary QA corrections (2026-12-13)

While Kaggle/Deepnote execution was unavailable, the repository itself was reviewed and the auxiliary QA test suite was corrected on the PR branch:

- `qa/tests/test_event_blackout.py` now adds the repository's `qa/scripts` directory to `sys.path` and imports the actual QA module `event_blackout.py`. The previous import incorrectly targeted `scripts.event_blackout`, which is not the module's repository path.
- `qa/tests/test_us_high_impact_event_calendar.py` now resolves `qa/scripts/build_us_high_impact_event_calendar.py` explicitly rather than importing a nonexistent root `scripts` module.
- `qa/tests/test_market_sessions.py` no longer expects a generic Good Friday closure. It now tests that the model leaves regular-hours minutes open unless dated provider evidence supports a closure.
- The same test suite no longer applies the live-product US-holiday fallback to 2010 dates, which predate the documented 2011 live-product launch; such a gap must remain unclassified by this model.
- The updated three files were read back from GitHub and their new blob SHAs verified:
  - `qa/tests/test_event_blackout.py`: `4b13591855b1c91fac494762dfcae6856366dede`
  - `qa/tests/test_us_high_impact_event_calendar.py`: `4d176673e5925e3f9b42639dc89eb0332496c351`
  - `qa/tests/test_market_sessions.py`: `a1e288276d097826659127d6ec8e320d79af3c9e`
- These QA corrections have **not yet been executed**. GitHub Actions automatically created runs for the commits, but the latest run `49043684368` again failed before runner allocation: both Python matrix jobs had `runner_id=0`, blank runner names, and empty step arrays. Therefore no new test result is claimed.
- The primary PR suite's previously verified result remains 125/125 on Python 3.12.16 at code head `b7979399...`; the auxiliary QA suite requires a fresh run after these changes.

The PR remains draft and unmerged. `main` was not changed. The GitHub-side corrections do not certify the raw archive or authorize backtesting.


### Kaggle v14 source alignment re-check
After the GitHub-side QA test changes, all seven source/calendar inputs packaged into Kaggle v14 were fetched again from the current PR branch. Every Git blob SHA-1 still matches the exact expected value embedded in the v14 bootstrap:
- `market_sessions.py`: `4ed3ea89272b769f873301513bb63c73dc099f7e`
- `scripts/build_xauusd_timeframes_flat.py`: `b1c2e29568b8a7dd739aee53beabe77f9ab5de77`
- `scripts/audit_xauusd_raw_m1_gaps.py`: `ac7b73f7d8f057a589d9048bef9ccb7d57248995`
- `scripts/audit_xauusd_m1_calendar_evidence.py`: `1fbb377d96ef7614da73d55e6c53cba3ced9b80f`
- `data/calendar/dukascopy_xauusd_breaks_2016-12_2026-11.json`: `e1fcf57b896a996ecb0fb03fec60a4df56c1f319`
- `data/calendar/dukascopy_xauusd_breaks_2017_manual.json`: `d590ac4c1047e5421d7ea02d368910a5b015510f`
- `data/calendar/xauusd_documented_overrides.json`: `2b87f50e4531dce9364a815483fb09466831ad04`

All 7/7 match. The intervening GitHub commits changed auxiliary QA tests and reports, not the seven audit inputs. Therefore Kaggle v14 remains source-aligned for its raw/calendar audit; no new Kaggle version is needed merely to mirror the QA-test-only changes.


### CI diagnostic workflow improvement
- Updated `.github/workflows/test-extraction.yml` so the primary `tests/` suite and auxiliary `qa/tests/` suite run independently. A primary-suite failure no longer suppresses the auxiliary suite.
- CI now writes separate `tests-unittest.log` and `qa-unittest.log` files and uploads both diagnostics even when tests fail.
- Workflow file read-back SHA: `147196114b6eec223a447b421710b01a740312f1`.
- GitHub automatically created PR run `49043837903` and push run `49043835303` for this change. The latest PR run again failed before runner allocation: both matrix jobs had `runner_id=0`, blank runner names and empty steps. Therefore the updated YAML/test workflow has not yet been executed by a runner. The workflow's actual YAML parse and test execution remain pending.



## Kaggle v14 full raw-history audit result (verified 2026-12-13)

- Kaggle kernel version **14** is now confirmed **complete**. The authenticated status endpoint returned HTTP 200 with `status=complete`; the output endpoint returned HTTP 200 and published the audit artifacts. The notebook poll itself completed successfully after the earlier Deepnote execution blockage.
- Audit source commit embedded in the kernel: `b7979399dd2d75d886fb7454faba4f23ea43323f`. The seven Python/calendar audit inputs were independently re-fetched from the current PR head `9c0bae7d8a261bc3093f63d9a8257257370634be` and remain 7/7 blob-identical to the packaged v14 inputs. The later PR commits changed QA tests/workflow/reporting, not those audit inputs.
- Existing Kaggle dataset mount: `kbpl751/xauusd-historical-archive-20261210`. The audit discovered exactly 566 M1 CSV files across 283 months (2003-05 through 2026-11). Missing source files: 0; file-integrity failures: 0; read failures: 0; unmatched BID/ASK timestamps: 0. Manifest SHA-256: `931116e97e9efc6c051fcafdc77d02f51850ef7571fe09950d5e0fae023f430c`.
- Across the full archive, the raw audit still reports 18,212 unclassified expected-open M1 minutes (9,106 per side), and the pre-2011 session/provenance regime remains unverified. There are 17 zero-volume/non-flat rows on each side in the historical archive; no such volume warning was found from 2016 onward.
- Research-window calendar results:
  - Dev (2016-01 through 2022-12): **NOT READY**; 4,279 unclassified expected-open minutes per side, 81 expected-open missing runs (80 unverified gap runs).
  - Validation (2023-01 through 2024-12): **NOT READY**; 57 unclassified expected-open minutes per side, 4 expected-open missing runs (4 unverified gap runs).
  - Lockbox (2025-01 through 2026-11): **PASS**; zero unclassified expected-open missing minutes/runs on both sides. BID/ASK gap lists are identical in all three windows.
- The combined 2016+ raw/calendar gate therefore remains **FAIL**. Price-only and volume-dependent final data gates are both **NOT PASS**. The MTF rebuild was correctly skipped by the notebook's gate logic; no derived Parquet outputs were generated by this run.
- Kaggle output artifacts are named `xauusd_raw_m1_audit_summary_v13.json`, `xauusd_raw_m1_full_archive_v13.json`, and `xauusd_calendar_evidence_v13.json`. The `v13` directory/file naming is an internal script label; the executed Kaggle kernel version is **14**.
- No raw source data was changed, copied out of the Kaggle mount, or re-downloaded. No strategy backtest was run. Data certification remains **NOT APPROVED**.

### Required follow-up from v14
1. Inspect the exact 81 Dev and 4 Validation unverified gap records from `xauusd_calendar_evidence_v13.json` and classify only where dated Dukascopy evidence or independent source/tick evidence supports it. Do not infer closures from generic holiday names or from the absence of candles.
2. Re-run the calendar audit only after evidence entries are reviewed and committed; retain BID/ASK exact parity.
3. Keep the 2003-2011 session/provenance and July 2015 volume-semantics issues separately documented; they must not be silently generalized into the 2016+ research windows.
4. Rebuild MTF only after the relevant Dev/Validation raw/calendar gates pass.



## Targeted auxiliary QA execution (2026-12-13)

The three corrected auxiliary test modules were synchronized byte-for-byte from the current PR branch into the Deepnote Python 3.12.16 project and executed individually, avoiding the earlier stale-copy/import-path problem.

- `qa/tests/test_market_sessions.py`: **26/26 PASS**.
- `qa/tests/test_event_blackout.py`: **4/4 PASS**.
- `qa/tests/test_us_high_impact_event_calendar.py`: **15/15 PASS**.
- Total targeted tests: **45/45 PASS**, zero failures, zero errors. Deepnote run: `3b1dd691-4e20-4007-90d8-478b93cac971`, completed successfully on Python 3.12.16.
- This is targeted verification of the three changed modules, not a claim that the entire `qa/tests/` tree or GitHub Actions workflow passed. The primary `tests/` suite remains separately recorded as 125/125 PASS on Python 3.12.16; GitHub Actions runner allocation is still an independent issue.

The full auxiliary suite should still be run once the remaining non-targeted modules and their dependencies are checked. No source production code was changed during this targeted test run.



## Kaggle v15 calendar re-audit and expanded regression results (2026-12-13)

### Dated Good Friday evidence and exact override windows

The v14 gap records showed three 1,380-minute expected-open sessions coinciding with Dukascopy's dated Good Friday closures. These were added as year-specific overrides only; no generic Good-Friday rule was introduced.

- 2016: `2016-03-24T21:00:00Z` to `2016-03-25T21:00:00Z`; Dukascopy notice dated 2016-03-22 marks Gold & Silver closed on Friday 25 March: https://www.dukascopy.com/swiss/cz/about/ournews/dst-and-easter-weekend/
- 2017: `2017-04-13T21:00:00Z` to `2017-04-14T21:00:00Z`; Dukascopy notice dated 2017-04-07 marks Gold & Silver closed on Friday 14 April: https://www.dukascopy.com/europe/english/about/ournews/easter-weekend-market-closures-dbl200763
- 2018: `2018-03-29T21:00:00Z` to `2018-03-30T21:00:00Z`; Dukascopy notice dated 2018-03-27 marks Gold & Silver closed on Friday 30 March: https://www.dukascopy.com/swiss/sk/about/ournews/easter-weekend-market-closures-dbl200983/

Each dated override removes exactly 1,380 expected-open minutes per side. The 2018 minute at 20:59 UTC immediately before the documented 21:00 UTC closure remains unresolved and was intentionally not hidden by widening the closure window.

### Kaggle v15 result

- Kernel version **15** completed successfully using the already attached private Dataset `kbpl751/xauusd-historical-archive-20261210`; no raw data was re-downloaded or modified. GPU and internet remained disabled.
- Audit source commit packaged in v15: `0e323d8dca1a96add04d7850181ce6572d228a3`. The 2016 source URL metadata was corrected in a later documentation-only commit; the three interval boundaries and audit logic used by v15 are unchanged. A future version should package the corrected metadata hash before final certification.
- Raw archive integrity remains 566/566 M1 files, zero missing files, zero integrity/read failures, and zero unmatched BID/ASK timestamps.
- Full-archive unclassified expected-open missing minutes fell from 18,212 to **9,932 total** (4,966 per side), a reduction of 8,280 across BID+ASK.
- Dev 2016-2022 fell from 4,279 to **139 unclassified expected-open minutes per side**, with 78 residual unverified runs (three Good Friday runs removed).
- Validation 2023-2024 remains **57 unclassified expected-open minutes per side across 4 runs**.
- Lockbox 2025-01 through 2026-11 remains **PASS**, with zero unclassified expected-open missing minutes/runs.
- The combined research-window raw/calendar gate remains **NOT PASS**. Price-only and volume-dependent final data gates remain **NOT PASS**. MTF rebuild was correctly skipped; no backtest was run.

### Regression tests

- Primary suite `tests/`: **125/125 PASS** on Python 3.12.16 after updating the three Good-Friday expectations to match dated evidence and isolating temporary logging handlers in the extraction tests.
- Full auxiliary suite `qa/tests/`: **62/62 PASS** on Python 3.12.16. This includes the corrected import path for the flat-range baseline engine and updated assertions for the current trade-ledger filenames.
- The GitHub Actions runs for the current PR head still failed before runner allocation (runner_id 0, no steps); this is an infrastructure/runner issue, not a Python test failure.

### Remaining blockers

1. Inspect and classify the 78 residual Dev runs and 4 Validation runs only where dated provider or independent tick/quote evidence exists. Do not treat recurring one-minute Friday-end gaps as scheduled closures without source evidence.
2. Investigate the 60-minute 2019-03-10 Sunday-session gap and the 54-minute 2024-10-09 mid-session gap; neither is covered by the Good-Friday evidence.
3. Preserve the unresolved 2003-2011 session/provenance regime and 2015 volume-semantics issue separately.
4. After the remaining evidence changes are complete, package the corrected 2016 source URL metadata in the next Kaggle version and verify the resulting report hashes.
5. Keep MTF rebuild and all strategy backtests blocked until the research-window data gates pass.



## Residual gap inspection and independent tick probe (2026-12-13)

The v15 calendar output was downloaded from the authenticated Kaggle output endpoint into the Deepnote project at `reports/kaggle_v15/`. The residual gap list is now explicit:

- Dev: 78 unverified runs, 139 expected-open minutes per side. Most are one-minute Friday/week-end boundary gaps; one is the 60-minute Sunday-session gap on 2019-03-10 (23:00-23:59 UTC). The 2018 Good-Friday session closure leaves its 20:59 UTC minute unresolved; the 2019 Good-Friday provider closure likewise leaves 20:59 UTC unresolved.
- Validation: 4 unverified runs, 57 expected-open minutes per side: one minute each on 2023-08-10, 2024-03-11 and 2024-12-11, plus 54 minutes on 2024-10-09 (23:06-23:59 UTC).
- Lockbox: zero residual unverified runs/minutes.

The remaining Friday-end one-minute gaps are not automatically treated as scheduled closures. Dukascopy-node's published output specification says candle timestamps mark the start of each period and its `-fl/--flats` option includes zero-volume flat candles; therefore the 16:59 ET M1 slot is not removed by shifting timestamps or by assuming the market closed early. Tick/quote evidence is still required before classifying a missing minute as no-trade or a source omission:
- https://www.dukascopy-node.app/output-formats
- https://www.dukascopy-node.app/config/cli

A targeted, read-only HTTP HEAD probe was attempted for six one-hour Dukascopy tick files covering representative Friday-end gaps, the 2019-03-10 gap, the 2024-10-09 gap and the 2024-12-11 boundary gap. Five endpoints returned HTTP 429 and one timed out. No tick payload was downloaded and no gap was reclassified from this attempt. Further retries are paused to avoid worsening the provider rate limit.

No additional raw data was downloaded, no raw archive file was modified, and no MTF rebuild/backtest was run. The current research data gates remain NOT PASS.


The final auxiliary run used a deterministic direct-module loader over every `qa/tests/test_*.py` file (avoiding reliance on the notebook runtime's cached namespace-package state): 12 baseline-engine tests, 3 flat-range runner tests, 4 event-blackout tests, 28 market-session tests, and 15 high-impact-event-calendar tests; **62/62 PASS**, zero failures/errors. The 28 market-session tests include explicit assertions that the remaining v15 gaps (2019-03-10, 2024-10-09 and the one-minute boundary cases) remain expected-open until independent evidence is available.


## Latest GitHub Actions runner allocation check

For current PR head `bf1555cbe97ba955dd3876333478264c44b413b1`, workflow run #1257 (`49048165923`) created both `unit-tests (3.12)` and `unit-tests (3.11)` jobs, but both completed in approximately one second with `runner_id=0`, blank `runner_name`, and `steps=[]`. No test step ran. This confirms the Actions failure remains pre-runner infrastructure allocation; Python 3.11 CI verification is still pending and must not be reported as passed.


## Workflow YAML syntax verification (2026-12-13)

The five workflows referenced by the regression workflow's YAML validation step were fetched from the current PR branch and parsed locally in Deepnote Python 3.12.16 using the same `yaml.BaseLoader` approach:
- `.github/workflows/test-extraction.yml`
- `.github/workflows/xauusd-monthly-extraction.yml`
- `.github/workflows/xauusd-sample-download.yml`
- `.github/workflows/xauusd-one-year-backtest.yml`
- `.github/workflows/xauusd-ten-year-extraction.yml`

Result: **5/5 YAML syntax OK**. This verifies syntax only; it does not replace GitHub Actions execution, which remains blocked before runner allocation.


## GitHub-to-Deepnote source synchronization audit

Before treating the local test results as branch evidence, the source copies were compared:
- All **7/7 Kaggle audit input files** matched their current PR-branch Git blob hashes.
- The five critical runtime modules (`market_sessions.py`, downloader, range runner, and the two QA backtest engines) matched byte-for-byte.
- The primary and auxiliary test modules checked in two batches matched byte-for-byte after synchronization.
- `requirements.txt` was absent from the Deepnote project copy; the exact PR-branch file was copied into the project. The already-running environment had its dependencies installed, so this did not require installation.
- One discrepancy was found in `tests/test_extraction_logic.py`: the Deepnote copy used for the 125/125 primary run already contained `import logging`, while the GitHub branch file did not. The missing import was restored on the PR branch and the exact GitHub file was synchronized back to Deepnote. Thus the 125/125 run used the same test-file content now committed on the branch; no production or audit-input logic changed in this correction.
- The PR contains no raw BID/ASK archive or rebuilt MTF data files. Calendar JSON changes are documented evidence metadata only.


## Official XAU/USD session-hours cross-check

Dukascopy Europe's published trading-hours page lists the XAU/USD daily break as 21:00-22:00 GMT in summer and 22:00-23:00 GMT in winter; on US national holidays it lists XAU/USD as not tradable from 17:00-21:00 ET in summer and 18:00-22:00 ET in winter:
https://www.dukascopy.com/europe/english/forex/forex-trading-accounts/link/?id=%2540%25403I4Xf

Under this schedule, the remaining 2019-03-10 23:00-23:59 UTC interval, the 2024-10-09 23:06-23:59 UTC interval, and the residual 16:59 ET Friday-end minutes are within regular XAU/USD trading hours on their respective dates. The three 23:59 UTC one-minute validation gaps also fall within regular hours; those dates are not US national holidays. No additional closure override is justified by the published schedule.


A later PR-head check after restoring the test logging import and adding the residual-gap regression produced workflow run #1263 (`49049070201`) for head `22a176e6e42c8682be6ca96d5bc77b74dfa5be49`. Both matrix jobs (Python 3.12 and 3.11) again completed before runner allocation with `runner_id=0`, blank runner names and no steps. This is a repeat of the same infrastructure failure; no CI test step executed.

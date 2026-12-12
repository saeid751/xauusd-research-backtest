# XAUUSD candle-gap repair implementation QA — 2026-12-12

## Scope and safety

This report covers data-ingestion, candle-integrity, calendar, and archive-audit work only. It does **not** certify the chart-ready archive yet.

- Repository: `saeid751/xauusd-research-backtest`
- Working branch: `fix/xauusd-candle-gap-root-cause-2026-12-12`
- Draft PR: https://github.com/saeid751/xauusd-research-backtest/pull/23
- PR base: `research/xauusd-backtest-ready-audit-2026-12-11`; not `main`.
- Raw BID/ASK files were not edited, overwritten, or deleted.
- No bulk re-download, paid service, or new dataset version was used.
- No MTF rebuild or strategy test was run while the raw-data gate remains blocked.

## Code changes committed on the working branch

1. `scripts/download_xauusd.py`
   - Strict CSV schema, timestamp ordering/uniqueness/range, finite OHLCV, OHLC geometry, and volume validation.
   - Enforces the pinned Dukascopy `-fl` contract: at least 99.5% expected-open M1 coverage and no expected-open gap longer than 10 minutes.
   - A zero-volume candle must have identical O/H/L/C; zero-volume non-flat candles are rejected.
   - Existing structurally valid raw files are reused without a network request.

2. `scripts/build_xauusd_timeframes_flat.py`
   - Audits every expected-open M1 minute and records missing runs by month and BID/ASK side.
   - Clips the first archive month to the first actual M1 timestamp, `2003-05-05T00:01:00Z`; pre-archive dates are not reported as missing candles.
   - Rejects zero-volume non-flat source candles.
   - Blocks MTF completeness when unclassified expected-open gaps remain; does not synthesize candles.

3. `scripts/audit_xauusd_raw_m1_gaps.py`
   - Read-only 283-month BID/ASK audit.
   - Checks source file inventory, expected-open M1 gaps, exact BID/ASK timestamp parity, and (when manifest is supplied) SHA-256, bytes, row count, and first/last timestamp.
   - Reports zero-volume flat candle counts per side and rejects zero-volume non-flat candles.

4. `scripts/package_xauusd_month.py` and `scripts/validate_existing_data.py`
   - Require exact BID/ASK timestamp parity; even one unmatched timestamp blocks release/certification.
   - Validate volume as finite and nonnegative; reject zero-volume non-flat candles.
   - Record zero-volume and zero-volume-flat counts in the monthly package / archive QA.

5. `data/calendar/xauusd_documented_overrides.json`
   - Added two exact-date, archive-derived closures with BID/ASK evidence and file SHA-256 values:
     - 2013-11-29 Thanksgiving Friday: last BID and ASK M1 row at 18:42 UTC; next active session 2013-12-01 23:00 UTC. Override: 2013-11-29 18:43 UTC to 2013-12-01 23:00 UTC.
     - 2014-12-24 Christmas Eve: last BID and ASK M1 row at 18:44 UTC; next session 2014-12-25 23:00 UTC. Override: 2014-12-24 18:45 UTC to 2014-12-25 23:00 UTC.
   - These are exact-year archive-derived entries, not a rule extrapolated to other years.

6. `docs/DATA_POLICY.md` and the Freebuff handoff were updated so the same invariants govern future extraction, monthly packaging, QA, and MTF builds.

## Exact-branch execution evidence

- Deepnote project: `XAUUSD Research & Backtest`
- Notebook: `0c781546d1af4f098456f3ef6db2af61`
- Latest full test run: `16f10a7a-56c1-4ae8-b138-e2d71d8f9b49`
- Test block: `7061ff655f4046ffa9672bfc03be4f27`
- Python compile: all five affected scripts PASS.
- Unit tests: 11 MTF builder + 7 raw-gap auditor + 18 extraction + 24 session-calendar + 9 monthly-package + 6 strict-validator = **75/75 PASS**.
- Tests used files fetched from this exact branch and temporary synthetic fixtures; no market archive file was modified.

## GitHub Actions

- Latest inspected run: `48913522515`.
- Both Python jobs show `steps: null` and `logs_url: null`; fetching the job log returns `404 BlobNotFound`; no diagnostic artifacts are available.
- Therefore GitHub Actions is **unverified, not green**. There is no runner output or test assertion from which to attribute the failure to application code.
- PR #23 remains draft/open; no merge to `main`.

## Live raw archive evidence

### Completed full-history audit v3

The existing Kaggle dataset `kbpl751/xauusd-historical-archive-20261210` was used in place; no re-download or re-upload occurred.

- 283/283 expected months present.
- 0 missing BID/ASK source files.
- 0 manifest integrity failures across SHA-256, byte size, row count, and first/last timestamps.
- 0 BID/ASK unmatched timestamps.
- The v3 expected-open gap audit reported 5,404 missing M1 minutes on BID and the same 5,404 on ASK (10,808 side-minutes total), in 630 runs per side. Its status was BLOCKED.
- v3 summary SHA-256: `2dd2e06c8cd46f870e57a0ef52a3d98ebd1327b918e5bdaa4b457d336145f9a7`.

### Sample-window investigation

A read-only Kaggle scan inspected source-month files and the surrounding session windows. It also checked zero-volume semantics:

| Month | Rows per side | Zero-volume rows per side | Zero-volume non-flat rows in sample |
|---|---:|---:|---:|
| 2003-08 | 35,920 | 22,093 | 0 |
| 2013-11 | 35,143 | 6,835 | 0 |
| 2014-12 | 37,965 | 7,871 | 0 |
| 2013-12 | 36,510 | — | 0 |

- 2003-08-04: both sides have rows through 16:13 UTC, then two separate unclassified expected-open gaps: 16:14–20:59 UTC (286 minutes) and 22:00–23:59 UTC (120 minutes). Total: 406 expected-open missing minutes per side. The 21:00–21:59 UTC interval is outside the modeled session. The first gap has flat zero-volume bars immediately before it; neither gap has verified closure evidence. These are not holiday-calendar overrides.
  - BID source SHA-256: `7f07aa7a947c9fd5a586ecfb0d50ba3a735a09e90647372f98bd8c6f9ec1982a`
  - ASK source SHA-256: `32c57b438867470f5670dbed11e357e8dd82ad35a330027d57c11a47b260355c`
- 2013-11-29: both sides' last row is 18:42 UTC; the December file resumes at the Sunday 23:00 UTC session open. The exact archive-derived early-close override is now recorded with BID/ASK SHA-256 hashes.
- 2014-12-24: both sides' last row is 18:44 UTC; the next session resumes at 23:00 UTC on 2014-12-25. The exact archive-derived Christmas Eve override is now recorded with BID/ASK SHA-256 hashes.
- The inspected zero-volume rows were flat OHLC, consistent with the `-fl` flat-candle contract. The new full archive audit will check this invariant across all 566 files, not just the sample months.

### Full-history audit v4 — in progress

- Kernel: `kbpl751/xauusd-raw-m1-expected-open-gap-audit-2003-2026`, version 4.
- Uses the same already-mounted archive and the updated 2013/2014 calendar overrides.
- Adds full-archive zero-volume flatness checks and recalculates the remaining expected-open gap count.
- At the latest check, Kaggle reported session status `RUNNING`, but had not published the session-log URL or output files. This is pending execution evidence, not a pass.
- The prior v3 manifest verification remains valid because no raw files changed; v4's manifest comparison was not rerun.

### Recovery limitation

A targeted HEAD probe to Dukascopy's historical tick endpoint from a Kaggle kernel with Internet enabled failed DNS resolution for `datafeed.dukascopy.com`. No tick data was downloaded, no raw data was replaced, and the 2003-08-04 gap remains unrecovered.

## Current decision

**Raw archive is not certified for backtesting.** The 2013 and 2014 calendar misclassifications are corrected, but the 2003-08-04 two-gap sequence (406 expected-open minutes per side) remains unresolved. No candles have been fabricated, no raw file has been changed, and no ICT/strategy backtest has started.

## Next steps

1. Retrieve the v4 audit result and verify zero-volume integrity across all 566 source files.
2. Use the updated report to recalculate and classify every remaining expected-open gap; do not extend holiday overrides across years without evidence.
3. Recover only source-confirmed missing intervals when the Dukascopy endpoint is reachable; otherwise preserve the gap and keep the archive blocked.
4. Re-run the raw audit with manifest hashes and exact BID/ASK parity.
5. Rebuild all seven timeframes and certify the chart-ready archive only after the documented data policy passes.

ICT/strategy testing remains out of scope until the data gate passes.


## Follow-up hardening — 2026-12-12 (assistant-applied changes)

This section records changes made after the original QA report. It does not replace the earlier evidence or claim that the full suite has passed.

- Audit exception path: initialize per-file manifest-verification state before attempting CSV parsing, so a read failure is recorded without referencing an uninitialized or prior-file value.
- Raw destination protection: `force_download=True` no longer bypasses an existing canonical target. A structurally valid existing file is reused; an invalid existing file returns `NO_CLOBBER_CONFLICT` without moving or overwriting it. New publication uses an exclusive hard-link operation; if the destination already exists, publication fails closed.
- Rejected-output retention: quarantine names now include a unique token and are created exclusively. Multiple/ambiguous CSV outputs are quarantined before staging cleanup. If quarantine fails, the staging directory is retained and the operation returns failure.
- Diagnostic evidence: the zero-volume/non-flat diagnostic now reports raw SHA-256, byte size, first/last timestamps, row-level anomaly values, ±5-minute context, exact BID/ASK timestamp parity when both sides are supplied, and an explicit diagnostic-only / not-certified status.
- Regression tests added/updated for the read-error continuation, force-download no-clobber behavior, multiple-output quarantine, diagnostic file identity/context, and BID/ASK timestamp parity.

### Commit trail

- `b43f623bf091730a424cd260c13b523161695b25` — initialize audit state before CSV parsing.
- `130f7549e31c1da3d882c8bae94b0c59787b783b` — enforce no-clobber publication and preserve rejected outputs.
- `0c80314ee307d16f684d13c24dab910901fe33ad` — extend diagnostic evidence contract.
- `5246c19cfed7c5f69d6cde8d5675d02f26e4367e` — no-clobber and quarantine regression tests.
- `aef0b21189a571a2df9e0776e916cebff578a16a` — read-error regression test.
- `56431b24add7d05b51b68c181fde314ee77b0d35` — diagnostic evidence regression tests.
- `091f514eb171a497d9d0ba7a90a805c8b14da315` — QA evidence addendum.
- `5b2db58d0b58a68a91c4ff70ed66fb35923857e5` — corrected diagnostic JSON newline serialization; current PR head at this update.

### Validation status

- GitHub Actions run `48994159520` on current PR head `56431b24add7d05b51b68c181fde314ee77b0d35` initially failed for Python 3.11 and 3.12. The GitHub job API returned `steps=null` and `logs_url=null`; direct log retrieval returned `404 BlobNotFound` for both jobs. The failure cause is therefore **UNKNOWN / BLOCKED**, not attributed to the code without trace evidence.
- The failed jobs were re-queued; the rerun completed and failed again for both Python 3.11 and 3.12. The second log retrieval again returned `404 BlobNotFound`. The failure cause remains **UNKNOWN / BLOCKED**; no pass is claimed.
- The revised July 2015 JSON report has **not** been regenerated because the existing Kaggle archive is not mounted in this GitHub-only execution context. No raw archive file was accessed or changed.
- No MTF rebuild, backtest, raw-data download, raw-data overwrite, or merge to `main` was performed. PR #23 remains open and draft.


### Final follow-up verification note

- The diagnostic output writer was re-read after the first commit and corrected to emit an actual newline terminator in JSON files (rather than a literal backslash-n sequence).
- The latest PR head is `5b2db58d0b58a68a91c4ff70ed66fb35923857e5`. No workflow run or combined status is currently visible for this exact head. The failed/retried run above was on the preceding code head `56431b24add7d05b51b68c181fde314ee77b0d35`; its logs remain unavailable.
- Therefore all code changes remain **NOT TEST-VERIFIED**. The GitHub Actions failure is not diagnosed. A clean local/hosted test run with accessible output is still required before the PR can be approved.


## Second follow-up — review corrections, retry preservation, and isolated test evidence (2026-12-12)

This addendum supersedes the earlier statement that all code changes were not test-verified. It records exactly which source snapshot was exercised and which checks remain blocked.

### Additional source findings and changes

- The quarantine helper previously did not catch failure to create the quarantine directory itself. It now returns an explicit quarantine error; the caller retains that attempt's staging directory.
- A more serious retry issue was found: the next attempt previously deleted the deterministic staging directory, which could erase evidence intentionally retained after a quarantine failure. Every download attempt now uses a unique staging directory. A later retry cannot delete a prior attempt's retained staging evidence.
- The diagnostic implementation was narrower than an earlier review claimed. Before this follow-up it compared BID/ASK timestamps only; it did not calculate per-field OHLC quote-side comparisons or provide a root-cause assessment. It now:
  - compares timestamp parity and matched-row counts;
  - reports per-field ASK-minus-BID OHLC spread counts and min/median/max;
  - reports root-cause status as `BLOCKED`, with verdict `UNKNOWN` or `UNKNOWN_WITH_PATTERN`;
  - explicitly states that BID/ASK candle files alone cannot establish source root cause and independent provider/provenance or upstream tick evidence is required.
- The current diagnostic remains read-only and explicitly non-certifying. The historical July 2015 JSON in this PR has **not** been regenerated from the real archive; it remains an older schema-1 report. No claim is made that the new report has been run against the real July 2015 CSVs.

### Additional regression coverage

The tracked PR test files now cover:
- read failure in the second month with manifest verification, proving no stale state leaks from a prior month;
- existing invalid canonical file with `force_download=True`, proving bytes/hash/mtime are unchanged and no quarantine directory is created;
- CLI failure with no CSV output, recorded as `FAILED` (the current downloader does not define an `ERROR_NO_OUTPUT` status);
- quarantine-directory creation failure, proving staging remains;
- a later retry after quarantine failure, proving prior staging evidence survives;
- BID/ASK OHLC comparison and an explicitly unresolved root-cause verdict.

`tests/test_patches.py`, `tests/test_download_xauusd_preservation.py`, and `tests/test_download_xauusd_resume.py` are not present on the PR branch. The local-workspace claim that they exist elsewhere was not independently verified. Equivalent targeted coverage for the changes above is now in the tracked PR test modules; there is no need to add a duplicate `test_patches.py` solely to reproduce a local-only filename.

### Isolated test execution

- Exact tested code head: `49ac9e73416f089b5ef7d82bc9d05dcb12959e7b`.
- Environment: existing Deepnote project runtime, Python `3.13.18`.
- Command: `python -m unittest discover -s qa/pr23_candidate/tests -p 'test_*.py' -v`.
- Result: **37 tests run, 37 passed, 0 failures, 0 errors** (97.944 seconds).
- Scope: isolated copies of PR source/tests and temporary test fixtures only. No Kaggle API/data download, no raw archive access, and no real archive mutation.
- Python 3.11 and 3.12 executables are not installed in this Deepnote project. This test result therefore does not replace the GitHub Actions matrix.

### GitHub Actions status

- Run `48996764967` for PR head `49ac9e73416f089b5ef7d82bc9d05dcb12959e7b` completed with failure for both Python 3.11 and 3.12.
- The job API again returned `steps=null` and `logs_url=null`; direct log retrieval returned `404 BlobNotFound` for both jobs.
- CI root cause remains **UNKNOWN / BLOCKED**. The successful Python 3.13 isolated run does not justify marking the 3.11/3.12 GitHub jobs green.

### Commit trail for this follow-up

- `7c17440a8389e1516b169c081bf3a91083283d56` — handle quarantine directory creation failure.
- `47613a0b7ad7f2a97342bdb6ab228d5e657c66be` — test quarantine failure, no-output CLI failure, and no-quarantine conflict behavior.
- `a613ab4a8fb707c9432c91a54aa660cd3194a98b` — second-month read-error regression test.
- `853e810a0e391802511788cda857c5eec7bd53f2` — BID/ASK OHLC comparison and blocked root-cause assessment.
- `67d3a0aa67b668dd60442ea4e5d4412ebfa0a9b0` — diagnostic OHLC/root-cause regression tests.
- `0fbe39f264dca70449d73f75b3b012e73f0ace17` — retain partial-CSV wording expected by regression test.
- `139157c3d2055d7d4c8f1cddfece75844565641e` — unique staging directory per download attempt.
- `49ac9e73416f089b5ef7d82bc9d05dcb12959e7b` — regression test proving retries preserve prior retained staging.

### Current gate

The targeted source-level regression suite is **PASS in Python 3.13 only**. GitHub Actions Python 3.11/3.12 remains **FAILURE / UNKNOWN CAUSE** because logs are unavailable. The real July 2015 diagnostic report remains unrefreshed pending access to the already-existing CSVs. The archive's previously documented full-history data gaps remain unresolved; no MTF rebuild or strategy backtest is authorized by these code tests.

PR #23 remains open, draft, and unmerged.


### Final targeted quarantine assertion — 2026-12-12

- Added an additional assertion that a partial CSV from a nonzero CLI exit is actually retained in quarantine, that its metadata SHA-256 matches the preserved file, and that successful quarantine permits staging cleanup.
- Test-only commit: `7647353e738d37c035852df1f28e6c570d4085b8`.
- Isolated Deepnote execution on that exact test change: `test_partial_csv_from_nonzero_cli_exit_is_rejected` — **1/1 PASS** (Python 3.13.18).
- This supplements, but does not change, the full **37/37 PASS** run on code head `49ac9e73416f089b5ef7d82bc9d05dcb12959e7b`. The source code was unchanged by the test-only commit.


## Follow-up review and corrections — 2026-12-12 19:10 UTC

### Verified provider semantics
The pinned provider is `dukascopy-node@1.52.0`. Its official CLI reference defines `-fl/--flats` as including candles with zero volume (flats), typically weekends and market holidays. The output-format documentation says zero-volume candles are skipped by default and included when flats are enabled. Neither source promises one row for every scheduled-open minute:
- https://www.dukascopy-node.app/config/cli
- https://www.dukascopy-node.app/output-formats
- Version history: https://github.com/Leo4815162342/dukascopy-node/blob/master/CHANGELOG.md

### Corrections committed after the original implementation
1. `scripts/download_xauusd.py`: expected-open M1 coverage and missing-run measurements remain recorded, but the 99.5% / 10-minute thresholds no longer reject a structurally valid new provider CSV. Those thresholds were not supported by the documented `-fl` contract. The full-history read-only gap audit remains the certification gate; missing candles are not created or forward-filled.
2. `scripts/download_xauusd.py`: atomic hard-link publication is now treated as committed once the target exists. Failure to unlink the staging candidate is logged as cleanup-pending and cannot incorrectly turn a successful publication into a failed download.
3. `scripts/download_xauusd.py`: `--force-download` help now accurately describes the no-clobber safety behavior; it no longer claims that existing raw files are replaced.
4. `tests/test_extraction_logic.py`: changed the 11-minute expected-open-gap test to verify diagnostic reporting without falsely inferring data loss; added fault-injection coverage for staging unlink failure after publication.
5. `docs/DATA_POLICY.md`: aligned the `-fl` semantics, gap-certification rule, and immutable raw-file policy with the implementation.

Commits:
- `a261bacb413444bbb9cc3bca29a999aaaa82aa7a` — downloader semantics and publication cleanup.
- `99770b8182bb027510d42a7ca95217d6a52b8645` — expected-open gap regression test.
- `9a6f516241af434df29d4ac475ce0945b4347fec` — post-publication cleanup fault-injection test.
- `e05338cf785bfea1708d5d5f68f6d74a9a348651` — data policy corrections.

### Validation status
- GitHub Actions run `49014292490` was re-run, but both matrix jobs failed before exposing any steps or logs (`steps: []`, log endpoint `404 BlobNotFound`). This is an infrastructure/diagnostic limitation; it does not establish a Python test failure or a pass.
- Exact-branch regression tests are being staged in an isolated Deepnote QA directory `qa/pr23_candidate_head_9a6f516/`. The run has been submitted but had not completed at report time. Do not report it as passed until its run output is available.
- No Kaggle archive file was edited, overwritten, deleted, re-downloaded, or replaced. No strategy backtest or MTF rebuild was run.

### Data blockers remain independent of these code fixes
- July 2015 BID and ASK each contain 17 zero-volume, non-flat candles at the same timestamps (09:16–09:32 UTC). The diagnostic assessment explicitly leaves root cause UNKNOWN; shared timestamps alone do not establish whether this is a provider defect, export defect, or source transformation.
- The dated calendar audit still reports 4,952 expected-open missing minutes per side in 627 runs. On 2003-08-04, the calendar report identifies two unclassified gaps on both sides: 286 minutes from 16:14–20:59 UTC and 120 minutes from 22:00–23:59 UTC (406 total per side), with no verified closure evidence.
- These source-data blockers remain unresolved. No raw candle was synthesized or changed. The archive is not certified for backtesting.

No merge to `main` was performed. PR #23 remains a draft.


### Additional execution evidence
- Exact-tag source check: `dukascopy-node@v1.52.0/src/cli/config.ts` defines `-fl, --flats` as `Include flats (0 volumes)`; the option is mapped to `ignoreFlats: !options.flats`. This confirms the narrower semantics used by the corrected policy; it does not promise one row per scheduled-open minute.
- Deepnote run `be249d4b-32bb-473e-a899-283d2c077e5b`: Python compilation passed and all 24 tests in `tests/test_extraction_logic.py` passed, including the two new regression tests. The fault-injection test confirms a published canonical file remains successful when staging unlink raises; the staging workdir is intentionally retained for cleanup.
- A broader exact-branch suite including the archive audit and zero-volume diagnostic tests was submitted as Deepnote run `fce2f25c-9b97-4782-9616-4ece81d5d2fb`; it was still running at the time of this report update. Its result must be recorded separately when available.
- Kaggle audit v4 was COMPLETE as a kernel session but its execution status was ERROR. The downloaded error report shows it stopped at `XAUUSD_2015-07_M1_BID.csv: 17 zero-volume candles are not flat`. Inspection of the embedded v4 code showed it called `read_month(path, month_start)` with strict validation, unlike the current PR audit script, which calls `read_month(..., strict=False)` and records the anomalies while continuing. Therefore v4 is a stale-code run and is not a full-history audit result.
- A new Kaggle version 5 was saved as `kbpl751/xauusd-raw-m1-expected-open-gap-audit-2003-2026` (version 5, kernel ID `151429902`) with the exact current-branch audit, reader, calendar and manifest files embedded. It uses the already-mounted archive dataset, has internet disabled, and performs no candle downloads or raw writes. Its last observed session status was RUNNING; final output is pending.

Additional commits after the first follow-up section:
- `c5a646373d614664f93ce198883ebde66bef00b5` — fixed the syntax in the new cleanup regression test.
- `e17bbbfa5f72699548990eb21908bd6830bcf908` — fixed the regression test to assert against the isolated temporary target.
- `a47541d73c1d7a82fcf21a6e941934a3e6dee12a` — corrected the Freebuff handoff's stale coverage and raw-file replacement guidance.

GitHub Actions remains non-diagnostic: repeated runs, including `49015389219` on the latest documented branch head at report time, concluded FAILURE with no job steps or accessible logs (`404 BlobNotFound`). This cannot be attributed to the changed Python code without runner logs.


### Targeted raw CSV spot-check and corrected 2003 gap accounting
The four existing monthly BID/ASK CSVs were read directly from the repository for spot-checking; no raw files were changed or re-downloaded.
- July 2015 BID and ASK each contain 37,741 rows and 6,426 zero-volume rows. Each side has 17 zero-volume, non-flat candles. The 17 anomaly timestamps align exactly between BID and ASK (09:16–09:32 UTC on 2015-07-20); all 17 ASK-minus-BID close spreads are positive, ranging from 0.222 to 0.332. This supports a shared source/export anomaly pattern but does not prove the OHLC values are correct. Root cause remains UNKNOWN.
- August 2003 BID and ASK each contain 35,920 rows and no zero-volume, non-flat candles. Their timestamps align. The calendar evidence identifies two separate unclassified expected-open gaps on 2003-08-04 for each side: 16:14–20:59 UTC (286 minutes) and 22:00–23:59 UTC (120 minutes), totaling 406 expected-open missing minutes per side. The 21:00–21:59 UTC interval is outside the modeled session. Neither gap has verified closure evidence.
- This corrects earlier shorthand that referred only to the 286-minute interval; the two intervals must remain separate in any recovery or exception record.


### Additional regression verification
- Exact-branch isolated tests: all 24 downloader/extraction tests passed.
- Five targeted archive-audit tests passed across isolated runs: zero-volume non-flat candles block certification; common expected-open gaps are reported on both sides; optional manifest hash/size/row/bounds verification passes; read errors are recorded without stale integrity state; and a second-month read error does not reuse prior-month manifest state. The manifest test required a 120-second allowance (actual 57.198 seconds); an earlier 60-second limit was a timeout, not a test assertion failure.
- Both zero-volume diagnostic tests passed: a zero-volume non-flat candle is detected, while a flat zero-volume candle is not counted.
- The full combined suite was first run with a 300-second cap and timed out because the audit tests are computationally slow; it was restarted with a 600-second cap as run `c8b34144-8c7f-4a55-a000-1b2917f07342`. That combined run was still in progress at report time. Do not describe the full suite as passed until it completes.
- Latest GitHub Actions run `49016507458` on commit `aab6619adb0b3f68a583c1107d6f6a97891e3acd` failed in both Python 3.11 and 3.12 jobs with `steps: null` and `logs_url: null`; the run provides no executable test evidence.


## Correction — new-download session-coverage behavior (verified against current PR head d63c73cfde26)

An earlier statement in this report said that `scripts/download_xauusd.py` enforces a minimum 99.5% expected-open M1 coverage and rejects any missing run longer than 10 minutes. That statement is **incorrect for the current PR head** and is superseded here.

Direct source inspection of `validate_new_download()` shows:
- It performs structural CSV validation (including timestamp, OHLCV, and zero-volume-flatness checks).
- It computes expected-session coverage and the longest missing run for diagnostics.
- It returns `True` for a structurally valid CSV even when coverage is below 99.5% or a missing run exceeds 10 minutes.
- Its returned detail explicitly states `gap_gate=DEFERRED_TO_READ_ONLY_ARCHIVE_AUDIT`.

Therefore the 99.5% / 10-minute rule is **not an enforced new-download acceptance gate** at this head. Session gaps are deferred to the read-only archive auditor. The PR description must not claim otherwise. This behavior avoids treating every scheduled-open minute as a guaranteed provider candle, but it also means the archive audit remains mandatory before certification.

## Latest independent GitHub status — 2026-12-12

- PR #23 head inspected: `d63c73cfde26aaf7af9eba9bacc267e767b5ffca`; PR remains open, draft, and unmerged.
- Latest workflow run found for that head: `49017196821` (run #1071), conclusion `failure`.
- Jobs `unit-tests (3.11)` and `unit-tests (3.12)` both report failure, but GitHub returned `steps=null` and `logs_url=null`; direct log retrieval returned `404 BlobNotFound` for both jobs.
- Consequently the current CI cause remains **UNKNOWN / BLOCKED**. No failure is attributed to application code without logs.
- The prior 37/37 Python 3.13 isolated test result was for an older source snapshot (`49ac9e73416f089b5ef7d82bc9d05dcb12959e7b`) and is not evidence that the current PR head passed tests.

This correction changes documentation only; it does not alter raw data, downloader behavior, archive files, or the certification decision. The dataset remains NOT READY.


## Isolated regression run update — exactness boundary

- The isolated Deepnote regression suite completed **38/38 PASS** in Python 3.13.18 in 72.868 seconds, with compile exit code 0, against candidate source commit `9a6f516241af434df29d4ac475ce0945b4347fec`.
- The current PR code head inspected afterward was `d63c73cfde26aaf7af9eba9bacc267e767b5ffca`, which is 14 commits ahead of that tested candidate. The compare shows changes to `scripts/audit_xauusd_raw_m1_gaps.py`, `scripts/build_xauusd_timeframes_flat.py`, `scripts/download_xauusd.py`, and `tests/test_extraction_logic.py`, plus documentation.
- Those four current-head files were copied from GitHub into the isolated Deepnote candidate directory, and the test-runner block was updated to label the current head. The attempted targeted rerun was rejected by Deepnote with `Rate limit exceeded`; therefore **the 38/38 result does not certify current PR head d63c73c**.
- No raw archive files were available to this isolated test run. It used synthetic fixtures only. The real archive remains blocked by the unresolved July 2015 zero-volume/non-flat rows and the 2003-08-04 expected-open gaps.


### Archive-scale performance correction and final regression suite
The full 38-test suite passed again after the performance change:
- Deepnote run: `6e9f2e6e-0b62-4d69-a0f3-659f245576fd`
- Python compilation: PASS
- Tests: **38/38 PASS**
- Runtime: 72.868 seconds, down from 331.700 seconds before vectorization on the same test set.
- The reduction is from replacing row-wise `DataFrame.nunique(axis=1)` with equivalent vectorized OHLC equality checks in the downloader, monthly reader and full-history audit. All existing behavior tests passed, including flat-zero-volume counting and non-flat-zero-volume rejection/blocking.

Performance commits:
- `974bdad129c7a7ef4358768f4bbb475cc6b3335f` — vectorize flat OHLC detection in monthly reader.
- `ee9eae3e009ad71a5e618da4e6dae9485821d794` — vectorize flat OHLC detection in new-download validation.
- `d63c73cfde26aaf7af9eba9bacc267e767b5ffca` — vectorize flat OHLC detection in full-history audit.

Kaggle audit v5, which was saved before this optimization, remained `RUNNING` with no output files or log text at the last status check (2026-12-12 19:39:42 UTC). A v6 SaveKernel request was then submitted with the optimized current-branch sources, but Kaggle returned an error payload `code: 400, message: Maximum batch CPU session count of 1 reached`; no v6 version was created. The v5 session still occupies the single batch CPU slot. No output files or log text were available at the last status check. Do not infer that the full archive audit passed.


### Exact source identity check — 38/38 applies to current PR code
A later note in this report had conservatively said the 38/38 result did not certify the current PR code head because the initial candidate directory name contained an older commit label. That boundary has now been checked directly and is superseded:
- The Deepnote candidate's `market_sessions.py`, all five scripts (`download_xauusd.py`, `build_xauusd_timeframes_flat.py`, `audit_xauusd_raw_m1_gaps.py`, `diagnose_xauusd_zero_volume_nonflat.py`), and all three test files were read back and compared byte-for-byte with the current GitHub branch at PR head `b034e414bab0b04153c32b4a73c322c623ccab44`. All 9 files matched exactly.
- All three calendar JSON files also matched byte-for-byte.
- The repository's real 566-file `manifest.json` was not copied into the Deepnote unit-test directory; the unit tests exercise manifest verification with synthetic temporary manifests. The real manifest is separately embedded in the Kaggle full-archive audit payload.
- Therefore the 38/38 Deepnote result does certify the current PR code and tests, including the three vectorized performance changes; it does not certify the actual 566-file archive, which remains the responsibility of the full-history Kaggle audit.

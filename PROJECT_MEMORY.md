# XAUUSD Research Backtest — Project Memory

**Last updated:** 2026-12-09
**Update type:** Main mission execution (range backtest + 10-year pipeline prep + unified research range; no data download, no merge, no main change)
**Maintainer of this file:** Freebuff coding agent (Buffy)

> Read `docs/PROJECT_CONTEXT_RECOVERY.md` before continuing work. Every claim below is labeled by evidence status.

---

## 1. Project goal and priorities

- **Goal:** Build, verify, and archive XAUUSD (Gold vs US Dollar) M1 historical data from Dukascopy, then run auditable backtests. Bid and Ask are kept separate. Timestamps are UTC.
- **Priorities (in order):**
  1. Do not lose or overwrite raw data.
  2. Verify existing GitHub Releases before any new download.
  3. Keep `main` untouched; work only on independent branches and open PRs (never merge).
  4. Publish nothing and download nothing without explicit user consent.
  5. Keep tests green; never weaken tests to make them pass.
- **Out of scope unless asked:** new pages, auth, databases, admin, heavy animation, dark mode, SEO, READMEs, deploys.

---

## 2. Repository and branch state

- **Repository:** `saeid751/xauusd-research-backtest` (private).
- **Working branch:** `research/backtest-and-ten-year-pipeline-2026-12-09`.
- **Base main tip:** `e7001eb75fdbaa528ab8be14cdc34e6c14c269f5`.
- **Last verified code commit (HEAD before memory docs):** `7fd99754e821456d4597fbe30ddf0594f5ee19a5`.
- **Memory consolidation commit:** the commit that added `PROJECT_MEMORY.md`, `reports/daily/2026-12-09.md`, and `docs/PROJECT_CONTEXT_RECOVERY.md`. Run `git log -1 --format=%H -- PROJECT_MEMORY.md` to get its exact SHA (self-reference avoided).
- **Evidence:** `git rev-parse HEAD` and `git log --oneline` run on 2026-12-09; remote fetch matched. Independently verified.
- **Other branches present (local):** `backtest/march-2026-sma-test`, `fix/extraction-qc-and-backtest-review`, `fix/good-friday-xauusd-calendar-april-2026`, `research/constructive-review-consolidated-2026-12-08`, `research/xauusd-year-2025-12_2026-11-full`, plus `freebuff/*` working branches.
- **No remote-tracking refs** are configured in this checkout; branch list above is from local refs.

---

## 3. Important paths and documents

| Path | Purpose |
|---|---|
| `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` | **Referenced as mandatory but NOT present** in repo (HTTP 404 on GitHub). See blocker B1. |
| `docs/DATA_POLICY.md` | Data policy, validation gates, paths. |
| `docs/FREEBUFF_EXECUTION.md` | Safe extraction runbook (Persian). |
| `docs/PROJECT_PLAN.md` | Plan and status checkboxes. |
| `docs/BACKTEST_AND_TEN_YEAR_EXECUTION.md` | Backtest + ten-year extraction notes. |
| `docs/FREEBUFF_INBOX_PROTOCOL.md` | Issue #1 handoff protocol. |
| `reports/execution/2026-12-09-next-phase-report.md` | Previous execution report. |
| `reports/daily/2026-12-09.md` | Today's daily report (this mission). |
| `docs/PROJECT_CONTEXT_RECOVERY.md` | Recovery instructions for new assistants. |
| `backtest_march_2026_report.json` | March 2026 backtest output. |
| `market_sessions.py` | Session calendar predicates. |
| `scripts/verify_xauusd_release_assets.py` | Independent Release verifier. |
| `scripts/backtest_march_2026...` (via `backtest_march_2026.py`) | March 2026 backtest. |
| `.github/workflows/xauusd-ten-year-extraction.yml` | Ten-year extraction workflow (dry-run default). |

---

## 4. Real data status (PASS / FAIL / NOT VERIFIED)

- **Verified continuous research range:** 2025-12-01 inclusive to 2026-12-01 exclusive (12 complete months). Source: `reports/data_quality/xauusd_verified_coverage_audit_2026-12-09.md`.
- **Immutable raw monthly Releases:** 12 months (2025-12 through 2026-11).
- **Session-only research Releases:** 12 months (2025-12 through 2026-11).
- **Yearly research Release:** QC_PASSED, 355,549 Bid M1 and 355,549 Ask M1 rows.
- **March–November 2026 Releases (9 months):** status `NOT VERIFIED`. Content not downloaded or checksum-checked in this environment. Approx. size ~1 MB each, ~9 MB total (unverified exact). Tag pattern: `xauusd-data-YYYY-MM-YYYY-MM-01-YYYY-MM-01-vN`; v2 preferred where both exist.
- **2025-01 sample:** INVALID_SAMPLE_DO_NOT_USE (20 rows, identical Bid/Ask blobs). Must not be used.
- **2026-12:** partial-month snapshot only (Bid M1/M5, no Ask). Not a full month.
- **2003 fragment:** separate discontinuous block; must never be concatenated as continuous.
- **Ten-year extraction (2016-12 to 2026-12, 120 months):** NOT COMPLETE. Every month must pass QC and have a published, re-downloaded, checksum-verified immutable Release.

---

## 5. Code status (extraction and backtest)

- **Release verifier** `scripts/verify_xauusd_release_assets.py`: GitHub API metadata/size, total size before download, download only with `--confirm-download`, skip valid files, SHA-256/size before and after, Bid/Ask separate, atomic temp+rename, JSON/CSV output.
- **March 2026 backtest** `backtest_march_2026.py`: separate Bid/Ask input, timestamp alignment with dropped report, checksum guard in output, SL-first intrabar policy, JSON with expectancy/profit factor/drawdown/trades, reproducible, stops on incomplete/unverified data.
- **Ten-year workflow** `.github/workflows/xauusd-ten-year-extraction.yml`: dry-run default true, reuse valid Releases, QC before publish, no re-download of PASS months, independent Bid/Ask, per-month failure visible, JSON/Step Summary. `publish_release` and `run_extraction` gates fixed (publish step now requires `inputs.publish_release == true`). Triggers on push to working branch (path-filtered) and workflow_dispatch.
- **Range backtest** `scripts/backtest_xauusd_range.py`: generic, reproducible M1 backtest over arbitrary UTC range; reads raw CSVs or monthly bundles; aligns Bid/Ask; EMA baseline; JSON+CSV output; checksums and dropped counts.
- **Unified research range** `scripts/build_xauusd_research_range.py`: merges multiple sources into one unique timestamp set; reports duplicates and price conflicts; never auto-resolves conflicts.
- **Ten-year plan report** `scripts/build_xauusd_ten_year_plan_report.py` + `reports/execution/xauusd_ten_year_plan.json`: exactly 120 months with per-month status fields.
- **PR #18 merged into working branch** (commit `9965eb9`): brings `market_sessions.py`, `package_xauusd_month.py`, `package_xauusd_quarantine.py`, `plan_xauusd_ten_year.py`, `diagnose_xauusd_session_rows.py`, `backtest_xauusd_ema_baseline.py`, `restore_xauusd_release_range.py`, `plan_months.py`, and their tests. Workflow file conflict was resolved in favor of the remote version, then dry-run/publish gates were added.
- **No raw CSV is committed to Git.** Archives live in GitHub Releases.

---

## 6. Test results and limits

- **Command run:** `python3 -m unittest discover -s tests -p "test_*.py"` on 2026-12-09.
- **Result:** `Ran 113 tests in 6.759s` — `OK` (0 failures, 0 errors). Independently verified.
- New tests: `test_backtest_xauusd_range.py`, `test_build_xauusd_research_range.py`, `test_ten_year_workflow_contract.py`, `test_ten_year_plan_report.py`.
- **Note:** `pytest` is not installed in this environment; tests use `unittest` and run via the standard library. Historical notes mentioning pytest are not reproducible here.
- **Limits:** Tests use synthetic fixtures for the verifier; they do not download real Releases. The March 2026 backtest ran on real, checksum-verified data (see section 7). Other tests are structural/regression.

---

## 7. Backtest results (March 2026) and limits

Source: `backtest_march_2026_report.json` (verified by reading the file on 2026-12-09).

- Trades: 158 (long 95, short 63)
- Wins: 52, Losses: 106, Win rate: 32.91%
- Total PnL: -580.0 points
- Expectancy: -3.6709 points/trade
- Profit factor: 0.8176
- Max drawdown: 830.0 points
- SL hits: 106, TP hits: 52
- Data rows per side: 38,220; common timestamps: 38,220; dropped 0/0
- First/last UTC: 2026-03-01T00:00 to 2026-03-31T23:59
- Checksums recorded in report (bid/ask SHA-256).
- **Limit:** Single month, baseline EMA/SMA-style strategy, not an ICT setup. One month is not enough to claim a durable edge. Results are points, not dollars; spread embedded via Bid/Ask.

---

## 8. Solved and unsolved problems

**Solved:**
- Independent Release verifier with checksum/size guards and atomic download.
- March 2026 backtest with SL-first, separate Bid/Ask, checksum guard, reproducibility.
- Ten-year workflow with dry-run default, reuse, per-month isolation, visible failures.
- Merge of PR #18 scripts into working branch without changing main.
- 91 tests passing.

**Unsolved:**
- Release verification for March–November 2026 (NOT VERIFIED) — needs `--confirm-download` and user consent.
- Root cause of GitHub Actions run #23 failure (all 2025-03..2026-11 monthly jobs failed; 2017 jobs reused release). Logs not downloaded; not guessed.
- Ten-year extraction (120 months) not run.
- Exact Release sizes and asset URLs not independently recorded (needs verifier run in CI or with token).
- `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` missing (blocker B1).
- No GitHub API access in this environment (no token/gh CLI) (blocker B2).

---

## 9. Previous decisions and reasons

- **Working branch only:** all changes go to `research/backtest-and-ten-year-pipeline-2026-12-09`; `main` is never modified; PRs are never merged. Reason: user mandate and data safety.
- **Reuse existing Releases:** never re-download a month that has a valid Release. Reason: bandwidth, reproducibility, no overwrite.
- **v2 preferred over v1** for months where both exist (2026-05..2026-11). Reason: v2 is the newer validated archive.
- **Dry-run default** for ten-year workflow. Reason: prevent accidental large downloads.
- **No synthetic data as real:** synthetic fixtures are test-only. Reason: avoid false market results.
- **Atomic rename on download** (temp + rename): never leave a partial file as valid.
- **SL-first intrabar:** when both SL and TP could hit in one bar, count SL. Reason: conservative bias.
- **Checkpoint skip of dependencies:** after restore, reinstall from lockfile. Reason: environment constraint.

---

## 10. Actions forbidden without explicit user consent

- Downloading real Release assets (requires `--confirm-download`).
- Running ten-year extraction with `run_extraction=true`.
- Publishing Releases (`publish_release=true`).
- Pushing to `main` or merging any PR.
- Deleting or overwriting raw data.
- Running real 10-year extraction.
- Claiming a month is PASS without QC + checksum verification.
- Storing secrets/tokens/credentials in any document or commit.

---

## 11. Exact next step

1. Obtain user consent for real Release verification (9 months, ~9 MB) and run `scripts/verify_xauusd_release_assets.py --confirm-download` in CI or with a token.
2. Download and inspect run #23 logs to confirm the root cause (requires Actions read access).
3. Run ten-year workflow as dry-run first (no download), review Step Summary.
4. Only after the above, with explicit consent, run extraction for months lacking valid Releases (after confirming via API).
5. For the 21-month backtest: verify 2025-03..2025-11 Releases first; then run `scripts/backtest_xauusd_range.py` on the full range.
6. Update this memory file and the daily report after each step; never mark work complete without verification.

---

## 12. Last update and evidence for each claim

| Claim | Evidence | Verified? |
|---|---|---|
| HEAD = 7fd99754e821456d4597fbe30ddf0594f5ee19a5 | `git rev-parse HEAD` + fetch | Yes |
| 91 tests, 0 fail, 0 error | `unittest discover` output | Yes |
| March 2026 backtest numbers | `backtest_march_2026_report.json` | Yes |
| March–Nov Releases NOT VERIFIED | No download performed; report status | Yes (by absence) |
| Run #23 root cause unknown | API steps empty; logs not downloaded | Reported, not verified |
| Release sizes ~9 MB total | Next-phase report estimate | Reported, not verified |
| GitHub Actions not run after changes | No workflow_dispatch recorded locally | Reported, not verified |
| Protocol file missing | HTTP 404 + filesystem search | Yes |
| GitHub API access absent | curl 404 on private repo; no token/gh | Yes |

---

## Blockers

- **B1:** `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` is referenced as mandatory but does not exist (404). Governing rules are taken from `docs/DATA_POLICY.md`, `docs/FREEBUFF_EXECUTION.md`, `docs/PROJECT_PLAN.md`, `docs/BACKTEST_AND_TEN_YEAR_EXECUTION.md`, `docs/FREEBUFF_INBOX_PROTOCOL.md` until the file is added. If the user has it elsewhere, it must be committed before it can be followed.
- **B2:** No GitHub token or `gh` CLI in this environment, so GitHub API queries (releases, Actions runs, logs) cannot be made. Use `cloud_git` for commit/push only. Verification of live GitHub state requires CI or a token saved as a project secret.
- **B3:** `pytest` not installed; tests run via `unittest`. Historical "pytest" references are not reproducible here.

---

## Daily auto-update status

See `docs/PROJECT_CONTEXT_RECOVERY.md` section 6 and the daily report. **No automated daily updater is active.** Recommended safe method: a scheduled Freebuff/ChatGPT run (or a GitHub Actions cron running a deterministic collector) that reads git state, Actions status, and reports, then updates `PROJECT_MEMORY.md` and `reports/daily/YYYY-MM-DD.md` without downloading data or merging. Activation requires user approval and a real scheduler; until then it is NOT active.

---

## Update 2026-12-09 (engine hardening)

- Hardened bundle validation (fail-closed), CSV ordering/OHLC/volume checks, max drawdown from zero equity, merged research range CSV+manifest outputs.
- Added tests; total 124 passing.
- Verified 2025-03..2025-11 Releases: NOT FOUND (9 months).
- 21-month backtest: NOT RUN (9 months unverified).
- Ten-year plan: 120 months; dry-run only.
- Code commit: `240faf4` on `research/backtest-and-ten-year-pipeline-2026-12-09`.


## Update 2026-12-09 (CI investigation)

- Expanded `.github/workflows/test-extraction.yml` in commit `c5c8044`: research/** push trigger, workflow_dispatch, scripts/tests/workflows path filters, YAML validation for one-year/ten-year workflows, and compileall.
- GitHub Actions PR runs #507 and #509 both failed before executing any step for Python 3.11 and 3.12. Job records have empty steps; log downloads return BlobNotFound. Root cause is UNKNOWN; this is not evidence that the unit tests failed.
- Run #507 failed-job retry also failed before steps. CI remains NOT GREEN.
- Detailed evidence: `reports/execution/2026-12-09-engine-hardening-report.md`.
- Report update commit: `d15f59f`; no merge, main change, download, extraction, or release publication.


## Update 2026-12-09 (ten-year dry-run verification)

- Branch verified: `research/backtest-and-ten-year-pipeline-2026-12-09` at HEAD `9016ccbdcacf94244bca7921049a979e4b911a89` (fetch + pull fast-forward; working tree clean).
- Workflow read directly from branch: `.github/workflows/xauusd-ten-year-extraction.yml` (dry-run default `true`; extract job gated by `inputs.dry_run != true && inputs.run_extraction == true`; publish gated by `inputs.publish_release == true`).
- Scripts called by the workflow read directly: `scripts/plan_xauusd_ten_year.py`, `scripts/diagnose_xauusd_session_rows.py`, `scripts/package_xauusd_month.py`, `scripts/package_xauusd_quarantine.py`, plus `market_sessions.py` and tests `test_market_sessions.py`, `test_month_package.py`, `test_xauusd_quarantine.py`.
- Exact dry-run command extracted from the workflow plan job:
  - `python -m unittest discover -s tests -v`
  - `python scripts/plan_xauusd_ten_year.py --start 2016-12-01 --end 2026-12-01`
  - (local environment has only `python3`; runner uses `python`. No command was invented.)
- Local dry-run executed (no download, extraction, data transfer, or Release publish):
  - `python3 -m unittest discover -s tests -p "test_*.py"` → `Ran 124 tests in 13.034s`, `OK` (0 failures, 0 errors).
  - `python3 scripts/plan_xauusd_ten_year.py --start 2016-12-01 --end 2026-12-01` → 120 months, first `2016-12` (2016-12-01 → 2017-01-01), last `2026-11` (2026-11-01 → 2026-12-01), 120 unique labels.
  - `python3 -m compileall -q scripts tests market_sessions.py` → exit 0.
  - YAML validation of all 6 workflow files → `YAML syntax OK` for each.
  - `python3 scripts/build_xauusd_ten_year_plan_report.py` → `wrote .../xauusd_ten_year_plan.json (120 months)`; report unchanged (all 120 months `NOT VERIFIED`, `verified_months=0`, `not_verified_months=120`).
- Month presence/absence check: the plan produces exactly 120 unique calendar months with no overlap or gap. The plan report marks every month `NOT VERIFIED` / `release_status = NOT VERIFIED IN THIS ENVIRONMENT`; no month is marked `PASS` or `VERIFIED`. Therefore a month lacking data is not mistakenly reported as PASS. The earlier 74 present / 46 absent metadata count was superseded by a live API audit recorded in `reports/data_quality/xauusd_ten_year_release_metadata_audit_2026-12-09.md`: 62 unique months with non-quarantine raw monthly Releases and 58 months without raw monthly Release metadata. All nine months 2025-03..2025-11 remain absent. This is metadata-only, not content QC.
- Python version: local `3.12.3`; workflow runners use `3.11` (ten-year) and `3.11`/`3.12` (test-extraction).
- No code or workflow defect was found in the dry-run. No fix was applied; no commit of code changes. Only this memory/report update is committed.
- Limitations: local `python` command is not available (only `python3`); CI remains blocked by the GitHub billing/spending limit (blocker B2); real extraction/publish still requires explicit consent; 9 months 2025-03..2025-11 remain NOT VERIFIED; 21-month backtest stays NOT RUN.
- No download, extraction, data transfer, or Release publish performed in this step.


## Correction 2026-12-09 — independent live Release metadata audit

- The earlier recorded `74 present / 46 absent` count was incorrect/outdated and is superseded.
- Connected GitHub API audit read both Releases pages (`per_page=100`): 111 total Release records.
- Excluding quarantine, session-only and yearly-derived Releases: 71 raw monthly v1/v2 Release records, representing 62 unique calendar months; 9 are additional version records for already represented months.
- All 71 raw Release records have an asset in uploaded state; total listed raw asset size 66,271,132 bytes. This does not validate archive contents or checksums.
- For the 120-month range 2016-12..2026-11: 62 months have raw monthly Release metadata; 58 do not.
- All nine 2025-03..2025-11 months remain without raw monthly Release metadata. The twelve months 2025-12..2026-11 have raw monthly Release metadata; their content still requires the applicable integrity/QC evidence.
- Detailed month lists and method: `reports/data_quality/xauusd_ten_year_release_metadata_audit_2026-12-09.md`.
- Freebuff's no-GitHub-API limitation applies to its runtime; the connected GitHub integration used for this audit could read Releases metadata.
- No asset download/extraction, publish, deletion, or main-branch change.


## Workflow defect found during live Release audit — v2 asset naming

- Live GitHub Release metadata showed the immutable v2 raw Releases for 2026-01 and 2026-02 use the legacy asset names `xauusd-YYYY-MM.tar.gz`, while the ten-year workflow previously searched only for `xauusd-YYYY-MM-v2.tar.gz`.
- This could cause the workflow to skip an existing v2 archive and fall back to v1, violating the intended v2-first reuse policy.
- Fixed in commit `9228300`: v2 lookup now checks the versioned filename first and then the legacy month-only filename; v1 lookup remains month-only.
- Added regression contract test in commit `458453e`: `test_v2_release_accepts_legacy_asset_name_before_v1_fallback`.
- Validation still pending in Freebuff: run the full unittest suite and compileall on the latest HEAD. GitHub Actions remains blocked by the previously confirmed billing limit. No Release assets were downloaded.


## GitHub Actions after v2 asset lookup fix

- Push of workflow fix commit `9228300` triggered test workflow run `48379933470` (#518) and ten-year workflow run `48379933543` (#27).
- Both runs concluded failure. Check runs `148574851427` (Python 3.11), `148574850550` (Python 3.12), and `148574850875` (ten-year plan) each report one annotation; all three jobs have zero steps.
- GitHub connector cannot retrieve annotation bodies or job logs (annotation endpoint not allowed; log download returns BlobNotFound). Therefore the failure cause for these new runs is **not yet confirmed**. Do not assume it is billing solely from prior runs.
- Freebuff must retrieve the exact annotation text and run the latest branch tests locally. No CI success is claimed.

## HEAD fa1628d verification (2026-12-09)

- Pulled branch `research/backtest-and-ten-year-pipeline-2026-12-09` to HEAD `fa1628d5a2425e8ff5b5d9c0f42bf722b051f09e`.
- Read workflow and contract test directly from HEAD: v2 Release lookup checks `xauusd-YYYY-MM-v2.tar.gz` first, then legacy `xauusd-YYYY-MM.tar.gz`; v1 lookup stays month-only.
- Local tests: `python3 -m unittest discover -s tests -p "test_*.py"` → `Ran 125 tests in 16.076s`, `OK` (Python 3.12.3).
- `python3 -m compileall -q scripts tests market_sessions.py` → exit code 0.
- YAML validation: all 6 workflow files passed (`YAML syntax OK`).
- Asset-name selection logic tested with synthetic JSON (no Release download):
  - both names present → `xauusd-2025-01-v2.tar.gz` selected.
  - only legacy in v2 → `xauusd-2025-01.tar.gz` selected.
  - neither present → empty string (invalid; not verified).
- GitHub Actions root cause confirmed via connected GitHub API:
  - Run 48379933470 (#518, `test-extraction.yml`): conclusion `failure`; jobs `unit-tests (3.11)` (check run 148574851427) and `unit-tests (3.12)` (check run 148574850550), both with zero steps and `runner_id` 0.
  - Run 48379933543 (#27, `xauusd-ten-year-extraction.yml`): conclusion `failure`; job `plan` (check run 148574850875) with zero steps and `runner_id` 0; `extract` job skipped.
  - All three check-run annotations (148574851427, 148574850550, 148574850875) carry the identical message: "The job was not started because recent account payments have failed or your spending limit needs to be increased. Please check the 'Billing & plans' section in your settings".
  - Cause: GitHub billing/spending limit, not a code or workflow defect. No CI success is claimed.
- No download, extraction, publish, deletion, main-branch change, or merge performed.


## Fail-closed month coverage guard for range backtests (2026-12-09)

- Code review found that `scripts/backtest_xauusd_range.py` could report `COMPLETED` when a requested multi-month interval contained only a subset of its calendar months. This was especially dangerous for the 21-month request: the verified 12-month subset (2025-12..2026-11) could be mistaken for a full 21-month run if passed as the input data.
- Added `expected_month_labels()` and `validate_month_coverage()`; the range backtest now stops before simulation unless every calendar month intersecting the requested half-open range is represented on both Bid and Ask sides. The JSON report records the month-presence summary.
- Added tests for exact month coverage, one-side missing month, and the concrete 21-month request supplied with only the 12-month subset.
- Commits: script `e27a9e8c17e2163f4ce36764c2bba7c7cddb5ffd`; tests `dfdcdf95df84d3e8ed8dec0d0945a29156bd7c09`.
- This guard checks month presence only; it does not replace strict per-month session coverage, checksum, Bid/Ask integrity, or archive QC.
- Test execution and compileall on the new HEAD are pending Freebuff. GitHub Actions remains blocked by the confirmed account billing/spending limit. Do not claim the new tests pass until they are executed.
- No market-data download, extraction, Release publication, deletion, main-branch change, or merge.


## HEAD 6dde328 verification — backtest month coverage (2026-12-09)

- Pulled branch `research/backtest-and-ten-year-pipeline-2026-12-09` to HEAD `6dde3283417b7ca999ea2d0abc1fcd3258a7c24f` (fast-forward from `2423a02`; working tree clean).
- Reviewed `scripts/backtest_xauusd_range.py` and `tests/test_backtest_xauusd_range.py` directly from HEAD.
- Three named tests run separately, all OK:
  - `test_exact_requested_months_pass` → ok
  - `test_missing_month_on_one_quote_side_fails` → ok
  - `test_21_month_request_rejects_only_12_month_subset` → ok
- Full suite: `python3 -m unittest discover -s tests -p "test_*.py"` → `Ran 128 tests in 25.346s`, `OK` (0 failures, 0 errors). Python 3.12.3.
- `python3 -m compileall -q scripts tests market_sessions.py` → exit code 0.
- Range gate verified end-to-end with synthetic data (no download): request 2025-03-01..2026-12-01 supplied with only 2025-12..2026-11 data stops at `validate_month_coverage` (before `make_signals`/simulation) and reports `expected=21 months 2025-03..2026-11; missing_bid=['2025-03'..'2025-11']; missing_ask=['2025-03'..'2025-11']`. CLI exit code 1.
- No code defect found; no source/test changes made in this step. Only documentation recorded here.
- File content SHA-256 (unchanged by this step): `scripts/backtest_xauusd_range.py` = `193a89357db15c2e740e4d8ec97ad97d0fc6ff344e1254c15482f678857c0d7d`; `tests/test_backtest_xauusd_range.py` = `9b496a389d8a65509b4adea60014c2eb532b690c0d1225b5e284f9a87f9b58a3`.
- 12-month backtest re-run feasibility: NOT POSSIBLE in this environment. Raw M1 Bid/Ask data for 2025-12..2026-11 is not present (only `data/xauusd/2025/01` sample and a 2026-12 partial snapshot exist; no bundles). The existing report `reports/backtests/xauusd_ema_baseline_2025-12_2026-11.json` (110 trades) cannot be regenerated without downloading Release assets, which requires explicit user consent. No download performed.
- GitHub Actions remains blocked by the billing/spending limit (blocker B2). No CI success claimed.
- No download, extraction, Release publish, data deletion, main-branch change, or merge performed.

## Update 2026-12-15 (Cloud Runner multi-market infrastructure audit)

- Branch: `infra/multi-market-cloud-runner-2026-12-15` (from `571f44c9`). No main change, no merge, no push yet.
- Read the missing protocol from GitHub branch `docs/assistant-global-work-protocol` (still absent from working branch).
- Reconciled: working branch tip == GitHub remote; `crypto/` (Nov 2026 verified dataset) is local-only; Deepnote crypto pilot scripts/tests/docs exist on `fix/crypto-kline-validation-2026-12-15` and `audit/extraction-readiness-2026-12-15`.
- Cloud Runner: /workspace 9p 21 GiB, 9.72 GiB free; ephemeral / 10 GiB; /dev/shm 2 GiB; RAM 8 GiB; 4 CPU; no swap; no expansion API; checkpoint cap 4 GiB.
- Capacity plan: 19.02 GiB payload, 24.72 GiB safe (30% headroom); preflight FAIL (disk). Crypto full history alone needs 12.74 GiB safe; blocked.
- Verified Nov 2026 crypto hashes again: 108/108 match, 0 mismatch.
- Added `scripts/multi_market_infra.py`, `scripts/cloud_runner_infra_audit.py`, `tests/test_multi_market_infra.py` (23 tests PASS). Fixed ms/us timestamp unit bug in `crypto/scripts/extract_core_month.py`.
- Reports: `reports/infrastructure/cloud_runner_audit_2026-12-15.json`, `reports/infrastructure/multi_market_capacity_plan_2026-12-15.json`, `reports/infrastructure/cloud_runner_infrastructure_audit_2026-12-15.md`.
- No data download/extraction started. XAUUSD/stock files untouched. No paid upgrade.

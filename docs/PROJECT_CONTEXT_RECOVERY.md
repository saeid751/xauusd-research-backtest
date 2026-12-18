# Project Context Recovery — XAUUSD Research Backtest

This document tells any new AI assistant or human contributor how to resume work on this repository without losing context or repeating work.

## Repository

- **Repository:** `saeid751/xauusd-research-backtest` (private)
- **Default working branch for this phase:** `research/backtest-and-ten-year-pipeline-2026-12-09`
- **Base main tip (do not change):** `e7001eb75fdbaa528ab8be14cdc34e6c14c269f5`

## Required reading order before any work

1. **Protocol (if present):** `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md`. **Note:** as of 2026-12-09 this file is NOT present in the repository (HTTP 404). If it is still missing, treat `docs/DATA_POLICY.md`, `docs/FREEBUFF_EXECUTION.md`, `docs/PROJECT_PLAN.md`, `docs/BACKTEST_AND_TEN_YEAR_EXECUTION.md`, and `docs/FREEBUFF_INBOX_PROTOCOL.md` as the governing constraints, and report the missing file. Do not invent the protocol.
2. **Project memory:** `PROJECT_MEMORY.md` (root). Read fully; it holds goal, branch/commit, data status, tests, backtest results, decisions, forbidden actions, blockers, next step.
3. **Latest daily report:** `reports/daily/YYYY-MM-DD.md` (newest date). Currently `reports/daily/2026-12-09.md`.
4. **Latest execution report:** `reports/execution/2026-12-09-next-phase-report.md`.
5. **Verified coverage audit:** `reports/data_quality/xauusd_verified_coverage_audit_2026-12-09.md`.
6. **Research hub status:** `research-hub/current-status.md`.

## Verify live state (do not assume)

- Run `git fetch` then compare `git rev-parse HEAD` with the SHA recorded in `PROJECT_MEMORY.md`.
- Check branches: `git branch -a`.
- Check uncommitted changes: `git status`.
- Re-run tests: `python3 -m unittest discover -s tests -p "test_*.py"` and compare count/result.
- Re-read `backtest_march_2026_report.json` if backtest numbers matter.
- Check that protected files are unchanged: no edits to `main`, no merged PRs, no deleted raw data.
- If GitHub API access exists (token/gh), also check Actions runs and Releases; record only what the API confirms.

## Do not repeat completed work

- Do not re-run downloads, re-extract, or re-verify data that is already PASS/verified.
- Do not re-create files that already exist and are correct.
- Do not re-run the March 2026 backtest unless the code or data changed.
- Do not claim success for anything not confirmed by command output.

## Forbidden without explicit user consent

- Downloading real Release assets (requires `--confirm-download`).
- Running ten-year extraction with `run_extraction=true`.
- Publishing Releases (`publish_release=true`).
- Pushing to `main` or merging any PR.
- Deleting or overwriting raw data.
- Storing secrets, tokens, or credentials in any document or commit.
- Presenting synthetic/test data as real market results.

## Before you stop

1. Update `PROJECT_MEMORY.md` with any new facts, decisions, or blockers (keep prior valid history).
2. Create or update `reports/daily/YYYY-MM-DD.md` for today.
3. Commit and push only on the working branch `research/backtest-and-ten-year-pipeline-2026-12-09`.
4. Report the new commit SHA and direct file links.
5. State clearly what is verified vs. reported-but-unverified.

## Safe daily auto-update (status: NOT ACTIVE)

Goal: keep `PROJECT_MEMORY.md` and the daily report current without downloading data or merging.

Candidate methods (in priority order):

1. **Scheduled Freebuff/ChatGPT run** (preferred if supported): a scheduled task that reads the repo, runs tests, checks git state and Actions status, and commits updates to the working branch. Requires real scheduler support in the environment; not available to this agent.
2. **GitHub Actions cron on the working branch** (deterministic only): a workflow with `on: schedule` that runs `git status`, tests, and a small collector script, then commits. Cannot reason or summarize like an LLM; suitable only for counts/SHAs. Must not run on `main` and must not download data.
3. **Manual nightly run** by the user invoking the assistant.

Requirements before activation:
- User approval.
- A real scheduler or cron trigger actually created and shown as active.
- The workflow/script must be read-only with respect to data and must never merge or touch `main`.

**As of 2026-12-09, no automated daily updater is active.** Do not claim otherwise. The blocker is the absence of a created, enabled scheduler in this environment.

## Authentication note

- No credentials are stored in this repository or in these documents.
- GitHub API access (releases, Actions, logs) requires a token or `gh` CLI, which is not present in this environment. Use `cloud_git` for commit/push only.
- If a token is needed, the user must save it as a project secret (`CONVEX_DEPLOY_KEY` is unrelated; for GitHub, save as an appropriate secret per the platform's secret settings). Never paste tokens into files or replies.
## Update 2026-12-09 (main mission)
New paths added:
- `scripts/backtest_xauusd_range.py` — generic range backtest (EMA baseline).
- `scripts/build_xauusd_research_range.py` — unified research range merge.
- `scripts/build_xauusd_ten_year_plan_report.py` — 120-month plan report generator.
- `reports/execution/xauusd_ten_year_plan.json` — 120-month plan report.
- `reports/data_quality/xauusd_21_month_coverage_audit.md` — 21-month coverage audit.

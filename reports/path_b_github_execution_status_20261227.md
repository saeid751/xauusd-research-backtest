# Path B runner diagnosis and execution status — 2026-12-27

## Prepared on isolated branch
- Branch: `research/path-b-clean-archive-20261227`
- Script: `scripts/path_b/run_path_b.py`
- Hosted workflow: `.github/workflows/path-b-clean-archive.yml`
- Minimal runner probe: `.github/workflows/path-b-runner-smoke.yml`
- Self-hosted fallback: `.github/workflows/path-b-self-hosted.yml`
- Setup guide: `docs/PATH_B_RUNNER_BLOCKER_AND_SELF_HOSTED_SETUP.md`
- Freebuff guide: `docs/PATH_B_FREEBUFF_RUN.md`

## Execution evidence
- Multiple hosted jobs failed before any step began.
- A minimal diagnostic workflow on `ubuntu-24.04` also failed in about 2 seconds.
- Its GitHub job record reports `runner_id=0`, empty `runner_name`, and `steps=[]`.
- GitHub Status reported Actions operational and no incident on Dec 27, 2026.
- This establishes that the current failure is before runner allocation, not a Python/dependency failure. For a private repository, account billing/budget/payment restriction is a plausible cause, but the exact job annotation could not be retrieved; therefore it is not asserted as confirmed.

## Alternative execution path
- A Windows x64 self-hosted workflow has been added. GitHub documents self-hosted runners as not consuming included GitHub-hosted compute.
- It will execute on the Freebuff Windows computer after that computer is registered as a repository runner and shown Online/Idle.
- No billing limit was raised and no paid action was taken.

## Data and scope
- The GitHub archive is Dukascopy `XAUUSD_RESEARCH_CLEAN_V2`, not LiteFinance.
- Manifest: 142 PASS months, 284 BID/ASK Parquet files, 5,192,118 rows per side.
- The script verifies manifest SHA-256 values before analysis and excludes 2025+ from discovery/event-study calculations.

## Current result
- No hosted runner has executed Path B; no motif report or artifact exists yet.
- The self-hosted workflow is committed but cannot start until a self-hosted runner is registered and online.
- No branch was merged into main.

## Corrected scope and latest retry (2026-12-27 15:40 UTC)
- User's instruction is to run Path B on the existing PASS-only XAUUSD archive in this repository. LiteFinance is explicitly out of scope.
- Exact input: `XAUUSD_BACKTEST_READY_2026-12-21/XAUUSD_RESEARCH_CLEAN_V2` on this branch.
- GitHub tree read-back: 16 year directories, 284 Parquet blobs, total 340,632,406 bytes. Manifest records 142 PASS months and 5,192,118 rows per side.
- Existing hosted run `52126317850` was retried once (attempt 2). The retry also failed before any step: job `161199552991`, `runner_id=0`, blank runner name, `steps=[]`. No Python process started and no data file was read by the workflow.
- Code review found an additional Plan B completeness gap: `run_path_b.py` creates motif/event-study CSV and JSON outputs from paired Mid close series, but does not yet create the previously specified separate Bid, Ask and Mid line-chart images or the Phase-2 chart inventory. Therefore a future successful runner allocation alone would not satisfy the full original Plan B deliverable; this code gap must be fixed before claiming Phase 2 complete.
- No LiteFinance inputs were used. No raw data changed. No changes were made to `main`.

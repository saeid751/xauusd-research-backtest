# Path B GitHub execution status — 2026-12-27

## Prepared
- Isolated branch: `research/path-b-clean-archive-20261227`
- Branch HEAD at report time: `2ea04937661d23ab1a821bf5bb155bd992501b83`
- Runner script: `scripts/path_b/run_path_b.py`
- Freebuff instructions: `docs/PATH_B_FREEBUFF_RUN.md`
- GitHub workflow: `.github/workflows/path-b-clean-archive.yml`
- Base archive branch: `storage/xauusd-backtest-ready-2026-12-21`

## Input archive facts
- Dataset: `XAUUSD_RESEARCH_CLEAN_V2` (Dukascopy, not LiteFinance)
- Manifest: 142 PASS months; 284 BID/ASK Parquet files; 5,192,118 rows per side.
- The 2025+ lockbox is excluded from motif discovery and event-study calculations.
- The script verifies the archive manifest SHA-256 values before analysis.

## Execution result
- Workflow run IDs attempted: `52125933150`, `52126021965`, `52126093330`, `52126119437`, `52126158864`, `52126234198`.
- All observed runs ended `failure` before any job step was reported as started (`steps` is null/empty); `logs_url` was null for the latest run.
- Therefore no self-test, data load, motif discovery, or report artifact has been confirmed as executed.
- The available evidence does not identify the underlying runner/startup failure. It is not evidence that the Python analysis code itself failed.

## LiteFinance transfer
- `data/litefinance_mt5/` still contains only its README in the inspected repository tree; no LiteFinance raw candle files are present.
- The script's `--upload-release` path creates a private-repository prerelease asset and embeds a SHA-256 manifest. It requires `GH_TOKEN`/`GITHUB_TOKEN` with Contents: write, or an authenticated `gh` CLI.
- No LiteFinance release asset has been uploaded by this run.

## Remaining blockers
1. GitHub Actions runner startup must become available; rerunning the same failed workflow is not useful while jobs still start with zero steps.
2. Freebuff must run the script against the actual local LiteFinance export and have GitHub write authentication.
3. If MT5 timestamps are naive, the broker-server timezone must be supplied explicitly with `--source-tz`; the script deliberately does not guess it.

## Interpretation
This branch contains prepared code and workflow only. It is not a completed Path B run and does not establish a profitable setup.
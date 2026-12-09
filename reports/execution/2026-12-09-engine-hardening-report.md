# XAUUSD Engine Hardening Report — 2026-12-09

## Commit

- Branch: `research/backtest-and-ten-year-pipeline-2026-12-09`
- Code commit SHA: `240faf4`
- Base main tip (unchanged): `e7001eb75fdbaa528ab8be14cdc34e6c14c269f5`

## Issues found and fixed

1. Bundle validation in `scripts/backtest_xauusd_range.py` was optional and errors were swallowed. Fixed: verification is now mandatory and fail-closed; missing/invalid manifest, wrong checksum/size, bad member names, path traversal, unexpected files, non-QC_PASSED or non-research-eligible bundles stop the run.
2. CSV parsing silently sorted unsorted input. Fixed: unsorted timestamps now raise a clear error; duplicate timestamps, non-numeric/non-finite OHLC, non-positive prices, negative/invalid volume, and invalid OHLC geometry are rejected. Bid and Ask are validated independently. Dropped counts and time gaps are recorded in JSON.
3. Maximum drawdown in `scripts/backtest_xauusd_ema_baseline.py` started from the first equity value. Fixed: equity now starts from zero, so a first trade of -1R reports -1R drawdown.
4. Unified research range only produced JSON. Fixed: `scripts/build_xauusd_research_range.py` now writes merged Bid/Ask CSV (UTC timestamps, OHLCV), a manifest with output SHA-256, per-source checksums, conflict reporting, and output usable by `backtest_xauusd_range.py`.

## New tests and total count

- Added tests: fail-closed bundle validation, wrong checksum, missing manifest, not-verified status, unsorted timestamps, invalid OHLC geometry, non-positive price, negative volume, max drawdown from zero, exact drawdown sequence, merged output usable in backtest.
- Command: `python3 -m unittest discover -s tests -p "test_*.py"`
- Result: `Ran 124 tests in 19.530s` — `OK` (0 failures, 0 errors).

## Dry-run result (10-year pipeline)

- Plan report: `reports/execution/xauusd_ten_year_plan.json` — exactly 120 months.
- Extraction not run (`run_extraction=false`); publish disabled (`publish_release=false`).
- No download or publish performed.

## Real Release status for 2025-03..2025-11

- Verified via GitHub Releases API (metadata only, no download).
- Result: 9 months `NOT FOUND` / `NOT VERIFIED`. No raw monthly Release or valid Bid+Ask asset exists.
- Session-only and yearly releases are not substitutes.
- Report: `reports/data_quality/xauusd_2025_03_11_release_verification.md`

## Backtest results

- 12-month existing result preserved: 110 trades, expectancy -0.2091R, PF 0.716, net -23R, max DD reported -38R (`reports/backtests/xauusd_ema_baseline_2025-12_2026-11.json`).
- March 2026 new-engine result remains separate: 14 trades (new engine) vs 158 trades (old engine). Strategy and engine differences are documented; results are not merged.
- 21-month backtest: `NOT RUN` (9 months not verified). Unverified months are not silently dropped.

## Readiness

- 21-month backtest: not ready until all 21 months PASS.
- Merge/10-year pipeline: dry-run and plan verified; real extraction requires explicit consent.
- Merged research range output: implemented and tested for direct use in range backtest.

## File links

- `scripts/backtest_xauusd_range.py`
- `scripts/backtest_xauusd_ema_baseline.py`
- `scripts/build_xauusd_research_range.py`
- `scripts/package_xauusd_month.py`
- `reports/data_quality/xauusd_2025_03_11_release_verification.md`
- `reports/execution/xauusd_ten_year_plan.json`
- `tests/test_backtest_xauusd_range.py`
- `tests/test_build_xauusd_research_range.py`
- `tests/test_backtest_and_ten_year_plan.py`
PYEOF
echo done

## CI follow-up (2026-12-09)

- The initial PR workflow run #507 (commit `29c453b`) failed for both Python 3.11 and 3.12 before any step started: GitHub job records had empty `steps`, `runner_id=0`, and the job-log download endpoint returned `BlobNotFound`. This does **not** establish a Python test failure; the runner/startup cause is not exposed by the available logs.
- Retried failed jobs once; the retry failed again with empty steps and no retrievable logs.
- Expanded `.github/workflows/test-extraction.yml` in commit `c5c8044`: added `research/**` push coverage, `workflow_dispatch`, project-wide script/test/workflow path filters, workflow YAML validation for the one-year and ten-year workflows, and Python compileall.
- PR run #509 for `c5c8044` also failed before any steps; no job logs were available. CI is therefore still BLOCKED/FAILED pending a runner-level diagnosis. Do not mark CI green based on local unittest results.
- No main-branch change, merge, data download, extraction, or Release publication was performed.

- Additional API evidence for run #509: the two matrix check-runs report `annotations_count=1` each (Python 3.11 check `148552474507`, Python 3.12 check `148552478742`). The available connector cannot fetch the annotations subresource, so the annotation text remains to be retrieved from Freebuff/GitHub Checks before assigning a root cause.

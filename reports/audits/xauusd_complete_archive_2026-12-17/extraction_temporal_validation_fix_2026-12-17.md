# XAUUSD extraction temporal-validation fix — 2026-12-17

## Scope and safety

- Branch: `fix/xauusd-extraction-temporal-validation-2026-12-17`
- Base: `research/xauusd-complete-archive-audit-2026-12-17` at `8fb65d7e658dd5754b2a6f18cf073c5fd750978a`
- No raw market-data files were changed, downloaded, repaired, deleted or replaced.
- No changes were made to `main`.
- This is a code and regression-test change only. It is not a certification of the existing historical archive.

## Implemented changes

1. `scripts/download_xauusd.py` now explicitly passes Dukascopy-node `--retry-on-empty`, separately from the existing retry and rate-limit options.
2. Monthly CSV validation now compares observed timestamps with the DST-aware expected XAUUSD M1 session calendar and blocks:
   - expected-session coverage below 99.5%;
   - any consecutive missing expected-session run longer than 10 minutes;
   - unclassified non-flat or positive-volume observations outside the modeled session;
   - requested windows before 2011-04-10, for which the current session model is not certified.
3. An invalid existing canonical raw month is no longer silently re-downloaded/replaced by the normal path. It is left untouched and the extraction fails closed. Replacement requires the explicit `--force-download` path.
4. When both sides are available, BID/ASK timestamp overlap is measured independently against each side; overlap below 99.99% or any negative Ask-minus-Bid close spread blocks strict quality status.
5. `docs/DATA_POLICY.md` now states that these gates are enforced and clarifies the pre-launch calendar limitation.

## Regression tests added

The extraction test module now contains 25 test methods in total, including cases for:
- complete expected-session coverage;
- an 11-minute missing run in an otherwise valid non-empty CSV;
- coverage below 99.5% with isolated missing minutes;
- pre-launch calendar status;
- empty-response retry flag;
- preservation of invalid existing raw bytes unless force replacement is explicitly requested;
- BID/ASK overlap threshold and negative spread;
- unclassified out-of-session rows versus a documented maintenance-break print.

## CI execution evidence

Workflow: `Extraction regression tests`  
Workflow file: `.github/workflows/test-extraction.yml`  
Run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/49991287717

The workflow was triggered by the code/test commits. Both Python matrix jobs terminated as failures before executing any workflow step: the GitHub job-step API returned an empty step list for both jobs. A retry (attempt 2) was also requested and completed as failure. The job-step API returned an empty step list for both jobs on the retry as well. After manual source review found and corrected literal escaped-newline characters in the new Python import/signature (commit `8989ab8f5bb502a085514ffab28fe41f6fb51ec8`), a fresh workflow run `49991472706` and its retry (attempt 2) also failed before any step; both matrix jobs again had empty step lists. The subsequent final regression expansion (25 tests, including preservation of documented zero-volume flat closure candles) triggered run `49991677039`; attempt 1 failed with both jobs exposing empty step lists, and attempt 2 also completed as failure; the step API returned zero steps for both Python jobs. Thus repeated attempts still produced no code/test execution evidence. No test output or successful runner execution was obtained. Therefore **CI is NOT PASS**, and the added tests have not been executed by GitHub Actions. The failure cannot be attributed to the code without a runner log; it appears to be a job-start/runner-level failure, but that diagnosis remains provisional.

## Current decision

- Implementation committed on an isolated branch: YES.
- Raw-data integrity preserved by scope: YES (no raw-data operation was performed).
- Main branch unchanged: YES.
- Tests authored: YES (25 test methods in `tests/test_extraction_logic.py`).
- Tests executed successfully: NO — runner did not execute steps.
- Existing XAUUSD archive certified/backtest-ready: NO.
- Merge to main: NOT performed.

## Required next validation

Obtain a functioning GitHub Actions runner (or run the same suite in the project's authorized local/Freebuff environment), then execute:
- `python -m compileall -q scripts tests market_sessions.py`
- `python -m unittest tests.test_extraction_logic -v`
- `python -m unittest discover -s tests -v`

Do not promote this branch or use it to certify/rebuild the existing archive until those checks pass. The current archive's known temporal gaps and pre-launch provenance remain separate audit blockers.

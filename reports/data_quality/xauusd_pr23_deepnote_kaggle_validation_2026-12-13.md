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

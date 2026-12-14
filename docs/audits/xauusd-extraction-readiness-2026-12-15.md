# XAUUSD extraction and backtest-readiness audit — 2026-12-15

## Scope
This is an extraction / raw-data integrity / backtest-readiness audit only. No ICT or other strategy discovery is performed here. No new historical data was downloaded in this audit.

Audit branch: `audit/extraction-readiness-2026-12-15`  
Baseline branch: `fix/xauusd-candle-gap-root-cause-2026-12-12`  
Baseline commit: `21f7e5e8517bf2853e8936f58b74ee0b33142bc9`

## 1. Canonical raw archive inventory

The Git tree at the baseline commit was enumerated recursively:
- `data/output/xauusd_all/`: 697 files.
- Completed monthly M1 CSVs: 566 (283 BID + 283 ASK).
- Explicit partial December 2026 CSVs: 2.
- Derived Parquet files in this GitHub archive path: 0.
- Full-month range: 2003-05 through 2026-11.
- Manifest: 283 unique month entries; 283 marked QC PASS.
- Manifest row counts: 10,364,649 BID and 10,364,649 ASK.
- The 21-month subset 2025-03 through 2026-11 is present and all 21 entries have `in_21m_range=true` and `QC=PASS`.

The committed `data/output/xauusd_all/final_report.md` (validation run 2026-12-10) reports a fresh SHA-256 pass over all 566 full-month CSVs against the manifest and the two partial files against their partial-file hashes. That is a recorded report claim; this audit independently re-enumerated the Git tree and reconciled the manifest counts, but did not re-download all 568 CSVs to recompute their bytes.

Important correction to stale workspace notes: the current branch manifest contains all 21 months from 2025-03 through 2026-11. Older notes that described nine missing months are stale relative to this manifest.

## 2. Calendar and expected-open gap audit — V18 final

The V18 report is read-only (`raw_archive_modified=false`). Its source manifest is byte-identical to the current GitHub branch manifest (Git blob SHA `3f4b9f95482da5ac1f3b7ce5686cc99146c4cf1f`). The report used the same `market_sessions.py` blob SHA `4ed3ea89272b769f873301513bb63c73dc099f7e` and the same calendar-audit script blob SHA `1fbb377d96ef7614da73d55e6c53cba3ced9b80f` as this branch.

| Window | Expected-open M1 missing minutes, each side | Runs | Verdict |
|---|---:|---:|---|
| Full archive 2003-05..2026-11 | 702 | 98 | BLOCKED |
| Development 2016..2022 | 139 | 78 | BLOCKED |
| Validation 2023..2024 | 57 | 4 | BLOCKED |
| Lockbox 2025..2026 | 0 | 0 | PASS |

Additional V18 evidence, per side:
- Full archive: 1,632 total gap runs; 889 unverified runs; 826,937 unverified minutes; zero duplicates; ordered timestamps; BID/ASK gap lists identical.
- Development: 371 gap runs; 78 unverified runs; 126,799 unverified minutes.
- Validation: 109 gap runs; 4 unverified runs; 57 unverified minutes.
- Lockbox: 102 gap runs, all classified; zero unverified runs/minutes.

The full archive's unverified total includes the pre-live-product period. The current documented live-product session model begins at 2011-04-10 22:00 UTC; the 2003–2011 intraday session/provenance regime remains unverified and must not be certified by extrapolating the modern schedule.

Three dated closure conflicts remain `BLOCKED_CONFLICT`:
1. `dukascopy-xauusd-good-friday-2012`
2. `dukascopy-xauusd-christmas-2012`
3. `dukascopy-xauusd-new-year-2013`

The override file records active raw candles inside the published closure windows. For Good Friday 2012 it records 1,258 BID and 1,258 ASK rows inside the official closure, including non-flat and non-zero-volume observations. Christmas 2012 records 28 rows, 20 non-flat. New Year 2013 records 1,498 rows, including 26 non-flat/non-zero-volume rows. Preserve raw files; do not silently delete, rewrite, or forward-fill them. These windows must remain excluded from derived research bars while feed provenance is reconciled.

Machine-readable V18 summary: `reports/validation/xauusd_calendar_evidence_v18_summary.json`.  
Full report reference: Kaggle dataset `kbpl751/xauusd-historical-archive-20261210`, file `reports/kaggle_v18/xauusd_calendar_evidence_v18.json`, 3,591,491 bytes, SHA-256 `ee21b50398c9926fbc3944ce9e5e609c7f90659811cf21d9bf282c303f89af0f`.

## 3. Derived timeframe readiness

The GitHub archive currently contains M1 CSV source files but no Parquet outputs in `data/output/xauusd_all/`. The 2026-12-10 final report documents resampling smoke tests on representative months across M5/M15/H1/H4/D1/W1; it does not prove a full 283-month derived build. A full derived build must remain blocked until the raw/calendar gate passes for the chosen research window. After build, verify output manifests, hashes, row counts, completeness flags, and independent read-back.

## 4. Code audit findings

### Fixed on this audit branch
- `scripts/download_xauusd.py::validate_csv_file` previously checked numeric epoch-ms timestamps, ordering, duplicates, range, OHLC, and volume, but did not require minute alignment.
- A synthetic 10,000-row M1 CSV with every timestamp offset by 30 seconds passed the old validator (`valid=True`). This was reproduced in Deepnote without network access.
- Added a minute-alignment rejection check using pandas `Series.dt.floor("min")`; added positive and negative regression tests.
- Corrected a contradictory Good Friday test: 2014-04-17..20 has a dated Dukascopy closure entry in `data/calendar/xauusd_documented_overrides.json`; the old test incorrectly asserted that no dated entry existed. The test now checks the 2014 dated closure and separately checks that 2027 Good Friday is not assumed closed without dated evidence.
- Added a 900-second per-month-side CLI timeout. `TimeoutExpired` is caught; partial CSV outputs are quarantined with exit code 124, SHA-256, and captured stdout/stderr. Tests verify the timeout argument and partial-output quarantine.
- Deepnote's filesystem did not support hard links in the crypto pilot; that finding is retained in the crypto report. It does not change the gold downloader's publication method.

### Remaining hardening items
1. The downloader's `validate_new_download` records expected-session coverage as a diagnostic and explicitly defers the gap gate to the read-only archive audit. The downloader's `--strict` option only fails on failed/missing/explicit-NO_DATA months; it is not a complete archive certification. A separate orchestrator must require both raw archive audit and calendar-evidence audit PASS before issuing `BACKTEST_READY`.
2. `validate_csv_file` is an early file gate; the independent raw archive audit and calendar gate remain mandatory. A row-count floor is not proof of expected-session coverage.
3. The timeframe builder records source hashes but the build must be preceded by a raw audit that reconciles each source file to the canonical manifest; builder output alone must not certify the source archive.
4. The 900-second timeout is unit-tested with a simulated stalled subprocess. Process-tree termination for any child spawned by `npx` has not been independently verified.
5. The Dukascopy feed is an OTC provider feed and is not guaranteed to match LiteFinance execution prices. Preserve provider identity and Bid/Ask; broker-feed representativeness is a separate later validation.

## 5. Regression test status

The audit branch includes:
- a corrected dated-closure regression test;
- a raw M1 minute-alignment validation check;
- positive and negative regression cases for the new alignment rule.

Final CI-equivalent Deepnote regression run:
- Run ID: `16d7d13c-548a-4930-9caf-c5c980e80495`
- Status: `success`
- Runtime: Python 3.12.16; pandas 2.2.3; NumPy 1.26.4; requests 2.34.2; PyArrow 24.0.0.
- Compiled: 17 source modules.
- Primary suite: 130 tests, PASS.
- Auxiliary QA suite: 66 tests, PASS.
- Total: 196 tests, PASS.

The first implementation of the minute-alignment check used `Series.floor` instead of `Series.dt.floor`; the regression run caught six errors and the implementation was corrected. The first timeout/quarantine implementation is covered by two additional tests. The deliberately second-offset 10,000-row M1 fixture that passed the old validator is now rejected.

GitHub Actions has not yet been triggered for the `audit/**` branch because the current workflow's push filters include `main`, `fix/**`, and `research/**`; no PR was created. The Deepnote run above executed the same two unittest suites and compiled the source modules. A previous PR runner-startup failure with no job steps is not treated as a code-test result.

## 6. Backtest-readiness decision

**NOT BACKTEST READY for full development/validation history.** The 2025-2026 lockbox calendar gate passes, but Dev and Validation still have 196 expected-open missing minutes per side combined (139 + 57), plus the full archive's pre-launch regime and three closure conflicts. Do not start strategy research from this archive until the selected research window passes the independent gates and the derived timeframe outputs are rebuilt and read-back verified.

## 7. Next required actions
1. Reconcile the 702 expected-open missing M1 minutes and the three 2012 closure conflicts using dated provider evidence and independent feed evidence.
2. Keep 2003–2011 explicitly unverified unless historical session/provenance evidence is obtained; otherwise exclude it from certified research windows.
3. Add bounded CLI timeout and safe partial-output quarantine.
4. Integrate raw-file audit + calendar-evidence audit into a single readiness gate.
5. Run the full derived timeframe build only after the selected window passes.
6. Verify all derived Parquet files from a fresh process against their output manifest.
7. Only then mark the exact date range and source as `BACKTEST_READY`.

No raw data was deleted, overwritten, re-downloaded, or transferred during this audit. No merge to `main` was performed.

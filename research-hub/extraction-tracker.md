# XAUUSD Extraction Tracker

**Track:** A — historical candle acquisition and data quality  
**Status:** DATA_PARTIAL / RAW_M1_AUDIT_PENDING  
**Reference branch:** `research/pd00-foundation`  
**Updated:** 2026-12-08

## Verified repository state
- The repository is private; default branch is `main`.
- The existing read-only raw archive auditor is `scripts/audit_raw_m1_archive.py`.
- Its documented command is `python scripts/audit_raw_m1_archive.py`.
- It writes only `reports/data_quality/full_archive_audit.json` and `full_archive_audit.md`; it does not download or alter raw CSVs.
- The current-status hub reports historical coverage as incomplete and says the actual workspace archive has not yet been re-audited by this script.
- A previous report described 435,666 Bid rows, 435,667 Ask rows, and sparse coverage from 2003-05-05 through 2026-12-04. These are reported figures pending reproducible audit, not a count of complete months.
- A separate earlier extraction report said approximately one year had been extracted, January 2025 was valid with 30,197 rows per side, and two other months needed repair. Their exact identities are not established by the current repository evidence.
- The 19 Bid + 19 Ask files previously reported are file counts, not proof of 19 complete months.

## Immediate gate A-01 — inventory only
1. Confirm the existing Freebuff workspace and repository checkout are available.
2. Run `python scripts/audit_raw_m1_archive.py --root <workspace-root>` once.
3. Preserve the two generated reports and complete stdout.
4. Extract monthly Bid/Ask row counts, unique timestamps, duplicate/conflict counts, file hashes, and Bid-only/Ask-only timestamps.
5. Produce a month matrix with statuses: `COMPLETE_CANDIDATE`, `PARTIAL`, `MISSING`, `NO_DATA_REVIEW`, `NOT_YET_AUDITED`.
6. Do not start a downloader until exact missing/partial month windows are identified and the existing file naming/layout is reconciled.

## Download safety
- Never re-download a month that has a verified valid raw file.
- Never overwrite raw files in place. Download into a temporary directory, validate, then promote only the exact approved missing month.
- Use Dukascopy `xauusd`, M1, Bid and Ask separately, UTC, one calendar month per request, end-exclusive.
- Pin `dukascopy-node@1.52.0`; record the exact CLI, exit code, output, byte count, row count, first/last timestamp, SHA-256, and source M1 count.
- A nonzero CLI exit with a partial CSV is failure, not success. Empty windows must be explicitly classified.
- Do not use the regressed `main` downloader version with blob SHA `ddf4e008d38e869479eb4cdab26fb0ed3da79212` for extraction. The archived known-good candidate has SHA `9986ceacd84499c4242be4fe0d070155f7470acd`; review its remaining limitations before execution.
- No full-range extraction, package installation, or other heavy operation without explicit user approval.

## Completion gates
- Raw M1: timestamp, OHLC, duplicate/conflict, ordering, Bid/Ask anti-join, monthly coverage, hashes.
- Session-aware gap classification: separate market closures from unexplained gaps.
- Derived M5/M15/H1/H4/D1/W1: verify boundaries, source counts, partial bars, and parity with M1.
- Parquet/raw reconciliation.
- Archive manifest and immutable checksums.
- Only then mark `DATA_AUDITED`.

## Stage log
| Stage | Status | Evidence |
|---|---|---|
| Existing raw inventory | PENDING | Run audit against actual Freebuff workspace |
| Identify exact incomplete months | PENDING | Monthly audit output required |
| Repair only missing/partial months | BLOCKED | Await inventory and explicit extraction approval |
| Full historical backfill | NOT_STARTED | Range must be based on audited month matrix |
| Derived timeframe audit | NOT_STARTED | Requires raw M1 gate |
| Archive certification | NOT_STARTED | Requires all prior gates |

## Required stage report
Every stage must append: date/time UTC, branch and commit, script SHA, command, environment versions, input hashes, output paths/hashes, counts, warnings/errors, decision, and next gate.

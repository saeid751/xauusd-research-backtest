> **SUPERSEDED — NOT A CURRENT BACKTEST-CERTIFICATION RESULT (2026-12-12).**  
> This report reflects an earlier session-calendar and gap-classification model. Its “13/13 PASS” and “0 unexplained gaps” verdict must not be used as current archive approval. The later PR #23 full-history Kaggle audit (v5/v6) found **4,952 expected-open missing M1 minutes per side** across 283 months and retained the archive status **BLOCKED**; v6 also predates the current volume-semantics policy, so a current-policy full-history v7 audit is still required. Use [the current PR #23 QA report](xauusd_candle_gap_repair_implementation_qa_2026-12-12.md) as the controlling status record. Raw data was not changed by this documentation correction.

---

# XAUUSD M1 archive - data verification report

Date: 2026-12-12 (UTC)
Archive: `data/output/xauusd_all/`
Mode: read-only. No extraction, no download, no re-download, no rewrite, no synthetic candle.

## Scope

- 566 monthly M1 CSV files: 283 BID + 283 ASK, `2003-05` to `2026-11`.
- 10,364,649 rows per side.
- December 2026 is audited separately and stays `PARTIAL`.

## Control results

| # | Control | Result | Evidence |
|---|---------|--------|----------|
| 1 | SHA-256 matches manifest and file_hashes | PASS | 0 mismatching files of 566 |
| 2 | Row count matches manifest | PASS | 0 mismatching files |
| 3 | First and last timestamp match manifest | PASS | 0 mismatching files |
| 4 | No duplicate timestamp | PASS | 0 duplicates in 10,364,649 rows per side |
| 5 | Timestamps strictly increasing | PASS | 0 unordered files |
| 6 | OHLCV geometry and positive prices | PASS | 0 geometry errors |
| 7 | BID and ASK timestamp sets identical | PASS | 283 of 283 months, 0 BID-only, 0 ASK-only |
| 8 | Non-negative BID/ASK spread | PASS | 0 rows with ask < bid |
| 9 | No duplicate timestamp across months | PASS | BID=0, ASK=0 |
| 10 | Out-of-session rows are documented closures | PASS | 1,986,877 rows per side; all but 1 are flat zero-volume closure prints |
| 11 | Every missing-minute run matches a closure or holiday | PASS | 1,632 gap runs per side, 0 unexplained |
| 12 | BID and ASK gap lists identical | PASS | same runs, same minutes |
| 13 | Month coverage 2003-05 to 2026-11 | PASS | 283 months, no hole |

Overall: **PASS** (13 of 13).

## Missing minutes

Session-calendar missing minutes are 13,910 per side, identical for BID and ASK.
There is no 4,722 versus 5,404 difference in this archive: both sides hold the same
timestamps and the same 1,632 gaps. That earlier pair came from a different source set.

Gap classes (identical for both sides):

| Class | Runs | Minutes |
|-------|------|---------|
| Weekend closure | 1,211 | 1,969,227 |
| Holiday closure | 21 | 61,764 |
| Intraday break | 391 | 1,734 |
| Session edge | 9 | 2,465 |
| Unexplained | 0 | 0 |

Holiday evidence: US federal holidays, Good Friday, 24/26 December, 31 December, 2 January.
The provider weekly open/close time changed over 2003-2026, so a fixed New York
session calendar alone leaves 506 runs open. Day-level evidence closes all of them.

## Known source artefacts

- `2014-04-20 21:59 UTC` BID and ASK: one print one minute before the Easter Monday
  reopen, flat OHLC, volume 0.0004. Provider reopen print.
- 2,357,095 rows per side are flat price with zero volume, all inside closed or
  boundary windows. They stay in the source and are excluded from research bars.

## December 2026 (PARTIAL)

| Side | Rows | SHA-256 (first 16) | Result |
|------|------|--------------------|--------|
| BID | 12,581 | 78260e50f4099301 | PASS |
| ASK | 12,586 | c56cd6705d1a4fa5 | PASS |

ASK has 5 timestamps that BID does not have. The month keeps the PARTIAL label.

## Evidence and tests

- Full audit JSON and gap reconciliation JSON are in `reports/data_quality/` on branch
  `research/combined-10y-21m-backtest-2026-12-10` (commit 4980b9e).
- Scripts: `scripts/audit_xauusd_flat_data_quality.py`, `scripts/reconcile_xauusd_m1_gaps.py`.
- Tests: `pytest tests/test_audit_raw_m1_archive.py tests/test_audit_xauusd_flat_archive.py tests/test_archive_coverage_gate.py` -> 11 passed.

No storage change was made in this step.

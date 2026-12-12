# XAUUSD M1 archive - data verification report

Date: 2026-12-12 (UTC)
Branch: `research/combined-10y-21m-backtest-2026-12-10` (PR #23 work)
Archive: `data/output/xauusd_all/`
Mode: read-only. No extraction, no download, no re-download, no rewrite, no synthetic candle.

## Scope

- 566 monthly M1 CSV files: 283 BID + 283 ASK, `2003-05` to `2026-11`.
- 10,364,649 rows per side.
- December 2026 audited separately and kept `PARTIAL`.

## Control results

| # | Control | Result | Evidence |
|---|---------|--------|----------|
| 1 | SHA-256 matches `manifest.json` and `file_hashes.json` | PASS | 0 mismatching files of 566 |
| 2 | Row count matches manifest | PASS | 0 mismatching files |
| 3 | First and last timestamp match manifest | PASS | 0 mismatching files |
| 4 | No duplicate timestamp | PASS | 0 duplicates in 10,364,649 rows per side |
| 5 | Timestamps strictly increasing | PASS | 0 unordered files |
| 6 | OHLCV geometry, positive prices, no NaN, volume >= 0 | PASS | 0 geometry errors: high >= max(open,close), low <= min(open,close), high >= low |
| 7 | BID and ASK timestamp sets identical | PASS | 283 of 283 months; 0 BID-only, 0 ASK-only timestamps |
| 8 | Non-negative BID/ASK spread | PASS | 0 rows with ask < bid on open/high/low/close |
| 9 | No duplicate timestamp across month files | PASS | BID=0, ASK=0 |
| 10 | Rows outside the session calendar are documented closures | PASS | 1,986,877 rows per side outside regular hours; all but 1 are provider flat/zero-volume closure prints |
| 11 | Every missing-minute run matches a closure or holiday | PASS | 1,632 gap runs per side; 0 unexplained runs, 0 unexplained minutes |
| 12 | BID and ASK gap lists identical | PASS | Same run count, same start/end, same minute totals |
| 13 | Month coverage 2003-05 to 2026-11 | PASS | 283 months, no hole |

Overall: **PASS** (13 of 13 controls).

## Missing-minute reconciliation

Session-calendar missing minutes are identical on both sides: 13,910 per side.
There is no 4,722 versus 5,404 difference in this archive. The two sides hold the
same 10,364,649 timestamps and the same 1,632 gaps. Any earlier 4,722/5,404 pair
came from a different source set, not from these 566 files.

Gap runs by evidence class (identical for BID and ASK):

| Class | Runs | Minutes | Evidence used |
|-------|------|---------|---------------|
| Weekend closure | 1,211 | 1,969,227 | fully covered days are Saturday or Sunday |
| Holiday closure | 21 | 61,764 | covered weekday is a known holiday: US federal holiday, Good Friday, 24/26 December, 31 December, 2 January |
| Intraday break | 391 | 1,734 | gap of 120 minutes or less inside one trading day |
| Session edge | 9 | 2,465 | provider open/close time changed over 2003-2026 |
| Unexplained | 0 | 0 | none |

The provider's weekly open and close times changed across 23 years, so the fixed
New York session calendar alone leaves 506 runs unclassified. Day-level evidence
closes every one of them.

## Known source artefacts (no action taken)

- `2014-04-20 21:59 UTC` (BID and ASK): one print one minute before the Easter
  Monday reopen. Flat OHLC, volume 0.0004. Provider reopen reseed print.
- 2,357,095 rows per side are flat price with zero volume, all inside closed or
  boundary windows. They stay in the source and must be excluded from research
  bars. They are not filled candles added by this project.

## December 2026 (PARTIAL)

| Side | Rows | SHA-256 (first 16) | Result |
|------|------|--------------------|--------|
| BID | 12,581 | `78260e50f4099301` | PASS |
| ASK | 12,586 | `c56cd6705d1a4fa5` | PASS |

ASK has 5 timestamps that BID does not have. The month keeps the `PARTIAL` label.

## Reference hashes

- `XAUUSD_2003-05_M1_BID.csv` = `21e04de50b8f63ca6bb4005839ef9f0ead339a33d3641f955993d0ab673f3de3`
- `XAUUSD_2026-11_M1_BID.csv` = `bbc9891e5bf5412e...` (full value in the JSON report)

## Evidence files

- `reports/data_quality/xauusd_flat_m1_quality_audit_final.json` - full per-file audit, 566 files.
- `reports/data_quality/xauusd_flat_m1_gap_reconciliation.json` - all 1,632 gaps per side with classification.
- `scripts/audit_xauusd_flat_data_quality.py` - audit script, read-only.
- `scripts/reconcile_xauusd_m1_gaps.py` - gap reconciliation script, read-only.

## Tests

`pytest tests/test_audit_raw_m1_archive.py tests/test_audit_xauusd_flat_archive.py tests/test_archive_coverage_gate.py`
-> 11 passed, 1 warning.

## Storage status

No storage change was made in this step. The Kaggle dataset
`kbpl751/xauusd-historical-archive-20261210` is private and currently at
version 3 (1,254,707,403 bytes), built before this verification.

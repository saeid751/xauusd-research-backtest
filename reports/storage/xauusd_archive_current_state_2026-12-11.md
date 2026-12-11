# XAUUSD archive storage and backtest-readiness audit — 2026-12-11

## Scope and evidence

This audit supersedes the earlier storage reports that described a six-file Kaggle probe dataset and an absent flat archive. Those reports were accurate at their earlier audit time but are stale after the later archive transfer.

Repository: `saeid751/xauusd-research-backtest`  
Audited GitHub branch: `research/backtest-readiness-hardening-v2-2026-12-11`  
Audited branch commit: `992be10f311bdfe23ed6e0cbb9651215a8e0e9cb`  
Canonical raw directory: [`data/output/xauusd_all/`](https://github.com/saeid751/xauusd-research-backtest/tree/research/backtest-readiness-hardening-v2-2026-12-11/data/output/xauusd_all)  
Kaggle dataset: [kbpl751/xauusd-historical-archive-20261210](https://www.kaggle.com/datasets/kbpl751/xauusd-historical-archive-20261210)

No Dukascopy extraction, raw-file rewrite, Kaggle dataset-version publication, paid resource, deletion, or main-branch change was performed in this audit.

## 1. GitHub raw M1 inventory — PASS

A recursive Git tree query returned 885 entries. Under `data/output/xauusd_all/` it contains exactly 566 monthly M1 CSV files:

- 283 calendar months, 2003-05 through 2026-11.
- BID and ASK for every month.
- Total M1 file bytes: 1,141,732,660.
- The committed `manifest.csv` contains 283 unique month rows.
- Every manifest row is QC=PASS.
- All 566 tree paths exist in the manifest; all 566 file byte sizes equal the manifest sizes.
- Missing months: 0. File-count mismatch: 0. Size mismatch: 0.

The 120-month research period is 2016-12 through 2026-11. The 21-month period is 2025-03 through 2026-11 and is a strict subset of the same archive; it must not be concatenated a second time.

## 2. Kaggle remote inventory and hash reconciliation — PASS

A fresh authenticated Kaggle dataset listing returned:

- 698 live entries including `TRANSFER_MANIFEST.json`.
- 1,254,707,403 total live bytes.
- 568 M1 CSVs totalling 1,143,159,477 bytes: the 566 complete-month BID/ASK files plus two partial December 2026 files.
- The transfer manifest itself is 112,713 bytes.
- `TRANSFER_MANIFEST.json` declares 697 source files and 1,254,594,690 source bytes. Adding the manifest's own 112,713 bytes exactly reconciles to the live listing count and byte total.

Only the 112,713-byte transfer manifest was downloaded for this comparison; the 1.25 GB archive was not downloaded again.

The 566 complete-month M1 entries in the Kaggle transfer manifest match the GitHub `manifest.csv` in filename, byte size and SHA-256: **566/566, zero mismatches**.

Independent full-content verification is also recorded in draft PR #21 (`fix/kaggle-remote-verification-only`): the private Kaggle CPU notebook hashed all 697 mounted source files (1,254,594,690 bytes) against `TRANSFER_MANIFEST.json` in 41.439 seconds; 697/697 matched, zero missing/extra/size/hash mismatches. The report is:
- [Full SHA-256 verification report](https://github.com/saeid751/xauusd-research-backtest/blob/fix/kaggle-remote-verification-only/reports/storage/kaggle_full_sha256_verification_2026-12-11.json)
- [Kaggle runtime verification report](https://github.com/saeid751/xauusd-research-backtest/blob/fix/kaggle-remote-verification-only/reports/storage/kaggle_notebook_runtime_verification_2026-12-11.json)

December 2026 partial data is separate from the complete archive. The two mounted files are `XAUUSD_2026-12_M1_ASK_PARTIAL.csv` and `XAUUSD_2026-12_M1_BID_PARTIAL.csv`. The remote verification PR records a QC FAIL for five ASK-only timestamps. Those partial files are excluded from the 120M and 21M backtest windows.

## 3. M1 expected-session gap audit

The existing Kaggle full-history coverage-QC output was read from its persisted notebook artifacts and reconciled with the local Deepnote QA copies:

| Window | Expected-open M1 missing minutes | Contiguous gap runs |
|---|---:|---:|
| 2016-12 through 2026-11 (120 months) | 195 | 81 |
| 2025-03 through 2026-11 (21 months) | 0 | 0 |

The 10Y source therefore has complete month/file coverage but is not a zero-gap minute series. The 195 expected-open missing minutes must remain explicit; derived bars containing missing source minutes must be marked incomplete and excluded from signals. Do not synthesize or forward-fill them.

## 4. Existing derived timeframe outputs

The persisted Kaggle kernel `kbpl751/xauusd-full-history-research` currently exposes 19 output files, including 12 combined BID/ASK CSV outputs for M5, M15, H1, H4, D1 and W1, an incomplete-bars CSV, a build manifest and calendar source files.

The existing full-history output manifest reports 4,840,912 derived rows and 6,758 incomplete bars. Of those, 6,744 were unresolved by the earlier incomplete-bar classifier. This output does not include MN1. Its status is not a blanket all-bars PASS: consumers must use the completeness flags and exclude incomplete bars.

The current GitHub builder `scripts/build_xauusd_timeframes_flat.py` supports M5/M15/H1/H4/D1/W1/MN1, preserves BID/ASK separately, records `source_m1_count`, `expected_m1_count`, and `is_complete`, and stitches Monday-anchored W1 bars across month boundaries. Its synthetic/full test evidence is documented in `reports/validation/xauusd_timeframe_validation_status_2026-12-11.md` (95 tests passed in the cited Deepnote run). A full 120-month run of this newer builder is the remaining derived-data verification step.

## 5. Old backtest reports — superseded, do not use as current results

The committed reports `xauusd_ten_year_2016-12_2026-11.json`, `xauusd_recovery_21m_2025-03_2026-11.json` and `xauusd_combined_union_2016-12_2026-11.json` use the retired `data/archive/xauusd/monthly` bundle layout. Their 112/120 and 20/21 coverage counts are not evidence about the now-verified flat archive. Their metrics are partial and must not be presented as the full 10Y or 21M result.

Use the unified raw source in `data/output/xauusd_all/` and the flat loader in `scripts/backtest_xauusd_range.py`. Do not use `scripts/backtest_xauusd_archive_union.py` for this archive.

## 6. Current execution

A new private, CPU-only, internet-disabled Kaggle notebook was created against the existing private dataset:
- Notebook: [XAUUSD 10Y + 21M Flat Archive Backtest Ready](https://www.kaggle.com/code/kbpl751/xauusd-10y-21m-flat-archive-backtest-ready)
- Version 1 stopped at preflight because the notebook's month-range helper treated the exclusive end month as inclusive. No raw files were modified.
- Version 2 corrected the half-open month range and passed the raw preflight: all 240 10Y M1 files matched both GitHub and Kaggle manifests; BID and ASK each contained 4,388,999 rows with exactly aligned timestamps. It then produced 10 combined Parquet files (M5/M15/H1/H4/D1, BID and ASK) before stopping at the W1 compaction assertion.
- The W1 stop was an orchestration-check error, not a source-data failure: the Monday-anchored builder correctly emitted 121 monthly W1 parts, because the leading partial week is labelled 2016-11-28 and stored in the 2016-11 part in addition to the 120 research months. The leading and terminal boundary weeks must remain explicitly incomplete.
- Version 3 has now been submitted. It allows exactly that one leading W1 boundary part, checks that the leading 2016-11-28 and terminal 2026-11-30 W1 bars are marked incomplete, and then continues to MN1 and the 10Y/21M baseline runs. Its completion and output read-back are still pending. No raw files were modified.

The submitted notebook is designed to:
1. Reconcile the 240 10Y source files against both the GitHub source manifest and Kaggle transfer manifest.
2. Run the current memory-bounded monthly MTF builder for 2016-12..2026-11, including MN1.
3. Compact the monthly Parquet parts into 14 flat BID/ASK timeframe files without copying or changing raw M1.
4. Run the EMA baseline separately on the 120M and nested 21M windows, retaining gap counts, trade ledgers and slippage scenarios.
5. Persist build, backtest and readiness manifests as Kaggle kernel outputs.

The EMA run is a baseline comparator only. It is not the final ICT strategy test and does not include the planned NFP/CPI/FOMC blackout, commissions, 16:00 ET flat rule or daily -2R stop.

## 7. Safety and next acceptance gates

- Keep raw M1 immutable.
- Do not re-download any month already present and verified.
- Keep December 2026 partial files quarantined.
- Do not merge any research branch or PR into `main` without explicit approval.
- Do not create a new Kaggle dataset version or incur paid compute/storage without explicit approval.
- Final `BACKTEST_READY` requires the new Kaggle kernel to finish successfully, 14 derived output files to pass read-back/hash checks, 21M M1 expected-open gaps to remain zero, 10Y's 195 gaps to remain explicitly quarantined, and both backtest reports/trade ledgers to be persisted.

## 8. Branch placement

The raw 566-file archive is present on the research branch audited above. A separate read-only recursive tree query of `main` returned 76 entries and **zero** files under `data/output/xauusd_all/`. The archive has intentionally not been merged into `main`; the audit PR #22 is a draft targeting the research branch only. This preserves the no-main-merge constraint.


Last confirmed Kaggle session read-back for version 3 was at 2026-12-11 19:57:26 UTC and returned `RUNNING`. Subsequent status-poll executions were temporarily rate-limited by the Deepnote connector, so no later completion status or output read-back is claimed here.


## Baseline simulator sizing limitation

Code inspection of `scripts/backtest_xauusd_ema_baseline.py` shows that `simulate()` calculates stop distance and R-multiples but does not use its `risk_fraction` argument to size positions or calculate account-equity returns. The Kaggle orchestration passes 0.005, but this is not applied by the simulator. Therefore the baseline outputs are **R-multiple statistics only**, not realized 0.5%-risk account returns and not compounded equity results. This does not invalidate R-based expectancy/PF comparisons, but it must be stated in the reports. A separate position-sizing/equity layer is required before interpreting percentage returns.


## Backtest engine selection correction

A code review found that the root `scripts/backtest_xauusd_ema_baseline.py` embedded in Kaggle version 3 is an older engine. It derives M15 OHLC from M1 closes (so ATR high/low are understated) and does not implement the project's event blackout, daily -2R control, 16:00 ET flatten or scheduled session-close flatten. Do not treat any baseline metrics from that root engine as final.

The corrected engine is `qa/scripts/backtest_xauusd_ema_baseline.py`, covered by `qa/tests/test_backtest_xauusd_ema_baseline_corrections.py`. It builds M15 ATR from actual Bid M1 high/low extremes, uses completed 15-minute buckets only, supports +/-15-minute event blackout, daily loss limit, 16:00 ET flatten and session-close flatten. Its R-multiple outputs are not position-sized account returns. The final 10Y/21M baseline must use this QA engine and a source-linked BLS/Fed event calendar. Version 3 may still provide the independent MTF Parquet build, but its embedded root-engine backtest reports are diagnostic only and must be superseded.


## Corrected flat-archive runner implementation

Added `qa/scripts/backtest_xauusd_flat_range.py` and `qa/tests/test_backtest_xauusd_flat_range.py` on this audit branch. The runner reuses strict flat BID/ASK loading and monthly coverage checks, imports the corrected QA EMA engine (not the legacy root engine), validates the BLS/Fed event-calendar metadata and monthly NFP/CPI coverage, applies event blackout, daily -2R, 16:00 ET and scheduled session-close flattening, and records expected-open M1 gaps plus input hashes. Targeted integration tests passed: 3/3 in 5.13 seconds. The existing root suite had 101 passing tests and the existing QA suite had 66 passing tests before adding these three tests; a full-suite rerun including the new tests remains pending.

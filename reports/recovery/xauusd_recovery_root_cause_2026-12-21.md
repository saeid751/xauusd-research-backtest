# XAUUSD recovery gate — root-cause audit (2026-12-21)

## Scope and evidence
Read the global assistant protocol at `docs/assistant-global-work-protocol:docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` (SHA `5a3f1e2da19384ebd1c331f84437d0f1e37dd315`).

Read-only sources inspected:
- V2 manifest: `XAUUSD_BACKTEST_READY_2026-12-21/XAUUSD_RESEARCH_CLEAN_V2/manifest.json`, blob SHA `ef48780cd26c71a16dd11310eab43524135913d0`.
- Coverage detail: `XAUUSD_BACKTEST_READY_2026-12-21/QA_REPORTS/xauusd_research_clean_2026-12-17/source_audit/monthly_coverage.json`.
- Prior monthly audit: `XAUUSD_BACKTEST_READY_2026-12-21/QA_REPORTS/xauusd_staged_repair_2026-12-18/monthly_audit_report_v2.json`.
- Downloader: `scripts/download_xauusd.py`, blob SHA `a8f6faa9bf4eba97e6700cd0c0de18c2e7f21699`, from `fix/xauusd-staged-repair-2026-12-18`.
- Canonical raw archive manifest: `reports/storage/xauusd_complete_data_manifest_2026-12-17.json`, on `data/xauusd-complete-archive-2026-12-17`.

No raw CSV or Parquet file was modified in this audit.

## Current classification from V2 manifest
- PASS: 142 months.
- PASS_WITH_FLAGS: 1 month (2015-07).
- QUARANTINED: 2 months (2012-12, 2019-03).
- INCOMPLETE: 44 months.
- NOT_VERIFIED: 95 pre-launch months (2003-05 through 2011-03); these were separately structurally audited and placed in the structural-pass collection, but are not yet backtest-eligible.
- The V2 manifest's backtest-ready package still includes only 142 PASS months.

## Recovery buckets — exact reconciliation
The coverage report has 283 month records and identifies the following post-launch / transition issues. Reconcile against V2 classifications, not the older coverage label alone:

1. **39 ordinary INCOMPLETE months with active-session or session-end missing minutes**:
   2011-11, 2013-05, 2013-07, 2013-08, 2013-09, 2014-08, 2015-06, 2015-09, 2015-10, 2016-06, 2017-04, 2017-05, 2017-06, 2017-07, 2017-08, 2017-09, 2017-10, 2017-11, 2017-12, 2018-01, 2018-03, 2018-04, 2018-05, 2018-06, 2018-07, 2018-08, 2018-09, 2018-10, 2018-11, 2019-04, 2019-05, 2019-06, 2019-07, 2019-08, 2020-02, 2023-08, 2024-03, 2024-10, 2024-12.
   The 39 records account for the ordinary incomplete active/session-end cases after separating quarantined 2019-03.

2. **Transition month requiring targeted recovery**:
   2011-04 has exactly 1 post-launch ACTIVE_SESSION_MISSING minute at 2011-04-21 23:59 UTC. Pre-launch part is separately unverified. It must not be certified using the live regime across the whole month.

3. **Closure-boundary-only INCOMPLETE months**:
   2012-01 (53 minutes), 2012-04 (2), 2013-12 (60). These require calendar evidence review before any data download; do not treat closure-boundary labels as proof of provider loss.
   The older coverage report also labels 2011-12 as 60 closure-boundary minutes, but V2 explicitly corrected the documented holiday closure and promoted 2011-12 to PASS without adding rows. Do not reopen it absent new contrary evidence.

4. **Quarantined version conflicts**:
   - 2012-12: original has 60 closure-boundary minutes; alternate quarantine copy adds 53 rows/side (2012-12-25 23:06–23:59 UTC) without documented correction basis.
   - 2019-03: original has 63 missing expected-open minutes (60 active-session + 3 session-end); alternate copy adds 60 rows/side (2019-03-10 23:00–23:59 UTC) without documented correction basis.
   Neither alternate copy may be promoted or overwrite canonical data without independent provenance and full side-by-side reconciliation.

5. **PASS_WITH_FLAGS**:
   2015-07 has complete expected-open coverage, but 17 BID and 17 ASK rows have zero Volume with non-flat OHLC (2015-07-20 09:16–09:32 UTC). Price fields may be structurally usable, but the volume semantic remains unresolved; do not silently relabel PASS.

5. **Current-month partial (not a historical defect)**:\n   2026-12 has data only through 2026-12-10 19:45 UTC (12,581 BID / 12,586 ASK rows; 5 ASK-only timestamps). It is incomplete as a calendar month, but it is outside the stated backtest lockbox/data cutoff of 2026-11. Keep it excluded from the backtest package; complete it only when the intended research cutoff is extended beyond 2026-11.\n\nThe 95 pre-launch months are not part of this recovery list and must not be redownloaded merely because the live session model cannot certify their historical trading hours.

## Confirmed downloader defect (root cause)
In `scripts/download_xauusd.py`:
- `validate_csv_file()` applies a structural row-count floor (10,000 rows scaled to the requested calendar fraction), timestamps/order/duplicates/OHLC/volume checks. It does **not** certify expected-open-minute coverage for an already existing file.
- `download_month()` first calls `is_valid_file(target)`; if the file passes those structural checks, it immediately returns `REUSED_EXISTING` and never calls the provider.
- Therefore, a month can have valid structure but missing trading minutes and still be reused forever by the normal downloader. Re-running the existing downloader normally cannot repair these incomplete months.
- `attempt_download()` can fetch regardless of an existing target, but it writes directly to the canonical raw target after structural validation and labels preserved originals with an `.invalid` suffix. It does not independently require BID/ASK timestamp parity or full month coverage before replacement.

This is the principal code-path defect that explains why repeated "download again" attempts may not fix missing-minute months.

## Required repair design (not yet executed)
A safe repair implementation must:
1. Build an explicit allowlist from the 39 ordinary incomplete months plus 2011-04, with BID and ASK handled independently. Keep 2026-12 out of the historical repair queue while the approved research cutoff remains 2026-11.
2. Download each side/month into a separate staging directory (never the canonical raw archive).
3. Validate provider output structurally, month boundaries, strict timestamp order, duplicates, OHLC, volume, and expected-open coverage.
4. Compare staged BID and ASK timestamp sets exactly; report BID-only/ASK-only timestamps and row-level differences.
5. Compare old and new files; retain old originals byte-for-byte and record both hashes. Do not merge rows blindly.
6. Promote only a fully validated pair (or explicitly documented side-specific recovery) atomically, after all gates pass.
7. For 2012-01/2012-04/2013-12, perform fresh provider comparison because their missing intervals are outside the cited closure windows; separately resolve the 2012-04 raw-vs-official-notice conflict.
8. For 2012-12 and 2019-03, resolve the undocumented alternate-copy provenance conflict before promotion.
9. Rebuild derived Parquet/timeframes only after raw M1 gates pass, then perform independent read-back and fingerprint/manifest verification.
10. Update a new non-main branch only; preserve V2 and canonical raw originals until a new package passes.

## Execution limitation in this ChatGPT session
This session can read and write GitHub text files but has no connection to the user's Freebuff workspace, its local raw CSV archive, or its Dukascopy CLI runtime. The 258 MB canonical archive release asset was not downloaded. Consequently, this audit identifies the code defect and exact repair queue, but **does not claim that any month has been re-downloaded, replaced, or made backtest-ready**. No raw-data mutation or paid download was attempted.

## Gate status
**NOT READY FOR BACKTEST.** Current backtest-ready set remains 142 PASS months. The recovery work is pending an executable environment with access to the actual Freebuff archive and Dukascopy CLI.

# XAUUSD archive readiness — implementation and full-history QA
Date: 2026-12-12  
PR: https://github.com/saeid751/xauusd-research-backtest/pull/23  
Branch: `fix/xauusd-candle-gap-root-cause-2026-12-12`  
Tested application-code snapshot: `b034e414bab0b04153c32b4a73c322c623ccab44` (all subsequent branch commits change this QA report only)  
PR state: OPEN / DRAFT / UNMERGED

## 1. Scope and safety

The objective is to certify the existing XAUUSD M1 BID/ASK archive for later chart construction and backtesting. Strategy backtests have not started.

- Raw candle files were not edited, deleted, replaced, synthesized, or re-downloaded.
- No paid service or GPU was used.
- The full-history Kaggle audit used the already-mounted dataset `kbpl751/xauusd-historical-archive-20261210`, with internet disabled.
- No changes were merged to `main`.

## 2. Verified provider semantics and code corrections

The pinned provider is `dukascopy-node@1.52.0`. Its exact-tag CLI source defines `-fl / --flats` as including flat, zero-volume candles. It does **not** promise one row for every scheduled-open minute:
- https://raw.githubusercontent.com/Leo4815162342/dukascopy-node/v1.52.0/src/cli/config.ts
- https://www.dukascopy-node.app/config/cli
- https://www.dukascopy-node.app/output-formats

The following corrections are committed on the PR branch:

1. `scripts/download_xauusd.py`: expected-open coverage and longest missing-run metrics are retained as diagnostics. The unsupported 99.5% coverage / 10-minute rejection gate was removed. Structurally valid files are not rejected solely because an expected-open minute has no provider candle. The independent archive audit remains the certification gate.
2. `scripts/download_xauusd.py`: once the atomic no-clobber hard link publishes the canonical file, a subsequent staging-file unlink failure no longer turns publication into a false failure. The staging directory is retained for cleanup.
3. `--force-download` help and the Freebuff handoff now accurately state that existing canonical raw files are preserved and never overwritten.
4. `docs/DATA_POLICY.md` and `docs/FREEBUFF_XAUUSD_CANDLE_GAP_REPAIR_HANDOFF_FA.md` now match the verified `-fl` semantics and immutable-raw policy.
5. `scripts/build_xauusd_timeframes_flat.py`, `scripts/download_xauusd.py`, and `scripts/audit_xauusd_raw_m1_gaps.py`: row-wise `nunique(axis=1)` flat-candle checks were replaced with equivalent vectorized OHLC equality checks to reduce archive-scale runtime.

Key implementation commits:
- `a261bacb413444bbb9cc3bca29a999aaaa82aa7a` — downloader gap semantics and publication cleanup.
- `99770b8182bb027510d42a7ca95217d6a52b8645` — expected-open gap diagnostic test.
- `9a6f516241af434df29d4ac475ce0945b4347fec` — post-publication cleanup fault-injection test.
- `e05338cf785bfea1708d5d5f68f6d74a9a348651` — data policy correction.
- `e17bbbfa5f72699548990eb21908bd6830bcf908` — correction to cleanup regression test's isolated target path.
- `a47541d73c1d7a82fcf21a6e941934a3e6dee12a` — Freebuff handoff correction.
- `974bdad129c7a7ef4358768f4bbb475cc6b3335f`, `ee9eae3e009ad71a5e618da4e6dae9485821d794`, `d63c73cfde26aaf7af9eba9bacc267e767b5ffca` — vectorized OHLC flat-candle checks.

## 3. Regression test evidence

Deepnote run: `6e9f2e6e-0b62-4d69-a0f3-659f245576fd`

- Python compilation: PASS.
- Unit tests: **38/38 PASS**.
- Runtime after vectorization: 72.868 seconds; the same suite took 331.700 seconds before vectorization.
- The suite covers downloader/extraction logic, immutable-file preservation, publication cleanup fault injection, archive gap auditing, manifest checks with synthetic fixtures, and zero-volume/non-flat diagnostics.

The isolated test source was read back and compared byte-for-byte with the current PR branch: `market_sessions.py`, five scripts, three test files, and three calendar JSON files all matched. The repository's real `manifest.json` was not part of the unit-test directory; real-manifest and actual-archive verification is covered by the Kaggle full-history audit below.

## 4. Full-history Kaggle audit — version 5 COMPLETE

Kernel: `kbpl751/xauusd-raw-m1-expected-open-gap-audit-2003-2026`, version 5.  
Session status: COMPLETE.  
Audit range: 2003-05 through 2026-11, 283 months, 566 BID/ASK monthly files.  
Dataset: existing mounted archive; no candle download.

**Archive status: BLOCKED**

| Check | Result |
|---|---:|
| Expected monthly files | 566 |
| Missing source files | 0 |
| File-integrity / SHA-256 failures | 0 |
| Read failures | 0 |
| BID/ASK unmatched timestamps | 0 |
| Expected-open missing minutes — BID | 4,952 |
| Expected-open missing minutes — ASK | 4,952 |
| Combined expected-open missing minutes | 9,904 |
| Zero-volume rows — BID | 2,357,112 |
| Zero-volume rows — ASK | 2,357,112 |
| Zero-volume flat rows — BID | 2,357,095 |
| Zero-volume flat rows — ASK | 2,357,095 |
| Zero-volume non-flat quality failures — BID | 17 |
| Zero-volume non-flat quality failures — ASK | 17 |

Audit runtime: 1,559.14 seconds.  
Full JSON report: 1,117,706 bytes.  
Report SHA-256: `1193ddc0444649b2fe1f49b61708c140a32d52f47ac88f062ec8f014365354cc`.

The audit found no missing monthly files, no file hash/size/read errors, and no BID/ASK timestamp mismatch. The v5/v6 BLOCKED status used the superseded strict volume rule plus 9,904 expected-open missing minutes. Under the current policy, the 34 zero-volume/non-flat rows are volume-semantics warnings, not proven OHLC failures. The remaining price-only archive gate is the 9,904-minute calendar classification: 4,131 minutes are pre-2011 with an unverified historical session regime, and 821 minutes are post-launch.

## 5. Exact raw-data anomalies and gap findings

### A. July 2015 zero-volume/non-flat volume-semantics warning

Direct inspection of the existing BID/ASK CSVs and the full-history audit agree:

- 17 affected rows in BID and the same 17 timestamps in ASK.
- Timestamps: 2015-07-20 09:16–09:32 UTC.
- Each affected row has volume zero while OHLC is not flat.
- The timestamps align between BID and ASK; no side mismatch was found.
- All 17 ASK-minus-BID close spreads are positive, ranging from 0.222 to 0.332.
- Full-audit file evidence:
  - BID SHA-256: `5d2cea18f88ec7ec3a334728f09b168f46e3994c02b3823e1d011fb8351c9aa9`; 2,131,783 bytes.
  - ASK SHA-256: `efb51e10d93974440401475710a6a78ed295228b002e9833df2ae9263012d3db`; 2,129,253 bytes.

This is a shared volume/OHLC quality anomaly. The source/root cause remains UNKNOWN. The OHLC values must not be silently rewritten and volume must not be fabricated.

### B. August 4, 2003 expected-open gaps

The calendar evidence identifies two separate unclassified expected-open gaps on both BID and ASK:

- 16:14–20:59 UTC: 286 minutes.
- 22:00–23:59 UTC: 120 minutes.
- Total: **406 expected-open missing minutes per side** on that date.

The 21:00–21:59 UTC interval is outside the modeled session. Neither missing interval has verified provider-closure or no-tick evidence. No candles have been synthesized.

### C. Other archive gaps

Across the full 283-month archive, the calendar audit records 4,952 expected-open missing minutes per side in 627 runs. The full-history report quantifies them; it does not establish that every missing minute represents provider data loss. Each interval still requires classification using dated instrument-specific session evidence or independent tick/source evidence. No row should be forward-filled or fabricated.

## 6. GitHub Actions

Latest observed run for the branch at report time: `49017773982` (commit `dcda7006871a8fc94deeb5950bf99e07fab5d373`).

Both Python 3.11 and 3.12 jobs concluded FAILURE, but GitHub returned `steps: null` and `logs_url: null`; direct log retrieval returned `404 BlobNotFound`. Therefore the CI cause remains UNKNOWN. This is not evidence of a Python test failure and is not reported as a pass.

## 7. Current decision and next action

**Do not approve the archive for backtesting yet.** Code regression tests pass and the 566-file archive passes file-integrity and BID/ASK timestamp checks, but source-data quality and expected-open continuity remain BLOCKED.

Next permitted work:
1. Complete the optimized full-history audit in Kaggle version 6. Version 6 was successfully saved after v5 completed (kernel ID 151429902); its session was RUNNING at 2026-12-12 19:46:24 UTC. Compare its counts and report hash with v5.
3. Investigate the July 2015 17+17 anomaly and classify all 4,952 expected-open gaps per side, prioritizing the two August 2003 intervals.
4. Only after every blocker is either independently verified as a legitimate no-tick/closure interval or recovered from a trustworthy source, issue final data approval and then begin chart/strategy backtesting.

No raw data has been changed, no full re-download has been performed, and PR #23 remains draft/unmerged.


# Current-head re-audit update — 2026-12-12 UTC

## 1. Current PR and test identity

- PR #23 current head before this report-only update: `ad7eede184e92ccfa2ccad895fbd4fb9301d297b`; PR is open, draft, and unmerged.
- Compared with `b034e414bab0b04153c32b4a73c322c623ccab44`, the current head is exactly two commits ahead and the only changed path is this QA report. No application code or test file changed after the source snapshot that was byte-compared with the Deepnote candidate.
- Therefore the isolated Deepnote regression result **38/38 PASS** (Python 3.13.18; run `6e9f2e6e-0b62-4d69-a0f3-659f245576fd`) applies to the current application code and test files. It does not replace the GitHub Python 3.11/3.12 matrix.
- Latest GitHub Actions run on the current head: `49017904292` (#1076), completed failure. Both matrix jobs (`unit-tests (3.11)`, `unit-tests (3.12)`) returned `steps=null` and `logs_url=null`. Cause remains UNKNOWN; no code failure or pass is inferred from these records.

## 2. Full-history Kaggle audit — output recovered

The existing Kaggle v5 audit emitted a terminal log record `XAUUSD_RAW_M1_GAP_AUDIT_V5` after 1,559.14 seconds. This is a real full-archive run, not the synthetic Deepnote unit-test run.

Summary:
- Range: 2003-05 through 2026-11; 283 months / 566 BID+ASK files.
- Missing source files: 0.
- Manifest/file integrity failures: 0.
- Read failures: 0.
- BID/ASK unmatched timestamps: 0.
- Zero-volume rows: 2,357,112 per side.
- Of those, flat OHLC: 2,357,095 per side.
- Non-flat OHLC with zero volume: 17 per side, all in July 2015.
- Expected-open M1 minutes absent: 4,952 per side (9,904 side-minutes total).
- Full report: 1,117,706 bytes; SHA-256 `1193ddc0444649b2fe1f49b61708c140a32d52f47ac88f062ec8f014365354cc`.

The audit verdict is BLOCKED because of the zero-volume/non-flat rule and expected-open gaps. It did not modify or repair the archive. The run log ended with `END_OF_LOG`; the status endpoint still said RUNNING when last polled, so session termination is not asserted.

## 3. Correct interpretation of missing-minute counts

The current branch calendar-evidence report has two different metrics; they must not be conflated:
- `expected_open_missing_minutes`: 4,952 per side in 627 runs. These are minutes that the branch's scheduled-open session model expected to exist but are absent.
- `unverified_minutes`: 1,977,900 per side across 1,605 timestamp-gap runs. This is the total duration of timestamp gaps not fully covered by a dated closure entry; it includes closed-market time and is **not** a count of expected-open missing candles.

The calendar-evidence script's `classify_gap()` only returns CLOSED_VERIFIED when a dated evidence window covers the entire gap. It does not infer routine weekly closures from weekday/length. Therefore its 1,605 UNVERIFIED runs are a strict evidence-classification result, not 1,605 confirmed data-loss events.

For 2003-08-04, the continuous timestamp gap is 466 minutes (16:14 through 23:59 UTC), but the regular daily break 21:00-21:59 UTC is not scheduled open. The expected-open missing portions are 286 minutes (16:14-20:59) plus 120 minutes (22:00-23:59), totaling **406 expected-open minutes per side**. The two sides match exactly. This remains a genuine unclassified expected-open gap absent dated provider evidence.

An older report `xauusd_m1_data_verification_2026-12-12.md` says 13,910 expected minutes and zero unexplained gaps, but it explicitly references a different research-branch checkout and different scripts. It is not the result for this PR branch and must not be used to certify PR #23.

## 4. July 2015 zero-volume/non-flat interpretation — policy requires review

The 17 rows per side are contiguous from `2015-07-20T09:16:00Z` through `09:32:00Z`. Their OHLC geometry is valid, prices are positive, timestamps align between BID and ASK, and the raw audit reports no BID/ASK timestamp mismatch. Their volume field is exactly zero.

A strict rule that every zero-volume M1 candle must have flat OHLC is not established by the provider documentation reviewed:
- Dukascopy's official FAQ says candle volume is formed by summing volumes of the Best Bid or Best Ask: https://www.dukascopy.com/swiss/english/about/faq/
- dukascopy-node's output documentation describes volume as traded volume and says zero-volume candles are typically weekends/holidays and are skipped as flats: https://www.dukascopy-node.app/output-formats

These descriptions do not establish whether a non-flat OHLC bar with zero reported volume is impossible or whether the volume field can be zero while quotes change. They are insufficient to prove the 17 OHLC sequences corrupt. The anomaly should therefore be reported as **UNRESOLVED VOLUME SEMANTICS / PROVIDER ANOMALY**, not silently repaired or treated as proof that price OHLC is invalid.

Independent historical reporting confirms a major gold selloff on 2015-07-20, but the published accounts describe earlier Asian trading and do not verify these exact 09:16-09:32 UTC bars. This is context only, not source validation:
- Reuters report: https://www.business-standard.com/article/reuters/gold-dives-to-5-year-low-in-sharp-selloff-on-strong-dollar-115072000095_1.html
- World Gold Council commentary: https://www.gold.org/goldhub/research/market-commentary-july-2015

**Required next validation:** compare these exact BID/ASK M1 OHLC records against an independently obtained provider tick/history source or obtain a written Dukascopy explanation of zero volume with changing quotes. Until then, preserve raw bytes and mark the 17 volume values as unresolved. Price-only research may be considered separately only after the missing expected-open bars and all price integrity checks are resolved; volume-dependent research must not use these bars as valid volume observations.

## 5. Certification status

- Raw file inventory / manifest hashes / readability / BID-ASK timestamp parity: PASS in the recovered Kaggle audit.
- OHLC price geometry: PASS for the archive according to the audit output; the July rows are geometrically valid.
- Volume semantics for 17 rows per side: BLOCKED / unresolved.
- Expected-open missing M1: 4,952 minutes per side; BLOCKED pending classification/recovery.
- Full archive calendar-gap evidence: NOT READY; the 1,605 unverified gap runs need a correct distinction between routine schedule closures and true expected-open omissions.
- MTF rebuild and final backtest-readiness certification: NOT YET PERFORMED.
- No raw files were modified, no missing candles synthesized, no download/re-download performed, and no merge to `main` performed.


## 6. Expected-open gap distribution — session-model mismatch is a material hypothesis

A read-only aggregation of the exact 627 `expected_open_missing_run_list` entries in the branch's calendar-evidence JSON gives:

- 2003: 2,783 minutes / 125 runs.
- 2004: 735 minutes / 144 runs.
- 2005: 400 minutes / 120 runs.
- 2003-2005 combined: **3,918 of 4,952 minutes (79.1%)** and 389 of 627 runs.
- 2006-2024 combined: 1,034 minutes / 238 runs.

The largest repeated patterns include Sunday 22:00-23:59 UTC (12 runs / 1,440 minutes), Sunday 23:00-23:59 UTC (6 runs / 360 minutes), and many Friday/session-boundary runs. This clustering is consistent with a possible historical Dukascopy XAUUSD weekly-session schedule differing from the current fixed 18:00-17:00 New York schedule in `market_sessions.py`. It is **not proof** that these bars were never expected or that the provider omitted them.

The 2003-08-04 gap is more specific: 406 minutes fall inside the current expected-open model (286 minutes 16:14-20:59 UTC and 120 minutes 22:00-23:59 UTC); the intervening 21:00-21:59 UTC daily break is not expected open. No dated provider evidence currently explains the 406 expected-open minutes.

Accordingly, the 4,952 figure must be labelled **missing under the current session model**, not 4,952 confirmed provider data-loss minutes. Before attempting candle recovery, establish historical XAUUSD session hours by year/provider from dated primary evidence or direct provider confirmation. Do not fill or download replacement candles based only on the current calendar's expected-open flag.

## 7. Revised blockers and next technical action

1. Build a historical session-calendar validation table by year and weekday boundary, especially 2003-2005. Separate:
   - routine weekly open/close schedule differences,
   - daily maintenance breaks,
   - documented holiday/early-close windows,
   - genuinely unexpected gaps inside provider-confirmed open hours.
2. Recompute expected-open gaps using the verified historical schedule. Keep both the original fixed-calendar result and revised result for auditability.
3. For the 17 July 2015 rows, obtain provider confirmation or independent tick/source comparison before changing the zero-volume rule. Until then, retain the rows and flag volume semantics as unresolved.
4. Only then decide whether any small targeted source recovery is justified. Any recovered candidate must be stored separately, hash-recorded, compared against BID/ASK and neighboring M1/M5/H1 bars, and never overwrite raw source files.


## 8. Official current Dukascopy trading-hours reference

Dukascopy's published general trading-hours page currently states that most instruments open Sunday at 21:00 GMT in summer / 22:00 GMT in winter, close Friday at the same times, and lists XAU/USD's daily break as 21:00-22:00 in summer / 22:00-23:00 in winter. It also notes special US-national-holiday hours for precious metals. Source: https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/

This supports the current regular weekly/daily session structure, but the page does **not** establish that the exact same schedule applied throughout 2003-2005. Therefore it cannot by itself explain or certify the early-archive Sunday/Friday gaps. Obtain dated historical schedules or provider confirmation before revising the 2003-2005 expected-open calendar.


## 9. Provider history-regime caveat (important)

Dukascopy's own company-news archive states that it launched Gold (XAU/USD) for live trading accounts on **2011-04-08**, with summer trading hours 22:00 GMT Sunday to 21:00 GMT Friday and a daily 21:00-22:00 GMT settlement interruption. Source: https://www.dukascopy.com/swiss/english/about/ournews/-dbl194921

The historical M1 archive begins on 2003-05-05, almost eight years before that live-trading launch. Therefore current/live Dukascopy XAUUSD trading-hours documentation cannot be assumed to describe the 2003-2010 historical series. The 3,918 expected-open gaps found by the current session model in 2003-2005 (79.1% of the 4,952 total) may reflect a historical source/session regime mismatch rather than missing candles; this remains a hypothesis until Dukascopy confirms the provenance and historical session hours for pre-launch data.

The archive must be segmented into at least two provenance regimes for QA:
- 2003-05 through 2011-04: pre-live-launch historical series; require explicit source/provenance and historical session evidence.
- 2011-04 onward: live XAU/USD product era; apply the dated trading-hours evidence appropriate to each period, including later changes and holidays.

Do not infer that the pre-2011 rows are invalid, nor that their gaps are provider omissions, from current live trading hours alone.


### Pre-/post-live-launch gap totals

A year-group aggregation of the same 627 expected-open runs gives:
- Pre-live-launch archive period (2003-05 through 2011-03, year-bucket approximation): **4,131 minutes / 528 runs** (83.4% of the current-model total).
- 2011 onward: **821 minutes / 99 runs** (16.6%).

The pre-launch figure is a year-bucket approximation because 2011's annual total is not split at the exact April 8 launch date in this summary. It is still sufficient to show that most expected-open gaps are concentrated before Dukascopy's documented live XAU/USD launch. A proper rerun should split 2011 at 2011-04-08.


## 8. Expected-open gap distribution — interpretation caution

The 4,952 missing expected-open minutes per side are not all evidence of lost provider data. The 627 runs are concentrated around session boundaries:
- Sunday: 90 runs / 1,665 minutes.
- Friday: 227 runs / 1,688 minutes.
- Monday: 78 runs / 559 minutes.
- Tuesday: 76 runs / 433 minutes.
- Wednesday: 80 runs / 393 minutes.
- Thursday: 76 runs / 214 minutes.

The largest recurring pattern is a 120-minute gap beginning Sunday 22:00 UTC in early history (10 runs), plus one 120-minute Monday 22:00 UTC run on 2003-08-04. Friday gaps cluster near the modeled 21:00 UTC summer close. These distributions are consistent with possible low-liquidity/no-tick intervals or historical session-boundary differences, but they do not prove either explanation. They remain UNCLASSIFIED until supported by provider/tick evidence or a dated instrument-specific calendar source. The 286-minute 2003-08-04 mid-session gap is separately prioritized because it is not merely a weekly-open/close boundary.


## 10. Corrections to grouping labels in sections 6 and 9

The start-time grouping at 22:00 UTC contains 12 runs / 1,440 minutes, but only 10 of those runs begin on Sunday. The other two begin on Monday 2003-08-04 and Tuesday 2015-06-30. The six runs beginning at 23:00 UTC are on mixed weekdays/holiday dates; they are not all Sunday opens. Interpret the weekday totals in section 8 as the authoritative grouping.

The calendar-year aggregation is exactly:
- 2003-2010: 4,131 minutes / 528 runs.
- 2011-2024: 821 minutes / 99 runs.

This is a calendar-year split only. It does not establish the exact pre-/post-2011-04-08 live-launch split; 2011 has not been subdivided by date. The earlier phrase "2003-05 through 2011-03" is therefore withdrawn.


## 11. Post-2011 expected-open runs — triage priority

The 821 expected-open minutes / 99 runs in calendar years 2011-2024 are not homogeneous:
- 2011-2015: 625 minutes, concentrated in year-end/holiday windows, weekly boundaries, and two-hour gaps.
- 2017-2019: 137 minutes, with a strong recurring pattern of one missing final Friday minute at 20:59 UTC (summer) or 21:59 UTC (winter). This may be a provider no-tick/close-boundary behavior; it is not yet verified.
- 2024: 56 minutes, including a distinct 54-minute run on 2024-10-09 23:06-23:59 UTC, plus two isolated one-minute runs. The 54-minute interval is the highest-priority post-2011 candidate for independent verification because it is not merely a one-minute boundary observation.

The missing-minute list alone cannot distinguish a true feed outage from a no-tick minute or an incorrect session boundary. Keep the source bars immutable and prioritize the 2024-10-09 interval for external price/tick comparison before any broad historical recovery.


## 9. Latest policy correction — volume semantics and historical session regime

This section supersedes the earlier v5/v6 interpretation that counted zero-volume/non-flat rows as hard candle-quality failures.

### Zero-volume/non-flat rows
Dukascopy's official FAQ defines candle volume as the sum of Best Bid or Best Ask volumes in the period: https://www.dukascopy.com/swiss/english/about/faq/. The reviewed provider documentation does not establish that a zero reported volume makes changing quote OHLC invalid. The 17+17 July 2015 rows have valid OHLC geometry, aligned BID/ASK timestamps and positive ASK-minus-BID close spreads. Their correct current classification is therefore **UNRESOLVED_VOLUME_SEMANTICS**, not confirmed OHLC corruption.

The PR code now:
- allows geometrically valid zero-volume/non-flat rows through strict M1 reading and new-download structural validation;
- preserves the original zero volume and OHLC without mutation;
- records the count and file provenance under `volume_semantics_warnings`;
- separates `price_only_research_status` from `volume_dependent_research_status`;
- keeps volume-dependent research BLOCKED while these observations remain unresolved.

This does not approve the archive: the price-only status remains BLOCKED by the historical expected-open gap classification.

### Pre-live-launch session regime
Dukascopy's company-news archive dates the launch of Gold for live accounts to 2011-04-08: https://www.dukascopy.com/swiss/english/about/ournews/. The current live XAUUSD weekly/daily schedule cannot be assumed to describe the pre-launch historical archive without evidence.

The calendar re-audit separates:
- 4,131 expected-open missing minutes in the pre-2011 period (before the live Gold launch date);
- 821 expected-open missing minutes in the post-launch period, across 99 runs.

The pre-2011 intervals must be treated as **historical session regime UNVERIFIED**, not automatically as missing provider candles. The post-launch 821 minutes still require classification against dated instrument-specific closures and provider/tick evidence. The 2003-08-04 286-minute mid-session interval remains a high-priority candidate interruption; the separate 120-minute 22:00–23:59 interval may reflect a historical reopen/session rule and is not yet proven to be data loss.

### Verification pending after policy change
The current branch now contains the volume-semantics reclassification and tests, but the updated 39-test suite and full-history Kaggle audit v7 must complete before the revised statuses are certified. The completed v5/v6 audit results remain valid evidence of file integrity, BID/ASK parity and raw anomaly counts, but their `candle_quality_failures` label reflects the superseded strict volume rule.


## 10. Bounded Dukascopy source cross-check — authorized, not yet verified

The user explicitly authorized a narrowly scoped independent source comparison for:
- 2003-08-04 (the two calendar-evidence intervals 16:14-20:59 UTC and 22:00-23:59 UTC),
- 2015-07-20 (the 09:16-09:32 UTC zero-volume/non-flat rows),
- 2024-10-09 (the 23:06-23:59 UTC gap).

Actions and evidence:
- A direct HTTPS GET from the Deepnote runtime to the Dukascopy daily M1 BID endpoint for 2015-07-20 timed out before returning a response body.
- The same host could not be resolved from the isolated container runtime.
- A Firecrawl direct fetch of that binary endpoint failed; no source bytes were returned.
- A private Kaggle notebook was successfully created via the Kaggle SaveKernel API: `kbpl751/xauusd-dukascopy-source-crosscheck-20261212`, version 1, with the existing private archive dataset attached and `enableInternet=true`. Its requested execution mode was `SAVE_AND_RUN_ALL`.
- Subsequent Kaggle `GetKernelSessionStatus`, `ListKernelSessionOutput`, and `GetKernelSessionLogsStream` calls for this new notebook returned HTTP 403 `PERMISSION_DENIED: kernels.get`. Thus its execution state and output could not be read back. Do not treat notebook creation/submission as proof that the six daily BID/ASK source files were downloaded or compared.

Private notebook URL: https://www.kaggle.com/code/kbpl751/xauusd-dukascopy-source-crosscheck-2026-12-12

Result: **NO INDEPENDENT SOURCE DATA RECOVERED OR VERIFIED YET.** No raw archive file was modified, overwritten, deleted, or synthesized. No public notebook or dataset was created. The three approved date windows remain the only authorized source-comparison scope; do not broaden the download.

Next technical requirement: restore read access to this private Kaggle kernel (or use an already-authorized execution path with both network access to Dukascopy and readable run outputs), then verify HTTP status, raw-file SHA-256, BI5 decoding, timestamp convention, and exact BID/ASK OHLC parity for the approved windows.


## 11. Correction: Kaggle 403 was a non-canonical slug, not a permission denial

The SaveKernel response had normalized the requested slug to:
`kbpl751/xauusd-dukascopy-source-crosscheck-2026-12-12`
(the hyphenated date). Earlier status/output requests incorrectly used the unnormalized slug without date hyphens, which produced the 403. The canonical slug was queried afterward and succeeded:
- `GetKernelSessionStatus`: HTTP 200, status `COMPLETE`.
- `ListKernelSessionOutput`: HTTP 200.
- Report artifact downloaded and parsed successfully (3,738 bytes).

The completed report confirms:
- All six bounded BID/ASK daily M1 requests (three dates × two sides) failed before HTTP response because Kaggle could not resolve `datafeed.dukascopy.com`.
- `raw_files=[]`; zero provider bytes were downloaded.
- No source OHLC comparison was possible.

Therefore the previous statement that Kaggle denied `kernels.get` permission is withdrawn. The actual blocker is DNS/network resolution from the Kaggle kernel, not Kaggle read permission. The private kernel is complete and its report is retrievable.

## 12. Current-head isolated regression evidence

Application code at PR head `e81dca180e5df9a9617baed7bf72f50d82c8f6ce` was synchronized into the isolated Deepnote candidate; subsequent changes before current PR head `edabc5db1d931fb71b4dc5bc7996ebf13b777a0e` were test/requirements/report-only. The candidate also synchronized the updated tests:
- The stale timeframe-reader test was changed to assert preservation of a valid zero-volume/non-flat OHLC row.
- The calendar-evidence tests were converted from pytest-style functions to stdlib `unittest`, matching the repository workflow's `python -m unittest discover` runner and avoiding an undeclared pytest dependency.
- `requests>=2.31,<3` was added to `requirements.txt` because the Kaggle REST uploader imports `requests`.

Compile check passed. Current candidate test results:
- `test_audit_xauusd_raw_m1_gaps.py`: 13/13 PASS.
- `test_build_xauusd_timeframes_flat.py`: 11/11 PASS.
- `test_extraction_logic.py`: 24/24 PASS.
- `test_diagnose_xauusd_zero_volume_nonflat.py`: 2/2 PASS.
- `test_market_sessions.py`: 24/24 PASS.
- `test_validate_existing_data.py`: 6/6 PASS.
- `test_xauusd_m1_calendar_evidence.py`: 12/12 PASS.
- Subtotal: **92 tests PASS** across these seven modules.

The `test_month_package.py` module passed **9/9** in a separate rerun with a 300-second timeout (actual elapsed 266 seconds). The earlier 120-second limit was insufficient, not a test failure. Total: **101 tests PASS across eight modules**.

GitHub Actions on commit `edabc5db1d931fb71b4dc5bc7996ebf13b777a0e` still reports failure. The connector returns no job steps or logs, so the remaining CI failure cause is not established. Do not claim CI green or final PR approval.


## 13. Final bounded network probe and current CI status

A second private Kaggle kernel version (`v2`) completed successfully. It tested general HTTPS, the Dukascopy website host, and two DNS-over-HTTPS resolvers, then attempted only the approved 2015-07-20 BID file if an address was available.

Observed:
- `api.github.com`: DNS resolution failed.
- `www.dukascopy.com`: DNS resolution failed.
- Cloudflare DNS at fixed IP `1.1.1.1:443`: connection timed out.
- Google DNS at fixed IP `8.8.8.8:443`: connection timed out.
- `curl` is installed, but no IP address could be resolved, so no `--resolve` download could be attempted.
- Kaggle kernel v2 status: `COMPLETE`; probe report downloaded successfully (1,571 bytes).
- No provider file was downloaded. The v1 six-file attempt and v2 one-file probe both returned **zero source bytes**.

This establishes that the Kaggle execution environment currently has no usable outbound DNS/HTTPS egress even with `enableInternet=true`. The blocker is not limited to Dukascopy's hostname. No further retries from the same environment are likely to help until outbound network access is enabled or a different network-enabled runtime is used.

## 14. CI rerun evidence

After aligning the stale M1-reader test, converting the calendar-evidence tests to stdlib `unittest`, and declaring the `requests` dependency, the PR workflow was rerun. The latest rerun still concluded failure after approximately four seconds. GitHub returned no runner name, job steps, or logs (`steps=null`, `logs_url=null`). This is insufficient to attribute the failure to application code or tests; CI remains **RED / cause unverified**, not green.

The current PR head after these report updates is report-only beyond application/test/dependency commit `edabc5db1d931fb71b4dc5bc7996ebf13b777a0e`. No application-code changes were made after the 101-test candidate snapshot. PR #23 remains open, Draft, and unmerged.


## 15. Existing full-archive audit v6 reconciliation

The existing private Kaggle full-archive audit notebook `xauusd-raw-m1-expected-open-gap-audit-2003-2026` has both v5 and v6 output reports available. A normalized JSON comparison (excluding only version-specific working-directory strings) returned **zero differences**:
- Both reports: 1,117,706 bytes.
- Both cover 283 months / 566 raw M1 BID+ASK files.
- Both status: BLOCKED.
- Both expected-open missing minutes: BID 4,952; ASK 4,952.

Important boundary: the embedded source snapshot used by audit v6 predates the current zero-volume/non-flat policy change; it does not contain the current `volume_semantics_status` classification. The v5/v6 equality confirms the raw archive/gap findings, but does not constitute a full rerun of the current code against all 566 files. The current code policy is covered by the 101 isolated tests only. A new full-archive v7 audit has not been run.


## 16. Firecrawl fallback attempt — binary bytes not recoverable

An official Dukascopy homepage scrape initialized a Firecrawl scrape context. A subsequent scrape of the approved 2015-07-20 BID `.bi5` URL confirmed the endpoint responds as `application/octet-stream`, but:
- Firecrawl `formats=["file"]` rejected the response because it is not a supported PDF/Office document.
- Firecrawl Markdown conversion produced a lossy text rendering with replacement characters; it is not byte-preserving and cannot be decoded or hashed as the original BI5 file.
- Firecrawl browser-interaction requests using both Python urllib and curl failed with connection reset / browser-session errors.

No bytes from this lossy rendering were used. This path did not recover a valid source file and does not change the source-verification status.


## 16. July 2015 row-level zero-volume diagnostic — version 2 COMPLETE

A private Kaggle diagnostic kernel was run against the already-attached archive dataset with internet disabled. Version 1 used an incorrect subdirectory assumption and failed with `FileNotFoundError`; no data was changed. Version 2 used the verified dataset root and completed successfully:

- Kernel: [XAUUSD July 2015 Zero-Volume Diagnostic](https://www.kaggle.com/code/kbpl751/xauusd-july-2015-zero-volume-diagnostic-2026-12-12), version 2, status **COMPLETE**.
- Scope: read-only inspection of only the existing July 2015 BID and ASK CSVs. No download, overwrite, synthesis, or raw-data modification.
- BID and ASK each contain 37,741 rows; each has 6,426 zero-volume rows, of which 6,409 are flat and 17 are non-flat.
- The 17 non-flat zero-volume timestamps are exactly shared by BID and ASK: 2015-07-20 09:16 through 09:32 UTC.
- Timestamp parity: 37,741 common timestamps; zero BID-only and zero ASK-only rows.
- All 17 ASK-minus-BID close spreads are positive, from 0.222 to 0.332.
- The raw file SHA-256 values exactly match the full-history v6 report:
  - BID: `5d2cea18f88ec7ec3a334728f09b168f46e3994c02b3823e1d011fb8351c9aa9`
  - ASK: `efb51e10d93974440401475710a6a78ed295228b002e9833df2ae9263012d3db`

Machine-readable row-level evidence is preserved in `reports/data_quality/xauusd_july2015_zero_volume_diagnostic_2026-12-12.json`.

**Interpretation:** this is a shared BID/ASK volume-semantics anomaly, not a timestamp-parity failure. The non-flat OHLC values are preserved as observed, but zero volume remains unexplained. The diagnostic verdict is `UNKNOWN_WITH_PATTERN`; it does not establish whether the provider emitted invalid volume or whether the archive has another upstream issue. Do not rewrite these candles or fabricate volume. Independent provider-source verification remains blocked by the previously recorded Kaggle DNS/egress failure.

**Remaining archive gate:** the full-history v7 audit using the current PR code has not yet been run. The older v5/v6 audit still reports 4,952 expected-open missing minutes per side and is not final current-policy certification. The archive is **NOT APPROVED for backtesting**.


## 17. Latest PR-head CI and v7 execution status

- Current PR head before this report-only update: `e9c5d46b7fe4272fb80c9e77038625a7a06a4e70`.
- Latest GitHub Actions run: `49022835477` (run #1127), workflow `Extraction regression tests`, event `pull_request`, same head SHA.
- Both matrix jobs (`unit-tests (3.11)` and `unit-tests (3.12)`) concluded FAILURE.
- Direct job-step retrieval returned empty arrays for both jobs; direct log retrieval returned `404 BlobNotFound` for both. The CI cause remains **UNKNOWN / UNVERIFIED**. No test failure or pass is inferred from absent logs.
- The workflow's path filter is evaluated against the PR's changed-file set; because PR #23 includes code/test paths, a report-only commit can still cause the PR workflow to run.
- A current-code full-history Kaggle v7 audit has **not** been submitted. The Deepnote workspace API rate-limited the attempt to assemble the current-source bootstrap blocks before any Kaggle SaveKernel request was sent. No v7 run or output is claimed.
- PR #23 remains OPEN / DRAFT / UNMERGED. No changes were made to `main` or to the raw archive.


## 18. PR-branch fixes applied on 2026-12-13 — validation pending

### Root cause corrected: session-model regime leakage

Dukascopy's official company-news archive states that Gold (XAU/USD) was launched for live trading accounts on **2011-04-08** and gives the live schedule at that time (summer Sunday 22:00 GMT to Friday 21:00 GMT, with a daily 21:00-22:00 GMT settlement interruption): https://www.dukascopy.com/swiss/english/about/ournews/-dbl194921

The earlier calendar code applied the current live schedule to the pre-launch 2003-2011 historical series. That was not supported by the provider evidence. The following code changes are now on the PR branch:

1. `market_sessions.py`: exposes the live-session model coverage boundary and separate regular-hours calendar; the official XAU/USD US-national-holiday closure is applied as a fallback only outside exact provider-calendar coverage, while exact provider entries supersede it. The unsupported generic Good-Friday proxy remains removed. Pre-launch weekly/daily closures are not treated as verified.
2. `scripts/audit_xauusd_m1_calendar_evidence.py`: clips expected-open gap calculations to the documented live-product regime, classifies routine weekly/daily and official US-national-holiday closures separately, requires dated provider evidence for other early-close intervals, and reports pre-launch gaps as `UNVERIFIED_PRE_LAUNCH_SESSION_REGIME`.
3. `scripts/audit_xauusd_raw_m1_gaps.py`: reports pre-launch session status separately and does not apply the live-product expected-open calendar before 2011-04-08.
4. `scripts/build_xauusd_timeframes_flat.py`: marks pre-launch bars `UNVERIFIED_PRE_LAUNCH`, never marks them complete, blocks full-history archive certification while the pre-launch session regime remains unresolved, and requires the session-status field in the complete-bar loader.
5. `scripts/package_xauusd_month.py`: removes the old 99.5% / 10-minute hard rejection gate; preserves valid zero-volume/non-flat OHLC with unresolved volume flags; treats pre-launch rows as unverified rather than out-of-session; separates raw-bundle integrity from research eligibility; verifies exact BID/ASK timestamp parity; and uses no-clobber bundle/restore publication.
6. Regression tests were updated/added for the launch boundary, pre-launch gaps and bars, holiday-proxy removal, package preservation, diagnostic-only gap thresholds, ineligible-but-integrity-valid bundles, and single-timestamp BID/ASK mismatch.

### Validation state

- GitHub Actions run `49023925459` for the preceding code head failed immediately on both Python 3.11 and 3.12. The GitHub job API returned no steps or log URLs; direct log retrieval remains unavailable. This is **not** evidence of a test assertion failure, but it is also not a CI pass.
- The exact current source and regression tests have been staged into an isolated Deepnote QA folder. The attempt to create a detached test notebook was rate-limited before execution. **No test pass is claimed yet.**
- The existing Kaggle raw archive was not read or modified in this stage. No re-download, recovery, MTF rebuild, or strategy backtest was run.
- A fresh full-history audit must be run against the existing Kaggle dataset mount using this exact PR head. Its result is not yet available.

### Remaining blockers — backtest approval is still withheld

1. Run the five targeted test modules and full unit suite on the exact PR head.
2. Run the read-only full-history audit on the existing Kaggle archive; compare manifest hashes and exact BID/ASK parity.
3. Classify every post-2011 regular-hours gap using the documented weekly/daily schedule, the official US-national-holiday rule outside exact provider-calendar coverage, or dated provider/tick evidence. Do not infer Good-Friday or other special closures without dated evidence.
4. Obtain source/provenance and historical session evidence for the 2003-2011 archive regime. Until then, those bars remain excluded from complete-bar backtests.
5. Independently resolve the 17 July 2015 zero-volume/non-flat rows before volume-dependent research; price-only eligibility remains conditional on time-gap certification.
6. Rebuild derived MTF outputs to a new, separate destination only after the archive audit passes. Do not overwrite raw or existing derived outputs.

**Current decision: NOT APPROVED for backtesting.** The code has been corrected to fail closed rather than silently apply unsupported historical assumptions; the archive has not yet been re-certified.


### Additional official evidence found during 2026-12-13 review

- Dukascopy's January 2011 e-FOREX article announced spot-gold trading starting January 2011 and described Sunday-Friday 24-hour availability. The later company-news notice dated 2011-04-08 states that Gold (XAU/USD) was launched for live trading accounts and gives the summer schedule. These are distinct announcement/live-account milestones.
- Dukascopy's Q2 2015 Quarterly Report includes an XAU/USD weekly chart spanning approximately 2008-2015 (PDF page 29). This is evidence that Dukascopy published pre-live-launch historical prices at least back to 2008.
- Neither document establishes the minute-level source provenance, trading calendar, maintenance windows, or session schedule for the project's 2003-2011 M1 archive. Therefore, the 2011-04-10 22:00 UTC boundary is the conservative start of the documented live-product session model, **not** a claim that no earlier XAU/USD history exists. Pre-live M1 bars remain unverified pending historical feed/session evidence.


### Correction to the 2026-12-13 holiday-calendar change

A further check of Dukascopy's official Trading Hours page found an explicit XAU/USD footnote: on US national holidays, the instrument is not tradable from 17:00-21:00 GMT during summer time and 18:00-22:00 GMT during winter time. This is provider-published schedule evidence, so the earlier blanket removal of the US-national-holiday fallback was too strict.

The calendar has therefore been corrected again:
- Restore the 13:00-17:00 New York US-national-holiday closure fallback only outside exact provider-calendar coverage.
- Keep exact provider-calendar entries authoritative within their coverage windows.
- Keep Columbus Day and Veterans Day excluded from the major-market holiday set, consistent with the existing regression tests.
- Keep the generic Good-Friday closure removed; Good Friday requires a dated provider entry.
- Apply the same holiday rule in the expected-open calendar, gap classification, and out-of-session validation.

Official source: https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/ (Trading Hours, XAU/USD footnote).
The refreshed regression suite and full-history audit must be rerun after this correction. No previous gap-count result is final.


### 2026-12-13 isolated regression verification

- Exact PR source copied into an isolated Deepnote QA project and verified by module paths; runtime: Python 3.13.18.
- Combined regression run: **80 tests, 0 failures, 0 errors**, completed in 29.025 seconds.
- Coverage: session/calendar rules (27), calendar-gap evidence (15), M1-to-timeframe builder (13), raw M1 gap/integrity audit and zero-volume diagnostics (12), monthly raw-bundle package/restore (13).
- The same modules also passed in three separate runs (42 + 25 + 13 tests), then in the combined run.
- The run used synthetic fixtures and temporary directories; it did not alter the mounted Kaggle raw archive.
- Performance correction: replace row-wise `DataFrame.nunique(axis=1)` OHLC flatness checks with vectorized four-column comparisons. This removed the test-run timeout; the full 80-test suite now completes in approximately 29 seconds.
- Pandas 3.13 compatibility correction: initialize empty UTC indexes with `pd.DatetimeIndex([], tz="UTC")`, not the unsupported no-argument constructor.

**Scope limitation:** this is a passing Python 3.13.18 regression suite, not a completed full-archive data audit. GitHub Actions Python 3.11/3.12 runs previously failed without retrievable job logs (API returned 404 BlobNotFound); no claim of cross-version CI pass is made. The Kaggle v10 run completed raw BID/ASK archive audits but failed when the stale calendar-evidence script used the old empty-index constructor. The corrected current source still requires a new Kaggle audit run before final data approval.

## 19. Independent GitHub/archive audit and validator-policy correction — 2026-12-13

This section supersedes earlier statements in this report where later branch/tree evidence below differs. No raw CSV, Kaggle dataset version, main branch, or existing release was modified.

### 19.1 Canonical archive inventory and manifest cross-check

- Exact PR branch head at this audit: 597871bcc615e08256e8e1c78d8d89af200d2212.
- Canonical directory: data/output/xauusd_all/.
- Git tree inventory: **697 files / 1,254,594,690 bytes**:
  - 566 raw M1 BID/ASK CSVs across 283 complete months;
  - 121 monthly tar.gz bundles;
  - 10 auxiliary files.
- The 697-file count and total byte size exactly match the Kaggle full-verification report's transfer-manifest totals.
- Raw M1 row total: **10,364,649 BID rows and 10,364,649 ASK rows**.
- All 283 full-month manifest records are QC PASS. All 566 raw files exist in the tree and their tree byte sizes match the canonical manifest.
- manifest.csv and manifest.json: **283/283 month records agree** on filenames, SHA-256, byte sizes, row counts and QC status.
- qc_report.csv and qc_report.json: **568/568 file records agree** on status, rows, SHA-256, first/last timestamps and partial flag.
- All 283 complete-month BID/ASK pairs have matching row counts and first/last UTC timestamps.
- The previously questioned 2025-03 through 2025-11 range is present: all 18 BID/ASK files are in the canonical tree and manifest. January 2025 canonical files contain 38,280 rows per side.

### 19.2 Kaggle mirror verification

The newer report reports/storage/kaggle_full_sha256_verification_2026-12-11.json on PR #21 records a completed private Kaggle notebook version-4 verification:

- 697/697 mounted dataset files SHA-256 verified;
- 1,254,594,690 bytes processed in 41.439 seconds;
- zero missing, extra, size-mismatched or hash-mismatched files;
- no dataset re-upload/version creation and no bulk download to Deepnote.

The earlier docs/storage/KAGGLE_REMOTE_VERIFICATION.md incorrectly said full hashing was pending. It was corrected on PR #21 branch fix/kaggle-remote-verification-only; that documentation commit is separate from this PR. This verification is a report-backed Kaggle result, not a fresh Kaggle execution in this audit.

### 19.3 Partial December 2026 — excluded

The separate December 2026 partial bundle is not part of the 283 complete-month research manifest. Its report records 12,581 BID rows versus 12,586 ASK rows and **five ASK-only timestamps**. It remains quarantined/excluded; it must not be used to extend the lockbox beyond November 2026.

### 19.4 July 2015 volume anomaly — root cause unresolved

The diagnostic records 17 consecutive minutes on 2015-07-20, 09:16–09:32 UTC, on both BID and ASK:

- zero volume with non-flat OHLC;
- BID/ASK timestamps aligned;
- close spread range 0.22–0.33;
- the diagnostic file SHA-256 and byte sizes agree with the canonical raw manifest.

The source cause is still **UNKNOWN_WITH_PATTERN**. Preserve all raw values. These rows are a volume-semantics warning for price-only research and an exclusion/blocker for volume-dependent research. This anomaly is outside the planned 2016–2026 Dev/Validation/Lockbox windows, but remains documented for the full archive.

### 19.5 Validator inconsistency fixed on this PR branch

A source review found that scripts/validate_existing_data.py treated zero-volume/non-flat candles as unconditional price-integrity errors, contradicting docs/DATA_POLICY.md and the raw-audit policy.

Changes on this PR branch:
- scripts/validate_existing_data.py now separates price/time/BID-ASK integrity from volume semantics.
- Default --strict mode is price-only: zero-volume/non-flat rows are retained and reported as PASS_WITH_VOLUME_WARNINGS when no other blockers exist.
- New --volume-dependent mode makes those rows certification blockers and returns exit code 2.
- Invalid OHLC geometry, invalid/non-finite/negative volume, duplicates, BID/ASK mismatches and unclassified session gaps remain blockers in either mode.
- tests/test_validate_existing_data.py now covers the default price-only behavior, volume-dependent blocking, and both CLI modes.
- The policy clarification was added to docs/DATA_POLICY.md.

Relevant commits: validator source 5e5064cd220f9b9a15aa8272d338f4a8ea02634d; validator tests ab9085fa187b733ed006c7bb2cba855ddb16b9d2; policy clarification 597871bcc615e08256e8e1c78d8d89af200d2212.

### 19.6 Test coverage and CI status — do not overstate

- An isolated Deepnote run of the then-current tests/ directory completed **120/120 PASS** on Python 3.13.18 (run 78fe0660-11f2-4555-ae40-a483bc6740a9, 200.831 seconds of test execution). It compiled 10 source modules and discovered 9 test modules.
- This is **not the complete GitHub workflow suite**. Inspection of .github/workflows/test-extraction.yml shows it runs both tests/ and qa/tests/. The latter contains five additional modules and 19 tests. The validator correction also adds three tests to tests/; the current expected total is therefore 123 + 19 = **142 tests**.
- A Python 3.11 Deepnote run was started before the validator correction; it had not returned a result at the time of this report. The available Python 3.11 data-science environment reports pandas 2.1.4, below the repository requirement pandas>=2.2,<3; it is not an exact dependency-matrix substitute.
- A Python 3.12 environment version probe was stopped before it returned; no Python 3.12 dependency-version or test result is claimed. The 3.11 full-suite run remains active without a returned snapshot. The qa/tests files were not fully staged into the isolated Deepnote project after a connector rate limit, so no qa/tests result is claimed. No claim is made that the complete 142-test workflow has passed.
- GitHub Actions runs on PR #21, #22 and #23 continue to fail before test steps. Job records have no runner/step details and log retrieval returns 404/BlobNotFound. This is not evidence of a test assertion failure; the exact account/repository runner-allocation cause remains **UNKNOWN/BLOCKED**.

### 19.7 Stale auxiliary hash metadata

The 566 raw M1 SHA-256 entries in file_hashes.json agree with the canonical 283-month manifest. However, two auxiliary size entries in file_hashes.json are stale:

- its self-entry records 96,832 bytes while the current file is 97,089 bytes (a self-hash entry is not a stable manifest design);
- final_report.md is recorded as 69,508 bytes while the current file is 5,774 bytes.

The canonical M1 manifest and the separate Kaggle transfer-manifest verification remain consistent; this is an auxiliary metadata defect. The uploader's transfer_directory creates an exact snapshot and files omitted from a new version are dropped. Therefore no partial Kaggle version update is safe. Do not regenerate/re-upload the 697-file dataset without explicit approval for a complete exact-snapshot update. The old final_report.md is a historical archive report and must not be interpreted as current backtest-readiness certification.

### 19.8 Main-branch and storage-policy conflicts

- main still contains data/xauusd/2025/01/ with identical 20-row BID and ASK samples (977 bytes each); its STATUS.json explicitly says INVALID_SAMPLE_DO_NOT_USE.
- The corrected PR branch removes that legacy path and holds the canonical 38,280-row-per-side January 2025 data under data/output/xauusd_all/.
- main has no data/output/xauusd_all/ archive. Its docs/DATA_POLICY.md says raw CSVs are Git-ignored and GitHub Releases are canonical; this PR branch's policy instead treats the flat raw archive committed in Git as canonical. The PR branch also contains 566 raw CSVs plus 121 tarballs.
- PR #23 remains Draft and is stacked on PR #22's research branch, not directly on main. PR #22 and the underlying storage PR chain remain unmerged. No merge or main modification was performed. Resolve the canonical-storage-policy conflict before merging.

### 19.9 Remaining data-certification gate

The existing MTF report is still PASS_WITH_INCOMPLETE_BARS: 3,964 Parquet files, 4,845,506 bars, 10,998 incomplete bars (99.773% complete). It also reports 9,444 expected-open M1 minute differences (4,722 per side) not yet classified as provider closures versus true source gaps. The earlier raw-M1 v10 audit reports a different provisional total (10,565 minutes across 637 runs); these are not yet reconciled and must not be treated as the same metric until the v11 exact-PR-head audit is run. The MTF archive hash/size is recorded in a kernel summary but the 155 MB archive itself was not downloaded and independently rehashed.

The exact PR-head raw/calendar audit v11 is prepared against the existing Kaggle-mounted dataset and includes the pre-launch regime handling, three planned research windows, current source provenance and July diagnostic. It has **not been executed**: saving/running it creates a new private Kaggle notebook version. No new Kaggle version, upload, download, MTF rebuild or strategy backtest was performed.

**Current decision: NOT READY for final backtest data certification.** The transfer and full-month archive inventory are supported; the remaining blockers are the unclassified research-window gaps, final MTF rebuild/reconciliation, complete 142-test verification in a dependency-compliant environment, GitHub Actions runner allocation, and the explicit approval needed before creating the next Kaggle notebook version.

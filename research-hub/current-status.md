# XAUUSD Current Data and Verification Status

**Snapshot date:** 2026-12-06  
**Evidence origin:** Freebuff workspace reports pasted into the ChatGPT conversation, plus direct read-only inspection of repository documentation and the existing validator on GitHub. The raw workspace CSV files have not yet been independently opened or re-audited in this session. All Freebuff-derived counts and timestamps below remain *reported pending reproducible execution* unless explicitly stated otherwise.

## Overall status

- XAUUSD remains the reference market.
- Historical archive is **not yet complete**.
- A final profitability backtest must wait until historical coverage is completed and audited.
- Strategy specifications, code preparation, and research infrastructure may proceed in parallel.
- No fresh extraction is authorized by this status note.
- Current Freebuff Workspace availability is **UNKNOWN**; verify access before attempting to execute the new audit script.

## Reported data inventory

Freebuff's latest summary reports:
- Total raw M1 Bid rows: 435,666.
- Total raw M1 Ask rows: 435,667.
- Reported first M1 date: 2003-05-05.
- Reported last data date: 2026-12-04.
- Current archive is sparse across large historical windows; it is not a continuous 10-year-per-period archive.
- Earlier source-coverage audit reported Bid/Ask M1 for 2003-05-05 through 2003-10-31, January 2025 sample, and 2026 data, with long missing periods between these windows.
- Historical D1 must be obtained directly from the source for dates before M1 begins. Do not synthesize pre-M1 D1 from unavailable M1.

## Latest reported Bid/Ask reconciliation — pending reproducible run

Freebuff reports these full-archive counts:

| Measure | Reported value |
|---|---:|
| Raw Bid rows | 435,666 |
| Raw Ask rows | 435,667 |
| Common unique timestamps | 435,665 |
| Bid-only timestamps | 1 |
| Ask-only timestamps | 2 |

Reported Anti-Join records:

- Bid-only: `2026-11-30T23:59:00+00:00`, OHLC `3619.666 / 3619.965 / 3619.086 / 3619.665`.
- Ask-only: `2026-12-02T23:59:00+00:00`, OHLC `3643.405 / 3643.795 / 3642.095 / 3642.405`.
- Ask-only: `2026-12-03T23:59:00+00:00`, OHLC `3728.5 / 3729.01 / 3728.025 / 3728.635`.
- Reported last shared timestamp in both December files: `2026-12-04T21:59:00+00:00`.

Reported March-November 2026 monthly totals:
- Bid: 268,081 rows.
- Ask: 268,080 rows.
- Reported difference: one Bid-only timestamp.

Reported December 2026 file totals:
- Bid: 5,458 rows.
- Ask: 5,460 rows.
- Reported difference: two Ask-only timestamps on December 2 and December 3, not on December 4.

**Important evidence limitation:** the exact Anti-Join timestamps above were reported by Freebuff, but the complete executable Anti-Join code and its full raw output have not yet been independently reproduced. Treat them as `REPORTED_PENDING_REPRODUCTION`, not independently verified facts, until `scripts/audit_raw_m1_archive.py` is run against the actual workspace files.

## Unresolved historical numbers

- `659,595`: **UNVERIFIED**. The supplied excerpt of `scripts/validate_existing_data.py` does not calculate this value. The current explanation that it represents raw CSV rows compared with Parquet is not supported by the supplied code excerpt or a reproducible calculation.
- `274,181`: **UNVERIFIED**. No exact source file or reproducible formula has been established.
- `274,606`: **UNVERIFIED**. No exact source file or reproducible formula has been established.

Do not attribute these numbers to README or a manifest without locating the exact source and reproducing the calculation.

## Existing validator limitation

The current `scripts/validate_existing_data.py` concatenates files and drops duplicate timestamps using `keep="last"`. It reports a duplicate count, but it does not fully preserve/report duplicate groups with conflicting OHLC values, nor does it provide a complete Bid-only/Ask-only Anti-Join listing with source file and row provenance. A separate comprehensive raw M1 audit script has therefore been added:

- `scripts/audit_raw_m1_archive.py`
- Run instructions and scope: `research-hub/raw-m1-audit-runbook.md`

The new script has been syntax-checked and tested against temporary synthetic fixtures only. It has **not** yet been run against the actual Freebuff workspace archive.

## D1

- Reported 462 daily candles and 461 intervals.
- Reported interval distribution: 382 × 1 day, 67 × 2 days, 10 × 3 days, 1 × 335 days, 1 × 7,733 days.
- Reported large gaps: 2003-10-31 to 2025-01-01 (7,733 days), and 2025-01-31 to 2026-01-01 (335 days).
- These long gaps are archive-coverage gaps, not ordinary weekend closures.
- The previous statement that 94.6% of calendar days were missing because of weekends is incorrect and must not be repeated. Calendar-day absence must be decomposed into market closures, missing source archive, and other missing dates using an explicit trading calendar.

## Spread

- Reported calculation: Ask close minus Bid close on 435,665 common timestamps.
- Mean: 0.636306402855407.
- Median: 0.590000000000146.
- Min: approximately 0.001.
- Max: approximately 12.607.
- 25th percentile: 0.50; 75th: 0.72; 95th: 0.95.
- Zero and negative spread rows: 0.
- Treat this as Dukascopy-feed statistics, not LiteFinance spread. Outlier timestamps and market context still require review.

## W1

- Reported 80 weekly candles built from M1 with `resample("W-MON", label="left", closed="left", origin="start_day")`.
- Reported weekly interval: Monday 00:00 UTC through the following Monday boundary (end-exclusive).
- Reported 77 seven-day intervals and two abnormal gaps of 336 and 7,735 days.
- Full 80-week row-level table, source-bar counts, first/last timestamps, and partial-week flags should be retained as artifacts before W1 is treated as fully audited.

## GitHub and archive delivery

- The Research Hub documentation and audit code are stored in this repository.
- The 31 MB ZIP was reported in Freebuff Workspace with SHA-256:
  `2e463be7bd6ac93af1d152ef907047661524171c6603ab294dfcc7ee88745c28`.
- This hash and ZIP contents have not been independently re-computed by the GitHub connector in this session.
- No Release asset URL has been verified. Therefore the data ZIP must **not** be described as uploaded to GitHub.
- GitHub text documentation/code are committed; binary asset upload remains a separate unresolved operation.

## Next gates

1. Confirm whether the existing Freebuff Workspace and its raw CSV directories are still accessible; do not download or recreate data if the workspace is available.
2. Run `python scripts/audit_raw_m1_archive.py` once against the existing workspace root and retain both generated reports.
3. Review all file hashes, invalid rows, duplicates/conflicting OHLC, Bid/Ask Anti-Join records, monthly totals, and unclassified gaps.
4. After raw M1 passes review, audit M5/M15/H1/H4/D1/W1 against their documented source bars and aggregation boundaries.
5. Complete historical source coverage for the approved XAUUSD date range, including missing 2003-11 through 2024-12 windows where available.
6. Obtain direct D1 history before M1 begins.
7. Store final raw/processed archive versions with checksums and verified Release/object-storage links.
8. Only then run formal strategy profitability backtests and out-of-sample selection.

## Status

`DATA_PARTIAL` — historical coverage is incomplete.  
`RAW_M1_AUDIT` — code committed, execution against actual workspace pending.  
`PROFITABILITY_BACKTEST` — blocked pending data completion and audit.  
`STRATEGY_SPECIFICATION` — may proceed in parallel.


## Addendum — LiteFinance XAUUSD_l archive and Ichimoku diagnostic (2027-01-01)

این وضعیت، گزارش تاریخی بالا را حذف یا جایگزین نمی‌کند؛ فقط شاخهٔ مستقل LiteFinance را ثبت می‌کند:

- Release تأییدشده از نظر digest: `litefinance-xauusd-l-20261228`، آرشیو M1 با SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- آرشیو 188 فایل ماهانه دارد؛ در read-back اجرای GitHub Actions، 5,517,624 ردیف یکتا پس از حذف 11 ردیف تکراری کاملاً یکسان در مرز فایل‌ها باقی ماند.
- پنج TF مشتق‌شده در Artifact ثبت شدند: M5 1,098,637؛ M15 361,340؛ M30 177,311؛ H1 85,602؛ H4 16,482 کندل.
- دادهٔ آرشیو Bid OHLC است؛ Ask تاریخی LiteFinance در Release موجود نیست. گزارش Issue #1 دربارهٔ Ask محلی هنوز تا انتقال فایل و hash، تأییدنشده است.
- گزارش اجرای تشخیصی: `research-hub/ichimoku/litefinance_xauusd_l_20270101/RESULTS_BID_ONLY_DIAGNOSTIC_20270101.md`؛ Run #53185516890. نتایج Bid-only ناخالص‌اند و setup سودده/معتبر اعلام نشده است.
- نتیجهٔ این addendum محدود به آرشیو LiteFinance فوق است و نباید با داده‌های Dukascopy یا آرشیوهای تاریخی دیگر مخلوط شود.


## Addendum — Ichimoku Confluence EA on LiteFinance XAUUSD_l (2027-01-01)

- Research branch: `research/ichimoku-litefinance-demo-20270101`; main branch was not changed.
- EA source: `research-hub/ichimoku/litefinance_xauusd_l_20270101/mt5/Ichimoku_Confluence_XAUUSD_l.mq5`.
- EA compiled by official MetaEditor in GitHub Actions: Run #53194387377; **0 errors, 0 warnings**. EX5 artifact ID `18423072322`; artifact SHA-256 `7a83c9385bf3b01e474b8629264898e5e084c0cbc6cf64ac8146e758284024dc`.
- Automated EA/confluence source checks: Run #53194387409; 4 passed.
- Confluence results: `research-hub/ichimoku/litefinance_xauusd_l_20270101/COMBO_RESULTS_BID_ONLY_20270101.md`; combo diagnostic Run #53192991204; artifact ID `18423272204`, SHA-256 `784335c1d28b49db9d567c1276c93b443b17bfd43650df31f2fe5d1fe8c2d494`.
- Best validation candidate observed: M5 Kijun-pullback Long + RSI 50–70 + TP3R (343 trades, +0.1778R, PF 1.252), but Dev was weaker (+0.0300R, PF 1.040), and monthly-block CI95 in Validation crossed zero. This remains exploratory.
- Other candidates: M5 cloud-break Short TP3R (166 Validation trades), M5 cloud-break Long + RSI TP3R (135), M15 Kijun-pullback Short TP3R (127). All are below the 300-trade Validation threshold.
- Data remains LiteFinance XAUUSD_l Bid-only; Ask/costs and archive provenance are unresolved. No setup is VALIDATED/PROFITABLE; Lockbox was not opened.
- Safety: EnableTrading=false and AllowForwardTrading=false. No orders were sent. MT5 Strategy Tester and forward-demo checks remain pending.

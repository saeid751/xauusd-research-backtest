# XAUUSD Backtest Quality Approval — 2026-12-21

## Newer decision
- Status: **BACKTEST_READY**
- Approval source: user message in Freebuff chat, 2026-12-21.
- Exact user statement: «کاربر تأیید کرده کیفیت داده‌ها برای بک‌تست تأیید شده است. وضعیت موردنظر پروژه: BACKTEST_READY»
- Scope: **only** `XAUUSD_RESEARCH_CLEAN_V2`.

## Approved set (verified)
- Version: `v2`, generated `2026-12-18T00:57:58Z`.
- Months: **142 PASS months**, `2011-05` to `2026-11` (non-contiguous).
- Files: **284 parquet files** (`year=YYYY/month=MM/bid.parquet` and `ask.parquet`) + `README.md`, `manifest.json`, `SHA256SUMS.txt`.
- Rows: BID **5,192,118**; ASK **5,192,118**.
- Fingerprint: `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`.
- Manifest SHA-256: `eb759807a1f28ad68a584c321f135a0a7ff9994d369e64a2b9dee52b631a469f`.
- SHA256SUMS SHA-256: `01206e9c9f0e4b381ec8bdf7b8a271b7ac5f81d933ee738e8e502ccc63645d48`.
- Verification: all **286/286** SHA256SUMS entries match the extracted files (284 parquet + README + manifest); SHA256SUMS itself is a separate metadata file.

## Official QA reports kept with the data
- `QA_REPORTS/xauusd_claim_audit_2026-12-18/verification_checks.md` (2026-12-18T02:25:43Z): independent re-audit of 142 months = 142 confirmed, 0 rejected; V3 read-back PASS; V2/V3 fingerprint `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`.
- `QA_REPORTS/xauusd_research_clean_2026-12-17/readiness_report.md`: status `READY_FOR_BACKTEST_ON_VERIFIED_MONTHS`.
- `QA_REPORTS/xauusd_research_clean_2026-12-17/monthly_audit_report.md`: 284 months classified PASS=142, PASS_WITH_FLAGS=1, QUARANTINED=2, INCOMPLETE=44, NOT_VERIFIED=95.
- `APPROVAL/QC_PARAMETERS.json`: selection policy, classification counts, row counts, schema and source archive details.

## Conflict with the older 2026-12-20 report
- Older report `xauusd_final_qa_20261220.json` had status `STRUCTURAL_PASS_TEMPORAL_UNCERTIFIED` for an 86-CSV (43 BID/ASK pairs) archive with 184 UNKNOWN internal gaps.
- That report was not present in the accessible Workspace, GitHub refs or Kaggle datasets on 2026-12-21. It is preserved unchanged (no file was modified, replaced or relabeled).
- Both records are kept. The 2026-12-21 user approval is newer and applies only to `XAUUSD_RESEARCH_CLEAN_V2`. The older report remains the historical QA record for its 86-CSV set.

## Explicitly NOT approved
- No excluded month is included: `2015-07` (PASS_WITH_FLAGS), `2012-12` and `2019-03` (QUARANTINED), 44 INCOMPLETE months, 95 NOT_VERIFIED pre-2011 months.
- No other file in the repository or Kaggle is labeled BACKTEST_READY merely because it is in the same location.

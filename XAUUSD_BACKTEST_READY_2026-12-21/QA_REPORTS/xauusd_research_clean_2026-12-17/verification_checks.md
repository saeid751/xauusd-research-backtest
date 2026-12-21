# کنترل‌های نهایی و شواهد آزمون — XAUUSD_RESEARCH_CLEAN

- تاریخ اجرا: 2026-12-18 (UTC)
- شاخه: `infra/multi-market-cloud-runner-2026-12-15` | HEAD قبل از commit: `2ca7e68296bbdbe80066ffdee0a8daa8cc464c13`

## ۱) آزمون واحد جدید
- `python3 -m unittest tests.test_xauusd_research_clean -v` → **Ran 4 tests — OK (exit 0)**
  - ثبات شمارش/فهرست طبقه‌بندی ۲۸۴ ماه (PASS=7, PASS_WITH_FLAGS=135, QUARANTINED=2, INCOMPLETE=45, NOT_VERIFIED=95)
  - ساخت مجموعه کوچک، read-back، و تشخیص دست‌کاری فایل Parquet
  - افزودن ماه جدید در جایگاه زمانی درست (`2026-09` قبل از `2026-10` و `2026-11`)، ثابت‌ماندن SHA-256 ماه‌های قبلی، رد ماه تکراری، رد ماه ناقص (`2024-12`)
  - تشخیص عدم تطابق timestamp بین BID و ASK در re-audit
- `python3 -m compileall -q scripts/xauusd_research_clean.py scripts/audit_xauusd_complete_archive.py tests/test_xauusd_research_clean.py` → **OK (exit 0)**

## ۲) Read-back مستقل مجموعه اصلی
- `python3 scripts/xauusd_research_clean.py verify` → **exit 0**، `ok=true`، `errors=[]`
- ماه‌های بررسی‌شده: **142** | ردیف BID: **5,194,459** | ردیف ASK: **5,194,459**
- فایل‌های Parquet: **284** | ورودی‌های SHA256SUMS: **286** (شامل manifest و README)
- کنترل‌ها: هش SHA-256 همه فایل‌ها، تعداد ردیف، ستون‌ها، UTC صعودی اکید، بدون تکرار، دقیقه‌ای، داخل پنجره ماه، OHLC معتبر، Volume نامنفی، تطابق دقیق timestampهای BID/ASK، عدم spread منفی در چهار فیلد، ترتیب و یکتایی ماه‌ها، نبود ماه تأییدنشده در مجموعه.
- خروجی: `readback_verification.json`

## ۳) اثبات دست‌نخورده‌بودن داده خام
- `raw_sha256_proof.json`: `raw_data_untouched=true`
- ۵۷۰ فایل M1 در `XAUUSD_FINAL_DATA/01_ORIGINAL_ARCHIVE`: ۰ تغییر
- ۶ فایل تعارض در `XAUUSD_FINAL_DATA/03_UNRESOLVED_QUARANTINE`: ۰ تغییر
- ۵۶۶ فایل ماه کامل در manifest اصلی: ۰ عدم تطابق هش
- آرشیو ثابت `XAUUSD_COMPLETE_DATA.tar.gz`: SHA-256 قبل = بعد = `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`

## ۴) اجرای کل تست‌ها (discover)
- `python3 -m unittest discover -s tests` → **Ran 237 tests in 30.707s — FAILED (failures=7, errors=3)**
- هر ۱۰ مورد از قبل و نامرتبط با این تغییر است (فایل‌های حذف‌شده/غایب worktree):
  - ۶ failure در `test_market_sessions.GoldSessionCalendarTests` (فایل‌های `data/calendar/` در این worktree حذف‌اند)
  - ۳ failure/error در `test_ten_year_plan_report.TenYearPlanReportTests` (`reports/execution/xauusd_ten_year_plan.json` غایب است)
  - ۱ error در `test_january_2025_status` (`data/xauusd/2025/01/STATUS.json` غایب است)
- ۴ تست جدید این تغییر همگی PASS هستند و هیچ تستی تضعیف یا پنهان نشد.

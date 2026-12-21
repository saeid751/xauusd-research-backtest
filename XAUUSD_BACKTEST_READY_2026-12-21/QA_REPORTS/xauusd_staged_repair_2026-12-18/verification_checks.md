# کنترل‌های اعتبارسنجی و شواهد — اصلاح مرحله‌ای XAUUSD

- تاریخ اجرا: 2026-12-18T00:58:08Z
- شاخه: `fix/xauusd-staged-repair-2026-12-18` | HEAD: `c01bec1e35adcacf6b101ba2e5f987a2c76ad2c4`
- پروتکل سراسری: شاخهٔ `docs/assistant-global-work-protocol` و فایل `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` در workspace/refهای محلی موجود نبود؛ git fetch از origin به‌دلیل نبود احراز هویت/شبکه ناموفق بود.

## ۱) مجموعهٔ جدید V2 (فقط PASS)
- ماه‌ها: **142** | ردیف BID: **5,192,118** | ردیف ASK: **5,192,118**
- فایل‌های Parquet: **284** | ورودی‌های SHA256SUMS: **286**
- read-back مستقل: **PASS** | خطاها: `[]`
- اثر انگشت: `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`
- طبقه‌بندی کل: `{'PASS': 142, 'PASS_WITH_FLAGS': 1, 'QUARANTINED': 2, 'INCOMPLETE': 44, 'NOT_VERIFIED': 95}`
- ماه‌های PASS: `142` | PASS_WITH_FLAGS: `['2015-07']`

## ۲) SHA-256 دادهٔ خام و نسخهٔ قبلی
- `raw_data_untouched`: **True** (M1=570، quarantine=568، tarهای ماهانه=121)
- آرشیو ثابت tar: `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`
- نسخهٔ قبلی `XAUUSD_RESEARCH_CLEAN` دست‌نخورده: **True** (verify ok=True، fingerprint=`595fde58e70ec9915314d4878a925c7aac1bab20da5ea8eef11997bbd1d833dd`)

## ۳) خلاصهٔ اقدام‌ها
- `2011-04`: دقیقهٔ `2011-04-21T23:59:00Z` در هیچ نسخه‌ای برای BID/ASK پیدا نشد؛ INCOMPLETE ماند؛ 0 ردیف.
- `2011-12`: پنجرهٔ بستهٔ تعطیلات با سند رسمی Dukascopy اصلاح شد (`2011-12-25T23:00Z..2011-12-26T22:00Z`)؛ expected=observed و missing=0؛ PASS؛ 0 ردیف.
- چهار ماه مرزی دیگر: `2012-01` (تعارض ردیف فعال در بستهٔ رسمی)، `2012-04` (تعارض آرشیو در Good Friday)، `2012-12` (کسری بعد از بازگشایی + quarantine بدون سند)، `2013-12` (کسری بعد از بازگشایی) ارتقا نیافتند.
- `2012-12` و `2019-03`: quarantine بدون سند منشأ و هنوز ناقص؛ QUARANTINED ماندند؛ 0 ردیف.
- قاعدهٔ Flat OHLC + Volume مثبت اصلاح شد؛ ۱۳۴ ماه به PASS ارتقا یافتند؛ `2015-07` به‌دلیل Volume صفر غیرمسطح PASS_WITH_FLAGS ماند و در V2 نیست.
- ۴۴ ماه INCOMPLETE باقی‌مانده رتبه‌بندی و در همهٔ نسخه‌ها بررسی شدند؛ هیچ منبع مستقل دقیقه‌های مفقود وجود نداشت؛ 0 ردیف.

## ۴) نتیجهٔ آزمون‌ها (اجرای واقعی)

### الف) تست‌های واحد و رگرسیون مستقیم این تغییر
دستور:
```bash
python3 -m unittest tests.test_xauusd_staged_repair tests.test_xauusd_research_clean -v
```
- نتیجه: **Ran 13 tests — OK** (۹ تست جدید + ۴ تست نسخهٔ ۱؛ شامل شمارش‌ها، تطبیق ۲۸۴/۲۸۳ ماه، اصلاح مستند `2011-12`، حفظ `2015-07`، رد non-PASS، mini-build، tamper read-back، CLI verify).

### ب) تست‌های رگرسیون مرتبط موجود
دستور:
```bash
python3 -m unittest tests.test_audit_xauusd_flat_archive tests.test_strict_archive_audit tests.test_archive_coverage_gate tests.test_xauusd_quarantine tests.test_xauusd_m1_calendar_evidence -v
```
- نتیجه: **Ran 17 tests — OK** (خروجی کامل: `test_regression_related.txt`).

### ج) آزمون مستقل CLI و checksum
- `python3 scripts/xauusd_staged_repair.py verify --dataset-dir XAUUSD_RESEARCH_CLEAN_V2` → exit **0**، `ok=true`، `checked_months=142`، `checked_parquet_files=284`، ردیف BID/ASK هر کدام **5,192,118**، `sha256sums_entries=286`، `errors=[]`، fingerprint `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c` (خروجی: `cli_verify_v2.txt`).
- `sha256sum -c SHA256SUMS.txt` در V2: **286 OK / 0 FAILED** (exit 0).
- `sha256sum -c SHA256SUMS.txt` در V1: **286 OK / 0 FAILED** (exit 0)؛ V1 دست‌نخورده است.
- `raw_data_untouched=true` (۵۷۰ M1، ۵۶۸ quarantine، ۱۲۱ tar ماهانه) و `v1_dataset_preserved_unchanged=true`؛ جزئیات در `raw_sha256_proof.json`.

### د) اجرای کامل discover (برای شفافیت)
دستور:
```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```
- نتیجه: **Ran 246 tests — FAILED (failures=7, errors=3)**؛ هر ۱۰ مورد ازپیش‌موجود و نامرتبط با این تغییرند (در لاگ Baseline قبلی `/tmp/xauusd_research_clean_unittest_discover.log` نیز با همین ۱۰ نام وجود دارند):
  - ۳ Error: نبود فایل `data/xauusd/2025/01/STATUS.json` (۱ تست) و نبود `reports/execution/xauusd_ten_year_plan.json` (۲ تست).
  - ۷ Failure: ۶ تست در `test_market_sessions.GoldSessionCalendarTests` به‌دلیل نبود/بارگذاری‌نشدن داده‌های تقویم ۲۰۱۷–۲۰۲۶، و ۱ تست `test_file_exists_and_120_months` به‌دلیل نبود `reports/execution/xauusd_ten_year_plan.json`.
- هیچ تست جدیدی در این تغییر شکست نخورد؛ خروجی کامل در `test_discover_full.txt`.

## ۵) کنترل نهایی شمارش‌ها
- ماه‌های ممیزی‌شده: **۲۸۴**؛ V2 فقط PASS: **۱۴۲ ماه**، **۲۸۴ فایل Parquet**، **۵٬۱۹۲٬۱۱۸ ردیف BID و ۵٬۱۹۲٬۱۱۸ ردیف ASK**.
- طبقه‌بندی نهایی: `PASS=142`, `PASS_WITH_FLAGS=1 (2015-07)`, `QUARANTINED=2 (2012-12, 2019-03)`, `INCOMPLETE=44`, `NOT_VERIFIED=95`.
- هشدارهای داخل V2: **۰** (فقط ماه‌های بدون هشدار وارد شده‌اند).
- تغییرات: **۱۳۵ ماه** ارتقا (۱۳۴ با اصلاح قاعدهٔ Volume/Flat + ۱ با اصلاح مستند پنجرهٔ `2011-12`)؛ ردیف افزوده‌شده در کل: **۰**؛ ردیف حذف/جعل‌شده: **۰**.

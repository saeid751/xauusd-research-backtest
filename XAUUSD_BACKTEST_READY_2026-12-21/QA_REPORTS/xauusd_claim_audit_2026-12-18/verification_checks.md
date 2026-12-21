# کنترل‌های اعتبارسنجی — بازممیزی ادعای ۱۳۲ ماه و ساخت V3

- تاریخ اجرا: 2026-12-18T02:25:43Z
- شاخه: `fix/xauusd-staged-repair-2026-12-18` | HEAD: `1988917312c47fbf4649b31bb5dd7dcb00bfc955`
- پروتکل سراسری: شاخهٔ `docs/assistant-global-work-protocol` و فایل `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` در refهای محلی موجود نبود؛ `git fetch` به‌دلیل نبود احراز هویت/شبکه ناموفق بود.

## ۱) تعیین تکلیف ادعای ۱۳۲ ماه
- ادعای ۱۳۲ ماه در گزارش‌ها یافت نشد: **False**
- V1 شامل ۱۴۲ ماه (۷ PASS + ۱۳۵ PWF)؛ V2 دارای ۱۴۲ PASS (۷ اصلی + ۱۳۴ قاعده + ۱ تقویم).
- اشتراک V1/V2: ۱۴۱ ماه؛ فقط V1: `2015-07`؛ فقط V2: `2011-12`.
- ارتقای واقعی: **۱۳۵** ماه، نه ۱۳۲.

## ۲) بازممیزی مستقل ۱۴۲ ماه PASS نسخهٔ ۲
- بررسی‌شده: **142** | تأییدشده: **142** | ردشده: **0**
- V2 دست‌نخورده: **True** (fingerprint قبل `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`، بعد `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`)
- دسته‌ها: `{'volume_rule_promotion': 134, 'calendar_closure_correction': 1, 'original_pass': 7}`

## ۳) مجموعهٔ جدید V3
- ماه‌ها: **142** | ردیف BID: **5,192,118** | ردیف ASK: **5,192,118**
- فایل‌های Parquet: **284** | ورودی‌های SHA256SUMS: **286**
- read-back مستقل V3: **PASS** | خطاها: `[]`
- اثر انگشت V3: `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`
- طبقه‌بندی کل (مجموعهٔ V3): `{'PASS': 142, 'PASS_WITH_FLAGS': 1, 'QUARANTINED': 2, 'INCOMPLETE': 44, 'NOT_VERIFIED': 95}` (این ۹۵ ماه شامل ۲۰۰۳-۰۵ تا ۲۰۱۱-۰۳ است؛ ۲۰۱۱-۰۴ در V3 وضعیت INCOMPLETE دارد، نه NOT_VERIFIED).

## ۴) SHA-256 دادهٔ خام و نسخه‌های قبلی
- `raw_data_untouched`: **True** (M1=570، quarantine=568، tarهای ماهانه=121)
- V1 دست‌نخورده: **True** (fingerprint `595fde58e70ec9915314d4878a925c7aac1bab20da5ea8eef11997bbd1d833dd`)
- V2 دست‌نخورده: **True** (fingerprint `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`)

## ۵) مرحلهٔ دوم — ۴۴ ماه INCOMPLETE
- از گزارش‌های موجود نسخهٔ ۲ استفاده شد؛ جست‌وجوی تکراری انجام نشد.
- هیچ منبع مستقل جدیدی برای دقیقه‌های مفقود پیدا نشد؛ همهٔ ۴۴ ماه INCOMPLETE ماندند؛ ۰ ردیف افزوده شد.
- `2012-12` و `2019-03` قرنطینه ماندند؛ `2015-07` با هشدار Volume صفر غیرمسطح خارج از V3 ماند. فهرست بازنگری ۹۵ ماه پیش از ۲۰۱۱ در ریشه دارای ۹۶ ماه (۲۰۰۳-۰۵ تا ۲۰۱۱-۰۴) است، اما در مجموعهٔ V3 ماه ۲۰۱۱-۰۴ وضعیت INCOMPLETE دارد؛ در نتیجهٔ طبقه‌بندی V3 NOT_VERIFIED=۹۵ (۲۰۰۳-۰۵ تا ۲۰۱۱-۰۳).

## ۶) آزمون‌ها (اجرای واقعی)
- `python3 -m unittest tests.test_xauusd_claim_audit_v3 tests.test_xauusd_staged_repair tests.test_xauusd_research_clean -v` → **Ran 18 tests — OK** (خروجی: `test_claim_v3.txt`).
- `python3 -m unittest tests.test_audit_xauusd_flat_archive tests.test_strict_archive_audit tests.test_archive_coverage_gate tests.test_xauusd_quarantine tests.test_xauusd_m1_calendar_evidence -v` → **Ran 17 tests — OK** (خروجی: `test_regression_related_v3.txt`).
- `python3 scripts/xauusd_claim_audit_v3.py verify` → exit **0**، `ok=true`، `checked_months=142`، `checked_parquet_files=284`، ردیف BID/ASK هر کدام **5,192,118**، `sha256sums_entries=286`، `errors=[]` (خروجی: `cli_verify_v3.txt`).
- `sha256sum -c SHA256SUMS.txt` در V3، V2 و V1: هر سه **286 OK / 0 FAILED** (خروجی‌ها: `sha256sums_v3_check.txt`، `sha256sums_v2_check.txt`، `sha256sums_v1_check.txt`).
- `raw_data_untouched=true`، V1 دست‌نخورده و V2 دست‌نخورده (جزئیات: `raw_sha256_proof_v3.json`).
- اجرای کامل `unittest discover` در این مأموریت تکرار نشد؛ Baseline قبلی ۱۰ خطای ازپیش‌موجود و نامرتبط داشت. خلاصه در `test_summary.json`.

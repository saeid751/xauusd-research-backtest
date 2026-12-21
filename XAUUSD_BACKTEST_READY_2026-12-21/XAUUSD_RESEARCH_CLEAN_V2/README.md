# XAUUSD_RESEARCH_CLEAN_V2

مجموعهٔ مستقل و پاک XAUUSD (M1، BID و ASK جدا) نسخهٔ ۲ — فقط ماه‌های **PASS**.

## تفاوت با نسخهٔ ۱
- نسخهٔ قبلی `XAUUSD_RESEARCH_CLEAN` دست‌نخورده حفظ شد (۱۴۲ ماه PASS/PASS_WITH_FLAGS، ۵٬۱۹۴٬۴۵۹ ردیف در هر سمت).
- در نسخهٔ ۲ فقط ماه‌های PASS وارد می‌شوند: **142** ماه، **5,192,118** ردیف BID و **5,192,118** ردیف ASK.
- مجموعه شامل `2011-12` است که با اصلاح مستند پنجرهٔ بستهٔ تعطیلات از INCOMPLETE به PASS رسید (بدون افزودن حتی یک ردیف داده).
- ماه `2015-07` با وجود ارتقای قاعدهٔ Flat OHLC، به‌دلیل هشدار حل‌نشدهٔ Volume صفر غیرمسطح (`PASS_WITH_FLAGS`) در نسخهٔ ۲ نیست.
- قاعدهٔ Flat OHLC + Volume مثبت اصلاح شد: این ردیف‌ها طبق تعریف Volume نقل‌قول Dukascopy اطلاعاتی‌اند و هشدار کیفیت نیستند.

## مشخصات
- بازهٔ ماه‌های موجود در آرشیو منبع: `2003-05` تا `2026-12` (۲۸۴ ماه تقویمی یکتا)
- ماه‌های واردشده: `2011-05` تا `2026-11` (غیرپیوسته، با ترتیب تاریخی)
- آرشیو ثابت ممیزی‌شده: `release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz` (SHA-256 `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`)
- ستون‌ها: `timestamp_utc`، `timestamp_ms`، `open`، `high`، `low`، `close`، `volume`
- ساختار: `year=YYYY/month=MM/{bid,ask}.parquet`

## طبقه‌بندی کل ۲۸۴ ماه در ممیزی نسخهٔ ۲
| وضعیت | تعداد |
|---|---:|
| PASS | 142 |
| PASS_WITH_FLAGS | 1 |
| QUARANTINED | 2 |
| INCOMPLETE | 44 |
| NOT_VERIFIED | 95 |

ماه‌های خارج از مجموعه در `manifest.json` بخش `excluded_months` با علت آمده‌اند. هیچ داده خامی تغییر نکرده است.

## کنترل و read-back
```bash
python3 scripts/xauusd_staged_repair.py verify --dataset-dir XAUUSD_RESEARCH_CLEAN_V2
```

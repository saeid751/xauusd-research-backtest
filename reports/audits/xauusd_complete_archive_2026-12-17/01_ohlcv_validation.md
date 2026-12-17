# ۱) اعتبارسنجی کامل OHLCV — ۵۶۶ فایل

## نتیجه
**وضعیت کنترل ساختاری: PASS** — 566 فایل CSV، 20,729,298 ردیف (10,364,649 BID + 10,364,649 ASK)، 0 خطای ساختاری.

- منبع: آرشیو موجود `XAUUSD_COMPLETE_DATA.tar.gz` (SHA-256 ثابت `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`)؛ بدون دانلود مجدد و بدون تغییر داده خام.
- بازه: `2003-05-05T00:01:00Z` تا `2026-11-30T23:59:00Z`؛ ۲۸۳ ماه، ۵۶۶ فایل (۲۸۳ BID + ۲۸۳ ASK).
- روش: اعتبارسنجی خط‌به‌خط سخت‌گیرانه با Python (بدون `dropna`، بدون مرتب‌سازی خودکار، بدون حذف تکرار، بدون اصلاح داده).
- کد: `scripts/audit_xauusd_complete_archive.py`؛ تست واحد: `tests/test_audit_xauusd_complete_archive.py` (۲۵ تست PASS، شامل ۶ تست regression مرز launch آوریل ۲۰۱۱ و ۲ تست regression کشف ۷۷ دقیقه انتهای سشن).
- جزئیات هر ۵۶۶ فایل: `data/ohlcv_validation.json` و `data/ohlcv_file_results.csv`.

## چک‌لیست کنترل‌ها
| کنترل | نتیجه |
|---|---|
| SHA-256 آرشیو با sidecar | PASS |
| هش فایل‌های کنترل (README، manifest.json، manifest.csv) | PASS |
| حضور همه فایل‌های manifest بدون فایل اضافه/کم | PASS |
| هش ۵۶۶ فایل CSV مطابق manifest | PASS |
| تعداد ردیف ۵۶۶ فایل مطابق manifest | PASS |
| اندازه بایت ۵۶۶ فایل مطابق manifest | PASS |
| هدر دقیق `timestamp,open,high,low,close,volume` | PASS |
| همه مقادیر OHLCV عددی و متناهی (NaN/Inf صفر) | PASS |
| همه قیمت‌های OHLC مثبت | PASS |
| هندسه OHLC: `high >= max(open,close,low)` و `low <= min(open,close,high)` و `high >= low` | PASS |
| Volume منفی صفر | PASS |
| Timestamp تکراری صفر | PASS |
| ترتیب صعودی اکید timestamp | PASS |
| همه timestampها مضرب دقیقه (۶۰٬۰۰۰ms) | PASS |
| همه timestampها داخل پنجره ماه فایل | PASS |
| تطبیق دقیق timestampهای Bid و Ask | PASS |
| Spread منفی در هیچ‌یک از چهار فیلد OHLC صفر | PASS |

## آمار تفصیلی
| شاخص | BID | ASK |
|---|---:|---:|
| تعداد فایل | ۲۸۳ | ۲۸۳ |
| تعداد ردیف | 10,364,649 | 10,364,649 |
| حجم بایت CSV | 570,880,564 | 570,852,096 |
| ردیف Volume صفر (کل) | 2,357,112 | 2,357,112 |
| Volume صفر با OHLC مسطح (filler) | 2,357,095 | 2,357,095 |
| Volume صفر با OHLC غیرمسطح | 17 | 17 |
| OHLC مسطح با Volume مثبت | 24,817 | 24,209 |
| ردیف active (تغییر قیمت یا Volume>0) | 7,982,737 | 7,983,345 |

- ردیف تکراری: `0`؛ خروج از ترتیب: `0`؛ timestamp غیرهم‌تراز با دقیقه: `0`.
- خطاهای شمارش‌شده: `{}`؛ نمونه خطا: `0` مورد (هیچ).
- هر ۵۶۶ فایل با manifest (تعداد ردیف، بایت، first/last timestamp، SHA-256) و با `SHA256SUMS.txt` مطابق‌اند؛ هش قبل/بعد همه یکسان است (`07_raw_sha256_proof.md`).

## تطبیق دقیق Bid و Ask
- تطبیق timestamp در هر ۲۸۳ ماه: `283/۲۸۳`؛ کل ردیف‌ها: BID `10,364,649` = ASK `10,364,649`؛ timestampهای فقط-BID/فقط-ASK: صفر.
- Spread منفی در `open/high/low/close`: `{'open': 0, 'high': 0, 'low': 0, 'close': 0}`؛ spread منفی close: `0`؛ spread صفر close: `0`.
- میانگین spread کل: `0.464312`؛ کمینه: `0.001000`؛ بیشینه: `14.740000`.
- اختلاف Volume بین BID و ASK: `7,801,683` ردیف. طبق FAQ رسمی Dukascopy، Volume مجموع حجم‌های Best Bid یا Best Ask در دوره است (حجم سمت سفارش، نه executed trade volume). Bid و Ask دو سمت متفاوت دفتر سفارش‌اند؛ بنابراین اختلاف Volume بین دو سمت خطا نیست و فقط ثبت می‌شود.

## نکات مرزی (خطا نیستند)
- Volume صفر غیرمسطح ۱۷+۱۷ ردیف ژوئیه ۲۰۱۵: جزئیات در `05_volume_2015_07.md`؛ مقدار خام دست‌نخورده است.
- ردیف‌های OHLC مسطح با Volume مثبت (24,817 BID / 24,209 ASK): در محدوده قواعد OHLCV خطا نیستند، ولی معنای Volume آن‌ها با سند مستقل تأیید نشده و در هشدارها ثبت شده‌اند.
- شکاف‌های زمانی: در `02_gap_classification_812.md` و `03_monthly_coverage_127.md`؛ شکاف زمانی «خطای ساختاری ردیف» نیست، اما در پوشش مورد انتظار بررسی شده است.

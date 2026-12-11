# XAUUSD Research & Backtest

پروژه پژوهش داده‌محور اونس جهانی طلا با هدف ساخت دیتاست تاریخی قابل‌ردیابی، تعریف دقیق قواعد معاملاتی، بک‌تست بدون نگاه به آینده و اعتبارسنجی خارج از نمونه.

## Research Hub
برای معماری پژوهش چندبازاره، تخصیص نقش مدل‌ها، ثبت آزمایش‌ها و برنامه توسعه بازارهای بعدی به [Research Hub](research-hub/README.md) مراجعه کنید.

## وضعیت داده
- نماد: XAUUSD (Gold vs US Dollar)، نه XAUUSDT.
- منبع اصلی: Dukascopy از طریق dukascopy-node نسخه ثابت 1.52.0.
- داده پایه: M1، با دریافت جداگانه Bid و Ask.
- timestampها UTC و به‌صورت Unix epoch milliseconds هستند.
- بازه هدف: از قدیمی‌ترین تاریخ قابل‌دسترسی واقعی منبع تا آخرین ماه کامل؛ پوشش واقعی باید با Manifest و ممیزی شکاف‌ها تأیید شود.

## ساختار واحد
- فایل‌های خام در محیط اجرا: `data/raw/dukascopy/{bid,ask}/`
- فایل‌های مشتق‌شده: `data/processed/`
- گزارش‌های کنترل کیفیت: `reports/data_quality/`
- GitHub Releases: آرشیو دائمی ماهانه، هر بسته شامل Bid، Ask و Manifest دارای SHA-256.
- Git tree: کد، مستندات، گزارش‌های کوچک و شاخص‌ها؛ نه CSVهای حجیم.
- GitHub Actions artifacts فقط موقت‌اند و منبع اصلی آرشیو نیستند.

## استخراج و ذخیره‌سازی
Workflow اصلی: `Actions → XAUUSD monthly extraction and durable archive`.
ابتدا آزمون‌های رگرسیون اجرا می‌شوند. برای هر ماه ابتدا Release قبلی بررسی می‌شود؛ اگر معتبر باشد از همان استفاده می‌شود و دانلود مجدد انجام نمی‌شود. فقط ماهی که Release دقیق آن وجود ندارد استخراج و پس از اعتبارسنجی در یک Release مستقل ذخیره می‌شود.

هر اجرای Workflow حداکثر ۶۰ ماه را می‌پذیرد. تاریخ پایان باید روز اول ماه باشد تا ماه ناقص وارد آرشیو نشود. تاریخ شروع نیز باید روز اول ماه باشد؛ فقط مرز اولیه منبع `2003-05-05` استثناست. این قاعده شناسهٔ یکتای هر بسته را ثابت نگه می‌دارد و مانع دانلود دوبارهٔ ماه با بازه‌های هم‌پوشان می‌شود.

## کنترل کیفیت
- اعتبارسنجی کامل CSV، نه صرفاً بررسی header.
- حداقل ردیف متناسب با طول بازه، timestamp معتبر، مرتب و یکتا.
- OHLC عددی، finite، مثبت و از نظر هندسی سازگار.
- تطبیق Bid/Ask و بررسی spread.
- SHA-256 و اندازه فایل در Manifest.
- ممیزی مستقل شکاف‌های ساعات معاملاتی با توجه به DST.
- هیچ forward-fill یا OHLC مصنوعی انجام نمی‌شود.

## بازسازی تایم‌فریم‌ها
پس از بازیابی Releaseهای معتبر، M5/M15/H1/H4/D1/W1 از M1 ساخته می‌شوند. فایل خام تغییرناپذیر می‌ماند و پاک‌سازی فقط در خروجی مشتق‌شده انجام می‌شود.

## پژوهش و بک‌تست
ICT، ساختار بازار، پرایس اکشن، اندیکاتورها و متغیرهای بنیادی به‌صورت فرضیه‌های مستقل و سپس ترکیبی آزمایش می‌شوند. هیچ برتری معاملاتی پیش از آزمون OOS، هزینه، پایداری و کنترل بیش‌برازش تأیید نمی‌شود.

## Active XAUUSD research target

- **Only active backtest scope:** the complete available M1 archive, 2003-05 through 2026-11 (283 months). No separate 10-year, one-year or 21-month backtest target.
- **Working branch:** `research/full-history-backtest-2003-2026`
- **Readiness and execution report:** [full-history validation report](reports/validation/xauusd_full_history_scope_and_readiness_2003-2026.md)
- **Canonical raw archive manifest:** [283-month archive manifest](data/output/xauusd_all/manifest.json)
- **Kaggle execution notebook:** [XAUUSD Full-History Corrected Backtest 2003-2026](https://www.kaggle.com/code/kbpl751/xauusd-full-history-corrected-backtest-2003-2026)

The full-history run uses zero-spread midpoint execution as the primary assumption, with a separate source BID/ASK sensitivity. Do not treat the EMA baseline as an ICT result.

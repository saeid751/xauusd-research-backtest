# گزارش ممیزی GitHub Actions — Ichimoku روی LiteFinance XAUUSD_l

تاریخ اجرا: 2027-01-01  
Workflow run: [53182779631](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53182779631)  
شاخه: `research/ichimoku-litefinance-demo-20270101`  
وضعیت اجرای ممیزی: **SUCCESS**

## نتیجهٔ دریافت آرشیو
- Release: `litefinance-xauusd-l-20261228`
- فایل: `LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz`
- اندازه: 79,310,569 bytes
- SHA-256 مورد انتظار و محاسبه‌شده: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5` — تطبیق کامل
- تعداد فایل‌های استخراج‌شده: 191؛ شامل 188 فایل ماهانهٔ M1 و فایل‌های manifest
- ساختار OHLC فایل‌های M1: `time, open, high, low, close, tick_volume, spread, real_volume`
- دادهٔ آرشیو Release فقط OHLC سمت Bid دارد؛ فایل‌های Ask OHLC در این آرشیو موجود نیست.
- manifest آرشیو، provenance را `UNVERIFIED; MT5 source/native-vs-derived status must be confirmed` علامت زده است. بنابراین برچسب LiteFinance XAUUSD_l از Release/نام فایل‌ها ثبت شده، اما native بودن تمام ردیف‌ها از manifest به‌تنهایی اثبات نمی‌شود.

## بررسی منبع جایگزین در GitHub
شاخهٔ `storage/xauusd-backtest-ready-2026-12-21` دارای 284 فایل Parquet (142 ماه Bid و Ask) و 5,192,118 ردیف در هر سمت است؛ اما README و manifest همان مجموعه، provider را صریحاً **Dukascopy** معرفی می‌کنند. این مجموعه برای این مأموریت جایگزین نشد و در هیچ محاسبه‌ای استفاده نشده است.

## بررسی سایر Releaseها
- فهرست Releaseهای مخزن نیز بررسی شد؛ تنها دارایی مشخصاً LiteFinance برای این نماد، آرشیو M1 بالا و یک bundle کوچک MN1 مشتق‌شده از M1 است. Release جداگانهٔ Ask M1 با هویت LiteFinance پیدا نشد.
- Releaseهای ماهانهٔ دیگر با عنوان عمومی XAUUSD/Bid-Ask، مدرک کافی برای انتساب به LiteFinance XAUUSD_l ندارند و به‌عنوان جایگزین استفاده نشدند.

## وضعیت بک‌تست
**بک‌تست اجرایی معتبر هنوز اجرا نشده است.** علت: برای اجرای منطبق با SPEC، Ask OHLC تاریخیِ همان منبع LiteFinance لازم است. ستون `spread` در فایل Bid به‌تنهایی Ask OHLC را بازسازی نمی‌کند؛ تبدیل آن به قیمت Ask بدون مشخصات point/tick و مسیر واقعی Ask، فرض‌سازی و غیرقابل‌قبول است.

هیچ نتیجهٔ سود، expectancy، PF، drawdown یا win-rate تولید یا ادعا نشده است. اجرای صرفاً Bid-only می‌تواند فقط diagnostic باشد و نباید به‌عنوان بک‌تست اجرایی گزارش شود.

## Artifact و کد ممیزی
- Artifact: `ichimoku-xauusd-l-source-inventory` (ID: `18419210637`)
- SHA-256 آرشیو در Artifact و log با Release تطبیق داده شد.
- کد: `github_runner/audit_release.py`
- خام‌ها فقط در runner استخراج و خوانده شدند؛ در مخزن بازنویسی نشدند.

## مرحلهٔ بعدی
بک‌تست کامل در GitHub Actions باید فقط پس از در دسترس بودن Ask M1 هم‌منبع LiteFinance اجرا شود؛ یا در صورت انتخاب diagnostic صریحاً Bid-only و غیرقابل‌استناد به‌عنوان عملکرد معاملاتی برچسب بخورد. استفاده از Dukascopy یا نماد طلای ۰ ممنوع است.

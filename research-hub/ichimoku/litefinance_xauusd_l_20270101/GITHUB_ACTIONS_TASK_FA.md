# دستور اجرای GitHub Actions — Ichimoku روی LiteFinance XAUUSD_l

این سند جایگزین هر دستور قبلی مبتنی بر Freebuff است. اجرای پژوهش و بک‌تست باید در GitHub Actions انجام شود؛ Freebuff در مسیر محاسبات دخالت ندارد.

## دامنه
- تنها نماد: LiteFinance `XAUUSD_l` (طلای ۱).
- دادهٔ مرجع: Release `litefinance-xauusd-l-20261228` و فقط داده‌هایی که provenance آن‌ها به همین نماد/بروکر قابل دفاع باشد.
- طلای ۰ صرفاً نماد نمایش اندیکاتور در پلتفرم است؛ وارد محاسبات نمی‌شود.
- دادهٔ Dukascopy، نمادهای دیگر، و دادهٔ دمو ممنوع است.

## اجرای GitHub
Workflow: [ichimoku-xauusd-l.yml](../../../../.github/workflows/ichimoku-xauusd-l.yml)

Run ممیزی اولیه: https://github.com/saeid751/xauusd-research-backtest/actions/runs/53182779631

کد runner در همین پوشهٔ `github_runner/` نگهداری می‌شود. دادهٔ خام در runner فقط خوانده شود و هرگز به branch commit نشود. خروجی‌های محاسباتی در Artifact و سپس در پوشهٔ پژوهش versioned ذخیره شوند.

## پیش‌شرط اجباری داده
ممیزی Release در 2027-01-01 با موفقیت انجام شد:
- SHA-256 آرشیو با digest رسمی Release تطبیق داشت.
- 191 فایل استخراج شد؛ 188 فایل M1 ماهانه و manifestها.
- OHLCهای موجود Bid هستند؛ ستون spread نیز در فایل CSV وجود دارد.
- Ask OHLC در Release archive پیدا نشد.
- provenance در manifest با عبارت UNVERIFIED مشخص شده است.

شاخهٔ storage شامل Bid/Ask Parquet است، اما manifest آن provider را Dukascopy ثبت می‌کند؛ بنابراین نباید برای این آزمایش استفاده شود.

## قاعدهٔ اجرا
تا زمانی که Ask OHLC تاریخی هم‌منبع LiteFinance و provenance لازم در GitHub در دسترس نباشد:
- بک‌تست اجرایی معتبر انجام/گزارش نشود.
- Ask از ستون spread یا با فرض point size ساخته نشود.
- در صورت اجرای تحلیل Bid-only، خروجی فقط diagnostic باشد و برچسب VALIDATED/PROFITABLE نگیرد.

پس از فراهم شدن دادهٔ لازم، سه خانواده A/B/C و تمام TFها، جهت‌ها، TPها، splitها، کنترل no-lookahead، هزینه‌ها و gateهای تعریف‌شده در SPEC جداگانه اجرا شوند. Lockbox تا تثبیت Validation باز نشود.

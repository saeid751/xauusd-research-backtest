# اجرای انتقال LiteFinance در Freebuff

اسکریپت `scripts/transfer_litefinance_archive.py` برای کشف فایل‌های موجود `XAUUSD_l`، ممیزی ساختاری، ساخت manifest/SHA256، بسته‌بندی و انتقال آرشیو به GitHub Release طراحی شده است.

## اجرا

ابتدا آزمون داخلی بدون دسترسی به داده:
```bash
python scripts/transfer_litefinance_archive.py --self-test
```

سپس اجرای واقعی:
```bash
python scripts/transfer_litefinance_archive.py
```

اگر مسیر منبع در mount دیگری است، آن را صریحاً اضافه کنید:
```bash
python scripts/transfer_litefinance_archive.py --root /path/to/MT5HistoryAudit/monthly_data
```

## رفتار ایمن
- فقط فایل‌های CSV که نام یا مسیرشان صریحاً شامل `XAUUSD_l` است انتخاب می‌شوند.
- فایل اصلی فقط خوانده می‌شود؛ هیچ ردیفی ساخته، اصلاح یا حذف نمی‌شود.
- CSVهای دارای خطای ساختاری مانع انتقال می‌شوند.
- داده‌ها وارد Git history نمی‌شوند؛ فقط به‌صورت asset در Release ضمیمه می‌شوند.
- Release موجود با همان tag بازنویسی نمی‌شود.
- پس از upload، asset دوباره از GitHub دریافت و SHA-256/حجم تطبیق داده می‌شود؛ سپس Release منتشر می‌شود.
- اعتبارنامه از Git credential helper یا متغیر محیطی موجود خوانده می‌شود؛ هرگز چاپ نمی‌شود.
- اگر منبع در Freebuff mount نباشد، اسکریپت با `BLOCKED_NO_SOURCE` متوقف می‌شود. دسترسی GitHub به‌تنهایی دسترسی به دیسک ویندوز را ایجاد نمی‌کند.

## محدودیت اعتبارسنجی
PASS در این اسکریپت فقط به معنی سلامت ساختاری CSV است؛ اصالت خروجی MT5، native/derived بودن تایم‌فریم‌ها، تقویم معاملاتی، gapهای تاریخی و backtest-readiness باید جداگانه بررسی شوند. این اسکریپت هیچ داده‌ای را به‌عنوان backtest-ready اعلام نمی‌کند.

# اثبات عدم تغییر داده خام — SHA-256 قبل و بعد

## آرشیو اصلی
- مسیر: `release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz`
- اندازه: 258,702,543 بایت
- SHA-256 قبل از اجرا: `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`
- SHA-256 بعد از اجرا: `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`
- نتیجه: یکسان — آرشیو تغییر نکرد
- تطبیق با sidecar (`XAUUSD_COMPLETE_DATA.tar.gz.sha256`): بله

## فایل‌های استخراج‌شده بررسی‌شده
- تعداد کل فایل‌های بررسی‌شده: 570 = 566 فایل CSV خام + 4 فایل کنترل (`README.md`، `manifest.json`، `manifest.csv`، `SHA256SUMS.txt`)
- فایل‌های بدون تغییر (هش قبل = هش بعد): 570 از 570
- فایل‌های تغییرکرده: 0
- تطبیق همه ۵۶۶ فایل CSV با manifest: بله
- تطبیق همه ۵۶۶ فایل CSV با SHA256SUMS: بله
- جدول کامل ۵۷۰ ردیف با هش قبل/بعد: `data/raw_sha256_proof.csv`
- JSON کامل قبل/بعد: `data/raw_sha256_before_after.json`
- خروجی خام مستقل دیگری در Workspace حذف/بازنویسی/اصلاح نشد؛ استخراج این اجرا فقط در پوشه موقت `/tmp` انجام و سپس پاک شد.

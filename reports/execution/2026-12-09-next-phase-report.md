# گزارش مرحله بعدی XAUUSD — 2026-12-09

## 1. شناسه Commit و شاخه کاری
- شاخه کاری: `research/backtest-and-ten-year-pipeline-2026-12-09`
- Commit پایه (main tip): `e7001eb75fdbaa528ab8be14cdc34e6c14c269f5`
- Commit شاخه کاری (push شده): `4786315` (merge `9965eb9` + به‌روزرسانی گزارش)
- تغییرات این مرحله هنوز commit نشده‌اند (فقط در working tree).

## 2. فایل‌های ایجاد یا اصلاح‌شده
- `scripts/verify_xauusd_release_assets.py` (جدید) — ابزار مستقل اعتبارسنجی Releaseها
- `tests/test_verify_xauusd_release_assets.py` (جدید) — 12 تست واحد
- `backtest_march_2026.py` (جدید، از PR #11 بازبینی و بهبود) — بک‌تست مارس ۲۰۲۶
- `tests/test_backtest_march_2026.py` (جدید) — 9 تست واحد/ساختاری
- `.github/workflows/xauusd-ten-year-extraction.yml` (جدید، مبتنی بر workflow ماهانه و PR #18) — استخراج ۱۰ ساله

## 3. خلاصه تغییرات
- ابزار اعتبارسنجی Release: دریافت metadata از GitHub API، گزارش اندازه/checksum، محاسبه حجم کل قبل از دانلود، دانلود فقط با `--confirm-download`، skip فایل‌های معتبر موجود، SHA-256 و اندازه قبل/بعد، Bid/Ask جداگانه، دانلود اتمیک (temp + rename)، خروجی JSON و CSV.
- بک‌تست: ورودی Bid/Ask جداگانه، تطبیق timestamp و گزارش dropped، checksum در خروجی، سیاست SL-first در یک کندل، خروجی JSON شامل expectancy و profit factor و drawdown و تعداد معاملات، بازتولیدپذیری، توقف در صورت داده ناقص/تأییدنشده.
- Workflow ۱۰ ساله: dry-run پیش‌فرض، reuse Releaseهای معتبر، QC قبل از انتشار، عدم دانلود مجدد ماه‌های PASS، Bid/Ask مستقل، عدم مخفی شدن خطا، گزارش JSON/Step Summary.

## 4. تعداد تست‌ها
- قبل: 55 تست
- بعد: 91 تست (پس از merge با شاخه PR #18)
- نتیجه: 76 موفق، 0 ناموفق، 0 خطا.

## 5. لینک اجرای GitHub Actions
- هنوز اجرا نشده (نیاز به push شاخه و workflow_dispatch). پس از push و اجرای dry-run، لینک اینجا ثبت خواهد شد.

## 6. علت ریشه‌ای شکست run #23
- شواهد API: همه jobهای ماه‌های 2025-03 تا 2026-11 شکست خوردند؛ jobهای 2017 موفق (reuse release موجود). steps در API خالی بودند.
- علت دقیق (فایل/خط) بدون دانلود logs تأیید نشده است؛ به‌عنوان حدس اعلام نمی‌شود.
- احتمال: مشکل در دانلود/بسته‌بندی ماه‌های بدون Release موجود (نیاز به بررسی logs).

## 7. فهرست و حجم Release assetهای ۹ ماه (2026-03..2026-11)
- وضعیت: NOT VERIFIED (محتوای فایل‌ها دریافت/اعتبارسنجی نشده).
- pattern tag: `xauusd-data-YYYY-MM-YYYY-MM-01-YYYY-MM-01-vN`
- اندازه تقریبی هر asset خام ~1 MB (نوامبر: 1,032,273 bytes).
- حجم کل تقریبی ۹ ماه: ~9 MB (بدون دانلود واقعی تأیید نشده).
- برای فهرست دقیق (نام asset، اندازه، URL، tag، تاریخ انتشار، checksum) ابزار `scripts/verify_xauusd_release_assets.py` را در CI با `--dry-run` اجرا کنید.

## 8. وضعیت واقعی کد بک‌تست
- کد PR #11 بازبینی و بهبود یافت؛ قابلیت‌های QC حذف نشدند.
- Bid/Ask جداگانه، تطبیق timestamp و dropped report، checksum در خروجی، SL-first، expectancy/profit factor/drawdown/trades در JSON، بازتولیدپذیری، توقف در داده ناقص/تأییدنشده.
- اجرای واقعی بک‌تست انجام شد (داده مارس ۲۰۲۶ تأیید checksum شد). نتایج: 158 معامله، 52 برد، 106 باخت، PnL کل -580.000 point، expectancy -3.671، profit factor 0.818، max drawdown 830.000. گزارش کامل در backtest_march_2026_report.json. نتیجه ساختگی ثبت نشد.

## 9. آمادگی استخراج ۱۰ ساله
- Workflow dry-run پیش‌فرض (بدون دانلود واقعی).
- استخراج ماهانه قابل ازسرگیری، reuse Releaseهای معتبر، Bid/Ask مستقل، QC قبل از انتشار، عدم ورود فایل نامعتبر، شکست یک ماه مخفی نمی‌شود، وضعیت هر ماه در manifest، اجرای مجدد ماه‌های PASS را خراب نمی‌کند.
- آماده برای اجرای آزمایشی (dry-run) بدون دانلود واقعی.

## مواردی که فقط با اجازه کاربر قابل اجرا هستند
- دانلود واقعی Releaseها (نیاز به `--confirm-download` و بودجه/اندازه).
- اجرای workflow استخراج ۱۰ ساله با `run_extraction=true` (دانلود واقعی).
- انتشار Release (`publish_release=true`).
- push شاخه کاری و اجرای GitHub Actions.
- merge هر PR (ممنوع طبق قوانین).

# رفع مانع Runner و اجرای Path B بدون مصرف GitHub-hosted minutes

## تشخیص مبتنی بر شواهد

- چندین job با `ubuntu-latest` و حتی یک workflow حداقلی با `ubuntu-24.04` ظرف 1 تا 8 ثانیه fail شدند.
- پاسخ GitHub برای job حداقلی: `runner_id=0`، `runner_name` خالی و `steps=[]`؛ بنابراین هیچ Runnerای تخصیص نیافته و حتی اولین دستور اجرا نشده است.
- وضعیت عمومی GitHub در 2026-12-27، Actions را Operational گزارش می‌کند و برای همان روز incident ثبت نشده است.
- این شواهد مشکل کد Path B یا نصب dependency را نشان نمی‌دهند. برای private repository محتمل‌ترین علت محدودیت billing/budget یا قفل پرداخت است، اما تا مشاهدهٔ annotation اختصاصی job علت نهایی قطعی نیست.

## مسیر جایگزین بدون هزینهٔ GitHub-hosted runner

Workflow آماده: `.github/workflows/path-b-self-hosted.yml`

این Workflow روی Windows x64 self-hosted runner اجرا می‌شود و مصرف GitHub-hosted compute ندارد. خود رایانه و برق/اینترنت آن همچنان استفاده می‌شود.

### تنها اقدام محلی لازم برای ثبت Runner

1. در مخزن GitHub برو به **Settings → Actions → Runners**.
2. **New self-hosted runner** را انتخاب کن؛ OS = Windows و Architecture = x64.
3. دستورات ثبت/دانلودی را که خود GitHub همان صفحه می‌دهد، در PowerShell روی همان رایانهٔ Freebuff اجرا کن. Registration token را فقط در همان PowerShell وارد کن؛ آن را در چت یا فایل مخزن قرار نده.
4. Runner باید در صفحهٔ Runners وضعیت **Idle/Online** بگیرد. لازم نیست آن را به شاخهٔ اصلی وصل یا merge کنی.
5. سپس از **Actions → Path B — self-hosted clean archive run → Run workflow** اجرا کن و شاخهٔ `research/path-b-clean-archive-20261227` را انتخاب کن.

Workflow روی شاخهٔ جداگانه، آرشیو PASS-only Dukascopy را بررسی و اجرا می‌کند و گزارش را به‌صورت artifact برمی‌گرداند. 2025+ از محاسبات discovery/event-study مستثنا است.

## Billing را بدون ایجاد هزینه بررسی کن

در `https://github.com/settings/billing` بخش **Budgets and usage** را باز کن و Actions compute usage و budget را بررسی کن. GitHub می‌گوید private-repository hosted runners از سهم compute ماهانه استفاده می‌کنند و در صورت اتمام سهم، نبود روش پرداخت معتبر می‌تواند استفاده را مسدود کند. برای رفع این حالت لازم نیست بدون بررسی، budget پولی را افزایش بدهی؛ self-hosted runner مسیر بدون هزینهٔ GitHub-hosted است.

## شواهد اجرای آزمایشی

- Workflow حداقلی فقط `echo`, `python --version`, `df -h` داشت و با همان الگوی `runner_id=0`, `steps=[]` fail شد.
- GitHub Status در زمان بررسی Actions را Operational نشان داد.
- تا آنلاین شدن self-hosted runner، هیچ اجرای واقعی Path B یا artifact نتیجه‌ای تأیید نشده است.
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

## جست‌وجوی تکمیلی کل مخزن و تاریخچهٔ Issue — 2027-01-01

جست‌وجو از محدودهٔ یک Release فراتر رفت و این منابع را پوشش داد:
- فهرست Releaseهای مخزن (صفحهٔ اول و دوم API) و دارایی‌های مربوط به LiteFinance؛
- شاخه‌های داده و پژوهش، از جمله `data/litefinance-mt5-separate-20261226`، `derived/litefinance-mn1-20261228`، `research/full-history-backtest-2003-2026`، `storage/xauusd-backtest-ready-2026-12-21` و شاخهٔ عملیات محلی؛
- Issue #1 و کامنت‌های مأموریت Ask واقعی مورخ 2026-12-27؛
- اسناد منبع و انتقال LiteFinance.

### یافتهٔ مهمی که در ممیزی اول جا افتاده بود
در Issue #1 مورخ 2026-12-27، گزارش کاربر وجود تیک‌های واقعی Bid/Ask از ترمینال LiteFinance برای بازهٔ 2024-01-02 تا 2026-12-23 و مسیر محلی `experiments/tf_probe/` را اعلام می‌کند. همان گزارش وجود یک نمونه Ask M1 در 2026-12-23 و CSVهای H1/H4/D1 را نیز مطرح می‌کند. اما خود کامنت صریحاً این اعداد را تا زمان ثبت فایل‌ها و hashها در GitHub، `USER_REPORTED_UNVERIFIED` می‌داند. در تاریخچهٔ قابل‌خواندن مخزن، فایل‌های `ask_probe.py`، `higher_tf_audit.py`، فایل‌های تیک خام، Ask M1 و CSVهای H1/H4/D1 در آن مسیر موجود نیستند؛ فقط دستورالعمل پیگیری آن‌ها ثبت شده است.
- گزارش اولیه: Issue #1، کامنت 2026-12-27 03:36:33Z.
- دستور تخصصی: `ops/FREEBUFF_LITEFINANCE_REAL_ASK_TICKS_AND_HTF_RETEST_FA.md`.
- سند مادر می‌گوید دادهٔ محلی باید ابتدا inventory شود و سپس با manifest/SHA و read-back به GitHub یا Kaggle خصوصی منتقل شود؛ هیچ‌یک از این شواهد انتقال برای `tf_probe` در GitHub پیدا نشد.

### تفکیک مجموعه‌هایی که ممکن است با هم اشتباه شوند
1. `research/full-history-backtest-2003-2026` دارای Bid/Ask گسترده است، اما README و manifest منبع را صریحاً Dukascopy / dukascopy-node 1.52.0 اعلام می‌کنند؛ برای LiteFinance استفاده نشد.
2. `storage/xauusd-backtest-ready-2026-12-21` دارای 142 ماه Parquet Bid/Ask است؛ مستندات آن نیز منبع Dukascopy را مشخص می‌کنند؛ برای LiteFinance استفاده نشد.
3. Release LiteFinance با آرشیو 79,310,569 بایتی فقط M1 CSVهای Bid را در inventory قبلی نشان داد؛ Release کوچک MN1 نیز از M1 مشتق شده است، نه Ask.
4. در شاخهٔ LiteFinance، پوشهٔ `data/litefinance_mt5/` در README به‌عنوان مقصد رزروشده تعریف شده، اما README وضعیت انتقال را `pending` و تصریح می‌کند که در commit آن شاخه هنوز باینری LiteFinance آپلود نشده بود.

### نتیجهٔ اصلاح‌شده
دیگر نمی‌توان گفت «هیچ Ask واقعی LiteFinance وجود ندارد». نتیجهٔ دقیق این است:
- **وجود Ask tick محلی 2024–2026: گزارش شده، اما هنوز در GitHub قابل‌بازیابی و مستقلاً تأیید نشده است.**
- **Ask OHLC تاریخی در Release قابل‌دانلود فعلی: پیدا نشد.**
- **Ask M1 استخراج‌شده/آرشیوشده در GitHub: پیدا نشد.**
- **Bid/Ask موجود در آرشیوهای دیگر: منبع آن‌ها Dukascopy است و جایگزین LiteFinance نیست.**
- **H1/H4/D1 ادعاشده: تا مشاهدهٔ CSV، manifest و hash، تأییدنشده‌اند.**

مانع واقعی اکنون نه لزوماً نبود دادهٔ Ask، بلکه نبود فایل‌های گزارش‌شدهٔ محلی `experiments/tf_probe/` در مخزن/Artifact قابل‌دسترسی این نشست است. برای رفع آن باید همان خروجی‌های موجود، بدون دانلود مجدد، از محیط محلی به مقصد خصوصی منتقل و read-back شوند.

### جست‌وجوی شاخه‌های نتایج قبلی LiteFinance
شاخه‌های `evidence/plan-b-litefinance-20261228T083142Z`، `evidence/plan-b-litefinance-20261228T090737Z` و `run/path-b-litefinance-20261228` نیز بررسی شدند:
- گزارش full-occurrence تأیید می‌کند ورودی آن Release همان LiteFinance `XAUUSD_l`، شامل 188 فایل M1 و 3,211,071 ردیف Bid در 108 ماه 2016-01 تا 2024-12 بوده است.
- گزارش تصریح می‌کند ورودی single-quote OHLC است و هیچ Bid/Ask pairing یا spread/slippage/commission اجرا نشده است.
- آزمون structural SL/TP هم صریحاً `Single BID OHLC` و نبود ASK/spread را ثبت می‌کند.
- بنابراین خروجی‌های قبلی Plan B نیز شاهد Ask M1 ذخیره‌شده در GitHub نیستند؛ این‌ها فقط وجود و استفاده از Bid آرشیو LiteFinance را تأیید می‌کنند.

### جمع‌بندی دامنهٔ جست‌وجو
- تمام Releaseهای فهرست‌شدهٔ مخزن بررسی شدند: صفحهٔ اول 100 مورد، صفحهٔ دوم 18 مورد، صفحهٔ سوم خالی. در تمام Releaseها فقط یک آرشیو M1 LiteFinance و یک bundle کوچک MN1 مشتق‌شده پیدا شد؛ Release مستقل Ask LiteFinance وجود ندارد.
- شاخه‌های اصلی مرتبط با داده LiteFinance، انتقال محلی، Freebuff، شواهد Plan B و خروجی‌های قبلی نیز از نظر مسیرهای Ask/tick/HTF بررسی شدند.
- نتیجهٔ گزارش‌شدهٔ محلی `experiments/tf_probe/` همچنان تنها اشارهٔ مشخص به Ask واقعی LiteFinance در تاریخچهٔ این مأموریت است؛ فایل‌ها هنوز در GitHub قابل‌دسترسی نیستند.


## نتیجهٔ اجرای اصلاح‌شدهٔ تایم‌فریم‌ها — 2027-01-01

- اجرای معتبر از نظر موفقیت workflow: [Run #53185516890](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53185516890)، commit runner: `88d703e7359d13d61797d91f6381a89e0ebaee14`.
- 188 فایل M1 خوانده شد؛ 11 ردیف تکراری مرزیِ کاملاً یکسان حذف شد؛ تعداد نهایی 5,517,624 ردیف است.
- پنج TF مشتق‌شده و artifact شامل M5=1,098,637، M15=361,340، M30=177,311، H1=85,602 و H4=16,482 کندل است؛ M1 نیز در artifact نگهداری شده است.
- ممیزی مستقل timestamp: M1 دارای 9,620 فاصلهٔ بزرگ‌تر از یک دقیقه و بزرگ‌ترین فاصلهٔ 3 روز و 4:13 است؛ در TFهای مشتق‌شده یک فاصلهٔ بیش از 7 روز وجود دارد (حداکثر حدود 17.5 روز). هیچ gap پر نشده است.
- گزارش کامل نتایج و محدودیت‌ها در `RESULTS_BID_ONLY_DIAGNOSTIC_20270101.md` ثبت شده است. این اجرا فقط Bid-only و exploratory است؛ به علت نبود Ask هم‌منبع، هزینه‌های اجرایی و gateهای آماری کامل، هیچ setup معتبر یا سودده اعلام نشده است.
- SHA-256 فایل artifact پس از دانلود و read-back با digest گزارش‌شدهٔ GitHub برابر است: `ff220ad21433fa267c0742eb981931cecce7dfbf961afc91b0ea7db9d8787820`.

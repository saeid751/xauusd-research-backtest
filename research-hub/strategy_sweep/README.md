# XAUUSD Strategy Sweep — Freebuff runner

این ابزار روی دیتاست موجود PASS-only نسخه V2 اجرا می‌شود؛ داده را دوباره از Dukascopy دانلود نمی‌کند و هیچ فایلی از آرشیو خام یا شاخه storage را تغییر نمی‌دهد.

## اجرا در Freebuff

از ریشهٔ مخزن، پس از دریافت شاخهٔ کد:

\`\`\`bash
git fetch origin research/xauusd-mtf-method-sweep-2026-12-24
git worktree add --detach ../xauusd-sweep-code FETCH_HEAD
# Only if the V2 data branch is not already available locally:
git fetch origin storage/xauusd-backtest-ready-2026-12-21
git worktree add --detach ../xauusd-sweep-data FETCH_HEAD
cd ../xauusd-sweep-code
python -m pip install pandas==2.2.3 numpy==2.2.3 pyarrow==19.0.1 pytest==8.3.4
python -m pytest -q research-hub/strategy_sweep/test_strategy_sweep.py
\`\`\`

مسیر کپی محلی موجود از دیتاست V2 را مشخص کن:

\`\`\`bash
export XAUUSD_DATA_ROOT="/PATH/TO/XAUUSD_RESEARCH_CLEAN_V2"
python research-hub/strategy_sweep/run_xauusd_method_sweep.py --output reports/xauusd-method-sweep\npython research-hub/strategy_sweep/summarize_results.py --input reports/xauusd-method-sweep
\`\`\`

PowerShell:

\`\`\`powershell
$env:XAUUSD_DATA_ROOT = "D:\\PATH\\XAUUSD_RESEARCH_CLEAN_V2"
python research-hub/strategy_sweep/run_xauusd_method_sweep.py --output reports/xauusd-method-sweep
\`\`\`

اگر پوشهٔ محلی وجود ندارد، برنامه متوقف می‌شود و هیچ دانلودی انجام نمی‌دهد. دریافت شاخهٔ storage از GitHub یک انتقال یک‌بارهٔ حدود 340.6 MB است؛ دستور fetch بالا فقط در صورتی اجرا شود که این انتقال را تأیید کرده باشی. این کار داده را از شاخهٔ ذخیره‌سازی موجود می‌آورد و هیچ دانلود مجددی از Dukascopy انجام نمی‌دهد.

## دامنه

- نماد: XAUUSD Spot؛ دیتاست Dukascopy M1 Bid/Ask.
- fingerprint: \`6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c\`
- 142 ماه PASS غیرپیوسته؛ 5,192,118 ردیف برای هر سمت BID و ASK.
- همهٔ 284 فایل Parquet با SHA256 و manifest کنترل می‌شوند.
- M1، M5 و M15 جداگانه تست می‌شوند؛ M5/M15 فقط از تعداد کامل M1 پیوسته ساخته می‌شوند.
- سیگنال فقط پس از بسته‌شدن کندل؛ ورود و خروج همهٔ معاملات Long و Short روی Mid = (Bid+Ask)/2؛ اسپرد پایه دقیقاً صفر است.
- مدل Mid-price برای تمام 142 ماه PASS و هر سه تایم‌فریم M1/M5/M15 یکسان اعمال می‌شود؛ هیچ ماهی با قیمت‌گذاری متفاوت باقی نمی‌ماند.
- Bid/Ask خام فقط برای کنترل صحت، هم‌زمانی و محاسبهٔ سناریوهای تنش 1.5x و 2.0x نگهداری می‌شود؛ این هزینه‌ها از نیم‌اسپرد ورود و خروج محاسبه می‌شوند و در مبنای صفر اعمال نمی‌شوند.
- برخورد هم‌زمان SL/TP در یک کندل M1: Stop-first؛ کندل مصنوعی و fill-forward ممنوع.
- SL=1.5 ATR، TP=2R؛ یک پوزیشن، حداکثر دو معامله در روز، توقف روزانه -2R، سشن‌های نیویورک 02–05 و 07–10، خروج اجباری 16:00.

## روش‌ها و محدودیت‌ها

شناسه‌های F01–F50 و چند روش تکمیلی در \`run_xauusd_method_sweep.py\` ثبت شده‌اند. روش‌هایی که تعریف‌های یکسان proxy دارند، یک‌بار اجرا و به‌صورت alias گزارش می‌شوند تا یک سیگنال چند بار شمرده نشود. ICT، SMC، RTM، Wyckoff، Elliott و NDS در این runner نسخه‌های مکانیکی OHLC هستند؛ این‌ها پیاده‌سازی کامل مکاتب discretionary نیستند.

Order Flow واقعی و Volume Profile واقعی به دادهٔ معاملات، aggressor side، footprint یا DOM تاریخی نیاز دارند. حجم Dukascopy، quote-volume است و جایگزین حجم واقعی کل بازار نیست. خبر/فاندامنتال نیز به دادهٔ نقطه‌درزمان و surprise نیاز دارد.

## انتخاب و ترکیب

- Development: 2016–2022
- Validation: 2023–2024
- Lockbox: 2025–2026

فیلتر اولیهٔ نامزد: حداقل 50 معامله در Dev و 300 معامله در Val، expectancy مثبت در Dev، expectancy بیش از 0.05R در Val و PF بالاتر از 1.1 در سناریوی هزینهٔ 1.5x. ترکیب بر اساس سیگنال‌های نامزدها با محدودیت یک پوزیشن و حداکثر دو معامله در روز ساخته می‌شود. Lockbox در انتخاب نامزد دخالت ندارد.

این نسخه DSR/PBO/WFE، nested walk-forward، فیلتر تقویم اخبار، کمیسیون و swap را پیاده‌سازی نکرده است؛ بنابراین خروجی مثبت فقط «نامزد پژوهشی» است، نه اثبات سوددهی یا توصیهٔ معامله.

## اصلاحات شاخهٔ اجرای 2026-12-25

- Parser checksum نام واقعی V2 یعنی `SHA256SUMS.txt` را می‌خواند و برای سازگاری، نام قدیمی `SHA256SUMS` را نیز می‌پذیرد.
- محدودیت روزانهٔ -2R در اجرای پایهٔ صفر اسپرد بر اساس `pnl_r` اعمال می‌شود؛ ستون‌های 1.5x و 2x فقط سناریوهای ارزیابی هزینه هستند.
- سبد ترکیبی برندگان برای M1، M5 و M15 جداگانه ساخته و گزارش می‌شود؛ معاملات تایم‌فریم‌های مختلف در یک سبد مصنوعی ادغام نمی‌شوند.
- تست واحد checksum به CI متصل شده است. تا زمان اجرای موفق CI و بک‌تست روی Parquet واقعی، هیچ نتیجه‌ای معتبر یا سودده اعلام نمی‌شود.

## خروجی‌ها

- \`report.json\`
- \`metrics.csv\`
- \`trades.csv\`
- \`combined_winners.csv\`

تست‌های واحد فقط منطق سیگنال‌ها و resampling را روی دادهٔ مصنوعی بررسی می‌کنند. آن‌ها جایگزین اجرای کامل روی Parquetهای واقعی نیستند.


## اجرای یک‌مرحله‌ای در Freebuff

پس از تنظیم `XAUUSD_DATA_ROOT` و نصب وابستگی‌ها، این اسکریپت تست‌ها، بک‌تست سه تایم‌فریم و خلاصهٔ ترکیب را به‌ترتیب اجرا می‌کند:

```bash
bash research-hub/strategy_sweep/run_freebuff.sh
```


## بازیابی پژوهش‌های قبلی و دامنهٔ proxyها

سه مشاورهٔ خام مورخ 2026-12-15 و بررسی خانواده‌های روش از شاخهٔ پژوهشی قبلی بازیابی شده‌اند؛ منشأ و محدودیت انتساب آن‌ها در AI_METHOD_REVIEW_PROVENANCE_FA.md ثبت شده است. F45–F47 و F49 ابزار/روش‌هایی هستند که بدون قرارداد مستقل سیگنال اجرا نمی‌شوند؛ فرضیهٔ ترکیبی Elliott W2/W4→W3/W5 نیز هنوز به‌صورت کامل در runner پیاده نشده است. RSI/MACD divergence فقط با تعریف proxy و NDS فقط در نسخهٔ 1-2-3/Flag proxy اجرا می‌شوند.

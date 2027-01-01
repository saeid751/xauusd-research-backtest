# پیاده‌سازی اکسپرت و آزمون ترکیب‌ها — 2027-01-01

## آنچه ایجاد شد
- سورس EA: \`mt5/Ichimoku_Confluence_XAUUSD_l.mq5\`
- تایم‌فریم سیگنال EA: M5
- خانواده‌های A شکست ابر، B کراس TK و C پولبک کیجون؛ Long/Short مستقل.
- حد ضرر EA با swing ده کندل و buffer برابر 0.1 ATR؛ با runner تشخیصی فعلی هم‌راستا شد.
- مدیریت ریسک: 0.5%، یک پوزیشن، حداکثر دو ورود روزانه، سقف زیان روزانه 1%، SL بین 0.5 تا 2 ATR.
- TP پیش‌فرض EA برابر 3R است؛ 2R باید در اجرای جداگانه مقایسه شود.
- فیلترهای قابل روشن/خاموش: EMA50/EMA200، RSI14، ADX14 و DI.
- \`EnableTrading=false\` و تمام فیلترها و session filter به‌صورت پیش‌فرض خاموش‌اند. هیچ سفارش آزمایشی یا واقعی ارسال نشده است.
- فیلتر session از ساعت سرور بروکر استفاده می‌کند و تا ممیزی اختلاف ساعت سرور با نیویورک خاموش می‌ماند.

## آزمایش ترکیب‌ها
Runner جدید \`github_runner/ichimoku_combo_diagnostic.py\` هفت حالت را جداگانه مقایسه می‌کند:
1. BASE
2. EMA200: EMA50 و Close در سمت درست EMA200
3. RSI: لانگ 50–70، شورت 30–50
4. ADX20_DI: ADX14 حداقل 20 و DI هم‌جهت
5. EMA_ADX
6. EMA_RSI
7. EMA_RSI_ADX

این مقایسه برای هر یک از خانواده‌های A/B/C، هر دو جهت، پنج تایم‌فریم، سه TP و Dev/Validation انجام می‌شود. هیچ ترکیبی از قبل «قوی‌تر» فرض نشده؛ معیار تصمیم، تعداد معامله، expectancy، PF، drawdown و پایداری Validation است.

## محدودیت‌های صریح
- داده فعلی همچنان Bid-only است؛ Ask تاریخی LiteFinance، هزینه‌ها، slippage و تقویم رویدادها هنوز وارد نشده‌اند.
- provenance آرشیو Release در manifest هنوز UNVERIFIED است.
- آزمون Lockbox انجام نمی‌شود.
- فایل MQL5 در مخزن ثبت شده، اما در این مرحله MetaEditor/MetaQuotes compiler در محیط GitHub Actions در دسترس نیست؛ بنابراین هنوز فایل EX5 و نتیجهٔ کامپایل صفرخطا/صفرهشدار تولید نشده است. تست‌های Python فقط قرارداد و تنظیمات ایمنی سورس را می‌سنجند و جای کامپایلر MQL5 را نمی‌گیرند.
- پیش از استفاده در دمو باید سورس با MetaEditor نسخهٔ MT5 لایت‌فایننس کامپایل شود؛ سپس Strategy Tester با real ticks/Ask همان نماد و کنترل اختلاف با بک‌تست Python اجرا شود.


## نتیجهٔ تست سورس

- GitHub Actions run [#53193312940](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53193312940) با وضعیت SUCCESS تمام شد.
- چهار تست Python شامل تنظیمات ایمنی، محدودیت نماد/تایم‌فریم، خاموش بودن معامله در شروع، و محاسبه/ساختار فیلترهای ترکیبی PASS شدند (`4 passed in 0.28s`).
- این تست‌ها کامپایل MQL5 نیستند؛ هنوز EX5 نداریم.


## کامپایل نهایی EA — PASS

- Workflow: [Run #53194387377](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53194387377) — SUCCESS.
- MetaEditor کامپایل واقعی انجام داد: **0 errors, 0 warnings**، زمان گزارش‌شده 641 ms، target برابر X64 Regular.
- Artifact EX5: ID `18423072322`، SHA-256 آرشیو artifact برابر `7a83c9385bf3b01e474b8629264898e5e084c0cbc6cf64ac8146e758284024dc`.
- EX5 از Artifact دانلود و read-back شد؛ فایل 23,040 بایت است.
- EA علاوه بر `EnableTrading=false`، گیت جداگانهٔ `AllowForwardTrading=false` دارد. با روشن‌کردن EnableTrading در Strategy Tester امکان تست وجود دارد؛ اجرای چارت دمو/واقعی همچنان تا روشن‌کردن جداگانهٔ AllowForwardTrading مسدود است.
- آزمون سورس پس از افزودن گیت ایمنی: [Run #53194387409](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53194387409) — 4 passed.
- کامپایل موفق فقط صحت ساختار MQL5 را تأیید می‌کند؛ منطق معاملاتی هنوز در MT5 Strategy Tester و سپس دمو آزمایش نشده است.

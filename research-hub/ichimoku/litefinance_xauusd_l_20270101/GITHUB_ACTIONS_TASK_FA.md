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

کد runner در همین پوشهٔ `github_runner/` نگهداری می‌شود. دادهٔ خام در runner فقط خوانده شود و هرگز به branch commit نشود. خروجی‌های حجیم تایم‌فریم و معاملات فقط در Artifact نگهداری می‌شوند؛ گزارش خلاصهٔ نسخه‌دار در همین پوشهٔ پژوهش ثبت می‌شود.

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

## اصلاحیهٔ پس از جست‌وجوی کامل GitHub (2027-01-01)

در تاریخچهٔ Issue #1 یک گزارش مورخ 2026-12-27 پیدا شد که وجود تیک‌های واقعی Bid/Ask از LiteFinance MT5 برای 2024-01-02 تا 2026-12-23 و فایل‌های محلی `experiments/tf_probe/` را اعلام می‌کند؛ همچنین یک نمونه Ask M1 روز 2026-12-23 و CSVهای H1/H4/D1 گزارش شده‌اند. خود گزارش آن‌ها را تا انتقال فایل‌ها و hashها به GitHub، `USER_REPORTED_UNVERIFIED` می‌داند.

بنابراین مرحلهٔ بعد، دانلود مجدد نیست و نباید از Dukascopy استفاده شود:
1. همان فایل‌های موجود `experiments/tf_probe/` و گزارش/کدهای مرتبط باید از محیط محلی Freebuff به مخزن خصوصی یا GitHub Actions artifact منتقل شوند.
2. ابتدا inventory، حجم، تاریخ‌ها، محتوا و SHA256؛ سپس read-back مستقل.
3. فقط پس از آن Ask واقعی M1 و H1/H4/D1 با هم‌منبع بودن و timestampهای UTC تأیید شوند.
4. بازهٔ Ask واقعی که در آن گزارش شده از 2024-01-02 آغاز می‌شود؛ بنابراین برای Dev قدیمی 2016–2022 هنوز Ask LiteFinance تأیید نشده است. داده Dukascopy فقط می‌تواند پژوهش منبع مستقل باشد.
5. هیچ‌کدام از اعداد H1/H4/D1 گزارش‌شده تا مشاهدهٔ خود فایل‌ها و hashها تأییدشده نیستند.

مستندات و گزارش کامل این جست‌وجو در `GITHUB_DATA_AUDIT_20270101.md` ثبت شده است.


## اصلاحیهٔ اجرای تشخیصی و کنترل پوشه‌ها — 2027-01-01

- فایل تکراری و منسوخ `FREEBUFF_TASK_FA.md` و نشانگر قدیمی `FREEBUFF_CONNECTION_TEST.md` حذف شدند. پوشهٔ خالی `data/litefinance_mt5/` که فقط سه سند placeholder/انتقال داشت و هیچ فایل داده‌ای در آن نبود نیز حذف شد؛ اطلاعات لازم انتقال در این سند canonical باقی است. آرشیو Release و داده‌های موجود در `data/xauusd/` دست‌نخورده‌اند.
- Runner خروجی داده را در یک Artifact واحد و مرتب نگه می‌دارد: `M1.csv.gz`، `M5.csv.gz`، `M15.csv.gz`، `M30.csv.gz`، `H1.csv.gz`، `H4.csv.gz` به‌همراه coverage و گزارش معاملات تشخیصی.
- اجرای شمارهٔ 8 فقط M5 را تولید کرد؛ علت، reset کردن state در هر فاصلهٔ زمانی TF بود که قطعات M15 و بالاتر را کوتاه‌تر از warm-up لازم می‌کرد. آن خروجی صرفاً آزمایشی است و مبنای نتیجه‌گیری نیست.
- اصلاح runner در commit `88d703e7359d13d61797d91f6381a89e0ebaee14`: تعطیلی‌های عادی بازار باعث reset نمی‌شوند؛ reset فقط پس از وقفهٔ بیش از 7 روز انجام می‌شود. هیچ کندل مصنوعی یا fill-forward ساخته نمی‌شود. این سیاست باید در گزارش نهایی به‌عنوان محدودیت داده ذکر شود.
- اجرای شمارهٔ 9 و 10 از نسخهٔ اصلاح‌شده شروع شده‌اند؛ شمارهٔ 9: `53185516890`، شمارهٔ 10: `53185563598`. فقط artifact نسخهٔ اصلاح‌شده و دارای تمام TFها باید برای گزارش نهایی استفاده شود.
- Workflow اکنون concurrency group دارد تا اجراهای تکراری بعدی هم‌زمان روی همین شاخه انباشته نشوند.


## نتیجهٔ اجرای اصلاح‌شده

گزارش نتایج اجرای شمارهٔ 9 و پوشش پنج تایم‌فریم در فایل [RESULTS_BID_ONLY_DIAGNOSTIC_20270101.md](RESULTS_BID_ONLY_DIAGNOSTIC_20270101.md) ثبت شده است. Artifact تأییدشده: [GitHub Actions Run #53185516890](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53185516890)، شناسه Artifact: `18420021436`. خروجی فقط تشخیصی Bid-only است و هیچ setup را VALIDATED/PROFITABLE اعلام نمی‌کند.


## توسعهٔ اکسپرت و آزمون فیلترهای هم‌افزا — 2027-01-01

- سورس EA در \`mt5/Ichimoku_Confluence_XAUUSD_l.mq5\` اضافه شد. اکسپرت به‌طور سخت‌گیرانه فقط روی نماد \`XAUUSD_l\` و چارت M5 اجرا می‌شود.
- خانواده‌های A/B/C و فیلترهای اختیاری EMA50/EMA200، RSI14 و ADX14/DI در EA پیاده‌سازی شده‌اند. SL از swing ده کندل با buffer=0.1 ATR و gate فاصلهٔ 0.5–2 ATR استفاده می‌کند.
- تنظیم ایمنی: \`EnableTrading=false\`؛ فیلترهای EMA/RSI/ADX و session نیز پیش‌فرض خاموش‌اند. هیچ سفارش دمو/واقعی ارسال نشده است.
- Runner مقایسهٔ ترکیب‌ها: \`github_runner/ichimoku_combo_diagnostic.py\`؛ هفت پیکربندی BASE، EMA200، RSI، ADX20_DI، EMA+ADX، EMA+RSI و EMA+RSI+ADX را برای خانواده‌ها، جهت‌ها، TFها، TPها و Dev/Validation مقایسه می‌کند.
- تست‌های منبع EA و محاسبات فیلترها در \`tests/\` اضافه شده‌اند.
- Workflow اجرای ترکیب‌ها و تست‌ها: [Run #53192991204](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53192991204). در زمان ثبت این یادداشت، بک‌تست پایه تمام شده و مرحلهٔ ترکیب‌ها در حال اجرا بود؛ نتیجهٔ ترکیب‌ها هنوز گزارش نشده است.
- Workflow مستقل تست قرارداد سورس: \`.github/workflows/ichimoku-ea-source-check.yml\`.
- محدودیت: فایل \`.mq5\` هنوز با MetaEditor کامپایل نشده و فایل \`.ex5\` تولید نشده است. تست‌های Python جایگزین کامپایلر MQL5 نیستند. همچنین دادهٔ Ask، هزینه‌ها، provenance قطعی و آزمون Lockbox هنوز موانع اعتبارسنجی نهایی‌اند.

- اصلاح ایمنی EA: فقط Family C Long به‌صورت پیش‌فرض فعال است؛ `AllowShort=false` و خانواده‌های A/B خاموش‌اند، چون فعلاً فقط C Long در تشخیص اولیه امید ریاضی مثبت داشت. این به معنی VALIDATED بودن C نیست.
- تست مستقل سورس در [Run #53193312940](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53193312940) موفق شد: 4 تست PASS در 0.28 ثانیه؛ این نتیجه جای کامپایل MQL5 را نمی‌گیرد.

- نتایج ترکیب‌ها در `COMBO_RESULTS_BID_ONLY_20270101.md` ثبت شد؛ Artifact Run #53192991204 با ID `18423272204` و SHA-256 `784335c1d28b49db9d567c1276c93b443b17bfd43650df31f2fe5d1fe8c2d494` مستقل دانلود و hash آن تأیید شد.
- کاندیدای قوی‌تر Validation: M5 / C Kijun Pullback / Long / RSI 50–70 / TP=3R، n=343، Exp=+0.1778R، PF=1.252؛ اما Dev فقط +0.0300R و PF=1.040 داشت و CI95 بلوکی ماهانه در Validation صفر را پوشش داد؛ بنابراین صرفاً exploratory است.
- کاندیداهای اضافه برای افزایش تنوع: M5 شکست ابر Short 3R (Val n=166)، M5 شکست ابر Long با RSI 3R (Val n=135)، M15 پولبک کیجون Short 3R (Val n=127). همه زیر حد 300 معاملهٔ Validation هستند و فعال نشده‌اند.
- کامپایل نهایی MetaEditor: [Run #53194387377](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53194387377)، 0 errors / 0 warnings؛ Artifact EX5 ID `18423072322`، SHA-256 `7a83c9385bf3b01e474b8629264898e5e084c0cbc6cf64ac8146e758284024dc`.
- تست‌های سورس پس از آخرین تغییر: [Run #53194387409](https://github.com/saeid751/xauusd-research-backtest/actions/runs/53194387409)، 4 passed.
- EA دارای EnableTrading=false و AllowForwardTrading=false است؛ هیچ معامله‌ای ارسال نشده. مرحلهٔ MT5 Strategy Tester و سپس forward demo هنوز انجام نشده است.

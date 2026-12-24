# MetaFibo XAUUSD — روش‌نامهٔ پیش‌ثبت آزمایش‌ها

**Branch:** `research/metafibo-methods-spec-2026-12-24`  
**Status:** SPECIFICATION / PLANNED — هیچ نتیجهٔ سودآوری تولید نشده است.  
**Instrument:** XAUUSD Spot (نه XAUUSDT)  
**Execution data:** M1 UTC، BID و ASK جداگانه  
**Reference dataset:** `XAUUSD_RESEARCH_CLEAN_V2`، manifest fingerprint `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c` (142 ماه غیرپیوسته؛ استفادهٔ رسمی مشروط به دسترسی به فایل‌ها و تأیید مجدد manifest)

## 1. وضعیت دروازهٔ داده و محدودیت اجرا

بستهٔ V2 در شاخهٔ storage به‌صورت 284 فایل Parquet و 10,384,236 ردیف BID/ASK ثبت شده است. این داده‌ها ماهانه غیرپیوسته‌اند. در این نشست فقط manifest و گزارش‌های GitHub بررسی شده‌اند؛ Parquetها در محیط محاسباتی در دسترس و read-back نشده‌اند. بنابراین هنوز بک‌تست MetaFibo روی دادهٔ واقعی اجرا نشده است.

معماری HSSD مصوب، Data Audit را دروازهٔ لازم پیش از Profitability Backtest می‌داند. Strategy Specification می‌تواند موازی پیش برود. این سند فقط همین مرحله را انجام می‌دهد؛ هیچ شکاف داده‌ای را پر نمی‌کند و ماه‌های غیرموجود را به هم وصل نمی‌کند.

## 2. قرارداد مشترک تایم‌فریم و زمان

| TF | نقش |
|---|---|
| M1 | قیمت اجرای واقعی، Bid/Ask، حدضرر/حدسود و تشخیص برخوردها |
| M5 | ستاپ کوتاه‌مدت و تأیید ساختار |
| M15 | تایم‌فریم اصلی سیگنال برای ICT/SMC/RTM و Price Action |
| H1/H4 | زمینهٔ روند، رژیم و ساختار بزرگ‌تر |
| D1/W1 | سطوح مرجع؛ فقط پس از بسته‌شدن کندل قابل استفاده |

قواعد زمان:
- همهٔ timestampها UTC هستند.
- سشن‌ها با IANA timezone مانند `America/New_York` و `Europe/London` محاسبه می‌شوند؛ DST دستی/ثابت ممنوع.
- کندل Mx فقط پس از پایان کامل آن در دسترس است.
- سیگنال در زمان بسته‌شدن کندل تأیید می‌شود؛ زودترین ورود، اولین M1 قابل‌معامله پس از زمان تأیید است.
- هیچ resampling نباید از شکاف داده عبور کند یا کندل مصنوعی بسازد. کندل بالاتر فقط از تعداد کامل ردیف‌های M1 و مرزهای زمانی معتبر ساخته شود.
- چون ماه‌های V2 غیرپیوسته‌اند، هر segment جداگانه پردازش شود و warm-up از segment قبلی به segment بعدی منتقل نشود.

## 3. قرارداد اجرای مشترک

- Long: ورود روی Ask؛ خروج و ارزیابی Stop/Target روی Bid.
- Short: ورود روی Bid؛ خروج و ارزیابی Stop/Target روی Ask.
- Mid-price فقط برای برخی ویژگی‌های تحلیلی مجاز است، نه اجرای معامله.
- تأیید سیگنال در bar t؛ ورود زودتر از اولین quote در M1 بعد از confirmation مجاز نیست.
- اگر Stop و Target در یک M1 هر دو لمس شوند و ترتیب درون‌دقیقه‌ای معلوم نباشد، Stop-first.
- Stop gap-through با قیمت اجرایی بدتر مدل شود؛ قیمت هدف-limit و slippage باید در موتور مشخص و مستقل تست شوند.
- Spread در Bid/Ask لحاظ شده؛ دوباره از PnL کسر نشود.
- پارامتر اولیهٔ پروژه: ریسک 0.5%، یک پوزیشن هم‌زمان، حداکثر دو معامله در روز، توقف روزانه در -2R، خروج اجباری 16:00 نیویورک. این‌ها فرضیه‌های آزمایشی‌اند و قبل از نتیجه باید ثابت بمانند.
- Stop ساختاری با محدودیت 0.5 تا 2 ATR؛ خروج‌های 1R/2R/3R به‌صورت آزمایش‌های جداگانه.
- هزینه و لغزش: سناریوی پایه و stress حداقل ×1.5 و ×2؛ کمیسیون/Swap فقط در صورت داشتن مشخصات معتبر فید/بروکر.

## 4. فهرست خانواده‌های روش برای بررسی

نام‌های زیر از دسته‌بندی‌ها/ابزارهای قابل مشاهده در رابط و کد عمومی MetaFibo به‌عنوان **خانوادهٔ فرضیه** جمع‌آوری شده‌اند؛ این نام‌ها به‌تنهایی اثبات نمی‌کنند که الگوریتم کامل و قابل استخراج سایت در دسترس است. قبل از پیاده‌سازی هر مورد باید منطق دقیق UI/source و هر پارامتر آن ثبت شود. اگر الگوریتم داخلی پنهان باشد، فقط یک تعریف مستقل و شفاف با برچسب `META_FIBO_INSPIRED_PROXY` آزمایش می‌شود، نه اینکه خروجی آن به MetaFibo نسبت داده شود.

| ID | خانواده | TF سیگنال | ویژگی‌های لازم/قید |
|---|---|---|---|
| MF-01 | ICT | M5/M15؛ زمینه H1 | Sweep، MSS/BOS، FVG/OTE/OB با زمان تأیید صریح |
| MF-02 | SMC | M5/M15؛ زمینه H1/H4 | Swing/BOS/CHoCH، OB و mitigation؛ جلوگیری از pivot look-ahead |
| MF-03 | RTM | M5/M15 | QM/QML، FTR و supply/demand فقط با قواعد عددی و causal |
| MF-04 | Al Brooks / Price Action | M1/M5 | H1/H2، L1/L2، failed breakout، trend/bar structure |
| MF-05 | Wyckoff | M15/H1/H4 | Spring/UTAD/SOS/LPS با توالی کامل و تأیید پس از رخداد |
| MF-06 | Volume Profile | M5/M15/H1 | POC/VAH/VAL/HVN/LVN؛ فقط quote-volume به‌عنوان proxy، نه حجم کل بازار |
| MF-07 | Auction Market Theory | M15/H1 | Value acceptance/rejection و excess با تعریف محاسباتی |
| MF-08 | Order Flow | M1/M5 | Delta/CVD/absorption فقط اگر دادهٔ معاملات/تیک معتبر وجود داشته باشد؛ با OHLCV فعلی قابل اثبات نیست |
| MF-09 | Quantitative | M1/M5/M15/H1 | Z-score، volatility، Hurst، regression؛ پنجره و normalization فقط از گذشته |
| MF-10 | Elliott Wave | H1/H4 | موج‌ها با الگوریتم pivot causal؛ موج‌شماری hindsight ممنوع |
| MF-11 | MetaFibo confluence | چند TF | فقط پس از روشن‌شدن فرمول/وزن‌دهی داخلی؛ در غیر این صورت proxy مستقل و جدا |
| MF-12 | MF Squeeze | M5/M15 | فشردگی EMAهای گزارش‌شده؛ آستانه و trigger باید از source تثبیت شود |
| MF-13 | MF Engulfing | M1/M5 | تعریف body/range، جهت و شرط تأیید ثابت |

### داده‌های غیرقابل‌مشاهده
- Dukascopy M1 Bid/Ask دارای quote-volume است؛ این معادل حجم معاملات متمرکز، aggressor side، DOM یا footprint نیست.
- بنابراین Order Flow واقعی تا زمان تهیهٔ دادهٔ مناسب قابل بک‌تست نیست؛ فقط proxyهای محدود و صریح قابل بررسی‌اند.
- Elliott Wave، RTM و Wyckoff اگر قواعدشان discretionary بماند، قابل ادعای backtest نیستند؛ ابتدا باید الگوریتم deterministic شود.

## 5. تفکیک زمانی و قفل نتایج

تقسیم مصوب HSSD:
- Development: 2016-01 تا 2022-12
- Validation: 2023-01 تا 2024-12
- Lockbox: 2025-01 تا 2026-11

این تقسیم تا تأیید پوشش واقعی هر segment و ثبت دسترسی‌ها فعال نمی‌شود. گزارش موجود برای بک‌تست 2016-12 تا 2026-11 صراحتاً `INCOMPLETE_DATA_COVERAGE_NOT_CERTIFIED` است؛ نتایج آن فقط baseline تشخیصی‌اند، نه مبنای انتخاب روش. Lockbox تا freeze قواعد/پارامترها نباید برای tuning دیده شود.

## 6. ترتیب آزمایش

1. بازیابی و تأیید فایل‌های Parquet، manifest، SHA و ماه‌های موجود در محیط محاسباتی، بدون دانلود مجدد و بدون دست‌کاری آرشیو.
2. تأیید سلامت موتور اجرای Bid/Ask با آزمون‌های مستقل و fixtureهای adversarial.
3. تثبیت تعریف مکانیکی هر روش و ثبت کد/پارامتر/hash پیش از مشاهدهٔ نتایج.
4. تست واحد روی دادهٔ مصنوعی کنترل‌شده برای causality، مرز کندل، DST، شکاف، SL/TP و عدم نگاه به آینده.
5. اجرای baselineهای مقایسه‌ای.
6. اجرای هر روش به‌تنهایی، ثبت تمام نتایج مثبت و منفی.
7. Nested Walk-Forward، کنترل multiple testing، block bootstrap، negative controls، ablation و cost stress.
8. فقط روش‌های دارای شواهد مستقل وارد آزمون ترکیب می‌شوند؛ ترکیب‌های هم‌پوشان با شمارش دوگانهٔ شواهد جریمه می‌شوند.
9. Freeze نامزدها؛ سپس یک بار ارزیابی Lockbox در صورت اثبات استقلال آن.

## 7. معیار گزارش

برای هر آزمایش: trades، unique events، active days، win rate، expectancy (R)، CI، PF، net R، max drawdown، recovery، holding time، long/short، session، regime، cost stress، ablation، DSR/PBO/WFE در صورت پیاده‌سازی معتبر.

معیارهای اولیهٔ HSSD فقط پس از پیش‌ثبت و تعیین کفایت نمونه اعمال می‌شوند: expectancy > 0.05R، lower CI > 0، PF پس از هزینه ×1.5 > 1.1، DSR ≥ 0.95، PBO ≤ 0.25، WFE ≥ 0.5 و حداقل 300 معامله OOS. این آستانه‌ها تضمین سود آینده نیستند.

## 8. آزمایش‌های موجود و وضعیت

- گزارش baseline EMA20/EMA50 M15 برای 2016-12..2026-11 موجود است، اما وضعیت آن `INCOMPLETE_DATA_COVERAGE_NOT_CERTIFIED` است؛ expectancy پایهٔ گزارش‌شده -0.1525R و PF برابر 0.7874 است. این baseline منفی است و نباید با نتیجهٔ MetaFibo اشتباه شود.
- کد ICT مکانیکی و چند baseline در شاخهٔ پژوهش موجودند؛ قبل از reuse باید موتور اجرا، قرارداد داده و زمان‌بندی آن‌ها audit شود.
- G4 simulator v2 بیست تست واحد دارد، اما گزارش خودش تصریح می‌کند هنوز با دادهٔ بازار اعتبارسنجی نشده و portfolio-level نیست.

## 9. دروازهٔ شروع بک‌تست واقعی

در این نشست به فایل‌های Parquet دسترسی محاسباتی/read-back برقرار نشده است؛ فقط متادیتا، manifest و کدهای متنی GitHub بررسی شده‌اند. هیچ دادهٔ واقعی اینجا خوانده نشده و هیچ بک‌تست MetaFibo اجرا نشده است. مرحلهٔ بعدی برای اجرای واقعی: دسترسی محاسباتی read-only به همان فایل‌های V2 موجود در Freebuff یا یک runtime متصل به فایل‌ها؛ دانلود مجدد 340MB لازم نیست و بدون مجوز انجام نمی‌شود.

**Decision:** Proceed with deterministic strategy specifications and code QA. Do not claim MetaFibo profitability or run formal profitability selection until the data and execution gates pass.


## 10. ممیزی منبع عمومی MetaFibo

ممیزی عمیق‌تر در فایل [PUBLIC_SOURCE_AUDIT_2026-12-24.md](PUBLIC_SOURCE_AUDIT_2026-12-24.md) ثبت شده است. برخلاف فهرست اولیه، کد عمومی چندین موتور تحلیل را نشان می‌دهد:
- ICT، SMC، RTM
- Volume Profile، Auction Market، Wyckoff
- MetaFibo، Al Brooks، Order Flow، Quant، Elliott
- اندیکاتورهای MF Squeeze و MF Engulfing

وجود routine عمومی معادل استراتژی سودآور یا حتی قرارداد معاملاتی کامل نیست. هر روش باید به‌صورت مستقل و causal به سیگنال، ورود، SL، TP، expiry و portfolio rules تبدیل شود. برای Order Flow واقعی، دادهٔ فعلی Dukascopy کافی نیست؛ فقط proxy محدود candle/quote-volume مجاز است.

## 11. پیاده‌سازی و تست‌های اولیه

- `research-hub/metafibo/strategy_proxies.py`: بازسازی منطق عمومی MF Squeeze و MF Engulfing؛ خروجی صرفاً pattern signal است و ورود/خروج را جعل نمی‌کند.
- `research-hub/metafibo/meta_fibo_source_methods.py`: پورت mfbZone/mfbTP و wrapper علّی که فقط پس از قابل‌مشاهده‌شدن کندل تأیید، سیگنال می‌دهد؛ ورود به close تاریخی کندل ممنوع است.
- `research-hub/metafibo/META_FIBO_ENTRY_CONTRACT.md`: قرارداد ورود/حدضرر/هدف و تفاوت منطق منبع با wrapper اجرای پژوهشی.
- `research-hub/metafibo/preflight_metafibo_v2_dataset.py`: preflight فقط‌خواندنی برای مسیر محلی بستهٔ V2؛ بدون شبکه/دانلود و بدون load کردن ردیف‌های Parquet. گزینهٔ SHA کامل اختیاری است.
- `research-hub/metafibo/tests/test_preflight_metafibo_v2_dataset.py`: 3 تست preflight.
- `research-hub/metafibo/tests/test_strategy_proxies.py`: 9 تست واحد.
- `research-hub/metafibo/tests/test_meta_fibo_source_methods.py`: 7 تست واحد.
- `research-hub/simulator/g4_execution_v3.py`: موتور تک‌معامله‌ای دوطرفه Bid/Ask؛ گپ در قیمت بازشدن قبل از بررسی برخوردهای داخل کندل حل می‌شود و quoteهای crossed رد می‌شوند.
- `research-hub/simulator/tests/test_g4_execution_v3.py`: 10 تست واحد.

۲۹ تست واحد در مخزن تعریف شده‌اند؛ اجرای موفق آن‌ها در محیط محلی این گفتگو انجام نشده و نباید PASS گزارش شوند. برای اجرا باید از شاخهٔ مشخص‌شده استفاده شود. این تست‌ها فقط رفتار روی fixtureهای کنترل‌شده را می‌سنجند و جایگزین بک‌تست بازار نیستند. این فقط صحت رفتار کد روی fixtureهای کنترل‌شده را نشان می‌دهد؛ نه اعتبارسنجی بازار، نه portfolio backtest و نه سودآوری. هیچ Parquet واقعی در این نشست load نشده است.


## 12. اجرای ثبت‌شده در Freebuff — 2026-12-24

بر اساس خروجی اجرای ارائه‌شده توسط کاربر در محیط Freebuff، روی commit `5edf3f44d6a86e25607453ccfca54d0c41f6e6a9`:
- تست‌های MetaFibo با `PYTHONPATH=research-hub/metafibo`: تعداد 19، همگی PASS، کد خروج 0.
- تست‌های simulator با `PYTHONPATH=research-hub/simulator`: تعداد 10، همگی PASS، کد خروج 0.
- مجموع گزارش‌شده: 29/29 تست PASS.
- اجرای preflight دیتاست: `NOT_FOUND`، کد خروج 2؛ پوشهٔ محلی `XAUUSD_RESEARCH_CLEAN_V2/manifest.json` در workspace پیدا نشد.
- در نتیجه، این اجرا فقط تست‌های واحد کد را تأیید می‌کند؛ بررسی manifest/SHA روی فایل‌های واقعی، خواندن Parquet و بک‌تست بازار هنوز انجام نشده‌اند.

**منشأ شواهد:** خروجی ترمینال Freebuff که کاربر در گفتگو ارائه کرده است؛ اجرای تست‌ها در این گفتگو یا GitHub Actions مستقلاً تکرار نشده است.


## 13. محل واقعی دیتاست V2 در GitHub — اصلاح برداشت قبلی

ممیزی مستقیم GitHub در 2026-12-24 تأیید کرد که دیتاست روی شاخهٔ مستقل زیر قرار دارد:

- Branch: `storage/xauusd-backtest-ready-2026-12-21`
- Root: `XAUUSD_BACKTEST_READY_2026-12-21/XAUUSD_RESEARCH_CLEAN_V2/`
- Manifest: `manifest.json`، dataset=`XAUUSD_RESEARCH_CLEAN_V2`، version=`v2`
- Fingerprint: `6995aaa4a175a8be2c0829f89fd2c1852f4be46295298d6aeaf854c1e0f6544c`
- 142 ماه PASS؛ 284 مسیر Parquet (142 BID + 142 ASK) در manifest و SHA256SUMS؛ 5,192,118 ردیف اعلام‌شده در هر سمت.
- SHA256SUMS شامل 286 ورودی است: 284 Parquet و دو فایل metadata.
- دسترسی GitHub به یک فایل واقعی Parquet نیز با `fetch_file` در حالت base64 موفق شد؛ پس فایل صرفاً در manifest نام‌برده نشده و حداقل نمونهٔ واقعی از شاخه قابل دریافت است.

**تفسیر صحیح NOT_FOUND:** اسکریپت `preflight_metafibo_v2_dataset.py` عمداً فقط مسیرهای محلی workspace را جست‌وجو می‌کند و هیچ اتصال یا دانلود GitHub ندارد. بنابراین `NOT_FOUND` در Freebuff فقط به معنی پیدا نشدن کپی محلی در مسیرهای پیش‌فرض است؛ نبود دیتاست در GitHub را نشان نمی‌دهد. اجرای preflight محلی، بررسی SHA تمام 284 فایل و load کردن Parquetها هنوز در Freebuff انجام نشده است.

**اصلاح خطای گزارش قبلی:** عبارت «دیتاست در دسترس نیست/پیدا نشد» بدون قید «در مسیر محلی Freebuff» نادرست بود. منبع معتبر موجود، شاخهٔ storage بالاست؛ کار پژوهش باید از همان منبع استفاده کند و از درخواست آپلود یا دانلود مجدد از کاربر پرهیز شود.

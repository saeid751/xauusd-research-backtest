# ارزیابی مستقل — هفت خانواده پرایس‌اکشن و ادعاهای سودآوری طلا/فارکس

تاریخ: 2026-12-31
منبع خام: [نظر دریافتی هفت خانواده پرایس‌اکشن و ستاپ‌های طلا/فارکس](../raw/2026-12-31-pa-seven-families-gold-forex.md)
مخزن: `saeid751/xauusd-research-backtest`
شاخه: `research/chatgpt-opinion-supplemental-tests-20261231`
وضعیت: ارزیابی مفهومی و طراحی آزمون؛ این سند گزارش بک‌تست تازه نیست.

## 1. نتیجه اجرایی

این نظر یک طبقه‌بندی آموزشی هفت‌گانه و پنج نمونه ستاپ ارائه می‌کند. ارزش اصلی آن، گسترش فهرست فرضیه‌های قابل‌آزمایش است؛ نه اثبات اینکه خانواده‌ای سودده است. طبقه‌بندی هفت‌گانه با طبقه‌بندی‌های چهارگانه و بانک روش‌های قبلی پروژه هم‌پوشانی دارد و «هفت خانواده» را نباید یک استاندارد رسمی یا یک افراز بدون هم‌پوشانی تلقی کرد.

پنج مورد زیر به بانک فرضیه‌های XAUUSD اضافه/متصل می‌شوند، اما قبل از آزمون باید نسخه دقیق و مستقل داشته باشند:
1. Trend Pullback: EMA50/EMA200 به‌عنوان فیلتر روند، پولبک به EMA20 یا سطح ساختاری، تأیید کندلی و شکست سقف/کف کندل تأیید.
2. Breakout-Retest: شکست محدوده آسیا/لندن، بازآزمایی سطح و حفظ آن.
3. Failed Breakout / Liquidity Sweep: عبور از سطح مرجع، بازگشت و بسته‌شدن مجدد داخل محدوده.
4. Inside Bar Continuation: کندل مادر، کندل داخلی و شکست در جهت فیلتر روند.
5. Key-Level Reversal: پین‌بار/Engulfing در سطح H4/D1.

هیچ‌یک از این‌ها در این سند «سودده» اعلام نمی‌شود.

## 2. بررسی صحت و محدودیت ادعاها

### 2.1 تعداد خانواده‌ها
- عدد ۵ تا ۷ یک خلاصه‌سازی آموزشی است، نه تعداد رسمی یا علمی روش‌ها.
- ادامه روند، شکست/بازگشت، بازگشت از سطح، فشردگی/انفجار، شکست ناموفق، عرضه/تقاضا و ساختار بازار با یکدیگر هم‌پوشانی دارند. برای مثال Liquidity Sweep می‌تواند هم‌زمان یک Failed Breakout و یک الگوی ساختاری SMC باشد.
- بانک پروژه باید روش را بر اساس منطق سیگنال، داده موردنیاز و قواعد ورود/خروج دسته‌بندی کند، نه صرفاً نام مدرسه.

### 2.2 ادعاهای بازده تاریخی
- ادعای بازده بیش از ۶۰۰٪ برای Piercing Line و Dark Cloud Cover، با ریسک ۱۰٪ مارجین، بدون بازتولید مقاله، بررسی محاسبات، اهرم، تعریف ریسک، هزینه‌ها و اثر ترکیب بازده قابل تعمیم به XAUUSD_l نیست.
- نتایج قوانین تکنیکال ارز در دهه‌های ۱۹۷۰ تا ۱۹۹۰ شاهدی تاریخی و وابسته به دوره است؛ نه شاهد مستقیم بر سوددهی امروز یا روی فید LiteFinance.
- ارزیابی ۲۴ استراتژی/۱۳۵ نسخه طلا و گزارش SMC روی GitHub، تا وقتی کد، داده، هزینه‌ها، نمونه و روش آماری مستقل بازبینی نشده‌اند، شواهد ثانویه‌اند.
- بک‌تست‌های مثبت GitHub یا وبلاگ‌ها نیز به همان اندازه نیازمند ممیزی‌اند؛ به‌خصوص تعریف قیمت اجرا، هزینه، انتخاب پارامتر، survivorship و OOS.
- برای استفاده از منابع ادعاشده در مقاله‌ها باید متن مقاله و ضمائم روش‌شناسی مستقیماً خوانده شود. این بررسی مفهومی به‌تنهایی راستی‌آزمایی کامل آن ارقام نیست.

### 2.3 ضعف‌های فنی قواعد پیشنهادی
- EMA20/50/200: باید محاسبه از داده بسته‌شده و بدون lookahead باشد؛ طول EMA، تایم‌فریم، فاصله قیمت از EMA، تعریف شیب و وضعیت تعارض EMAها باید ثبت شود.
- «سطح ساختاری قبلی»: نیازمند pivot تأییدشده و تأخیر تأیید است؛ pivot نباید در زمان تشکیل به‌عنوان سطح معلوم فرض شود.
- «کندل تأیید»: Pin Bar و Engulfing باید با نسبت بدنه/سایه، دامنه حداقل نسبت به ATR، جهت و محل بسته‌شدن دقیق تعریف شوند.
- «شکست سقف کندل تأیید»: قیمت ورود، نوع سفارش، فاصله trigger و مهلت اعتبار سفارش مشخص شود؛ gap/slippage نیز لحاظ شود.
- محدوده آسیا/لندن: منطقه زمانی و DST باید دقیق باشد. محدوده و پنجره معامله باید پیش از شروع session یا در زمان واقعی قابل محاسبه باشد. طبق محدودیت جاری پروژه، فقط پنجره‌های مجاز لندن و نیویورک برای ورود استفاده شوند؛ پیشنهاد سشن آسیا به‌عنوان مرجع محدوده می‌تواند جداگانه و با داده قبلی تعریف شود.
- «بازگشت قوی» و «ویک مخالف»: اصطلاحات discretionary هستند و باید به معیارهای عددی تبدیل شوند.
- «کندل مادر با دامنه بزرگ»: آستانه بزرگ‌بودن نسبت به ATR/توزیع تاریخی باید از قبل تعریف شود.
- «سطح کلیدی»: باید با الگوریتم سطح‌سازی، تعداد برخورد، فاصله و تازگی مشخص شود.
- هدف اندازه محدوده یا سطح مخالف، با TPهای R-based پروژه قابل مقایسه باشد؛ هر دو خروجی باید به‌صورت نسخه‌های از پیش ثبت‌شده آزموده شوند.

### 2.4 پیشنهادهای بک‌تست در متن
- تقسیم ثابت 60/20/20 به‌تنهایی کافی نیست؛ ترتیب زمانی، embargo/purge در هم‌پوشانی معاملات و walk-forward لازم است.
- PF>1.3، DD<20% و حداقل 100 معامله معیارهای عمومی و تأییدشده نیستند و نباید معیارهای سخت‌گیرانه مصوب پروژه را جایگزین کنند.
- مقایسه با نسخه تصادفی باید conditional و matched باشد: همان session، رژیم، جهت، زمان، توزیع نوسان و فرصت ورود؛ random-entry نامتناسب baseline معتبری نیست.
- Monte Carlo باید وابستگی زمانی و خوشه‌بندی معاملات را با block/bootstrap یا روش مناسب حفظ کند؛ shuffle ساده معاملات می‌تواند ساختار سریالی را از بین ببرد.
- دمو/forward test برای اعتبار اجرای زنده مفید است، اما جای OOS تاریخی را نمی‌گیرد.
- تنوع سبد باید با همبستگی بازده، هم‌پوشانی معاملات، tail dependence و ظرفیت هم‌زمانی سنجیده شود؛ صرفاً انتخاب دو یا سه نام متفاوت کافی نیست.

## 3. تطبیق با قواعد موجود XAUUSD-HSSD

این نظر قواعد مصوب پروژه را تغییر نمی‌دهد:
- نماد اجرایی: `XAUUSD_l` در LiteFinance MT5؛ Dukascopy و سایر فیدها بدون اثبات هم‌ارزی، جایگزین مستقیم فید اجرا نیستند.
- داده خام Bid/Ask تغییرناپذیر؛ فقط داده مشتق‌شده قابل تبدیل/پاک‌سازی است.
- اگر Ask تاریخی یا اطلاعات لازم برای هزینه واقعی در بازه‌ای وجود ندارد، spread صفر یا Ask مصنوعی ساخته نمی‌شود و آن بازه برای آزمون هزینه کامل واجد شرایط نیست.
- بازه‌های زمانی و جلسات طبق قرارداد پروژه و DST محاسبه شوند.
- ریسک هر معامله 0.5%، یک موقعیت هم‌زمان، حداکثر دو معامله روزانه، توقف روزانه در -2R و پایان معامله روز در 16:00 ET.
- حد ضرر از swing/ساختار الگو استخراج شود، با محدودیت 0.5 تا 2 ATR؛ حد ثابت مستقل از ساختار پذیرفته نیست.
- اهداف اصلی 1R/2R/3R؛ SL-first در ابهام درون‌کندلی.
- رویدادهای NFP/CPI/FOMC با پنجره ±15 دقیقه طبق قرارداد موجود کنترل شوند.
- هزینه‌ها و stress multipliers مصوب پروژه حفظ شوند؛ معیارهای Gate پروژه جایگزین نمی‌شوند.

## 4. ماتریس آزمون پیشنهادی

| ID | فرضیه | مؤلفه مستقل | کنترل ضروری |
|---|---|---|---|
| PA7-01 | Trend pullback | EMA regime فقط | روند بدون کندل تأیید، کندل بدون EMA |
| PA7-02 | EMA + structural pullback | EMA20 و pivot retest | تأخیر pivot، فاصله تا سطح، ATR |
| PA7-03 | Breakout-retest | شکست و retest محدوده | breakout-only و retest-only |
| PA7-04 | Failed breakout | sweep و close back inside | سطح‌های برابر/نامساوی، روند قوی/رنج |
| PA7-05 | Inside bar continuation | mother/inside range | با/بدون فیلتر روند، دامنه مادر |
| PA7-06 | Key-level pin bar | wick rejection | pin bar خارج از سطح به‌عنوان کنترل |
| PA7-07 | Key-level engulfing | engulfing در سطح | engulfing بدون سطح و سطح بدون engulfing |

برای هر فرضیه:
- تعریف ماشینی و پارامترها پیش از مشاهده نتایج ثبت شود.
- هر فیلتر ابتدا به‌تنهایی و سپس به‌صورت افزایشی آزموده شود تا معلوم شود واقعاً چه چیزی ارزش افزوده دارد.
- عملکرد با baseline ساده، matched random control و نسخه بدون فیلتر مقایسه شود.
- معاملات هم‌پوشان/سیگنال‌های تکراری به‌صورت خوشه‌ای تحلیل شوند.
- نتایج Dev/Validation/Lockbox جدا بمانند؛ Lockbox برای انتخاب پارامتر استفاده نشود.
- گزارش شامل تعداد فرصت‌ها، تعداد معاملات، Expectancy(R)، CI، PF، DD، توزیع R، MFE/MAE، زمان نگهداری، هزینه، رژیم و پایداری پارامتر باشد.

## 5. تصمیم و وضعیت اجرا

- این نظر به‌عنوان یک منبع مستقل به بانک فرضیه‌ها اضافه می‌شود.
- پنج ستاپ مشخص آن به‌عنوان هفت آزمون تفکیک‌شده در ماتریس بالا ثبت می‌شوند؛ این تفکیک برای جلوگیری از مخلوط‌شدن اثر مؤلفه‌هاست.
- این سند هیچ بک‌تست تازه‌ای گزارش نمی‌کند.
- به علت وضعیت مستندشده داده و نیاز به راستی‌آزمایی آرشیو و فید اجرایی، از این نظر به‌تنهایی نمی‌توان سوددهی یا شکست روش‌ها را نتیجه گرفت.
- گام بعدی مجاز: اتصال PA7-01 تا PA7-07 به کد و داده موجود، پس از ممیزی وضعیت اجرای runner و کیفیت داده؛ اجرای تکراری آزمایش‌های قبلی بدون رفع ایراد/تغییر مشخص ممنوع است.


## 6. Cross-check against experiments already completed in this repository

This opinion was checked against the frozen method contracts, result reviews and the completed PA-OP-EXP0001 experiment. The five examples are not five entirely new strategy families:

- **Trend pullback:** YTC trend-pullback was already in the 321-hypothesis global baseline. The supplemental run also tested an explicit H1/M15 alignment + M5 pullback proxy. The exact EMA50/EMA200 regime + EMA20 retest combination in this opinion has not yet been confirmed as identical; do not duplicate before checking the YTC contract and code.
- **Breakout-retest:** session opening-range and support/resistance flip/break-retest families already exist. The opinion's Asia/London range boundaries and retest rule may differ, so compare exact code before deciding whether a new test adds information.
- **Failed breakout / liquidity sweep:** M05 already includes rolling 20-bar high/low breach and close-back-inside; PA-OP-EXP0001 adds a DST-aware Asia-range Judas sweep/reclaim during London/NY windows. A generic additional sweep run would be redundant.
- **Inside Bar:** M16 explicitly tests inside-bar breakout at a confirmed zone; the earlier M02 family also contains inside-bar mechanics. No duplicate run is warranted.
- **Pin Bar / Engulfing:** M08 pin/fakey, M16 zone/confluence candles, M21 Japanese candle families, and PA-OP-EXP0001 key-level pin/engulfing confluence cover the broad family. Exact H4/D1 level definitions must be compared before proposing another variant.

### Existing evidence that constrains interpretation

PA-OP-EXP0001 is already completed on this branch (GitHub Actions run 52951181189): 11 supplemental proxy families / 33 target hypotheses were added to the 321 baseline, making 354 total hypotheses. Across the global DEV review, 0/354 passed Holm significance; none of the 33 new families survived Romano–Wolf; the best DSR was 0.9311, below the project gate 0.95; CSCV PBO was 0.2698, above the maximum 0.25. The global run was BID-only, zero-spread, with no commission/slippage or independently verified Ask path; therefore it is not broker-net proof. The 2025+ lockbox was not used. See `research_runs/plan_a_price_action/05_OPINION_AUDIT/PA-OP-EXP0001/FINAL_REPORT.md` and `OPINION_TO_EXPERIMENT_MAP_20261231.md`.

The M21 candlestick review independently reports no DEV variant passing the minimum-300-trade screen and no Holm or Romano–Wolf survivor; its apparently strong VAL subsets have low sample counts and weak/inconsistent DEV results. M20 classical chart patterns and M22 Dow-inspired structure likewise have no approved edge.

### Final decision for this intake

Do not start another five-family batch. It would repeat existing experiments and inflate the multiple-testing universe. First perform a narrow code-level identity audit for the one potentially incremental EMA50/EMA200 + EMA20 pullback definition. If it is not already implemented, register one exact ablation experiment with EMA regime, EMA retest, structural-level retest and candle confirmation as separate nested variants. Preserve the current Dev/Val/Lockbox boundaries and all existing gates. No new backtest was run for this opinion.

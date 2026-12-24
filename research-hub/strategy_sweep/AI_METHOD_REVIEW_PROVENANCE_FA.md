# بازیابی و منشأ نظرهای هوش مصنوعی دربارهٔ روش‌های XAUUSD

این سند برای حفظ تاریخچهٔ قبلی ساخته شده است تا نظر مدل‌ها با شواهد علمی یا نتیجهٔ بک‌تست اشتباه نشود.

## اسناد اصلی بازیابی‌شده از GitHub

در شاخهٔ research/metafibo-methods-spec-2026-12-24 این اسناد وجود داشتند:

1. research-hub/method-reviews/2026-12-15-method-family-review.md
2. research-hub/setup-discovery-method/model-reviews/raw/2026-12-15_unattributed-consultation-01_original.txt
3. research-hub/setup-discovery-method/model-reviews/raw/2026-12-15_unattributed-consultation-02_original.txt
4. research-hub/setup-discovery-method/model-reviews/raw/2026-12-15_unattributed-consultation-03_original.txt
5. سه فایل metadata متناظر با سه مشاورهٔ خام
6. research-hub/setup-discovery-method/model-reviews/archive/legacy-summaries/AI_REVIEW_SYNTHESIS_2026-12-15.md
7. research-hub/method-reviews/2026-12-15-discovery-engine-critical-findings.md
8. research-hub/method-reviews/2026-12-15-independent-protocol-audit.md

## انتساب مدل‌ها: محدودیت مهم

سه مشاورهٔ خام در metadata با عنوان unattributed-consultation-01/02/03 ثبت شده‌اند و نام provider/model برای آن‌ها مشخص نیست. در خلاصهٔ قدیمی به یک بررسی با عنوان Infinall #01 اشاره شده و FreeModel #02 در وضعیت pending بوده است؛ این اشاره‌ها برای انتساب سه متن خام کافی نیست.

بنابراین:
- محتوای سه مشاورهٔ خام بازیابی شده و در این سند جمع‌بندی شده است.
- نمی‌توان با شواهد موجود آن‌ها را به DeepSeek، Grok، GLM، GPT Astra یا مدل دیگری نسبت داد.
- هیچ‌یک از سه مشاورهٔ خام ستاپی را سودده اعلام نکرده‌اند؛ صریحاً روش‌ها را فرضیهٔ قابل‌آزمون دانسته‌اند.
- نسبت‌دادن نظر مشخص به مدل خاص، بدون metadata یا سند اصلیِ منتسب، ممنوع است.

## پیشنهادهای روش‌شناختی مشترک در سه مشاوره

### 1. کشف بدون تحمیل شکل (Shape-first)
- Matrix Profile: STAMP/STAMPED، STOMP و SCAMP
- SAX/iSAX و SFA برای نمادین‌سازی و کاهش ابعاد
- Shapelet Discovery برای زیرتوالی‌های متمایزکننده
- DTW، Derivative-DTW/DBDTW و MIMIC-DTW برای شباهت مسیر
- k-Shape و k-Medoids برای خوشه‌بندی موتیف‌ها

این‌ها ابزار کشف الگو هستند، نه به‌تنهایی استراتژی ورود/خروج. موتیف باید بعداً به رویداد و قرارداد معاملاتی قطعی تبدیل شود.

### 2. کشف مسیرمحور (Path-aware)
- دامنه و ATR، موقعیت Close در دامنه، توالی wickها
- شکست و برگشت، sweep و reclaim
- فشردگی به انبساط نوسان
- ترتیب زمانی رسیدن به SL/TP و مسیر قابل اجرای M1/Tick

Close-only می‌تواند فرضیه بسازد، اما اعتبارسنجی نهایی باید روی OHLC و مسیر Bid/Ask اجرا شود.

### 3. ابزارهای علّی و رژیم
- TRACER برای کشف sufficient-cause pattern؛ «علت کافی» اثبات علیت نیست.
- Granger با احتیاط و فقط به‌عنوان ابزار تشخیصی
- HMM، BOCPD، PELT و Online Change-Point Detection برای رژیم/تغییر وضعیت
- K-means و HDBSCAN برای گروه‌بندی اپیزودها و حذف setupهای تکراری
- Hawkes Processes برای خوشه‌بندی رویدادها، مشروط به دادهٔ event-level مناسب

هیچ رژیمی نباید با fit روی کل داده یا برچسبی که آینده را می‌بیند ساخته شود.

### 4. خانواده‌های معاملاتی پیشنهادی برای فرضیه‌سازی
- Trend Following، Time-Series Momentum، MA/Donchian
- Mean Reversion، Z-Score، RSI/VWAP
- Volatility Breakout، ATR و Opening Range Breakout
- Session/Time-of-Day و seasonality
- Price Action و candle geometry
- ICT/SMC: Liquidity Sweep، FVG، OB، BOS/MSS
- Fibonacci به‌عنوان متغیر مکان/شرطی؛ نه جست‌وجوی بی‌حد سطح‌ها
- Elliott Wave با شک بالا و فقط در صورت شمارش علّی و قطعی
- Indicator/Divergence به‌عنوان ویژگی افزایشی و با ablation
- LightGBM/XGBoost/CatBoost و Meta-Labeling فقط پس از عبور setup پایه از دروازه‌ها
- Ensemble فقط از روش‌های مستقل و تأییدشده؛ نه جمع‌کردن چند فیلتر هم‌بسته

### 5. خط‌پایه‌ها و کنترل‌ها
- ورود تصادفی با زمان‌بندی/تعداد/ریسک هم‌تراز
- Buy & Hold و Always-Long/Always-Short در سشن
- MA crossover، Donchian، momentum، mean reversion، ATR/ORB
- بدون فیلتر در برابر نسخهٔ فیلترشده
- Best-of-random و negative controls
- Random-Walk Gold و label-shuffle برای آزمون خرابی خط لوله

### 6. کنترل آماری و اجرایی
- پیش‌ثبت فرضیه، تعداد تلاش‌ها و آستانهٔ پذیرش
- قرارداد ده‌فیلدی رویداد: زمان شکل‌گیری، تکمیل، تأیید، ورود، قیمت، ابطال، SL، TP، TTL و invalidation
- Bid/Ask، slippage، spread، swap و Stop-first
- Nested Walk-Forward، CPCV/CSCV در نقش مکمل، DSR، PBO، WFE، SPA/Reality Check و تصحیح multiple testing
- block bootstrap و کفایت توان آماری/تعداد معاملات
- Validation و Lockbox تک‌مصرفه؛ هیچ تنظیمی با Lockbox انجام نشود

## فرضیهٔ ترکیبی قبلیِ کاربر

در فایل method-family review، ترکیب زیر از گفت‌وگوهای قبلی ثبت شده است:

1. تعیین روند غالب روزانه
2. تشخیص اصلاح موج 2 یا 4 الیوت
3. بررسی احتمال ورود به موج 3 یا 5
4. واگرایی RSI/MACD و/یا وضعیت اشباع
5. بررسی جریان پول/حجم
6. مکان‌یابی با Fibonacci، الگوهای کلاسیک یا Harmonic
7. تأیید ورود در تایم‌فریم پایین‌تر

نکته‌های مهم همان بازبینی:
- موج 3 (ادامهٔ روند) و موج 5 (فرسودگی/برگشت) باید دو فرضیهٔ جدا باشند.
- موج 2 و موج 4 نیز زمینه‌های متفاوت دارند و نباید در یک برچسب ادغام شوند.
- واگرایی باید ابتدا ویژگی اختیاری باشد، نه فیلتر اجباری.
- اشباع فروش به‌تنهایی سیگنال برگشت نیست.
- حجم OTC spot، جریان پول نهادی را نشان نمی‌دهد؛ quote-volume فقط proxy است.
- Fibonacci و Harmonic ممکن است همان swing anchors الیوت را دوباره بشمارند.
- تأیید تایم‌فریم پایین فقط پس از بسته‌شدن کندل بالاتر مجاز است.

**وضعیت در runner فعلی:** این ترکیب کامل هنوز پیاده‌سازی نشده است؛ چون شمارش موج علّی، جداسازی W3/W5، context تایم‌فریم بالاتر و تأیید LTF یک قرارداد مشترک کامل می‌خواهند. بخش‌های RSI/MACD divergence، Fib، trend و quote-volume proxy جداگانه در دسترس‌اند؛ این به معنی آزمون کامل ترکیب کاربر نیست.

## NDS

NDS در پژوهش تکمیلی به دو مفهوم تفکیک شده:
- NDS 1-2-3 / Flag: یک proxy عددی در runner فعلی دارد؛ impulse، pullback محدود و شکست.
- NDS Node-to-Node / Tensor: مشخصات کامل و بازتولیدپذیر برای تولید سیگنال و خروج در دست نیست و در بخش DATA/DEFINITION BLOCKED می‌ماند.

این دو نباید با هم یکی فرض شوند. هیچ ادعای سوددهی مستقل برای NDS در اسناد بازیابی‌شده وجود ندارد.

## اولویت آزمایش ثبت‌شده

1. Baselineهای Trend/Momentum/Breakout/Mean-Reversion/Volatility/Session
2. Price Action عینی: false break، breakout/retest، swing break و candle geometry
3. ICT/SMC primitives به‌صورت جدا: sweep، MSS، displacement، FVG و فقط ترکیب‌های ازپیش‌ثبت‌شده
4. اندیکاتورها و divergence به‌صورت ویژگی‌های افزایشی و ablation
5. فرضیه‌های W2/W4→W3 و W5 پس از ساخت برچسب موج علّی
6. Fibonacci/Harmonic و Wyckoff در برابر placebo levels و baseline هندسی ساده
7. رویدادهای بنیادی با دادهٔ point-in-time
8. Order Flow واقعی فقط با دادهٔ مناسب venue-specific
9. ارزیابی نهایی با OOS، walk-forward، cost stress، CI و multiple-testing correction

## نتیجهٔ بازیابی

سه مشاورهٔ خام، method-family review و legacy synthesis بازیابی شدند. این منابع بانک بزرگی از روش‌ها و الگوریتم‌ها را پیشنهاد می‌کنند، اما **هیچ‌کدام گزارش بک‌تست سودآورِ تأییدشده برای XAUUSD نیستند**. در کاتالوگ و runner باید روشِ واقعاً پیاده‌شده، proxy، ابزار کشف و روش مسدودشده جدا بمانند.

# جمع‌بندی نهایی پنج نظر مستقل برای کشف ستاپ‌های XAUUSD

**تاریخ جمع‌بندی:** 2026-12-15  
**شاخه:** `research/g4-simulator-v2`  
**وضعیت:** نظر فنی و طرح پیشنهادی؛ هنوز پروتکل نهایی مصوب یا نتیجه بک‌تست نیست.

## 1) دامنه و شواهد بررسی‌شده

این جمع‌بندی بر مبنای پنج ورودی مستقل و اسناد تکمیلی موجود در مخزن تهیه شده است:

1. ممیزی اولیه پروتکل و کد مرجع G4/G5/G6: `2026-12-15-independent-protocol-audit.md`؛ منبع گزارش 714 خطی.
2. نظر دوم: Matrix Profile، کشف Close، آزمون OHLC، Triple Barrier، آزمون‌های چندگانه و آستانه‌های پیشنهادی.
3. نظر سوم: معماری L0–L5، دفتر آزمایش، کشف موازی Close/OHLC، کنترل‌های null، آمار episode/portfolio و ممیزی PSR/DSR/PBO/WFE.
4. نظر چهارم PRISM: گردش‌کار شش‌مرحله‌ای، مشخصات مکانیکی ده‌فیلدی، هزینه/اجرا، توان آماری و ممیزی Lockbox و DST.
5. نظر پنجم: کشف علّی → مطالعه رویدادی → قاعده معامله → Walk-Forward → Lockbox؛ ویژگی `available_at`، baselineهای همسان و bootstrap/permutation وابسته به زمان.

همچنین این دو سند مفهومی بررسی شدند:
- `2026-12-15-method-family-review.md` — ارزیابی ICT/SMC، پرایس‌اکشن، Elliott، Fibonacci/Harmonic، Wyckoff، Gann، اندیکاتورها، روند، مومنتوم، mean reversion، order flow، مدل‌های کمی، فاندامنتال و سشن‌ها.
- `2026-12-15-discovery-engine-critical-findings.md` — هفت الزام درباره event مستقل، دو مسیر کشف، تأخیر ورود، کنترل منفی، bootstrap مسیر، معنای حجم OTC و حفاظت Validation/Lockbox.

کد فعلی `g4_execution.py`، تست‌های آن، گزارش v2 و checkpoint نیز دوباره از شاخه خوانده شدند. این بررسی، ممیزی ایستا و روش‌شناختی است؛ اجرای تازه تست‌ها، بک‌تست بازار، بررسی داده خام یا دسترسی به Validation/Lockbox انجام نشد. هیچ ستاپی سودده اعلام نمی‌شود.

## 2) نظر صریح من

**هیچ‌یک از پنج نظر به‌تنهایی پروتکل کامل و آماده اجرا نیست؛ اما هم‌پوشانی آن‌ها یک معماری پژوهشی قوی و قابل دفاع می‌سازد.**

بهترین مسیر، اجرای هم‌زمان صدها الگوریتم یا شروع مستقیم از ICT/Elliott نیست. باید یک موتور پژوهش محدود و قابل ممیزی ساخت که:

1. داده و قرارداد اجرا را تثبیت کند؛
2. baselineهای ساده و منصفانه را بسازد؛
3. الگوها را بدون برچسب سودآوری کشف کند؛
4. تکرار الگو را با مطالعه رویدادی از پیش‌تعریف‌شده به پیش‌بینی آینده پیوند دهد؛
5. فقط نامزدهای محدود را به قواعد مکانیکی قابل اجرا تبدیل کند؛
6. اجرای واقعی و هزینه را با Bid/Ask و قیود پرتفوی شبیه‌سازی کند؛
7. تمام جست‌وجو و انتخاب را در Development و Validation محدود کند؛
8. Lockbox را فقط یک بار، پس از رفع نواقص داده و کد، باز کند.

**پیشنهاد اصلی من:** دو مسیر کشف Close و OHLC را جدا اما موازی نگه داریم؛ سپس هر دو را با یک چارچوب یکسان از نظر رویداد، baseline، هزینه، زمان ورود و آزمون آماری مقایسه کنیم. Close ساده‌تر است، ولی نباید مسیر OHLC را به مرحله‌ای فرعی و دیرهنگام تقلیل داد؛ چون بعضی ساختارهای مهم فقط در سایه، دامنه و ترتیب مسیر قیمت دیده می‌شوند.

این اولویت‌بندی درباره قابلیت آزمون و کنترل بیش‌برازش است، نه پیش‌بینی اینکه کدام روش سود بیشتری خواهد داشت.

## 3) نقاط توافق قوی بین نظرات

این موارد را باید الزام‌های پایه پروتکل دانست:

- هیچ نام یا مکتب معاملاتی به‌خاطر شهرت، روایت یا ظاهر نمودار مزیت آماری فرض نمی‌شود.
- کشف motif، پیش‌بینی آماری و سودآوری قابل معامله سه ادعای جدا هستند.
- تمام ویژگی‌ها باید زمان واقعی دسترس‌پذیری داشته باشند؛ `available_at` از timestamp اسمی کندل مهم‌تر است.
- سیگنال تأییدشده در بسته‌شدن کندل، به‌صورت پیش‌فرض در همان قیمت بسته‌شدن قابل معامله نیست؛ اولین ورود باید پس از تأیید و روی قیمت اجرایی بعدی باشد.
- تعریف مکانیکی formation، completion، confirmation، entry، invalidation، stop، target، expiry و cancellation لازم است.
- همه خانواده‌ها، پارامترها، فیلترها، تایم‌فریم‌ها و نتایج منفی باید در دفتر آزمایش ثبت شوند.
- Validation و Lockbox با مشاهده مکرر و اصلاح قواعد مصرف می‌شوند؛ نام‌گذاری بازه زمانی به‌تنهایی آن‌ها را محفوظ نمی‌کند.
- Bid/Ask، slippage، commission، swap، gap و قواعد سفارش باید در شبیه‌سازی لحاظ شوند.
- حجم tick در XAUUSD نقدی OTC، حجم متمرکز کل بازار یا اثبات ورود پول هوشمند نیست.
- یک حرکت بازار با چند سیگنال هم‌پوشان نباید به‌صورت چند مشاهده مستقل شمرده شود.
- هیچ معیار منفردی مثل Win Rate، PF، Sharpe، DSR، PBO یا WFE اثبات Edge نیست.
- نتیجه نامطمئن باید «اثبات‌نشده/نیازمند داده بیشتر» باشد، نه مثبت یا منفی قطعی.

## 4) اختلاف‌ها و تصمیم پیشنهادی برای حل آن‌ها

### 4.1 کشف Close ابتدا یا دو مسیر موازی؟

برخی نظرات قیف Close → OHLC را پیشنهاد می‌کنند؛ برخی دو مسیر کشف جدا و موازی.

**تصمیم پیشنهادی:** دو مسیر مستقل ولی موازی:
- مسیر A: Close/return motif و شکل توالی؛
- مسیر B: OHLC/path features مانند range، wick، close-location، compression/expansion و ترتیب شکست/بازگشت.

برای صرفه‌جویی می‌توان Close را غربال اولیه کم‌هزینه قرار داد، اما مسیر OHLC باید از ابتدا یک مسیر ثبت‌شده با بودجه مستقل داشته باشد. خروجی هر دو فقط «فرضیه» است. هیچ‌کدام بدون آزمون رویدادی و اجرای واقعی نامزد معاملاتی محسوب نمی‌شوند.

### 4.2 Matrix Profile، Shapelets، SAX، DTW، HMM و ML

همه را هم‌زمان پیاده‌سازی نمی‌کنیم.

- Matrix Profile/Motif: نامزد موتور اصلی کشف تکرار، با grid محدود و از پیش ثبت‌شده.
- SAX و Shapelets: مکمل‌های محدود برای نمایش/تفسیر الگو؛ Shapelet نظارت‌شده فقط داخل train هر fold.
- DTW: اکتشافی، با محدودیت warping و هزینه محاسباتی؛ نه موتور اصلی.
- Clustering: فقط fit داخل train؛ خوشه به‌خودی‌خود رژیم اقتصادی نیست.
- HMM/change-point: ابزار تشخیص/توصیف رژیم با filtering علّی؛ smoothing دوطرفه ممنوع.
- مدل‌های خطی منظم‌شده: baseline مدل‌محور؛ درخت/boosting فقط وقتی پیچیدگی افزوده در OOS ثابت شود.

### 4.3 خانواده‌های معاملاتی

ترتیب پژوهش پیشنهادی:

**اولویت پایه و benchmark**
- trend و momentum؛
- breakout و breakout/retest؛
- mean reversion؛
- false-break/range rejection؛
- نوسان و seasonality سشن؛
- prior high/low و swing structure.

**اولویت فرضیه‌های ساختاری**
- پرایس‌اکشن عددی؛
- sweep، شکست swing/MSS proxy، displacement و FVG با تعریف ثابت؛
- ترکیب‌های کم‌تعداد و از پیش ثبت‌شده ICT/SMC.

**اولویت بعدی و پرریسک‌تر از نظر degrees of freedom**
- Elliott، Fibonacci، harmonic، Wyckoff phase و Gann.

Elliott موج 2/4→3 و موج 5 باید دو فرضیه مستقل باشند؛ موج 2 و موج 4 نیز نباید بدون آزمون جدا ادغام شوند. واگرایی و اشباع فروش ابتدا ویژگی اختیاری و موضوع ablation باشند، نه فیلتر اجباری. Fibonacci و Elliott اگر از همان swing anchors استفاده کنند، دو تأیید مستقل نیستند. Gann در اولویت پایین قرار گیرد تا زمانی که baselineها و خانواده‌های ساده ارزیابی نشده‌اند.

### 4.4 یک حرکت = یک معامله؟

قاعده «یک حرکت، یک معامله» برای جلوگیری از چندبارشماری مفید است، اما اگر بدون تعریف اجرا شود ممکن است فرصت‌های re-entry واقعی را حذف کند.

**تصمیم پیشنهادی:** سه شناسه/لایه جدا:
- `parent_episode_id`: حرکت یا رویداد بنیادی بازار؛
- `signal_id`: هر تشخیص/خانواده/نسخه از الگو؛
- `trade_id`: معامله‌ای که طبق state machine واقعاً اجرا شده است.

برای آمار کشف، episode واحد اصلی باشد؛ برای عملکرد معاملاتی، trade و پرتفوی نیز جدا گزارش شوند. قانون ورود مجدد، قفل تا خروج، فاصله‌گذاری رویدادها و امکان چند معامله در یک episode باید برای هر استراتژی از پیش تعریف شود. Uniqueness weighting، sequential bootstrap و lockout سه مفهوم جدا هستند و جای یکدیگر را نمی‌گیرند.

### 4.5 Triple Barrier، CUSUM، Purging و شبیه‌ساز

این‌ها یک کار انجام نمی‌دهند:
- CUSUM: نمونه‌گیری/تشخیص زمان رویداد؛
- Triple Barrier: تعریف برچسب و پایان افق رویداد؛
- Purging: حذف نمونه‌های train با بازه برچسب هم‌پوشان با test؛
- Embargo: buffer زمانی اضافه با دلیل و واحد مشخص؛
- Trade simulator: مدل سفارش، quote، fill، stop، target و هزینه؛
- Portfolio engine: هم‌زمانی، سرمایه، ریسک، محدودیت پوزیشن و تجمیع بازده.

ترکیب آن‌ها لازم است، ولی هیچ‌کدام جای دیگری را نمی‌گیرد.

## 5) طراحی آماری پیشنهادی من

### 5.1 دو estimand مجزا

نباید یک عدد واحد جای تمام پرسش‌ها را بگیرد:

1. **Event/predictive estimand:** آیا بعد از رویداد تعریف‌شده، توزیع حرکت آینده یا بازده افق ثابت نسبت به baseline/null تغییر می‌کند؟ واحد استنباط، episode یکتا و بازده خالص/قابل مقایسه است.
2. **Executable strategy/portfolio estimand:** آیا اجرای قواعد با محدودیت‌های واقعی، هزینه و هم‌زمانی، بازده پرتفوی بهتری از baseline هم‌ریسک می‌دهد؟ این مرحله باید روی مسیر بازده پیوسته و exposure واقعی سنجیده شود.

یک motif می‌تواند از نظر event study پیش‌بینی‌کننده باشد ولی پس از spread، slippage، تأخیر و محدودیت ظرفیت، معامله‌پذیر نباشد.

### 5.2 baselineهای منصفانه

حداقل baselineها:
- no-trade/cash؛
- ورود تصادفیِ شرطی با زمان، جهت، فراوانی، مدت نگهداری و exposure مشابه؛
- momentum/trend؛
- breakout؛
- mean reversion؛
- baseline ساده swing/false-break.

همه باید با هزینه، زمان‌بندی، ریسک و محدودیت پوزیشن یکسان اجرا شوند. مقایسه فقط با buy-and-hold کافی نیست. علاوه بر عملکرد مطلق، تفاوت بازده جفت‌شده با baseline در timestampهای مشترک گزارش شود.

### 5.3 Multiple testing و انتخاب برنده

- دفتر immutable آزمایش: تمام candidateها، پارامترها، تایم‌فریم‌ها، فیلترها، seedها، ردها و علت رد.
- بودجه candidate محدود و قبل از نتیجه ثبت شود. سقف‌های 50 family/300 candidate یا سایر اعداد فعلاً پیشنهادند، نه قانون قطعی.
- برای آزمون برتری یک خانواده از قواعد نسبت به benchmark، White Reality Check یا SPA با bootstrap و فرض صفر روشن بررسی شود. SPA از نظر مقاله اصلی نسبت به Reality Check می‌تواند نسبت به گزینه‌های ضعیف/نامرتبط کم‌حساس‌تر و قدرتمندتر باشد؛ انتخاب نهایی باید با estimand و ساختار candidate matrix تطبیق داده شود.
- BH/FDR برای غربال اکتشافی تعداد زیادی فرضیه قابل بررسی است؛ اما جای آزمون family-wise برتری، OOS زمانی یا Lockbox را نمی‌گیرد.
- DSR فقط پس از اعتبارسنجی فرمول، مقیاس Sharpe، skew/kurtosis، تعداد مشاهدات و توزیع trial Sharpe استفاده شود.
- PBO/CSCV فقط با ماتریس کامل بازده candidateها و تعریف دقیق rank/logit؛ PBO آزمون آینده‌نگر نیست.
- WFE فقط تشخیصی باشد؛ نسبت در IS نزدیک صفر یا منفی ناپایدار است.
- آزمون‌های DM/Clark-West فقط در شرایط مدل/فرض مربوط خود؛ Clark-West آزمون عمومی برای هر ablation نیست.

### 5.4 نکات ریاضی مهم

- فرمول PSR/DSR باید جمله تعدیل واریانس را با **ریشه دوم** در مخرج داشته باشد. در ممیزی کد مرجع قبلی، ریشه دوم حذف شده بود؛ بنابراین آن پیاده‌سازی رد است تا با محاسبات مرجع مستقل تطبیق داده شود.
- DSR>0.95 احتمال پسین سودده‌بودن استراتژی نیست؛ آماره‌ای احتمالاتی نسبت به benchmark Sharpe و مفروضات روش است.
- افزودن Newey–West به‌صورت مکانیکی، DSR مبتنی بر فرض iid را خودکار اصلاح نمی‌کند؛ باید فرمول/estimand وابستگی‌پذیر جداگانه اعتبارسنجی شود.
- PBO استاندارد با رتبه OOS برنده IS و logit تعریف می‌شود؛ نسبت ساده OOS/IS همان PBO نیست.
- حداقل 16 بلوک CSCV قانون جهان‌شمول نیست؛ تعداد بلوک و روش تقسیم باید sensitivity analysis داشته باشد.
- WFE یا نسبت خام OOS/IS با مخرج صفر/منفی قابل اتکا نیست.
- آستانه‌های 200، 50، 300 معامله، DSR 0.95، PBO 0.2/0.25/0.5، PF 1.1/1.3 و WFE 0.5 را فعلاً تصویب نمی‌کنم. هیچ‌کدام بدون اثر اقتصادی حداقلی، پراکندگی، وابستگی و power analysis معنا ندارند.

### 5.5 Bootstrap و permutation

Stationary Bootstrap یک روش معتبر برای سری‌های ضعیفاً وابسته و ایستا تحت فروض خودش است؛ اما به‌طور خودکار نوسان خوشه‌ای، تغییر رژیم، ساختار جلسه یا پرش‌های قیمت را کامل حفظ نمی‌کند. Block bootstrap ثابت هم ذاتاً نامعتبر نیست.

پیشنهاد:
- برای event/return uncertainty از بلوک‌های زمانی و زوجی‌سازی استراتژی/benchmark استفاده شود؛
- برای drawdown و معیارهای مسیرمحور، در صورت امکان سری quote/return هم‌زمان بازنمونه‌گیری و کل signal→execution→portfolio دوباره اجرا شود؛
- طول بلوک با روش مستند و چند طول جایگزین بررسی شود؛
- پیوستگی قیمت در محل اتصال بلوک‌ها، spread، session و event windows کنترل شود؛
- trade-list iid bootstrap فقط تشخیصی فرعی باشد.

Permutation باید null مشخص داشته باشد. block-shift ساده سیگنال همیشه معتبر نیست؛ ممکن است وابستگی به volatility، session و market state را خراب کند. چند null با حفظ ویژگی‌های متفاوت طراحی و تشخیص حفظ/تخریب هر کدام گزارش شود. کل فرایند کشف و انتخاب باید روی null نیز اجرا شود تا معلوم شود موتور جست‌وجو خودش edge مصنوعی می‌سازد یا خیر.

### 5.6 توان آماری و حداقل نمونه

هیچ تعداد معامله ثابت را به‌عنوان قانون پذیرش تعیین نمی‌کنم. توان باید برای حداقل اثر اقتصادی از پیش تعریف‌شده، با پراکندگی واقعی و وابستگی episodeها/بازده‌ها شبیه‌سازی شود. اعداد iid مانند 785 یا 3,140 معامله فقط تقریب برنامه‌ریزی اولیه‌اند و معیار مستقیم پروژه نیستند.

گزارش باید raw trades، unique episodes، effective sample size، CI width و توان برآوردشده را جدا نشان دهد.

## 6) داده، زمان و اجرای سفارش

1. زمان ذخیره‌سازی UTC؛ sessionها با IANA timezone محلی لندن/نیویورک و DST همان تاریخ محاسبه شوند. پنجره ثابت UTC برای killzone محلی کافی نیست.
2. هر feature، event، label و order دارای timestamp و مرز availability مشخص باشد.
3. برای خرید، ورود Ask و خروج Bid؛ برای فروش، ورود Bid و خروج Ask؛ مشروط به معنای واقعی quote و قواعد trigger همان feed/broker.
4. اگر fill با Bid/Ask واقعی انجام شده، spread دوباره از PnL کم نشود. Slippage، commission، swap و هزینه‌های خارج از quote جدا لحاظ شوند.
5. داده Dukascopy برای research با شرایط اجرای LiteFinance یکسان فرض نشود. spread صفر ادعاشده در تنظیم حساب به معنی صفر بودن slippage، commission، swap، gap یا هزینه فرصت نیست. شرایط حساب و قرارداد باید با شواهد واقعی کالیبره شوند.
6. خبرها با timestamp انتشار، تقویم تاریخی، revision/vintage و timezone درست ثبت شوند. فیلتر خبری که بعد از دیدن ضررها اضافه شود، آزمون پسینی است.
7. M1 ترتیب برخورد SL/TP داخل دقیقه را معلوم نمی‌کند. از tick/داده ریزتر استفاده شود یا قاعده محافظه‌کارانه از پیش ثبت شود.
8. Tick Volume فقط proxy فعالیت همان feed است؛ برای ادعای order flow باید داده معاملات/quote/depth معتبر و venue مشخص وجود داشته باشد. COMEX futures مسیر پژوهشی جداگانه است و بدون basis/roll/session model معادل spot نیست.

## 7) وضعیت فعلی G4 v2 — ممیزی تکمیلی ایستا

فایل‌های فعلی شاخه دوباره خوانده شدند. قرارداد v2 نسبت به کد مرجع اصلاحات مهمی دارد: long Ask-in/Bid-out، short Bid-in/Ask-out، stop-only در هر دو حالت، gap-through-stop در قیمت بدتر open، ورود t+1، جداسازی slippage و عدم کسر دوباره spread. گزارش مخزن 20 تست synthetic را PASS اعلام کرده است؛ در این بررسی اجرای تازه تست‌ها انجام نشد.

**نکته جدیدی که در بازبینی ایستای کد دیدم:**
اگر در کندل ورود/بعدی، quote سمت خروج در open از target عبور کرده باشد و سپس در همان کندل به stop هم برسد، ترتیب زمانی معلوم است: target در open قابل اجرا بوده و پیش از برگشت بعدی رخ داده است. اما منطق فعلی، چون هر دو سطح در high/low لمس شده‌اند، در حالت conservative بدون توجه به این تقدم قطعی، stop-first انتخاب می‌کند. این مورد می‌تواند نتیجه را بیش از حد بدبینانه و خلاف مسیر معلوم open کند. باید در fixture جداگانه تست شود: gap-through-target at open سپس برگشت تا stop در همان bar. در مقابل، gap-through-stop در open باید فوراً stop محسوب شود.

نواقص/فرض‌های باقی‌مانده:
- کنترل سازگاری هم‌زمان Bid/Ask و spread منفی/crossed quote در ورودی صریح نیست.
- fill شدن target limit صرفاً با لمس OHLC فرض می‌شود؛ صف، نقدشوندگی، عدم fill و جزئیات اجرای سفارش مدل نشده‌اند. این فرض ممکن است خوش‌بینانه باشد.
- کمیسیون، swap، partial fill، latency، market impact، sizing، margin، هم‌زمانی معاملات و portfolio state وجود ندارد.
- مدل فقط market entry در open کندل بعدی دارد؛ limit/stop entry، expiry سفارش و cancellation/invalidation کامل مدل نشده‌اند.
- timestamp واقعی و timezone در API simulator وجود ندارد؛ فقط index کندل استفاده می‌شود.
- این موتور به‌تنهایی backtester نیست و هیچ نتیجه سودآوری از آن قابل استنتاج نیست.

**تصمیم من:** G4 v2 را baseline مهندسی حفظ کنیم، ولی تا رفع edge case بالا، اضافه‌شدن تست‌های adversarial و ساخت portfolio engine آن را برای بک‌تست پژوهشی تأیید نکنیم. هیچ تغییری در کد در این مرحله اعمال نشده است.

## 8) پروتکل اجرایی پیشنهادی نهایی (نسخه پیشنهادی، هنوز تصویب/اجرا نشده)

### مرحله 0 — Data/Execution Contract
- schema، timestamp semantics، UTC، Bid/Ask، tick size، timeframe boundaries، missing bars، DST، source/version، spread/commission/slippage/swap.
- تفکیک research feed و execution broker.
- ممیزی coverage جداگانه برای Development، Validation و Lockbox؛ هیچ داده خامی overwrite نشود.

### مرحله 1 — Preregistration و Trial Ledger
- سؤال و فرضیه، primary endpoint، minimum economic effect، family hierarchy، candidate budget، parameter grid، nulls، baselines، costs، stop rules و access policy.
- ثبت هر اجرا با hash کد/داده/config و نتیجه مثبت/منفی.
- تعریف feature `available_at` و label interval.

### مرحله 2 — Split و Governance
- حفظ split اولیه 2016–2022 Development، 2023–2024 Validation، 2025–2026-11 Lockbox فقط به‌عنوان پیشنهاد فعلی.
- قبل از استفاده، fresh QA و کنترل coverage/quality همه بازه‌ها.
- purged chronological WFA داخل Development؛ CPCV/CSCV فقط diagnostic مکمل.
- Validation با candidate set محدود و قاعده انتخاب از پیش ثبت‌شده؛ Lockbox تا freeze نهایی بسته بماند.

### مرحله 3 — Baselines
- no-trade/cash؛ matched random؛ trend/momentum؛ breakout؛ mean-reversion؛ false-break/swing baseline.
- ریسک، exposure، زمان نگهداری، تعداد/زمان ورود و هزینه‌ها همسان شوند.

### مرحله 4 — Dual Discovery
- Track A: Close/return motifs، Matrix Profile و در صورت توجیه SAX.
- Track B: OHLC/path-aware patterns و primitives.
- در هر fold تمام normalization، clustering، feature selection و shapelet fitting فقط روی train.
- بودجه جست‌وجو و exclusion zone و motif length قبل از دیدن نتایج ثبت شود.
- ICT/PA/Elliott/Fib هرکدام خانواده مستقل با rule spec مستقل باشند.

### مرحله 5 — Event Study و Negative Controls
- parent episode ID، start/completion/confirmation/available_at و end/invalidation.
- افق‌های ثابت و از پیش ثبت‌شده؛ هم‌پوشانی/uniqueness گزارش شود.
- null generators متعدد با حفظ ساختارهای هدف؛ کل pipeline discovery/selection روی null اجرا شود.
- تأخیر ورود t+1/t+2 و هزینه/سناریوهای تنش از پیش تعیین شوند.

### مرحله 6 — Mechanical Setup & Execution
- schema مکانیکی کامل برای order/entry/exit/SL/TP/expiry/cancel.
- Bid/Ask سمت صحیح؛ gap، intrabar ambiguity، non-fill، commission، swap، slippage.
- portfolio engine برای concurrent signals، risk, exposure, max positions, re-entry و day/session limits.
- تست‌های واحد، property-based و adversarial؛ second-engine differential test.

### مرحله 7 — Development Walk-Forward
- nested chronological WFA؛ انتخاب مدل/پارامتر فقط در train و معیارهای frozen.
- ارزیابی fold-by-fold و stitched portfolio path.
- ablation و مقایسه paired با baseline؛ multiple-testing correction در خانواده از پیش تعیین‌شده.

### مرحله 8 — Validation
- تعداد اندک نامزدهای از پیش تعیین‌شده؛ یک تصمیم انتخاب/تأیید بر مبنای rule ثابت.
- ثبت access و تصمیم‌ها؛ هر تغییر پس از مشاهده، Validation را به داده توسعه تبدیل می‌کند.

### مرحله 9 — Final Freeze و Lockbox
- hash داده، کد، پارامتر، candidate set، هزینه، معیارها و گزارش قبل از بازکردن.
- یک بار اجرا برای candidate set نهایی؛ بدون retuning.
- اگر نتیجه مبنای تغییر شد، Lockbox مصرف‌شده است و برای ادعای نهایی باید داده آینده تازه فراهم شود.

### مرحله 10 — Forward/Paper
- paper/forward validation برای اجرای واقعی و هزینه‌های تحقق‌یافته؛ پیش از هر تصمیم live.

## 9) دروازه‌های پذیرش پیشنهادی

یک candidate فقط وقتی از مرحله پژوهشی عبور کند که همه موارد زیر بررسی شده باشند:
1. قواعد کاملاً causal و deterministic باشند.
2. event study از null و baseline مربوط شواهد افزوده نشان دهد.
3. executable net expectancy پس از تمام هزینه‌ها از حداقل اثر اقتصادی از پیش ثبت‌شده بیشتر باشد؛ CI وابسته‌به‌زمان این نتیجه را پشتیبانی کند.
4. paired comparison با baseline هم‌ریسک مزیت افزوده نشان دهد.
5. نتیجه با هزینه و تأخیر پایه و stress از بین نرود.
6. به چند معامله استثنایی، یک سال یا رژیم کوچک وابسته نباشد.
7. effective sample size و power برای ادعای موردنظر کافی باشند.
8. اصلاح multiple testing و کنترل null روی کل search pipeline انجام شده باشد.
9. مسیر portfolio و drawdown با قیود واقعی قابل قبول باشد.
10. Lockbox فقط پس از freeze و بدون استفاده تطبیقی مصرف شده باشد.

اگر CI اثر اقتصادی را پشتیبانی نکند یا power ناکافی باشد، نتیجه «اثبات‌نشده» است؛ اگر فقط پس از هزینه/تأخیر فروبپاشد، به‌عنوان ستاپ اجرایی رد می‌شود؛ اگر داده/کد ناقص باشد، آزمون معتبر نیست.

## 10) مسائل باز که هنوز نباید حدس زده شوند

- حداقل اثر اقتصادی مطلوب بر حسب R و واحد سرمایه/ریسک.
- تعداد/بودجه نهایی خانواده‌ها و candidateها.
- تعریف دقیق episode، re-entry و هم‌پوشانی.
- primary family-wise test و null suite.
- روش/طول بلوک و estimand bootstrap.
- روش power analysis و حداقل effective sample.
- هزینه واقعی LiteFinance و شرایط حساب/نماد.
- کامل‌بودن دقیق همه بازه‌ها و زمان دسترسی Lockbox.
- مدل سفارش target limit و قواعد non-fill.
- اینکه داده ریزتر از M1 برای حل intrabar ambiguity در دامنه فعلی موجود است یا نه.

## 11) نتیجه نهایی

من با جهت کلی پنج نظر موافقم، اما سه اصلاح مهم دارم:

1. **Close-first را به Close-only یا مسیر اجباری تک‌خطی تبدیل نکنیم؛ Close و OHLC دو track مستقل و موازی باشند.**
2. **به‌جای انباشتن شاخص‌های آماری، یک hierarchy از estimand، baseline و آزمون اصلی بسازیم؛ DSR/PBO/WFE صرفاً diagnostics باشند و آستانه‌های عددی فعلی تا power/economic design نهایی نشوند.**
3. **قبل از هر backtest، simulator و portfolio execution را مستقل و adversarial تست کنیم؛ G4 v2 فعلی هنوز برای نتیجه‌گیری پژوهشی کافی نیست.**

این معماری از جست‌وجوی آزاد، ترکیب دلخواه اندیکاتورها و انتخاب بهترین backtest تاریخی قابل‌دفاع‌تر است؛ اما هیچ سودآوری را تضمین نمی‌کند.

## 12) منابع علمی بررسی‌شده در این جمع‌بندی

- Bailey et al., *The Probability of Backtest Overfitting* (2017): چارچوب PBO/CSCV و رتبه نسبی برنده IS در OOS. https://doi.org/10.21314/JCF.2016.322
- Bailey & López de Prado, *The Deflated Sharpe Ratio* (2014): تعدیل Sharpe برای انتخاب چندگانه و غیرنرمال بودن؛ فرمول PSR/DSR و trial distribution باید دقیق پیاده‌سازی شود. https://doi.org/10.3905/jpm.2014.40.5.094
- White, *A Reality Check for Data Snooping* (2000): آزمون برتری پس از جست‌وجوی مدل‌ها در برابر benchmark. https://doi.org/10.1111/1468-0262.00152
- Hansen, *A Test for Superior Predictive Ability* (2005): آزمون SPA و مقایسه با Reality Check. https://doi.org/10.1198/073500105000000063
- Benjamini & Hochberg (1995): کنترل FDR؛ هدف آن با کنترل family-wise یکسان نیست. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
- Politis & Romano, *The Stationary Bootstrap* (1994): بازنمونه‌گیری بلوک‌های تصادفی‌طول برای مشاهدات ضعیفاً وابسته و ایستا؛ فرض ایستایی و estimand همچنان مهم است. https://doi.org/10.1080/01621459.1994.10476870
- López de Prado, *Advances in Financial Machine Learning* (2018), Chapter 7: purging/embargo برای هم‌پوشانی بازه اطلاعاتی labelها؛ جایگزین WFA زمانی نیست.

## 13) سابقه و محدودیت این جمع‌بندی

- این سند، سنتز و نظر تحلیلی بر اساس پنج ورودی مستقل است؛ رأی‌گیری یا اثبات تجربی نیست.
- منابع اصلی آماری بالا با صفحات ناشر/متن مقاله در حد ادعاهای اصلی تطبیق داده شدند؛ همه 28 منبع گزارش‌های قبلی، مطالعات Elliott، ادعاهای structural break طلا و داده‌های هزینه/ساعت بازار، یک‌به‌یک راستی‌آزمایی نشده‌اند.
- Lockbox و داده‌های خام باز نشدند؛ پوشش July/October 2026 طبق آخرین QA شناخته‌شده ناقص است و قبل از هر آزمون به ممیزی تازه نیاز دارد.
- کد G4 فقط ایستا بازبینی شد؛ تست‌های 20گانه‌ای که گزارش قبلی PASS اعلام کرده، در این نوبت دوباره اجرا نشدند.
- هیچ کد اجرایی، داده خام، split، آستانه یا استراتژی در این جمع‌بندی تغییر نکرد.

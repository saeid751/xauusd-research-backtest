# معماری مرجع تلفیقی کشف مزیت معاملاتی XAUUSD
**نام معماری:** XAUUSD-HSSD — Regime-Aware Hybrid Statistical Setup Discovery  
**تاریخ تلفیق:** 2026-12-18  
**وضعیت:** SPECIFICATION / پیش از آزمایش تجربی؛ هیچ ستاپی سودده یا VALIDATED نیست.  
**شاخه ثبت:** `research/canonical-xauusd-edge-architecture-2026-12-18`

> این سند، نسخه مرجع تلفیقی دو سند ۱۷ دسامبر (گزارش معماری HSSD و نقد مستقل GPT-6) به‌علاوه تکمیل بخش‌های H تا Q ارائه‌شده در ۱۸ دسامبر است. تکرارهای غیرضروری حذف و اصلاحات انتقادی جذب شده‌اند. دو سند مبدأ بدون تغییر نگهداری شده‌اند تا سابقه و امکان بازبینی باقی بماند.

## 1. هدف و حکم معماری

هدف، کشف مزیت قابل‌معامله در XAUUSD Spot است که:
- تعریف علّی، مکانیکی، قطعی و قابل‌بازتولید داشته باشد؛
- با داده واقعی و اجرای صحیح Bid/Ask سنجیده شود؛
- پس از spread، commission، slippage، swap و سایر هزینه‌های مرتبط مزیت خالص نشان دهد؛
- در ارزیابی زمانی خارج از نمونه و رژیم‌های مختلف دوام بیاورد؛
- در برابر کنترل‌های منفی، انتخاب چندگانه، تغییر پارامتر و تأخیر اجرا مقاوم باشد.

**انتخاب معماری مهندسی:** HSSD؛ اما این انتخاب به معنی اثبات برتری تجربی هیچ روش یا ستاپی نیست.

### سه جریان مکمل کشف

1. **فرضیه‌های شناخته‌شده (Known-Hypothesis Track):** Price Action، ICT/SMC، Trend/Momentum، Mean Reversion، اندیکاتورها، Fibonacci و Elliott با تعاریف مکانیکی و بدون امتیاز ویژه.
2. **کشف هندسی مستقل (Shape-first):** کشف motif/shapelet/زیرتوالی از مسیر قیمت بدون تحمیل نام یا روایت شناخته‌شده.
3. **کشف رفتاری و مسیرمحور (Path-aware / Behavior):** توالی تشکیل، شکست، reclaim، persistence، wick، range، volatility، spread و زمینه زمانی؛ سپس استخراج قواعد آماری قابل‌تفسیر.

دو مسیر داده‌محور Shape-first و Path-aware باید جداگانه و با بودجه و معیارهای مقایسه‌پذیر ارزیابی شوند. هر سه جریان در یک موتور رویداد، اجرای معامله، ارزیابی زمانی و کنترل آماری مشترک به هم می‌رسند.

## 2. اصول غیرقابل‌مذاکره

- نماد XAUUSD Spot است؛ نه XAUUSDT.
- داده خام UTC و immutable است؛ هیچ OHLC یا زمان ناقصی با پرکردن مصنوعی پنهان نمی‌شود.
- Bid و Ask جدا حفظ می‌شوند؛ Mid برای اجرای معامله مجاز نیست.
- هیچ ویژگی، swing، regime، motif، ناحیه یا برچسبی پیش از زمان واقعی دسترسی به آن قابل استفاده نیست.
- زمان رخداد، زمان تأیید، زمان تصمیم، زمان ارسال سفارش و زمان اولین اجرای مجاز جدا ثبت می‌شوند.
- نظر مدل‌های هوش مصنوعی فقط ورودی پژوهش است؛ اجماع مدل‌ها شاهد سودآوری نیست.
- تمام تلاش‌ها، از جمله نتایج منفی، شکست‌ها و آزمایش‌های کنارگذاشته‌شده ثبت می‌شوند.
- کد، تنظیمات، داده، ویژگی، موتور اجرا و معیار انتخاب باید نسخه و Hash مشخص داشته باشند.
- هیچ نتیجه‌ای بدون گزارش QA، Manifest، اجرای قابل‌بازتولید و بررسی مستقل پذیرفته نمی‌شود.
- تغییر در تعریف فرضیه پس از مشاهده نتیجه، نسخه/نامزد تازه و ثبت‌شده می‌خواهد.
- داده Validation و Lockbox فقط پس از اثبات استقلال و ثبت تاریخچه دسترسی استفاده می‌شوند.

## 3. ترتیب دروازه‌های حیاتی

ترتیب زیر بر نقشه‌های قبلی اولویت دارد؛ ساخت Feature Store یا ML نباید از ممیزی اجرای معامله جلو بزند.

| Gate | موضوع | شرط عبور |
|---|---|---|
| G0 | پروتکل، تاریخچه، شاخه‌ها و فایل‌های موجود | ممیزی سوابق و جلوگیری از تکرار |
| G1 | Data Contract، QA و Manifest | پوشش و سلامت اثبات‌شده برای بازه مورد استفاده |
| G2 | تاریخچه دسترسی Validation/Lockbox | استقلال یا آلودگی صریحاً تعیین تکلیف شود |
| G3 | شبیه‌ساز Bid/Ask و اجرای سفارش | آزمون مرجع Long/Short، Gap، SL/TP و زمان ورود |
| G4 | Causality و Time Alignment | Prefix Invariance و آزمون‌های عدم نشت PASS |
| G5 | پیش‌ثبت فرضیه، Trial Budget و Endpoint | ثبت پیش از دیدن نتیجه |
| G6 | Baseline و Negative Controls | اجرای همسان و قابل‌بازتولید |
| G7 | Feature/Event Store و Regime Baseline | زمان دسترسی و نسخه ویژگی معتبر |
| G8 | سه جریان کشف | ثبت کامل جست‌وجو و قواعد استخراج‌شده |
| G9 | Nested Walk-Forward و آمار | انتخاب داخل Train و ارزیابی بیرونی مستقل |
| G10 | Robustness و هزینه | مزیت در سناریوهای محافظه‌کارانه |
| G11 | Validation و Freeze | نامزدهای محدود و مشخصات Hash‌شده |
| G12 | Lockbox | فقط یک ارزیابی از نامزد منجمد، مشروط به استقلال |
| G13 | Forward/Shadow Monitoring | تأیید سازگاری اجرا و بازار زنده |

**مانع اولویت‌دار:** ممیزی قبلی موتور G4 چند نقص بحرانی گزارش کرده است: استفاده از سمت نادرست قیمت برای خروج Short، احتمال نادیده‌گرفتن Stop در یک حالت intrabar، تعریف ناکافی Gap-through-stop و ابهام در اندیس/زمان ورود. تا اصلاح و تست مستقل این موارد، نتایج بک‌تست متکی به آن موتور پذیرفته نمی‌شوند.

## 4. قرارداد داده، زمان و ویژگی

### 4.1. تایم‌فریم‌ها

| تایم‌فریم | نقش |
|---|---|
| M1 | اجرای معامله، quote، spread، SL/TP و gap |
| M5/M15 | نامزدهای سیگنال و ساختار کوتاه‌مدت |
| H1/H4 | زمینه روند، ساختار و نوسان |
| D1/W1/MN1 | زمینه روزانه، هفتگی و ماهانه |

کندل بالاتر فقط پس از بسته‌شدن و ثبت `available_time` قابل استفاده است. MN1 بر مبنای ماه تقویمی ساخته می‌شود، نه ۳۰ روز ثابت. تعداد محدود کندل ماهانه در Development، آموزش مدل پیچیده ماهانه را محدود می‌کند؛ warm-up با داده آینده ممنوع است.

### 4.2. زمان و DST

- خام در UTC؛ تبدیل سشن‌ها با IANA `America/New_York` و `Europe/London`.
- پنجره‌ها نیمه‌باز `[start,end)` هستند.
- فرضیه «London Killzone برحسب ساعت نیویورک» با «سشن محلی لندن» دو تعریف مستقل است.
- پنجره‌های پیشنهادی اولیه: London 02:00–05:00 نیویورک، NY AM 07:00–10:00 نیویورک، flatten ساعت 16:00 نیویورک. این‌ها فرضیه‌های قابل آزمون‌اند، نه حقایق ثابت بازار.

### 4.3. ویژگی‌ها

ویژگی‌های پایه می‌توانند شامل Price/Returns، Body/ATR، wick ratios، CLV، range، ATR/realized volatility، trend/momentum، swing/structure، time/session، spread/ATR، persistence، reclaim speed، distance-to-extreme و ویژگی‌های چندتایم‌فریمی باشند.

فرمول نمونه:
- `BodyStrength = abs(C-O)/ATR`
- `CLV = (2*C-H-L)/(H-L)`؛ برای `H=L` باید سیاست صریح داشته باشد.
- `ER = abs(C_t-C_{t-n}) / sum(abs(diff(C)))`؛ مخرج صفر باید مدیریت شود.

RSI/MACD و سایر اندیکاتورها باید ارزش افزوده نسبت به مدل price-only را نشان دهند؛ خلاصه‌سازی تاریخچه قیمت به‌خودی‌خود اطلاعات خارجی تازه ایجاد نمی‌کند. VWAP فقط با منبع حجم معتبر و معنای روشن بررسی شود. Tick volume یا حجم OTC نباید حجم کل بازار طلا تلقی شود.

## 5. تعریف رویداد، کشف و کنترل هم‌پوشانی

### 5.1. واحد رویداد

برای هر رخداد:
`event_id`, `event_cluster_id`, `event_time`, `confirmation_time`, `decision_time`, `available_time`, `label_end_time`, `feature_start_time` ثبت شود.

سیگنال‌های متوالی ناشی از یک حرکت پیوسته نباید به‌عنوان مشاهدات مستقل شمرده شوند. قاعده ادغام، افق هم‌پوشانی و تحلیل حساسیت آن پیش‌ثبت شود. تعداد سیگنال خام، معاملات، رویدادهای یکتا، خوشه‌ها، روزهای معاملاتی مستقل و ESS جدا گزارش شوند.

### 5.2. Shape-first

- نمایش‌های مختلف مسیر قیمت (بازده تجمعی نرمال‌شده، مسیر مشتق‌شده و در صورت نیاز نمودار Close) بررسی شوند.
- پنجره‌های چندطولی، Matrix Profile، Shapelet و clustering فقط با محاسبه علّی و فرهنگ الگوی آموخته‌شده از Train مجازند.
- نمونه تاریخی فقط وقتی قابل استفاده است که انتهای پنجره شکل و افق برچسب آن پیش از cutoff آموزش کامل شده باشد.
- هر prototype، پارامتر، طول پنجره، معیار فاصله و نتیجه جست‌وجو در ledger ثبت شود.

### 5.3. Path-aware / Behavior

ویژگی‌های رفتاری مانند compression، breakout depth، closing strength، reclaim speed، wick asymmetry، ATR-normalized movement، distance to recent extreme، spread/ATR، directional persistence و session position بررسی شوند.

ابتدا روابط دو یا سه‌ویژگی و قواعد ساده/قابل‌تفسیر آزموده شوند. کشف نباید نام ICT یا نتیجه مطلوب را دریافت کند. پس از کشف، شباهت/تفاوت آن با تعاریف مکانیکی ICT بررسی می‌شود.

### 5.4. Known-Hypothesis Track

خانواده‌ها شامل:
- ساختار: Swing، BOS، CHoCH، MSS؛
- نقدینگی: Equal High/Low، Sweep، Turtle Soup، prior-day/week/session levels؛
- ناحیه/عدم‌تعادل: FVG/iFVG، OB، Breaker، Mitigation، Displacement، Premium/Discount و OTE؛
- Price Action: Engulfing، Pin Bar، Inside/Outside Bar، False Breakout، Breakout/Retest؛
- Trend/Momentum/Mean Reversion: EMA/SMA، RSI، MACD، ADX/DMI، Bollinger؛
- زمان/نوسان/سشن؛
- Fibonacci و Elliott فقط با swingهای تأییدشده و قواعد ابطال علّی.

هر اصطلاح باید تعریف عددی، زمان تشکیل، زمان تأیید، ابطال، ورود، SL/TP و انقضا داشته باشد. عباراتی مانند «ناحیه قوی» یا «نقدینگی واضح» بدون قاعده عملیاتی ممنوع‌اند. Liquidity در OHLC/BidAsk فقط proxy رفتار قیمت است؛ اثبات سفارش نهادی نیست.

## 6. قرارداد سیگنال و معامله

### 6.1. زمان ورود

اگر کندل M15 در 10:15 بسته شود، سیگنال زودتر از بسته‌شدن آن معتبر نیست. ورود پایه، Open اولین M1 قابل معامله پس از تأیید است؛ مدل تأخیر صفر فقط با تقدم منطقی تأیید بر سفارش مجاز است. تأخیر یک و دو کندل M1 جداگانه آزموده شوند. داده M1 اجرای میلی‌ثانیه‌ای را اثبات نمی‌کند.

### 6.2. سمت قیمت

| معامله | ورود | خروج و Triggerهای SL/TP |
|---|---|---|
| Long | Ask | Bid |
| Short | Bid | Ask |

`PnL_long = Q × (Bid_exit - Ask_entry)`  
`PnL_short = Q × (Bid_entry - Ask_exit)`

پس از محاسبه PnL مظنه، کمیسیون، لغزش، Swap و سایر هزینه‌های واقعی کسر می‌شوند. اگر spread در Bid/Ask لحاظ شده، دوباره کسر نمی‌شود.

### 6.3. حد ضرر و هدف

قواعد اولیه:
- Sweep/Reversal: فراتر از انتهای Sweep؛
- FVG: پشت مرز ابطال؛
- OB: پشت مرز دور ناحیه؛
- Breakout: پشت Swing/مرز ساختاری؛
- Momentum: آخرین Swing معتبر یا نسخه ATR مستقل؛
- Elliott: نقطه ابطال ساختار موج؛
- Motif بدون ساختار صریح: ATR استاندارد به‌عنوان نامزد جدا.

برای Long مبتنی بر Sweep:
`SL = L_sweep - 0.05 × ATR` و `D = EntryAsk - SL`.
اگر `D < 0.5 ATR`، انتقال به حداقل فاصله فقط در سیاست از پیش ثبت‌شده مجاز است؛ اگر `D > 2 ATR`، نامزد پایه حذف می‌شود، نه اینکه SL مصنوعی به ساختار نزدیک شود.

اهداف مستقل:
`TP_1R = Entry + D`، `TP_2R = Entry + 2D`، `TP_3R = Entry + 3D`.
برای Long برخورد با Bid و برای Short با Ask سنجیده می‌شود. هر هدف و سیاست خروج نامزد مستقل است. یک خروج استاندارد مشترک نیز برای مقایسه کیفیت ورودها نگهداری شود.

### 6.4. اجرای محافظه‌کارانه

- لمس SL و TP در یک M1: سناریوی اصلی SL-first؛ کران جایگزین جدا گزارش شود.
- Gap از SL: اولین قیمت قابل اجرای نامطلوب، نه Fill تضمینی در قیمت Stop.
- Gap از TP: اجرای محافظه‌کارانه در هدف مگر بهبود قیمت مستند باشد.
- نبود Quote هم‌زمان: عدم ورود و ثبت رخداد.
- عبور از ابطال پیش از ورود: لغو سفارش.
- Partial Fill فقط با داده مناسب مدل شود؛ در غیر این صورت محدودیت Fill کامل افشا شود.
- سیگنال هم‌زمان: اولویت ثابت پیش‌ثبت‌شده یا عدم معامله.
- دقیقه ناقص: طبق QA برچسب‌گذاری و از پرکردن مصنوعی پرهیز شود.

## 7. ریسک و هزینه

نسخه پایه پیشنهادی: ریسک هدف 0.5% Equity، یک پوزیشن هم‌زمان، حداکثر دو معامله در روز، توقف روزانه -2R، حداکثر نگهداری 240 دقیقه، flatten ساعت 16:00 نیویورک، اهداف 1R/2R/3R، بدون Martingale/Grid. این‌ها پارامترهای پیش‌نویس‌اند و باید قبل از آزمایش رسمی تثبیت شوند.

اندازه موقعیت فقط پس از تأیید contract size، tick value، ارز حساب، حداقل حجم و lot step کارگزار معتبر است. ریسک 0.5% هدف است، نه تضمین حداکثر زیان واقعی در Gap.

سناریوهای هزینه:
- C0: نظری و صرفاً برای منشأ مزیت؛
- C1: Bid/Ask مشاهده‌شده فید؛
- C2: هزینه کامل محیط اجرای هدف، فقط پس از کالیبراسیون؛
- C3/C4: 1.5× و 2× هزینه متغیر؛
- C5: تأخیر و لغزش نامطلوب؛
- C6: شرایط اسپرد نامطلوب تاریخی.

Dukascopy، LiteFinance MT5 و Vembit سه محیط متفاوت‌اند. نتیجه یک فید به دیگری قابل تعمیم خودکار نیست. اسپرد صفر ادعاشده درباره بروکر نباید به فید دیگر تعمیم یابد.

## 8. طراحی آماری و کنترل انتخاب

### 8.1. خروجی‌های مکمل

- Trade-level net R: Expectancy، win/loss distribution، MFE/MAE، هزینه و تمرکز سود.
- Daily portfolio return: شامل روزهای معتبر بدون معامله با بازده صفر؛ برای Sharpe/DSR، drawdown، bootstrap مسیرمحور و مقایسه نامزدها.

### 8.2. سلسله‌مراتب استنباط

1. صحت داده و اجرا؛
2. وجود رفتار شرطی در Event Study؛
3. ارزش افزوده نسبت به price/time/volatility baseline؛
4. قابلیت معامله پس از هزینه؛
5. تعمیم زمانی فرایند کشف؛
6. تأیید نامزد منجمد در Validation/Lockbox مستقل.

### 8.3. Multiple Testing

- Romano–Wolf Stepdown برای خانواده آزمون‌های مشخص و وابسته با بازنمونه‌گیری مشترک و آماره Studentized؛ FWER اولیه 5%.
- دفتر جست‌وجوی مستقل برای motif length، windows، shapelets، clusters، rules، feature selection، مدل‌ها، افق‌ها و تمام انتخاب‌های تطبیقی. سقف 300 نامزد اجرایی به‌تنهایی همه سوگیری جست‌وجو را کنترل نمی‌کند.
- Null controls باید کل pipeline و همان بودجه جست‌وجو را اجرا کنند؛ صرف تصادفی‌کردن ترتیب کل کندل‌ها مناسب نیست.
- DSR، PBO، CPCV، DM و Clark–West نقش‌های متفاوت دارند و جایگزین هم نیستند.

### 8.4. DSR / PBO / CPCV

DSR برای Sharpe تعدیل‌شده بابت انتخاب و غیرنرمال‌بودن بازده است؛ احتمال سودآوری آینده نیست. تعداد آزمون مؤثر با Effective Rank/Participation Ratio فقط تشخیصی برآورد شود و سه سناریوی trials تخمینی، محافظه‌کارانه و کل trials گزارش شود.

PBO/CSCV ریسک رتبه‌گیری و انتخاب بیش‌برازش‌شده در مجموعه نامزدها را بررسی می‌کند؛ p-value سودآوری نیست. CPCV حساسیت به ترکیب بلوک‌ها را نشان می‌دهد، اما چون بعضی Trainها می‌توانند پس از Test باشند، معیار اصلی بازسازی معامله زنده نیست. Nested chronological Walk-Forward معیار زمانی اصلی است.

### 8.5. Purging و Bootstrap

هر نمونه `feature_start_time`، `decision_time` و `label_end_time` دارد. تداخل پنجره برچسب حذف شود؛ Embargo متناسب با طول افق و ساختار اطلاعات تعیین شود، نه با عدد ثابت دلخواه.

برای CI معاملات، بازنمونه‌گیری بلوکی روز/زمان می‌تواند مناسب باشد؛ برای Drawdown، مسیر افت و محدودیت یک پوزیشن باید مسیر بازار/بازده بلوکی بازسازی و استراتژی دوباره اجرا شود. هم‌زمانی نامزدها حفظ شود. طول بلوک و روش Stationary/Moving Block با تحلیل حساسیت و پیش‌ثبت انتخاب شوند.

### 8.6. آزمون‌های دیگر

- IC/Spearman فقط رابطه پیش‌بینی را می‌سنجد؛ IC مثبت برابر سودآوری نیست.
- Diebold–Mariano برای مقایسه پیش‌بینی‌ها با loss و long-run variance مناسب است، نه اثبات مستقیم سودآوری استراتژی.
- Clark–West فقط برای مدل‌های پیش‌بینی تودرتو و مفروضات مناسب استفاده شود.
- Permutation، circular shift، matched-time و placebo باید فرض صفر و ساختار حفظ‌شده را روشن کنند.
- DSR/PBO/WFE و PF به‌تنهایی Gate کافی نیستند.

## 9. رژیم بازار

در شروع، مدل بدون فیلتر رژیم (S0) مرجع است. ابتدا ویژگی‌های پیوسته trend/volatility و interactionهای از پیش تعیین‌شده آزموده شوند. سپس:
- S1: فیلتر ساده رژیم؛
- S2: استراتژی‌های خاص رژیم، فقط با کفایت رویدادهای مستقل و پایداری آستانه‌ها.

از تقسیم زودهنگام بازار به ۹ سلول روند×نوسان پرهیز شود؛ کم‌نمونه‌کردن سلول‌ها و انتخاب آستانه‌ها خودشان فضای جست‌وجو می‌سازند. هر regime pipeline فقط روی Train هر Fold fit می‌شود و در Test صرفاً اعمال می‌گردد.

## 10. Walk-Forward، Validation و Lockbox

تقسیم پیشنهادی مشروط به ممیزی پوشش:
- Development: 2016-01 تا 2022-12؛
- Validation: 2023-01 تا 2024-12؛
- Lockbox: 2025-01 تا 2026-11.

Outer WF اولیه: آموزش تجمعی تا پایان سال و آزمون سال بعد (2019، 2020، 2021، 2022)؛ داخل Train هر Fold، انتخاب ویژگی، motif، regime، مدل، آستانه و رتبه‌بندی از ابتدا انجام می‌شود. Discovery و selection باید داخل حلقه nested باشند.

دو خروجی جدا گزارش شوند:
1. عملکرد الگوریتم انتخاب که ممکن است هر Fold نامزد متفاوتی برگزیند؛
2. عملکرد یک ستاپ ثابت با قواعد ثابت.

Validation فقط برای حداکثر پنج نامزد از پیش تثبیت‌شده و یک سیاست انتخاب مشخص استفاده شود. تغییر پسینی نامزد با مشاهده Validation، استقلال نسخه جدید را از بین می‌برد.

Lockbox فقط یک‌بار برای نامزد منجمد اجرا شود. پیش از اجرا، Candidate ID، Git SHA، Config/Data/Feature/Execution/Risk/Selection/Acceptance hashes ثبت شوند. اگر دسترسی قبلی به بازه Lockbox از جمله آزمایش‌های Vembit یا هر منبع دیگر اطلاعات اقتصادی همان بازه را وارد تصمیم کرده باشد، باید در Access Ledger ثبت شود؛ آلودگی فعلی قطعی نیست و نیازمند ممیزی است. اگر مستقل نیست، نام آن Lockbox معتبر نخواهد بود.

## 11. Baseline و معیارهای پذیرش

Baselineهای لازم: No Trade، Random Entry همسان، Randomized Pattern، Breakout ساده، EMA 9/21، Momentum، Mean Reversion، نسخه بدون فیلتر ستاپ، Buy-and-Hold صرفاً به‌عنوان مرجع جهت بازار، کنترل همسان سشن/رژیم/اسپرد و مدل آماری ساده price-only.

آستانه‌های اولیه زیر **پیش‌نویس** هستند، نه قانون نهایی:
- Net Expectancy نقطه‌ای > 0.05R؛
- کران پایین CI > 0؛ اگر ادعا «بیشتر از 0.05R» باشد، کران پایین باید از 0.05R بالاتر باشد؛
- PF پایه هدف اولیه ≥ 1.20؛
- PF در stress هزینه > 1؛
- DSR ≥ 0.95 به‌عنوان شرط کمکی؛
- PBO ≤ 0.25 به‌عنوان هشدار فرایند انتخاب؛
- WFE هدف تشخیصی ≥ 0.5، با تعریف رسمی و فقط وقتی مخرج معنادار است؛
- 300 معامله OOS فقط کف عملیاتی غربالگری، نه اثبات علمی؛
- محدودیت Drawdown بر اساس بودجه ریسک مصوب؛
- قابلیت اجرا و بازتولید شرط سخت.

توان آزمون و MDE با توزیع واقعی و وابستگی محاسبه شوند. تعداد معاملات، رویدادهای یکتا، روزهای مستقل و ESS جدا گزارش شوند. اگر توان کافی نیست، نتیجه INCONCLUSIVE است؛ کمبود توان با تغییر فرصت‌طلبانه پارامترها جبران نشود.

## 12. بودجه کمپین اول

کمپین پیشنهادی `XAU-EDGE-DISCOVERY-001` با 64 نامزد اولیه:
- Baseline و قواعد ساده: 12؛
- Price Action/ICT مکانیکی: 20؛
- Shape Motifs: 12؛
- Behavior/Statistical Discovery: 20.

این تعداد زیرمجموعه سقف موقت 300 است. پیش از ثبت، با S01–S15، فرضیه‌های H01–H20، Experiment Register و Trial Registry موجود تطبیق داده شود. تکرار فرضیه یا آزمایش قبلی ممنوع است مگر شکاف جدید و مستند وجود داشته باشد. بودجه تمام جست‌وجوهای ضمنی جداگانه ثبت شود.

## 13. مراحل پیاده‌سازی

1. Repository/history/protocol audit و Crosswalk وضعیت اجزای موجود؛
2. Data QA و Access/Lockbox audit؛
3. اصلاح و تست مستقل Execution Simulator؛
4. Causality Suite و Prefix Invariance؛
5. پیش‌ثبت و Trial Registry؛
6. Baseline و Null/Placebo Controls؛
7. Feature/Event Store و Regime baseline؛
8. Shape-first، Path-aware و Known-Hypothesis؛
9. Event Study و استخراج قواعد؛
10. بک‌تست Bid/Ask و تأخیر؛
11. ML ساده و تفسیرپذیر فقط داخل Train، پس از baseline؛
12. Nested Walk-Forward؛
13. Multiple Testing، DSR/PBO diagnostics و path-based bootstrap؛
14. Robustness، هزینه، رژیم و ablation؛
15. Validation، Freeze، Lockbox و Forward Monitoring.

مدل‌های پیچیده، DRL، Transformer/LSTM، Genetic Programming نامحدود، DTW سراسری M1، Elliott دستی و روش‌های فاقد specification در اولویت اولیه نیستند.

## 14. آزمون‌های نرم‌افزاری اجباری

`test_raw_data_hash_unchanged`, `test_bid_ask_timestamp_alignment`, `test_ohlc_invariants`, `test_no_future_features`, `test_prefix_invariance`, `test_swing_confirmation_delay`, `test_higher_timeframe_availability`, `test_monthly_bar_completion`, `test_dst_new_york`, `test_dst_london`, `test_session_boundary`, `test_long_entry_ask`, `test_long_exit_bid`, `test_short_entry_bid`, `test_short_exit_ask`, `test_gap_execution`, `test_ambiguous_intrabar_fill`, `test_no_double_spread_charge`, `test_position_limit`, `test_daily_trade_limit`, `test_daily_loss_limit`, `test_no_overlapping_labels`, `test_motif_dictionary_cutoff`, `test_training_only_transform`, `test_validation_access_control`, `test_lockbox_access_control`, `test_deterministic_reproduction`, `test_negative_results_preserved`.

## 15. ثبت آزمایش و وضعیت

هر Run باید حداقل شامل campaign/family/hypothesis/candidate/trial/run IDs، زمان ثبت، Git/Code/Config/Data/Feature/Execution hashes، split/fold، cutoff، seed، تعریف ورود/خروج، سمت Bid/Ask، سناریوی هزینه، تعداد سیگنال/معامله/رویداد/روز مستقل، ESS، نتایج خام و خالص، CI، آزمون‌ها، محدودیت‌ها و علت رد باشد.

وضعیت‌ها:
`PROPOSED`, `SPECIFICATION_REQUIRED`, `REGISTERED`, `NOT_TESTED`, `BLOCKED_BY_DATA`, `RUNNING`, `FAILED_TECHNICALLY`, `REJECTED`, `INCONCLUSIVE`, `DISCOVERY_PASSED`, `ROBUSTNESS_PASSED`, `VALIDATION_PASSED`, `FROZEN`, `LOCKBOX_PASSED`, `LOCKBOX_FAILED`, `FORWARD_TESTING`, `RETIRED`.

ثبت نتایج append-only باشد؛ نتیجه منفی حذف نشود.

## 16. آرشیو نظرهای هوش مصنوعی — اصل متن، نه خلاصه

از این تاریخ، هر نظر مدل باید به‌صورت پرونده مستقل و بدون بازنویسی متن اصلی ثبت شود:
- نام ارائه‌دهنده، مدل و نسخه دقیق؛
- تاریخ/زمان دریافت و کانال؛
- Prompt کامل و فایل/زمینه‌ای که مدل دیده؛
- پاسخ کامل verbatim، شامل کد، فرمول، جدول و منابع؛
- شناسه/لینک پیام یا ایمیل و پیوست اصلی؛
- Hash فایل اصلی و Hash نسخه ذخیره‌شده؛
- ترجمه یا خلاصه فقط در فایل جدا و با برچسب مشتق‌شده؛
- نقد GPT-6 و تصمیم پروژه در سند جداگانه، نه داخل متن اصلی مدل.

اگر متن کامل در دسترس نیست، وضعیت `SUMMARY_ONLY` یا `SOURCE_NOT_RECOVERED` ثبت شود؛ خلاصه هرگز جای اصل متن را نگیرد. نام یک مدل در فهرست ابزارها یا ایمیل ورود/امنیت، شاهد ارائه نظر نیست.

### وضعیت ایمیل در 2026-12-18

جست‌وجوی Gmail برای ایمیل‌های مرتبط با XAUUSD، Infinall، AshnaAI، FreeModel، DeepSeek، Grok و پاسخ‌های بازبینی انجام شد. تا زمان این ثبت، ایمیل حاوی پاسخ/نظر جدید و قابل انتساب به مدل دیگر پیدا نشد. ایمیل‌های مشاهده‌شده عمدتاً اعلان GitHub، اعلان ورود/امنیت و پیام‌های غیرمرتبط بودند. با رسیدن پاسخ واقعی، اصل ایمیل و همه پیوست‌های متنی باید verbatim در مسیر `model-reviews/raw/` ذخیره شود؛ سپس نقد و ادغام در فایل جدا انجام شود.

## 17. وضعیت شواهد و تصمیم فعلی

- این سند یک معماری تلفیقی و اصلاح‌شده است؛ اجرای بک‌تست یا اثبات edge انجام نداده است.
- گزارش‌های مبدأ در مسیر `research-hub/method-reviews/` بدون تغییر حفظ شده‌اند.
- اسناد موجود `README.md`، `setup-discovery-tracker.md`، `experiment-register.md` و ممیزی‌های قبلی همچنان مرجع تاریخچه و جزئیات موجودند؛ پیش از هر اجرای جدید باید Crosswalk ساخته شود.
- وضعیت واقعی داده، موتور اجرا و Lockbox باید از آخرین گزارش‌های اجرایی و فایل‌های workspace دوباره تأیید شود؛ این سند جایگزین QA نیست.
- هیچ ستاپی سودده، آماده معامله یا VALIDATED اعلام نمی‌شود.

## منابع اولیه و سوابق پروژه

- گزارش مبدأ HSSD: `research-hub/method-reviews/2026-12-17-user-gpt-xauusd-hssd-architecture-report.md`
- نقد مستقل و تطبیق GPT-6: `research-hub/method-reviews/2026-12-17-gpt6-critical-review-and-project-reconciliation-fa.md`
- روش اجرایی قبلی و فهرست خانواده‌ها: `research-hub/setup-discovery-method/README.md`
- Tracker: `research-hub/setup-discovery-tracker.md`
- Experiment Register: `research-hub/experiment-register.md`
- فهرست بازیابی‌شده نظرات AI و محدودیت بازیابی متن اصلی: `research-hub/setup-discovery-method/model-reviews/RECOVERED_AI_REVIEW_INVENTORY_2026-12-15.md`


## 18. الحاقیه بازیابی متن‌های اصلی — 2026-12-18

جست‌وجوی مجدد Library سه متن کاملِ مشاوره مستقل XAUUSD را پیدا کرد. متن استخراج‌شده هر سه، بدون بازنویسی تحلیلی در مسیر `research-hub/setup-discovery-method/model-reviews/raw/` ذخیره شده است:

1. `2026-12-15_unattributed-consultation-01_original.txt` — منبع Library: `Pasted text(8).txt`، 46,318 بایت گزارش‌شده، 30,132 نویسه متن استخراج‌شده.
2. `2026-12-15_unattributed-consultation-02_original.txt` — منبع Library: `Pasted text(9).txt`، 55,540 بایت گزارش‌شده، 37,612 نویسه متن استخراج‌شده.
3. `2026-12-15_unattributed-consultation-03_original.txt` — منبع Library: `Pasted text(10).txt`، 63,504 بایت گزارش‌شده، 39,810 نویسه متن استخراج‌شده.

برای هرکدام فایل metadata مستقل نیز ذخیره شده است. خواندن Files برای هر سه `has_more=false` و بدون هشدار بود. بااین‌حال نام ارائه‌دهنده/مدل در خود فایل‌ها به‌طور قابل اتکا مشخص نیست؛ بنابراین هر سه `UNATTRIBUTED` هستند و نباید به Infinall، Perplexity، DeepSeek یا مدل دیگری نسبت داده شوند.

این سه فایل، پاسخ جدید ایمیلی نیستند؛ اسناد متنی بازیابی‌شده از Library هستند. جست‌وجوی Gmail تا زمان این الحاقیه، ایمیل حاوی پاسخ جدید و قابل انتساب به مدل دیگر پیدا نکرد.


## 19. نمونه قرارداد ثبت رویداد و منشأ داده

نمونه زیر فقط Schema است؛ مقدارهای `null` عمداً خالی‌اند و در اجرای واقعی باید از داده، کد و نسخه پژوهش پر شوند. هیچ قیمت یا نتیجه فرضی به‌عنوان مشاهده واقعی ثبت نمی‌شود.

```yaml
schema_version: "1.0"
event:
  event_id: null
  event_cluster_id: null
  signal_time_utc: null
  confirmation_time_utc: null
  decision_time_utc: null
  earliest_executable_time_utc: null
  signal_price_side: null
entry:
  order_type: "market"
  timing_rule: "NEXT_EXECUTABLE_M1_OPEN"
  price_side_long: "ASK"
  price_side_short: "BID"
  delay_m1_bars: 0
stop:
  rule_id: null
  price: null
  distance_atr: null
target:
  multiple_r: null
  price: null
holding:
  max_minutes: 240
  flatten_ny_time: "16:00"
regime:
  trend: null
  volatility: null
  session: null
  spread_percentile: null
provenance:
  git_sha: null
  config_sha256: null
  dataset_sha256: null
  feature_version: null
  training_cutoff: null
  execution_model_version: null
  registered_at_utc: null
```

برای سیگنال M15، زمان تأیید برابر زمان بسته‌شدن کندل است؛ ورود پیش از آن ممنوع است. `delay_m1_bars=0` فقط وقتی مجاز است که ترتیب منطقی تأیید و ارسال سفارش رعایت شده باشد؛ سناریوهای تأخیر یک و دو کندل M1 باید به‌صورت آزمایش‌های مستقل ثبت شوند. قیمت و مقدارهای regime/provenance فقط از داده و artifactهای واقعی همان Run پر می‌شوند.

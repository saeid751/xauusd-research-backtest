# کاتالوگ روش‌های معاملاتی XAUUSD

نماد هدف XAUUSD Spot / LiteFinance XAUUSD_l است، نه XAUUSDT. این فهرست بانک فرضیه‌ها و قوانین پژوهشی است؛ وجود یک روش در کاتالوگ یا پیاده‌سازی proxy، به معنی اثبات سودآوری نیست.

**وضعیت‌ها**
- «قانون مکانیکی در runner»: نسخهٔ عددی و قابل‌تکرار در کد اجرا می‌شود.
- «Proxy»: فقط تقریب صریح OHLC از یک روش discretionary است، نه پیاده‌سازی کامل آن.
- «محدودیت داده»: بخشی از روش قابل آزمایش است، اما دادهٔ لازم برای نسخهٔ کامل وجود ندارد.
- «مسدود»: تا تعریف مکانیکی یا دادهٔ لازم فراهم نشود، نباید نتیجهٔ بک‌تست برای روش اصلی ادعا شود.

| ID | روش | تعریف/وضعیت runner |
|---|---|---|
| F01 | Engulfing | پوشش بدنهٔ کندل قبل؛ قانون مکانیکی |
| F02 | Pin Bar | نسبت wick/body و محل بسته‌شدن؛ قانون مکانیکی |
| F03 | Inside Bar | کندل داخل دامنهٔ قبلی و شکست؛ قانون مکانیکی |
| F04 | Outside Bar | گسترش سقف/کف و جهت close؛ قانون مکانیکی |
| F05 | Range Expansion | دامنه بزرگ‌تر از میانگین دامنه؛ قانون مکانیکی |
| F06 | Breakout | شکست Donchian 20 |
| F07 | Failed Breakout | شکست قبلی و برگشت به محدوده |
| F08 | Compression Breakout | فشردگی Bollinger و شکست کانال |
| F09 | Swing Failure | sweep سقف/کف rolling |
| F10 | Reversal | RSI برگشتی از 30/70 |
| F11 | Trend Continuation | EMA20/50 و ROC هم‌جهت |
| F12 | Support/Resistance | proxy روند/سطوح rolling |
| F13 | Market Structure | شکست ساختار rolling |
| F14 | Momentum | ROC و EMA |
| F15 | Mean Reversion | Z-score برگشتی از ±2 |
| F16 | ICT | sweep + ساختار + FVG proxy |
| F17 | SMC | sweep + MSS/FVG proxy |
| F18 | FVG | شکاف سه‌کندلی |
| F19 | Inverse FVG | proxy مبتنی بر gap |
| F20 | Order Block | کندل مخالف + displacement و شکست؛ proxy |
| F21 | Breaker | شکست ساختار بعد از کندل مخالف؛ proxy |
| F22 | Mitigation | proxy مبتنی بر کندل مخالف و شکست |
| F23 | Liquidity Sweep | همان قانون F09؛ alias، نه آزمایش مستقل |
| F24 | Equal High/Low | در نسخه فعلی proxy سادهٔ ساختار |
| F25 | Premium/Discount | نیمهٔ بالایی/پایینی دامنهٔ rolling |
| F26 | OTE | proxy فیبوناچی |
| F27 | Turtle Soup | sweep و برگشت؛ alias روش sweep |
| F28 | Session Levels | شکست محدودهٔ آغاز روز UTC |
| F29 | Displacement | بدنه بزرگ‌تر از 1.5 ATR |
| F30 | Liquidity Raid | alias روش sweep |
| F31 | Sweep + MSS + FVG | proxy ساختاری ICT/SMC |
| F32 | Asian Range | proxy opening range؛ نه تعریف کامل سشن آسیا |
| F33 | Killzone | فیلتر روند با محدودیت سشن |
| F34 | Session Interaction | proxy opening range |
| F35 | VWAP | quote-volume VWAP؛ محدودیت داده |
| F36 | RSI | alias قانون RSI در F10 |
| F37 | MACD | تقاطع MACD و signal |
| F38 | Moving Average | تقاطع EMA10/20 |
| F39 | Bollinger Bands | بازگشت به داخل باند |
| F40 | ATR/ADX | proxy رژیم ATR؛ ADX کامل در این نسخه نیست |
| F41 | Stochastic | عبور 20/80؛ قانون مکانیکی |
| F42 | CCI/ROC | CCI و ROC؛ قانون مکانیکی |
| F43 | Quote Volume | افزایش quote-volume و شکست؛ محدودیت داده |
| F44 | Fibonacci | proxy دامنهٔ rolling |
| F45 | Elliott Wave | proxy روند/swing causal؛ موج‌شماری کامل نیست |
| F46 | Shape Motifs | proxy سادهٔ شکل/روند؛ Matrix Profile کامل نیست |
| F47 | Behavior Motifs | proxy رفتار روند؛ نه الگوریتم motif کامل |
| F48 | Sequential Rules | proxy توالی قواعد |
| F49 | Statistical ML | proxy امتیاز ثابت؛ مدل ML آموزش‌دیده نیست |
| F50 | Regime Selection | proxy رژیم EMA/ATR |

## روش‌های تکمیلی

- NDS 1-2-3 / Flag: proxy از impulse، پولبک کم‌عمق و شکست.
- NDS Node-to-Node/Tensor: مسدود؛ تعریف کامل، عددی و قابل‌بازتولید لازم است.
- Opening Range Breakout و Donchian 20: در runner موجودند.
- Keltner Breakout: در runner موجود است.
- Hurst: در این نسخه فقط proxy سادهٔ روند/رژیم است، نه برآوردگر کامل Hurst.
- Wyckoff Spring/UTAD: proxy مبتنی بر sweep؛ فازبندی کامل Wyckoff نیست.
- RTM/QM: proxy مبتنی بر کندل مخالف و displacement؛ RTM کامل نیست.
- Al Brooks: فقط بخشی از الگوهای کندلی در بانک هستند؛ تحلیل discretionary باربه‌بار کامل نیست.

## روش‌های مسدود به علت کمبود داده یا تعریف

| روش | دلیل |
|---|---|
| Order Flow واقعی، Footprint، CVD واقعی، Absorption | نیاز به معاملات تکی، سمت aggressor و/یا DOM تاریخی |
| Volume Profile واقعی بازار | quote-volume Dukascopy حجم معامله‌شدهٔ کل بازار نیست |
| Auction Market/TPO کامل | فقط time-at-price از quoteها ممکن است؛ دادهٔ حراج/معاملات متمرکز نیست |
| News/Fundamental | نیازمند دادهٔ point-in-time، اجماع، surprise و زمان انتشار |
| NDS کامل | منطق Node-to-Node/Tensor به قرارداد الگوریتمی دقیق نیاز دارد |
| Elliott/RTM/Wyckoff/Al Brooks کامل | تا تعریف causal و بدون hindsight نداشته باشند، بک‌تست کامل قابل ادعا نیست |

## ابزارهای کشف، نه استراتژی مستقل

Matrix Profile (STAMP/STOMP/SCRIMP++)، SAX/SFA، Shapelet Discovery، DTW، Sequential Pattern Mining، HMM، HDBSCAN، K-Means، Online Change-Point Detection، Symbolic Regression، Genetic Programming، Logistic/Ridge/GAM و Hawkes Processes ابزار کشف ویژگی، توالی، رژیم یا قواعد هستند. هرکدام باید جداگانه به قرارداد سیگنال و اجرای معاملاتی تبدیل شود؛ نام الگوریتم به‌تنهایی یک استراتژی ورود/خروج نیست.

## قرارداد بک‌تست مشترک

- M1، M5 و M15 جداگانه؛ سیگنال پس از بسته‌شدن کامل کندل.
- اجرای M1: Long روی Ask و خروج روی Bid؛ Short روی Bid و خروج روی Ask.
- Stop-first در برخورد مبهم SL/TP؛ بدون کندل مصنوعی، fill-forward یا نگاه به آینده.
- SL=1.5 ATR، TP=2R؛ یک پوزیشن، حداکثر دو معامله در روز، daily stop -2R، سشن NY 02–05 و 07–10، خروج 16:00 NY.
- Development 2016–2022؛ Validation 2023–2024؛ Lockbox 2025–2026. Lockbox برای انتخاب یا تنظیم استفاده نمی‌شود.
- ترکیب فقط از روش‌هایی که فیلتر Dev/Val را می‌گذرانند ساخته می‌شود.
- این runner هنوز DSR/PBO/WFE و nested walk-forward را اجرا نمی‌کند؛ هیچ روش سودده قطعی اعلام نمی‌شود.

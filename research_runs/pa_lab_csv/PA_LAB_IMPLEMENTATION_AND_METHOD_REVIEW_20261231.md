# ممیزی فنی روش بک‌تست PA lab و تصمیم اجرای شش ستاپ — 2026-12-31

## دامنه و شواهد

کاربر مشخصات یک اسکریپت `pa_lab.py` را توصیف کرده بود (شش خانواده، grid پارامتر، هزینه، ریسک، split 70/30، walk-forward و DSR)، اما خود فایل کد در این گفتگو موجود نیست. بنابراین ممیزی خط‌به‌خط یا اجرای همان فایل ادعا نمی‌شود.

در عوض، کد اجرایی موجود در مخزن و اجرای واقعی زیر بررسی شد:
- Workflow: `plan-a-independent-hypothesis-screen.yml`
- Runner: `scripts/path_a/run_independent_hypothesis_screen.py`
- Portfolio runner: `scripts/path_a/run_price_action_portfolio_screen.py`
- Execution engine: `scripts/path_a/run_brooks_price_action_study.py`
- Tests: `tests/test_plan_a_screen.py`
- Run: [52792153488](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488)
- Artifact: `plan-a-23-family-price-action-batch-20261230`
- داده: 108 ماه LiteFinance XAUUSD_l M1 BID، 3,211,071 ردیف یکتا پس از حذف 11 تکرار مرزی یکسان.
- زمان‌بندی: سیگنال M5، ورود/خروج M1؛ DEV=2016–2022 و VAL=2023–2024؛ Lockbox 2025+ استفاده نشده است.

## تطبیق شش ستاپ با کد موجود

| ستاپ در pa_lab توصیف‌شده | نام/قاعده موجود در runner | نکته ممیزی |
|---|---|---|
| Trend pullback | `trend_pullback` و YTC proxy | EMA20/EMA50؛ EMA200 در این تعریف نیست. |
| Breakout-retest | `support_resistance_break_retest` | شکست 20-bar و retest محدود به پنجره 5 کندلی؛ یک proxy مشخص، نه همه نسخه‌های retest. |
| Failed breakout | `liquidity_sweep_reversal` و `nial_fuller_fakey` | excursion از 20-bar extreme و close بازگشتی؛ چند تعریف هم‌پوشان باید جداگانه در تعداد آزمون‌ها شمرده شوند. |
| Inside bar | `inside_bar_breakout` | mother bar و inside bar با trigger بعد از close؛ از نظر زمانی causal. |
| Pin bar | `nial_fuller_pin_bar` | نسبت wick/body و موقعیت close؛ بدون فیلتر سطح/رژیم در تعریف پایه. |
| Engulfing | `engulfing_reversal` | engulf کامل بدنه کندل قبلی؛ تعریف OHLC مکانیکی. |

## نقد فنی کد و اجرای موجود

### موارد درست/قابل قبول
1. داده ماهانه بررسی می‌شود؛ timestamp از epoch به UTC تبدیل می‌شود؛ OHLC غیرمتناهی/نامعتبر و duplicate/conflict بررسی می‌شوند.
2. تایم‌فریم‌های بالاتر فقط از کندل‌های مشاهده‌شده ساخته می‌شوند؛ کندل ناقص حذف می‌شود و forward-fill یا کندل مصنوعی ساخته نمی‌شود.
3. سیگنال پس از بسته‌شدن کندل M5 شناخته می‌شود و ورود در اولین open مشاهده‌شده M1 در یا پس از زمان بسته‌شدن سیگنال انجام می‌شود.
4. پیوت‌های ساختاری با تأخیر تأیید می‌شوند؛ حدضرر از آخرین swing تأییدشده گرفته می‌شود؛ فاصله خارج از 0.5–2 ATR رد می‌شود.
5. برخورد هم‌زمان SL/TP در یک M1 bar با قاعده محافظه‌کارانه SL-first حل می‌شود؛ یک معامله هم‌زمان برای هر candidate، سقف دو معامله روزانه و توقف پس از -2R لحاظ شده است.
6. تست‌های واحد برای causal prefix invariance، resample بدون fill، session/DST، سیگنال‌های جهت‌دار و کنترل‌های اجرای معامله وجود دارد.

### محدودیت‌ها/نقص‌های مؤثر بر اعتبار
1. `pa_lab.py` اصلی ارائه نشده است؛ این بررسی، کد توصیف‌شده را اجرا نکرده، بلکه runner واقعی پروژه را ممیزی کرده است.
2. runner شش‌/23-family از BID-only استفاده می‌کند. برای معامله short، خروج خرید و برای long، مسیر Ask دقیق در دسترس نیست؛ spread/commission/slippage/latency در آن اجرا صفر/غایب بوده است. بنابراین net broker result نیست.
3. حذف خبرهای NFP/CPI/FOMC ±15 دقیقه در اجرای batch اعمال نشده است.
4. اجرای 23-family یک غربال اولیه است؛ multiple-testing correction، DSR، PBO، WFE و nested walk-forward در همان run وجود نداشت. بررسی‌های آماری بعدی پروژه جداگانه‌اند و نباید با این اجرا یکی فرض شوند.
5. هر family/target در پرتفوی مستقل شبیه‌سازی شده است؛ تعداد کل معاملات جمع‌شده بین خانواده‌ها، تعداد معاملات یکتای یک حساب با اجرای هم‌زمان چند setup نیست. ترکیب شش setup در یک حساب مشترک هنوز نیازمند تست portfolio-level با محدودیت یک پوزیشن کل است.
6. spread field تاریخی وجود دارد اما مقادیر غیرعادی بسیار بزرگ دارد و exact `SYMBOL_POINT` تاریخی و رابطه spread field با قیمت واقعی ورود/خروج هنوز حل نشده است. تبدیل یا پاک‌سازی خودسرانه مجاز نیست.
7. گزارش 23-family نتایج اولیه را با سه TP و چند خانواده تولید کرده؛ این انتخاب‌های متعدد باید در universe کلی آزمون‌ها شمرده شوند، نه اینکه فقط بهترین target گزارش شود.

## چرا split 70/30 و gates عمومی نباید جایگزین قرارداد پروژه شوند

- قرارداد موجود chronological است: DEV 2016–2022، VAL 2023–2024، Lockbox 2025-01..2026-11. تغییر به 70/30، قرارداد داده/مقایسه با آزمایش‌های قبلی را می‌شکند و می‌تواند lockbox را آلوده کند.
- حداقل 100 معامله در هر دوره برای انتخاب نهایی کافی نیست؛ قرارداد فعلی OOS trades ≥300 دارد.
- PF>1.3، DD<20% و Sharpe>1 به‌تنهایی multiplicity، عدم‌قطعیت، وابستگی معاملات و انتخاب پارامتر را کنترل نمی‌کنند.
- gates فعلی پروژه حفظ می‌شوند: Expectancy >0.05R و CI>0؛ PF×1.5>1.1؛ DSR≥0.95؛ PBO≤0.25؛ WFE≥0.5؛ حداقل 300 معامله OOS.
- 2-year train / 6-month test فقط یک گزینه برای nested walk-forward است، نه یک قاعده جهان‌شمول؛ tuning فقط در train و بدون retune در test.
- CPCV مکمل chronological walk-forward است و جای lockbox را نمی‌گیرد؛ purging/embargo باید با افق نگهداری و هم‌پوشانی eventها سازگار باشد.

## تصمیم اجرا

- شش ستاپ در runner موجود از قبل اجرا شده‌اند؛ تکرار همان سیگنال‌ها/قواعد روی همان 108 ماه، بدون تغییر پیش‌ثبت‌شده، آزمایش جدید محسوب نمی‌شود.
- نتایج موجود در ممیزی شش‌ستاپ ثبت شده‌اند. YTC تنها موردی است که در DEV اثر مثبت بزرگ‌تری نشان داده، اما در VAL به نزدیک صفر افت کرده و در بررسی جهانی نیز از gates DSR/PBO و هزینه عبور نکرده است.
- S/R retest، liquidity sweep، pin bar، inside-bar و engulfing با نتایج موجود اولویت پایینی دارند؛ ابتدا فقط نقص تعریف/پیاده‌سازی مشخص باید ثابت شود تا مجوز یک variant جدید و مستقل ایجاد شود.
- variant احتمالی EMA50/EMA200 regime + EMA20 retest از YTC فعلی متمایز است چون runner فعلی EMA20/EMA50 دارد و EMA200 ندارد؛ اما باید ابتدا هویت/هم‌پوشانی با تمام آزمون‌های قبلی ثبت شود و تنها در DEV، با هزینه و multiple-testing صحیح، بررسی شود.
- تا وقتی spread/Ask واقعی و outlier policy معتبر نشده، هر اجرای جدید فقط screening proxy است و نه سودآوری خالص LiteFinance.

## جمع‌بندی

روش قبلی پروژه از نظر causal timing، swing stop و کنترل‌های پایهٔ معامله چند کنترل درست دارد؛ اما اجرای 23 خانواده هنوز یک screening BID-only و zero-spread است. شش setup در آن قبلاً پوشش داده شده‌اند و داده CSV جدید فقط یک export قابل‌تحویل از همان منبع DEV+VAL است، نه داده جدید. تصمیم فعلی: **هیچ‌یک از شش ستاپ تأیید سودآوری نمی‌گیرد؛ YTC فقط نامزد بررسی مستقل و از پیش‌ثبت‌شده است، نه سیگنال خرید/فروش یا EA.**

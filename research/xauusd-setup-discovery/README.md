# بانک جامع روش‌های پژوهش و بک‌تست XAUUSD_l

**شاخه:** `research/litefinance-comprehensive-method-bank-20261226`  
**منبع الزامی داده برای آزمایش‌های اصلی:** LiteFinance MT5، نماد دقیق `XAUUSD_l`  
**وضعیت این نسخه:** کاتالوگ روش‌ها ذخیره می‌شود؛ بک‌تست LiteFinance هنوز شروع نشده، چون باینری‌های داده در شاخه GitHub فعلی موجود نیستند و این نشست به فضای محلی Freebuff دسترسی مستقیم ندارد.

## دامنه بانک
این نسخه 105 روش/فرضیه را در 7 خانواده ثبت می‌کند. هر ردیف در `METHODS_MASTER.csv` دارای تعریف عملیاتی، ورودی لازم، تایم‌فریم‌های کاندید، وضعیت آزمون، خلاصه نتیجه و اقدام بعدی است. نسخه JSON نیز در همان پوشه موجود است.

## تفکیک نتیجه‌ها
- `NOT_RUN_LITEFINANCE_DATA_PENDING`: هنوز روی داده LiteFinance اجرا نشده؛ نتیجه سود/زیان ندارد.
- `PRIOR_DUKASCOPY_BASELINE_ONLY`: فقط نتیجه تاریخی منبع Dukascopy؛ به LiteFinance تعمیم داده نمی‌شود.
- `UNIT_TEST_PASS`: فقط صحت نرم‌افزار/قاعده را نشان می‌دهد، نه سودآوری.
- پس از اجرای واقعی، وضعیت باید به `BACKTESTED_IS`, `VALIDATED_OOS`, `REJECTED` یا `INCONCLUSIVE` تغییر کند و شناسه اجرای قابل‌بازیابی درج شود.

## نتیجه واقعی موجود در سابقه
تنها نتیجه عددی مشخص بازیابی‌شده در سابقه، EMA baseline روی Dukascopy در بازه 2025-12 تا 2026-11 است: 110 معامله، expectancy برابر -0.2091R، PF برابر 0.716، خالص -23R و Max DD برابر -38R؛ سناریوهای لغزش نیز منفی بودند. این baseline رد شده و **نتیجه LiteFinance نیست**. جزئیات باید از گزارش تاریخی همان اجرا بازخوانی شود. چهار تست واحد موفق در کاتالوگ قبلی نیز صرفاً تست نرم‌افزار بوده‌اند.

## منبع LiteFinance و وضعیت فعلی
شاخه داده `data/litefinance-mt5-separate-20261226` دارای README و دستور انتقال Freebuff است، اما در زمان بررسی فقط این دو فایل مستنداتی در `data/litefinance_mt5/` دیده شد و پوشه‌های `raw/M1...` یا فایل‌های باینری در GitHub موجود نبودند. سند انتقال مسیر شناخته‌شده Freebuff را ثبت می‌کند:
`C:\Users\kbpl7\AppData\Local\MT5HistoryAudit\FULL_BACKTEST_20261225T114909Z\monthly_data`
این مسیر فقط روی میزبان Freebuff باید بررسی شود؛ از این محیط قابل خواندن نیست. گزارش قبلی M1-only از 188 فایل و 5,517,635 ردیف خبر داده بود، با یک ماه بسیار ناقص 2012-03 و 33 شکاف توضیح‌داده‌نشده بیش از یک ساعت؛ این گزارش اثبات کامل بودن همه تایم‌فریم‌ها نیست.

## قواعد داده
1. LiteFinance `XAUUSD_l` منبع اصلی تمام بک‌تست‌های هدف است؛ Dukascopy فقط منبع مقایسه مستقل.
2. داده خام تغییرناپذیر و هر TF جداگانه ممیزی می‌شود.
3. هیچ کندل مصنوعی، forward-fill یا پرکردن gap مجاز نیست.
4. Broker-native و derived timeframe جدا علامت می‌خورند.
5. Bid/Ask و spread فقط یک‌بار در شبیه‌ساز لحاظ می‌شوند؛ قیمت اجرای خرید/فروش مطابق سمت قابل معامله.
6. زمان منبع، timezone، DST، session، digits، tick size/value، contract size، commission، swap و execution mode ثبت می‌شوند.
7. هر فایل SHA-256، byte size، row count، range و schema دارد؛ manifest پس از read-back مستقل تأیید می‌شود.

## استاندارد اجرای روش
- ابتدا قرارداد setup قفل می‌شود: regime, signal, entry, stop, target, exit, expiry, position sizing, session, event filters.
- ورود زودتر از زمان قابل مشاهده سیگنال ممنوع؛ اجرای پیش‌فرض در اولین قیمت قابل معامله بعد از سیگنال.
- SL/TP درون کندل با داده M1 و در صورت ابهام SL-first؛ اگر فقط TF بالاتر باشد ابهام گزارش می‌شود.
- Development 2016–2022، Validation 2023–2024، Lockbox 2025-01 تا 2026-11؛ Lockbox تا زمان تثبیت مدل دست‌نخورده.
- ریسک و هزینه‌ها طبق مشخصات تأییدشده پروژه؛ حساسیت هزینه ×1، ×1.5، ×2.
- گزارش: trades, win rate, expectancy R, PF, net R, max DD, Sharpe/Sortino, exposure, MFE/MAE, duration, monthly/regime breakdown, confidence intervals.
- Multiple testing: تعداد تمام آزمایش‌ها ثبت؛ DSR, PBO/CSCV, purged/embargoed walk-forward, ablation, negative controls.
- هیچ رتبه‌بندی «سودده» بدون OOS، robustness و آزمون هزینه مجاز نیست.

## ترتیب اجرا
1. Freebuff source inventory برای همه TFها، بدون دانلود مجدد.
2. Hash/manifest و QC مستقل LiteFinance؛ مشکلات 2012-03 و gapها جداگانه حل/طبقه‌بندی.
3. Data gate؛ TF سالم به صورت مستقل قابل استفاده، TF ناسالم قرنطینه.
4. simulator unit + integration tests با داده کنترل‌شده.
5. 36 قانون مکانیکی قبلی و سپس کل کاتالوگ؛ ابتدا M1/M5/M15 و بعد TFهای بالاتر به عنوان context/تأیید.
6. هر روش مستقل؛ سپس ترکیب‌های دارای ارزش افزوده.
7. کشف مستقل Shape-first/Path-aware روی داده خام، بدون نشت از نتایج مسیر روش‌های شناخته‌شده.
8. OOS و رتبه‌بندی نهایی.

## اسناد
- `METHODS_MASTER.csv`: جدول اصلی با نتیجه کنار هر روش.
- `METHODS_MASTER.json`: نسخه ماشینی.
- `RESULTS_LEDGER.md`: نتایج واقعی، نتیجه‌های قبلی و وضعیت داده.

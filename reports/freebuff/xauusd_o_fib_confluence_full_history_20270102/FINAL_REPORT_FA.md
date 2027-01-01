# گزارش نهایی مأموریت EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102

تاریخ: 2027-01-02
شاخه: `research/elliott-fib-confluence-setups-v3-20270101`
نماد هدف (اصلاح‌شده): **`XAUUSD_o`** در ترمینال موجود **LiteFinance MT5** (حساب Demo)
وضعیت: **بک‌تست کامل تاریخچه اجرا شد — هیچ ستاپی شرایط اعتبارسنجی را پاس نکرد؛ نتیجه EXPLORATORY و غیرسودآور در DEV/VAL.**

## 0. اصلاح نماد و حفظ سوابق
- اشتباه قبلی `XAUUSD0` / `xauusc-0` بود. نماد صحیح `XAUUSD_o` است و در Market Watch و مشخصات Symbol ترمینال LiteFinance تأیید شد.
- پوشه ممیزی قبلی (`reports/freebuff/easytrader_fib_confluence_full_history_20270102/`) دست‌نخورده باقی ماند. این گزارش و خروجی‌های جدید در پوشه مستقل `reports/freebuff/xauusd_o_fib_confluence_full_history_20270102/` ثبت شده‌اند.
- فایل `docs/ASSISTANT_GLOBAL_WORK_PROTOCOL_FA.md` در مخزن وجود ندارد (قبلاً هم ثبت شده بود).
- فقط DEMO استفاده شد؛ هیچ سفارشی (نه REAL نه DEMO) ارسال نشد. EA تستر هیچ تابع معاملاتی ندارد.

## 1. ممیزی داده XAUUSD_o (مرحله ۱)
- ترمینال: `C:\Program Files\LiteFinance MT5 Terminal\terminal64.exe`، حساب `LiteFinance-MT5-Demo`، `trade_mode=0` (Demo).
- مشخصات نماد: `XAUUSD_o`، Gold vs US Dollar، digits=2، point=0.01، contract=100، volume_min=0.01، spread جاری 22 point.
- استخراج: `copy_rates_range(TIMEFRAME_M1, 2000-01-01..2027-01-05)` فقط‌خواندنی.
- تعداد رکورد M1: **7,153,945** (بدون تکرار، بدون OHLC نامعتبر).
- بازه: **2004-06-11 07:18:00 تا 2026-12-31 21:59:00** (زمان سرور MT5؛ اختلاف UTC دقیق تأیید نشد).
- روزهای معاملاتی: 5,797. نوع قیمت: Bid OHLC + ستون spread (point) در هر کندل؛ داده Last/Tick استخراج نشد.
- Spread: میانه 18 point (0.18$)، میانگین 21.1 point (0.21$)، صدک 95 = 61 point (0.61$). کمیسیون/سوآپ در تاریخچه موجود نبود → فقط spread لحاظ شد (proxy، هزینه کامل نیست).
- شکاف‌ها: 214,467 شکاف >1 دقیقه، 5,938 شکاف >60 دقیقه، 1,207 شکاف >24 ساعت؛ بزرگ‌ترین شکاف 6,560 دقیقه. شکاف‌های آخر هفته/تعطیلات طبیعی هستند.
- فایل خام محلی: `litefinance_transfer_staging/XAUUSD_O_M1_2004-06_2026-12.parquet` (133,539,028 بایت) با SHA-256 `de227d89c1b50e0b9f8fffcab97fa855d03efba200b28316db3fb92a347c2ac7` (داده خام تغییر نکرد؛ در Git ثبت نشد).
- پوشش تایم‌فریم‌ها (کندل): M5=1,434,084 / M15=474,444 / M30=236,017 / H1=117,723 / H4=31,321 / D1=5,239 / W1=1,056.

## 2. روش فیبوناچی و ستاپ (مراحل ۲ و ۳)
- پیوت‌ها: تأییدشده با پنجره `k` کندل چپ و راست (k=3 و 5)، بدون lookahead؛ ورود در Open کندل بعد از تأیید پیوت C.
- سه لنگر مستقل سطوح:
  - `RETR_W1` (خانواده Retracement): فیبوی اصلاحی موج p0→p1 با نسبت‌های 0.382/0.5/0.618/0.786
  - `EXT_A` (خانواده Extension): گسترش موج A از B با نسبت‌های 0.618/1.0/1.272/1.618/2.0
  - `RETR_AB` (خانواده Retracement): اصلاح موج A→B با نسبت‌های 0.236/0.382/0.5/0.618/0.786
- خوشه «قوی» (MULTI_STRONG): حداقل 3 سطح، هر سه لنگر مستقل (≥3 لنگر) و ≥2 خانواده. سطوح متعدد یک لنگر شاهد مستقل شمرده نشد.
- خوشه‌های ضعیف (≥3 سطح، 2 لنگر، 2 خانواده) فقط برای مقایسه Diagnostic ثبت شدند و ستاپ معتبر نیستند.
- تلورانس‌های 0.10/0.15/0.20 ATR جداگانه آزمون شد؛ انتخاب تلورانس فقط با DEV انجام شد → **0.20 ATR** (کمترین Expectancy منفی در DEV).
- الگوها: W2، W4، ABC-C (C/A≥1.0)، هر دو جهت UP (خرید) و DOWN (فروش).
- SL ساختاری: پشت نقطه ابطال p0 با بافر **0.5 ATR(C)** (در محدوده مجاز 0.5–2.0 ATR)؛ اگر SL نامعتبر بود ستاپ رد شد.
- TP: هر یک از 1R، 2R، 3R جداگانه؛ در برخورد هم‌زمان SL اول؛ خروج از کندل بعد از ورود (intrabar high/low).
- قواعد پرتفوی در ستون‌های `*_exec`: ریسک 0.5%، یک پوزیشن هم‌زمان، حداکثر 2 معامله در روز، توقف روزانه در 2R-.
- تقسیم زمانی: **DEV** 2004-06-11..2015-12-31، **VAL** 2016-01-01..2020-12-31، **HOLDOUT** 2021-01-01..2026-12-31؛ FULL کل بازه.

## 3. شمارش و ردشده‌ها
- سیگنال یکتا (همه تلورانس‌ها، dedupe بین k): 29,759 رویداد؛ ردیف‌های معامله: 89,268 (هر رویداد × 3 TP). در تلورانس منتخب 0.20: 16,405 رویداد قوی (+1,728 ضعیف).
- ردشده‌ها (593,759 ردیف): no_cluster=473,296 / C_not_in_zone=112,750 / invalid_atr=7,706 / invalid_structural_sl=5 / no_next_bar=2.
- جدول‌ها: `confluence_events.csv.gz`، `overlap_clusters.csv.gz`، `trades_raw.csv.gz`، `rejected_signals.csv.gz`، `fib_frequency_retracement(.csv.gz)`، `fib_frequency_extension(.csv.gz)` و خلاصه‌های آن‌ها.

## 4. نتیجه بک‌تست کل تاریخچه (MULTI_STRONG، تلورانس 0.20 ATR)

| Split | TP | n | WinRate | NetR | Expectancy(R) | PF | MaxDD(R) | CI95 پایین | CI95 بالا | MAE میانگین | MFE میانگین |
|---|---|---|---|---|---|---|---|---|---|---|---|
| FULL | 1R | 16,405 | 0.4778 | -712.31 | -0.0434 | 0.915 | 1,060.6 | -0.0585 | -0.0283 | 0.85 | 0.81 |
| FULL | 2R | 16,405 | 0.3437 | -472.40 | -0.0288 | 0.955 | 1,018.2 | -0.0494 | -0.0082 | 0.98 | 1.15 |
| FULL | 3R | 16,405 | 0.2917 | -261.47 | -0.0159 | 0.977 | 1,019.2 | -0.0403 | +0.0084 | 1.04 | 1.36 |
| DEV | 1R | 7,162 | 0.4598 | -571.28 | -0.0798 | 0.849 | 699.4 | -0.1025 | -0.0570 | 0.88 | 0.80 |
| DEV | 2R | 7,162 | 0.3322 | -477.83 | -0.0667 | 0.897 | 684.1 | -0.0975 | -0.0360 | 1.01 | 1.12 |
| DEV | 3R | 7,162 | 0.2836 | -352.48 | -0.0492 | 0.929 | 651.5 | -0.0857 | -0.0128 | 1.06 | 1.33 |
| VAL | 1R | 4,325 | 0.4599 | -339.86 | -0.0786 | 0.852 | 379.8 | -0.1079 | -0.0492 | 0.87 | 0.80 |
| VAL | 2R | 4,325 | 0.3267 | -332.09 | -0.0768 | 0.883 | 398.8 | -0.1163 | -0.0373 | 1.00 | 1.12 |
| VAL | 3R | 4,325 | 0.2779 | -308.08 | -0.0712 | 0.898 | 433.7 | -0.1175 | -0.0249 | 1.05 | 1.31 |
| HOLDOUT | 1R | 4,918 | 0.5197 | +198.83 | +0.0404 | 1.086 | 53.5 | +0.0128 | +0.0680 | 0.78 | 0.84 |
| HOLDOUT | 2R | 4,918 | 0.3756 | +337.52 | +0.0686 | 1.113 | 58.4 | +0.0300 | +0.1072 | 0.93 | 1.21 |
| HOLDOUT | 3R | 4,918 | 0.3158 | +399.09 | +0.0811 | 1.122 | 63.8 | +0.0350 | +0.1273 | 0.99 | 1.45 |

- خرید/فروش، توزیع ماهانه و منحنی سرمایه: `trade_summary.csv` (ستون‌های n_buys/n_sells)، `monthly_summary.csv`، `monthly_distribution_summary.csv`، `equity_curve_selected.csv`، `equity_curves_selected.png`، `pnl_distribution_selected.png`.
- **نکته مهم:** HOLDOUT مثبت است اما DEV و VAL منفی‌اند؛ این مثبت‌بودن در دوره صعودی 2021–2026 بدون تأیید VAL، شواهد کافی برای سودآوری نیست.

## 5. تفکیک TP و بهترین/بدترین ستاپ‌ها (تلورانس 0.20، FULL)
جدول کامل رتبه‌بندی با نمونه هر گروه: `best_worst_full.csv` (`rank_group`).

| گروه | TF/الگو/جهت | TP | n | n_exec | WinRate | Expectancy(R) | PF | NetR | CI95 پایین | MAE/MFE |
|---|---|---|---|---|---|---|---|---|---|---|
| بهترین FULL | H1 W2 UP | 1R | 79 | 68 | 0.544 | +0.082 | 1.180 | +6.48 | -0.138 | 0.80/0.75 |
| بهترین FULL | M15 W4 DOWN | 2R | 40 | 35 | 0.450 | +0.296 | 1.617 | +11.84 | -0.134 | 0.80/1.13 |
| بهترین FULL | M15 W4 UP | 3R | 38 | 36 | 0.447 | +0.464 | 1.873 | +17.62 | -0.087 | 0.81/1.40 |
| بهترین FULL با نمونه بزرگ‌تر | H1 ABC-C UP | 3R | 195 | 145 | 0.374 | +0.303 | 1.487 | +58.99 | +0.056 | 0.95/1.48 |
| بدترین FULL | H4 ABC-C UP | 1R | 25 | 23 | 0.440 | -0.120 | 0.786 | -3.00 | -0.517 | 0.79/0.74 |
| بدترین FULL | H1 ABC-C DOWN | 2R | 210 | 166 | 0.281 | -0.187 | 0.735 | -39.28 | -0.363 | 1.08/1.12 |
| بدترین FULL | H1 W2 DOWN | 3R | 89 | 73 | 0.225 | -0.272 | 0.642 | -24.21 | -0.560 | 1.11/1.30 |

نمونه VAL (برای سنجش پایداری): بهترین H1 ABC-C UP TP3 با n=63، Expectancy +0.422، PF=1.700 اما CI95 پایین **-0.030** (شامل صفر)؛ بدترین H1 ABC-C DOWN TP2 با n=70، Expectancy -0.372، PF=0.518. → هیچ ترکیبی در VAL معنادار مثبت نیست.

## 6. مقایسه ترکیب چند خانواده (MULTI_STRONG) با ضعیف (MULTI_WEAK)
تلورانس 0.20، pooled همه TF/جهت‌ها/TPها:

| کلاس | Split | n | Expectancy(R) | WinRate | NetR |
|---|---|---|---|---|---|
| MULTI_STRONG (3 لنگر، 2 خانواده) | DEV | 21,486 | -0.0652 | 0.3585 | -1401.6 |
| MULTI_STRONG | VAL | 12,975 | -0.0755 | 0.3548 | -980.0 |
| MULTI_STRONG | HOLDOUT | 14,754 | +0.0634 | 0.4037 | +935.4 |
| MULTI_WEAK (2 لنگر، 2 خانواده) | DEV | 2,169 | -0.1180 | 0.3610 | -255.9 |
| MULTI_WEAK | VAL | 1,320 | -0.1485 | 0.3288 | -196.0 |
| MULTI_WEAK | HOLDOUT | 1,695 | +0.0405 | 0.4006 | +68.7 |

- SINGLE_FAMILY هیچ سیگنال معتبری در تلورانس 0.20 تولید نکرد.
- جمع‌بندی: MULTI_STRONG در DEV/VAL بهتر از MULTI_WEAK است، اما هر دو در DEV و VAL منفی‌اند؛ پس «ترکیب چند خانواده» در این داده مزیت تأییدشده ایجاد نکرد. جدول کامل: `multi_family_comparison.csv`، `tolerance_sensitivity.csv`.

## 7. آیا سودآور است / شواهد کافی برای EA هست؟
**خیر.** گیت اعتبارسنجی روی VAL:
- n = 12,975 ≥ 300 ✅
- Expectancy = **-0.0755R** (نیاز > +0.05R) ❌
- کران پایین CI95 = **-0.098R** (نیاز > 0) ❌
- Profit Factor = **0.880** (نیاز > 1) ❌
- ALL_GATES_PASSED = **false**.
نتیجه: ستاپ قوی چندخانواده‌ای در DEV و VAL زیان‌ده است. عملکرد مثبت HOLDOUT تنها یک مشاهده است و بدون تأیید VAL کافی نیست. هیچ ادعای سودآوری نمی‌شود؛ شواهد برای ساخت EA معاملاتی کافی نیست.

## 8. کامپایل و تست (مرحله ۵)
- سورس اندیکاتور: `research-hub/elliott_fib/xauusd_o_full_history_20270102/ElliottFib_XAUUSD_o_Confluence_v1.mq5`
  - کامپایل با MetaEditor: **0 errors, 0 warnings** (`compile_indicator.log`)، خروجی `...ex5` (36,206 بایت).
  - فقط تایم‌فریم جاری را رسم می‌کند؛ اشیای خود با پیشوند `EFC_<SYMBOL>_` در تغییر TF/Deinit پاک می‌شوند و اشیای دستی/سایر اندیکاتورها دست‌نخورده می‌مانند. زون‌های قوی، نسبت‌ها، Entry، SL، TP1=1R، TP2=2R، TP3=3R با تابع `DrawFibTradePlan` و پیام «No valid setup» پیاده شده‌اند.
- EA تستر بدون سفارش: `ElliottFib_XAUUSD_o_ConfluenceEA_v1.mq5` — کامپایل **0 errors, 0 warnings** (`compile_ea.log`)؛ هیچ فراخوانی سفارش ندارد (فقط iCustom اندیکاتور).
- Strategy Tester روی **کل تاریخچه XAUUSD_o**، تایم‌فریم D1، 2004.06.11–2026.12.31:
  - 26,974,663 tick، 5,695 کندل، «test passed with result successfully finished»، موجودی نهایی 10,000.00 USD، **0 معامله / 0 سفارش**.
  - شواهد: `tester_log_full_history.txt`، `tester_agent_log_full_history.txt`، `terminal_log_excerpt_full_history.txt`، `st_config.ini`.
  - تولید فایل HTML گزارش توسط این build انجام نشد؛ لاگ‌های تستر ثبت شده‌اند.
- محدودیت صادقانه: تستر فقط روی D1 کل تاریخچه اجرا شد (برای کنترل زمان اجرا)؛ تستر روی M5..H4 تکرار نشد. نمایش گرافیکی روی چارت XAUUSD_o به‌صورت چشمی/اسکرین‌شات بررسی نشد (فقط کامپایل و اجرای موفق تستر).

## 9. محدودیت‌ها
- هزینه: فقط spread واقعی هر کندل؛ کمیسیون/سوآپ موجود نبود.
- زمان سرور MT5؛ اختلاف UTC دقیق تأیید نشد.
- خوشه «قوی» تعریف سخت‌گیرانه 3 لنگر دارد؛ خوشه‌های 2 لنگر به‌عنوان Diagnostic جدا گزارش شدند.
- آزمون‌های DSR/PBO/WFE/bootstrap چندگانه اجرا نشد؛ فقط CI95 نرمال و t-aggregate.
- داده تیک/Last استخراج نشد.

## 10. فایل‌ها و مسیرها
پوشه: `reports/freebuff/xauusd_o_fib_confluence_full_history_20270102/`
- `data_audit.json`، `bars_per_year.csv`، `tf_coverage.csv`
- `trades_raw.csv.gz`، `trade_summary.csv`، `pooled_results.csv`، `results_by_tf_selected.csv`
- `confluence_events.csv.gz`، `overlap_clusters.csv.gz`، `rejected_signals.csv.gz`، `rejected_reason_summary.csv`
- `fib_frequency_retracement.csv.gz` / `..._summary.csv`، `fib_frequency_extension.csv.gz` / `..._summary.csv`
- `tolerance_sensitivity.csv`، `multi_family_comparison.csv`، `selected_tolerance.json`
- `best_worst_full.csv`، `monthly_summary.csv`، `monthly_distribution_summary.csv`
- `equity_curve_selected.csv`، `equity_curves_selected.png`، `pnl_distribution_selected.csv`، `pnl_distribution_selected.png`
- `key_findings.json`، `run_manifest.json`، `SHA256SUMS.txt`
- کد: `research-hub/elliott_fib/xauusd_o_full_history_20270102/` شامل `extract_audit.py`، `backtest_v5.py`، `summarize_results.py`، دو سورس MQL5.
- SHA-256 همه فایل‌ها در `SHA256SUMS.txt`؛ پس از commit از GitHub بازخوانی و تطبیق داده می‌شود.

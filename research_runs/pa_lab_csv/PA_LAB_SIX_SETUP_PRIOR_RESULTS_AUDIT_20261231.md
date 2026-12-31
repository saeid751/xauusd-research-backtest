# ممیزی اولیه شش ستاپ PA برای XAUUSD_l — 2026-12-31

## وضعیت این مرحله

- نوع سند: ممیزی نتایج موجود و کنترل تکرار آزمایش؛ این سند گزارش بک‌تست تازه نیست.
- نماد: LiteFinance XAUUSD_l.
- داده قابل تحویل به PA lab: فایل فشرده M1 در Artifact اجرای GitHub Actions شماره `52969686882`، نام Artifact برابر `xauusd-l-m1-pa-lab-dev-val-2016-2024`.
- شاخه: `research/xauusd-pa-lab-csv-20261231`.
- فایل: `XAUUSD_L_M1_2016-2024_DEV_VAL.csv.gz`.
- 108 ماه، 3,211,071 ردیف، UTC، 2016-01 تا 2024-12؛ 11 تکرار مرزی یکسان حذف شده است.
- SHA-256 فایل CSV فشرده: `734626eb454dda71fe18263730142dc95fbddff8fc40e8fe655e0302a2547e59`.
- SHA-256 آرشیو منبع: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Lockbox سال 2025 به بعد در این خروجی و در انتخاب پارامترها استفاده نشده است.
- فایل داده شامل Bid OHLC و spread points تاریخی است؛ Ask OHLC، تیک‌های Bid/Ask، کمیسیون، لغزش و latency ندارد.

## ممیزی شش خانواده

تمام اعداد زیر از اجرای قبلی `PA-PA-BATCH-EXP0002` هستند؛ اجرای آن 17 خانواده و سه هدف را پوشش داده است. این‌ها نتایج غربال اولیه‌اند، نه نتایج خالص بروکر.

| ستاپ | DEV | VAL | ارزیابی فعلی |
|---|---|---|---|
| Trend pullback / YTC | 1R: n=3284، +0.0445R، PF 1.093؛ 2R: +0.0932R، PF 1.147؛ 3R: +0.1363R، PF 1.190 | 1R: n=945، -0.0032R، PF 0.994؛ 2R: n=927، +0.0162R، PF 1.024؛ 3R: n=916، +0.0349R، PF 1.047 | بهترین نامزد نسبی این شش مورد در DEV، اما افت شدید اثر در VAL؛ تأیید نشده |
| Breakout-retest / S-R | 1R: n=1007، -0.0328R، PF 0.937؛ 2R: -0.0410R، PF 0.940؛ 3R: -0.0708R، PF 0.907 | 1R: n=363، -0.0523R، PF 0.901؛ 2R: -0.0657R، PF 0.905؛ 3R: -0.0867R، PF 0.888 | منفی در هر دو بخش؛ تکرار عین همان آزمایش توجیه ندارد |
| Failed breakout / liquidity sweep | 1R: n=1403، -0.0349R، PF 0.933؛ 2R: -0.0372R، PF 0.945؛ 3R: -0.0065R، PF 0.991 | 1R: n=416، -0.0192R، PF 0.962؛ 2R: -0.0435R، PF 0.936؛ 3R: -0.0365R، PF 0.952 | ضعیف؛ Fakey نیز در VAL منفی بوده است |
| Inside-bar breakout | 1R: n=2369، -0.0612R، PF 0.885؛ 2R: -0.0310R، PF 0.954؛ 3R: -0.0150R، PF 0.980 | 1R: n=667، -0.0255R، PF 0.950؛ 2R: +0.0291R، PF 1.044؛ 3R: +0.0359R، PF 1.048 | DEV منفی؛ بهبود VAL کوچک و بدون پشتوانه چندآزمونی |
| Pin bar | 1R: n=1621، -0.0524R، PF 0.900؛ 2R: -0.0964R، PF 0.862؛ 3R: -0.0636R، PF 0.917 | 1R: n=458، +0.0044R، PF 1.009؛ 2R: +0.0197R، PF 1.030؛ 3R: +0.0067R، PF 1.009 | در DEV منفی و در VAL تقریباً خنثی |
| Engulfing | 1R: n=3563، +0.0014R، PF 1.003؛ 2R: +0.0365R، PF 1.056؛ 3R: +0.0242R، PF 1.033 | 1R: n=1023، -0.0577R، PF 0.891؛ 2R: -0.0833R، PF 0.880؛ 3R: -0.0975R، PF 0.874 | معکوس‌شدن عملکرد در VAL؛ رد در غربال فعلی |

## نتیجه آماری و محدودیت‌های آزمون قبلی

1. اجرای 17 خانواده، 123,990 معامله را در پرتفوی‌های جداگانهٔ خانواده/هدف/تقسیم گزارش کرده است؛ QA معاملاتی آن اجرا صفر تخلف ثبت کرده است.
2. آن اجرا BID-only و zero-spread بوده است؛ spread، commission، slippage، swap، latency و حذف خبرهای NFP/CPI/FOMC در آن اعمال نشده بود.
3. اجرای مذکور multiple-testing correction، nested walk-forward، DSR/PBO/WFE یا lockbox نداشت؛ بنابراین اعداد جدول صرفاً غربال توصیفی‌اند.
4. بررسی جهانی 117 فرضیه، صفر Holm survivor گزارش کرده است. دو نسخه YTC در Romano–Wolf باقی ماندند، اما در Validation پس از استرس هزینه 0.05R منفی شدند؛ PBO برابر 0.3294 و بالاتر از سقف 0.25 بود.
5. آزمایش تکمیلی PA-OP-EXP0001 در جهان جداگانه 354 فرضیه را بررسی کرد: صفر Holm survivor، هیچ‌یک از 33 فرضیه جدید Romano–Wolf survivor نشد، بهترین DSR برابر 0.9311 و کمتر از 0.95، و PBO برابر 0.2698 بود. این اعداد را با ممیزی 117 فرضیه‌ای ادغام یا اشتباه نکنید.

## نقد فنی و اصلاح مسیر

- شش خانوادهٔ موردنظر از قبل در مجموعه 17/23 خانواده غربال شده‌اند؛ اجرای دوباره همان قواعد و همان داده بدون تغییر مشخص، آزمون تکراری و افزایش بی‌ضابطه تعداد فرضیه‌هاست.
- قواعد فعلی، proxyهای OHLC هستند و بازسازی کامل روش‌های discretionary محسوب نمی‌شوند.
- برای هر آزمون جدید باید قواعد ورود/خروج، تایم‌فریم سیگنال، تأخیر ورود، ساختار SL، TP، هزینه و فیلتر زمانی پیش‌ثبت شوند.
- spread points آرشیو برای حساسیت‌سنجی قابل استفاده است، اما تبدیل آن به قیمت نیازمند تأیید SYMBOL_POINT و تعریف دقیق مدل هزینه است؛ این داده جایگزین Ask/tick replay نیست.
- کندل M1 به‌تنهایی ترتیب واقعی برخورد SL/TP درون کندل را نشان نمی‌دهد؛ قاعده محافظه‌کارانه SL-first باید حفظ شود.
- هیچ نتیجه‌ای از VAL نباید برای انتخاب مکرر پارامترها استفاده شود. Lockbox 2025+ باید تا پایان انتخاب و تثبیت روش دست‌نخورده بماند.

## تصمیم مرحله بعد

- Trend pullback: فقط پس از ممیزی هویت دقیق با M03 و آزمایش جهانی YTC، یک variant از پیش‌ثبت‌شده با ورود تأخیری و هزینه واقع‌گرایانه بررسی شود؛ نه grid search جدید روی VAL.
- Failed breakout: نسخه‌های صرفاً liquidity-sweep و Fakey فعلی رد اولیه‌اند؛ تنها یک تعریف مستقل و غیرتکراری از شکست ناموفق می‌تواند به آزمایش جدید وارد شود.
- Inside bar و engulfing: ابتدا ایراد نسبت DEV/VAL و تعریف trigger/entry بررسی شود؛ بازتنظیم پارامتر روی VAL ممنوع.
- Pin bar و S/R break-retest: با شواهد فعلی اولویت پایین؛ فقط اگر نقص تعریف/اجرای مشخصی یافت شود بازآزمایی شود.
- قبل از هر ادعای سودآوری، هزینه‌های spread/commission/slippage، آزمون مستقل، اصلاح چندآزمونی، nested walk-forward، DSR، PBO، WFE و در نهایت lockbox لازم است.

## منابع

- [نتایج M03 YTC](https://github.com/saeid751/xauusd-research-backtest/blob/research/chatgpt-opinion-supplemental-tests-20261231/research_runs/plan_a_price_action/03_METHOD_RESULTS/M03_LANCE_BEGGS_YTC/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md)
- [نتایج M07 حمایت/مقاومت](https://github.com/saeid751/xauusd-research-backtest/blob/research/chatgpt-opinion-supplemental-tests-20261231/research_runs/plan_a_price_action/03_METHOD_RESULTS/M07_SUPPORT_RESISTANCE/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md)
- [نتایج M05 ICT/SMC](https://github.com/saeid751/xauusd-research-backtest/blob/research/chatgpt-opinion-supplemental-tests-20261231/research_runs/plan_a_price_action/03_METHOD_RESULTS/M05_ICT_SMC/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md)
- [نتایج M02 کندل‌خوانی](https://github.com/saeid751/xauusd-research-backtest/blob/research/chatgpt-opinion-supplemental-tests-20261231/research_runs/plan_a_price_action/03_METHOD_RESULTS/M02_CLASSICAL_CANDLE_PA/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md)
- [نتایج M08 پین‌بار و Fakey](https://github.com/saeid751/xauusd-research-backtest/blob/research/chatgpt-opinion-supplemental-tests-20261231/research_runs/plan_a_price_action/03_METHOD_RESULTS/M08_NIAL_FULLER/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md)
- [گزارش PA-OP-EXP0001](https://github.com/saeid751/xauusd-research-backtest/blob/research/chatgpt-opinion-supplemental-tests-20261231/research_runs/plan_a_price_action/05_OPINION_AUDIT/PA-OP-EXP0001/FINAL_REPORT.md)


## راستی‌آزمایی مستقل فایل CSV پس از دانلود

فایل خروجی را خارج از GitHub Actions نیز از ابتدا تا انتها خواندم و با manifest مقایسه کردم:

- ردیف‌های داده: 3,211,071؛ SHA فایل با manifest برابر است.
- OHLC نامعتبر: 0؛ spread منفی: 0؛ timestamp تکراری: 0؛ timestamp خارج از ترتیب: 0.
- spread صفر: 99,970 ردیف؛ spread بیشینه: 3,776,000 point.
- فاصله‌های زمانی بزرگ‌تر از یک دقیقه: 3,934 مورد؛ بیشترین فاصله 274,380 ثانیه (حدود 3 روز و 4 ساعت).
- این فاصله‌ها به‌صورت خودکار پر نشده‌اند. تفکیک تعطیلی/بسته‌بودن بازار از فقدان داده در این ممیزی هنوز انجام نشده است.
- spreadهای صفر و مقادیر بسیار بزرگ باید پیش از هر بازپخش هزینه‌ای، جداگانه طبقه‌بندی شوند؛ مقادیر غیرعادی حذف یا محدود نشده‌اند.

راستی‌آزمایی مستقل بالا صرفاً سلامت قالب/ردیف‌ها را بررسی می‌کند؛ صحت تاریخی spread و قابلیت تبدیل آن به هزینه اجرایی همچنان تأیید نشده است.
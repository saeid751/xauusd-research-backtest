# ۲) طبقه‌بندی ۸۱۲ شکاف حل‌نشده — ۶۹۷٬۰۲۰ دقیقه در هر سمت

## جمع کل شکاف‌های آرشیو
- کل شکاف‌های timestamp (فاصله > ۱ دقیقه بین ردیف‌های موجود): **1,632 ران / 2,035,190 دقیقه** در هر سمت.
- شکاف‌هایی که مدل سشن زنده آن‌ها را به‌عنوان بستن عادی/تعطیلات/توقف تاریخ‌دار می‌شناسد (شکاف‌های پذیرفته‌شده مدل): **820 ران / 1,338,170 دقیقه**.
- شکاف‌های حل‌نشده مدل زنده: **812 ران / 697,020 دقیقه** در هر سمت — مطابق مبنای ۲۰۲۶-۱۲-۱۶: `True` و `True`.
- ران‌های ۸۱۲ که از مرز ماه می‌گذرند: 42 ران / 44,865 دقیقه؛ از مرز سال: 7 ران.
- فهرست کامل ۸۱۲: `data/gaps_812.csv`؛ فهرست کامل ۱٬۶۳۲: `data/gaps_all_1632.csv`؛ JSON: `data/gap_classification.json`.

## افراز دقیق ۶۹۷٬۰۲۰ دقیقه (بدون هم‌پوشانی)
| دسته | دقیقه در هر سمت | ران‌های درگیر | مدرک / توضیح |
|---|---:|---:|---|
| تعطیلات رسمی دارای سند تاریخ‌دار (`OFFICIAL_MARKET_HOLIDAY`) | 3,392 | 2 | فقط بازه‌های تاریخ‌دار فایل breaks ارائه‌دهنده و overrideهای رسمی دارای منبع بیرونی/CME؛ فقط 2 ران به این پنجره‌ها می‌رسند |
| توقف یا تغییر ساعات معاملاتی تاریخ‌دار (`TRADING_HALT_OR_SESSION_CHANGE`) | 0 | 0 | هیچ دقیقه‌ای از ۸۱۲ در بازه halt تاریخ‌دار جداگانه نیفتاد |
| تعطیلی عادی بازار در دوره زنده (`NORMAL_MARKET_CLOSURE`) | 15,660 | 9 | بستن آخر هفته/روزانه مدل زنده؛ 3,240 دقیقه از آن مربوط به ردیف‌های filler است که در آرشیو معمولاً وجود دارند |
| بستن مبتنی بر شاهد آرشیوی بدون سند بیرونی | 0 | 0 | صفر |
| تعطیلات fallback آمریکا خارج از پوشش تقویم ارائه‌دهنده | 0 | 0 | صفر |
| **نامشخص — پیش از launch (`UNKNOWN_PRE_LAUNCH_UNVERIFIED`)** | **677,343** | 791 | 677,343 دقیقه در ۷۹۱ ران؛ ۴۱۴ ران با الگوی آخر هفته (۶۷۵٬۸۰۰ دقیقه) + ۳۷۷ ران حفره داخل سشن (۱٬۵۴۳ دقیقه)؛ بدون سند pre-2011 هیچ‌کدام «تعطیلی» تأیید نمی‌شود |
| **احتمال شکاف استخراج — حل‌نشده در دوره زنده (`POSSIBLE_EXTRACTION_GAP`)** | **625** | 21 | 19,677 دقیقه در ۲۱ ران؛ همه ۶۲۵ دقیقه از دقایق expected-open است؛ ماهیت «استخراج» یا «منبع داده» اثبات نشده و در دسته نامشخص عملی باقی می‌ماند |
| شکاف واقعی داده با اثبات از منبع (`REAL_DATA_GAP`) | 0 | 0 | بدون tick/سند ارائه‌دهنده قابل اثبات نیست؛ ادعای قطعی نمی‌شود |
| **جمع افراز** | **697,020** | — | `minute_partition_ok = True` |

> جمع دقیق: 3,392 + 0 + 15,660 + 0 + 0 + 677,343 + 625 = **697,020** دقیقه = ۶۹۷٬۰۲۰. «3,240 دقیقه filler» زیرمجموعه تعطیلی عادی است و دوباره جمع نمی‌شود.

## تفکیک دو بخش اصلی
### الف) ۷۹۱ ران پیش از ۲۰۱۱-۰۴-۱۰T۲۲:۰۰Z — نامشخص (UNVERIFIED)
- جمع: **677,343 دقیقه** در **791 ران**.
- ۴۱۴ ران با پروفایل آخر هفته (پایان جمعه تا شروع یکشنبه/دوشنبه ۰۰:۰۰ UTC): **۶۷۵٬۸۰۰ دقیقه**.
- ۳۷۷ ران حفره‌ای داخل محدوده مدل/روزانه (عمدتاً انتهای روز ۲۳:xx UTC): **۱٬۵۴۳ دقیقه**.
- هیچ‌کدام بدون سند رسمی pre-2011 به تعطیلی نسبت داده نشد؛ این بخش «شکاف واقعی» یا «استخراج» هم اثبات نمی‌شود و UNKNOWN_PRE_LAUNCH_UNVERIFIED می‌ماند.

### ب) ۲۱ ران دوره زنده (پس از launch) — تفکیک لایه‌ای
- جمع کل این ۲۱ ران: **19,677 دقیقه**.
- داخل بازه‌های تعطیلات رسمی تاریخ‌دار: **3,392 دقیقه** (`2` ران).
- داخل بستن عادی مدل زنده: **15,660 دقیقه** (`9` ران)؛ از آن 3,240 دقیقه filler.
- خارج از هر بستن تاریخ‌دار/مدل و بنابراین حل‌نشده: **625 دقیقه** (تمام ۶۲۵ دقیقه expected-open) در ۲۱ ران.
- بررسی ماهانه همین ۶۲۵ دقیقه را چنین تفکیک می‌کند: **390 دقیقه active-session** + **235 دقیقه چسبیده به مرز بستن مستند**. (مبنای تفکیک: `03_monthly_coverage_127.md`.)

| Gap ID | آخرین ردیف موجود UTC | ردیف بعدی موجود UTC | کل مفقود (دقیقه) | expected-open مفقود | تعطیلات رسمی | بستن عادی زنده | از آن filler | حل‌نشده زنده |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 793 | 2011-04-21T23:58:00Z | 2011-04-22T00:00:00Z | 1 | 1 | 0 | 0 | 0 | 1 |
| 829 | 2011-12-23T21:59:00Z | 2011-12-26T00:00:00Z | 3000 | 60 | 0 | 2940 | 1440 | 60 |
| 831 | 2012-01-01T23:06:00Z | 2012-01-02T00:00:00Z | 53 | 53 | 0 | 0 | 0 | 53 |
| 845 | 2012-04-05T23:57:00Z | 2012-04-06T00:00:00Z | 2 | 2 | 0 | 0 | 0 | 2 |
| 884 | 2012-12-24T18:57:00Z | 2012-12-26T00:00:00Z | 1742 | 60 | 1682 | 0 | 0 | 60 |
| 907 | 2013-05-24T20:57:00Z | 2013-05-26T00:00:00Z | 1622 | 2 | 0 | 1620 | 60 | 2 |
| 908 | 2013-05-31T20:39:00Z | 2013-06-02T00:00:00Z | 1640 | 20 | 0 | 1620 | 60 | 20 |
| 918 | 2013-08-09T20:57:00Z | 2013-08-11T00:00:00Z | 1622 | 2 | 0 | 1620 | 60 | 2 |
| 922 | 2013-09-06T20:57:00Z | 2013-09-08T00:00:00Z | 1622 | 2 | 0 | 1620 | 60 | 2 |
| 938 | 2013-12-24T18:29:00Z | 2013-12-26T00:00:00Z | 1770 | 60 | 1710 | 0 | 0 | 60 |
| 974 | 2014-08-22T20:59:00Z | 2014-08-25T00:00:00Z | 3060 | 120 | 0 | 2940 | 1380 | 120 |
| 1021 | 2015-06-30T20:59:00Z | 2015-07-01T00:00:00Z | 180 | 120 | 0 | 60 | 60 | 120 |
| 1116 | 2017-04-21T20:57:00Z | 2017-04-23T00:00:00Z | 1622 | 2 | 0 | 1620 | 60 | 2 |
| 1217 | 2019-03-10T22:59:00Z | 2019-03-11T00:00:00Z | 60 | 60 | 0 | 0 | 0 | 60 |
| 1224 | 2019-04-22T23:58:00Z | 2019-04-23T00:00:00Z | 1 | 1 | 0 | 0 | 0 | 1 |
| 1240 | 2019-08-09T20:57:00Z | 2019-08-11T00:00:00Z | 1622 | 2 | 0 | 1620 | 60 | 2 |
| 1270 | 2020-02-18T23:58:00Z | 2020-02-19T00:00:00Z | 1 | 1 | 0 | 0 | 0 | 1 |
| 1452 | 2023-08-10T23:58:00Z | 2023-08-11T00:00:00Z | 1 | 1 | 0 | 0 | 0 | 1 |
| 1484 | 2024-03-11T23:58:00Z | 2024-03-12T00:00:00Z | 1 | 1 | 0 | 0 | 0 | 1 |
| 1515 | 2024-10-09T23:05:00Z | 2024-10-10T00:00:00Z | 54 | 54 | 0 | 0 | 0 | 54 |
| 1525 | 2024-12-11T23:58:00Z | 2024-12-12T00:00:00Z | 1 | 1 | 0 | 0 | 0 | 1 |

### بازبینی اطلاعیه‌های رسمی Dukascopy برای هر ۲۱ شکاف زنده
- جمع: **21 ران / 625 دقیقه حل‌نشده**؛ تعطیلی جدید مستندشده: **0 دقیقه**؛ پس از بازبینی: **21 ران / 625 دقیقه همچنان `UNRESOLVED`**.
- قاعده: فقط تعطیلی‌ای پذیرفته می‌شود که تاریخ، ساعت و نماد XAU/USD در اطلاعیه رسمی Dukascopy منطبق باشد. هیچ شکافی با forward-fill پر یا کندل ساخته نشد.

| شناسه اطلاعیه | عنوان | URL |
|---|---|---|
| `dukascopy-opening-hours-christmas-new-year-2011-12-14` | Opening hours during Christmas and New Year | https://www.dukascopy.com/swiss/english/about/ournews/-dbl199170 |
| `dukascopy-trading-hours-easter-2012-04-05` | Trading hours during Easter 2012 | https://www.dukascopy.com/swiss/pt/about/ournews/trading-hours-during-easter-2012/ |
| `dukascopy-holiday-trading-hours-2012-12-19` | Holiday trading hours schedule | https://www.dukascopy.com/europe/english/about/ournews/holiday-trading-hours-schedule-dbl199690 |
| `dukascopy-holiday-trading-hours-2013-12-09` | Holiday trading hours schedule | https://www.dukascopy.com/swiss/english/about/ournews/holiday-trading-hours-schedule-dbl199995 |
| `dukascopy-general-trading-hours` | General features - Trading Hours | https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link |
| `dukascopy-jforex-trading-sessions` | Trading Sessions - Precious Metals | https://www.dukascopy.com/wiki/en/manuals/jforex4-desktop/trading-sessions |

| Gap ID | بازه حل‌نشده UTC | دقیقه حل‌نشده | اطلاعیه‌های بررسی‌شده | تصمیم | دلیل |
|---:|---|---:|---|---|---|
| 793 | 2011-04-21T23:59:00Z | 2011-04-21T23:59:00Z | 1 | dukascopy-opening-hours-christmas-new-year-2011-12-14 | UNRESOLVED | Official 2011 Christmas/New Year notice covers 23/25/26 December and 1/2 January, not 21 April 2011. No official Dukascopy notice matching XAU/USD at 2011-04-21 23:59 UTC was found. |
| 829 | 2011-12-23T22:00:00Z | 2011-12-25T23:59:00Z | 60 | dukascopy-opening-hours-christmas-new-year-2011-12-14 | UNRESOLVED | Notice closes Gold/Silver all day Monday 26 December 2011. The unresolved 60 minutes are Sunday 25 December 23:00-23:59 UTC, before that closure day; the notice does not close that XAU/USD window. |
| 831 | 2012-01-01T23:07:00Z | 2012-01-01T23:59:00Z | 53 | dukascopy-opening-hours-christmas-new-year-2011-12-14 | UNRESOLVED | Notice closes Gold/Silver all day Monday 2 January 2012. The unresolved 53 minutes are Sunday 1 January 23:07-23:59 UTC, before that closure day; the notice does not close that XAU/USD window. |
| 845 | 2012-04-05T23:58:00Z | 2012-04-05T23:59:00Z | 2 | dukascopy-trading-hours-easter-2012-04-05 | UNRESOLVED | Notice closes Gold/Silver all day Friday 6 April 2012. The unresolved 2 minutes are Thursday 5 April 23:58-23:59 UTC, before that closure day; the notice does not close that XAU/USD window. |
| 884 | 2012-12-24T18:58:00Z | 2012-12-25T23:59:00Z | 60 | dukascopy-holiday-trading-hours-2012-12-19 | UNRESOLVED | Notice says Gold/Silver stops 18:30 GMT 24 December and resumes 23:00 GMT 25 December. The documented closure is applied; the unresolved 60 minutes are 25 December 23:00-23:59 UTC, after the documented reopen, so no closure covers them. |
| 907 | 2013-05-24T20:58:00Z | 2013-05-25T23:59:00Z | 2 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 24 May 2013. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED. |
| 908 | 2013-05-31T20:40:00Z | 2013-06-01T23:59:00Z | 20 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 31 May 2013. The 20 minutes are Friday 16:40-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED. |
| 918 | 2013-08-09T20:58:00Z | 2013-08-10T23:59:00Z | 2 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 9 August 2013. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED. |
| 922 | 2013-09-06T20:58:00Z | 2013-09-07T23:59:00Z | 2 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 6 September 2013. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED. |
| 938 | 2013-12-24T18:30:00Z | 2013-12-25T23:59:00Z | 60 | dukascopy-holiday-trading-hours-2013-12-09 | UNRESOLVED | Notice says Gold/Silver stops 18:30 GMT 24 December and resumes 23:00 GMT 25 December. The documented closure is applied; the unresolved 60 minutes are 25 December 23:00-23:59 UTC, after the documented reopen, so no closure covers them. |
| 974 | 2014-08-22T21:00:00Z | 2014-08-24T23:59:00Z | 120 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 22-24 August 2014. The unresolved 120 minutes are Sunday 18:00-19:59 America/New_York after the regular Sunday reopen; missing remains UNRESOLVED. |
| 1021 | 2015-06-30T21:00:00Z | 2015-06-30T23:59:00Z | 120 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 30 June 2015. The unresolved 120 minutes are Tuesday 18:00-19:59 America/New_York after the regular daily break; missing remains UNRESOLVED. |
| 1116 | 2017-04-21T20:58:00Z | 2017-04-22T23:59:00Z | 2 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 21 April 2017. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED. |
| 1217 | 2019-03-10T23:00:00Z | 2019-03-10T23:59:00Z | 60 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 10 March 2019. The unresolved 60 minutes are Sunday 19:00-19:59 America/New_York after the regular Sunday reopen; missing remains UNRESOLVED. |
| 1224 | 2019-04-22T23:59:00Z | 2019-04-22T23:59:00Z | 1 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 22 April 2019. The minute is Monday 19:59 America/New_York inside the regular session; missing remains UNRESOLVED. |
| 1240 | 2019-08-09T20:58:00Z | 2019-08-10T23:59:00Z | 2 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 9 August 2019. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED. |
| 1270 | 2020-02-18T23:59:00Z | 2020-02-18T23:59:00Z | 1 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 18 February 2020. The minute is Tuesday 18:59 America/New_York inside the regular session; missing remains UNRESOLVED. |
| 1452 | 2023-08-10T23:59:00Z | 2023-08-10T23:59:00Z | 1 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 10 August 2023. The minute is Thursday 19:59 America/New_York inside the regular session; missing remains UNRESOLVED. |
| 1484 | 2024-03-11T23:59:00Z | 2024-03-11T23:59:00Z | 1 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 11 March 2024. The minute is Monday 19:59 America/New_York inside the regular session; missing remains UNRESOLVED. |
| 1515 | 2024-10-09T23:06:00Z | 2024-10-09T23:59:00Z | 54 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 9 October 2024. The 54 minutes are Wednesday 19:06-19:59 America/New_York inside the regular session; missing remains UNRESOLVED. |
| 1525 | 2024-12-11T23:59:00Z | 2024-12-11T23:59:00Z | 1 | dukascopy-general-trading-hours, dukascopy-jforex-trading-sessions | UNRESOLVED | No official Dukascopy holiday notice matches 11 December 2024. The minute is Wednesday 18:59 America/New_York inside the regular session; missing remains UNRESOLVED. |

### ج) کشف جدید ۷۷ دقیقه expected-open در انتهای سشن — `EXPECTED_OPEN_MISSING_AT_SESSION_END`
- **77 ران / 77 دقیقه** در `gaps_all_1632.csv` دارای `model_classified=True` و `expected_open_missing_minutes=1` هستند؛ همه در جدول `data/session_end_expected_open_77.csv` و JSON `data/gap_classification.json` ثبت شده‌اند.
- **چرا تلورانس ۲ دقیقه‌ای آن‌ها را پذیرفت:** مدل بستن عادی را با تلورانس ±۲ دقیقه گسترش می‌دهد. بسته‌شدن آخر هفته از ساعت ۱۷:۰۰ نیویورک شروع می‌شود؛ آخرین ردیف موجود ۱۶:۵۸ و دقیقه مفقود ۱۶:۵۹–۱۷:۰۰ نیویورک است. با تلورانس ۲ دقیقه، شروع پنجره بستن به ۱۶:۵۸ می‌رسد و کل شکاف آخر هفته پذیرفته می‌شود؛ در نتیجه دقیقه expected-open ۱۶:۵۹ پنهان می‌شود. همین مکانیزم ۲ دقیقه پنجشنبه ۱۶:۵۹ را پیش از بستن مستند Good Friday پذیرفته است.
- **تطبیق با ساعات رسمی Dukascopy:** طبق صفحه رسمی Trading Hours و JForex Trading Sessions، XAU/USD از ۱۸:۰۰ تا ۱۷:۰۰ به وقت `America/New_York` باز است (جمعه ۱۷:۰۰ نیویورک = ۲۱:۰۰ UTC تابستان / ۲۲:۰۰ UTC زمستان). دقیقه ۱۶:۵۹–۱۷:۰۰ آخرین دقیقه expected-open است، نه تعطیلی.
- **وضعیت مستقل:** همه ۷۷ دقیقه با وضعیت `EXPECTED_OPEN_MISSING_AT_SESSION_END` و `possible_data_gap=True` ثبت شدند؛ هیچ‌کدام بدون سند به تعطیلی تبدیل نشد. 75 ران جمعه ۱۶:۵۹ و 2 ران پنجشنبه ۱۶:۵۹ قبل از Good Friday هستند.
- **Reconcile بدون دوباره‌شماری:** missing expected-open ماهانه **4,885** = expected-open داخل ۸۱۲ شکاف **4,808** + این ۷۷ دقیقه **77**؛ جمع **4,885** (`no_double_counting=True`).
- **تفکیک post-launch پس از طبقه‌بندی جدید:** 702 = 390 active-session + 235 closure-boundary + 77 `EXPECTED_OPEN_MISSING_AT_SESSION_END`؛ جمع علت‌ها 702 (`no_double_counting=True`).

| Gap ID | ماه | آخرین ردیف UTC | دقیقه مفقود UTC | زمان محلی NY | وضعیت | احتمال شکاف داده | مدل |
|---:|---|---|---|---|---|---|---|
| 825 | 2011-11 | 2011-11-25T21:58:00Z | 2011-11-25T21:59:00Z | 2011-11-25T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 914 | 2013-07 | 2013-07-12T20:58:00Z | 2013-07-12T20:59:00Z | 2013-07-12T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1033 | 2015-09 | 2015-09-18T20:58:00Z | 2015-09-18T20:59:00Z | 2015-09-18T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1039 | 2015-10 | 2015-10-30T20:58:00Z | 2015-10-30T20:59:00Z | 2015-10-30T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1073 | 2016-06 | 2016-06-24T20:58:00Z | 2016-06-24T20:59:00Z | 2016-06-24T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1118 | 2017-05 | 2017-05-05T20:58:00Z | 2017-05-05T20:59:00Z | 2017-05-05T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1119 | 2017-05 | 2017-05-12T20:58:00Z | 2017-05-12T20:59:00Z | 2017-05-12T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1125 | 2017-06 | 2017-06-23T20:58:00Z | 2017-06-23T20:59:00Z | 2017-06-23T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1127 | 2017-07 | 2017-07-07T20:58:00Z | 2017-07-07T20:59:00Z | 2017-07-07T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1133 | 2017-08 | 2017-08-18T20:58:00Z | 2017-08-18T20:59:00Z | 2017-08-18T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1136 | 2017-09 | 2017-09-08T20:58:00Z | 2017-09-08T20:59:00Z | 2017-09-08T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1138 | 2017-09 | 2017-09-22T20:58:00Z | 2017-09-22T20:59:00Z | 2017-09-22T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1140 | 2017-10 | 2017-10-06T20:58:00Z | 2017-10-06T20:59:00Z | 2017-10-06T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1141 | 2017-10 | 2017-10-13T20:58:00Z | 2017-10-13T20:59:00Z | 2017-10-13T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1142 | 2017-10 | 2017-10-20T20:58:00Z | 2017-10-20T20:59:00Z | 2017-10-20T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1143 | 2017-10 | 2017-10-27T20:58:00Z | 2017-10-27T20:59:00Z | 2017-10-27T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1145 | 2017-11 | 2017-11-10T21:58:00Z | 2017-11-10T21:59:00Z | 2017-11-10T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1146 | 2017-11 | 2017-11-17T21:58:00Z | 2017-11-17T21:59:00Z | 2017-11-17T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1148 | 2017-12 | 2017-12-01T21:58:00Z | 2017-12-01T21:59:00Z | 2017-12-01T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1149 | 2017-12 | 2017-12-08T21:58:00Z | 2017-12-08T21:59:00Z | 2017-12-08T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1150 | 2017-12 | 2017-12-15T21:58:00Z | 2017-12-15T21:59:00Z | 2017-12-15T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1151 | 2017-12 | 2017-12-22T21:58:00Z | 2017-12-22T21:59:00Z | 2017-12-22T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | cme-christmas-2017-observed |
| 1152 | 2017-12 | 2017-12-29T21:58:00Z | 2017-12-29T21:59:00Z | 2017-12-29T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | cme-new-year-2018-observed |
| 1153 | 2018-01 | 2018-01-05T21:58:00Z | 2018-01-05T21:59:00Z | 2018-01-05T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1154 | 2018-01 | 2018-01-12T21:58:00Z | 2018-01-12T21:59:00Z | 2018-01-12T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1155 | 2018-01 | 2018-01-19T21:58:00Z | 2018-01-19T21:59:00Z | 2018-01-19T16:59:00-0500 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1165 | 2018-03 | 2018-03-29T20:58:00Z | 2018-03-29T20:59:00Z | 2018-03-29T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1167 | 2018-04 | 2018-04-13T20:58:00Z | 2018-04-13T20:59:00Z | 2018-04-13T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1168 | 2018-04 | 2018-04-20T20:58:00Z | 2018-04-20T20:59:00Z | 2018-04-20T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1169 | 2018-04 | 2018-04-27T20:58:00Z | 2018-04-27T20:59:00Z | 2018-04-27T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1170 | 2018-05 | 2018-05-04T20:58:00Z | 2018-05-04T20:59:00Z | 2018-05-04T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1171 | 2018-05 | 2018-05-11T20:58:00Z | 2018-05-11T20:59:00Z | 2018-05-11T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1172 | 2018-05 | 2018-05-18T20:58:00Z | 2018-05-18T20:59:00Z | 2018-05-18T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1173 | 2018-05 | 2018-05-25T20:58:00Z | 2018-05-25T20:59:00Z | 2018-05-25T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1175 | 2018-06 | 2018-06-08T20:58:00Z | 2018-06-08T20:59:00Z | 2018-06-08T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1176 | 2018-06 | 2018-06-15T20:58:00Z | 2018-06-15T20:59:00Z | 2018-06-15T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1177 | 2018-06 | 2018-06-22T20:58:00Z | 2018-06-22T20:59:00Z | 2018-06-22T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1178 | 2018-06 | 2018-06-29T20:58:00Z | 2018-06-29T20:59:00Z | 2018-06-29T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1179 | 2018-07 | 2018-07-06T20:58:00Z | 2018-07-06T20:59:00Z | 2018-07-06T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1180 | 2018-07 | 2018-07-13T20:58:00Z | 2018-07-13T20:59:00Z | 2018-07-13T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1181 | 2018-07 | 2018-07-20T20:58:00Z | 2018-07-20T20:59:00Z | 2018-07-20T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1182 | 2018-07 | 2018-07-27T20:58:00Z | 2018-07-27T20:59:00Z | 2018-07-27T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1183 | 2018-08 | 2018-08-03T20:58:00Z | 2018-08-03T20:59:00Z | 2018-08-03T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1184 | 2018-08 | 2018-08-10T20:58:00Z | 2018-08-10T20:59:00Z | 2018-08-10T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1185 | 2018-08 | 2018-08-17T20:58:00Z | 2018-08-17T20:59:00Z | 2018-08-17T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1186 | 2018-08 | 2018-08-24T20:58:00Z | 2018-08-24T20:59:00Z | 2018-08-24T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1187 | 2018-08 | 2018-08-31T20:58:00Z | 2018-08-31T20:59:00Z | 2018-08-31T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1188 | 2018-09 | 2018-09-07T20:58:00Z | 2018-09-07T20:59:00Z | 2018-09-07T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1189 | 2018-09 | 2018-09-14T20:58:00Z | 2018-09-14T20:59:00Z | 2018-09-14T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1190 | 2018-09 | 2018-09-21T20:58:00Z | 2018-09-21T20:59:00Z | 2018-09-21T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1191 | 2018-09 | 2018-09-28T20:58:00Z | 2018-09-28T20:59:00Z | 2018-09-28T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1192 | 2018-10 | 2018-10-05T20:58:00Z | 2018-10-05T20:59:00Z | 2018-10-05T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1193 | 2018-10 | 2018-10-12T20:58:00Z | 2018-10-12T20:59:00Z | 2018-10-12T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1194 | 2018-10 | 2018-10-19T20:58:00Z | 2018-10-19T20:59:00Z | 2018-10-19T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1195 | 2018-10 | 2018-10-26T20:58:00Z | 2018-10-26T20:59:00Z | 2018-10-26T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1196 | 2018-11 | 2018-11-02T20:58:00Z | 2018-11-02T20:59:00Z | 2018-11-02T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1218 | 2019-03 | 2019-03-15T20:58:00Z | 2019-03-15T20:59:00Z | 2019-03-15T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1219 | 2019-03 | 2019-03-22T20:58:00Z | 2019-03-22T20:59:00Z | 2019-03-22T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1220 | 2019-03 | 2019-03-29T20:58:00Z | 2019-03-29T20:59:00Z | 2019-03-29T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1221 | 2019-04 | 2019-04-05T20:58:00Z | 2019-04-05T20:59:00Z | 2019-04-05T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1222 | 2019-04 | 2019-04-12T20:58:00Z | 2019-04-12T20:59:00Z | 2019-04-12T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1223 | 2019-04 | 2019-04-18T20:58:00Z | 2019-04-18T20:59:00Z | 2019-04-18T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | 5134 |
| 1225 | 2019-04 | 2019-04-26T20:58:00Z | 2019-04-26T20:59:00Z | 2019-04-26T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1226 | 2019-05 | 2019-05-03T20:58:00Z | 2019-05-03T20:59:00Z | 2019-05-03T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1227 | 2019-05 | 2019-05-10T20:58:00Z | 2019-05-10T20:59:00Z | 2019-05-10T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1228 | 2019-05 | 2019-05-17T20:58:00Z | 2019-05-17T20:59:00Z | 2019-05-17T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1229 | 2019-05 | 2019-05-24T20:58:00Z | 2019-05-24T20:59:00Z | 2019-05-24T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1230 | 2019-05 | 2019-05-31T20:58:00Z | 2019-05-31T20:59:00Z | 2019-05-31T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1231 | 2019-06 | 2019-06-07T20:58:00Z | 2019-06-07T20:59:00Z | 2019-06-07T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1232 | 2019-06 | 2019-06-14T20:58:00Z | 2019-06-14T20:59:00Z | 2019-06-14T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1234 | 2019-06 | 2019-06-28T20:58:00Z | 2019-06-28T20:59:00Z | 2019-06-28T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1235 | 2019-07 | 2019-07-05T20:58:00Z | 2019-07-05T20:59:00Z | 2019-07-05T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1236 | 2019-07 | 2019-07-12T20:58:00Z | 2019-07-12T20:59:00Z | 2019-07-12T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1237 | 2019-07 | 2019-07-19T20:58:00Z | 2019-07-19T20:59:00Z | 2019-07-19T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1238 | 2019-07 | 2019-07-26T20:58:00Z | 2019-07-26T20:59:00Z | 2019-07-26T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1239 | 2019-08 | 2019-08-02T20:58:00Z | 2019-08-02T20:59:00Z | 2019-08-02T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |
| 1241 | 2019-08 | 2019-08-16T20:58:00Z | 2019-08-16T20:59:00Z | 2019-08-16T16:59:00-0400 | EXPECTED_OPEN_MISSING_AT_SESSION_END | بله | weekend |

## ۱۰ شکاف طولانی‌تر از ۸۱۲
| Gap ID | شروع مفقود UTC | ردیف بعدی UTC | دقیقه | دسته | پروفایل آخر هفته؟ |
|---:|---|---|---:|---|---|
| 54 | 2003-07-18T19:29:00Z | 2003-07-21T00:00:00Z | 3151 | PRE_LAUNCH_UNVERIFIED | بله |
| 15 | 2003-05-23T19:36:00Z | 2003-05-26T00:00:00Z | 3144 | PRE_LAUNCH_UNVERIFIED | بله |
| 5 | 2003-05-09T19:53:00Z | 2003-05-12T00:00:00Z | 3127 | PRE_LAUNCH_UNVERIFIED | بله |
| 27 | 2003-06-13T19:59:00Z | 2003-06-16T00:00:00Z | 3121 | PRE_LAUNCH_UNVERIFIED | بله |
| 10 | 2003-05-16T20:00:00Z | 2003-05-19T00:00:00Z | 3120 | PRE_LAUNCH_UNVERIFIED | بله |
| 59 | 2003-07-25T20:00:00Z | 2003-07-28T00:00:00Z | 3120 | PRE_LAUNCH_UNVERIFIED | بله |
| 37 | 2003-06-27T20:52:00Z | 2003-06-30T00:00:00Z | 3068 | PRE_LAUNCH_UNVERIFIED | بله |
| 32 | 2003-06-20T20:59:00Z | 2003-06-23T00:00:00Z | 3061 | PRE_LAUNCH_UNVERIFIED | بله |
| 18 | 2003-05-30T21:00:00Z | 2003-06-02T00:00:00Z | 3060 | PRE_LAUNCH_UNVERIFIED | بله |
| 974 | 2014-08-22T21:00:00Z | 2014-08-25T00:00:00Z | 3060 | POSSIBLE_EXTRACTION_GAP | خیر |

## قواعد انتساب و شواهد
- هیچ شکافی صرفاً بر اساس «الگوی آخر هفته» به تعطیلی نسبت داده نشد؛ فقط بازه‌های تاریخ‌دار زیر استفاده شد:
  - تقویم breaks ارائه‌دهنده Dukascopy: ۸۷ ورودی، پوشش `2018-07-04` تا `2026-12-01` (خارج از این پوشش فقط fallback تعطیلات آمریکا برای مدل، و برای ۸۱۲ عملاً صفر دقیقه).
  - فایل manual یک ورودی (Thanksgiving 2017) و فایل override تاریخ‌دار ۳۲ ورودی (شروع از ۲۰۱۱-۱۲) شامل close/truncate/boundary_print؛ ورودی‌های archive-derived به‌عنوان شاهد رسمی طبقه‌بندی نشدند.
- هش فایل‌های شاهد:
| فایل | SHA-256 | تعداد ورودی |
|---|---|---:|
| `dukascopy_xauusd_breaks_2016-12_2026-11.json` | `49500fb18d562171c397e7bc9e3fbdc9f20902d00762a01f49457c89127c44ee` | 87 |
| `dukascopy_xauusd_breaks_2017_manual.json` | `b1f89db01d2b404d2365a652b1daaf37f7baf9a471f91f3bccff3598af36d67d` | 1 |
| `xauusd_documented_overrides_2026-12-16.json` | `4f9f659c5956408e666b528895b942cad4bf1838879a65b026504ae47354f9d3` | 32 |
- فایل override جدید `data/calendar/xauusd_documented_overrides_2026-12-16.json` از شاخه fix کپی شد و `market_sessions.py` این شاخه دست‌نخورده ماند (مدل در اسکریپت audit خودکفا پیاده‌سازی شده است).
- مدل زنده برای شناسایی ۸۲۰ شکاف پذیرفته‌شده از تلورانس ۲ دقیقه استفاده می‌کند؛ ۷۷ ران آن دارای ۱ دقیقه expected-open در ۱۶:۵۹ نیویورک هستند که اکنون با وضعیت مستقل `EXPECTED_OPEN_MISSING_AT_SESSION_END` و احتمال شکاف داده ثبت شده‌اند (بخش ج بالا و `03_monthly_coverage_127.md`).

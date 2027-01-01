# گزارش اصلاح DrawDivergences — ElliottFib_XAUUSD_o_Confluence_v1

- شاخه: `research/elliott-fib-confluence-setups-v3-20270101`
- نماد: `XAUUSD_o` روی LiteFinance MT5 Demo
- فایل: `research-hub/elliott_fib/xauusd_o_full_history_20270102/ElliottFib_XAUUSD_o_Confluence_v1.mq5`
- فقط اندیکاتور نمایشی است؛ هیچ سفارش واقعی یا آزمایشی ارسال نمی‌شود و در کد معاملاتی وجود ندارد.

## نکته مهم درباره نسخه قبلی
فایل v1 در این شاخه تابع `DrawDivergences`، RSI، MACD یا ورودی `InpMaxDivergencesDrawn` نداشت. بنابراین تابع با منطق خواسته‌شده اضافه شد (لنگرهای تأییدشده، نزدیک‌ترین پیوت قبلی هم‌نوع، چهار حالت واگرایی، رسم خط و برچسب). منطق فیبوناچی، زون‌ها، Entry، SL و TP دست‌نخورده ماند.

در بازبینی کل فایل دو خطای اجرایی موجود هم اصلاح شد:
1. `BuildPivots`: اندیس `s+j` از محدوده آرایه بیرون می‌زد (خطای `array out of range` در تست). محدوده پیمایش به `s = count - 1 - k` تا `k + 1` اصلاح شد تا فقط کندل‌های بسته و تأییدشده استفاده شوند.
2. `OnCalculate`: مقدار `g_lastBar` قبل از کامل‌شدن محاسبه ذخیره می‌شد و در صورت آماده‌نبودن بافرهای ATR/RSI/MACD، نمودار خالی می‌ماند. ذخیره آن به انتهای محاسبه منتقل شد.

## کامپایل (MetaEditor)
- نتیجه: **0 errors, 0 warnings** (خروجی کامل: `compile_indicator_divergence.log`)
- فایل خروجی: `ElliottFib_XAUUSD_o_Confluence_v1.ex5` — 42,852 بایت

## تست روی نمودارهای XAUUSD_o (Strategy Tester chart، تاریخ 2026.01.01 تا 2026.05.29، Model=1)
| TF | خطوط RSI | خطوط MACD | برچسب‌ها | زون‌ها | کل اشیای EFC_ |
|---|---|---|---|---|---|
| M5 | 2 | 6 | 8 | 3 | 25 |
| M15 | 4 | 4 | 8 | 3 | 25 |
| H1 | 4 | 4 | 8 | 3 | 25 |
| H4 | 4 | 4 | 8 | 1 | 21 |

- سقف خطوط در همه موارد رعایت شد: مجموع RSI+MACD = 8 = `InpMaxDivergencesDrawn`.
- نمونه برچسب‌ها:
  - M5: `RSI HIDDEN BEARISH 38.73 -> 58.84`، `MACD-H HIDDEN BEARISH -2.0314 -> -0.4650`
  - M15: `RSI REGULAR BULLISH 37.22 -> 38.04`، `MACD-H REGULAR BEARISH 2.4470 -> 1.7020`
  - H1: `RSI HIDDEN BULLISH 50.05 -> 45.63`، `MACD-H HIDDEN BULLISH -1.0990 -> -1.7835`
  - H4: `RSI HIDDEN BULLISH 50.25 -> 45.41`، `MACD-H REGULAR BEARISH 11.7147 -> 6.5387`
- گزارش خام هر تی‌فریم: `chart_test_M5.txt`، `chart_test_M15.txt`، `chart_test_H1.txt`، `chart_test_H4.txt`

## تست روی نمودارهای زنده (Live chart)
پس از اصلاح و کامپایل نهایی، اندیکاتور روی نمودارهای زنده XAUUSD_o بارگذاری شد و شمارش اشیا انجام گرفت:
- M5 زنده: RSI=2، MACD=6، برچسب=8، زون=3، کل=25
- M15 زنده: RSI=3، MACD=5، برچسب=8، زون=3، کل=25
- H1 زنده: RSI=4، MACD=4، برچسب=8، زون=3، کل=25
- H4 زنده (اسکریپت AttachTest روی چارت فعال H4): RSI=3، MACD=5، برچسب=8، زون=3، کل=25
- گزارش خام: `live_charts_inspect_M5_M15_H1.txt` و `live_chart_attach_H4.txt`

## محدودیت‌ها
- تست‌های Strategy Tester فقط 30 تیک ابتدایی بازه را اجرا کردند تا اندیکاتور با ۳۰۰۰ کندل تاریخی اولیه محاسبه شود؛ این تست عملکرد معاملاتی نیست.
- بررسی چشمی کامل روی همه چارت‌ها انجام نشد؛ صحت وجود خطوط RSI و MACD به‌صورت شمارش شیء و متن برچسب تأیید شد.
- این نسخه فقط اندیکاتور نمایشی است و هیچ سفارشی ارسال نکرد.

# دستور اجرای Freebuff — نسخه ۳ موج‌شماری خلوت + فیبو Confluence + بک‌تست

Task ID: ELLIOTT_FIB_CONFLUENCE_V3_20270101
Repo: saeid751/xauusd-research-backtest
Branch: research/elliott-fib-confluence-setups-v3-20270101
Base: research/elliott-full-wave-mtf-v2-20270101

**مأموریت را اجرا کن، فقط تحلیل یا پیشنهاد متنی تحویل نده.** ابتدا پروتکل سراسری و فایل مشخصات زیر را بخوان:
research-hub/elliott_fib/full_wave_mtf_v3_20270101/SPEC_FA.md

## مرحله ۱ — وضعیت و داده
1. شاخه و commit پایه را تأیید کن؛ فایل‌های v1/v2/EA را تغییر نده.
2. فایل گزارش قبلی reports/freebuff/elliott_full_wave_mtf_v2/REVIEW_REPORT_20270101.md را بخوان.
3. نصب فعلی v2 را حفظ کن؛ برای تست نسخه جدید، instance جدا و prefix مستقل داشته باش. هیچ فایل قدیمی را حذف/overwrite نکن.
4. در MT5 نماد دقیق XAUUSD_l را باز کن؛ نه XAUUSD_o. موجودی تاریخچه را برای هر TF و M1 ثبت کن.
5. همان دیتاست محلی LiteFinance را شناسایی کن؛ مسیر، بازه، row count، timezone، Bid/Ask، gaps و SHA/fingerprint را ثبت کن. دانلود یا تبدیل غیرضروری نکن و raw را دست نزن. اگر Ask یا تقویم خبر موجود نیست، صریح ثبت کن و نتیجه را با proxy به‌عنوان تست واقعی جا نزن.

## مرحله ۲ — پیاده‌سازی نسخه جدید
1. طبق SPEC_FA.md یک indicator مستقل بساز؛ v2 را ویرایش نکن.
2. پیش‌فرض فقط تایم‌فریم جاری چارت را رسم کند. چارت M30 فقط M30، H1 فقط H1 و غیره. اسکن سایر TFها فقط برای گزارش/بک‌تست مستقل.
3. اشیای قدیمی نسخه جدید در rescan پاک شوند؛ اشیای v2/v1 حذف نشوند. Debug candidates خاموش باشد.
4. موج‌های تأییدشده از درحال‌تشکیل متمایز باشند؛ no-lookahead و زمان واقعی confirmation ثبت شود.
5. انواع اصلاح را فقط با اثبات زیرموج قطعی بنام؛ در غیر این صورت candidate/unconfirmed.
6. Fibهای مستقل را از swingهای معتبر بساز؛ حداقل ۳ سطح مستقل از حداقل ۲ خانواده/anchor، پهنای حداکثر 0.15 ATR. ناحیه low/high، مرکز، نسبت‌ها و خانواده‌ها نمایش داده شوند.
7. Zone تا زمانی که touch + pivot confirmation + close-based structure break نداشته باشد فقط Watch باشد. پس از تأیید فقط بهترین setup فعال روی چارت نمایش داده شود.
8. سه خانواده Wave-2، Wave-4 و ABC-C را جداگانه پیاده‌سازی کن؛ entry/SL/TP طبق SPEC و هر مورد با دلیل قبول/رد ثبت شود.
9. اگر منطق لازم برای subtypeها یا trigger مطمئن نیست، آن بخش را صادقانه Unimplemented/Exploratory بگذار؛ به زور کد را کامل اعلام نکن.

## مرحله ۳ — کامپایل و آزمون بصری
1. MetaEditor compile؛ log کامل errors/warnings و SHA سورس را ذخیره کن.
2. روی XAUUSD_l، هر TF جداگانه آزمایش شود. ابتدا M30/H1/H4/D1 سپس همه ۱۳ TF.
3. اسکرین‌شات واقعی از چارت هر TF بگیر؛ چارت شلوغ نباشد و فقط شمارش همان TF دیده شود.
4. دست‌کم ۳ نمونه صعودی و ۳ نزولی را با قیمت/تاریخ و قواعد موج بازبینی کن. Screenshot باید در دسترس بررسی‌کننده باشد؛ اگر vision نداری، از OCR/استخراج object properties/CSV استفاده کن و محدودیت را ثبت کن.
5. تغییر PivotStrength=3/5/10/20 را جداگانه تست کن؛ اجرای تکراری نساز اگر run هنوز فعال است.

## مرحله ۴ — بک‌تست واقعی
1. از همان داده‌های محلی موجود استفاده کن؛ Dev 2016–2022 و Val 2023–2024. Lockbox 2025-01..2026-11 را باز نکن.
2. هر setup family × direction × timeframe مستقل. هیچ pooling یا نشت اطلاعات بین TFها.
3. تست باید causal و event-driven باشد؛ signal فقط بعد از بسته‌شدن trigger و ورود در Open کندل بعدی.
4. هزینه واقعی Bid/Ask + commission + slippage؛ stress costs ×1.5 و ×2. News blackout ±15m برای NFP/CPI/FOMC. اگر اجزایی موجود نیستند، gap ثبت کن و برچسب VALIDATED ممنوع.
5. قواعد risk/session/trade caps/SL-first/TP 1R,2R,3R و gateها را عین SPEC رعایت کن.
6. برای تمام trades و rejected candidates row-level CSV/Parquet بساز؛ summary بدون معاملات خام کافی نیست.
7. هیچ setup را به‌خاطر سودده به نظر رسیدن نمونه‌های محدود انتخاب نکن. DSR/PBO/WFE/CI و multiple testing اجرا شوند. هر نتیجه زیر حداقل 300 معامله OOS فقط EXPLORATORY است.

## مرحله ۵ — ثبت و راستی‌آزمایی
1. خروجی‌ها فقط در مسیر جدید reports/freebuff/elliott_fib_confluence_v3/ و پوشه research جدید قرار گیرند.
2. manifest و SHA256 بساز؛ فایل‌ها را commit و از GitHub دوباره fetch/read-back کن.
3. گزارش نهایی: per-TF/per-setup، نمونه‌های واقعی، مناطق Confluence، نوع اصلاح، entry/SL/TP، نتایج و محدودیت‌های data/news/spread.
4. روی Issue #1 کامنت بگذار و task ID، branch، commit، مسیر گزارش و وضعیت PASS/PARTIAL/BLOCKED را ثبت کن.
5. اگر بخشی fail شد، علت و log را ثبت و خطاهای قابل‌رفع را اصلاح و دوباره تست کن. هیچ نتیجه ساختگی و هیچ سفارش زنده‌ای.

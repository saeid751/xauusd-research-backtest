# سیاست داده و تصمیم‌های فنی

## بازه
قدیمی‌ترین تاریخ به تایم‌فریم وابسته است: در صفحه رسمی ابزار dukascopy-node، داده‌های M1/M5/M15/M30/H1/H4 و Tick از 2003-05-05 شروع می‌شوند؛ داده D1/MN1 از 1999-06-03 در دسترس است. چون هسته این پروژه M1 را منبع ساخت تایم‌فریم‌ها قرار می‌دهد، آرشیو M1 نباید پیش از 2003-05-05 درخواست شود. به‌دلیل حجم بیشتر، ابتدا یک بازه یک‌ساله و بررسی فضای ذخیره‌سازی انجام می‌شود؛ سپس ده‌ساله مرحله‌ای دریافت می‌شود. پوشش واقعی و کیفیت سال‌های قدیمی باید جداگانه ممیزی شود.

## منبع اصلی
Dukascopy از طریق dukascopy-node:
- شناسه ابزار: xauusd
- تاریخ شروع اعلامی صفحه ابزار: 1999-06-03
- تایم‌فریم‌های پشتیبانی‌شده در ابزار: tick، s1، m1، m5، m15، m30، h1، h4، d1 و mn1
- خروجی کندل: timestamp، open، high، low، close و در صورت درخواست volume
- زمان‌ها UTC؛ قیمت پیش‌فرض Bid است؛ Ask جداگانه قابل دریافت است.
- dukascopy-node مستقل از Dukascopy Bank SA است و تضمین رسمی بانک را ندارد.

## دریافت و تبدیل
- دریافت ماهانه M1 برای Bid و Ask؛ ماهانه بودن امکان retry و resume می‌دهد.
- ساخت M5/M15/H1/H4/D1/W1 از M1 با مرز UTC.
- برای هر کندل بالاتر از M1، `source_m1_count` و `expected_m1_count` محاسبه می‌شود؛ فقط برابری این دو همراه با تعداد مورد انتظار مثبت، `is_complete=true` می‌دهد. کندل ناقص حذف یا پر نمی‌شود، بلکه صریحاً علامت‌گذاری می‌شود.
- خروجی M1 نیز `is_session_open` دارد تا داده خارج از جلسه پایه قابل ممیزی باشد.
- حفظ CSV خام و cache؛ خروجی پردازش‌شده Parquet.
- داده حجیم به GitHub commit نمی‌شود.

## ریسک‌ها
- XAUUSD بازار OTC و فاقد حجم متمرکز واحد است.
- فید Dukascopy لزوماً با بروکر کاربر یکسان نیست.
- Bid و Ask جدا هستند؛ spread با timestamp هم‌تراز محاسبه می‌شود.
- تقویم پایه XAUUSD از ساعت‌های اعلامی Dukascopy برای فلزات گران‌بها استفاده می‌کند: 18:00 تا 17:00 به وقت America/New_York، یکشنبه تا جمعه، با وقفه روزانه 17:00 تا 18:00 و تعطیلی آخر هفته تا یکشنبه 18:00.
- منطقه زمانی America/New_York برای DST استفاده می‌شود. برای تعطیلات فدرال آمریکا، تقویم OPM به‌عنوان proxy به کار می‌رود و وقفه اضافه 13:00 تا 17:00 نیویورک پیش از وقفه روزانه لحاظ می‌شود؛ جمعه تعطیل، این وقفه تا بازگشایی یکشنبه ادامه می‌یابد.
- تعطیلات خاصی مانند Good Friday که در فهرست فدرال نیستند، خودکار تعطیل فرض نمی‌شوند و شکاف آن‌ها برای بازبینی باقی می‌ماند.
- این تقویم proxy جایگزین تأیید کامل همه استثناهای تاریخی بروکر نیست.
- نبود کندل آخر هفته لزوماً نقص نیست؛ شکاف در ساعات فعال بازار باید بررسی شود.
- هر ماه ناموفق در manifest ثبت می‌شود؛ بازه ناقص هرگز کامل معرفی نمی‌شود.

## منابع
- https://www.dukascopy-node.app/download-free-forex-tick-data
- https://www.dukascopy-node.app/instrument/xauusd
- https://www.dukascopy-node.app/config/cli


## منابع ساعات معاملاتی
- Dukascopy Bank, Trading Hours: https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/?c=659ee037587d8
- Dukascopy Wiki, Precious Metals trading sessions: https://wiki.dukascopy.com/en/manuals/jforex4-desktop/trading-sessions/

- U.S. Office of Personnel Management, Federal Holidays: https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/

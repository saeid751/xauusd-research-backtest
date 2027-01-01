# راهنمای EA پژوهشی Elliott/Fibonacci

نسخهٔ پیشنهادی برای ادامهٔ آزمون: ElliottFib_Wave3_Wave5_ResearchEA_v1_1.mq5

- فقط برای Strategy Tester و پژوهش؛ هنوز در MetaEditor کامپایل نشده است.
- نماد هدف: LiteFinance XAUUSD_l؛ تایم‌فریم را از InpTimeframe انتخاب کنید.
- برای بازتولید نمونهٔ W3 M30: InpTimeframe=PERIOD_M30، InpEnableWave3=true، InpEnableWave5=false، InpPivotStrength را جداگانه روی 3/5/10/20، InpWave3Stop=STOP_C_025 و InpWave3FibExtension=2.618 قرار دهید.
- برای نمونهٔ W5 M5: InpTimeframe=PERIOD_M5، InpEnableWave3=false، InpEnableWave5=true، InpPivotStrength را جداگانه روی 3/5/10/20، InpWave5Stop=STOP_ZONE_EDGE_010 و InpWave5FibExtension=1.0 قرار دهید.
- تنظیمات پیش‌فرض ریسک 0.5%، یک پوزیشن در هر نماد، حداکثر دو ورود در روز ET، توقف -2R، London 02–05 ET، NY 07–10 ET، بستن 16:00 ET و انقضای 200 کندل است.
- این قیود در بک‌تست رویدادمحور Python اعمال نشده‌اند؛ نتایج Strategy Tester جداگانه‌اند.
- تبدیل زمان تاریخچهٔ بروکر به ET از اختلاف فعلی TimeCurrent و TimeGMT استفاده می‌کند؛ تغییرات DST سرور بروکر باید پیش از اتکا به سقف روزانه بررسی شود.
- پیش از استفاده، Compile در MetaEditor و سپس تست Every tick based on real ticks با اسپرد متغیر را اجرا کنید. اجرای زنده مجاز/توصیه نشده است.

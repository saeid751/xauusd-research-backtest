# اجرای محلی Freebuff — ممیزی موتور بک‌تست Plan A

این اسکریپت برای اجرای محلی روی Workspace واقعی Freebuff نوشته شده است؛ دادهٔ تاریخی حجیم در GitHub Actions بارگذاری یا پردازش نمی‌شود.

## اجرای سریع و بدون داده
از ریشهٔ مخزن:
```bash
python -m py_compile scripts/path_a/run_freebuff_plan_a_redteam.py
python scripts/path_a/run_freebuff_plan_a_redteam.py --self-test
```

## اجرای روی دادهٔ LiteFinance
```bash
python scripts/path_a/run_freebuff_plan_a_redteam.py --repo-root . --source "<PATH_TO_LITEFINANCE_M1_MONTHLY_CSV>" --out "research_runs/plan_a_price_action/04_EXECUTION_AUDIT/freebuff_run"
```

برای اجرای بازقیمت‌گذاری با spread تاریخی باید مقدار واقعی `SYMBOL_POINT` از خروجی ترمینال MT5 برای `XAUUSD_l` در دسترس باشد؛ در آن صورت:
```bash
python scripts/path_a/run_freebuff_plan_a_redteam.py --repo-root . --source "<PATH_TO_LITEFINANCE_M1_MONTHLY_CSV>" --point-size <EXACT_SYMBOL_POINT> --out "research_runs/plan_a_price_action/04_EXECUTION_AUDIT/freebuff_run"
```
مقدار point را از digits، قیمت لحظه‌ای یا حدس استخراج نکن. اگر در دسترس نیست، replay هزینه باید BLOCKED بماند.

## خروجی و محدودیت
- inventory و hash قراردادهای M01–M12 و M14–M25؛ پوشه‌های آزمایش M14–M18 با شناسهٔ PA- به‌عنوان روش مستقل شمرده نمی‌شوند.
- اسکن ایستای سورس برای شواهد BID-only، فرض spread، STOP_FIRST، حدضرر مشترک، هزینه/اخبار، nested-WF و قفل lockbox.
- اجرای baseline موجود و تفکیک trades/metrics بر اساس signal family.
- در صورت ارائهٔ SYMBOL_POINT، بازقیمت‌گذاری شرطی همان مجموعه معاملات با spread ستون M1 و سه سیاست برخورد درون‌کندلی STOP_FIRST / TARGET_FIRST / EXCLUDE_AMBIGUOUS.
- بازقیمت‌گذاری spread، tick-accurate نیست و چون فهرست ورودی معاملات را ثابت نگه می‌دارد، full portfolio re-simulation با eligibility مجدد نیست. نتایج آن فقط sensitivity است.
- این اسکریپت به‌تنهایی جایگزین اجرای بومی تک‌تک 24 روش نیست. Freebuff باید طبق مأموریت ثبت‌شده در Issue #1، قرارداد بومی، آزمون مستقل و اجرای مجدد روش‌ها را تکمیل کند؛ خانواده‌های بدون نگاشت یا بدون پیاده‌سازی باید صریحاً NOT_IMPLEMENTED بمانند، نه اینکه نتیجهٔ روش دیگری به آن‌ها نسبت داده شود.
- swap=0؛ spread صفر نیست. raw archive تغییر نمی‌کند و 2025+ lockbox نباید باز شود.

مأموریت کامل و معیارهای پذیرش:
https://github.com/saeid751/xauusd-research-backtest/issues/1#issuecomment-8247074417

# نتیجه تست‌ها و CI

## اجرای محلی (2026-12-17)
- Python: `3.12.3`
- کامپایل: `python3 -m compileall -q scripts tests market_sessions.py` — موفق (exit 0)
- تست کامل: `python3 -W ignore -m unittest discover -s tests` — **Ran 216 tests in 20.851s — OK** (exit 0)
- تست جدید ممیزی: `python3 -W ignore -m pytest tests/test_audit_xauusd_complete_archive.py -q` — **25 passed** (exit 0)
- تست‌های جدید این دور (۲ تست regression کشف ۷۷ دقیقه انتهای سشن):
  - تشخیص دقیقه ۱۶:۵۹–۱۷:۰۰ نیویورک (جمعه و پنجشنبه قبل از Good Friday) و رد کردن ۱۹:۵۹ و بازه دو دقیقه‌ای؛ تأیید پذیرش شکاف جمعه ۱۶:۵۹ توسط تلورانس ۲ دقیقه و رد آن با تلورانس ۰.
  - ثبت دقیقه ۱۶:۵۹ به‌عنوان cause مستقل `EXPECTED_OPEN_MISSING_AT_SESSION_END` با `possible_data_gap=True` و reconcile جمع ماهانه.
- تست‌های قبلی این ممیزی (۶ تست regression مرز آوریل ۲۰۱۱):
  - طبقه‌بندی رژیم ماه با timestamp دقیق `2011-04-10T22:00:00Z` (پیش/گذار/پس از launch).
  - شکستن run مفقود در مرز launch به دو فاز pre-launch و post-launch.
  - ماه ۲۰۱۱-۰۴ به‌عنوان `LAUNCH_TRANSITION`: دقیقه `2011-04-21T23:59:00Z` پس از launch، active-session؛ فاز pre-launch صفر مفقود.
  - run عبوری از مرز launch: تفکیک causeها و ران‌های هر فاز.
  - ماه خالص پیش از launch: مفقود pre-launch با cause `PRE_LAUNCH_UNVERIFIED`.
  - رد شدن aggregate در صورت عدم reconciliation causeهای فازها.
- تست‌های قبلی همچنان شامل اعتبارسنجی OHLCV، هندسه و Volume، خطاهای ساختاری، تطبیق Bid/Ask، مدل سشن و launch guard، DST مدرن و تاریخی، شواهد تاریخ‌دار/truncation/boundary_print، ابزارهای بازه‌ای و SHA256SUMS هستند.

## CI در GitHub Actions
- Workflow: `.github/workflows/test-extraction.yml` (Extraction regression tests؛ Python 3.11 و 3.12؛ compileall + unittest discover)
- آخرین run این شاخه تا پیش از این commit: `49962750164` (run_number 1418) روی commit `1add2a04cbf9957d2f14be1fc3f985a1c130b1b0` — https://github.com/saeid751/xauusd-research-backtest/actions/runs/49962750164
- نتیجه واقعی آن run: **failure** (attempt 1 و 2)؛ هر چهار job (`unit-tests (3.11)` و `unit-tests (3.12)`) با `steps = []`، `runner_id = 0`، `runner_name = ""` پیش از هر step شکست خوردند (runner provisioning failure، نه خطای کد/تست).
- Push commit `ddba4f3d31905dd9ed10cdc88a4f22f152d07dce` یک run جدید به‌صورت خودکار ایجاد کرد: run `49966098594` (run_number 1419) — https://github.com/saeid751/xauusd-research-backtest/actions/runs/49966098594 — نتیجه واقعی: **failure**؛ هر دو job (`unit-tests (3.11)` و `unit-tests (3.12)`) با `steps = []`، `runner_id = 0`، `runner_name = ""` پیش از هر step شکست خوردند (runner provisioning failure). هیچ manual retry انجام نشد.
- Push commit `60bb8b3c334771d17de3e3bb38053e4bb391c469` یک run جدید به‌صورت خودکار ایجاد کرد: run `49974215322` (run_number 1420) — https://github.com/saeid751/xauusd-research-backtest/actions/runs/49974215322 — نتیجه واقعی: **failure**؛ هر دو job (`unit-tests (3.11)` و `unit-tests (3.12)`) با `steps = []`، `runner_id = 0`، `runner_name = ""` و `runner_group_id = 0` پیش از هر step شکست خوردند (runner provisioning failure). هیچ manual retry انجام نشد.
- بنابراین مشکل runner حل نشده و CI همچنان **PASS نیست**؛ طبق درخواست، CI تنها در صورت اجرای واقعی jobها PASS گزارش می‌شود.
- تست‌های محلی معادل مراحل workflow (compileall + unittest discover) با موفقیت کامل اجرا شدند؛ نتیجه CI گیت‌هاب باید پس از رفع مشکل runner یا اجرای دستی workflow روی runner سالم دوباره ثبت شود.

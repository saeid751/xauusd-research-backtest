# نتیجه تست‌ها و CI

## اجرای محلی (2026-12-17)
- Python: `3.12.3`
- کامپایل: `python3 -m compileall -q scripts tests market_sessions.py` — موفق (exit 0)
- تست کامل: `python3 -W ignore -m unittest discover -s tests -v` — **Ran 208 tests in 18.906s — OK** (exit 0)
- تست جدید ممیزی: `python3 -m pytest tests/test_audit_xauusd_complete_archive.py -q` — **17 passed**
- تست‌های جدید شامل اعتبارسنجی OHLCV، هندسه و Volume، تشخیص خطاهای ساختاری، تطبیق Bid/Ask، مدل سشن و launch guard، DST مدرن و تاریخی، شواهد تاریخ‌دار/truncation/boundary_print، ابزارهای بازه‌ای و SHA256SUMS هستند.

## CI در GitHub Actions
- Workflow: `.github/workflows/test-extraction.yml` (Extraction regression tests؛ Python 3.11 و 3.12؛ compileall + unittest discover)
- Commit: `1add2a04cbf9957d2f14be1fc3f985a1c130b1b0`؛ Branch: `research/xauusd-complete-archive-audit-2026-12-17`
- Run: `49962750164` (run_number 1418) — https://github.com/saeid751/xauusd-research-backtest/actions/runs/49962750164
- نتیجه واقعی: **failure** (conclusion=failure، completed در ۸ ثانیه برای attempt 1 و ۵ ثانیه برای attempt 2)
- جزئیات jobs:
  - attempt 1: `unit-tests (3.12)` و `unit-tests (3.11)` — هر دو failure؛ `steps = []`، `runner_id = 0`، `runner_name = ""`.
  - attempt 2 (rerun failed jobs): `unit-tests (3.12)` و `unit-tests (3.11)` — هر دو failure؛ `steps = []`، `runner_id = 0`، `runner_name = ""`.
- تفسیر: هر چهار job پیش از تخصیص runner و پیش از اجرای هر step (حتی checkout/install) شکست خورده‌اند؛ بنابراین CI هیچ تستی را اجرا نکرده و failure مربوط به provision شدن runner گیت‌هاب است، نه کد/تست این شاخه. این همان الگوی failure زودهنگام runner است که در سابقه CI ثبت شده بود.
- تست‌های محلی معادل مراحل workflow (compileall + unittest discover) با موفقیت کامل اجرا شدند؛ نتیجه CI گیت‌هاب باید پس از رفع مشکل runner یا اجرای دستی workflow روی runner سالم دوباره ثبت شود.

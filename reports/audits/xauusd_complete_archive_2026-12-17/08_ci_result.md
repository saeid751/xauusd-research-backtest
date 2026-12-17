# نتیجه تست‌ها و CI

## اجرای محلی (2026-12-17)
- Python: `3.12.3`
- کامپایل: `python3 -m compileall -q scripts tests market_sessions.py` — موفق (exit 0)
- تست کامل: `python3 -W ignore -m unittest discover -s tests -v` — **Ran 208 tests in 18.906s — OK** (exit 0)
- تست جدید ممیزی: `python3 -m pytest tests/test_audit_xauusd_complete_archive.py -q` — **17 passed**
- تست‌های جدید شامل اعتبارسنجی OHLCV، هندسه و Volume، تشخیص خطاهای ساختاری، تطبیق Bid/Ask، مدل سشن و launch guard، DST مدرن و تاریخی، شواهد تاریخ‌دار/truncation/boundary_print، ابزارهای بازه‌ای و SHA256SUMS هستند.

## CI در GitHub Actions
- Workflow: `.github/workflows/test-extraction.yml` (Python 3.11 و 3.12؛ compileall + unittest discover)
- وضعیت اولیه پس از push: در انتظار اجرا.

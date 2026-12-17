# ممیزی کامل و رفع گزارش‌شدهٔ آرشیو XAUUSD — ۲۰۲۶-۱۲-۱۷

## شناسنامه
- آرشیو: `release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz` (Release `xauusd-complete-data-2026-12-17`)
- SHA-256 قبل: `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334`
- SHA-256 بعد: `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334` — **یکسان** (`archive_unchanged=true`)
- ۵۷۰ فایل بررسی‌شده: ۵۶۶ CSV + ۴ فایل کنترل؛ **همه بدون تغییر** (`raw_files_unchanged=true`)
- شاخه مستقل: `research/xauusd-complete-archive-audit-2026-12-17`؛ بدون ادغام در `main`؛ بدون دست‌زدن به Release/پوشه/نسخه دیگر؛ بدون دانلود مجدد.
- مدت اجرای کامل ممیزی: 190.879 ثانیه؛ تاریخ تولید: `2026-12-17T04:12:09Z`.

## نتیجه کلی
- **کنترل ساختاری و OHLCV: PASS** — 20,729,298 ردیف در ۵۶۶ فایل، ۰ خطای ساختاری، ۵۶۶/۵۶۶ هش مطابق manifest، Bid/Ask دقیقاً ۱۰٬۳۶۴٬۶۴۹ ردیف هم‌زمان و بدون spread منفی در ۴ فیلد.
- **پوشش زمانی کامل: BLOCKED** — ۸۱۲ شکاف حل‌نشده / ۶۹۷٬۰۲۰ دقیقه در هر سمت؛ ۱۲۷ ماه ناقص / ۴٬۸۸۵ دقیقه expected-open مفقود = ۴٬۱۸۳ پیش از launch + ۷۰۲ پس از launch (۳۹۰ active-session + ۲۳۵ مرز بستن مستند + ۷۷ `EXPECTED_OPEN_MISSING_AT_SESSION_END`)؛ ۸۱ ماه pre-launch + ۱ ماه گذار ۲۰۱۱-۰۴ + ۴۵ ماه زنده.
- **ماه گذار ۲۰۱۱-۰۴: LAUNCH_TRANSITION** — تقسیم در `2011-04-10T22:00:00Z`؛ فاز پیش از launch مفقود ۰ دقیقه؛ ۱ دقیقه active-session مفقود در `2011-04-21T23:59:00Z` پس از launch.
- **سابقه ۲۰۰۳–۲۰۱۱: UNVERIFIED_PRE_LAUNCH** — ۹۶ ماه تقویمی (۹۵ خالص pre-launch + ۱ ماه transition)، ۱۹۲ فایل، 3,519,715 ردیف در هر سمت؛ بدون سند معتبر.
- **۱۷+۱۷ ردیف Volume صفر غیرمسطح ژوئیه ۲۰۱۵: UNRESOLVED_VOLUME_SEMANTICS** — تعریف Volume طبق Dukascopy سند شد (Best Bid/Best Ask، نه executed trade volume)؛ ردیف‌ها دست‌نخورده و هشدار از price-only جدا گزارش شد.
- **آمادگی مرحله بعد: اعلام نمی‌شود** (`archive_ready_for_full_research_and_backtest=false`، `price_only_ready=false`، `volume_dependent_ready=false`). فقط کنترل ساختاری PASS است؛ موانع زمانی/سندی/حجمی باز است.

## اعداد کلیدی
| موضوع | نتیجه |
|---|---|
| فایل‌ها / ردیف‌ها | ۵۶۶ فایل / 20,729,298 ردیف (10,364,649 BID + 10,364,649 ASK) |
| بازه | `2003-05-05T00:01:00Z` تا `2026-11-30T23:59:00Z` |
| خطای ساختاری OHLCV | ۰ (همه ۱۷ کنترل PASS) |
| کل شکاف‌ها | ۱٬۶۳۲ ران / ۲٬۰۳۵٬۱۹۰ دقیقه |
| شکاف‌های حل‌نشده مدل | ۸۱۲ ران / ۶۹۷٬۰۲۰ دقیقه |
| افراز ۶۹۷٬۰۲۰ | ۶۷۷٬۳۴۳ نامشخص pre-launch + ۳٬۳۹۲ تعطیلات رسمی + ۱۵٬۶۶۰ بستن عادی زنده + ۶۲۵ حل‌نشده زنده (۰ شکاف واقعی اثبات‌شده) |
| ۲۸۳ ماه | expected 8,387,194 / observed 8,382,309 / missing 4,885 در هر سمت |
| ماه‌های ناقص | ۱۲۷ = ۸۱ pre-launch + ۱ transition (۲۰۱۱-۰۴) + ۴۵ زنده (۴۰ recovery + ۵ closure-only) |
| تفکیک مفقودها | ۴٬۸۸۵ = ۴٬۱۸۳ پیش از launch + ۷۰۲ پس از launch (۳۹۰ active-session + ۲۳۵ closure-boundary + ۷۷ `EXPECTED_OPEN_MISSING_AT_SESSION_END`) |
| ماه گذار ۲۰۱۱-۰۴ | ۱ دقیقه مفقود = ۱ active-session پس از launch + ۰ پیش از launch؛ `INCOMPLETE_TRANSITION_REQUIRES_RECOVERY` |
| ۲۰۰۳–۲۰۱۱ | 3,519,715 ردیف/سمت، ۹۶ ماه تقویمی (۹۵ خالص pre + ۱ transition)، UNVERIFIED_PRE_LAUNCH |
| ژوئیه ۲۰۱۵ | ۱۷ ردیف در هر سمت، Volume=0 و OHLC غیرمسطح، `UNRESOLVED_VOLUME_SEMANTICS`؛ تعریف Volume طبق Dukascopy مستند شد و اختلاف Bid/Ask Volume خطا نیست |

## گزارش‌های مستقل
1. [اعتبارسنجی کامل OHLCV — ۵۶۶ فایل](01_ohlcv_validation.md)
2. [طبقه‌بندی ۸۱۲ شکاف — ۶۹۷٬۰۲۰ دقیقه](02_gap_classification_812.md)
3. [بررسی ۱۲۷ ماه ناقص و مدل DST](03_monthly_coverage_127.md)
4. [سابقه ۲۰۰۳ تا ۲۰۱۱](04_pre_2011_provenance.md)
5. [۱۷ ردیف Volume صفر ژوئیه ۲۰۱۵](05_volume_2015_07.md)
6. [گزارش قبل و بعد از اصلاح](06_before_after.md)
7. [اثبات SHA-256 عدم تغییر داده خام](07_raw_sha256_proof.md)
- [فهرست خطاها، هشدارها و موارد غیرقابل‌حل](errors_warnings_unresolved.md)
- [نتیجه اجرای CI و تست‌ها](08_ci_result.md)

## داده‌های خام نتایج (قابل بازتولید)
- پوشه: `reports/audits/xauusd_complete_archive_2026-12-17/data/`
  - `audit_run_summary.json`، `ohlcv_validation.json`، `ohlcv_file_results.csv`
  - `gap_classification.json`، `gaps_812.csv`، `gaps_all_1632.csv`
  - `session_end_expected_open_77.csv`، `live_gap_21_notice_review.json`، `live_gap_21_notice_review.csv`
  - `monthly_coverage.json`، `monthly_coverage.csv`، `session_model_review.json`
  - `pre_2011_provenance.json`، `volume_2015_07.json`
  - `raw_sha256_before_after.json`، `raw_sha256_proof.csv`
- کد: `scripts/audit_xauusd_complete_archive.py`؛ تست واحد: `tests/test_audit_xauusd_complete_archive.py`؛ تولید گزارش: `scripts/render_xauusd_complete_archive_reports.py`.
- فرمان بازتولید ممیزی:
  ```bash
  python3 scripts/audit_xauusd_complete_archive.py \
    --archive release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz \
    --out-dir reports/audits/xauusd_complete_archive_2026-12-17/data
  ```

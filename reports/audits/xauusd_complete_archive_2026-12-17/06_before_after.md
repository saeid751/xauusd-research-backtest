# ۶) گزارش قبل و بعد از اصلاح

## خلاصه
- **داده خام قبل و بعد یکی است**: SHA-256 آرشیو `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334` قبل و `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334` بعد؛ 570 فایل بررسی‌شده (۵۶۶ CSV + ۴ کنترل) همگی بدون تغییر؛ هیچ فایلی حذف/بازنویسی/اصلاح/جایگزین نشد و هیچ کندلی ساخته یا پر نشد.
- «اصلاح» در این مأموریت فقط در لایه اعتبارسنجی، مدل/شواهد، تست و گزارش است؛ داده خام عمداً تغییر نکرد.
- شاخه مستقل: `research/xauusd-complete-archive-audit-2026-12-17` (بدون ادغام در main).

## قبل (وضعیت ابزار و گزارش‌های موجود)
- کنترل‌کننده قبلی: `scripts/validate_existing_data.py` (SHA-256 در این شاخه `423d59bdc48086b93812079350d306928be79c927dba45f444bda162c1ae03eb`؛ در گزارش مبنای ۲۰۲۶-۱۲-۱۶ هش `a9545c46e02fd9e9056b048cbbe2e98705785b2dc250eae3b3aa64f5103c6b06`).
- محدودیت‌های مهم کنترل قبلی (بر اساس کد قبل):
  - فقط وجود ستون‌های `timestamp, open, high, low, close` را چک می‌کرد؛ ستون `volume` را نه الزامی می‌دانست و نه parse/اعتبارسنجی می‌کرد؛ هدر دقیق و تعداد ۶ فیلد را چک نمی‌کرد.
  - ردیف‌های نامعتبر OHLC را با `dropna` حذف می‌کرد و تنها NaN را می‌شمرد؛ NaN/Inf در Volume و منفی بودن Volume را بررسی نمی‌کرد؛ متناهی بودن کامل OHLCV را اثبات نمی‌کرد.
  - timestampها را قبل از بررسی مرتب می‌کرد (`sort_values`)؛ ترتیب غیرصعودی در فایل را تشخیص نمی‌داد؛ تکرار را بعد از concat می‌شمرد و `drop_duplicates(keep='last')` می‌کرد (ممکن بود ردیف تکراری را پنهان کند).
  - تراز دقیقه‌ای، داخل ماه بودن، و تعداد فیلد هر خط را بررسی نمی‌کرد.
  - Bid/Ask را فقط با نسبت تطابق ≥ ۹۹٫۹۹٪ و فقط روی `close` می‌سنجید؛ تطابق دقیق timestamp و منفی نبودن spread در هر چهار فیلد OHLC را تضمین نمی‌کرد.
  - گزارش‌های قبلی (۲۰۲۶-۱۲-۱۶) همین اعداد شکاف/ماه را داشتند: ۸۱۲ شکاف / ۶۹۷٬۰۲۰ دقیقه، ۱۲۷ ماه ناقص / ۴٬۸۸۵ دقیقه مفقود (منبع: `fix-xauusd-gap/reports/xauusd_gap_classification_2026-12-16.md` و `xauusd_full_archive_existing_data_audit_2026-12-16.json`).
- در نتیجه قبل از این ممیزی، «اعتبار کامل OHLCV» و «طبقه‌بندی مستند ۸۱۲ شکاف» اثبات نشده بود.

## بعد (این ممیزی)
- کد جدید: `scripts/audit_xauusd_complete_archive.py` — استخراج امن آرشیو به temp، هش قبل/بعد همه ۵۷۰ فایل، بررسی manifest/SHA256SUMS/README، اعتبارسنجی خط‌به‌خط سخت‌گیرانه OHLCV، تطبیق دقیق Bid/Ask در هر چهار فیلد، مدل سشن با DST تاریخی و شواهد تاریخ‌دار، افراز دقیقه‌ای ۸۱۲ شکاف، حسابداری پوشش ماهانه با تقسیم رژیم در timestamp دقیق launch (`2011-04-10T22:00:00Z`)، ماه مختلط `LAUNCH_TRANSITION` برای ۲۰۱۱-۰۴، محاسبه جمع pre/post از timestamp و cause واقعی، و گزارش‌های تخصصی.
- تست جدید: `tests/test_audit_xauusd_complete_archive.py` — ۲۵ تست واحد (همه PASS؛ شامل ۶ تست regression مرز launch آوریل ۲۰۱۱ و ۲ تست regression کشف ۷۷ دقیقه انتهای سشن).
- فایل شاهد جدید: `data/calendar/xauusd_documented_overrides_2026-12-16.json` (۳۲ ورودی، SHA-256 `4f9f659c5956408e666b528895b942cad4bf1838879a65b026504ae47354f9d3`)، کپی‌شده از شاخه fix؛ `market_sessions.py` و `validate_existing_data.py` دست‌نخورده ماندند.
- نتایج بعد:
| شاخص | قبل (گزارش مبنا) | بعد (این ممیزی) |
|---|---|---|
| اعتبارسنجی OHLCV کامل ۵۶۶ فایل | اثبات نشده / پوشش ناقص | **PASS** — 20,729,298 ردیف، 0 خطا، همه ۱۷ کنترل PASS |
| خطای ساختاری OHLCV | فقط NaN/هندسه به‌شکل محدود | finite/مثبت/هندسه/Volume≥۰/تکرار/ترتیب/دقیقه/بازه ماه/هدر: همگی صفر خطا |
| تطبیق Bid/Ask | نسبت ≥۹۹٫۹۹٪ روی close | تطابق دقیق ۱۰٬۳۶۴٬۶۴۹ ردیف در ۲۸۳ ماه؛ ۰ spread منفی در ۴ فیلد؛ ۰ zero close spread |
| کل شکاف‌ها | — | ۱٬۶۳۲ ران / ۲٬۰۳۵٬۱۹۰ دقیقه |
| شکاف‌های حل‌نشده | ۸۱۲ ران / ۶۹۷٬۰۲۰ دقیقه | ۸۱۲ ران / ۶۹۷٬۰۲۰ دقیقه (مطابق) + افراز دقیق: ۶۷۷٬۳۴۳ نامشخص pre-launch + ۳٬۳۹۲ تعطیلات رسمی + ۱۵٬۶۶۰ بستن عادی + ۶۲۵ حل‌نشده زنده |
| ماه‌های ناقص | ۱۲۷ ماه / ۴٬۸۸۵ دقیقه | ۱۲۷ ماه / ۴٬۸۸۵ دقیقه (مطابق) = ۸۱ pre-launch (۴٬۱۸۳ دقیقه) + ۱ transition ماه ۲۰۱۱-۰۴ (۱ دقیقه active پس از launch) + ۴۵ زنده (۷۰۱ دقیقه = ۴۰ recovery + ۵ closure-only)؛ جمع post-launch ۷۰۲ دقیقه = ۳۹۰ active + ۲۳۵ closure-boundary + ۷۷ `EXPECTED_OPEN_MISSING_AT_SESSION_END` |
| سابقه ۲۰۰۳–۲۰۱۱ | بدون سند، qualification | صریحاً **UNVERIFIED_PRE_LAUNCH** (۹۶ ماه تقویمی = ۹۵ خالص pre + ۱ transition، ۱۹۲ فایل، ۳٬۵۱۹٬۷۱۵ ردیف/سمت) |
| ۱۷ ردیف Volume صفر ژوئیه ۲۰۱۵ | ثبت‌شده به‌عنوان محدودیت | ۱۷+۱۷ ردیف مستند، **UNRESOLVED_VOLUME_SEMANTICS**، داده خام بدون تغییر |
| SHA-256 آرشیو | `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334` | `7365ead44c81953c71b2b041adde4ffa67b399708cad836dc97512fcbcd43334` (یکسان) |
| آمادگی مرحله بعد | BLOCKED | **آمادگی کامل اعلام نمی‌شود**: structural_integrity=PASS، temporal=BLOCKED، prelaunch=UNVERIFIED، volume=WARNING |

## فایل‌های تغییرکرده/جدید در شاخه
- `scripts/audit_xauusd_complete_archive.py` (جدید)
- `scripts/render_xauusd_complete_archive_reports.py` (جدید، تولید گزارش‌ها)
- `tests/test_audit_xauusd_complete_archive.py` (جدید)
- `data/calendar/xauusd_documented_overrides_2026-12-16.json` (جدید، کپی شاهد از شاخه fix)
- `reports/audits/xauusd_complete_archive_2026-12-17/**` (جدید)
- هیچ فایل داده خام، آرشیو، Release یا `market_sessions.py` تغییر نکرد.

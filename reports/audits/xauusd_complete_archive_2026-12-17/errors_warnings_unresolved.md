# فهرست خطاهای قطعی، هشدارها و موارد غیرقابل‌حل

## ۱) خطاهای قطعی (FAIL)
- **هیچ خطای ساختاری در ۵۶۶ فایل پیدا نشد**: `validation_error_total = 0`؛ همه ۱۷ کنترل جدول `01_ohlcv_validation.md` PASS.
- خطاهای قطعی داده/کنترل‌های شکست‌خورده: **۰**.
- توجه: «خطای ساختاری صفر» به معنای «آماده بک‌تست» نیست؛ موانع زیر temporal/سندی هستند، نه خطای فرمت.

## ۲) هشدارها
1. **۱۷+۱۷ ردیف Volume صفر با OHLC غیرمسطح در ۲۰۱۵-۰۷-۲۰ ۰۹:۱۶–۰۹:۳۲ UTC** در BID و ASK؛ `UNRESOLVED_VOLUME_SEMANTICS`؛ مقدار خام حفظ شد (جزئیات: `05_volume_2015_07.md`).
2. **24,817 ردیف BID و 24,209 ردیف ASK با OHLC مسطح و Volume مثبت**؛ در قواعد OHLCV خطا نیستند ولی قرارداد Volume با سند تأیید نشده است.
3. **اختلاف Volume بین BID و ASK در 7,801,683 ردیف**؛ طبق FAQ رسمی Dukascopy، Volume مجموع حجم‌های Best Bid یا Best Ask است (نه executed trade volume)؛ دو سمت دفتر سفارش‌اند، بنابراین این اختلاف خطا نیست.
4. **۸۱۲ شکاف حل‌نشده مدل زنده / ۶۹۷٬۰۲۰ دقیقه**: ۶۷۷٬۳۴۳ دقیقه پیش از launch بدون سند و ۱۹٬۶۷۷ دقیقه در دوره زنده که ۶۲۵ دقیقه آن خارج از بستن مستند/مدل است (۲۱ ران). این ۶۲۵ دقیقه «احتمال شکاف استخراج» است ولی «شکاف واقعی از منبع» اثبات نشده — ماهیت واقعی نامشخص است.
5. **۷۷ دقیقه expected-open در ۷۷ ران پذیرفته‌شده مدل (۱۶:۵۹ نیویورک، آخرین دقیقه پیش از ۱۷:۰۰)** که تلورانس ۲ دقیقه‌ای آن‌ها را به‌عنوان بستن پذیرفته بود؛ اکنون با وضعیت مستقل `EXPECTED_OPEN_MISSING_AT_SESSION_END` و احتمال شکاف داده (`possible_data_gap=true`) ثبت شده و در reconcile ۴٬۸۸۵ بدون دوباره‌شماری منظور است.
6. **پروفایل pre-2011 با مدل زنده یکسان نیست** (یکشنبه‌های ناقص، حفره‌های روزانه ۲۳:xx)؛ ماه‌های «کامل تحت مدل» pre-launch هم تأییدشده نیستند.

## ۳) موارد غیرقابل‌حل / مسدودکننده با دلیل و مدرک
1. **۱۲۷ ماه ناقص، ۴٬۸۸۵ دقیقه expected-open مفقود در هر سمت (۶۳۶ ران)**:
   - ۸۱ ماه خالص پیش از launch، ۴٬۱۸۳ دقیقه (UNVERIFIED؛ همه timestampهای پیش از launch).
   - ۱ ماه گذار `2011-04`، ۱ دقیقه پس از launch = ۱ دقیقه active-session در `2011-04-21T23:59:00Z`؛ فاز پیش از launch این ماه ۰ دقیقه مفقود دارد؛ وضعیت `INCOMPLETE_TRANSITION_REQUIRES_RECOVERY`.
   - ۴۵ ماه دوره زنده پس از گذار، ۷۰۱ دقیقه = ۳۹۰ دقیقه active-session + ۲۳۵ دقیقه مرز بستن مستند + ۷۷ دقیقه `EXPECTED_OPEN_MISSING_AT_SESSION_END`؛ شامل ۴۰ ماه نیازمند recovery و ۵ ماه فقط closure-boundary.
   - جمع post-launch (گذار + زنده): ۷۰۲ دقیقه = ۳۹۰ active-session + ۲۳۵ closure-boundary + ۷۷ `EXPECTED_OPEN_MISSING_AT_SESSION_END`؛ جمع کل: ۴٬۱۸۳ + ۷۰۲ = ۴٬۸۸۵ دقیقه.
   - دانلود مجدد/پرکردن مجاز نیست؛ رفع نیاز به داده/سند جدید دارد.
2. **۶۷۷٬۳۴۳ دقیقه شکاف پیش از launch در ۷۹۱ ران** (۴۱۴ ران آخر هفته = ۶۷۵٬۸۰۰ دقیقه؛ ۳۷۷ ران حفره داخل روز = ۱٬۵۴۳ دقیقه): بدون سند رسمی pre-2011، نه تعطیلی قابل اثبات است نه شکاف واقعی؛ **UNVERIFIED**.
3. **۶۲۵ دقیقه حل‌نشده در ۲۱ ران دوره زنده**: ۳۹۰ دقیقه active-session + ۲۳۵ دقیقه مرز بستن مستند طبق تفکیک ماهانه؛ بازبینی اطلاعیه‌های رسمی Dukascopy هیچ تعطیلی منطبق جدیدی برای این ۲۱ بازه پیدا نکرد، بنابراین همه **UNRESOLVED** می‌مانند (نه REAL_DATA_GAP قطعی).
4. **سابقه ۲۰۰۳–۲۰۱۱ (۹۶ ماه تقویمی = ۹۵ خالص pre-launch + ۱ ماه گذار ۲۰۱۱-۰۴، ۱۹۲ فایل، ۳٬۵۱۹٬۷۱۵ ردیف/سمت)**: منشأ فقط ادعای manifest است؛ ساعات/تعطیلات تاریخی سند معتبر ندارند؛ وضعیت **UNVERIFIED_PRE_LAUNCH**.
5. **۱۷+۱۷ ردیف Volume صفر ژوئیه ۲۰۱۵**: تعریف Volume طبق Dukascopy روشن است (حجم Best Bid/Best Ask، نه executed trade volume)، اما منشأ صفر بودن Volume همراه با OHLC غیرمسطح در این ۱۷ ردیف نامشخص است؛ مقدار خام تغییر نکرد؛ **UNRESOLVED_VOLUME_SEMANTICS**.
6. **عدم امکان اثبات شکاف واقعی/استخراج** برای شکاف‌های حل‌نشده به‌دلیل نبود داده tick و سند ارائه‌دهنده.

## ۴) وضعیت آمادگی
- `structural_integrity`: **PASS**
- `full_temporal_completeness`: **BLOCKED**
- `prelaunch_provenance`: **UNVERIFIED_PRE_LAUNCH**
- `volume_semantics`: **WARNING_UNRESOLVED_2015_07**
- `volume_definition`: **DOCUMENTED_BEST_BID_BEST_ASK_QUOTE_VOLUME**
- `volume_warning_affects_price_only_readiness`: **false**
- `archive_ready_for_full_research_and_backtest`: **false**
- `price_only_ready`: **false**
- `volume_dependent_ready`: **false**
- موانع مستقل price-only: Temporal completeness remains BLOCKED by unresolved gaps and 4,885 expected-open missing minutes in 127 incomplete months.؛ Pre-2011 session/provenance remains UNVERIFIED_PRE_LAUNCH.
- موانع مستقل volume-dependent: All price-only blockers apply.؛ Volume in the Best Bid/Best Ask feed is documented as quote-side volume, not executed trade volume; 17 BID + 17 ASK zero-volume non-flat rows in 2015-07 remain UNRESOLVED_VOLUME_SEMANTICS.

**نتیجه نهایی: آرشیو از نظر ساختار فایل‌ها و اعتبار OHLCV سالم است، اما بک‌تست شروع نمی‌شود تا زمانی که شکاف‌های زمانی حل یا با سند معتبر تعیین تکلیف شوند؛ price-only و volume-dependent جداگانه ارزیابی شده‌اند و هر دو آماده نیستند.**

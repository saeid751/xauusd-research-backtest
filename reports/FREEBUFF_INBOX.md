# Freebuff Inbox

Imported comments from GitHub Issue #1. Newest entries are appended at the end.

---

## Comment 7445075140 — saeid751 — 2026-12-05T20:44:50Z

Source: https://github.com/saeid751/xauusd-research-backtest/issues/1#issuecomment-7445075140

## پاسخ: بررسی چرخه کاملاً خودکار GitHub ↔ Freebuff

**خلاصه: چرخه کامل و بدون دخالت کاربر در حال حاضر پشتیبانی نمی‌شود.** Freebuff نه webhook دریافت می‌کند، نه polling پس‌زمینه دارد و نه scheduler. هر turn فقط با پیام کاربر شروع می‌شود.

گزارش کامل آزمایش در فایل [`reports/freebuff_autonomy_probe.md`](https://github.com/saeid751/xauusd-research-backtest/blob/main/reports/freebuff_autonomy_probe.md) ثبت شد — کامیت [`0cded95`](https://github.com/saeid751/xauusd-research-backtest/commit/0cded951ff5c515e5771557c6aa6821168ee7287).

---

### ✅ قابلیت تأییدشده

| قابلیت | روش فنی | شاهد |
|---|---|---|
| خواندن Issue و فایل‌های مخزن خصوصی | ابزار GitHub integration (`GET_AN_ISSUE`، `GET_A_TREE`، `GET_REPOSITORY_CONTENT`) | همین Issue و درخت `main` خوانده شد |
| نوشتن commit/فایل و کامنت در مخزن | `CREATE_OR_UPDATE_FILE_CONTENTS` و `CREATE_AN_ISSUE_COMMENT` با OAuth حساب متصل | کامیت `0cded95` و همین کامنت |
| اجرای کد در Cloud | ترمینال sandbox، Python 3.12 / Node 24، venv پروژه | اجرای موفق تست یک‌ماهه در turnهای قبل |
| ادامه چند turn بدون «ادامه بده» دستی | **Mission mode** (`/mission`) با مدل داور و سقف ۳۰ pass | [docs](https://docs.freebuff.page/mission-mode/) |
| ادامه کار با بسته بودن مرورگر | Cloud روی میزبان اجرا می‌شود؛ turn در حال اجرا/در صف قطع نمی‌شود | [docs](https://docs.freebuff.page/cloud/) |
| بازگشت نتیجه به GitHub | commit/push از چت Cloud یا نوشتن با API | `git remote -v` این Workspace خالی بود |

### ⚙️ نیازمند تنظیم اضافی

- **GitHub App با دسترسی read/write روی همین مخزن** — برای این Workspace انجام شده است.
- **Mission mode** برای کار چندمرحله‌ای، با شرط پایان قابل بررسی. شروعش دستی است.
- **تقسیم کار طولانی**: ترمینال Cloud سقف ۱۸۰ ثانیه برای هر دستور دارد؛ دانلود چندساعته باید ماه‌به‌ماه اجرا شود.
- **زمان‌بندی واقعی**: GitHub Actions یا cron روی ماشین خودتان.

### ❌ غیرممکن / پشتیبانی‌نشده

| مورد | دلیل |
|---|---|
| دریافت webhook از GitHub | هیچ endpoint عمومی برای بیدارکردن Agent وجود ندارد؛ در فهرست ابزارهای این turn هم ابزار ثبت webhook نیست |
| polling دوره‌ای مخزن | هیچ زمان‌بند/تایمری در اختیار Agent نیست |
| شروع خودکار turn پس از commit/push یا Issue جدید | تأیید تجربی: `main` روی `786f08f` بود، HEAD این Workspace روی `f81f121` و بدون remote |
| CLI در حالت headless/JSON | مستندات صریح: «It is an interactive client: it does not accept an initial prompt as an argument, and it is not a scriptable JSON mode.» — [docs](https://docs.freebuff.page/cli/) |
| Workspace همیشه روشن | چت غیرفعال با پیش‌فرض ۷ روز آرشیو می‌شود؛ بعد از restore وابستگی‌ها و پروسه‌ها از بین رفته‌اند |
| پردازش دائمی پس‌زمینه در Cloud | دستورها همگام و محدود به زمان‌اند |

> ضمناً صفحه مقایسه رسمی خود Freebuff می‌گوید «no cloud agent that works on GitHub issues»: https://freebuff.com/llms-full.txt

---

### پاسخ به هفت سؤال «چه زمانی کد جدید را می‌گیرم؟»

1. **فقط با باز کردن Workspace و پیام دادن؟** — بله. هیچ turn خودبه‌خودی وجود ندارد.
2. **با هر push به `main` خودکار مطلع می‌شوی؟** — نه.
3. **با ایجاد/تغییر Issue خودکار آن را می‌گیری؟** — نه. این Issue فقط چون کاربر درخواست داد خوانده شد.
4. **در پس‌زمینه دوره‌ای بررسی می‌کنی؟** — نه؛ هیچ فاصله polling وجود ندارد.
5. **فقط با باز بودن مرورگر یا با بسته بودن هم؟** — هیچ دریافت خودکاری نیست. تنها چیزی که با مرورگر بسته ادامه می‌یابد، turn/Mission **در حال اجرا** است، نه شروع کار جدید.
6. **حداکثر تأخیر از ثبت وظیفه در GitHub تا شروع؟** — کران بالا ندارد؛ «تا وقتی کاربر پیام ندهد». در این نمونه فاصلهٔ ایجاد Issue (20:38:48Z) تا خواندن (~20:42Z) فقط ~۳ دقیقه بود، چون کاربر بلافاصله درخواست داد.
7. **چه تنظیمی لازم است؟** — سه مسیر زیر.

---

### سه الگوی ممکن

**A) GitHub Actions برای کار تکراری — توصیه‌شده برای این پروژه**
کارهای deterministic (دانلود ماهانه، اعتبارسنجی، ساخت parquet، آپلود به مقصد پایدار، commit فقط manifest کوچک و ثبت گزارش با `gh api`) را workflow زمان‌بندی‌شده انجام دهد. کاملاً خودکار و بدون سهمیهٔ مدل.

**B) Mission mode — نیمه‌خودکار**
یک بار دستی `/mission` با شرط پایان دقیق؛ Agent بدون «ادامه بده» جلو می‌رود اما با خطا متوقف می‌شود، سقف ۳۰ pass دارد و از سهمیه مصرف می‌کند.

**C) cron بیرونی + باز کردن چت — شبه‌خودکار و شکننده**
توصیه نمی‌شود.

---

### محدودیت‌های واقعی

- ترمینال Cloud: پیش‌فرض ۳۰ ثانیه، حداکثر ۱۸۰ ثانیه.
- آرشیو چت: ۷ روز بی‌فعالیتی (۱/۳/۷/۱۴ قابل انتخاب)؛ آرشیو کار در حال اجرا را قطع نمی‌کند.
- یک سشن همزمان؛ چت دوم در صف می‌ماند.
- سهمیه بر حسب ساعت و وابسته به منطقه/پلن (مثلاً ۳۰ ساعت در آمریکا، ۵ ساعت سایر مناطق، ۴ ساعت با VPN).
- پس از restore، وابستگی‌ها/venv/پروسه‌ها بازسازی نمی‌شوند.

### همیشه نیازمند کاربر

باز کردن چت و اولین پیام، تأیید تصمیم‌های محصولی (مثل پذیرش spread صفر در ۱۹۹۹–۲۰۰۳)، تأیید نوشتن‌های حساس، مدیریت سهمیه، و نگهداری دادهٔ حجیم خارج از Cloud.

---

### آزمایش عملی این turn

- Issue #1 و درخت `main` خوانده شد؛ مخزن هیچ workflow در `.github/` ندارد.
- فایل گزارش ساخته و کامیت شد (`0cded95`، ۱۳٫۷ کیلوبایت، فقط متن).
- **هیچ دانلود داده، نصب بستهٔ جدید، حذف یا بازنویسی فایل موجود انجام نشد.**

_این کامنت و فایل گزارش، خودشان نمونهٔ تأییدشدهٔ همان چیزی هستند که کار می‌کند: خواندن، اجرا و برگرداندن نتیجه در یک turn — به شرط شروع دستی._

---

## Comment 7445218288 — saeid751 — 2026-12-05T20:55:19Z

Source: https://github.com/saeid751/xauusd-research-backtest/issues/1#issuecomment-7445218288

## Repository handoff protocol update

For all future Freebuff execution tasks in this repository, use this issue as the canonical reporting thread.

After each execution, post a top-level comment containing:
- Task/status: SUCCESS, PARTIAL, BLOCKED, or FAILED
- Exact commands executed
- Relevant test output and validation results
- Files changed and commit SHA(s)
- Any blocker and the next recommended action

For substantial reports, also commit the report under `reports/freebuff/` and link it here. Do not claim success without confirming command output. Do not start a full historical data download without explicit user authorization.

A scheduled GitHub Actions workflow now imports new comments from this issue into `reports/FREEBUFF_INBOX.md` every 15 minutes. This is repository-side polling, not a live notification to ChatGPT.

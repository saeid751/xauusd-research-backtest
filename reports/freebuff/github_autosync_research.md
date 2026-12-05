# گزارش تحقیق: دریافت خودکار اصلاحات GitHub توسط Freebuff

- **زمان اجرا:** 2026-12-05، حدود 21:05–21:10 UTC
- **سطح اجرا:** Freebuff Cloud (Build mode)، Workspace همین چت
- **مخزن:** `saeid751/xauusd-research-backtest` (خصوصی) — `main` در زمان بررسی: `b712b5338c974ca4fc3784c61421e1617ae27e3f`
- **مرجع:** Issue #1، کامنت 7445335954 («تحقیق تکمیلی: دریافت خودکار اصلاحات GitHub»)
- **روش تشخیص این درخواست:** کاربر متن را در چت Freebuff فرستاد؛ خود Issue/کامنت هیچ اجرایی را آغاز نکرد. سپس Issue و کامنت‌ها با GitHub integration خوانده شد.
- **محدوده:** فقط تحقیق و آزمایش محدود. هیچ دانلود داده، نصب بسته، حذف یا تغییر کد استخراج انجام نشد.

## خلاصه اجرایی

پاسخ کوتاه به پرسش اصلی: **نه.** Freebuff Cloud/Workspace هیچ Auto-sync، Watch repository، Poll GitHub یا Scheduled agent ندارد و نمی‌توان آن را طوری تنظیم کرد که هر ۳۰ دقیقه خودش `main`، Issue #1 و کامنت‌های جدید را بررسی کند و پس از تغییرات ChatGPT اجرای جدید شروع کند. هر turn فقط با پیام کاربر آغاز می‌شود.

آنچه **هست** و کار می‌کند: یک workflow در خود مخزن (`.github/workflows/freebuff-inbox.yml`) که هر ۳۰ دقیقه کامنت‌های Issue #1 را در `reports/FREEBUFF_INBOX.md` وارد می‌کند. این polling سمت GitHub است، نه سمت Freebuff؛ و در زمان نوشتن این گزارش هنوز هیچ اجرای زمان‌بندی‌شده‌ای از آن ثبت نشده بود (بخش ۸).

## پیش‌فرض‌های بررسی‌شده در مستندات رسمی

| جستجو | نتیجه در مستندات |
|---|---|
| Auto-sync / Watch repository / Check for updates (مخزن) | وجود ندارد. تنها «Check for updates» مستند، به‌روزرسانی خود اپ Desktop است (هر ۲ ساعت) — [Desktop](https://docs.freebuff.page/desktop/) |
| Poll GitHub / Scheduled task / Background agent | وجود ندارد. «Nothing on the page fetches, schedules or executes… The page never polls» — [Dashboards](https://docs.freebuff.page/dashboards/) . دربارهٔ integrationها: «They do not make the agent a background service: a turn has to be running for it to act» — [Integrations](https://docs.freebuff.page/integrations/) |
| GitHub issue automation | وجود ندارد. «There is no cloud agent that works on GitHub issues or reviews pull requests on GitHub» و «Background agents. Nothing keeps working on a schedule while you are away» — [freebuff.com/llms-full.txt](https://freebuff.com/llms-full.txt) |
| webhook / API / trigger برای شروع turn | هیچ endpoint عمومی مستند نشده. هیچ ابزاری برای ثبت webhook در فهرست ابزارهای Agent نیست |
| CLI headless | «It is an interactive client: it does not accept an initial prompt as an argument, and it is not a scriptable JSON mode.» — [CLI](https://docs.freebuff.page/cli/) |
| MCP | ابزار اضافه می‌کند، اما فقط داخل یک turn در حال اجرا — [MCP servers](https://docs.freebuff.page/mcp-servers/) |

## پاسخ به هشت پرسش

### ۱) تنظیم Auto-sync / Watch / Poll / Scheduled / Background agent؟

**هیچ‌کدام وجود ندارد.** فهرست کامل ۴۳ صفحهٔ مستندات (`https://docs.freebuff.page/api/docs.json`) هیچ صفحه‌ای دربارهٔ automation، trigger یا webhook ندارد. تنها زمان‌بند موجود در محصول، «Refresh» داشبوردهاست که دادهٔ یک dataset را دوباره می‌کشد و صریحاً «صفحه هرگز poll نمی‌کند» و اجرای Agent را شروع نمی‌کند.

### ۲) بررسی هر ۳۰ دقیقهٔ `main`، Issue #1، کامنت‌ها و فایل‌های تغییرکرده؟

**سمت Freebuff: نه.** هیچ تایمر، cron یا حلقهٔ پس‌زمینه‌ای در اختیار Agent نیست؛ turn بعدی وجود ندارد تا کاربر پیام ندهد.

**سمت مخزن: بله، از قبل ساخته شده.** workflow موجود:
- `on.schedule.cron: "*/30 * * * *"` (هر ۳۰ دقیقه) + `workflow_dispatch` + push روی خود فایل workflow
- کامنت‌های Issue #1 را با API می‌خواند، `reports/FREEBUFF_INBOX.md` را می‌سازد/به‌روز می‌کند و `reports/freebuff-inbox-state.json` را برای جلوگیری از تکرار نگه می‌دارد
- نتیجه را کامیت و push می‌کند

ناهمخوانی مستنداتی: کامنت 7445218288 می‌گوید «every 15 minutes»، اما cron واقعی `*/30` و پیام کامیت `ci: poll Freebuff inbox every 30 minutes` است. مقدار مؤثر **۳۰ دقیقه** است. [`docs/FREEBUFF_INBOX_PROTOCOL.md`](https://github.com/saeid751/xauusd-research-backtest/blob/main/docs/FREEBUFF_INBOX_PROTOCOL.md) هم همین را تکرار می‌کند.

### ۳) آیا GitHub App متصل می‌تواند با `push` / `issue_comment` / `issues` اجرای Agent را شروع کند؟

**نه.** GitHub App فقط به Agent ابزار خواندن/نوشتن می‌دهد و آن ابزارها هم فقط داخل یک turn در حال اجرا قابل فراخوانی‌اند. App هیچ مسیر «بیدارکردن turn» ندارد و در رابط کاربری هم گزینه‌ای برای رویدادمحور کردن اجرا وجود ندارد؛ مسیر تنظیمات فقط: Settings → Connections → GitHub (Desktop) یا دکمهٔ GitHub در هدر پروژه (Cloud) → انتخاب مخزن — [Git and deploy](https://docs.freebuff.page/git-and-deploy/).

شاهد تجربی مستقیم: در همین بازه ۶ کامیت روی `main` ثبت شد (`3e4b3f2`, `56e157a`, `dfe3470`, `c04778b`, `f5bac91`, `b712b53`) و هیچ‌کدام هیچ اجرایی در این Workspace ایجاد نکرد.

### ۴) endpoint رسمی webhook / API / MCP / trigger / scheduled agent / GitHub Actions؟

- **webhook/API برای شروع اجرا:** مستند نشده و در دسترس نیست. توکن یا endpoint فرضی نساختم.
- **MCP:** فقط افزودن ابزار به turn؛ محرک نیست.
- **GitHub Actions:** می‌تواند کار deterministic انجام دهد، اما Agent را فراخوانی نمی‌کند (بخش ۶).
- **نکتهٔ نامشخص (نه قابلیت):** در مخزن کد خود Freebuff یک receiver برای `POST /github/webhook` با پردازش رویدادهای `push`/`installation`/`pull_request` و صف `freebuff-jobs` دیده می‌شود ([github-backend.ts](https://github.com/CodebuffAI/freebuff/blob/main/common/src/constants/github-backend.ts)). این زیرساخت داخلی و مستندنشده است و در مستندات هیچ راهی برای وصل‌کردن مخزن یا ساخت job از آن معرفی نشده؛ بنابراین به‌عنوان قابلیت قابل استفاده حساب نمی‌شود و روی آن برنامه‌ریزی نکنید.

### ۵) تشخیص commit جدید، fetch/pull و بررسی بدون دخالت کاربر؟

**نه.** Cloud روی یک «copy» از پروژه کار می‌کند، نه یک clone متصل به remote: «Every Cloud chat has its own working copy… Push when a result should be shared» — [Cloud workspaces](https://docs.freebuff.page/cloud/).

اندازه‌گیری همین turn در Workspace:

```
$ git remote -v        → (خالی، ۰ remote)
$ git rev-parse HEAD   → f81f121cb8d4dea9e73eb32ac8eb87cd7f3821d6
$ git branch --show-current → freebuff/e90a57446521aeeeef0bf316
$ ls .github          → No such file or directory
$ ls reports          → data_quality, freebuff_autonomy_probe.md   (بدون FREEBUFF_INBOX.md)
```

یعنی حتی فایل workflow، فایل inbox و پروتکل handout که ساعت 20:55–20:58 روی `main` کامیت شده‌اند، به این Workspace نرسیده‌اند. دریافت هنگام restore یا با درخواست صریح کاربر رخ می‌دهد، نه با push.

### ۶) استفاده از GitHub Actions یا سرویس زمان‌بندی‌شده برای فراخوانی Freebuff؟

Actions می‌تواند **زمان‌بندی** کند و کار deterministic انجام دهد (همان workflow موجود)، اما **Agent را اجرا نمی‌کند**، چون هیچ API مستند و مجاز برای شروع یک turn وجود ندارد و CLI هم headless نیست. تنها راه‌های غیرمستند (اتوماسیون مرورگر یا تایپ در CLI) شکننده، خلاف سیاست و توصیه‌نشده‌اند.

### ۷) آیا تنظیمات/مجوزهای این Workspace مانع است؟ تفاوت Cloud/Desktop/CLI

مانع اصلی مجوز نیست؛ معماری است:

| مورد | Freebuff Cloud | Desktop | CLI |
|---|---|---|---|
| مخزن | copy مستقل، بدون remote | پوشهٔ محلی، remote خودتان | همان پوشهٔ محلی |
| دریافت تغییرات | فقط با restore/درخواست | `git pull` دستی | `git pull` دستی |
| شروع اجرا | فقط پیام کاربر | فقط پیام کاربر | فقط پیام کاربر |
| پس‌زمینه | دستور همگام، حداکثر ۱۸۰ ثانیه | پروسهٔ پس‌زمینه ممکن | پروسهٔ پس‌زمینه ممکن |
| زمان‌بندی Agent | ندارد | ندارد | ندارد (interactive) |
| آرشیو/ماندگاری | ۷ روز بی‌فعالیتی (۱/۳/۷/۱۴) | — | — |

منابع: [Cloud](https://docs.freebuff.page/cloud/) · [Desktop](https://docs.freebuff.page/desktop/) · [CLI](https://docs.freebuff.page/cli/) · [Working with the agent](https://docs.freebuff.page/working-with-the-agent/)

### ۸) آزمایش کم‌خطر و قابل‌تکرار + نتیجهٔ آزمایش امروز

**پروتکل پیشنهادی (فقط یک فایل کوچک):**
1. ChatGPT یک فایل نشانه‌دار می‌سازد: `reports/freebuff/AUTOSYNC_PROBE.md` با یک `probe_id` تصادفی و زمان UTC.
2. بدون هیچ پیام جدیدی به Freebuff، ۳۰ تا ۶۰ دقیقه صبر کنید.
3. اگر Freebuff واقعاً خودکار است، باید `probe_id` را در پاسخ بعدی (بدون اینکه به او بگویید) نام ببرد. در غیر این صورت، اولین پیام بعدی شما همان‌جا آزمایش را شروع می‌کند.
4. برای سنجش سمت مخزن: در تب Actions ببینید آیا اجرایی با `event: schedule` ثبت شده است.

**نتیجهٔ آزمایش امروز (اجرا شد):**
- `git remote -v` → خالی؛ `.github/` و `reports/FREEBUFF_INBOX.md` در Workspace وجود ندارند؛ HEAD روی `f81f121` در حالی که `main` روی `b712b53` است ← push هیچ چیزی را منتقل نکرد.
- workflow runs مخزن: `total_count = 2`، هر دو با `event: push` و `conclusion: success` (20:57 و 20:58 UTC).
- `event: schedule` → `total_count = 0` در ساعت ~21:08 UTC، هرچند cron باید ساعت 21:00 اجرا می‌شد. اجرای زمان‌بندی‌شدهٔ GitHub Actions معمولاً با تأخیر چند دقیقه‌ای شروع می‌شود؛ پس تا این لحظه **polling سمت مخزن هنوز در حالت زمان‌بندی اثبات نشده است** و فقط با push تست شده.

## معماری عملی پیشنهادی (تنها مسیر پایدار)

1. **کار deterministic را به Actions بدهید** (همان الگو که شروع شده): دانلود ماهانه، اعتبارسنجی، ساخت parquet، آپلود به مقصد پایدار، کامیت فقط manifest/گزارش کوچک.
2. **دریافت را در شروع هر turn بگذارید، نه در پس‌زمینه:** یک preflight کوچک و ثابت (۳ فراخوانی): خواندن `reports/FREEBUFF_INBOX.md`، خواندن `reports/freebuff-inbox-state.json`، و مقایسهٔ SHA شاخه. این کار «هر بار باید بگویم برو GitHub را بخوان» را حذف می‌کند و به یک پیام کوتاه («طبق inbox ادامه بده») کاهش می‌دهد.
3. **صف کار در مخزن:** Actions می‌تواند کامنت‌های دارای برچسب/کلیدواژهٔ مشخص (مثل `TASK:`) را در یک فایل `reports/freebuff/TASK_QUEUE.md` جمع کند؛ Agent در شروع turn فقط همان یک فایل را می‌خواند.
4. **پذیرش محدودیت:** هیچ تنظیمی وجود ندارد که turn را بدون پیام کاربر شروع کند. حداقل تأخیر = «تا اولین پیام بعدی»؛ هیچ کران بالایی قابل تضمین نیست.

## دستورها و فراخوانی‌های اجراشده در این بررسی

```
ls -la .github ; ls reports ; git remote -v ; git rev-parse HEAD ; git branch --show-current ; sha256sum README.md
curl -fsSL https://docs.freebuff.page/api/docs.json -o fb-docs.json   (۳۰۰٬۴۵۸ بایت، ۴۳ صفحه؛ جستجوی کلیدواژه)
curl -fsSL https://freebuff.com/llms-full.txt -o llms.txt              (۹۱۷٬۶۱۷ بایت؛ تأیید نبود cloud agent برای GitHub issues)
GitHub API: LIST_ISSUE_COMMENTS(issue 1), GET_AN_ISSUE(1), GET_A_TREE(main, recursive),
GET_A_BRANCH(main), GET_REPOSITORY_CONTENT(.github/workflows/freebuff-inbox.yml,
docs/FREEBUFF_INBOX_PROTOCOL.md, reports/FREEBUFF_INBOX.md),
LIST_WORKFLOW_RUNS_FOR_A_WORKFLOW(freebuff-inbox.yml, event=schedule و بدون فیلتر), LIST_COMMITS(main)
```

## محدودیت‌های این گزارش

- مستندات Freebuff ممکن است تغییر کند؛ این گزارش وضعیت ۲۰۲۶-۱۲-۰۵ است.
- دربارهٔ webhook داخلی Freebuff هیچ مستند رسمی وجود ندارد؛ نتیجه‌گیری روی آن بنا نشده است.
- اجرای زمان‌بندی‌شدهٔ workflow تا پایان این بررسی مشاهده نشد؛ باید در ۲۴ ساعت آینده یک‌بار در تب Actions تأیید شود.

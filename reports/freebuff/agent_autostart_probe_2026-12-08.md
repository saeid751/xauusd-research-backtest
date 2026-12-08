# بررسی امکان شروع خودکار Agent — Issue #1

## فراداده اجرا

| مورد | مقدار |
|---|---|
| زمان اجرا (UTC) | 2026-12-08T20:14–20:20 |
| مخزن | `saeid751/xauusd-research-backtest` (خصوصی) |
| Issue | #1 |
| شاخه | `backtest/march-2026-sma-test` |
| سطح اجرا | Freebuff Cloud (Build) |
| حساب متصل | GitHub — `saeid751` (`github_seton-drome`) |

---

## ۱) خواندن Issue #1 و وضعیت آخرین کامنت‌ها

Issue #1 دارای **۱۹ کامنت** است (آخرین: `7529794159`، تاریخ `2026-12-08T20:11:55Z`).

آخرین کامنت‌ها:
- `7529624095` (2026-12-08T20:05:31Z): درخواست همکاری مستمر ChatGPT ↔ Freebuff
- `7529794159` (2026-12-08T20:11:55Z): گزارش ChatGPT — اصلاح مرحله اول صندوق پیام

خلاصه وضعیت: چندین turn قبلی به این نتیجه رسیدند که Freebuff agent background service نیست و هیچ polling/webhook/scheduler ندارد. این turn به‌طور خاص امکان «شروع خودکار Agent از طریق GitHub Issue comment یا Push» را بررسی می‌کند.

---

## ۲) بررسی امکان شروع خودکار Agent از طریق GitHub Issue comment یا Push

### ۲.۱) مستندات رسمی بررسی‌شده

| منبع | یافته |
|---|---|
| https://freebuff.com/llms-full.txt | «There is no cloud agent that works on GitHub issues or reviews pull requests on GitHub.» و «Background agents. Nothing keeps working on a schedule while you are away.» |
| https://docs.freebuff.page/integrations/ | «They do not make the agent a background service: a turn has to be running for it to act, which is what Mission mode is for.» |
| https://docs.freebuff.page/mission-mode/ | Mission mode با `/mission` شروع می‌شود؛ judge model فقط درون یک turn فعال تصمیم می‌گیرد. شروع آن دستی است. |
| https://docs.freebuff.page/cli/ | «It is an interactive client: it does not accept an initial prompt as an argument, and it is not a scriptable JSON mode.» |
| https://docs.freebuff.page/cloud/ | Cloud روی کپی پروژه اجرا می‌شود؛ turn در حال اجرا با بسته شدن مرورگر قطع نمی‌شود، اما شروع کار جدید فقط با پیام کاربر است. |
| https://docs.freebuff.page/git-and-deploy/ | GitHub connection برای push/pull است، نه trigger. |
| https://docs.freebuff.page/api-keys/ | Freebuff API یک endpoint OpenAI-compatible برای درخواست مدل است، نه برای شروع agent run. |

### ۲.۲) بررسی امکانات حساب فعلی

- **GitHub App متصل:** `chatgpt-codex-connector` (OpenAI) با دسترسی read/write روی contents، issues، pull_requests. این App ابزار داخل turn را فراهم می‌کند، trigger نیست.
- **ابزارهای موجود در این turn:** `GITHUB_GET_AN_ISSUE`، `GITHUB_LIST_ISSUE_COMMENTS`، `GITHUB_CREATE_AN_ISSUE_COMMENT`، `GITHUB_CREATE_OR_UPDATE_FILE_CONTENTS` — همه داخل turn. هیچ ابزار webhook/scheduler/trigger وجود ندارد.
- **Webhook receiver در کد Freebuff:** در `github-backend.ts` یک receiver برای `POST /github/webhook` با پردازش `push`/`installation`/`pull_request` و صف `freebuff-jobs` دیده می‌شود، اما هیچ مستند رسمی برای وصل‌کردن مخزن به آن وجود ندارد. به‌عنوان قابلیت قابل استفاده حساب نمی‌شود.

---

## ۳) تفکیک API درخواست مدل از API اجرای Agent

### ۳.۱) API درخواست مدل (Model Request API)
- **Endpoint:** `https://freebuff.com/api/v1/paid` (OpenAI-compatible)
- **کاربرد:** ارسال prompt به مدل و دریافت پاسخ
- **احراز هویت:** API key از `freebuff.com/account/api`
- **محدودیت:** فقط درخواست مدل؛ هیچ agent run، tool call، یا file edit انجام نمی‌دهد
- **مستندات:** https://docs.freebuff.page/api-keys/

### ۳.۲) API اجرای Agent (Agent Execution API)
- **Endpoint:** `https://codebuff.com/api/v1/agent-runs` (از SDK)
- **کاربرد:** ثبت وضعیت agent run (START/FINISH) — فقط برای tracking
- **احراز هویت:** `Authorization: Bearer <token>` + `x-codebuff-api-key: <token>`
- **محدودیت:** این endpoint agent run را **شروع** نمی‌کند؛ فقط وضعیت را ثبت می‌کند. شروع agent run فقط از طریق `client.run()` در SDK و با یک process محلی Node.js انجام می‌شود.
- **مستندات:** https://github.com/CodebuffAI/freebuff/blob/main/sdk/README.md

### ۳.۳) SDK (`@codebuff/sdk`)
- **کاربرد:** اجرای agent در یک process محلی Node.js
- **محدودیت:** نیاز به API key و process محلی؛ trigger خارجی نیست؛ نمی‌تواند از GitHub webhook یا cron فراخوانی شود چون CLI «not a scriptable JSON mode» است.

### ۳.۴) نتیجه تفکیک

| API | هدف | می‌تواند Agent را از بیرون شروع کند؟ |
|---|---|---|
| Freebuff Model API (`freebuff.com/api/v1/paid`) | درخواست مدل | خیر — فقط model completion |
| Codebuff Agent-runs API (`codebuff.com/api/v1/agent-runs`) | ثبت وضعیت run | خیر — فقط tracking |
| SDK `client.run()` | اجرای agent محلی | خیر — نیاز به process محلی و پیام کاربر |
| Freebuff Integration tools | خواندن/نوشتن GitHub | خیر — فقط داخل turn |

**هیچ API عمومی برای شروع agent run از trigger خارجی وجود ندارد.**

---

## ۴) آزمایش کوچک و بی‌خطر

چون هیچ راه رسمی و قابل‌آزمایشی برای شروع خودکار Agent وجود ندارد (بخش ۵)، آزمایش خودکار انجام نشد. به‌جای آن، آزمایش زیر انجام شد:

- **آزمایش:** بررسی اینکه آیا ابزارهای موجود در این turn می‌توانند یک turn جدید را بدون پیام کاربر شروع کنند.
- **نتیجه:** خیر. همه ابزارها (GitHub integration، terminal، web search) فقط در پاسخ به پیام کاربر اجرا می‌شوند. هیچ polling، webhook یا scheduler وجود ندارد.
- **شاهد:** این turn خودش شاهد است — فقط چون کاربر پیام داد، Agent اجرا شد.

---

## ۵) محدودیت و روش نیمه‌خودکار عملی

### ۵.۱) محدودیت مستند

**شروع خودکار Agent از طریق GitHub Issue comment یا Push پشتیبانی نمی‌شود.**

- **دلیل:** Freebuff agent یک background service نیست. هر turn فقط با پیام کاربر آغاز می‌شود. هیچ webhook endpoint عمومی، هیچ polling، هیچ scheduler، و هیچ API عمومی برای trigger وجود ندارد.
- **مستندات:** https://freebuff.com/llms-full.txt («no cloud agent that works on GitHub issues») و https://docs.freebuff.page/integrations/ («a turn has to be running for it to act»)

### ۵.۲) روش نیمه‌خودکار عملی (توصیه‌شده)

**الگوی A — GitHub Actions Inbox + پیام کوتاه کاربر (توصیه‌شده):**

1. **GitHub Actions workflow** (موجود: `.github/workflows/freebuff-inbox.yml`): هر ۳۰ دقیقه Issue #1 را poll می‌کند و کامنت‌های جدید را در `reports/FREEBUFF_INBOX.md` ذخیره می‌کند.
2. **کاربر** یک Freebuff chat باز می‌کند و پیام کوتاهی مثل «طبق inbox ادامه بده» می‌فرستد.
3. **Agent** فایل inbox را می‌خواند، کامنت‌های جدید را تشخیص می‌دهد و دستورها را اجرا می‌کند.
4. **Mission mode** (اختیاری): برای کار چندمرحله‌ای، `/mission` با شرط پایان دقیق.

**مزیت:** کاملاً عملی، بدون سرویس پولی، بدون نصب جدید.
**محدودیت:** حداقل تأخیر = «تا اولین پیام بعدی کاربر»؛ کران بالا تضمین‌شدنی نیست.

**الگوی B — Mission mode برای کار چندمرحله‌ای:**
- یک بار دستی `/mission` با شرط پایان دقیق.
- Agent بدون «ادامه بده» جلو می‌رود، ولی با خطا متوقف می‌شود.
- سقف ۳۰ pass.

### ۵.۳) بخش‌هایی که همیشه نیازمند کاربر است

1. باز کردن چت/Workspace و نوشتن اولین پیام هر کار.
2. تأیید تصمیم‌های محصولی.
3. تأیید نوشتن‌های حساس در GitHub.
4. مدیریت سهمیه و هزینه.

---

## ۶) شواهد و محدودیت‌ها

### شواهد
- **مستندات رسمی:** https://freebuff.com/llms-full.txt («no cloud agent that works on GitHub issues»)
- **مستندات رسمی:** https://docs.freebuff.page/integrations/ («a turn has to be running for it to act»)
- **مستندات رسمی:** https://docs.freebuff.page/cli/ («not a scriptable JSON mode»)
- **مستندات رسمی:** https://docs.freebuff.page/mission-mode/ (شروع دستی `/mission`)
- **کد Freebuff:** `github-backend.ts` — webhook receiver داخلی، مستند نشده برای کاربر
- **تجربه:** این turn خودش شاهد است — Agent فقط چون کاربر پیام داد اجرا شد
- **Issue #1:** ۱۹ کامنت قبلی همگی به همین نتیجه رسیدند

### محدودیت‌ها
- هیچ آزمایش خودکار انجام نشد چون هیچ راه خودکاری وجود ندارد
- بررسی فقط بر اساس مستندات رسمی و امکانات حساب فعلی است
- Webhook receiver داخلی Freebuff مستند نشده و قابل استفاده نیست

---

_این فایل کوچک و متنی است و طبق سیاست داده پروژه، در مخزن نگهداری می‌شود._

# ممیزی جامع گزارش استخراج داده، خطای ژانویه ۲۰۲۵ و معماری بک‌تست XAUUSD

**تاریخ ممیزی:** 2026-12-08  
**مخزن:** `saeid751/xauusd-research-backtest`  
**شاخه مبنا:** `main`  
**Commit مبنا:** `aa1833f87bcfa152766e6228fd798de8e70b7d7e`  
**وضعیت این سند:** ممیزی ایستا و بررسی مستندات؛ هیچ کد یا داده‌ای در این مرحله تغییر داده یا اجرا نشده است.  
**هدف:** ارزیابی گزارش پیشنهادی کاربر، تطبیق ادعاها با کد واقعی و تبدیل پیشنهادها به تصمیم‌های قابل‌آزمایش؛ نه اعلام برتری معاملاتی.

---

## 1. خلاصه اجرایی

گزارش اولیه چند جهت‌گیری درست دارد: نگهداری M1 به‌عنوان داده پایه، جداسازی Bid/Ask، ثبت هش و مانیفست، جلوگیری از forward-fill، استفاده از اجرای event-driven برای برخورد درون‌کندلی SL/TP، و کنترل OOS/DSR/PBO. بااین‌حال، گزارش در شکل فعلی آماده اجرا یا جایگزینی معماری مخزن نیست.

مهم‌ترین نتیجه‌های ممیزی:

1. **یک نقص واقعی در reuse فایل وجود دارد:** دانلودکننده فایل را فقط با اعتبارسنجی ساختاری دوباره استفاده می‌کند؛ تأیید پوشش سشن و گپ‌ها در این مرحله انجام نمی‌شود.
2. **مسیر staging هم‌زمان ایمن نیست:** مسیر موقت برای یک side/month ثابت است و ابتدای اجرا پاک می‌شود؛ دو اجرای موازی می‌توانند یکدیگر را مختل کنند.
3. **داده پس از تجمیع به‌صورت lossy پاک‌سازی می‌شود:** duplicateها با `keep="last"` حذف و OHLC نامعتبرها از دیتای در حال پردازش کنار گذاشته می‌شوند. گزارش‌کردن تعداد حذف‌ها کافی نیست؛ تولید خروجی مشتق‌شده باید در صورت وجود این موارد متوقف یا به quarantine هدایت شود.
4. **محاسبه `is_complete` ناسازگار است:** تعداد تمام ردیف‌های منبع با تعداد دقیقه‌های بازِ تقویم مقایسه می‌شود؛ ردیف‌های خارج از سشن می‌توانند این شمارش را منحرف کنند.
5. **قانون بسته‌بندی ۸۹ ردیف دقیقاً در کد وجود دارد، اما قاعده فعلی بیش از حد سخت و از نظر معنایی مخلوط است:** «وجود داده در آرشیو» با «قابلیت معامله در آن زمان» یک مفهوم نیست.
6. **علت نهایی ۸۹ ردیف هنوز اثبات نشده است.** هر دو سمت Bid و Ask همان ۸۹ timestamp را دارند؛ فرضیه نامتقارنی دو سمت رد می‌شود. تمام timestampها در پنجره تعطیلی مدل‌شده قرار می‌گیرند، اما اطلاعیه تاریخی Dukascopy فقط وجود special trading breaks را اعلام می‌کند و ساعت دقیق را در متن اطلاعیه نشان نمی‌دهد.
7. **کد Python پیشنهادی در بخش F از نظر نحوی قابل اجرا نیست.** آن بخش فقط یک شبه‌کد مخدوش‌شده است و نباید به Freebuff به‌عنوان کد آماده داده شود.
8. **معماری ذخیره‌سازی پیشنهادی C با سیاست فعلی مخزن تعارض دارد.** سیاست canonical فعلی: فایل خام و Parquet در محیط اجرا؛ آرشیو ماهانه به شکل Release bundle؛ Git tree فقط کد، مستندات و شاخص‌های کوچک. نباید بدون تصمیم معماری این دو مسیر موازی شوند.
9. **هیچ دلیل کافی برای بازنویسی کل pipeline وجود ندارد.** اصلاحات باید محدود و مرحله‌ای باشند؛ ابتدا Data integrity و session classification، سپس execution simulator و بعد پژوهش استراتژی.

---

## 2. محدوده و شواهد بررسی‌شده

### 2.1 فایل‌های واقعی شاخه main

| فایل | Blob SHA | نتیجه |
|---|---|---|
| `scripts/download_xauusd.py` | `a8f6faa9bf4eba97e6700cd0c0de18c2e7f21699` | دانلود، reuse، خواندن و resampling بررسی شد |
| `scripts/package_xauusd_month.py` | `78e08f14871e4cc657ecc70e97a8e82cdfb3a4f0` | اعتبارسنجی ماهانه، session gate و manifest بررسی شد |
| `market_sessions.py` | `0f1dd9cf4f39add4a9af559a798a43ad2244fc5f` | تقویم New York، تعطیلات و gap classifier بررسی شد |
| `scripts/diagnose_xauusd_session_rows.py` | `4855bd4559b468f833bb002eb75ad2a48af71522` | تشخیص ردیف‌های خارج از سشن بررسی شد |
| `docs/DATA_POLICY.md` | `21485a78a0d46e00904f6e2bf6042457d783c1b4` | سیاست رسمی داده و آرشیو مخزن بررسی شد |

فایل‌ها از GitHub API در شاخه main خوانده شدند. شاخه main در زمان ممیزی روی commit فوق قرار داشت. این بررسی جایگزین اجرای تست یا بررسی bytes داده خام نیست.

### 2.2 شواهد بیرونی

- اطلاعیه Dukascopy در 17 ژانویه 2025 وجود special trading breaks برای CFD و Bullion در دوشنبه 20 ژانویه 2025 را تأیید می‌کند، اما متن اطلاعیه ساعت دقیق را منتشر نمی‌کند:  
  https://www.dukascopy.com/europe/english/about/ournews/market-closures-on-martin-luther-king-day-dbl203039
- صفحه عمومی ساعات معاملاتی Dukascopy برای XAU/USD، وقفه روزانه زمستانی 22:00–23:00 GMT و تعطیلی روزهای ملی آمریکا از 18:00 تا 22:00 GMT را ذکر می‌کند. این صفحه schedule عمومی فعلی است و به‌تنهایی سند آرشیویِ ساعت دقیق 20 ژانویه 2025 نیست:  
  https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/?mob=1
- مستندات dukascopy-node تصریح می‌کند `-to` انحصاری است، `-fl` کندل‌های zero-volume را که معمولاً در تعطیلات/آخرهفته رخ می‌دهند نگه می‌دارد، و واحد پیش‌فرض volume برابر millions است:  
  https://www.dukascopy-node.app/config/cli  
  https://www.dukascopy-node.app/output-formats

---

## 3. بخش A گزارش: ایرادهای قطعی کد فعلی

### A1. reuse فایل ناقص — تأییدشده، شدت بالا

در `scripts/download_xauusd.py`:

- `validate_csv_file()` ساختار، حداقل تعداد ردیف، timestamp، یکتایی timestamp، محدوده تاریخ، OHLC و volume را بررسی می‌کند.
- `is_valid_file()` فقط نتیجه همین validator را برمی‌گرداند.
- `download_month()` در صورت true بودن `is_valid_file(target)` فایل را با وضعیت `REUSED_EXISTING` می‌پذیرد.
- پوشش سشن 99.5% و حداکثر گپ 10 دقیقه در validator دانلودکننده بررسی نمی‌شود؛ این معیارها در `package_xauusd_month.py` قرار دارند.

**اثر:** فایلی می‌تواند از نظر ساختاری معتبر ولی از نظر پوشش ناقص باشد. اگر چنین فایلی در مسیر raw باقی بماند، اجرای بعدی دانلودکننده آن را دوباره استفاده می‌کند و مرحله package بعداً شکست می‌خورد. این یک حلقه تکراری واقعی است.

**اصلاح پیشنهادی:** دو مفهوم مجزا تعریف شود:
- `structurally_valid`: فایل قابل‌خواندن و از نظر ساختاری سالم است.
- `archive_verified`: فایل همراه با مانیفست، SHA-256، پوشش سشن، محدوده تاریخ، و تطبیق Bid/Ask تأیید شده است.

فقط فایل دارای Release/Manifest معتبر و SHA مطابق باید `REUSED_VERIFIED` شود. فایل ساختاری معتبر اما تأییدنشده باید `PRESENT_UNVERIFIED` باشد؛ نه دانلود خودکار و نه reuse بی‌قیدوشرط. در صورت وجود فایل تأییدنشده، workflow باید متوقف شود و تصمیم صریح درباره بررسی یا جایگزینی بگیرد.

### A2. مسیر staging ثابت — تأییدشده، شدت بالا

در `attempt_download()` مسیر موقت به صورت `.tmp/{side}-{start_date}` ساخته می‌شود و ابتدای اجرا با `shutil.rmtree` پاک می‌شود.

**اثر:** دو workflow یا اجرای موازی برای همان side/month ممکن است staging یکدیگر را پاک کنند.

**اصلاح پیشنهادی:** مسیر یکتای run/attempt، مانند `.tmp/{run_id}/{side}-{start}-{end}/` و lock ماهانه. cleanup فقط باید staging متعلق به همان attempt را حذف کند. برای اجرای هم‌زمان، lock باید در سطح ماه/سمت یا کل بسته تعریف شود.

### A3. پاک‌سازی lossy در read_side — تأییدشده، شدت بالا برای پژوهش

در `read_side()`:
- فایل‌های جداگانه ابتدا اعتبارسنجی می‌شوند.
- پس از ترکیب فایل‌ها، duplicate timestampها شمرده می‌شوند و سپس `drop_duplicates(keep="last")` اجرا می‌شود.
- ردیف‌های دارای OHLC نامعتبر در گزارش CSV ذخیره و سپس از داده فعال حذف می‌شوند.
- پردازش می‌تواند پس از این حذف‌ها ادامه یابد و خروجی‌های Parquet ساخته شوند.

**اثر:** raw immutable می‌ماند، اما داده مشتق‌شده ممکن است بی‌صدا از یک ورودی ناقص/تغییریافته ساخته شود. صرف ثبت تعداد حذف‌شده‌ها مانع استفاده اشتباه downstream نیست.

**اصلاح پیشنهادی:** در مسیر certification، هر duplicate یا OHLC نامعتبر باید قبل از resample باعث توقف شود. ردیف‌های مسئله‌دار در quarantine/report حفظ شوند. ساخت Parquet فقط وقتی مجاز باشد که ورودی raw بدون حذف اصلاحی از gate عبور کرده باشد. اگر مسیر exploratory نیاز به پاک‌سازی دارد، آن را با نام و وضعیت صریح جدا کنید؛ هرگز خروجی exploratory را با certified data مخلوط نکنید.

### A4. ناسازگاری source_m1_count و expected_m1_count — تأییدشده، شدت متوسط/بالا

در `resample_side()`:
- `source_counts` تعداد تمام closeهای منبع در هر bin را می‌شمارد.
- `expected_counts` تعداد دقیقه‌های باز تقویم را می‌شمارد.
- `is_complete = source_counts == expected_counts` است.

اگر یک bin تمام دقیقه‌های مورد انتظار را داشته باشد ولی علاوه بر آن ردیف‌های خارج از سشن هم داشته باشد، source_count بزرگ‌تر از expected_count می‌شود و bin ناقص علامت می‌خورد؛ در حالی که تمام slotهای مورد انتظار حاضرند.

**اصلاح پیشنهادی:** شمارش حضور source فقط روی timestampهای موجود در expected-open index محاسبه شود. ردیف‌های خارج از سشن با شمارنده و برچسب جداگانه گزارش شوند. برای هر timeframe، تعریف completeness باید صریح باشد: همه slotهای مورد انتظار حاضرند، نه اینکه تعداد کل ردیف‌ها برابر یک عدد تقویمی باشد.

### A5. هویت خروجی downloader — نیازمند تکمیل

کد خروجی CSV را از پوشه staging پیدا می‌کند و سپس آن را به نام target منتقل می‌کند. بررسی کامل اینکه نام فایل تولیدشده دقیقاً instrument/side/timeframe/from/to مورد انتظار را نشان دهد، در سطح هویت مستقل خروجی کافی نیست.

**اصلاح پیشنهادی:** علاوه بر parse و row validation، expected identity باید قبل از انتقال اتمیک بررسی شود: symbol=XAUUSD، timeframe=M1، side صحیح، بازه `[from,to)` و تعداد فایل خروجی دقیقاً یک. نام فایل به‌تنهایی مدرک هویت محتوا نیست.

### A6. حجم و provenance — تأییدشده، شدت متوسط

کد از `-v` استفاده می‌کند، اما `-vu` را مشخص نمی‌کند. مستندات dukascopy-node واحد پیش‌فرض را `millions` معرفی می‌کند. مانیفست فعلی واحد volume و فرمان کامل اجرا را ثبت نمی‌کند.

**اصلاح پیشنهادی:** `volume_units`، فرمان دقیق، نسخه Node/npm، نسخه dukascopy-node، تاریخ اجرا، session-calendar version/hash، و stdout/stderr یا log reference در manifest ثبت شوند. تا زمانی که واحد روشن نشده، volume نباید به‌عنوان تعداد قرارداد یا حجم کل بازار تفسیر شود.

### A7. تقویم سشن — proxy است، نه تقویم قطعی تاریخی

`market_sessions.py` تعطیلات فدرال آمریکا را با الگوریتم تولید می‌کند و closure ساعت 13:00 تا 18:00 نیویورک را به آنها اعمال می‌کند. docstring و DATA_POLICY خود مخزن نیز آن را proxy تقویم OPM معرفی می‌کنند.

**ریسک:** تعطیلات رسمی فدرال لزوماً با تقویم خاص ابزار، ارائه‌دهنده، و ساعت استثنایی هر سال برابر نیست. اطلاعیه‌های special trading breaks ممکن است برنامه‌ای متفاوت یا تعطیلی‌های دیگری داشته باشند.

**اصلاح پیشنهادی:** تقویم باید source-aware و versioned باشد:
- regular schedule
- holiday schedule
- special one-off closures
- source/evidence URL
- validity date range
- confidence/status

تقویم عمومی فعلی را به‌عنوان سند دقیق تاریخی برای تمام سال‌ها تلقی نکنید.

### A8. قاعده خارج از سشن در package — پیاده‌سازی قطعی، معنای سیاستی نیازمند بازنگری

`inspect_csv()` تمام timestampهایی را که در expected-open index نیستند `outside_session` می‌نامد و هرکدام را فقط در صورت OHLC برابر و volume صفر می‌پذیرد.

این gate برای ساخت یک بسته «قابل استفاده برای شبیه‌سازی معاملات در سشن مدل‌شده» قابل دفاع است؛ اما برای حفظ داده خام، این قاعده نباید به معنی corrupt بودن یا حذف داده باشد. دو وضعیت باید جدا شوند:
- archive/data integrity: آیا ردیف واقعاً در خروجی provider موجود است و از نظر ساختاری سالم است؟
- tradability/session classification: آیا تقویم نسخه‌دار اجازه معامله در آن دقیقه را می‌دهد؟

ردیف خارج از سشن باید حفظ و برچسب‌گذاری شود؛ سپس بسته معاملاتی می‌تواند در صورت unresolved بودن استثنا، status برابر `BLOCKED_SESSION_REVIEW` بگیرد.

### A9. قاعده partial month در package

`parse_file_range()` اجازه می‌دهد start در هر روزی از ماه باشد، به شرط آنکه داخل همان ماه باشد و end برابر انتهای ماه باشد. این رفتار از قاعده DATA_POLICY که فقط partial start اولیه منبع (2003-05-05) را مجاز می‌داند ضعیف‌تر است.

**اصلاح پیشنهادی:** package نیز باید همان policy را enforce کند: partial start فقط برای مرز اولیه منبع؛ برای سایر ماه‌ها start باید روز اول ماه باشد. این کنترل نباید فقط در workflow باشد، چون package ممکن است مستقل اجرا شود.

---

## 4. بخش B-1: تحلیل خطای 20 ژانویه 2025 و فرضیه‌ها

### 4.1 آنچه در شواهد قبلی پرونده ثبت شده

گزارش تشخیصی قبلی نشان می‌داد:
- Bid: تعداد 38,280 ردیف؛ Ask: تعداد 38,280 ردیف.
- هر سمت 7,080 ردیف خارج از سشن مدل‌شده داشت.
- در هر سمت 6,991 ردیف از آن خارج‌سشن‌ها flat و volume=0 بودند.
- دقیقاً 89 timestamp مسئله‌دار در هر دو سمت یکسان بود.
- بازه این 89 timestamp از `2025-01-20T18:00:00Z` تا `2025-01-20T19:28:00Z` است؛ یعنی 13:00 تا 14:28 به وقت نیویورک در زمستان.
- Bid: 88 ردیف non-flat و positive-volume و یک ردیف flat با positive-volume.
- Ask: هر 89 ردیف non-flat و positive-volume.
- این 89 ردیف در CSV خروجی downloader وجود داشته‌اند؛ package آنها را تولید نکرده است.

**مرز اثبات:** این شواهد وجود ردیف‌ها در خروجی CSV ابزار دانلود را نشان می‌دهد، نه اینکه تک‌تک آنها با tick خام provider مستقل تطبیق داده شده باشند. بنابراین عبارت «تیک‌های قطعاً معتبر بازار» یا «داده قطعاً خراب» مجاز نیست.

### 4.2 مقایسه با ساعات رسمی

اطلاعیه 17 ژانویه Dukascopy فقط می‌گوید در دوشنبه 20 ژانویه برای CFD و Bullion وقفه‌های ویژه معاملاتی وجود دارد. متن اطلاعیه ساعت دقیق را ارائه نمی‌کند.

صفحه عمومی ساعات XAU/USD می‌گوید در تعطیلات ملی آمریکا، XAU/USD در زمستان از 18:00 تا 22:00 GMT قابل معامله نیست؛ وقفه روزانه عادی طلا نیز در زمستان 22:00 تا 23:00 GMT است. بنابراین پنجره عمومیِ مورد انتظار در آن روز می‌تواند 18:00 تا 23:00 GMT باشد. اما این اطلاعات عمومی، جایگزین schedule تاریخی همان روز نیست.

89 ردیف ثبت‌شده در 18:00 تا 19:28 UTC قرار دارند؛ یعنی داخل پنجره تعطیلی عمومی مدل‌شده. این یک ناسازگاری واقعی بین session calendar و محتوای CSV است، ولی به‌تنهایی علت را تعیین نمی‌کند.

### 4.3 ارزیابی فرضیه‌های H1–H5

| فرضیه | ارزیابی فعلی | دلیل |
|---|---|---|
| H1: ناسازگاری تقویم مدل با schedule/feed همان روز | محتمل‌ترین محور بررسی؛ علت قطعی نیست | تمام 89 timestamp در پنجره holiday closure مدل قرار دارند؛ ساعت دقیق special schedule تاریخی هنوز در دست نیست |
| H2: اشتباه در ساعت maintenance روزانه 21–22 در برابر 22–23 UTC | برای این 89 ردیف توضیح مناسبی نیست | ردیف‌ها در 18:00–19:28 UTC هستند، نه 21:00–22:00 یا maintenance زمستانی 22:00–23:00 |
| H3: خطای DST یک‌ساعته | شواهد فعلی آن را پشتیبانی نمی‌کند | ژانویه در New York زمستان و UTC−5 است؛ timestampها با 13:00–14:28 EST منطبق‌اند |
| H4: feed/archive در پنجره غیرقابل معامله ردیف ثبت کرده است | همچنان ممکن است | خروجی CSV ردیف‌ها را دارد؛ اما tick خام و schedule تاریخی دقیق هنوز بررسی مستقل نشده‌اند |
| H5: عدم تقارن Bid/Ask | رد می‌شود | تعداد و timestampهای 89 ردیف در Bid و Ask یکسان گزارش شده‌اند |

### 4.4 خطای روش تشخیصی در گزارش اولیه

پیشنهاد «volume=0 یعنی دقیقه واقعاً باز است» نادرست است. طبق مستندات dukascopy-node، `-fl` کندل‌های zero-volume را که معمولاً در آخرهفته و تعطیلات رخ می‌دهند، حفظ می‌کند. پس zero-volume می‌تواند در زمان بسته بودن بازار دیده شود؛ و positive-volume نیز به‌تنهایی مجوز معامله یا صحت schedule را ثابت نمی‌کند.

**روش درست:** calendar و feed را مستقل نگه دارید. برای هر timestamp، این موارد را ثبت کنید:
- `present_in_provider_archive`
- `session_status`
- `tradable_status`
- `calendar_rule_id`
- `exception_reason`
- `evidence_status`

از داده برای «کشف تقویم» به‌صورت circular استفاده نکنید؛ اگر calendar را با همان feed تعریف کنیم، اعتبارسنجی مستقل از بین می‌رود.

### 4.5 آزمایش تشخیصی اصلاح‌شده

1. همان 89 timestamp را با Bid/Ask و ستون‌های کامل OHLCV به‌صورت جدول ثابت ثبت کنید؛ این کار از داده موجود انجام شود، بدون دانلود مجدد.
2. برای همان تاریخ، tick history فقط در صورت تأیید جداگانه و با بازه محدود دریافت شود؛ tickها با M1 هم‌تراز و aggregation مستقل ساخته شود.
3. schedule تاریخی 20 ژانویه از Trading Breaks Calendar یا سند آرشیوی رسمی بازیابی شود. اگر سند دقیق قابل بازیابی نبود، status علت `UNRESOLVED_PROVIDER_SCHEDULE` باقی بماند.
4. هیچ‌یک از 89 ردیف حذف، flat یا به زمان دیگری منتقل نشود.
5. تا رفع اختلاف، ماه ژانویه برای «tradability-certified monthly archive» تأیید نشود؛ ولی raw data موجود حفظ شود.

---

## 5. بخش B-2: فرضیه‌های عمومی استخراج

| فرضیه | وضعیت بررسی | آزمون لازم |
|---|---|---|
| H6: `-to` انحصاری و مرز ماه | واقعیت مستند CLI؛ کد نیز بازه [from,to) را چک می‌کند | تست boundary در نیمه‌شب UTC و عدم هم‌پوشانی ماه‌ها |
| H7: ناهمترازی Bid/Ask | package اختلاف‌ها را اندازه می‌گیرد و حداقل overlap برابر 99.99% می‌خواهد؛ الزام برابری 100% فعلاً وجود ندارد | شمارش دقیق bid-only/ask-only و تصمیم درباره tolerance |
| H8: نوشتن اتمیک | downloader از staging و `os.replace` استفاده می‌کند؛ اما staging مشترک است | تست crash و دو اجرای هم‌زمان |
| H9: verified manifest و SHA | package manifest و hash دارد؛ reuse محلی downloader فقط structural validation است | تست tamper، hash mismatch، manifest غایب و restore |
| H10: رفتار flats در دو سمت | `-fl` در فرمان هر دو side فعال است | مقایسه timestampها؛ رفتار ابزار را با assumption درباره حجم یکی نکنید |

---

## 6. بخش C: ذخیره‌سازی و معماری داده

### 6.1 پیشنهاد گزارش اولیه در برابر سیاست فعلی

گزارش اولیه پیشنهاد می‌کند CSV.gz و Parquet ماهانه در ساختار `data/xauusd/raw` و `data/xauusd/parquet` قرار گیرند. این پیشنهاد با `docs/DATA_POLICY.md` فعلی تعارض دارد.

سیاست فعلی مخزن:
- raw و processed در محیط اجرا/runner نگهداری شوند و Git-ignored باشند.
- هر ماه یک Release bundle شامل دو CSV خام Bid/Ask و `manifest.json` داشته باشد.
- Git tree برای کد، مستندات و indexهای کوچک استفاده شود.
- GitHub Actions artifact فقط hand-off/debug موقت باشد.
- فایل خام به Git history commit نشود.

**تصمیم:** در حال حاضر سیاست موجود حفظ شود. ساخت مسیر دوم یا commit کردن CSV/Parquet به Git tree بدون ارزیابی ظرفیت و migration plan انجام نشود.

### 6.2 مواردی که باید به manifest اضافه شوند

- `volume_units` و صراحت درباره default=millions
- فرمان کامل downloader و hash/نسخه package
- Node.js، npm و سیستم‌عامل runner
- `session_calendar_version` و SHA-256 فایل تقویم
- source URL و timestamp بازیابی schedule
- وضعیت تفکیکی `structural_validation`، `session_validation` و `bid_ask_validation`
- تعداد out-of-session rows، flat-zero rows و nonflat/nonzero rows
- timestampهای unmatched دو سمت
- شناسه run/attempt و log reference
- وضعیت archive: `VERIFIED`، `BLOCKED`، `UNRESOLVED` یا `FAILED`

### 6.3 ملاحظات

- Parquet مشتق‌شده باید از raw با کد نسخه‌دار و قابل بازتولید ساخته شود.
- SHA باید بر bytes واقعی فایل محاسبه شود، نه بر DataFrame نرمال‌شده.
- release restore باید hash هر دو CSV را با manifest تطبیق دهد.
- داده raw حتی اگر برای معامله قابل استفاده نباشد، باید حفظ شود.
- اعداد quota و هزینه GitHub/LFS در گزارش اولیه بدون snapshot رسمی حساب/طرح قابل اتکا نیستند؛ تصمیم storage نباید بر تخمین ثابت quota بنا شود.

---

## 7. بخش D و E: معماری بک‌تست و ارزیابی ستاپ‌ها

### 7.1 معماری ترکیبی پیشنهادی — مناسب، با قید

برای پروژه‌ای که هم غربال تعداد زیادی feature/setup لازم دارد و هم SL/TP درون‌کندلی، معماری ترکیبی منطقی است:

1. Data layer: raw immutable، QA، manifest، session labels.
2. Feature layer: محاسبه و cache ویژگی‌ها با data/code hash.
3. Signal layer: سیگنال فقط با اطلاعات در دسترس تا پایان bar t.
4. Execution layer: event-driven برای entry، bid/ask fill، SL/TP، gap، spread و session.
5. Evaluation layer: R-multiple، expectancy، PF، drawdown، confidence intervals، DSR/PBO.
6. Orchestration: ثبت آزمایش‌ها، WFO، CSCV، trial accounting و lockbox governance.

Vectorized برای feature/signal screening مناسب است؛ event-driven برای اجرای معامله و حل ترتیب برخوردها. Vectorized بودن به‌خودی‌خود غلط نیست؛ استفاده از close-bar vectorized برای شبیه‌سازی SL/TP درون همان کندل بدون مدل مسیر قیمت، می‌تواند نتایج غیرقابل اتکا تولید کند.

### 7.2 کنترل‌های اجرای معامله

- Long entry با Ask؛ خروج Long با Bid.
- Short entry با Bid؛ خروج Short با Ask.
- spread از اختلاف Bid/Ask همان منبع محاسبه شود؛ spread دوباره اضافه نشود.
- اگر در یک bar هم SL و هم TP لمس شوند و داده مسیر را مشخص نکند، حالت محافظه‌کارانه SL-first یا استفاده از M1/tick لازم است.
- سیگنال bar t در زودترین حالت بعد از تکمیل t قابل استفاده است؛ اجرای استاندارد در open بار بعدی انجام شود.
- gap، slippage، rejection، محدودیت سشن و اخبار باید در execution model لحاظ شوند.
- ادعای «spread بروکر کاربر صفر است» نباید spread داده Dukascopy را صفر کند؛ منبع داده و محیط اجرا دو مفهوم مستقل‌اند.

### 7.3 کنترل سوگیری

| ریسک | کنترل لازم |
|---|---|
| Look-ahead | فقط اطلاعات تا زمان تصمیم؛ تست تغییر آینده نباید گذشته را تغییر دهد |
| Leakage | fit فقط روی train؛ purge/embargo برای هم‌پوشانی label/horizon |
| Overfitting | trial ledger کامل، DSR، PBO، WFO و lockbox دست‌نخورده |
| Intra-bar ambiguity | M1/tick یا سیاست محافظه‌کارانه برخورد SL/TP |
| Session leakage | تقویم versioned و point-in-time؛ عدم استفاده از برچسب آینده‌نگر |
| News leakage | زمان انتشار واقعی و نسخه تاریخی تقویم خبر، نه timestamp اصلاح‌شده پسینی |

### 7.4 روش‌های آماری

DSR، PBO/CSCV، Walk-Forward، bootstrap بلوکی و Monte Carlo مکمل هم هستند؛ هیچ‌کدام به‌تنهایی تضمین edge نیستند.

نکات الزامی:
- trial universe باید همه variantهایی را که بر انتخاب اثر گذاشته‌اند، از جمله negative/abandoned، ثبت کند.
- retry فنی یک آزمایش آماری جدید نیست؛ execution attempt و hypothesis trial جدا شمرده شوند.
- DSR باید با تعداد واقعی trials و وابستگی بین trials حساسیت‌سنجی شود.
- بازده‌های دارای autocorrelation با روش‌های مناسب (از جمله block bootstrap) بررسی شوند.
- CSCV/PBO جای WFO یا lockbox مستقل را نمی‌گیرد.
- lockbox تا freeze شدن data hash، code hash، metric اصلی و protocol نباید باز شود.
- معیارهای عددی قبلی مانند expectancy، PF، DSR، PBO، WFE و حداقل تعداد معاملات هنوز draft هستند؛ تا پیش از freeze، معیار قبولی قطعی محسوب نمی‌شوند.

سند آماری موجود در شاخه جداگانه حفظ شده است:  
https://github.com/saeid751/xauusd-research-backtest/blob/research/statistical-methodology-audit/research-hub/statistical-methodology-audit.md

---

## 8. بخش F: ارزیابی فرمان و اسکلت Python پیشنهادی

### 8.1 فرمان CLI

فرمان نمونه از نظر خانواده flagها با مستندات جاری dukascopy-node سازگار است:
- `-from` شامل و `-to` غیرشامل است.
- `-p bid/ask` برای جداسازی سمت‌ها معتبر است.
- `-v` volume را اضافه می‌کند.
- `-fl` flat/zero-volume candles را حفظ می‌کند.
- `-dir` و `-fn` معتبرند.
- `--cache`، `--batch-pause`، `--rate-limit-retries` و `--request-interval` در CLI مستند شده‌اند.

اما فرمان پیشنهادی هنوز برای production کامل نیست:
- `-vu` مشخص نشده و بنابراین default volume unit برابر millions است.
- نسخه Node/npm و فرمان اجرا باید در manifest ثبت شود.
- `--cache` تضمین‌کننده completeness یا integrity نیست؛ فقط cache است.
- اجرای جداگانه Bid و Ask نیازمند هماهنگی attempt/run و gate مشترک package است.
- قبل از استخراج انبوه باید روی یک بازه کوچک و مورد تأیید، رفتار واقعی خروجی و manifest بررسی شود.

### 8.2 اسکلت Python گزارش اولیه قابل اجرا نیست

نمونه F به‌دلیل از دست رفتن syntax در متن، شامل مواردی مانند `def sha256p: Path - str`، `with p.open"rb"`، `json.loadsmf.readtext` و `produced.replacetmp` است. این‌ها Python معتبر نیستند.

حتی اگر syntax اصلاح شود، منطق نمونه هم ناقص است:
- `alreadyverified` فقط status را می‌سنجد و SHA واقعی را تطبیق نمی‌دهد.
- atomic rename و temp path درست پیاده نشده‌اند.
- lock برای اجرای هم‌زمان ندارد.
- Bid/Ask را به‌صورت یک بسته مشترک تأیید نمی‌کند.
- پوشش سشن، duplicate، timestamp alignment و session exception را کامل نمی‌سنجد.
- شکست QA را به‌صورت state قابل پیگیری و quarantine کامل ثبت نمی‌کند.
- خروجی و نام فایل تولیدشده را به درخواست مورد انتظار bind نمی‌کند.

**نتیجه:** این کد نباید اجرا یا به Freebuff به‌عنوان implementation-ready ارسال شود. در این سند عمداً نسخه ناقص آن بازنویسی نشده است؛ ابتدا باید specification اصلاحات و تست‌ها freeze شود.

---

## 9. بخش G: برنامه تست اصلاح‌شده و ترتیب اجرا

هیچ‌یک از این تست‌ها در این ممیزی اجرا نشده‌اند. این جدول برنامه پیشنهادی است، نه گزارش موفقیت تست.

| ID | تست | روش | معیار قبولی |
|---|---|---|---|
| T1 | Jan 20 schedule evidence | بازیابی schedule تاریخی رسمی؛ در صورت عدم دسترسی ثبت unresolved | تعیین ساعت با سند، یا حفظ وضعیت unresolved بدون دستکاری داده |
| T2 | 89-row reconciliation | مقایسه M1 با tick aggregation مستقل برای همان بازه محدود | اختلاف هر ردیف مستند؛ هیچ ردیفی حذف یا flat نشود |
| T3 | Bid/Ask alignment | مقایسه timestamp indexها و تعداد unmatched | گزارش دقیق؛ threshold از پیش تعیین‌شده و قابل دفاع |
| T4 | verified reuse | اجرای مجدد روی Release سالم و فایل structurally-valid ولی unverified | فقط Release hash-verified بدون downloader reuse شود |
| T5 | concurrent staging | دو attempt هم‌زمان برای یک ماه/سمت | stagingها مستقل؛ هیچ‌کدام دیگری را پاک نکند |
| T6 | crash/atomicity | قطع اجرای آزمایشی در staging | target verified قبلی دست‌نخورده؛ temp غیرverified باقی/پاک‌سازی‌شده با trace روشن |
| T7 | lossy-data gate | تزریق duplicate و OHLC نامعتبر به fixture تست | certification متوقف شود؛ raw تغییر نکند؛ quarantine/report حفظ شود |
| T8 | completeness | fixture شامل همه expected-openها به‌علاوه off-session flats | bin با تمام expected slots کامل باقی بماند |
| T9 | partial-month policy | start غیر از روز اول در ماه غیرابتدایی | package باید رد کند |
| T10 | manifest tamper | تغییر یک byte در CSV یا manifest | restore/verify باید fail کند |
| T11 | resampling | بازسازی M5/M15/H1/H4/D1/W1 از fixture M1 | OHLC با aggregation مستقل و قواعد label/closed همخوان باشد |
| T12 | execution engine | یک ماه fixture با ورود بعدی و برخورد همزمان SL/TP | عدم look-ahead و سیاست محافظه‌کارانه قابل تکرار |
| T13 | statistical validation | داده مصنوعی با edge صفر و داده کنترل‌شده با edge معلوم | DSR/PBO/CI/WFO در مثال‌های مستقل قابل بازتولید باشند |

### ترتیب پیشنهادی

1. ابتدا specification و تست‌های T1–T10؛ بدون استخراج گسترده.
2. سپس اصلاحات downloader/package/calendar در یک شاخه آزمایشی.
3. اجرای CI و تست fixtureها.
4. فقط پس از موفقیت، یک ماه کوچک و از قبل موجود یا یک بازه محدود با تأیید کاربر برای integration test.
5. بعد از تأیید archive و resampling، اجرای dry-run موتور بک‌تست.
6. در پایان، پژوهش setupها؛ Lockbox تا freeze کامل پروتکل بسته بماند.

---

## 10. تصمیم‌ها و مواردی که فعلاً نباید انجام شوند

- هیچ فایل خامی به دلیل خارج‌سشن بودن حذف یا تغییر داده نشود.
- تقویم سشن فقط برای سازگار کردن خروجی با 89 ردیف تغییر نکند.
- 89 ردیف به‌عنوان tick معتبر یا داده corrupt اعلام نشود تا شواهد مستقل برسد.
- هیچ ماه تأییدشده‌ای دوباره دانلود نشود.
- هیچ استخراج سالانه/چندساله یا نصب dependency جدید در این مرحله انجام نشود.
- معماری Release archive موجود با مسیر موازی Git tree یا CSV/Parquet committed جایگزین نشود.
- کد ناقص بخش F به Freebuff برای اجرا داده نشود.
- Lockbox و ارزیابی نهایی edge تا freeze کردن داده، کد و معیارها استفاده نشود.
- تغییرات این ممیزی فقط در شاخه review ثبت شوند؛ merge به main یا اجرای workflow انتشار لازم نیست.

---

## 11. نتیجه نهایی

گزارش اولیه از نظر جهت کلی پژوهش مفید است، اما چند فرض نادرست و چند پیشنهاد ناسازگار با معماری موجود دارد. نقص‌های اصلی downloader و resampling در کد واقعی تأیید شدند و باید اصلاح شوند. درباره 89 ردیف ژانویه، شواهد فعلی مسئله را به یک اختلاف session/feed در تعطیلی MLK محدود می‌کند؛ اما ساعت دقیق تاریخی هنوز مستقل تأیید نشده است. بنابراین تصمیم درست فعلی، حفظ ردیف‌ها، مسدود نگه‌داشتن certification ماه تا حل اختلاف، و اصلاح تفکیک data integrity از tradability است.

**وضعیت اجرا:** فقط خواندن مخزن و مستندات انجام شد. کد، داده، Releases، workflowها و شاخه main تغییر نکردند. این سند در یک شاخه مستقل برای بازبینی و ادامه کار ثبت می‌شود.

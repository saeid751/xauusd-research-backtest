# اجرای Path B در Freebuff و انتقال آرشیو LiteFinance

اسکریپت واحد: `scripts/path_b/run_path_b.py`

## اجرا روی داده‌های LiteFinance

اسکریپت فقط فایل‌های CSV/Parquet/TXT زیر مسیر ورودی را می‌خواند؛ فایل خام را تغییر یا حذف نمی‌کند. خروجی در `--out` نوشته می‌شود.

اگر مسیر استخراج قبلی هنوز در دسترس است:

```powershell
python scripts/path_b/run_path_b.py --root "C:\Users\kbpl7\AppData\Local\MT5HistoryAudit\FULL_BACKTEST_20261225T114909Z\monthly_data" --out "path_b_litefinance_20261227" --upload-release
```

اگر فایل‌های MT5 timestamp بدون timezone دارند، اجرا عمداً متوقف می‌شود. پس از تعیین timezone واقعی سرور MT5، آرگومان `--source-tz "IANA/TZ"` را اضافه کنید. `Europe/Helsinki` فقط نمونهٔ قالب است و timezone بروکر را تأیید نمی‌کند. اگر timestampها صریحاً UTC یا دارای offset هستند، نیازی به این آرگومان نیست.

## انتقال به GitHub

- `--upload-release` یک آرشیو فشردهٔ جداگانه در GitHub Release با برچسب prerelease می‌سازد؛ فایل‌های خام به commit یا شاخه اضافه نمی‌شوند.
- متغیر محیطی `GH_TOKEN` یا `GITHUB_TOKEN` با دسترسی Contents: write لازم است؛ در صورت نصب و ورود قبلی GitHub CLI، اسکریپت `gh auth token` را هم امتحان می‌کند.
- اسکریپت داخل آرشیو `TRANSFER_SHA256_MANIFEST.json` می‌گذارد و اندازهٔ asset و در صورت ارائهٔ GitHub، digest آن را با فایل محلی مقایسه می‌کند.
- هیچ release موجودی را بازنویسی نمی‌کند؛ برای هر اجرا tag یکتای UTC می‌سازد.

## محدودهٔ کشف

- تایم‌فریم‌های واقعی موجود را تشخیص می‌دهد؛ اگر فقط M1 وجود داشته باشد، M5 تا MN1 را از M1 موجود تجمیع می‌کند و کندل مصنوعی/fill-forward نمی‌سازد.
- Bid و Ask را فقط روی timestamp مشترک جفت می‌کند و برای کشف شکل از Mid OHLC استفاده می‌کند؛ عدم‌تطابق را گزارش می‌کند.
- DEV: 2016–2022؛ VAL: 2023–2024؛ 2025 به بعد وارد کشف و event study نمی‌شود.
- پنجره‌ها: 16، 24، 32، 48، 64، 96 و 128 کندل؛ اگر تعداد پنجره‌های یک طول/تایم‌فریم از سقف 250,000 بیشتر باشد، نمونه‌گیری قطعی با stride انجام می‌شود و در گزارش ثبت می‌شود.
- خروجی `motifs.csv` و `summary.json` یک غربال کشف شکل و event study توصیفی است؛ هنوز بک‌تست اجرایی Bid/Ask، هزینه، SL/TP، nested walk-forward، تصحیح multiple testing، DSR/PBO/WFE نیست و هیچ ستاپی را سودده تأیید نمی‌کند.
# سیاست آرشیو اصل نظرهای هوش مصنوعی — XAUUSD
**وضعیت:** ACTIVE  
**تاریخ:** 2026-12-18

## اصل حاکم
متن کامل منبع، سند اصلی است. خلاصه، ترجمه، نقد و نتیجه‌گیری باید فایل‌های جدا باشند و هرگز جای متن اصلی را نگیرند.

## ساختار پیشنهادی هر دریافت
```text
model-reviews/raw/
  YYYY-MM-DD_<provider>_<model>_<topic>/
    00_source_email.eml-or-pdf-or-original
    01_prompt_verbatim.md
    02_response_verbatim.md
    03_attachments/
    04_metadata.yaml
    05_source_hashes.txt
model-reviews/analysis/
  YYYY-MM-DD_<provider>_<model>_<topic>_CRITIQUE.md
```

## metadata الزامی
```yaml
provider:
model:
model_version:
received_at_utc:
channel: email | web | app | pasted
sender:
subject:
message_id:
thread_id:
source_url:
prompt_file:
response_file:
attachments:
source_sha256:
stored_sha256:
attribution_status: verified | partial | unknown
verbatim_status: complete | partial | summary_only | source_not_recovered
```

## قواعد دریافت
1. ایمیل یا فایل اصلی ابتدا بدون ویرایش ذخیره شود.
2. پاسخ کامل شامل کد، فرمول، جدول، نقل‌قول و منابع حفظ شود.
3. اگر ایمیل پیوست دارد، خود پیوست هم حفظ و Hash شود.
4. فرستنده، مدل و نسخه فقط بر اساس شاهد ثبت شوند؛ از روی نام سرویس حدس زده نشوند.
5. پاسخ‌های چند مدل در یک فایل ادغام نشوند؛ هر مدل پرونده مستقل دارد.
6. ترجمه و خلاصه فقط پس از ذخیره اصل و در فایل جدا مجاز است.
7. نقد GPT-6 یا تصمیم پروژه در فایل تحلیل جدا ثبت شود.
8. اگر اصل متن پیدا نشد، فقط `SUMMARY_ONLY` یا `SOURCE_NOT_RECOVERED` ثبت شود؛ بازسازی حدسی ممنوع است.
9. هیچ متن یا پیوستی از ایمیل حذف یا کوتاه نشود؛ اطلاعات محرمانه/اعتبارنامه‌ها باید پیش از آرشیو عمومی حذف شوند. مخزن Private است، اما رمز و token حتی آنجا هم نباید ثبت شود.
10. فایل‌های خلاصه قدیمی صرفاً شواهد ثانویه‌اند و تا وقتی منبع اصلی بازیابی نشده، نباید به‌عنوان نظر verbatim مدل ارائه شوند.

## وضعیت بازیابی موجود در 2026-12-18
Inventory مورخ 2026-12-15 نشان می‌دهد متن اصلی Infinall و FreeModel در آن بازیابی در دسترس نبوده، برخی موارد فقط خلاصه دارند و یک متن ممیزی مستقل بدون انتساب قطعی وجود دارد. این موارد نباید به مدل خاصی نسبت داده شوند تا شاهد اولیه پیدا شود.

در بررسی Gmail مورخ 2026-12-18، پاسخ جدید و مرتبطی از مدل‌های دیگر یافت نشد. هنگام رسیدن ایمیل جدید، باید کل Thread و تمام پیوست‌های قابل استخراج بررسی شوند و اصل محتوا در `raw/` ذخیره شود.


## الحاقیه بازیابی 2026-12-18
سه متن مستقل از Library بازیابی و در پوشه `raw/` ذخیره شدند:
- `2026-12-15_unattributed-consultation-01_original.txt` و metadata؛ منبع `Pasted text(8).txt`؛ 30,132 نویسه استخراج‌شده.
- `2026-12-15_unattributed-consultation-02_original.txt` و metadata؛ منبع `Pasted text(9).txt`؛ 37,612 نویسه استخراج‌شده.
- `2026-12-15_unattributed-consultation-03_original.txt` و metadata؛ منبع `Pasted text(10).txt`؛ 39,810 نویسه استخراج‌شده.

هر سه متن کامل خوانده شدند و ادامه‌ای برای خواندن باقی نماند؛ اما هویت مدل/ارائه‌دهنده در خود فایل‌ها اثبات نشده است. در نتیجه انتساب آن‌ها عمداً خالی مانده است. این سه مورد «متن بازیابی‌شده از Library» هستند، نه ایمیل تازه.

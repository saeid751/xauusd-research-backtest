# جست‌وجوی منبع مستقل برای دقیقهٔ مفقود `2011-04-21T23:59:00Z`

- تاریخ: 2026-12-18T00:57:38Z
- timestamp هدف: `2011-04-21T23:59:00Z` (`1303430340000` ms)
- همهٔ نسخه‌های M1 موجود در workspace (آرشیو اصلی، quarantine، ۳ کپی worktree، zip انتشار، tar ثابت) بررسی شدند.
- parquetهای M5/M15/H1/... مشتق از M1 هستند و دقیقهٔ M1 را بازیابی نمی‌کنند؛ به‌عنوان منبع مستقل پذیرفته نشدند.
- هیچ tick یا فایل مستقل دیگری برای این بازه در workspace موجود نیست؛ زیرمجموعهٔ Kaggle 2011–2015 هم روی دیسک نیست.
- نتیجه: BID دارای دقیقهٔ هدف: **False** | ASK: **False**
- تعداد هش یکتای BID در همهٔ نسخه‌ها: 1 | ASK: 1

## ردیف‌های مجاور در آرشیو اصلی
- BID قبل: `['1303430280000', '1502.41', '1502.419', '1502.048', '1502.12', '0.02264']`
- BID بعد: `['1303430400000', '1501.996', '1501.996', '1501.996', '1501.996', '0']`
- ASK قبل: `['1303430280000', '1502.914', '1502.914', '1502.604', '1502.68', '0.016048']`
- ASK بعد: `['1303430400000', '1502.772', '1502.772', '1502.772', '1502.772', '0']`

## نسخه‌های بررسی‌شده
| مکان | سمت | ردیف | دارای دقیقهٔ هدف؟ | SHA-256 |
|---|---|---:|---|---|
| source_archive (`XAUUSD_FINAL_DATA/01_ORIGINAL_ARCHIVE/XAUUSD_2011-04_M1_BID.csv`) | BID | 35099 | **False** | `e783fa1b7516c4c1…` |
| quarantine (`XAUUSD_FINAL_DATA/03_UNRESOLVED_QUARANTINE/XAUUSD_2011-04_M1_BID.csv`) | BID | 35099 | **False** | `e783fa1b7516c4c1…` |
| worktree_copy_1 (`.worktrees/fix-xauusd-gap/data/output/xauusd_all/XAUUSD_2011-04_M1_BID.csv`) | BID | 35099 | **False** | `e783fa1b7516c4c1…` |
| worktree_copy_2 (`.worktrees/xauusd-complete-archive-audit-2026-12-17/data/output/xauusd_all/XAUUSD_2011-04_M1_BID.csv`) | BID | 35099 | **False** | `e783fa1b7516c4c1…` |
| worktree_copy_3 (`.worktrees/xauusd-complete-data-2026-12-17/data/output/xauusd_all/XAUUSD_2011-04_M1_BID.csv`) | BID | 35099 | **False** | `e783fa1b7516c4c1…` |
| release_zip (`xauusd_all_part_001.zip:xauusd_all/XAUUSD_2011-04_M1_BID.csv`) | BID | 35099 | **False** | `e783fa1b7516c4c1…` |
| frozen_complete_tar (`XAUUSD_COMPLETE_DATA.tar.gz:XAUUSD_COMPLETE_DATA/bid/XAUUSD_2011-04_M1_BID.csv`) | BID | 35099 | **False** | `e783fa1b7516c4c1…` |
| source_archive (`XAUUSD_FINAL_DATA/01_ORIGINAL_ARCHIVE/XAUUSD_2011-04_M1_ASK.csv`) | ASK | 35099 | **False** | `cf6ed53ac000884f…` |
| quarantine (`XAUUSD_FINAL_DATA/03_UNRESOLVED_QUARANTINE/XAUUSD_2011-04_M1_ASK.csv`) | ASK | 35099 | **False** | `cf6ed53ac000884f…` |
| worktree_copy_1 (`.worktrees/fix-xauusd-gap/data/output/xauusd_all/XAUUSD_2011-04_M1_ASK.csv`) | ASK | 35099 | **False** | `cf6ed53ac000884f…` |
| worktree_copy_2 (`.worktrees/xauusd-complete-archive-audit-2026-12-17/data/output/xauusd_all/XAUUSD_2011-04_M1_ASK.csv`) | ASK | 35099 | **False** | `cf6ed53ac000884f…` |
| worktree_copy_3 (`.worktrees/xauusd-complete-data-2026-12-17/data/output/xauusd_all/XAUUSD_2011-04_M1_ASK.csv`) | ASK | 35099 | **False** | `cf6ed53ac000884f…` |
| release_zip (`xauusd_all_part_001.zip:xauusd_all/XAUUSD_2011-04_M1_ASK.csv`) | ASK | 35099 | **False** | `cf6ed53ac000884f…` |
| frozen_complete_tar (`XAUUSD_COMPLETE_DATA.tar.gz:XAUUSD_COMPLETE_DATA/ask/XAUUSD_2011-04_M1_ASK.csv`) | ASK | 35099 | **False** | `cf6ed53ac000884f…` |

## اقدام
- منبع معتبر برای هر دو سمت پیدا نشد؛ هیچ ردیفی اضافه یا حدس‌زده نشد.
- وضعیت `2011-04` همان **INCOMPLETE** می‌ماند و ردیف افزوده‌شده = **0**.

#!/usr/bin/env python3
"""Render the Persian Markdown audit reports from the machine-readable results."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_ROOT = ROOT / "reports" / "audits" / "xauusd_complete_archive_2026-12-17"
DATA = REPORT_ROOT / "data"


def n(value: int | float | None) -> str:
    if value is None:
        return "—"
    return f"{value:,}"


def pct(value: float | None, digits: int = 2) -> str:
    if value is None:
        return "—"
    return f"{value * 100:.{digits}f}%"


def write(name: str, text: str) -> None:
    (REPORT_ROOT / name).write_text(text.rstrip() + "\n", encoding="utf-8")


def load() -> dict:
    return {
        "summary": json.loads((DATA / "audit_run_summary.json").read_text(encoding="utf-8")),
        "validation": json.loads((DATA / "ohlcv_validation.json").read_text(encoding="utf-8")),
        "gaps": json.loads((DATA / "gap_classification.json").read_text(encoding="utf-8")),
        "monthly": json.loads((DATA / "monthly_coverage.json").read_text(encoding="utf-8")),
        "session": json.loads((DATA / "session_model_review.json").read_text(encoding="utf-8")),
        "pre2011": json.loads((DATA / "pre_2011_provenance.json").read_text(encoding="utf-8")),
        "volume": json.loads((DATA / "volume_2015_07.json").read_text(encoding="utf-8")),
        "raw": json.loads((DATA / "raw_sha256_before_after.json").read_text(encoding="utf-8")),
    }


def monthly_live_reconciliation(m: dict, g: dict) -> dict:
    """Cross-check 21 live gaps' unresolved minutes against post-launch monthly runs."""
    monthly_runs = [r for r in m["missing_run_records"] if r.get("phase") == "post_launch"]
    live812 = [x for x in g["gaps_812"] if not x["prelaunch_unverified"]]
    inside = Counter()
    all_causes = Counter()
    for r in monthly_runs:
        all_causes[r["cause"]] += r["missing_minutes"]
    for x in live812:
        for r in monthly_runs:
            if r["start_utc"] >= x["last_present_utc"] and r["end_exclusive_utc"] <= x["next_present_utc"]:
                inside[r["cause"]] += r["missing_minutes"]
    return {
        "inside": dict(inside),
        "monthly_live": dict(all_causes),
        "outside_812": {
            k: all_causes.get(k, 0) - inside.get(k, 0)
            for k in set(all_causes) | set(inside)
        },
    }


def build_sha_proof(d: dict) -> None:
    raw = d["raw"]
    validation = d["validation"]
    per_file = {r["file"]: r for r in validation["per_file"]}
    control_names = {"README.md", "manifest.json", "manifest.csv", "SHA256SUMS.txt"}
    rows = []
    for rel in sorted(raw["before"]):
        before = raw["before"][rel]
        after = raw["after"][rel]
        category = "control" if rel in control_names else "csv"
        sha_match = "n/a"
        if category == "csv":
            rec = per_file.get(Path(rel).name)
            sha_match = str(bool(rec and rec["manifest_sha256_match"])).lower()
        rows.append({
            "path": rel,
            "category": category,
            "bytes_before": before["bytes"],
            "bytes_after": after["bytes"],
            "sha256_before": before["sha256"],
            "sha256_after": after["sha256"],
            "unchanged": str(before == after).lower(),
            "manifest_sha256_match": sha_match,
        })
    with (DATA / "raw_sha256_proof.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    archive = Path(raw["archive_path"])
    archive_bytes = archive.stat().st_size if archive.is_file() else None
    text = f"""# اثبات عدم تغییر داده خام — SHA-256 قبل و بعد

## آرشیو اصلی
- مسیر: `release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz`
- اندازه: {n(archive_bytes)} بایت
- SHA-256 قبل از اجرا: `{raw['archive_sha256_before']}`
- SHA-256 بعد از اجرا: `{raw['archive_sha256_after']}`
- نتیجه: {'یکسان — آرشیو تغییر نکرد' if raw['archive_unchanged'] else 'تغییر کرده'}
- تطبیق با sidecar (`XAUUSD_COMPLETE_DATA.tar.gz.sha256`): {'بله' if validation['metadata_integrity']['sidecar_match'] else 'خیر'}

## فایل‌های استخراج‌شده بررسی‌شده
- تعداد کل فایل‌های بررسی‌شده: {n(raw['file_count'])} = {n(raw['raw_csv_count'])} فایل CSV خام + {n(raw['metadata_count'])} فایل کنترل (`README.md`، `manifest.json`، `manifest.csv`، `SHA256SUMS.txt`)
- فایل‌های بدون تغییر (هش قبل = هش بعد): {n(raw['files_unchanged'])} از {n(raw['file_count'])}
- فایل‌های تغییرکرده: {len(raw['changed_files'])}
- تطبیق همه ۵۶۶ فایل CSV با manifest: {'بله' if validation['checks']['file_hashes_match_manifest'] else 'خیر'}
- تطبیق همه ۵۶۶ فایل CSV با SHA256SUMS: {'بله' if not any('SHA256SUMS' in e for e in validation['validation_errors']) else 'خیر'}
- جدول کامل ۵۷۰ ردیف با هش قبل/بعد: `data/raw_sha256_proof.csv`
- JSON کامل قبل/بعد: `data/raw_sha256_before_after.json`
- خروجی خام مستقل دیگری در Workspace حذف/بازنویسی/اصلاح نشد؛ استخراج این اجرا فقط در پوشه موقت `/tmp` انجام و سپس پاک شد.
"""
    write("07_raw_sha256_proof.md", text)


def build_01_validation(d: dict) -> None:
    v = d["validation"]
    order = v["global_timestamp_order"]
    align = v["bid_ask_alignment"]
    checks = v["checks"]
    rows = [
        ("SHA-256 آرشیو با sidecar", checks["archive_sha256_vs_sidecar"]),
        ("هش فایل‌های کنترل (README، manifest.json، manifest.csv)", checks["metadata_checksums_ok"]),
        ("حضور همه فایل‌های manifest بدون فایل اضافه/کم", checks["manifest_files_present"]),
        ("هش ۵۶۶ فایل CSV مطابق manifest", checks["file_hashes_match_manifest"]),
        ("تعداد ردیف ۵۶۶ فایل مطابق manifest", checks["row_counts_match_manifest"]),
        ("اندازه بایت ۵۶۶ فایل مطابق manifest", checks["bytes_match_manifest"]),
        ("هدر دقیق `timestamp,open,high,low,close,volume`", checks["headers_exact"]),
        ("همه مقادیر OHLCV عددی و متناهی (NaN/Inf صفر)", checks["all_ohlcv_numeric_and_finite"]),
        ("همه قیمت‌های OHLC مثبت", checks["all_prices_positive"]),
        ("هندسه OHLC: `high >= max(open,close,low)` و `low <= min(open,close,high)` و `high >= low`", checks["ohlc_geometry_valid"]),
        ("Volume منفی صفر", checks["volume_non_negative"]),
        ("Timestamp تکراری صفر", checks["no_duplicate_timestamps"]),
        ("ترتیب صعودی اکید timestamp", checks["strictly_increasing_timestamps"]),
        ("همه timestampها مضرب دقیقه (۶۰٬۰۰۰ms)", checks["all_timestamps_minute_aligned"]),
        ("همه timestampها داخل پنجره ماه فایل", checks["all_timestamps_inside_file_month"]),
        ("تطبیق دقیق timestampهای Bid و Ask", checks["bid_ask_timestamps_identical"]),
        ("Spread منفی در هیچ‌یک از چهار فیلد OHLC صفر", checks["no_negative_spread"]),
    ]
    table = "\n".join(f"| {label} | {'PASS' if ok else 'FAIL'} |" for label, ok in rows)
    text = f"""# ۱) اعتبارسنجی کامل OHLCV — ۵۶۶ فایل

## نتیجه
**وضعیت کنترل ساختاری: {v['verdict']}** — {n(v['files_checked'])} فایل CSV، {n(v['rows_total'])} ردیف ({n(v['rows_bid'])} BID + {n(v['rows_ask'])} ASK)، {len(v['validation_errors'])} خطای ساختاری.

- منبع: آرشیو موجود `XAUUSD_COMPLETE_DATA.tar.gz` (SHA-256 ثابت `{v['archive_sha256']}`)؛ بدون دانلود مجدد و بدون تغییر داده خام.
- بازه: `{order['first_timestamp_utc']}` تا `{order['last_timestamp_utc']}`؛ ۲۸۳ ماه، ۵۶۶ فایل (۲۸۳ BID + ۲۸۳ ASK).
- روش: اعتبارسنجی خط‌به‌خط سخت‌گیرانه با Python (بدون `dropna`، بدون مرتب‌سازی خودکار، بدون حذف تکرار، بدون اصلاح داده).
- کد: `scripts/audit_xauusd_complete_archive.py`؛ تست واحد: `tests/test_audit_xauusd_complete_archive.py` (۲۵ تست PASS، شامل ۶ تست regression مرز launch آوریل ۲۰۱۱ و ۲ تست regression کشف ۷۷ دقیقه انتهای سشن).
- جزئیات هر ۵۶۶ فایل: `data/ohlcv_validation.json` و `data/ohlcv_file_results.csv`.

## چک‌لیست کنترل‌ها
| کنترل | نتیجه |
|---|---|
{table}

## آمار تفصیلی
| شاخص | BID | ASK |
|---|---:|---:|
| تعداد فایل | ۲۸۳ | ۲۸۳ |
| تعداد ردیف | {n(v['rows_bid'])} | {n(v['rows_ask'])} |
| حجم بایت CSV | {n(v['bytes_bid'])} | {n(v['bytes_ask'])} |
| ردیف Volume صفر (کل) | {n(v['zero_volume_rows_bid'])} | {n(v['zero_volume_rows_ask'])} |
| Volume صفر با OHLC مسطح (filler) | {n(v['zero_volume_flat_rows_bid'])} | {n(v['zero_volume_flat_rows_ask'])} |
| Volume صفر با OHLC غیرمسطح | {n(v['zero_volume_nonflat_rows_bid'])} | {n(v['zero_volume_nonflat_rows_ask'])} |
| OHLC مسطح با Volume مثبت | {n(v['flat_positive_volume_rows_bid'])} | {n(v['flat_positive_volume_rows_ask'])} |
| ردیف active (تغییر قیمت یا Volume>0) | {n(v['active_rows_bid'])} | {n(v['active_rows_ask'])} |

- ردیف تکراری: `{order['duplicate_timestamps']}`؛ خروج از ترتیب: `{order['out_of_order_steps']}`؛ timestamp غیرهم‌تراز با دقیقه: `{order['non_minute_steps']}`.
- خطاهای شمارش‌شده: `{json.dumps(v['error_counts'], ensure_ascii=False)}`؛ نمونه خطا: `{len(v['validation_errors'])}` مورد (هیچ).
- هر ۵۶۶ فایل با manifest (تعداد ردیف، بایت، first/last timestamp، SHA-256) و با `SHA256SUMS.txt` مطابق‌اند؛ هش قبل/بعد همه یکسان است (`07_raw_sha256_proof.md`).

## تطبیق دقیق Bid و Ask
- تطبیق timestamp در هر ۲۸۳ ماه: `{align['months_identical_timestamps']}/۲۸۳`؛ کل ردیف‌ها: BID `{n(order['rows_bid'])}` = ASK `{n(order['rows_ask'])}`؛ timestampهای فقط-BID/فقط-ASK: صفر.
- Spread منفی در `open/high/low/close`: `{align['negative_spread_by_field']}`؛ spread منفی close: `{align['negative_spread_rows']}`؛ spread صفر close: `{n(align['zero_close_spread_rows'])}`.
- میانگین spread کل: `{align['mean_close_spread_sum'] / align['mean_close_spread_months']:.6f}`؛ کمینه: `{align['min_close_spread']:.6f}`؛ بیشینه: `{align['max_close_spread']:.6f}`.
- اختلاف Volume بین BID و ASK: `{n(align['volume_diff_rows'])}` ردیف. طبق FAQ رسمی Dukascopy، Volume مجموع حجم‌های Best Bid یا Best Ask در دوره است (حجم سمت سفارش، نه executed trade volume). Bid و Ask دو سمت متفاوت دفتر سفارش‌اند؛ بنابراین اختلاف Volume بین دو سمت خطا نیست و فقط ثبت می‌شود.

## نکات مرزی (خطا نیستند)
- Volume صفر غیرمسطح ۱۷+۱۷ ردیف ژوئیه ۲۰۱۵: جزئیات در `05_volume_2015_07.md`؛ مقدار خام دست‌نخورده است.
- ردیف‌های OHLC مسطح با Volume مثبت ({n(v['flat_positive_volume_rows_bid'])} BID / {n(v['flat_positive_volume_rows_ask'])} ASK): در محدوده قواعد OHLCV خطا نیستند، ولی معنای Volume آن‌ها با سند مستقل تأیید نشده و در هشدارها ثبت شده‌اند.
- شکاف‌های زمانی: در `02_gap_classification_812.md` و `03_monthly_coverage_127.md`؛ شکاف زمانی «خطای ساختاری ردیف» نیست، اما در پوشش مورد انتظار بررسی شده است.
"""
    write("01_ohlcv_validation.md", text)


def build_02_gaps(d: dict) -> None:
    g = d["gaps"]
    m = d["monthly"]
    rec = monthly_live_reconciliation(m, g)
    part = g["minute_partition_of_697020"]
    live = g["live_partition"]
    pre = g["prelaunch_partition"]
    live_gaps = [x for x in g["gaps_812"] if not x["prelaunch_unverified"]]
    live_rows = []
    for x in live_gaps:
        live_rows.append(
            f"| {x['gap_id']} | {x['last_present_utc']} | {x['next_present_utc']} | {x['missing_minutes']} | "
            f"{x['expected_open_missing_minutes']} | {x['official_holiday_minutes']} | {x['live_regular_closure_minutes']} | "
            f"{x['live_filler_rows_missing_minutes']} | {x['unresolved_live_missing_minutes']} |"
        )
    longest = sorted(g["gaps_812"], key=lambda x: -x["missing_minutes"])[:10]
    longest_rows = []
    for x in longest:
        longest_rows.append(
            f"| {x['gap_id']} | {x['missing_start_utc']} | {x['next_present_utc']} | {x['missing_minutes']} | "
            f"{'PRE_LAUNCH_UNVERIFIED' if x['prelaunch_unverified'] else 'POSSIBLE_EXTRACTION_GAP'} | "
            f"{'بله' if x['prelaunch_weekly_profile'] else 'خیر'} |"
        )
    crosses_month = sum(1 for x in g["gaps_812"] if x["crosses_month_boundary"])
    crosses_month_min = sum(x["missing_minutes"] for x in g["gaps_812"] if x["crosses_month_boundary"])
    crosses_year = sum(1 for x in g["gaps_812"] if x["crosses_year_boundary"])
    evidence_rows = "\n".join(
        f"| `{e['path'].split('/')[-1]}` | `{e['sha256']}` | {e['entries']} |"
        for e in g["evidence_files"]
    )
    se = g["session_end_expected_open"]
    se_rec = se.get("reconciliation", {})
    se_rows = "\n".join(
        f"| {r['gap_id']} | {r['month']} | {r['last_present_utc']} | {r['missing_start_utc']} | "
        f"{r['missing_start_new_york_local']} | {r['session_end_status']} | "
        f"{'بله' if r['session_end_possible_data_gap'] else 'خیر'} | {r['model_closure_class']} |"
        for r in se["rows"]
    )
    review = g["live_gap_21_notice_review"]
    notice_rows = "\n".join(
        f"| `{x['id']}` | {x['title']} | {x['url']} |"
        for x in review["official_notice_sources"]
    )
    review_rows = "\n".join(
        f"| {r['gap_id']} | {r['missing_start_utc']} | {r['missing_end_inclusive_utc']} | "
        f"{r['unresolved_live_missing_minutes']} | {', '.join(r['reviewed_official_notices'])} | "
        f"{r['decision']} | {r['reason']} |"
        for r in review["rows"]
    )
    text = f"""# ۲) طبقه‌بندی ۸۱۲ شکاف حل‌نشده — ۶۹۷٬۰۲۰ دقیقه در هر سمت

## جمع کل شکاف‌های آرشیو
- کل شکاف‌های timestamp (فاصله > ۱ دقیقه بین ردیف‌های موجود): **{n(g['total_gap_runs'])} ران / {n(g['total_gap_minutes'])} دقیقه** در هر سمت.
- شکاف‌هایی که مدل سشن زنده آن‌ها را به‌عنوان بستن عادی/تعطیلات/توقف تاریخ‌دار می‌شناسد (شکاف‌های پذیرفته‌شده مدل): **{n(g['model_classified_gap_runs'])} ران / {n(g['model_classified_gap_minutes'])} دقیقه**.
- شکاف‌های حل‌نشده مدل زنده: **{n(g['unclassified_gap_runs'])} ران / {n(g['unclassified_gap_minutes'])} دقیقه** در هر سمت — مطابق مبنای ۲۰۲۶-۱۲-۱۶: `{g['reference_check']['unclassified_runs_match']}` و `{g['reference_check']['unclassified_minutes_match']}`.
- ران‌های ۸۱۲ که از مرز ماه می‌گذرند: {crosses_month} ران / {n(crosses_month_min)} دقیقه؛ از مرز سال: {crosses_year} ران.
- فهرست کامل ۸۱۲: `data/gaps_812.csv`؛ فهرست کامل ۱٬۶۳۲: `data/gaps_all_1632.csv`؛ JSON: `data/gap_classification.json`.

## افراز دقیق ۶۹۷٬۰۲۰ دقیقه (بدون هم‌پوشانی)
| دسته | دقیقه در هر سمت | ران‌های درگیر | مدرک / توضیح |
|---|---:|---:|---|
| تعطیلات رسمی دارای سند تاریخ‌دار (`OFFICIAL_MARKET_HOLIDAY`) | {n(part['official_market_holiday'])} | {g['run_count_by_evidence_layer'].get('official_holiday_minutes', 0)} | فقط بازه‌های تاریخ‌دار فایل breaks ارائه‌دهنده و overrideهای رسمی دارای منبع بیرونی/CME؛ فقط {live['gaps_with_official_holiday']} ران به این پنجره‌ها می‌رسند |
| توقف یا تغییر ساعات معاملاتی تاریخ‌دار (`TRADING_HALT_OR_SESSION_CHANGE`) | {n(part['trading_halt_or_session_change'])} | {g['run_count_by_evidence_layer'].get('trading_halt_minutes', 0)} | هیچ دقیقه‌ای از ۸۱۲ در بازه halt تاریخ‌دار جداگانه نیفتاد |
| تعطیلی عادی بازار در دوره زنده (`NORMAL_MARKET_CLOSURE`) | {n(part['normal_market_closure_live'])} | {g['run_count_by_evidence_layer'].get('live_regular_closure_minutes', 0)} | بستن آخر هفته/روزانه مدل زنده؛ {n(part['of_which_live_filler_rows_normally_emitted'])} دقیقه از آن مربوط به ردیف‌های filler است که در آرشیو معمولاً وجود دارند |
| بستن مبتنی بر شاهد آرشیوی بدون سند بیرونی | {n(part['unknown_archive_derived_closure'])} | {g['run_count_by_evidence_layer'].get('archive_derived_closure_minutes', 0)} | صفر |
| تعطیلات fallback آمریکا خارج از پوشش تقویم ارائه‌دهنده | {n(part['us_holiday_fallback_closure'])} | {g['run_count_by_evidence_layer'].get('us_holiday_fallback_minutes', 0)} | صفر |
| **نامشخص — پیش از launch (`UNKNOWN_PRE_LAUNCH_UNVERIFIED`)** | **{n(part['unknown_prelaunch_unverified'])}** | {pre['runs']} | {n(pre['minutes'])} دقیقه در ۷۹۱ ران؛ ۴۱۴ ران با الگوی آخر هفته (۶۷۵٬۸۰۰ دقیقه) + ۳۷۷ ران حفره داخل سشن (۱٬۵۴۳ دقیقه)؛ بدون سند pre-2011 هیچ‌کدام «تعطیلی» تأیید نمی‌شود |
| **احتمال شکاف استخراج — حل‌نشده در دوره زنده (`POSSIBLE_EXTRACTION_GAP`)** | **{n(part['unresolved_live_missing_active_possible_extraction_or_source_gap'])}** | {live['runs']} | {n(live['minutes'])} دقیقه در ۲۱ ران؛ همه ۶۲۵ دقیقه از دقایق expected-open است؛ ماهیت «استخراج» یا «منبع داده» اثبات نشده و در دسته نامشخص عملی باقی می‌ماند |
| شکاف واقعی داده با اثبات از منبع (`REAL_DATA_GAP`) | {n(part['real_data_gap_confirmed_at_source'])} | 0 | بدون tick/سند ارائه‌دهنده قابل اثبات نیست؛ ادعای قطعی نمی‌شود |
| **جمع افراز** | **{n(g['minute_partition_sum'])}** | — | `minute_partition_ok = {g['minute_partition_ok']}` |

> جمع دقیق: {n(part['official_market_holiday'])} + {n(part['trading_halt_or_session_change'])} + {n(part['normal_market_closure_live'])} + {n(part['unknown_archive_derived_closure'])} + {n(part['us_holiday_fallback_closure'])} + {n(part['unknown_prelaunch_unverified'])} + {n(part['unresolved_live_missing_active_possible_extraction_or_source_gap'])} = **{n(g['minute_partition_sum'])}** دقیقه = ۶۹۷٬۰۲۰. «{n(part['of_which_live_filler_rows_normally_emitted'])} دقیقه filler» زیرمجموعه تعطیلی عادی است و دوباره جمع نمی‌شود.

## تفکیک دو بخش اصلی
### الف) ۷۹۱ ران پیش از ۲۰۱۱-۰۴-۱۰T۲۲:۰۰Z — نامشخص (UNVERIFIED)
- جمع: **{n(pre['minutes'])} دقیقه** در **{pre['runs']} ران**.
- ۴۱۴ ران با پروفایل آخر هفته (پایان جمعه تا شروع یکشنبه/دوشنبه ۰۰:۰۰ UTC): **۶۷۵٬۸۰۰ دقیقه**.
- ۳۷۷ ران حفره‌ای داخل محدوده مدل/روزانه (عمدتاً انتهای روز ۲۳:xx UTC): **۱٬۵۴۳ دقیقه**.
- هیچ‌کدام بدون سند رسمی pre-2011 به تعطیلی نسبت داده نشد؛ این بخش «شکاف واقعی» یا «استخراج» هم اثبات نمی‌شود و UNKNOWN_PRE_LAUNCH_UNVERIFIED می‌ماند.

### ب) ۲۱ ران دوره زنده (پس از launch) — تفکیک لایه‌ای
- جمع کل این ۲۱ ران: **{n(live['minutes'])} دقیقه**.
- داخل بازه‌های تعطیلات رسمی تاریخ‌دار: **{n(live['official_market_holiday_minutes'])} دقیقه** (`{live['gaps_with_official_holiday']}` ران).
- داخل بستن عادی مدل زنده: **{n(live['normal_market_closure_live_minutes'])} دقیقه** (`{live['gaps_with_regular_closure']}` ران)؛ از آن {n(live['of_which_live_filler_rows_normally_emitted'])} دقیقه filler.
- خارج از هر بستن تاریخ‌دار/مدل و بنابراین حل‌نشده: **{n(live['unresolved_live_missing_minutes'])} دقیقه** (تمام ۶۲۵ دقیقه expected-open) در ۲۱ ران.
- بررسی ماهانه همین ۶۲۵ دقیقه را چنین تفکیک می‌کند: **{n(rec['inside'].get('ACTIVE_SESSION_MISSING', 0))} دقیقه active-session** + **{n(rec['inside'].get('DOCUMENTED_CLOSURE_BOUNDARY_MISSING', 0))} دقیقه چسبیده به مرز بستن مستند**. (مبنای تفکیک: `03_monthly_coverage_127.md`.)

| Gap ID | آخرین ردیف موجود UTC | ردیف بعدی موجود UTC | کل مفقود (دقیقه) | expected-open مفقود | تعطیلات رسمی | بستن عادی زنده | از آن filler | حل‌نشده زنده |
|---:|---|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(live_rows)}

### بازبینی اطلاعیه‌های رسمی Dukascopy برای هر ۲۱ شکاف زنده
- جمع: **{review['summary']['runs']} ران / {n(review['summary']['unresolved_minutes'])} دقیقه حل‌نشده**؛ تعطیلی جدید مستندشده: **{review['summary']['newly_accepted_documented_closure_minutes']} دقیقه**؛ پس از بازبینی: **{review['summary']['unresolved_runs_after_review']} ران / {n(review['summary']['unresolved_minutes_after_review'])} دقیقه همچنان `UNRESOLVED`**.
- قاعده: فقط تعطیلی‌ای پذیرفته می‌شود که تاریخ، ساعت و نماد XAU/USD در اطلاعیه رسمی Dukascopy منطبق باشد. هیچ شکافی با forward-fill پر یا کندل ساخته نشد.

| شناسه اطلاعیه | عنوان | URL |
|---|---|---|
{notice_rows}

| Gap ID | بازه حل‌نشده UTC | دقیقه حل‌نشده | اطلاعیه‌های بررسی‌شده | تصمیم | دلیل |
|---:|---|---:|---|---|---|
{review_rows}

### ج) کشف جدید ۷۷ دقیقه expected-open در انتهای سشن — `EXPECTED_OPEN_MISSING_AT_SESSION_END`
- **{se['runs']} ران / {n(se['minutes'])} دقیقه** در `gaps_all_1632.csv` دارای `model_classified=True` و `expected_open_missing_minutes=1` هستند؛ همه در جدول `data/session_end_expected_open_77.csv` و JSON `data/gap_classification.json` ثبت شده‌اند.
- **چرا تلورانس ۲ دقیقه‌ای آن‌ها را پذیرفت:** مدل بستن عادی را با تلورانس ±۲ دقیقه گسترش می‌دهد. بسته‌شدن آخر هفته از ساعت ۱۷:۰۰ نیویورک شروع می‌شود؛ آخرین ردیف موجود ۱۶:۵۸ و دقیقه مفقود ۱۶:۵۹–۱۷:۰۰ نیویورک است. با تلورانس ۲ دقیقه، شروع پنجره بستن به ۱۶:۵۸ می‌رسد و کل شکاف آخر هفته پذیرفته می‌شود؛ در نتیجه دقیقه expected-open ۱۶:۵۹ پنهان می‌شود. همین مکانیزم ۲ دقیقه پنجشنبه ۱۶:۵۹ را پیش از بستن مستند Good Friday پذیرفته است.
- **تطبیق با ساعات رسمی Dukascopy:** طبق صفحه رسمی Trading Hours و JForex Trading Sessions، XAU/USD از ۱۸:۰۰ تا ۱۷:۰۰ به وقت `America/New_York` باز است (جمعه ۱۷:۰۰ نیویورک = ۲۱:۰۰ UTC تابستان / ۲۲:۰۰ UTC زمستان). دقیقه ۱۶:۵۹–۱۷:۰۰ آخرین دقیقه expected-open است، نه تعطیلی.
- **وضعیت مستقل:** همه ۷۷ دقیقه با وضعیت `{se['status']}` و `possible_data_gap=True` ثبت شدند؛ هیچ‌کدام بدون سند به تعطیلی تبدیل نشد. {se['friday_session_end_runs']} ران جمعه ۱۶:۵۹ و {se['other_session_end_runs']} ران پنجشنبه ۱۶:۵۹ قبل از Good Friday هستند.
- **Reconcile بدون دوباره‌شماری:** missing expected-open ماهانه **{n(se_rec.get('monthly_missing_expected_open_minutes'))}** = expected-open داخل ۸۱۲ شکاف **{n(se_rec.get('in_unclassified_812_expected_open_minutes'))}** + این ۷۷ دقیقه **{n(se_rec.get('in_model_accepted_session_end_gaps_minutes'))}**؛ جمع **{n(se_rec.get('sum_of_both'))}** (`no_double_counting={se_rec.get('no_double_counting')}`).
- **تفکیک post-launch پس از طبقه‌بندی جدید:** {n(se_rec.get('postlaunch_minutes'))} = {n(se_rec.get('postlaunch_active_session_minutes'))} active-session + {n(se_rec.get('postlaunch_closure_boundary_minutes'))} closure-boundary + {n(se_rec.get('postlaunch_session_end_minutes'))} `EXPECTED_OPEN_MISSING_AT_SESSION_END`؛ جمع علت‌ها {n(se_rec.get('postlaunch_cause_sum'))} (`no_double_counting={se_rec.get('no_double_counting')}`).

| Gap ID | ماه | آخرین ردیف UTC | دقیقه مفقود UTC | زمان محلی NY | وضعیت | احتمال شکاف داده | مدل |
|---:|---|---|---|---|---|---|---|
{se_rows}

## ۱۰ شکاف طولانی‌تر از ۸۱۲
| Gap ID | شروع مفقود UTC | ردیف بعدی UTC | دقیقه | دسته | پروفایل آخر هفته؟ |
|---:|---|---|---:|---|---|
{chr(10).join(longest_rows)}

## قواعد انتساب و شواهد
- هیچ شکافی صرفاً بر اساس «الگوی آخر هفته» به تعطیلی نسبت داده نشد؛ فقط بازه‌های تاریخ‌دار زیر استفاده شد:
  - تقویم breaks ارائه‌دهنده Dukascopy: ۸۷ ورودی، پوشش `2018-07-04` تا `2026-12-01` (خارج از این پوشش فقط fallback تعطیلات آمریکا برای مدل، و برای ۸۱۲ عملاً صفر دقیقه).
  - فایل manual یک ورودی (Thanksgiving 2017) و فایل override تاریخ‌دار ۳۲ ورودی (شروع از ۲۰۱۱-۱۲) شامل close/truncate/boundary_print؛ ورودی‌های archive-derived به‌عنوان شاهد رسمی طبقه‌بندی نشدند.
- هش فایل‌های شاهد:
| فایل | SHA-256 | تعداد ورودی |
|---|---|---:|
{evidence_rows}
- فایل override جدید `data/calendar/xauusd_documented_overrides_2026-12-16.json` از شاخه fix کپی شد و `market_sessions.py` این شاخه دست‌نخورده ماند (مدل در اسکریپت audit خودکفا پیاده‌سازی شده است).
- مدل زنده برای شناسایی ۸۲۰ شکاف پذیرفته‌شده از تلورانس ۲ دقیقه استفاده می‌کند؛ ۷۷ ران آن دارای ۱ دقیقه expected-open در ۱۶:۵۹ نیویورک هستند که اکنون با وضعیت مستقل `EXPECTED_OPEN_MISSING_AT_SESSION_END` و احتمال شکاف داده ثبت شده‌اند (بخش ج بالا و `03_monthly_coverage_127.md`).
"""
    write("02_gap_classification_812.md", text)


def build_03_monthly(d: dict) -> None:
    m = d["monthly"]
    g = d["gaps"]
    totals = m["totals"]
    april = totals["april_2011"]
    rec = monthly_live_reconciliation(m, g)
    incomplete = [r for r in m["months_detail"] if r["missing_expected_open_minutes"] > 0]
    rows = []
    for r in incomplete:
        causes = " + ".join(f"{k}={v}" for k, v in sorted(r["missing_cause_minutes"].items()))
        final = r.get("final_status", "")
        phase = "mixed (pre+post)" if r.get("transition_month") else ("pre-launch" if r["regime"] == "PRE_LAUNCH_UNVERIFIED" else "post-launch")
        dst = "; ".join(t["utc"] + " " + t["kind"] for t in r["dst_transitions"]) or "—"
        rows.append(
            f"| {r['month']} | {r['regime']} | {phase} | {r['expected_open_minutes']:,} | {r['observed_expected_open_minutes']:,} | "
            f"{r['missing_expected_open_minutes']:,} | {r.get('prelaunch_missing_expected_open_minutes', 0):,} | "
            f"{r.get('postlaunch_missing_expected_open_minutes', 0):,} | {r['missing_runs']} | {causes} | {final} | {dst} |"
        )
    closure_only = [r["month"] for r in incomplete if r["regime"] == "LIVE_MODEL_KNOWN" and set(r["missing_cause_minutes"]) == {"DOCUMENTED_CLOSURE_BOUNDARY_MISSING"}]
    active_months = [r["month"] for r in incomplete if r["regime"] == "LIVE_MODEL_KNOWN" and "ACTIVE_SESSION_MISSING" in r["missing_cause_minutes"]]
    session_end_months = [r["month"] for r in incomplete if "EXPECTED_OPEN_MISSING_AT_SESSION_END" in r["missing_cause_minutes"]]
    recovery_live_months = [r["month"] for r in incomplete if r["regime"] == "LIVE_MODEL_KNOWN" and set(r["missing_cause_minutes"]) != {"DOCUMENTED_CLOSURE_BOUNDARY_MISSING"}]
    transition_months = [r["month"] for r in m["months_detail"] if r["regime"] == "LAUNCH_TRANSITION"]
    transition_incomplete = [r for r in incomplete if r["regime"] == "LAUNCH_TRANSITION"]
    dst_months = [x for x in m["session_model"]["dst_transition_months"]]
    dst_examples = []
    for x in dst_months:
        for t in x["transitions"]:
            if t["utc"].startswith(("2004-04-04", "2006-10-29", "2007-03-11", "2024-03-10", "2024-11-03")):
                dst_examples.append(f"- `{t['utc']}` — {t['kind']} — {t['historical_rule']} — قبل: `{t['local_before']}`، بعد: `{t['local_after']}`")
    text = f"""# ۳) بررسی ۱۲۷ ماه ناقص و مدل ساعات معاملاتی

## خلاصه کل ۲۸۳ ماه (۲۰۰۳-۰۵ تا ۲۰۲۶-۱۱)
| شاخص | مقدار (هر سمت) |
|---|---:|
| دقایق مورد انتظار مدل | {n(totals['expected_open_minutes'])} |
| دقایق مشاهده‌شده در زمان‌های مورد انتظار | {n(totals['observed_expected_open_minutes'])} |
| دقایق مفقود در زمان‌های مورد انتظار | **{n(totals['missing_expected_open_minutes'])}** در **{n(totals['missing_runs'])}** ران |
| ماه‌های ناقص | **{totals['incomplete_months']}** = {totals['incomplete_prelaunch_months']} پیش از launch + {totals['incomplete_transition_months']} ماه گذار (۲۰۱۱-۰۴) + {totals['incomplete_live_months']} دوره زنده پس از گذار |
| ماه‌های کامل expected-open | {totals['complete_months']} = {totals['complete_live_months']} دوره زنده + {totals['complete_prelaunch_months']} پیش از launch (که همچنان UNVERIFIED هستند) + {totals['complete_transition_months']} گذار |
| ماه‌های ناقص دوره زنده (پس از گذار) | {totals['incomplete_live_months']} ماه = {len(recovery_live_months)} ماه با active/session-end missing + {len(closure_only)} ماه فقط مرزیِ بستن مستند |
| دقایق مفقود پیش از launch | {n(totals['missing_prelaunch_minutes'])} (UNVERIFIED، همه در ماه‌های خالص پیش از launch) |
| دقایق مفقود پس از launch (شامل ماه گذار) | **{n(totals['missing_postlaunch_minutes'])}** = {n(totals['missing_postlaunch_active_session_minutes'])} active-session + {n(totals['missing_postlaunch_closure_boundary_minutes'])} مرز بستن مستند + {n(totals['missing_postlaunch_session_end_minutes'])} expected-open-at-session-end |
| دقایق مفقود ماه‌های زنده پس از گذار | {n(totals['missing_live_minutes'])} = {n(totals['missing_live_active_session_minutes'])} active-session + {n(totals['missing_live_closure_boundary_minutes'])} مرز بستن مستند + {n(totals['missing_live_session_end_minutes'])} expected-open-at-session-end |
| ماه گذار ۲۰۱۱-۰۴ | expected {april['expected_open_minutes']:,} / observed {april['observed_expected_open_minutes']:,} / missing {april['missing_expected_open_minutes']:,}؛ پیش از launch: مفقود {april['prelaunch_missing_expected_open_minutes']}؛ پس از launch: مفقود {april['postlaunch_missing_expected_open_minutes']} ({april['postlaunch_active_session_missing_minutes']} active-session)؛ وضعیت `{april['final_status']}` |

- مطابقت با مبنای ۲۰۲۶-۱۲-۱۶: تعداد ماه‌های ناقص `{m['reference_check']['incomplete_months_match']}`، مجموع مفقود `{m['reference_check']['missing_minutes_match']}` (۱۲۷ ماه، ۴٬۸۸۵ دقیقه)؛ تطبیق تفکیک جدید: pre-launch `{m['reference_check']['prelaunch_missing_minutes_match']}` (۴٬۱۸۳)، post-launch `{m['reference_check']['postlaunch_missing_minutes_match']}` (۷۰۲ = ۳۹۰ active-session + ۲۳۵ closure-boundary + ۷۷ expected-open-at-session-end)؛ هر سه تطبیق علت `True`: closure-boundary `{m['reference_check']['postlaunch_closure_boundary_minutes_match']}` (۲۳۵)، active-session `{m['reference_check']['postlaunch_active_session_minutes_match']}` (۳۹۰)، session-end `{m['reference_check']['postlaunch_session_end_minutes_match']}` (۷۷)؛ reconcile علت‌ها `{m['reference_check']['postlaunch_causes_reconcile']}` و آوریل ۲۰۱۱ `{m['reference_check']['april_2011_postlaunch_active_minutes_match']}` (۱ دقیقه active پس از launch).
- همه ۲۸۳ ماه با expected/observed/missing و تفکیک فاز pre/post در `data/monthly_coverage.csv` و `data/monthly_coverage.json`؛ جدول زیر هر ۱۲۷ ماه ناقص را نشان می‌دهد.
- ماه‌های `LAUNCH_TRANSITION`: {', '.join(transition_months)}؛ حسابداری رژیم در timestamp دقیق `2011-04-10T22:00:00Z` تفکیک شده و ۲۰۱۱-۰۴ ماه مختلط است.
- ماه‌های `INCOMPLETE_CLOSURE_ONLY` ({len(closure_only)} ماه): {', '.join(closure_only)}.
- ماه‌های دارای active-session missing در دوره زنده پس از گذار ({len(active_months)} ماه): {', '.join(active_months)}؛ به‌علاوه ماه گذار ۲۰۱۱-۰۴ با ۱ دقیقه active-session missing پس از launch.
- ماه‌های دارای `EXPECTED_OPEN_MISSING_AT_SESSION_END` ({len(session_end_months)} ماه): {', '.join(session_end_months)}.

## مدل ساعات معاملاتی، DST و تغییرات تاریخی
- `GOLD_LIVE_LAUNCH_UTC = 2011-04-10T22:00:00Z`؛ مرز launch در timestamp دقیق اعمال شد: ماه‌های پیش از ۲۰۱۱-۰۴ خالص `PRE_LAUNCH_UNVERIFIED`، ماه ۲۰۱۱-۰۴ مختلط `LAUNCH_TRANSITION` (فاز pre از `2011-04-01T00:00:00Z` تا `2011-04-10T22:00:00Z` و فاز post از `2011-04-10T22:00:00Z` تا `2011-05-01T00:00:00Z`) و ماه‌های پس از آن `LIVE_MODEL_KNOWN`. در کل ۹۵ ماه خالص pre-launch + ۱ ماه transition + ۱۸۷ ماه live.
- ساعات منظم زنده: یکشنبه ۱۸:۰۰ تا جمعه ۱۷:۰۰ به وقت `America/New_York`؛ استراحت روزانه دوشنبه–جمعه ۱۷:۰۰–۱۸:۰۰ NY. تغییر ساعت با `zoneinfo` و تاریخ واقعی DST اعمال شد:
  - پیش از ۲۰۰۷: شروع یکشنبه اول آوریل، پایان یکشنبه آخر اکتبر.
  - از ۲۰۰۷: شروع یکشنبه دوم مارس، پایان یکشنبه اول نوامبر.
- تعداد ماه‌های دارای گذار DST در بازه: {len(dst_months)}؛ نمونه‌های تأییدشده:
{chr(10).join(dst_examples)}
- شواهد تاریخ‌دار: تقویم breaks ارائه‌دهنده (۸۷ ورودی) از `2018-07-04` تا `2026-12-01`؛ overrideهای تاریخ‌دار از ۲۰۱۱-۱۲؛ fallback تعطیلات آمریکا فقط خارج از پوشش تقویم ارائه‌دهنده؛ truncate/close/boundary_print اعمال شد.
- محدودیت: برای پیش از ۲۰۱۱ سند ساعات تاریخی وجود ندارد و پروفایل ردیف‌های آرشیو (یکشنبه‌های ناقص و حفره‌های روزانه ۲۳:xx) با مدل زنده یکسان نیست؛ بنابراین اعداد این مدل برای پیش از launch فقط «شمارش تحت مدل» است و صحت سشن تاریخی را اثبات نمی‌کند.
- DST: محاسبه با تغییر واقعی offset نیویورک انجام شد؛ جداول expected-open ماهانه حولگذارهای DST بازتولید شد و با جمع کل ۸٬۳۸۷٬۱۹۴ دقیقه / ۴٬۸۸۵ مفقود مبنا مطابقت دارد.

## تطبیق ۸۱۲ شکاف با ۴٬۸۸۵ دقیقه مفقود ماهانه
- دقایق expected-open مفقود داخل ۸۱۲ شکاف: **۴٬۸۰۸** = ۴٬۱۸۳ پیش از launch + ۶۲۵ پس از launch (در ۲۱ شکاف زنده).
- دقایق expected-open مفقود داخل ۸۲۰ ران پذیرفته‌شده مدل که در طبقه‌بندی قبلی پنهان بود: **۷۷** (۷۷ ران با ۱ دقیقه ۱۶:۵۹ نیویورک). اکنون همه با وضعیت مستقل `EXPECTED_OPEN_MISSING_AT_SESSION_END` ثبت شده‌اند و دیگر در active-session یا closure-boundary شمرده نمی‌شوند.
- جمع: ۴٬۸۰۸ + ۷۷ = **۴٬۸۸۵**.
- از ۴٬۸۸۵ دقیقه بر اساس timestamp/فاز واقعی: **{n(totals['missing_prelaunch_minutes'])}** پیش از launch (`PRE_LAUNCH_UNVERIFIED`)، **{n(totals['missing_postlaunch_minutes'])}** پس از launch = **{n(totals['missing_postlaunch_active_session_minutes'])}** active-session + **{n(totals['missing_postlaunch_closure_boundary_minutes'])}** مرز بستن مستند + **{n(totals['missing_postlaunch_session_end_minutes'])}** `EXPECTED_OPEN_MISSING_AT_SESSION_END`. دقیقه `2011-04-21T23:59:00Z` (ماه گذار ۲۰۱۱-۰۴) پس از launch است و در جمع active-session (۳۹۰) و post-launch (۷۰۲) محاسبه می‌شود؛ در جمع pre-launch صفر است.
- از ۶۲۵ دقیقه حل‌نشده ۲۱ ران زنده: {n(rec['inside'].get('ACTIVE_SESSION_MISSING', 0))} active-session + {n(rec['inside'].get('DOCUMENTED_CLOSURE_BOUNDARY_MISSING', 0))} مرز بستن مستند. {n(sum(rec['outside_812'].values()))} دقیقه پس از launch بیرون از ۸۱۲ (پذیرفته‌شده مدل): {n(rec['outside_812'].get('ACTIVE_SESSION_MISSING', 0))} active-session + {n(rec['outside_812'].get('DOCUMENTED_CLOSURE_BOUNDARY_MISSING', 0))} مرز بستن + {n(rec['outside_812'].get('EXPECTED_OPEN_MISSING_AT_SESSION_END', 0))} session-end؛ جمع هر سه ۷۷ دقیقه است.

## جدول ۱۲۷ ماه ناقص (expected / observed / missing در هر سمت؛ تفکیک فاز pre/post)
| ماه | رژیم | فاز | Expected | Observed | Missing | Missing pre-launch | Missing post-launch | ران مفقود | علت مفقود (دقیقه) | وضعیت نهایی | گذار DST در ماه |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
{chr(10).join(rows)}
"""
    write("03_monthly_coverage_127.md", text)


def build_04_pre2011(d: dict) -> None:
    p = d["pre2011"]
    monthly = d["monthly"]
    pre_expected = sum(r["prelaunch_expected_open_minutes"] for r in monthly["months_detail"] if r["month"] <= "2011-04")
    rows = []
    for y in p["by_year"]:
        rows.append(
            f"| {y['year']} | {y['months']} | {y.get('pure_prelaunch_months', 0)} | {y.get('transition_months', 0)} | {y['bid_files']} | {y['rows_per_side']:,} | {y['bytes_per_side']:,} | "
            f"{y['incomplete_months']} | {y.get('incomplete_prelaunch_months', 0)} | {y.get('incomplete_transition_months', 0)} | "
            f"{y.get('missing_prelaunch_minutes', 0):,} | {y.get('missing_postlaunch_minutes', 0):,} | {y['missing_expected_open_minutes']:,} | {y['missing_runs']} | "
            f"{y['sunday_rows_per_side']:,} | {y['saturday_rows_per_side']} | {y['active_rows_per_side']:,} |"
        )
    text = f"""# ۴) سابقه ۲۰۰۳ تا ۲۰۱۱ — منشأ، پوشش، سازگاری و محدودیت تأیید

## نتیجه
**وضعیت: {p['verdict']}** — ساعات بازار و معنای سشن پیش از ۲۰۱۱-۰۴-۱۰ با سند معتبر قابل تأیید نیست. این بخش از آرشیو «کامل» یا «تعطیلات تأییدشده» اعلام نمی‌شود.

## دامنه و پوشش
- بازه: از `2003-05-05T00:01:00Z` تا `2011-04-10T21:59:00Z`؛ {p['months']} ماه تقویمی ({p['month_range'][0]} تا {p['month_range'][1]}) = {p['pure_prelaunch_months']} ماه خالص پیش از launch + {p['transition_months']} ماه گذار ({', '.join(p['transition_months_list'])} با تقسیم در `2011-04-10T22:00:00Z`)؛ {p['files']} فایل (۹۶ BID + ۹۶ ASK).
- ردیف در هر سمت: **{n(p['rows_per_side'])}**؛ حجم CSV در هر سمت: **{n(p['bytes_per_side'])} بایت**.
- هش همه ۱۹۲ فایل با manifest/SHA256SUMS مطابق است؛ داده خام تغییر نکرده است (تعداد کل ردیف‌های آرشیو ۱۰٬۳۶۴٬۶۴۹ در هر سمت؛ سهم pre-launch حدود {pct(p['rows_per_side']/10364649)}).
- شکاف‌های timestamp این دوره: **{p['gap_runs']} ران / {n(p['gap_minutes'])} دقیقه** (همگی در ۸۱۲ شکاف حل‌نشده؛ شامل {p['weekly_profile_gap_runs']} ران با پروفایل آخر هفته).

## منشأ
- طبق `manifest.json` آرشیو: ارائه‌دهنده `Dukascopy`، ابزار `dukascopy-node@1.52.0`، فید «historical M1 candles, BID and ASK requested separately»، زمان UTC و timestamp میلی‌ثانیه epoch.
- خود فایل‌های خام هیچ metadata مستقل دیگری برای اثبات منشأ pre-2011 ندارند؛ manifest یک ادعای پروژه است، نه سند بیرونی ارائه‌دهنده.
- `GOLD_LIVE_LAUNCH_UTC=2011-04-10T22:00:00Z` یک guard محافظه‌کارانه بر پایه تاریخ راه‌اندازی محصول است؛ سند ساعات تاریخی pre-2011 در مخزن وجود ندارد.
- تقویم breaks تاریخ‌دار ارائه‌دهنده فقط از `2018-07-04` شروع می‌شود؛ نخستین override تاریخ‌دار از ۲۰۱۱-۱۲ است. بنابراین برای ۲۰۰۳ تا ۲۰۱۱-۰۴ هیچ شاهد تاریخ‌دار بستن/تعطیلات وجود ندارد.

## سازگاری زمانی (ساختاری درست، معنای سشن نامعلوم)
- ساختار: همه timestampها UTC، میلی‌ثانیه، دقیقه‌ای، صعودی، بدون تکرار؛ OHLCV در محدوده قواعد است. Bid/Ask دقیقاً هم‌زمان‌اند.
- پروفایل مشاهده‌شده: هیچ ردیف شنبه وجود ندارد (`saturday_rows_per_side=0`)؛ ردیف‌های یکشنبه وجود دارند؛ در ماه‌های کامل pre-launch، آخرین ردیف جمعه و اولین ردیف بعدی یکشنبه/دوشنبه ۰۰:۰۰ UTC است؛ حفره‌های روزانه مکرر حدود ۲۳:xx UTC وجود دارد. این الگو با مدل سشن زنده (بازگشایی یکشنبه ۱۸:۰۰ NY = ۲۲/۲۳ UTC و نبود ردیف یکشنبه پیش از آن) یکسان نیست.
- completeness تحت مدل: {p['incomplete_months']} ماه تقویمی ناقص ({p['incomplete_prelaunch_months']} ماه خالص پیش از launch + {p['incomplete_transition_months']} ماه گذار ۲۰۱۱-۰۴) / {p['complete_months']} ماه کامل تحت مدل (همه ۱۴ ماه کامل، خالص پیش از launch و همچنان UNVERIFIED هستند). مجموع مفقود در این پنجره تقویمی **{n(p['missing_expected_open_minutes_per_side'])} دقیقه** در هر سمت = **{n(p['missing_prelaunch_minutes_per_side'])}** پیش از launch + **{n(p['missing_postlaunch_minutes_per_side'])}** پس از launch (۱ دقیقه `2011-04-21T23:59:00Z`، active-session در ماه گذار). نرخ مفقود پیش از launch نسبت به expected فاز pre: {pct(p['missing_prelaunch_minutes_per_side']/pre_expected)}.

## جدول سالانه pre-launch (ارقام هر سمت BID؛ ASK هم‌الگو)
| سال | ماه تقویمی | ماه خالص pre | ماه transition | فایل BID | ردیف | بایت | ماه ناقص | ناقص pre | ناقص transition | مفقود pre | مفقود post | مجموع مفقود | ران مفقود | ردیف یکشنبه | ردیف شنبه | ردیف active |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

## محدودیت‌های تأییدپذیری
- هیچ سند بیرونی تاریخ‌دار در این پروژه ساعات سشن XAU/USD یا منشأ فید پیش از ۲۰۱۱ را مشخص نمی‌کند.
- تقویم تاریخ‌دار breaks ارائه‌دهنده از `2018-07-04` شروع می‌شود و شواهد override تاریخ‌دار از ۲۰۱۱ آغاز می‌شوند؛ برای pre-2011 شاهدی وجود ندارد.
- پروفایل ردیف‌های pre-launch با سشن زنده مستند متفاوت است (یکشنبه‌های ناقص، حفره‌های روزانه ۲۳:xx UTC)؛ بنابراین نمی‌توان آن را سشن زنده تأیید کرد.
- فایل‌های خام از نظر بایت با manifest سازگار و timestampهای UTC از نظر ساختاری معتبرند؛ اما سلامت ساختاری، معنای ساعات تاریخی را اثبات نمی‌کند.
- بدون سند ارائه‌دهنده یا داده tick مستقل، نه می‌توان ساعات تاریخی را تأیید کرد، نه شکاف‌های pre-launch را «تعطیلی» یا «شکاف واقعی» نامید. تصمیم: حفظ `{p['verdict']}` و عدم استفاده از این دوره به‌عنوان داده کامل/تأییدشده در بک‌تست تا زمان ارائه سند.
- پیشنهاد مرحله بعد (خارج از این ممیزی): دریافت سند رسمی ساعات/تعطیلات تاریخی XAU/USD از ارائه‌دهنده یا منبع مستقل؛ بدون آن هیچ پرکردن یا حدس‌زنی مجاز نیست.
"""
    write("04_pre_2011_provenance.md", text)


def build_05_volume(d: dict) -> None:
    vol = d["volume"]
    bid = vol["july_2015"]["BID"]
    ask = vol["july_2015"]["ASK"]
    # Parse raw context lines for the 17 rows to preserve exact raw strings.
    def raw_rows(side_data):
        out = {}
        for item in side_data["context_lines"]:
            parts = item["raw"].split(",")
            if len(parts) == 6 and parts[0].isdigit():
                out[int(parts[0])] = (item["line"], parts[1:])
        return out
    braw = raw_rows(bid)
    araw = raw_rows(ask)
    spreads = {s["timestamp_utc"]: s["close_spread"] for s in vol["july_2015_spreads"]}
    rows = []
    for row in sorted(bid["zero_volume_nonflat_rows"], key=lambda x: x["timestamp_ms"]):
        ts = row["timestamp_ms"]
        bline, bvals = braw[ts]
        aline, avals = araw[ts]
        rows.append(
            f"| {row['timestamp_utc']} | {ts} | {bline} | {','.join(bvals)} | {aline} | {','.join(avals)} | {spreads.get(row['timestamp_utc'], '—')} |"
        )
    bid_before = next((x["raw"] for x in bid["context_lines"] if x["line"] == min(r["line"] for r in bid["zero_volume_nonflat_rows"]) - 1), "—")
    bid_after = next((x["raw"] for x in bid["context_lines"] if x["line"] == max(r["line"] for r in bid["zero_volume_nonflat_rows"]) + 1), "—")
    ask_before = next((x["raw"] for x in ask["context_lines"] if x["line"] == min(r["line"] for r in ask["zero_volume_nonflat_rows"]) - 1), "—")
    ask_after = next((x["raw"] for x in ask["context_lines"] if x["line"] == max(r["line"] for r in ask["zero_volume_nonflat_rows"]) + 1), "—")
    spreads_all = vol["july_2015_spreads"]
    text = f"""# ۵) بررسی ۱۷ ردیف Volume صفر با کندل غیرمسطح در ژوئیه ۲۰۱۵

## نتیجه
**وضعیت ردیف‌های ژوئیه ۲۰۱۵: {vol['verdict']}** — منشأ این ۱۷ ردیف در هر سمت با شواهد آرشیو قابل تعیین نیست. هیچ مقدار Volume یا OHLC تغییر نکرد و داده خام دقیقاً حفظ شد.
**تعریف Volume طبق سند رسمی Dukascopy: {vol['volume_definition_verdict']}** — Volume به‌معنای executed trade volume نیست و اختلاف Volume بین BID و ASK به‌تنهایی خطا نیست.

## تعریف رسمی Dukascopy از Volume در Best Bid / Best Ask
- منبع اصلی: {vol['dukascopy_definition']['source_title']} — {vol['dukascopy_definition']['source_url']}
- نقل رسمی: «{vol['dukascopy_definition']['quote']}»
- منبع مکمل: {vol['dukascopy_definition']['source_url_secondary']} — «{vol['dukascopy_definition']['quote_secondary']}»
- معنا: {vol['dukascopy_definition']['meaning']}
- نتیجه‌گیری: Volume در این آرشیو **executed trade volume نیست**؛ حجم سمت سفارش (Best Bid یا Best Ask) است که در هر دقیقه تجمیع شده است. Bid و Ask دو سمت متفاوت دفتر سفارش‌اند؛ بنابراین اختلاف Volume این دو فایل به‌تنهایی خطا محسوب نمی‌شود.
- هشدار Volume از آمادگی price-only جدا است: `volume_warning_affects_price_only_readiness={str(vol['warning_affects_price_only_readiness']).lower()}`؛ این ۱۷ ردیف فقط برای تحلیل‌های وابسته به Volume هشدار جداگانه‌اند و به‌تنهایی مبنای price-only را تعیین نمی‌کنند.

## دامنه دقیق
- در کل آرشیو: **{vol['archive_total_zero_volume_nonflat_rows']}** ردیف Volume صفر غیرمسطح = **{vol['by_side']['BID']} BID + {vol['by_side']['ASK']} ASK**؛ فقط در فایل‌های `2015-07` (`{', '.join(vol['files_with_warning'])}`).
- بازه: **2015-07-20 09:16:00Z تا 09:32:00Z**، ۱۷ دقیقه پیوسته در هر دو سمت؛ همه ۱۷ timestamp در BID و ASK دقیقاً یکی هستند و spread هر چهار فیلد مثبت است (close spread از `{min(s['close_spread'] for s in spreads_all):.3f}` تا `{max(s['close_spread'] for s in spreads_all):.3f}`؛ `july_2015_all_spreads_positive={vol['july_2015_all_spreads_positive']}`).
- فایل BID: `bid/XAUUSD_2015-07_M1_BID.csv`، {n(bid['file_rows'])} ردیف، {n(bid['file_bytes'])} بایت، SHA-256 `{bid['file_sha256']}`؛ خطوط داده ۲۲۸۱۹ تا ۲۲۸۳۵ (خط ۱ هدر).
- فایل ASK: `ask/XAUUSD_2015-07_M1_ASK.csv`، {n(ask['file_rows'])} ردیف، {n(ask['file_bytes'])} بایت، SHA-256 `{ask['file_sha256']}`؛ خطوط داده ۲۲۸۱۹ تا ۲۲۸۳۵.
- ردیف‌های مجاور BID: قبل `{bid_before}` (09:15، Volume مثبت)، بعد `{bid_after}` (09:33، Volume `0.10307`).
- ردیف‌های مجاور ASK: قبل `{ask_before}` (09:15)، بعد `{ask_after}` (09:33).

## هر ۱۷ ردیف (مقادیر خام بدون تغییر)
| UTC | Timestamp (ms) | خط BID | OHLCV خام BID | خط ASK | OHLCV خام ASK | Close spread |
|---|---:|---:|---|---:|---|---:|
{chr(10).join(rows)}

## منشأ و معنای احتمالی
- قیمت‌ها در طول این ۱۷ دقیقه غیرمسطح و در حال حرکت‌اند (BID در بازه ۱۱۱۴٫۵۹۹ تا ۱۱۱۵٫۶۵۹ و ASK در بازه ۱۱۱۴٫۸۹۲ تا ۱۱۱۵٫۷۹۲) و ردیف‌های قبل/بعد Volume مثبت دارند؛ پس این‌ها ردیف filler مسطح نیستند.
- ردیف‌های filler مسطح Volume صفر در جای دیگر آرشیو فراوان‌اند ({n(d['validation']['zero_volume_flat_rows_bid'])} در BID و {n(d['validation']['zero_volume_flat_rows_ask'])} در ASK) و رفتار عادی تعطیلات/آخر هفته‌اند؛ اما این ۱۷ ردیف مسطح نیستند و در ساعات فعال بازار قرار دارند.
- فرضیه‌های ممکن (هیچ‌کدام از آرشیو اثبات‌پذیر نیست):
  1. اختلال/وقفه تجمیع Volume در فید ارائه‌دهنده در آن ۱۷ دقیقه؛
  2. قرارداد فیلد Volume منبع در آن بازه (مثلاً عدم گزارش حجم قرارداد)؛
  3. خطای استخراج/فرمت در زمان ساخت فایل.
- هیچ سند ارائه‌دهنده، tick مستقل یا volume جداگانه‌ای در Workspace برای تفکیک این فرضیه‌ها وجود ندارد؛ بنابراین «شکاف واقعی» یا «خطای استخراج» به‌طور قطعی اعلام نمی‌شود.
- سایر مشاهدات مرتبط: {n(vol['archive_total_flat_positive_volume_rows']['BID'])} ردیف BID و {n(vol['archive_total_flat_positive_volume_rows']['ASK'])} ردیف ASK با OHLC مسطح و Volume مثبت وجود دارد؛ این هم نشان می‌دهد قرارداد Volume در آرشیو یکنواخت نیست و نیاز به سند دارد. این موارد در هشدارها ثبت شده‌اند.

## اقدام
- هیچ مقدار Volume یا OHLC تغییر نکرد؛ ردیف‌های خام عیناً حفظ شدند.
- تأثیر مستقل: برای بک‌تست وابسته به Volume، ژوئیه ۲۰۱۵ (و هر تحلیل حجمی) قابل اتکا نیست و `volume_dependent_ready=false` است. این هشدار به‌تنهایی `price_only_ready` را تعیین نمی‌کند؛ `price_only_ready` جداگانه به‌دلیل شکاف‌های زمانی حل‌نشده و `UNVERIFIED_PRE_LAUNCH` همچنان `false` است.
"""
    write("05_volume_2015_07.md", text)


def build_06_before_after(d: dict) -> None:
    s = d["summary"]
    v = d["validation"]
    g = d["gaps"]
    m = d["monthly"]
    old_validator = ROOT / "scripts" / "validate_existing_data.py"
    old_sha = hashlib.sha256(old_validator.read_bytes()).hexdigest() if old_validator.is_file() else "—"
    text = f"""# ۶) گزارش قبل و بعد از اصلاح

## خلاصه
- **داده خام قبل و بعد یکی است**: SHA-256 آرشیو `{s['archive_sha256_before']}` قبل و `{s['archive_sha256_after']}` بعد؛ {s['raw_files_checked']} فایل بررسی‌شده (۵۶۶ CSV + ۴ کنترل) همگی بدون تغییر؛ هیچ فایلی حذف/بازنویسی/اصلاح/جایگزین نشد و هیچ کندلی ساخته یا پر نشد.
- «اصلاح» در این مأموریت فقط در لایه اعتبارسنجی، مدل/شواهد، تست و گزارش است؛ داده خام عمداً تغییر نکرد.
- شاخه مستقل: `research/xauusd-complete-archive-audit-2026-12-17` (بدون ادغام در main).

## قبل (وضعیت ابزار و گزارش‌های موجود)
- کنترل‌کننده قبلی: `scripts/validate_existing_data.py` (SHA-256 در این شاخه `{old_sha}`؛ در گزارش مبنای ۲۰۲۶-۱۲-۱۶ هش `a9545c46e02fd9e9056b048cbbe2e98705785b2dc250eae3b3aa64f5103c6b06`).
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
- فایل شاهد جدید: `data/calendar/xauusd_documented_overrides_2026-12-16.json` (۳۲ ورودی، SHA-256 `{d['pre2011']['documented_overrides_sha256']}`)، کپی‌شده از شاخه fix؛ `market_sessions.py` و `validate_existing_data.py` دست‌نخورده ماندند.
- نتایج بعد:
| شاخص | قبل (گزارش مبنا) | بعد (این ممیزی) |
|---|---|---|
| اعتبارسنجی OHLCV کامل ۵۶۶ فایل | اثبات نشده / پوشش ناقص | **PASS** — {n(v['rows_total'])} ردیف، {len(v['validation_errors'])} خطا، همه ۱۷ کنترل PASS |
| خطای ساختاری OHLCV | فقط NaN/هندسه به‌شکل محدود | finite/مثبت/هندسه/Volume≥۰/تکرار/ترتیب/دقیقه/بازه ماه/هدر: همگی صفر خطا |
| تطبیق Bid/Ask | نسبت ≥۹۹٫۹۹٪ روی close | تطابق دقیق ۱۰٬۳۶۴٬۶۴۹ ردیف در ۲۸۳ ماه؛ ۰ spread منفی در ۴ فیلد؛ ۰ zero close spread |
| کل شکاف‌ها | — | ۱٬۶۳۲ ران / ۲٬۰۳۵٬۱۹۰ دقیقه |
| شکاف‌های حل‌نشده | ۸۱۲ ران / ۶۹۷٬۰۲۰ دقیقه | ۸۱۲ ران / ۶۹۷٬۰۲۰ دقیقه (مطابق) + افراز دقیق: ۶۷۷٬۳۴۳ نامشخص pre-launch + ۳٬۳۹۲ تعطیلات رسمی + ۱۵٬۶۶۰ بستن عادی + ۶۲۵ حل‌نشده زنده |
| ماه‌های ناقص | ۱۲۷ ماه / ۴٬۸۸۵ دقیقه | ۱۲۷ ماه / ۴٬۸۸۵ دقیقه (مطابق) = ۸۱ pre-launch (۴٬۱۸۳ دقیقه) + ۱ transition ماه ۲۰۱۱-۰۴ (۱ دقیقه active پس از launch) + ۴۵ زنده (۷۰۱ دقیقه = ۴۰ recovery + ۵ closure-only)؛ جمع post-launch ۷۰۲ دقیقه = ۳۹۰ active + ۲۳۵ closure-boundary + ۷۷ `EXPECTED_OPEN_MISSING_AT_SESSION_END` |
| سابقه ۲۰۰۳–۲۰۱۱ | بدون سند، qualification | صریحاً **UNVERIFIED_PRE_LAUNCH** (۹۶ ماه تقویمی = ۹۵ خالص pre + ۱ transition، ۱۹۲ فایل، ۳٬۵۱۹٬۷۱۵ ردیف/سمت) |
| ۱۷ ردیف Volume صفر ژوئیه ۲۰۱۵ | ثبت‌شده به‌عنوان محدودیت | ۱۷+۱۷ ردیف مستند، **UNRESOLVED_VOLUME_SEMANTICS**، داده خام بدون تغییر |
| SHA-256 آرشیو | `{s['archive_sha256_before']}` | `{s['archive_sha256_after']}` (یکسان) |
| آمادگی مرحله بعد | BLOCKED | **آمادگی کامل اعلام نمی‌شود**: structural_integrity=PASS، temporal=BLOCKED، prelaunch=UNVERIFIED، volume=WARNING |

## فایل‌های تغییرکرده/جدید در شاخه
- `scripts/audit_xauusd_complete_archive.py` (جدید)
- `scripts/render_xauusd_complete_archive_reports.py` (جدید، تولید گزارش‌ها)
- `tests/test_audit_xauusd_complete_archive.py` (جدید)
- `data/calendar/xauusd_documented_overrides_2026-12-16.json` (جدید، کپی شاهد از شاخه fix)
- `reports/audits/xauusd_complete_archive_2026-12-17/**` (جدید)
- هیچ فایل داده خام، آرشیو، Release یا `market_sessions.py` تغییر نکرد.
"""
    write("06_before_after.md", text)


def build_errors(d: dict) -> None:
    s = d["summary"]
    v = d["validation"]
    g = d["gaps"]
    m = d["monthly"]
    totals = m["totals"]
    text = f"""# فهرست خطاهای قطعی، هشدارها و موارد غیرقابل‌حل

## ۱) خطاهای قطعی (FAIL)
- **هیچ خطای ساختاری در ۵۶۶ فایل پیدا نشد**: `validation_error_total = {s['validation_error_total']}`؛ همه ۱۷ کنترل جدول `01_ohlcv_validation.md` PASS.
- خطاهای قطعی داده/کنترل‌های شکست‌خورده: **۰**.
- توجه: «خطای ساختاری صفر» به معنای «آماده بک‌تست» نیست؛ موانع زیر temporal/سندی هستند، نه خطای فرمت.

## ۲) هشدارها
1. **۱۷+۱۷ ردیف Volume صفر با OHLC غیرمسطح در ۲۰۱۵-۰۷-۲۰ ۰۹:۱۶–۰۹:۳۲ UTC** در BID و ASK؛ `UNRESOLVED_VOLUME_SEMANTICS`؛ مقدار خام حفظ شد (جزئیات: `05_volume_2015_07.md`).
2. **{n(v['flat_positive_volume_rows_bid'])} ردیف BID و {n(v['flat_positive_volume_rows_ask'])} ردیف ASK با OHLC مسطح و Volume مثبت**؛ در قواعد OHLCV خطا نیستند ولی قرارداد Volume با سند تأیید نشده است.
3. **اختلاف Volume بین BID و ASK در {n(v['bid_ask_alignment']['volume_diff_rows'])} ردیف**؛ طبق FAQ رسمی Dukascopy، Volume مجموع حجم‌های Best Bid یا Best Ask است (نه executed trade volume)؛ دو سمت دفتر سفارش‌اند، بنابراین این اختلاف خطا نیست.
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
- `structural_integrity`: **{s['readiness']['structural_integrity']}**
- `full_temporal_completeness`: **{s['readiness']['full_temporal_completeness']}**
- `prelaunch_provenance`: **{s['readiness']['prelaunch_provenance']}**
- `volume_semantics`: **{s['readiness']['volume_semantics']}**
- `volume_definition`: **{s['readiness']['volume_definition']}**
- `volume_warning_affects_price_only_readiness`: **{str(s['readiness']['volume_warning_affects_price_only_readiness']).lower()}**
- `archive_ready_for_full_research_and_backtest`: **{str(s['readiness']['archive_ready_for_full_research_and_backtest']).lower()}**
- `price_only_ready`: **{str(s['readiness']['price_only_ready']).lower()}**
- `volume_dependent_ready`: **{str(s['readiness']['volume_dependent_ready']).lower()}**
- موانع مستقل price-only: {'؛ '.join(s['readiness']['price_only_blockers'])}
- موانع مستقل volume-dependent: {'؛ '.join(s['readiness']['volume_dependent_blockers'])}

**نتیجه نهایی: آرشیو از نظر ساختار فایل‌ها و اعتبار OHLCV سالم است، اما بک‌تست شروع نمی‌شود تا زمانی که شکاف‌های زمانی حل یا با سند معتبر تعیین تکلیف شوند؛ price-only و volume-dependent جداگانه ارزیابی شده‌اند و هر دو آماده نیستند.**
"""
    write("errors_warnings_unresolved.md", text)


def build_summary(d: dict) -> None:
    s = d["summary"]
    v = d["validation"]
    g = d["gaps"]
    m = d["monthly"]
    p = d["pre2011"]
    vol = d["volume"]
    text = f"""# ممیزی کامل و رفع گزارش‌شدهٔ آرشیو XAUUSD — ۲۰۲۶-۱۲-۱۷

## شناسنامه
- آرشیو: `release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz` (Release `xauusd-complete-data-2026-12-17`)
- SHA-256 قبل: `{s['archive_sha256_before']}`
- SHA-256 بعد: `{s['archive_sha256_after']}` — **یکسان** (`archive_unchanged={str(s['archive_unchanged']).lower()}`)
- ۵۷۰ فایل بررسی‌شده: ۵۶۶ CSV + ۴ فایل کنترل؛ **همه بدون تغییر** (`raw_files_unchanged={str(s['raw_files_unchanged']).lower()}`)
- شاخه مستقل: `research/xauusd-complete-archive-audit-2026-12-17`؛ بدون ادغام در `main`؛ بدون دست‌زدن به Release/پوشه/نسخه دیگر؛ بدون دانلود مجدد.
- مدت اجرای کامل ممیزی: {s['elapsed_seconds']} ثانیه؛ تاریخ تولید: `{s['generated_utc']}`.

## نتیجه کلی
- **کنترل ساختاری و OHLCV: PASS** — {n(v['rows_total'])} ردیف در ۵۶۶ فایل، ۰ خطای ساختاری، ۵۶۶/۵۶۶ هش مطابق manifest، Bid/Ask دقیقاً ۱۰٬۳۶۴٬۶۴۹ ردیف هم‌زمان و بدون spread منفی در ۴ فیلد.
- **پوشش زمانی کامل: BLOCKED** — ۸۱۲ شکاف حل‌نشده / ۶۹۷٬۰۲۰ دقیقه در هر سمت؛ ۱۲۷ ماه ناقص / ۴٬۸۸۵ دقیقه expected-open مفقود = ۴٬۱۸۳ پیش از launch + ۷۰۲ پس از launch (۳۹۰ active-session + ۲۳۵ مرز بستن مستند + ۷۷ `EXPECTED_OPEN_MISSING_AT_SESSION_END`)؛ ۸۱ ماه pre-launch + ۱ ماه گذار ۲۰۱۱-۰۴ + ۴۵ ماه زنده.
- **ماه گذار ۲۰۱۱-۰۴: LAUNCH_TRANSITION** — تقسیم در `2011-04-10T22:00:00Z`؛ فاز پیش از launch مفقود ۰ دقیقه؛ ۱ دقیقه active-session مفقود در `2011-04-21T23:59:00Z` پس از launch.
- **سابقه ۲۰۰۳–۲۰۱۱: UNVERIFIED_PRE_LAUNCH** — ۹۶ ماه تقویمی (۹۵ خالص pre-launch + ۱ ماه transition)، ۱۹۲ فایل، {n(p['rows_per_side'])} ردیف در هر سمت؛ بدون سند معتبر.
- **۱۷+۱۷ ردیف Volume صفر غیرمسطح ژوئیه ۲۰۱۵: UNRESOLVED_VOLUME_SEMANTICS** — تعریف Volume طبق Dukascopy سند شد (Best Bid/Best Ask، نه executed trade volume)؛ ردیف‌ها دست‌نخورده و هشدار از price-only جدا گزارش شد.
- **آمادگی مرحله بعد: اعلام نمی‌شود** (`archive_ready_for_full_research_and_backtest={str(s['readiness']['archive_ready_for_full_research_and_backtest']).lower()}`، `price_only_ready={str(s['readiness']['price_only_ready']).lower()}`، `volume_dependent_ready={str(s['readiness']['volume_dependent_ready']).lower()}`). فقط کنترل ساختاری PASS است؛ موانع زمانی/سندی/حجمی باز است.

## اعداد کلیدی
| موضوع | نتیجه |
|---|---|
| فایل‌ها / ردیف‌ها | ۵۶۶ فایل / {n(v['rows_total'])} ردیف ({n(v['rows_bid'])} BID + {n(v['rows_ask'])} ASK) |
| بازه | `{v['global_timestamp_order']['first_timestamp_utc']}` تا `{v['global_timestamp_order']['last_timestamp_utc']}` |
| خطای ساختاری OHLCV | ۰ (همه ۱۷ کنترل PASS) |
| کل شکاف‌ها | ۱٬۶۳۲ ران / ۲٬۰۳۵٬۱۹۰ دقیقه |
| شکاف‌های حل‌نشده مدل | ۸۱۲ ران / ۶۹۷٬۰۲۰ دقیقه |
| افراز ۶۹۷٬۰۲۰ | ۶۷۷٬۳۴۳ نامشخص pre-launch + ۳٬۳۹۲ تعطیلات رسمی + ۱۵٬۶۶۰ بستن عادی زنده + ۶۲۵ حل‌نشده زنده (۰ شکاف واقعی اثبات‌شده) |
| ۲۸۳ ماه | expected {n(m['totals']['expected_open_minutes'])} / observed {n(m['totals']['observed_expected_open_minutes'])} / missing {n(m['totals']['missing_expected_open_minutes'])} در هر سمت |
| ماه‌های ناقص | ۱۲۷ = ۸۱ pre-launch + ۱ transition (۲۰۱۱-۰۴) + ۴۵ زنده (۴۰ recovery + ۵ closure-only) |
| تفکیک مفقودها | ۴٬۸۸۵ = ۴٬۱۸۳ پیش از launch + ۷۰۲ پس از launch (۳۹۰ active-session + ۲۳۵ closure-boundary + ۷۷ `EXPECTED_OPEN_MISSING_AT_SESSION_END`) |
| ماه گذار ۲۰۱۱-۰۴ | ۱ دقیقه مفقود = ۱ active-session پس از launch + ۰ پیش از launch؛ `INCOMPLETE_TRANSITION_REQUIRES_RECOVERY` |
| ۲۰۰۳–۲۰۱۱ | {n(p['rows_per_side'])} ردیف/سمت، ۹۶ ماه تقویمی (۹۵ خالص pre + ۱ transition)، {p['verdict']} |
| ژوئیه ۲۰۱۵ | ۱۷ ردیف در هر سمت، Volume=0 و OHLC غیرمسطح، `{vol['verdict']}`؛ تعریف Volume طبق Dukascopy مستند شد و اختلاف Bid/Ask Volume خطا نیست |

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
  python3 scripts/audit_xauusd_complete_archive.py \\
    --archive release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz \\
    --out-dir reports/audits/xauusd_complete_archive_2026-12-17/data
  ```
"""
    write("README.md", text)


def main() -> int:
    d = load()
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)
    build_sha_proof(d)
    build_01_validation(d)
    build_02_gaps(d)
    build_03_monthly(d)
    build_04_pre2011(d)
    build_05_volume(d)
    build_06_before_after(d)
    build_errors(d)
    build_summary(d)
    print(f"Reports rendered to {REPORT_ROOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

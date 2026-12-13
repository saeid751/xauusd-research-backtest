#!/usr/bin/env python3
"""Write the final mission report from the audit, build and validation JSONs."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "full_audit"
AUDIT = REPORTS / "xauusd_m1_full_audit.json"
BUILD = REPORTS / "xauusd_timeframe_build_manifest_corrected.json"
VALID = REPORTS / "xauusd_timeframe_validation.json"
CORR = REPORTS / "xauusd_corrections_registry.json"


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    build = json.loads(BUILD.read_text(encoding="utf-8"))
    valid = json.loads(VALID.read_text(encoding="utf-8"))
    corr = json.loads(CORR.read_text(encoding="utf-8"))

    bid, ask = audit["sides"]["BID"], audit["sides"]["ASK"]
    parity = audit["bid_ask"]
    v = valid["verdict"]

    tf_rows = {}
    for rec in build["outputs"]:
        slot = tf_rows.setdefault(rec["timeframe"], {
            "files": 0, "rows": 0, "complete": 0, "incomplete": 0, "out_of_session": 0,
        })
        slot["files"] += 1
        slot["rows"] += rec["rows"]
        slot["complete"] += rec["complete_bars"]
        slot["incomplete"] += rec["incomplete_bars"]
        slot["out_of_session"] += rec.get("out_of_session_bars", 0)

    dec = audit["sides"]["BID"]["months"]["2026-12"]
    dec_ask = audit["sides"]["ASK"]["months"]["2026-12"]
    corrected_ask = ROOT / "data" / "corrected" / "xauusd_m1" / "XAUUSD_2026-12_M1_ASK.csv"
    corrected_ask_rows = None
    if corrected_ask.exists():
        with corrected_ask.open("rb") as fh:
            corrected_ask_rows = sum(1 for _ in fh) - 1
    mn1_dec = [r for r in build["outputs"] if r["month"] == "2026-12" and r["timeframe"] == "MN1"]

    report = {
        "report_type": "XAUUSD full data audit, correction and timeframe build",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "data and candles only; no Kaggle or GitHub transfer; no full re-download; raw archive unchanged",
        "m1": {
            "months": audit["months"]["count"],
            "first_month": audit["months"]["first"],
            "last_month": audit["months"]["last"],
            "bid": {k: bid[k] for k in (
                "rows", "first_utc", "last_utc", "expected_session_minutes",
                "missing_expected_minutes", "missing_expected_interior",
                "missing_expected_head", "missing_expected_tail", "gap_runs_total",
                "gap_by_kind", "unresolved_gap_runs", "unresolved_gap_minutes",
                "duplicate_ts", "ohlc_violations", "zero_volume_nonflat_rows")},
            "ask": {k: ask[k] for k in (
                "rows", "first_utc", "last_utc", "expected_session_minutes",
                "missing_expected_minutes", "missing_expected_interior",
                "missing_expected_head", "missing_expected_tail", "gap_runs_total",
                "gap_by_kind", "unresolved_gap_runs", "unresolved_gap_minutes",
                "duplicate_ts", "ohlc_violations", "zero_volume_nonflat_rows")},
            "bid_ask": {
                "identical_months": parity["identical_months"],
                "bid_only": parity["bid_only"],
                "ask_only": parity["ask_only"],
                "negative_spread_rows": parity["negative_spread"]["rows"],
            },
            "month_file_variants": audit.get("month_file_variants", []),
        },
        "december_2026": {
            "bid_rows": dec["rows"],
            "bid_last_utc": dec["last_utc"],
            "ask_rows_plain_raw_file": dec_ask["rows"],
            "ask_rows_corrected": corrected_ask_rows,
            "ask_last_utc": dec_ask["last_utc"],
            "label": "PARTIAL",
            "one_sided_ask_minutes": next(
                (x["rows_only_in_partial"] for x in audit.get("month_file_variants", [])
                 if x["partial_file"].endswith("ASK_PARTIAL.csv")), 0),
            "missing_expected_tail": dec["missing_expected_tail"],
            "extension_status": "BLOCKED_SOURCE_UNREACHABLE",
            "extension_detail": (
                "Targeted Dukascopy tick probes for 2026-12-13 returned HTTP 429 and then timed out; "
                "no data after 2026-12-10T19:45Z could be fetched. No full-history download was attempted."
            ),
            "mn1_files": [
                {"file": r["file"], "rows": r["rows"], "complete_bars": r["complete_bars"],
                 "incomplete_bars": r["incomplete_bars"]} for r in mn1_dec
            ],
        },
        "corrections": {
            "corrected_m1_dir": corr["corrected_m1_dir"],
            "files": corr["file_count"],
            "actions": corr["actions"],
            "restored": corr["restored_files"],
            "raw_archive_modified": corr["raw_archive_modified"],
            "artifacts_recorded": audit["summary"]["zero_volume_nonflat_total"],
        },
        "timeframes": {
            "output_dir": build["output_dir"],
            "files": len(build["outputs"]),
            "status": build["status"],
            "per_timeframe": tf_rows,
            "partial_months": build["partial_months"],
            "errors": build["errors"],
        },
        "validation": {
            "verdict": v,
            "controls": valid["controls"],
            "bid_ask_bars": valid["bid_ask"],
            "issue_count": len(valid["issues"]),
            "issues": valid["issues"][:50],
        },
        "remaining_defects": [
            "2026-12-11 onward is absent: the provider endpoint returned HTTP 429 and then timed out.",
            "Five one-sided ASK minutes exist in 2026-12 (2026-12-03/06/07/09 23:59Z and 2026-12-10 19:46Z); BID has no print there. They are kept and reported, not filled.",
            "17 zero-volume non-flat minutes per side on 2015-07-20 09:16-09:32Z stay in the source with prices intact; their volume is unreliable and flagged in every derived bar.",
            f"{bid['unresolved_gap_runs']} gap runs ({bid['unresolved_gap_minutes']} minutes) have no closure-calendar evidence; the largest is 2013-12-31 21:59Z -> 2014-01-01 00:00Z (120 min) and similar New-Year edges.",
            f"{bid['missing_expected_interior']} expected session minutes inside the observed range are absent on each side; {bid['unresolved_gap_minutes']} of them are in gaps with no closure evidence.",
        ],
    }
    json_path = REPORTS / "xauusd_final_data_report.json"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# XAUUSD data and candle mission report",
        "",
        f"- Generated (UTC): {report['generated_utc']}",
        "- Scope: data and candles only. No Kaggle or GitHub transfer, no full re-download, no raw-file change.",
        "",
        "## 1. M1 archive status",
        "",
        f"- Months: {audit['months']['count']} ({audit['months']['first']} .. {audit['months']['last']}), BID and ASK for every month.",
        "",
        "| Metric | BID | ASK |",
        "|---|---:|---:|",
        f"| Rows | {bid['rows']:,} | {ask['rows']:,} |",
        f"| First candle (UTC) | {bid['first_utc']} | {ask['first_utc']} |",
        f"| Last candle (UTC) | {bid['last_utc']} | {ask['last_utc']} |",
        f"| Expected session minutes | {bid['expected_session_minutes']:,} | {ask['expected_session_minutes']:,} |",
        f"| Missing expected minutes (total) | {bid['missing_expected_minutes']:,} | {ask['missing_expected_minutes']:,} |",
        f"| Missing inside observed range | {bid['missing_expected_interior']:,} | {ask['missing_expected_interior']:,} |",
        f"| Missing before first / after last candle | {bid['missing_expected_head']:,} / {bid['missing_expected_tail']:,} | {ask['missing_expected_head']:,} / {ask['missing_expected_tail']:,} |",
        f"| Gap runs | {bid['gap_runs_total']} | {ask['gap_runs_total']} |",
        f"| Gap runs without closure evidence | {bid['unresolved_gap_runs']} | {ask['unresolved_gap_runs']} |",
        f"| Duplicate timestamps | {bid['duplicate_ts']} | {ask['duplicate_ts']} |",
        f"| OHLC geometry violations | {bid['ohlc_violations']} | {ask['ohlc_violations']} |",
        f"| Zero-volume non-flat candles | {bid['zero_volume_nonflat_rows']} | {ask['zero_volume_nonflat_rows']} |",
        "",
        f"BID/ASK: {parity['identical_months']} of {audit['months']['count']} months have identical timestamp sets; "
        f"ask < bid on {parity['negative_spread']['rows']} rows.",
        "",
        "### Gap classes (identical on both sides)",
        "",
        "| Class | Runs | Minutes |",
        "|---|---:|---:|",
    ]
    for kind, rec in sorted(bid["gap_by_kind"].items()):
        lines.append(f"| {kind} | {rec['runs']} | {rec['minutes']:,} |")
    lines += [
        "",
        "Market closures (weekend, holiday, session edge) are separated from real data defects. "
        "No gap is filled.",
        "",
        "## 2. December 2026",
        "",
        f"- BID: {dec['rows']:,} rows, last candle {dec['last_utc']}.",
        f"- ASK plain raw file: {dec_ask['rows']:,} rows; corrected ASK: {corrected_ask_rows or dec_ask['rows']:,} rows; "
        f"last candle {dec_ask['last_utc']}.",
        "- Label stays **PARTIAL**.",
        f"- One-sided ASK minutes kept: {report['december_2026']['one_sided_ask_minutes']} "
        "(2026-12-03, 12-06, 12-07, 12-09 at 23:59Z and 2026-12-10 19:46Z).",
        "- Extension to the current date is **BLOCKED**: the Dukascopy tick endpoint returned HTTP 429 and then timed out. "
        "No full-history download was attempted and no candle was invented.",
        "- MN1 for 2026-12 is written and flagged PARTIAL, never complete.",
        "",
        "## 3. Corrections",
        "",
        f"- Corrected M1 copy: `{corr['corrected_m1_dir']}` ({corr['file_count']} files).",
        f"- Files copied unchanged: {corr['actions']['copy_unchanged']}.",
        f"- Files restored to the superset version: {len(corr['restored_files'])} "
        f"({', '.join(r['source_file'] for r in corr['restored_files']) or 'none'}).",
        "- The plain 2026-12 ASK file had lost five real candles; the superset file restored them. No raw file was edited.",
        f"- Zero-volume non-flat candles recorded: {audit['summary']['zero_volume_nonflat_total']} "
        "(2015-07 BID and ASK, 17 each). Prices are untouched; volume is flagged as unreliable.",
        "- Correction registry: `reports/full_audit/xauusd_corrections_registry.json`.",
        "",
        "## 4. Timeframes",
        "",
        f"- Output: `{build['output_dir']}`",
        f"- Files: {len(build['outputs'])} (284 months x 7 timeframes x 2 sides)",
        f"- Build status: **{build['status']}**",
        "",
        "| TF | Files | Bars | Complete | Incomplete (in session) | Out of session |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for tf in ("M5", "M15", "H1", "H4", "D1", "W1", "MN1"):
        rec = tf_rows.get(tf)
        if not rec:
            continue
        lines.append(
            f"| {tf} | {rec['files']} | {rec['rows']:,} | {rec['complete']:,} | "
            f"{rec['incomplete']:,} | {rec['out_of_session']:,} |"
        )
    lines += [
        "",
        "- MN1 uses UTC month boundaries and one bar per month.",
        "- W1 is Monday 00:00 UTC anchored and stitched across month boundaries.",
        "- Partial months: " + ", ".join(build["partial_months"]) + ".",
        "",
        "## 5. Validation",
        "",
        "| Control | Checked | Failed |",
        "|---|---:|---:|",
    ]
    for name, rec in valid["controls"].items():
        lines.append(f"| {name} | {rec['checked']} | {rec['failed']} |")
    lines += ["", f"Overall verdict: **{v['overall']}**", "", "## 6. Remaining defects", ""]
    lines += [f"- {item}" for item in report["remaining_defects"]]
    lines += [
        "",
        "## 7. Evidence files",
        "",
        "- `reports/full_audit/xauusd_m1_full_audit.json` / `.md`",
        "- `reports/full_audit/xauusd_corrections_registry.json`",
        "- `reports/full_audit/xauusd_timeframe_build_manifest_corrected.json`",
        "- `reports/full_audit/xauusd_timeframe_validation.json` / `.md`",
        "- `reports/full_audit/xauusd_final_data_report.json`",
    ]
    md_path = REPORTS / "xauusd_final_data_report.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"WROTE {json_path}\nWROTE {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

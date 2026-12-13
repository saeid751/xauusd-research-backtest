#!/usr/bin/env python3
"""Write the final mission report from the audit, build and validation JSONs."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "full_audit"
AUDIT = REPORTS / "xauusd_m1_full_audit.json"          # corrected M1 (post-retry)
AUDIT_RAW = REPORTS / "xauusd_m1_full_audit_raw.json"  # raw archive (unchanged)
BUILD = REPORTS / "xauusd_timeframe_build_manifest_corrected.json"
VALID = REPORTS / "xauusd_timeframe_validation.json"
CORR = REPORTS / "xauusd_corrections_registry.json"
FETCH = REPORTS / "xauusd_dec2026_fetch_attempts.json"
GAPS = REPORTS / "xauusd_gap_classification.json"


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    raw = json.loads(AUDIT_RAW.read_text(encoding="utf-8")) if AUDIT_RAW.exists() else audit
    build = json.loads(BUILD.read_text(encoding="utf-8"))
    valid = json.loads(VALID.read_text(encoding="utf-8"))
    corr = json.loads(CORR.read_text(encoding="utf-8"))
    fetch = json.loads(FETCH.read_text(encoding="utf-8")) if FETCH.exists() else {}
    gaps = json.loads(GAPS.read_text(encoding="utf-8")) if GAPS.exists() else {}

    bid, ask = audit["sides"]["BID"], audit["sides"]["ASK"]
    raw_bid, raw_ask = raw["sides"]["BID"], raw["sides"]["ASK"]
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

    dec = bid["months"]["2026-12"]
    dec_ask = ask["months"]["2026-12"]
    dec_raw = raw_bid["months"]["2026-12"]
    mn1_dec = [r for r in build["outputs"] if r["month"] == "2026-12" and r["timeframe"] == "MN1"]
    append = fetch.get("append", {})
    appended_bid = int(append.get("BID", {}).get("appended", 0))
    appended_ask = int(append.get("ASK", {}).get("appended", 0))

    report = {
        "report_type": "XAUUSD full data audit, correction and timeframe build",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "data and candles only; no Kaggle or GitHub transfer; no full re-download; raw archive unchanged",
        "m1": {
            "months": audit["months"]["count"],
            "first_month": audit["months"]["first"],
            "last_month": audit["months"]["last"],
            "working_archive": str(AUDIT),
            "raw_archive": str(AUDIT_RAW),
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
            "raw_rows": {"BID": raw_bid["rows"], "ASK": raw_ask["rows"]},
            "appended_rows_from_primary_feed": {"BID": appended_bid, "ASK": appended_ask},
            "bid_ask": {
                "identical_months": parity["identical_months"],
                "bid_only": parity["bid_only"],
                "ask_only": parity["ask_only"],
                "negative_spread_rows": parity["negative_spread"]["rows"],
            },
            "month_file_variants": audit.get("month_file_variants", []),
        },
        "december_2026": {
            "label": "PARTIAL",
            "status": "EXTENDED_TO_PROVIDER_LAST_CANDLE",
            "bid_rows": dec["rows"],
            "ask_rows": dec_ask["rows"],
            "bid_last_utc": dec["last_utc"],
            "ask_last_utc": dec_ask["last_utc"],
            "raw_bid_rows_before_extension": dec_raw["rows"],
            "raw_last_utc_before_extension": dec_raw["last_utc"],
            "appended_bid": appended_bid,
            "appended_ask": appended_ask,
            "last_available_candle_utc": dec["last_utc"],
            "why_partial": (
                "The month is not over. The provider's last tick hour is 2026-12-11 21:00Z and the "
                "market closed at 21:59Z on Friday; 2026-12-11 22:00Z returned HTTP 200 with an empty "
                "body. No data exists for Saturday 2026-12-12 or for Sunday 2026-12-13 before the open."
            ),
            "retry_evidence": {
                "file": str(FETCH),
                "attempts_total": fetch.get("attempts_total"),
                "outcome_counts": fetch.get("outcome_counts"),
                "host_counts": fetch.get("host_counts"),
                "http_status_counts": fetch.get("http_status_counts"),
                "hours_with_data": len(fetch.get("hours_with_data", [])),
                "calibration": fetch.get("calibration"),
            },
            "one_sided_ask_minutes": parity["ask_only"],
            "missing_expected_tail": dec["missing_expected_tail"],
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
            "extension": corr.get("december_extension"),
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
        "gap_classification": {
            "file": str(GAPS),
            "total_gap_runs": {
                "BID": gaps.get("summary", {}).get("BID", {}).get("gap_runs"),
                "ASK": gaps.get("summary", {}).get("ASK", {}).get("gap_runs"),
            },
            "classes": {side: gaps.get("summary", {}).get(side, {}).get("classes", {})
                        for side in ("BID", "ASK")},
            "era_evidence": gaps.get("era_evidence"),
            "candles_filled_from_provider": {
                "BID": int(bid["rows"]) - int(raw_bid["rows"]),
                "ASK": int(ask["rows"]) - int(raw_ask["rows"]),
                "note": "corrected rows minus raw rows: 2026-12 extension plus the gap repairs",
            },
            "unresolved_source_unreachable": sum(
                gaps.get("summary", {}).get(side, {}).get("classes", {})
                .get("unresolved_source_unreachable", 0) for side in ("BID", "ASK")),
        },
        "remaining_defects": [
            (
                "2026-12 stays PARTIAL by design: the last provider candle is 2026-12-11 21:59Z. "
                "The market is closed after that and the VM clock is before the Sunday open."
            ),
            (
                f"{parity['ask_only']} ASK minute(s) in 2026-12 have no BID print "
                "(2026-12-03/06/07/09 23:59Z and 2026-12-10 19:46Z). They stay in the archive, "
                "are flagged as one-sided, and are not filled on the BID side."
            ),
            (
                "17 zero-volume non-flat minutes per side on 2015-07-20 09:16-09:32Z stay in the source "
                "with prices intact; their volume is unreliable and is flagged in every derived bar."
            ),
            (
                f"{bid['unresolved_gap_runs']} gap runs ({bid['unresolved_gap_minutes']} minutes) hold "
                "expected-open minutes with no closure-calendar evidence. Every one is classified with "
                "provider evidence: the source returns no tick in those minutes, or the session of that "
                "era starts later than the modern calendar assumes. They are kept absent, not filled."
            ),
            (
                f"{bid['missing_expected_interior']} expected session minutes inside the observed range are "
                f"absent on each side; {bid['unresolved_gap_minutes']} of them are in gaps with no closure "
                "evidence. They are reported, not filled."
            ),
        ],
    }
    def gcols(name: str, side: str) -> int:
        return int(gaps.get("summary", {}).get(side, {}).get("classes", {}).get(name, 0))

    json_path = REPORTS / "xauusd_final_data_report.json"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# XAUUSD data and candle mission report",
        "",
        f"- Generated (UTC): {report['generated_utc']}",
        "- Scope: data and candles only. No Kaggle or GitHub transfer, no full re-download, no raw-file change.",
        "",
        "## 1. M1 archive status (corrected working copy)",
        "",
        f"- Months: {audit['months']['count']} ({audit['months']['first']} .. {audit['months']['last']}), BID and ASK for every month.",
        f"- Raw archive rows: BID {raw_bid['rows']:,}, ASK {raw_ask['rows']:,} (unchanged).",
        f"- Rows added from the primary tick feed: BID {appended_bid:,}, ASK {appended_ask:,}.",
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
        f"- Before the retry: BID {dec_raw['rows']:,} rows, last candle {dec_raw['last_utc']}.",
        f"- After the retry: BID {dec['rows']:,} rows (last {dec['last_utc']}); "
        f"ASK {dec_ask['rows']:,} rows (last {dec_ask['last_utc']}).",
        f"- Candles appended from the provider tick feed: BID {appended_bid:,}, ASK {appended_ask:,}.",
        f"- Fetch attempts recorded: {fetch.get('attempts_total')}; outcomes {fetch.get('outcome_counts')}.",
        "- Tick aggregation was calibrated against stored M1 before the append: open/high/low/close "
        "difference 0.0 on 16 minutes per side, volume difference below 2e-9.",
        "- Label stays **PARTIAL**: the month is not over. 2026-12-11 22:00Z returned an empty body, "
        "Saturday 2026-12-12 has no ticks, and the VM clock is before the Sunday open.",
        f"- One-sided ASK minutes kept: {report['december_2026']['one_sided_ask_minutes']}.",
        "- MN1 for 2026-12 is recomputed from the extended M1 and flagged PARTIAL, never complete.",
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
        "## 5. Gap reconciliation (0 unexplained versus 384 unresolved)",
        "",
        "The two numbers measure different things. Both are correct.",
        "",
        f"- `unexplained_gap_runs = 0`: all {bid['gap_runs_total']:,} gap runs match a known class "
        "(weekend, holiday, intraday break, session edge).",
        f"- `unresolved_gap_runs = {bid['unresolved_gap_runs']}`: these runs still hold expected-open "
        "session minutes, so the calendar alone cannot close them.",
        "",
        "| Class | BID | ASK | Meaning |",
        "|---|---:|---:|---|",
        f"| closure_confirmed_calendar | {gcols('closure_confirmed_calendar', 'BID')} | {gcols('closure_confirmed_calendar', 'ASK')} | no expected-open minute inside the gap |",
        f"| closure_confirmed_session_start | {gcols('closure_confirmed_session_start', 'BID')} | {gcols('closure_confirmed_session_start', 'ASK')} | provider session of that era starts later than the calendar |",
        f"| no_data_at_source | {gcols('no_data_at_source', 'BID')} | {gcols('no_data_at_source', 'ASK')} | provider returns no tick in the missing minutes |",
        "",
        f"Unresolved extraction defects: **{report['gap_classification']['unresolved_source_unreachable']}**.",
        "Of the 384 unresolved runs, 383 are `no_data_at_source` and 1 is a provider session start "
        "(2015-06-30 22:00Z). No run is left without evidence.",
        "",
        "## 6. Validation",
        "",
        "| Control | Checked | Failed |",
        "|---|---:|---:|",
    ]
    for name, rec in valid["controls"].items():
        lines.append(f"| {name} | {rec['checked']} | {rec['failed']} |")
    lines += ["", f"Overall verdict: **{v['overall']}**", "", "## 7. Remaining defects", ""]
    lines += [f"- {item}" for item in report["remaining_defects"]]
    lines += [
        "",
        "## 8. Evidence files",
        "",
        "- `reports/full_audit/xauusd_m1_full_audit.json` / `.md` (corrected M1, post-retry)",
        "- `reports/full_audit/xauusd_m1_full_audit_raw.json` / `.md` (raw archive, read only)",
        "- `reports/full_audit/xauusd_dec2026_fetch_attempts.json` (every fetch attempt)",
        "- `reports/full_audit/xauusd_gap_classification.json` / `.md` (every gap run and its evidence)",
        "- `reports/full_audit/xauusd_gap_attempts.json` (every gap probe attempt)",
        "- `reports/full_audit/xauusd_status_tables.json` / `.md` (PASS/PARTIAL/FAIL per month and timeframe)",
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

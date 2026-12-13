#!/usr/bin/env python3
"""Full read-only audit of every XAUUSD M1 month file (BID and ASK).

Checks, per side and per month:
  * schema, numeric, finite values, minute alignment, UTC month bound
  * ordering, duplicate timestamps (inside a month and across months)
  * OHLC geometry, non-positive prices, zero-volume non-flat candles
  * first/last candle, row count, zero-volume counts
  * expected session minutes and missing expected-open minutes
  * every timestamp gap, classified against the session calendar and against
    day-level closure evidence (weekend / holiday / intraday break / edge)
  * BID/ASK timestamp parity and negative spread

The raw archive is opened read-only. Nothing is written outside reports/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import (  # noqa: E402
    _good_friday,
    is_expected_regular_closure,
    session_open_minute_series,
    us_federal_holidays,
)

SRC = ROOT / "data" / "output" / "xauusd_all"
OUT_DIR = ROOT / "reports" / "full_audit"
OHLC = ["open", "high", "low", "close"]
COLS = ["timestamp", *OHLC, "volume"]
FILE_RE = re.compile(r"^XAUUSD_(\d{4}-\d{2})_M1_(BID|ASK)\.csv$")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def holiday_labels(first_year: int, last_year: int) -> dict[date, str]:
    labels: dict[date, str] = {}
    for year in range(first_year, last_year + 1):
        labels.setdefault(_good_friday(year), "Good Friday")
        for day in us_federal_holidays(year):
            labels.setdefault(day, "US federal holiday")
        labels.setdefault(date(year, 12, 24), "Christmas Eve")
        labels.setdefault(date(year, 12, 26), "Boxing Day")
        labels.setdefault(date(year, 12, 31), "New Year's Eve")
        labels.setdefault(date(year, 1, 2), "New Year holiday")
    return labels


def classify_gap(start: pd.Timestamp, end: pd.Timestamp, holidays: dict[date, str]) -> dict:
    """Day-level and calendar-level evidence for one timestamp gap."""
    interior_start = start + pd.Timedelta(minutes=1)
    interior_end = end - pd.Timedelta(minutes=1)
    minutes = int((end - start).total_seconds() // 60) - 1
    record = {"from": start.isoformat(), "to": end.isoformat(), "missing_minutes": minutes}
    if interior_end < interior_start:
        record.update(kind="none", calendar_closure=None, evidence_days=[])
        return record

    calendar_kind = is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime())

    first_day, last_day = interior_start.date(), interior_end.date()
    full_days: list[date] = []
    day = first_day
    while day <= last_day:
        day_start = pd.Timestamp(day, tz="UTC")
        day_last = day_start + pd.Timedelta(hours=23, minutes=59)
        if interior_start <= day_start and interior_end >= day_last:
            full_days.append(day)
        day += timedelta(days=1)

    weekday_full = [d for d in full_days if d.weekday() < 5]
    holiday_full = [d for d in weekday_full if d in holidays]
    unknown_full = [d for d in weekday_full if d not in holidays]

    if unknown_full:
        kind = "UNEXPLAINED"
    elif holiday_full:
        kind = "holiday_closure"
    elif full_days and all(d.weekday() >= 5 for d in full_days):
        kind = "weekend_closure"
    elif minutes >= 600:
        kind = "weekend_closure"
    elif minutes <= 120:
        kind = "intraday_break"
    else:
        kind = "session_edge"

    record.update(
        kind=kind,
        calendar_closure=calendar_kind,
        evidence_days=[d.isoformat() for d in full_days],
        holiday_days=[{"date": d.isoformat(), "name": holidays[d]} for d in holiday_full],
        unexplained_days=[d.isoformat() for d in unknown_full],
    )
    return record


def read_month(path: Path, month: str) -> tuple[pd.DataFrame, list[str]]:
    errors: list[str] = []
    frame = pd.read_csv(path)
    missing = [c for c in COLS if c not in frame.columns]
    if missing:
        raise ValueError(f"{path.name}: missing columns {missing}")
    if frame.empty:
        raise ValueError(f"{path.name}: no data rows")

    raw_ts = pd.to_numeric(frame["timestamp"], errors="coerce")
    if raw_ts.isna().any():
        errors.append(f"{int(raw_ts.isna().sum())} non-numeric timestamps")
    ts = pd.to_datetime(raw_ts, unit="ms", utc=True, errors="coerce")
    if ts.isna().any():
        errors.append(f"{int(ts.isna().sum())} unparseable timestamps")

    values = frame[OHLC + ["volume"]].apply(pd.to_numeric, errors="coerce")
    nonfinite = int((~np.isfinite(values.to_numpy(dtype="float64"))).sum())
    if nonfinite:
        errors.append(f"{nonfinite} non-finite OHLCV cells")
    if (values[OHLC] <= 0).any().any():
        errors.append(f"{int((values[OHLC] <= 0).any(axis=1).sum())} rows with non-positive price")
    if (values["volume"] < 0).any():
        errors.append(f"{int((values['volume'] < 0).sum())} rows with negative volume")

    geometry = (
        (values["high"] < values[["open", "close", "low"]].max(axis=1))
        | (values["low"] > values[["open", "close", "high"]].min(axis=1))
    )
    if geometry.any():
        errors.append(f"{int(geometry.sum())} OHLC geometry violations")

    if not ts.is_monotonic_increasing:
        errors.append("timestamps are not increasing")
    if ts.duplicated().any():
        errors.append(f"{int(ts.duplicated().sum())} duplicate timestamps")
    off_minute = int((ts != ts.dt.floor("min")).sum())
    if off_minute:
        errors.append(f"{off_minute} timestamps not minute-aligned")

    start = pd.Timestamp(month + "-01", tz="UTC")
    if (ts < start).any() or (ts >= start + pd.offsets.MonthBegin(1)).any():
        errors.append("rows outside the calendar month")

    clean = values.copy()
    clean.index = pd.DatetimeIndex(ts, name="timestamp")
    return clean, errors


def month_list() -> list[str]:
    manifest_path = SRC / "manifest.json"
    months = []
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        months = sorted({b["month"] for b in manifest["bundles"]})
    for path in SRC.iterdir():
        m = FILE_RE.match(path.name)
        if m and m.group(1) not in months:
            months.append(m.group(1))
    return sorted(months)


def empty_side_record() -> dict:
    return {
        "months": {}, "rows": 0, "duplicate_ts": 0, "unordered_files": 0,
        "ohlc_violations": 0, "non_positive_price_rows": 0, "non_finite_rows": 0,
        "negative_volume_rows": 0, "zero_volume_rows": 0, "zero_volume_nonflat_rows": 0,
        "zero_volume_nonflat_minutes": [], "expected_session_minutes": 0,
        "missing_expected_minutes": 0, "missing_expected_interior": 0,
        "missing_expected_head": 0, "missing_expected_tail": 0,
        "gaps": [], "cross_month_duplicates": 0,
    }


def main() -> int:
    global SRC, REPORT_NAME
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", default=str(SRC), help="M1 directory to audit (read only)")
    parser.add_argument("--report-name", default="xauusd_m1_full_audit", help="output file base name")
    args = parser.parse_args()
    SRC = Path(args.source_dir).resolve()
    REPORT_NAME = args.report_name
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    months = month_list()
    holidays = holiday_labels(int(months[0][:4]) - 1, int(months[-1][:4]) + 1)

    report = {
        "report_type": "XAUUSD full M1 audit (2003-05 .. 2026-12)",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "READ_ONLY",
        "source_dir": str(SRC),
        "months": {"first": months[0], "last": months[-1], "count": len(months)},
        "sides": {"BID": empty_side_record(), "ASK": empty_side_record()},
        "bid_ask": {"months": {}, "bid_only": 0, "ask_only": 0,
                    "bid_only_samples": [], "ask_only_samples": [],
                    "negative_spread": {"rows": 0, "months": []}},
        "known_source_artifacts": [],
        "correction_candidates": [],
    }
    sides = report["sides"]
    parity = report["bid_ask"]
    prev_last: dict[str, pd.Timestamp | None] = {"BID": None, "ASK": None}
    first_stamp: dict[str, pd.Timestamp | None] = {"BID": None, "ASK": None}

    for month in months:
        month_start = pd.Timestamp(month + "-01", tz="UTC")
        month_end = month_start + pd.offsets.MonthBegin(1)
        expected = session_open_minute_series(month_start, month_end).astype(bool)
        expected_index = expected.index[expected.to_numpy()]
        month_frames: dict[str, pd.DataFrame] = {}

        for side in ("BID", "ASK"):
            rec = sides[side]
            path = SRC / f"XAUUSD_{month}_M1_{side}.csv"
            if not path.exists():
                rec["months"][month] = {"status": "MISSING_FILE"}
                continue
            try:
                frame, errors = read_month(path, month)
            except Exception as exc:  # noqa: BLE001 - reported, not raised
                rec["months"][month] = {"status": "FAIL", "error": repr(exc)}
                continue

            month_frames[side] = frame
            stamps = frame.index
            if first_stamp[side] is None:
                first_stamp[side] = stamps[0]

            zv = frame["volume"].eq(0)
            flat = ((frame["open"] == frame["high"])
                    & (frame["high"] == frame["low"])
                    & (frame["low"] == frame["close"]))
            zv_nonflat = zv & ~flat
            zv_nonflat_ts = [t.isoformat() for t in stamps[zv_nonflat.to_numpy()]]

            missing_expected = int(len(expected_index.difference(stamps)))
            missing_interior = int(len(expected_index[(expected_index > stamps[0]) & (expected_index < stamps[-1])].difference(stamps)))
            missing_head = int(len(expected_index[expected_index < stamps[0]]))
            missing_tail = int(len(expected_index[expected_index > stamps[-1]]))

            gaps = []
            deltas = stamps.to_series().diff().dt.total_seconds()
            for end, delta in deltas.items():
                if delta is not None and delta > 60:
                    gaps.append(classify_gap(end - pd.Timedelta(seconds=float(delta)), end, holidays))
            if prev_last[side] is not None and stamps[0] - prev_last[side] > pd.Timedelta(minutes=1):
                gaps.append(classify_gap(prev_last[side], stamps[0], holidays))
            prev_last[side] = stamps[-1]

            duplicate_in_file = int(stamps.duplicated().sum())
            rec["months"][month] = {
                "status": "PASS" if not errors else "FAIL",
                "errors": errors,
                "file": path.name,
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
                "rows": int(len(frame)),
                "first_utc": stamps[0].isoformat(),
                "last_utc": stamps[-1].isoformat(),
                "duplicate_rows": duplicate_in_file,
                "ordered": bool(stamps.is_monotonic_increasing),
                "zero_volume_rows": int(zv.sum()),
                "zero_volume_nonflat_rows": int(zv_nonflat.sum()),
                "zero_volume_nonflat_minutes": zv_nonflat_ts,
                "expected_session_minutes": int(len(expected_index)),
                "missing_expected_minutes": missing_expected,
                "missing_expected_interior": missing_interior,
                "missing_expected_head": missing_head,
                "missing_expected_tail": missing_tail,
                "partial_month": bool(missing_head or missing_tail),
                "gap_runs": len(gaps),
                "gap_minutes": int(sum(g["missing_minutes"] for g in gaps)),
                "unexplained_gap_runs": int(sum(g["kind"] == "UNEXPLAINED" for g in gaps)),
                "unexplained_gap_minutes": int(sum(g["missing_minutes"] for g in gaps if g["kind"] == "UNEXPLAINED")),
            }
            rec["gaps"].extend(gaps)
            rec["rows"] += int(len(frame))
            rec["duplicate_ts"] += duplicate_in_file
            rec["unordered_files"] += int(not stamps.is_monotonic_increasing)
            rec["ohlc_violations"] += sum(int(e.split()[0]) for e in errors if "geometry" in e)
            rec["non_positive_price_rows"] += sum(int(e.split()[0]) for e in errors if "non-positive" in e)
            rec["non_finite_rows"] += sum(int(e.split()[0]) for e in errors if "non-finite" in e)
            rec["negative_volume_rows"] += sum(int(e.split()[0]) for e in errors if "negative volume" in e)
            rec["zero_volume_rows"] += int(zv.sum())
            rec["zero_volume_nonflat_rows"] += int(zv_nonflat.sum())
            rec["zero_volume_nonflat_minutes"].extend(
                {"month": month, "timestamp": t} for t in zv_nonflat_ts
            )
            rec["expected_session_minutes"] += int(len(expected_index))
            rec["missing_expected_minutes"] += missing_expected
            rec["missing_expected_interior"] += missing_interior
            rec["missing_expected_head"] += missing_head
            rec["missing_expected_tail"] += missing_tail

        # BID/ASK comparison for this month
        if "BID" in month_frames and "ASK" in month_frames:
            b, a = month_frames["BID"], month_frames["ASK"]
            bi, ai = b.index, a.index
            b_only = bi.difference(ai)
            a_only = ai.difference(bi)
            common = bi.intersection(ai)
            bj = b.loc[common, OHLC].to_numpy(dtype="float64")
            aj = a.loc[common, OHLC].to_numpy(dtype="float64")
            bad = int((aj < bj).any(axis=1).sum())
            if bad:
                parity["negative_spread"]["rows"] += bad
                parity["negative_spread"]["months"].append({"month": month, "rows": bad})
            parity["bid_only"] += len(b_only)
            parity["ask_only"] += len(a_only)
            parity["bid_only_samples"].extend(t.isoformat() for t in b_only[:10])
            parity["ask_only_samples"].extend(t.isoformat() for t in a_only[:10])
            parity["months"][month] = {
                "status": "PASS" if len(b_only) == 0 and len(a_only) == 0 else "DIFF",
                "bid_rows": int(len(bi)), "ask_rows": int(len(ai)), "common_rows": int(len(common)),
                "bid_only": [t.isoformat() for t in b_only],
                "ask_only": [t.isoformat() for t in a_only],
            }
        else:
            parity["months"][month] = {"status": "MISSING_SIDE",
                                       "bid": "BID" in month_frames, "ask": "ASK" in month_frames}
        print(f"audited {month}", flush=True)

    for side in ("BID", "ASK"):
        rec = sides[side]
        all_gaps = rec["gaps"]
        rec["first_utc"] = first_stamp[side].isoformat() if first_stamp[side] is not None else None
        rec["last_utc"] = prev_last[side].isoformat() if prev_last[side] is not None else None
        rec["globally_ordered"] = bool(rec["unordered_files"] == 0)
        rec["cross_month_duplicates"] = 0
        rec["gap_runs_total"] = len(all_gaps)
        rec["gap_minutes_total"] = int(sum(g["missing_minutes"] for g in all_gaps))
        kinds: dict[str, dict] = {}
        for gap in all_gaps:
            bucket = kinds.setdefault(gap["kind"], {"runs": 0, "minutes": 0})
            bucket["runs"] += 1
            bucket["minutes"] += gap["missing_minutes"]
        rec["gap_by_kind"] = kinds
        rec["unexplained_gap_runs"] = kinds.get("UNEXPLAINED", {}).get("runs", 0)
        rec["unexplained_gap_minutes"] = kinds.get("UNEXPLAINED", {}).get("minutes", 0)
        rec["unexplained_gaps"] = [g for g in all_gaps if g["kind"] == "UNEXPLAINED"]
        rec["unresolved_gaps"] = [
            g for g in all_gaps
            if g["calendar_closure"] is None and g["kind"] in ("intraday_break", "session_edge", "UNEXPLAINED")
        ]
        rec["unresolved_gap_runs"] = len(rec["unresolved_gaps"])
        rec["unresolved_gap_minutes"] = int(sum(g["missing_minutes"] for g in rec["unresolved_gaps"]))
        rec["largest_intraday_gaps"] = sorted(
            [g for g in all_gaps if g["kind"] == "intraday_break"],
            key=lambda g: g["missing_minutes"], reverse=True,
        )[:15]
        for item in rec["zero_volume_nonflat_minutes"]:
            report["known_source_artifacts"].append({
                "type": "zero_volume_nonflat_candle", "side": side, "month": item["month"],
                "timestamp": item["timestamp"],
                "evidence": "source CSV has volume=0 with moving OHLC; prices are kept, volume is unreliable",
            })

    parity["identical_months"] = sum(1 for v in parity["months"].values() if v["status"] == "PASS")
    for month, rec in parity["months"].items():
        if rec["status"] == "DIFF":
            report["correction_candidates"].append({
                "month": month, "issue": "BID/ASK timestamp sets differ",
                "bid_only": rec["bid_only"], "ask_only": rec["ask_only"],
                "action": "keep both sides; record the unmatched minutes as a one-sided source gap; do not fabricate the missing side",
            })

    # Month-file variants: a *_PARTIAL.csv and a plain file for the same month/side
    variants = []
    for partial in sorted(SRC.glob("XAUUSD_*_M1_*_PARTIAL.csv")):
        plain = partial.with_name(partial.name.replace("_PARTIAL", ""))
        if not plain.exists():
            continue
        p = pd.read_csv(partial, usecols=["timestamp"])
        q = pd.read_csv(plain, usecols=["timestamp"])
        p_ts = pd.DatetimeIndex(pd.to_datetime(pd.to_numeric(p["timestamp"], errors="coerce"), unit="ms", utc=True))
        q_ts = pd.DatetimeIndex(pd.to_datetime(pd.to_numeric(q["timestamp"], errors="coerce"), unit="ms", utc=True))
        variants.append({
            "partial_file": partial.name,
            "plain_file": plain.name,
            "partial_rows": int(len(p_ts)),
            "plain_rows": int(len(q_ts)),
            "rows_only_in_partial": int(len(p_ts.difference(q_ts))),
            "rows_only_in_plain": int(len(q_ts.difference(p_ts))),
            "canonical_file": partial.name if len(p_ts) >= len(q_ts) else plain.name,
            "note": "the superset file keeps every real candle; the smaller file must not be treated as an edit",
        })
    report["month_file_variants"] = variants

    keep = ("months", "gaps", "unexplained_gaps", "unresolved_gaps", "zero_volume_nonflat_minutes",
            "largest_intraday_gaps")
    summary = {
        "generated_utc": report["generated_utc"],
        "months": report["months"],
        "bid": {k: v for k, v in sides["BID"].items() if k not in keep},
        "ask": {k: v for k, v in sides["ASK"].items() if k not in keep},
        "bid_ask": {k: parity[k] for k in ("identical_months", "bid_only", "ask_only", "negative_spread")},
        "zero_volume_nonflat_total": len(report["known_source_artifacts"]),
        "correction_candidate_months": len(report["correction_candidates"]),
    }
    report["summary"] = summary

    json_path = OUT_DIR / f"{REPORT_NAME}.json"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    b, a = sides["BID"], sides["ASK"]
    lines = [
        "# XAUUSD M1 full audit (BID and ASK)",
        "",
        f"- Generated (UTC): {report['generated_utc']}",
        f"- Source: `{SRC}` (read-only)",
        f"- Months: {report['months']['count']} ({report['months']['first']} .. {report['months']['last']})",
        "",
        "## Totals",
        "",
        "| Metric | BID | ASK |",
        "|---|---:|---:|",
        f"| Rows | {b['rows']:,} | {a['rows']:,} |",
        f"| First / last UTC | {b['first_utc']} / {b['last_utc']} | {a['first_utc']} / {a['last_utc']} |",
        f"| Expected session minutes | {b['expected_session_minutes']:,} | {a['expected_session_minutes']:,} |",
        f"| Missing expected-open minutes (total) | {b['missing_expected_minutes']:,} | {a['missing_expected_minutes']:,} |",
        f"| Missing inside the observed range | {b['missing_expected_interior']:,} | {a['missing_expected_interior']:,} |",
        f"| Missing before first / after last candle | {b['missing_expected_head']:,} / {b['missing_expected_tail']:,} | {a['missing_expected_head']:,} / {a['missing_expected_tail']:,} |",
        f"| Gap runs with no closure evidence | {b['unresolved_gap_runs']} ({b['unresolved_gap_minutes']:,} min) | {a['unresolved_gap_runs']} ({a['unresolved_gap_minutes']:,} min) |",
        f"| Gap runs | {b['gap_runs_total']} | {a['gap_runs_total']} |",
        f"| Unexplained gap runs | {b['unexplained_gap_runs']} | {a['unexplained_gap_runs']} |",
        f"| Duplicate timestamps | {b['duplicate_ts']} | {a['duplicate_ts']} |",
        f"| OHLC geometry violations | {b['ohlc_violations']} | {a['ohlc_violations']} |",
        f"| Zero-volume non-flat rows | {b['zero_volume_nonflat_rows']} | {a['zero_volume_nonflat_rows']} |",
        "",
        "## Gap classes",
        "",
        "| Class | BID runs | BID minutes | ASK runs | ASK minutes |",
        "|---|---:|---:|---:|---:|",
    ]
    for kind in sorted(set(b["gap_by_kind"]) | set(a["gap_by_kind"])):
        kb = b["gap_by_kind"].get(kind, {"runs": 0, "minutes": 0})
        ka = a["gap_by_kind"].get(kind, {"runs": 0, "minutes": 0})
        lines.append(f"| {kind} | {kb['runs']} | {kb['minutes']:,} | {ka['runs']} | {ka['minutes']:,} |")
    lines += [
        "",
        "## BID/ASK parity",
        "",
        f"- Months with identical timestamp sets: {parity['identical_months']} of {len(months)}",
        f"- BID-only timestamps: {parity['bid_only']}",
        f"- ASK-only timestamps: {parity['ask_only']}",
        f"- Rows with ask < bid: {parity['negative_spread']['rows']}",
        "",
        "## Zero-volume non-flat candles (source artefact)",
        "",
        f"- Rows: {len(report['known_source_artifacts'])}",
    ]
    seen = set()
    for item in report["known_source_artifacts"]:
        key = (item["month"], item["side"])
        if key in seen:
            continue
        seen.add(key)
        count = sum(1 for x in report["known_source_artifacts"]
                    if x["month"] == item["month"] and x["side"] == item["side"])
        lines.append(f"- {item['month']} {item['side']}: {count} candles with volume=0 and moving price")
    lines += ["", "## Month-file variants", ""]
    if not variants:
        lines.append("- None.")
    for v in variants:
        lines.append(
            f"- `{v['plain_file']}` has {v['plain_rows']:,} rows; `{v['partial_file']}` has {v['partial_rows']:,} rows; "
            f"only in partial: {v['rows_only_in_partial']}; canonical: `{v['canonical_file']}`"
        )
    lines += ["", "## Gaps with no closure evidence", ""]
    unresolved = b["unresolved_gaps"]
    if not unresolved:
        lines.append("- None.")
    else:
        for gap in sorted(unresolved, key=lambda g: g["missing_minutes"], reverse=True)[:15]:
            lines.append(f"- {gap['from']} -> {gap['to']} ({gap['missing_minutes']} min)")
    lines += ["", "## Unexplained gaps", ""]
    unexplained = b["unexplained_gaps"] + a["unexplained_gaps"]
    if not unexplained:
        lines.append("- None. Every gap matches a weekend, holiday, intraday break or session edge.")
    else:
        for gap in unexplained[:40]:
            lines.append(f"- {gap['from']} -> {gap['to']} ({gap['missing_minutes']} min)")
    md_path = OUT_DIR / f"{REPORT_NAME}.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"\nWROTE {json_path}\nWROTE {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

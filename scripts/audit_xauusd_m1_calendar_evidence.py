#!/usr/bin/env python3
"""Evidence-based gap audit for the flat XAUUSD M1 archive (read-only).

Rules
-----
* A gap is `CLOSED_VERIFIED` only when a dated provider calendar entry or a
documented override covers the whole missing window.
* Gap length, weekday name and generic US holiday lists are never evidence.
* Expected-open minutes are counted only inside the real archive coverage.
* Nothing is downloaded, rewritten or filled. December 2026 is excluded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import (  # noqa: E402
    GOLD_LIVE_LAUNCH_UTC, regular_hours_open_minute_series,
    session_model_known_mask, session_open_minute_series,
)

SIDES = ("bid", "ask")
FIRST_MONTH = "2003-05"
LAST_MONTH = "2026-11"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_calendar_evidence(calendar_dir: Path) -> list[dict]:
    """Dated closure windows from the repository calendar files."""
    windows: list[dict] = []
    for path in sorted(calendar_dir.glob("dukascopy_xauusd_breaks_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for entry in data.get("entries", []):
            windows.append({
                "start_utc": pd.Timestamp(entry["start_utc"]).tz_convert("UTC"),
                "end_utc": pd.Timestamp(entry["end_utc"]).tz_convert("UTC"),
                "kind": "provider_calendar",
                "source_file": path.name,
                "source_id": str(entry.get("id") or ""),
                "reason": str(entry.get("reason", "")),
            })
    overrides = calendar_dir / "xauusd_documented_overrides.json"
    if overrides.is_file():
        data = json.loads(overrides.read_text(encoding="utf-8"))
        for entry in data.get("entries", []):
            if entry.get("type") != "close":
                continue
            windows.append({
                "start_utc": pd.Timestamp(entry["start_utc"]).tz_convert("UTC"),
                "end_utc": pd.Timestamp(entry["end_utc"]).tz_convert("UTC"),
                "kind": "documented_override",
                "source_file": overrides.name,
                "source_id": str(entry.get("id") or ""),
                "reason": str(entry.get("reason") or entry.get("id") or ""),
            })
    return windows


def classify_gap(last_present: pd.Timestamp, first_present: pd.Timestamp,
                 evidence: list[dict]) -> dict:
    """Classify a timestamp gap without applying the live schedule before product launch."""
    missing_start = last_present + pd.Timedelta(minutes=1)
    missing_end = first_present - pd.Timedelta(minutes=1)
    minutes = int((first_present - last_present).total_seconds() // 60) - 1
    if minutes < 1:
        return {"status": "NOT_A_GAP", "minutes": 0}

    missing_index = pd.date_range(missing_start, first_present, freq="1min", inclusive="left")
    prelaunch = missing_index[missing_index < GOLD_LIVE_LAUNCH_UTC]
    known_index = missing_index[missing_index >= GOLD_LIVE_LAUNCH_UTC]
    expected_open = pd.DatetimeIndex([], tz='UTC')
    regular_open = pd.DatetimeIndex([], tz='UTC')
    if len(known_index):
        regular_slots = regular_hours_open_minute_series(known_index[0], first_present)
        regular_open = pd.DatetimeIndex(regular_slots.index[regular_slots.to_numpy() == 1])
        slots = session_open_minute_series(known_index[0], first_present)
        expected_open = pd.DatetimeIndex(slots.index[slots.to_numpy() == 1])

    covered_expected = []
    uncovered_expected = []
    for stamp in regular_open:
        minute_end = stamp + pd.Timedelta(minutes=1)
        # Match the session calendar's half-open interval-overlap rule. Dukascopy
        # publishes exact break boundaries at second 59; the M1 bar intersecting
        # that boundary is treated as closed, not as an unexplained missing bar.
        matches = [
            item for item in evidence
            if item["start_utc"] < minute_end
            and item["end_utc"] > stamp
        ]
        if matches:
            covered_expected.append((stamp, matches))
        else:
            uncovered_expected.append(stamp)

    relevant_items = []
    seen = set()
    for _stamp, matches in covered_expected:
        for item in matches:
            key = (item["source_file"], item["source_id"])
            if key not in seen:
                seen.add(key)
                relevant_items.append({
                    "source_file": item["source_file"],
                    "source_id": item["source_id"],
                    "kind": item["kind"],
                    "reason": item["reason"],
                    "start_utc": item["start_utc"].isoformat(),
                    "end_utc": item["end_utc"].isoformat(),
                })

    if len(prelaunch):
        status = "UNVERIFIED_PRE_LAUNCH_SESSION_REGIME"
        note = "the gap overlaps the pre-2011-04-10T22:00:00Z first-full-session boundary; the live-product schedule is not evidence for this period"
    elif not len(regular_open):
        status = "REGULAR_SCHEDULE_CLOSED"
        note = "all missing minutes fall within weekly/daily closures or Dukascopy's US-national-holiday fallback outside exact provider-calendar coverage"
    elif not len(uncovered_expected):
        status = "CLOSED_VERIFIED"
        note = "dated provider evidence covers every regular-hours minute in the gap"
    else:
        status = "UNVERIFIED_EXPECTED_OPEN_GAP"
        note = "one or more regular-hours minutes lack dated provider closure evidence after applying the weekly/daily schedule and official US-national-holiday fallback"

    return {
        "status": status,
        "minutes": minutes,
        "date_utc": missing_start.date().isoformat(),
        "missing_start_utc": missing_start.isoformat(),
        "missing_end_utc": missing_end.isoformat(),
        "last_present_utc": last_present.isoformat(),
        "first_present_utc": first_present.isoformat(),
        "prelaunch_unverified_minutes": int(len(prelaunch)),
        "known_regime_expected_open_minutes": int(len(expected_open)),
        "regular_hours_minutes": int(len(regular_open)),
        "uncovered_regular_hours_minutes": int(len(uncovered_expected)),
        "evidence": relevant_items,
        "evidence_note": note,
    }


def load_timestamps(archive: Path, side: str, months: list[str]) -> pd.DatetimeIndex:
    parts = []
    for month in months:
        path = archive / f"XAUUSD_{month}_M1_{side.upper()}.csv"
        frame = pd.read_csv(path, usecols=["timestamp"])
        parts.append(pd.to_datetime(frame["timestamp"], unit="ms", utc=True))
    return pd.DatetimeIndex(pd.concat(parts, ignore_index=True))


def archive_coverage(index: pd.DatetimeIndex) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Real coverage of one side: first and last timestamp in the archive."""
    if len(index) == 0:
        raise ValueError("archive index is empty")
    return pd.Timestamp(index[0]), pd.Timestamp(index[-1])


def expected_minutes_for_month(month: str, coverage_start: pd.Timestamp,
                               coverage_end: pd.Timestamp) -> pd.DatetimeIndex:
    """Expected-open minutes of a month, kept only inside the real coverage window."""
    start = pd.Timestamp(f"{month}-01", tz="UTC")
    end = start + pd.offsets.MonthBegin(1)
    slots = session_open_minute_series(start, end)
    known = session_model_known_mask(slots.index)
    expected_mask = (slots.to_numpy() == 1) & known.to_numpy()
    expected = pd.DatetimeIndex(slots.index[expected_mask])
    return expected[(expected >= coverage_start) & (expected <= coverage_end)]


def missing_session_runs(index: pd.DatetimeIndex, months: list[str]) -> tuple[int, int, list[dict]]:
    """Expected-open minutes inside coverage that the archive does not hold."""
    coverage_start, coverage_end = archive_coverage(index)
    total = 0
    missing_all: list[pd.Timestamp] = []
    for month in months:
        start = pd.Timestamp(f"{month}-01", tz="UTC")
        end = start + pd.offsets.MonthBegin(1)
        expected = expected_minutes_for_month(month, coverage_start, coverage_end)
        present = index[(index >= start) & (index < end)]
        missing = expected.difference(present)
        total += len(missing)
        missing_all.extend(missing.tolist())
    runs: list[dict] = []
    if not missing_all:
        return 0, 0, runs
    ordered = pd.DatetimeIndex(sorted(missing_all))
    start = prev = ordered[0]
    for value in ordered[1:]:
        if value - prev == pd.Timedelta(minutes=1):
            prev = value
            continue
        runs.append({"start_utc": start.isoformat(), "end_utc": prev.isoformat(),
                     "minutes": int((prev - start).total_seconds() // 60) + 1})
        start = prev = value
    runs.append({"start_utc": start.isoformat(), "end_utc": prev.isoformat(),
                 "minutes": int((prev - start).total_seconds() // 60) + 1})
    return total, len(runs), runs


def side_report(archive: Path, side: str, months: list[str], evidence: list[dict]) -> dict:
    index = load_timestamps(archive, side, months)
    gaps = []
    previous = None
    for stamp in index:
        if previous is not None and stamp - previous > pd.Timedelta(minutes=1):
            gaps.append(classify_gap(previous, stamp, evidence))
        previous = stamp
    verified = [g for g in gaps if g["status"] == "CLOSED_VERIFIED"]
    schedule_closed = [g for g in gaps if g["status"] == "REGULAR_SCHEDULE_CLOSED"]
    unverified = [g for g in gaps if g["status"].startswith("UNVERIFIED")]
    prelaunch_unverified = [g for g in gaps if g["status"] == "UNVERIFIED_PRE_LAUNCH_SESSION_REGIME"]
    expected_open_unverified = [g for g in gaps if g["status"] == "UNVERIFIED_EXPECTED_OPEN_GAP"]
    expected_missing, run_count, runs = missing_session_runs(index, months)
    prelaunch_coverage = bool(index[0] < GOLD_LIVE_LAUNCH_UTC)
    return {
        "side": side,
        "rows": int(len(index)),
        "first_utc": index[0].isoformat(),
        "last_utc": index[-1].isoformat(),
        "duplicates": int(index.duplicated().sum()),
        "ordered": bool(index.is_monotonic_increasing),
        "gap_runs": len(gaps),
        "gap_minutes_total": sum(g["minutes"] for g in gaps),
        "verified_runs": len(verified),
        "verified_minutes": sum(g["minutes"] for g in verified),
        "regular_schedule_closed_runs": len(schedule_closed),
        "regular_schedule_closed_minutes": sum(g["minutes"] for g in schedule_closed),
        "unverified_runs": len(unverified),
        "unverified_minutes": sum(g["minutes"] for g in unverified),
        "unverified_prelaunch_session_runs": len(prelaunch_unverified),
        "unverified_expected_open_runs": len(expected_open_unverified),
        "prelaunch_session_regime_status": "UNVERIFIED" if prelaunch_coverage else "NOT_IN_ARCHIVE_RANGE",
        "expected_open_missing_minutes": expected_missing,
        "expected_open_missing_runs": run_count,
        "coverage_start_utc": index[0].isoformat(),
        "coverage_end_utc": index[-1].isoformat(),
        "expected_open_missing_run_list": runs,
        "verdict": "PASS" if not unverified and not prelaunch_coverage else "NOT_READY_UNVERIFIED_SESSION_OR_GAPS",
        "gaps": gaps,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, default=ROOT / "data" / "output" / "xauusd_all")
    parser.add_argument("--calendar-dir", type=Path, default=ROOT / "data" / "calendar")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "reports" / "data_quality" / "xauusd_m1_calendar_evidence.json")
    args = parser.parse_args()

    archive = args.archive_dir
    manifest = json.loads((archive / "manifest.json").read_text(encoding="utf-8"))
    months = sorted(b["month"] for b in manifest["bundles"]
                    if FIRST_MONTH <= b["month"] <= LAST_MONTH)
    evidence = load_calendar_evidence(args.calendar_dir)

    report = {
        "report_type": "XAUUSD M1 gap audit with dated calendar evidence",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "READ_ONLY",
        "archive_dir": str(archive.resolve()),
        "verified_range": {"first_month": FIRST_MONTH, "last_month": LAST_MONTH,
                           "months": len(months),
                           "excluded": ["2026-12 (PARTIAL, outside the verified range)"]},
        "calendar_evidence": {
            "entries": len(evidence),
            "first_start_utc": min((e["start_utc"] for e in evidence), default=None).isoformat() if evidence else None,
            "last_end_utc": max((e["end_utc"] for e in evidence), default=None).isoformat() if evidence else None,
            "note": "Dated provider calendar and documented closures only. Length and weekday are not evidence.",
            "calendar_files_sha256": {
                p.name: sha256_file(p)
                for p in sorted(args.calendar_dir.glob("*.json"))
            },
        },
        "session_model": {
            "known_from_utc": GOLD_LIVE_LAUNCH_UTC.isoformat(),
            "pre_launch_regime": "UNVERIFIED; the live-product session model is not applied as historical evidence",
            "regular_schedule_closed_classification": "gaps wholly outside the documented live-product expected-open calendar after launch",
        },
        "definitions": {
            "gap_minutes_total": "sum over gaps of (first_present - last_present) in minutes, minus one minute per gap; includes closed-market time",
            "expected_open_missing_minutes": "expected-open minutes only from the documented live-product regime, clipped to real archive coverage",
            "regular_schedule_closed": "all missing minutes fall within weekly/daily closures or the official US-national-holiday fallback outside exact provider-calendar coverage",
        },
        "documented_boundary_exceptions": [],
        "sides": {},
    }

    for side in SIDES:
        report["sides"][side] = side_report(archive, side, months, evidence)

    for side, entry in (("bid", "XAUUSD_2014-04_M1_BID.csv"), ("ask", "XAUUSD_2014-04_M1_ASK.csv")):
        path = archive / entry
        frame = pd.read_csv(path)
        stamps = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
        target = pd.Timestamp("2014-04-20T21:59:00+00:00")
        row = frame[stamps == target]
        if len(row):
            values = row.iloc[0]
            report["documented_boundary_exceptions"].append({
                "file": entry,
                "utc": target.isoformat(),
                "open": float(values["open"]), "high": float(values["high"]),
                "low": float(values["low"]), "close": float(values["close"]),
                "volume": float(values["volume"]),
                "reason": "provider reopen reseed print one minute before the 22:00 UTC Monday reopen after Easter",
                "classification": "PROVIDER_BOUNDARY_PRINT",
                "inside_verified_closure": any(
                    item["start_utc"] <= target < item["end_utc"] for item in evidence
                ),
            })

    report["bid_ask_identical"] = {
        "identical": all(
            report["sides"]["bid"][k] == report["sides"]["ask"][k]
            for k in ("rows", "gap_runs", "gap_minutes_total", "verified_runs",
                      "regular_schedule_closed_runs", "unverified_runs",
                      "unverified_prelaunch_session_runs", "unverified_expected_open_runs",
                      "expected_open_missing_minutes")
        ),
    }
    report["verdict"] = (
        "PASS" if report["bid_ask_identical"]["identical"]
        and not report["sides"]["bid"]["unverified_runs"]
        and report["sides"]["bid"]["prelaunch_session_regime_status"] != "UNVERIFIED"
        else "NOT_READY_UNVERIFIED_SESSION_OR_GAPS"
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "verdict": report["verdict"],
        "calendar_entries": len(evidence),
        "bid": {k: report["sides"]["bid"][k] for k in
                ("gap_runs", "gap_minutes_total", "verified_runs", "regular_schedule_closed_runs",
                 "unverified_runs", "unverified_prelaunch_session_runs",
                 "unverified_expected_open_runs", "expected_open_missing_minutes", "expected_open_missing_runs")},
        "ask_unverified_runs": report["sides"]["ask"]["unverified_runs"],
        "output": str(args.output),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

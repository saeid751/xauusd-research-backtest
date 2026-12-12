#!/usr/bin/env python3
"""Evidence-based gap audit for the flat XAUUSD M1 archive (read-only).

Rules
-----
* A gap is `CLOSED_VERIFIED` only when a dated provider calendar entry or a
  documented override covers the whole missing window. Each entry keeps its
  source file and reason text.
* Gap length, weekday name and generic US holiday lists are never used as
  evidence. A gap with no covering dated entry is `UNVERIFIED`.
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

from market_sessions import session_open_minute_series  # noqa: E402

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
    """Classify one gap using dated evidence only.

    The missing window is (last_present, first_present) exclusive. A window is
    verified only when one dated entry covers the whole missing window.
    """
    missing_start = last_present + pd.Timedelta(minutes=1)
    missing_end = first_present - pd.Timedelta(minutes=1)
    minutes = int((first_present - last_present).total_seconds() // 60) - 1
    if minutes < 1:
        return {"status": "NOT_A_GAP", "minutes": 0}
    covering = [
        {
            "source_file": item["source_file"],
            "source_id": item["source_id"],
            "kind": item["kind"],
            "reason": item["reason"],
            "start_utc": item["start_utc"].isoformat(),
            "end_utc": item["end_utc"].isoformat(),
        }
        for item in evidence
        if item["start_utc"] <= missing_start and item["end_utc"] >= missing_end
    ]
    return {
        "status": "CLOSED_VERIFIED" if covering else "UNVERIFIED",
        "minutes": minutes,
        "date_utc": missing_start.date().isoformat(),
        "missing_start_utc": missing_start.isoformat(),
        "missing_end_utc": missing_end.isoformat(),
        "last_present_utc": last_present.isoformat(),
        "first_present_utc": first_present.isoformat(),
        "evidence": covering,
        "evidence_note": (
            "covered by dated provider calendar entry" if covering
            else "no dated calendar entry covers this window; length and weekday are not evidence"
        ),
    }


def load_timestamps(archive: Path, side: str, months: list[str]) -> pd.DatetimeIndex:
    parts = []
    for month in months:
        path = archive / f"XAUUSD_{month}_M1_{side.upper()}.csv"
        frame = pd.read_csv(path, usecols=["timestamp"])
        parts.append(pd.to_datetime(frame["timestamp"], unit="ms", utc=True))
    return pd.DatetimeIndex(pd.concat(parts, ignore_index=True))


def archive_coverage(index: pd.DatetimeIndex) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Real coverage of one side: first and last timestamp that the archive holds."""
    if len(index) == 0:
        raise ValueError("archive index is empty")
    return pd.Timestamp(index[0]), pd.Timestamp(index[-1])


def expected_minutes_for_month(month: str, coverage_start: pd.Timestamp,
                               coverage_end: pd.Timestamp) -> pd.DatetimeIndex:
    """Expected-open minutes of a month, kept only inside the real coverage window.

    A month that starts before the first archived minute or ends after the last
    archived minute must not report the uncovered part as missing data.
    """
    start = pd.Timestamp(f"{month}-01", tz="UTC")
    end = start + pd.offsets.MonthBegin(1)
    slots = session_open_minute_series(start, end)
    expected = pd.DatetimeIndex(slots.index[slots.to_numpy() == 1])
    return expected[(expected >= coverage_start) & (expected <= coverage_end)]


def missing_session_runs(index: pd.DatetimeIndex, months: list[str]) -> tuple[int, int, list[dict]]:
    """Expected-open minutes inside archive coverage that the archive does not hold."""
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
    unverified = [g for g in gaps if g["status"] == "UNVERIFIED"]
    expected_missing, run_count, runs = missing_session_runs(index, months)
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
        "unverified_runs": len(unverified),
        "unverified_minutes": sum(g["minutes"] for g in unverified),
        "expected_open_missing_minutes": expected_missing,
        "expected_open_missing_runs": run_count,
        "coverage_start_utc": index[0].isoformat(),
        "coverage_end_utc": index[-1].isoformat(),
        "expected_open_missing_run_list": runs,
        "verdict": "PASS" if not unverified else "NOT_READY_UNVERIFIED_GAPS",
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
    coverage = {
        "entries": len(evidence),
        "first_start_utc": min((e["start_utc"] for e in evidence), default=None),
        "last_end_utc": max((e["end_utc"] for e in evidence), default=None),
    }

    report = {
        "report_type": "XAUUSD M1 gap audit with dated calendar evidence",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "READ_ONLY",
        "archive_dir": str(archive.resolve()),
        "verified_range": {"first_month": FIRST_MONTH, "last_month": LAST_MONTH,
                           "months": len(months),
                           "excluded": ["2026-12 (PARTIAL, outside the verified range)"]},
        "calendar_evidence": {
            "entries": coverage["entries"],
            "first_start_utc": coverage["first_start_utc"].isoformat() if coverage["first_start_utc"] else None,
            "last_end_utc": coverage["last_end_utc"].isoformat() if coverage["last_end_utc"] else None,
            "note": "Dated provider calendar and documented closures only. Length and weekday are not evidence.",
            "calendar_files_sha256": {
                p.name: sha256_file(p)
                for p in sorted(args.calendar_dir.glob("*.json"))
            },
        },
        "definitions": {
            "gap_minutes_total": "sum over gaps of (first_present - last_present) in minutes, minus one minute per gap; includes closed-market time",
            "expected_open_missing_minutes": "minutes the project session calendar marks open but the archive does not contain; the exact UTC runs are listed per side",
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

    identical = all(
        report["sides"]["bid"][k] == report["sides"]["ask"][k]
        for k in ("rows", "gap_runs", "gap_minutes_total",
                  "verified_runs", "unverified_runs", "expected_open_missing_minutes")
    )
    report["bid_ask_identical"] = {
        "identical": identical,
        "bid_only": int(len(load_timestamps(archive, "bid", months).difference(
            load_timestamps(archive, "ask", months)))),
        "ask_only": int(len(load_timestamps(archive, "ask", months).difference(
            load_timestamps(archive, "bid", months)))),
    }
    report["verdict"] = (
        "PASS" if identical and not report["sides"]["bid"]["unverified_runs"] else
        "NOT_READY_UNVERIFIED_GAPS"
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "verdict": report["verdict"],
        "calendar_entries": coverage["entries"],
        "calendar_first": report["calendar_evidence"]["first_start_utc"],
        "bid": {k: report["sides"]["bid"][k] for k in
                ("gap_runs", "gap_minutes_total", "verified_runs", "unverified_runs",
                 "expected_open_missing_minutes")},
        "ask_unverified_runs": report["sides"]["ask"]["unverified_runs"],
        "output": str(args.output),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

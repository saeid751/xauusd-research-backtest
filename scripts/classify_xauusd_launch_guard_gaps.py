#!/usr/bin/env python3
"""Partition existing XAUUSD M1 gap runs around the live-session launch guard.

This is a regime-boundary inventory only. It does NOT prove that a gap was a
market closure, does NOT infer historical trading hours, and never modifies
raw candles. A gap is classified by its inclusive missing-minute interval:
  PRE_LAUNCH_ONLY   end < launch
  POST_LAUNCH_ONLY  start >= launch
  CROSSES_LAUNCH    start < launch <= end
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

DEFAULT_LAUNCH = "2011-04-10T22:00:00Z"
CLASSES = ("PRE_LAUNCH_ONLY", "POST_LAUNCH_ONLY", "CROSSES_LAUNCH")


def parse_utc(value: str) -> datetime:
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError(f"timestamp must include timezone: {value}")
    return stamp.astimezone(timezone.utc)


def gap_bounds(record: dict[str, Any]) -> tuple[datetime, datetime]:
    """Return inclusive missing-minute bounds from either supported gap schema."""
    if record.get("missing_start_utc") and record.get("missing_end_utc"):
        start = parse_utc(record["missing_start_utc"])
        end = parse_utc(record["missing_end_utc"])
    elif record.get("from") and record.get("to"):
        # In the full-audit schema, from/to are the neighbouring present bars.
        start = parse_utc(record["from"]) + timedelta(minutes=1)
        end = parse_utc(record["to"]) - timedelta(minutes=1)
    else:
        raise ValueError("gap needs missing_start_utc/missing_end_utc or from/to")
    for label, stamp in (("missing interval start", start), ("missing interval end", end)):
        if stamp.second != 0 or stamp.microsecond != 0:
            raise ValueError(
                f"{label} must be aligned to a whole UTC minute: {stamp.isoformat()}"
            )
    if end < start:
        raise ValueError(f"invalid or empty missing interval: {start.isoformat()}..{end.isoformat()}")
    return start, end


def classify_regime(start: datetime, end: datetime, launch: datetime) -> dict[str, Any]:
    if end < launch:
        label = "PRE_LAUNCH_ONLY"
    elif start >= launch:
        label = "POST_LAUNCH_ONLY"
    else:
        label = "CROSSES_LAUNCH"
    pre_end = min(end, launch - timedelta(minutes=1))
    pre_minutes = max(0, int((pre_end - start).total_seconds() // 60) + 1) if start < launch else 0
    post_start = max(start, launch)
    post_minutes = max(0, int((end - post_start).total_seconds() // 60) + 1) if end >= launch else 0
    total = int((end - start).total_seconds() // 60) + 1
    if pre_minutes + post_minutes != total:
        raise AssertionError("launch-boundary partition lost or double-counted minutes")
    return {
        "regime_class": label,
        "missing_start_utc": start.isoformat(),
        "missing_end_utc": end.isoformat(),
        "missing_minutes": total,
        "prelaunch_minutes": pre_minutes,
        "postlaunch_minutes": post_minutes,
    }


def extract_sides(payload: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    if isinstance(payload.get("sides"), dict):
        sides = {}
        for key, value in payload["sides"].items():
            if isinstance(value, dict) and isinstance(value.get("gaps"), list):
                sides[str(key).upper()] = value["gaps"]
        if sides:
            return sides
    if isinstance(payload.get("gaps"), dict):
        return {str(k).upper(): v for k, v in payload["gaps"].items() if isinstance(v, list)}
    raise ValueError("input JSON has no sides.<side>.gaps or gaps.<side> inventories")


def classify_inventory(payload: dict[str, Any], source_sha256: str,
                       launch_value: str = DEFAULT_LAUNCH) -> dict[str, Any]:
    launch = parse_utc(launch_value)
    sides = extract_sides(payload)
    output_sides: dict[str, Any] = {}
    for side, records in sorted(sides.items()):
        classified = []
        counts: Counter[str] = Counter()
        minutes: Counter[str] = Counter()
        for ordinal, record in enumerate(records):
            start, end = gap_bounds(record)
            result = classify_regime(start, end, launch)
            result.update({
                "source_gap_index": ordinal,
                "source_status": record.get("status", record.get("class")),
                "source_from": record.get("from"),
                "source_to": record.get("to"),
                "source_date_utc": record.get("date_utc"),
            })
            classified.append(result)
            counts[result["regime_class"]] += 1
            minutes[result["regime_class"]] += result["missing_minutes"]
        output_sides[side] = {
            "gap_runs": len(classified),
            "classes": {key: counts.get(key, 0) for key in CLASSES},
            "missing_minutes_by_class": {key: minutes.get(key, 0) for key in CLASSES},
            "gaps": classified,
        }

    parity = None
    if "BID" in output_sides and "ASK" in output_sides:
        def keys(side: str) -> list[tuple[str, str]]:
            return sorted((g["missing_start_utc"], g["missing_end_utc"])
                          for g in output_sides[side]["gaps"])
        parity = {
            "identical_gap_intervals": keys("BID") == keys("ASK"),
            "bid_gap_runs": len(keys("BID")),
            "ask_gap_runs": len(keys("ASK")),
        }
    return {
        "report_type": "XAUUSD M1 launch-guard gap regime partition",
        "mode": "READ_ONLY_NO_CLOSURE_INFERENCE",
        "launch_guard_utc": launch.isoformat(),
        "source_sha256": source_sha256,
        "rules": {
            "PRE_LAUNCH_ONLY": "all missing minutes are before launch; historical session regime remains unverified",
            "POST_LAUNCH_ONLY": "all missing minutes are at/after launch; requires normal post-launch evidence review",
            "CROSSES_LAUNCH": "the missing interval straddles launch; pre/post portions are counted separately",
        },
        "important_limit": "These classes describe only the interval's position relative to launch. None means CLOSED_VERIFIED or proves that the provider market was closed.",
        "sides": output_sides,
        "bid_ask_parity": parity,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# XAUUSD M1 launch-guard gap partition",
        "",
        f"- Launch guard (UTC): {report['launch_guard_utc']}",
        f"- Source SHA-256: {report['source_sha256']}",
        "- Mode: read-only; no closure inference; no raw-data mutation.",
        "",
        "| Side | Total runs | Pre-launch only | Post-launch only | Crosses launch |",
        "|---|---:|---:|---:|---:|",
    ]
    for side, item in report["sides"].items():
        c = item["classes"]
        lines.append(f"| {side} | {item['gap_runs']} | {c['PRE_LAUNCH_ONLY']} | {c['POST_LAUNCH_ONLY']} | {c['CROSSES_LAUNCH']} |")
    lines += ["", "## Interpretation", "", report["important_limit"], ""]
    if report["bid_ask_parity"] is not None:
        lines.append(f"- BID/ASK gap intervals identical: {report['bid_ask_parity']['identical_gap_intervals']}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True,
                        help="Existing gap inventory JSON; raw candle files are not read")
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path)
    parser.add_argument("--launch-utc", default=DEFAULT_LAUNCH)
    args = parser.parse_args()
    raw = args.input.read_bytes()
    payload = json.loads(raw.decode("utf-8"))
    report = classify_inventory(payload, hashlib.sha256(raw).hexdigest(), args.launch_utc)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.output_md:
        args.output_md.parent.mkdir(parents=True, exist_ok=True)
        args.output_md.write_text(render_markdown(report) + "\n", encoding="utf-8")
    print(json.dumps({
        "launch_guard_utc": report["launch_guard_utc"],
        "source_sha256": report["source_sha256"],
        "sides": {side: {"gap_runs": item["gap_runs"], "classes": item["classes"]}
                  for side, item in report["sides"].items()},
        "bid_ask_parity": report["bid_ask_parity"],
        "outputs": {"json": str(args.output_json), "markdown": str(args.output_md) if args.output_md else None},
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

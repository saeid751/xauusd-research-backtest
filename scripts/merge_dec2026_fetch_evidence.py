#!/usr/bin/env python3
"""Merge every December-2026 fetch attempt into one evidence file.

Inputs
------
* `xauusd_dec2026_fetch_attempts_run1.json` — the first full pass over the
  hour range (real HTTP status codes and connection errors).
* `/tmp/fill_two_keep.log` — the patient retry that fetched 2026-12-11 13h and
  confirmed 22h is empty.
* `xauusd_dec2026_fetch_attempts.json` — the final pass that appended candles
  (cached hours plus live attempts).

Output
------
`xauusd_dec2026_fetch_attempts.json` with every attempt, a per-host and
per-status summary, and the list of hours that returned data.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports" / "full_audit"
RUN1 = REPORTS / "xauusd_dec2026_fetch_attempts_run1.json"
FINAL = REPORTS / "xauusd_dec2026_fetch_attempts.json"
FILL = Path("/tmp/fill_two_keep.log")


def load_run(path: Path, run_name: str) -> list[dict]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    out = []
    for rec in data.get("attempts", []):
        rec = dict(rec)
        rec["run"] = run_name
        out.append(rec)
    return out


def load_fill(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        rec = json.loads(line)
        out.append({
            "hour_utc": f"2026-12-11T{rec['hour']:02d}:00:00+00:00",
            "pass": "patient-retry",
            "attempt": rec["attempt"],
            "host": rec["host"],
            "url": rec["url"],
            "http_status": rec.get("status"),
            "bytes": rec.get("bytes", 0),
            "outcome": rec["outcome"],
            "error": rec.get("error"),
            "requested_at_utc": None,
            "run": "patient-retry",
        })
    return out


def main() -> int:
    final = json.loads(FINAL.read_text(encoding="utf-8")) if FINAL.exists() else {}
    attempts = load_run(RUN1, "pass-run-1") + load_fill(FILL) + load_run(FINAL, "final-append-run")

    seen, unique = set(), []
    for rec in attempts:
        key = (rec["hour_utc"], rec.get("run"), rec.get("attempt"), rec.get("host"))
        if key in seen:
            continue
        seen.add(key)
        unique.append(rec)

    cache = Path("/tmp/xauusd_dec2026_cache")
    cached_hours = {"with_ticks": [], "empty": []}
    if cache.is_dir():
        for item in sorted(cache.glob("*.bi5")):
            hour = datetime.strptime(item.stem, "%Y%m%d%H").replace(tzinfo=timezone.utc)
            key = "with_ticks" if item.stat().st_size else "empty"
            cached_hours[key].append(hour.isoformat())

    by_outcome = Counter(r["outcome"] for r in unique)
    by_host = Counter(r["host"] for r in unique)
    statuses = Counter(str(r.get("http_status")) for r in unique)
    live = [r for r in unique if r["outcome"] == "OK"]

    merged = {
        "report_type": "December 2026 M1 gap fetch from the primary Dukascopy tick feed",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "instrument": "XAUUSD",
        "cut_utc": final.get("cut_utc"),
        "hour_range": final.get("hour_range"),
        "hosts_tried": final.get("hosts", []),
        "retry_policy": {
            "passes": 10,
            "attempts_per_hour_per_pass": 2,
            "backoff": "2s, 4s then cooldown 20s x pass number",
            "patient_retry_spacing": "35-43s between attempts for the last hours",
            "empty_body_meaning": "HTTP 200 with 0 bytes means the hour exists but has no ticks",
        },
        "calibration": final.get("calibration", {}),
        "append": final.get("append", {}),
        "hours_with_data": cached_hours["with_ticks"] or sorted({r["hour_utc"] for r in live}),
        "hours_empty": cached_hours["empty"],
        "attempts_total": len(unique),
        "outcome_counts": dict(sorted(by_outcome.items())),
        "host_counts": dict(sorted(by_host.items())),
        "http_status_counts": dict(sorted(statuses.items())),
        "attempts": unique,
    }
    merged["status"] = "PASS" if merged["append"] else "PARTIAL"
    FINAL.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: merged[k] for k in (
        "status", "attempts_total", "outcome_counts", "host_counts",
        "http_status_counts")}, ensure_ascii=False, indent=2))
    print("hours_with_data", len(merged["hours_with_data"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

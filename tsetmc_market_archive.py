#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resumable, immutable TSETMC daily market archive extractor.

Daily all-instrument archive -> immutable gzip raw files + JSONL manifest.
Default execution is a two-session probe. Use --bulk for full extraction.
No raw file is overwritten; interrupted writes are recovered from verified
orphan files. Re-running the same date range resumes from the manifest.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import random
import tempfile
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

BASE = "https://cdn.tsetmc.com/api"
DAILY_PATH = "ClosingPrice/GetInstrmentsHistoryInDay"
INDEX_PATH = "Index/GetIndexB2History"
INDEX_CODES = {
    "TSE": "32097828799138957",
    "IFB": "43685683301327984",
}
DAILY_MEMBER = "closingPriceDailyHistoryWithInstDetails"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.tsetmc.com/",
}
REQUIRED = {
    "insCode", "instrumentID", "lVal18AFC", "lVal30",
    "priceMin", "priceMax", "priceYesterday", "priceFirst",
    "priceChange", "pClosing", "pDrCotVal", "zTotTran",
    "qTotTran5J", "qTotCap",
}


class ExtractionError(RuntimeError):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def request_bytes(url: str, timeout: float = 15.0, retries: int = 3,
                  max_bytes: int = 25 * 1024 * 1024,
                  hard_deadline_seconds: float | None = None) -> tuple[bytes, int, str, int]:
    """Fetch with socket-idle timeout and a hard per-attempt wall-clock cap.

    urlopen(timeout=...) alone is not a total deadline: a server that drips
    bytes can keep read() alive indefinitely. read1 plus a monotonic deadline
    bounds that behavior while retaining the existing response-size cap.
    """
    last: Exception | None = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, headers=HEADERS)
        started = time.monotonic()
        deadline = started + (hard_deadline_seconds if hard_deadline_seconds is not None
                              else max(60.0, timeout * 4.0))
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                chunks: list[bytes] = []
                total = 0
                while True:
                    if time.monotonic() >= deadline:
                        raise TimeoutError(f"hard request deadline exceeded ({deadline-started:.1f}s): {url}")
                    chunk = response.read1(min(65536, max_bytes + 1 - total))
                    if time.monotonic() >= deadline:
                        raise TimeoutError(
                            f"hard request deadline exceeded ({deadline-started:.1f}s): {url}"
                        )
                    if not chunk:
                        break
                    chunks.append(chunk)
                    total += len(chunk)
                    if total > max_bytes:
                        raise ExtractionError(f"response exceeds safety cap {max_bytes}")
                raw = b"".join(chunks)
                return raw, int(response.status), response.headers.get("Content-Type", ""), attempt
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code not in {408, 425, 429, 500, 502, 503, 504}:
                raise ExtractionError(f"HTTP {exc.code}: {url}") from exc
        except (TimeoutError, urllib.error.URLError, OSError, ExtractionError) as exc:
            last = exc
            if isinstance(exc, ExtractionError) and "exceeds safety cap" in str(exc):
                raise
        if attempt < retries:
            time.sleep(min(12.0, (1.5 ** attempt) + random.random()))
    raise ExtractionError(f"request failed after {retries} attempts: {last}")


def parse_list_response(raw: bytes, member: str) -> list[dict[str, Any]]:
    try:
        payload = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExtractionError(f"response is not valid UTF-8 JSON: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get(member), list):
        raise ExtractionError(f"missing list member {member!r}")
    rows = payload[member]
    if any(not isinstance(row, dict) for row in rows):
        raise ExtractionError("response contains non-object rows")
    return rows


def candidate_market_dates(start: date, end: date) -> list[date]:
    """Enumerate all possible Iran market dates, including Thursday sessions.

    The archive endpoint returns an empty list on holidays/non-trading days.
    Enumerating Saturday-Thursday avoids missing commodity/other instruments
    that may trade on Thursdays even when TSE/IFB stock indices have no session.
    Friday is excluded as the weekly closure.
    """
    if start > end:
        raise ExtractionError("start date is after end date")
    sessions: list[date] = []
    day = start
    while day <= end:
        if day.weekday() != 4:  # Friday
            sessions.append(day)
        day += timedelta(days=1)
    if not sessions:
        raise ExtractionError(f"No candidate sessions in {start.isoformat()}..{end.isoformat()}")
    return sessions


def validate_daily_rows(rows: list[dict], day: date) -> dict[str, Any]:
    if not rows:
        return {"row_count": 0, "distinct_insCode": 0, "duplicate_insCode": 0,
                "invalid_insCode": 0, "missing_required_fields": 0}
    seen: set[str] = set()
    duplicates = invalid = missing = 0
    day_key = day.strftime("%Y%m%d")
    for row in rows:
        code = str(row.get("insCode", ""))
        if not code.isdigit():
            invalid += 1
        elif code in seen:
            duplicates += 1
        else:
            seen.add(code)
        if REQUIRED - set(row):
            missing += 1
        d_even = str(row.get("dEven", "0"))
        if d_even not in {"0", day_key}:
            raise ExtractionError(f"row date mismatch {d_even} != {day_key}")
    if invalid or duplicates or missing:
        raise ExtractionError(
            f"daily QA failed: invalid_insCode={invalid}, duplicates={duplicates}, "
            f"rows_missing_required_fields={missing}"
        )
    return {"row_count": len(rows), "distinct_insCode": len(seen),
            "duplicate_insCode": duplicates, "invalid_insCode": invalid,
            "missing_required_fields": missing}


def load_manifest(path: Path) -> dict[str, dict[str, Any]]:
    """Return only the latest terminal record per date; later FAILs must win."""
    latest = load_latest_manifest_entries(path)
    return {
        key: item for key, item in latest.items()
        if item.get("status") in {"PASS", "NO_DATA"} and item.get("raw_path")
    }


def load_latest_manifest_entries(path: Path) -> dict[str, dict[str, Any]]:
    """Load the last recorded status for every date, including FAIL entries."""
    latest: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return latest
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ExtractionError(f"manifest JSON error at line {line_no}") from exc
            key = item.get("date")
            if key:
                latest[key] = item
    return latest



def unresolved_candidate_dates(
    sessions: list[date], latest: dict[str, dict[str, Any]]
) -> list[str]:
    """Return dates that lack a verified terminal PASS/NO_DATA raw artifact."""
    unresolved: list[str] = []
    for day in sessions:
        key = day.strftime("%Y%m%d")
        entry = latest.get(key)
        if not entry or entry.get("status") not in {"PASS", "NO_DATA"}:
            unresolved.append(key)
            continue
        raw_path = entry.get("raw_path")
        if not raw_path or not verify_existing(Path(raw_path), entry):
            unresolved.append(key)
    return unresolved


def verify_existing(raw_path: Path, entry: dict[str, Any]) -> bool:
    if not raw_path.exists():
        return False
    compressed = raw_path.read_bytes()
    if sha256(compressed) != entry.get("compressed_sha256"):
        return False
    try:
        raw = gzip.decompress(compressed)
    except OSError:
        return False
    return sha256(raw) == entry.get("raw_sha256")


def write_immutable(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if path.exists():
            raise ExtractionError(f"refusing to overwrite existing raw file: {path}")
        os.rename(temp_path, path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def append_manifest(path: Path, entry: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def recover_valid_temp(target: Path, day: date) -> tuple[bytes, bytes, list[dict], dict] | None:
    """Promote one fully verified interrupted temp artifact without overwriting raw data.

    Invalid temp files are preserved for later orphan audit; they are never deleted.
    """
    candidates = sorted(target.parent.glob(target.name + ".*.tmp"))
    valid = []
    for temp_path in candidates:
        try:
            compressed = temp_path.read_bytes()
            raw = gzip.decompress(compressed)
            rows = parse_list_response(raw, DAILY_MEMBER)
            qa = validate_daily_rows(rows, day)
            valid.append((temp_path, compressed, raw, rows, qa))
        except Exception:
            # Preserve corrupt/incomplete temp artifacts for explicit audit.
            continue
    if len(valid) > 1:
        raise ExtractionError(
            f"multiple valid interrupted temp artifacts for {target}; preserve and inspect: "
            + ", ".join(str(x[0]) for x in valid)
        )
    if not valid:
        return None
    temp_path, compressed, raw, rows, qa = valid[0]
    if target.exists():
        raise ExtractionError(f"refusing temp recovery because target already exists: {target}")
    os.rename(temp_path, target)
    return compressed, raw, rows, qa


def extract_day(day: date, root: Path, manifest_path: Path,
                max_bytes: int, timeout: float) -> dict[str, Any]:
    key = day.strftime("%Y%m%d")
    url = f"{BASE}/{DAILY_PATH}/{key}"
    started = time.monotonic()
    target = root / str(day.year) / f"{key}.json.gz"

    if not target.exists():
        recovered_temp = recover_valid_temp(target, day)
        if recovered_temp is not None:
            existing_compressed, existing_raw, existing_rows, existing_qa = recovered_temp
            entry = {
                "date": key, "status": "PASS" if existing_rows else "NO_DATA",
                "url": url, "http_status": None, "content_type": "application/json; recovered-temp",
                "attempts": 0, "retrieved_at_utc": utc_now(),
                "raw_bytes": len(existing_raw), "compressed_bytes": len(existing_compressed),
                "raw_sha256": sha256(existing_raw), "compressed_sha256": sha256(existing_compressed),
                **existing_qa, "elapsed_seconds": round(time.monotonic() - started, 3),
                "raw_path": str(target), "recovered_orphan": True,
                "recovered_from_temp": True,
            }
            append_manifest(manifest_path, entry)
            return entry

    if target.exists():
        # Recover an orphaned raw file if interruption happened before manifest append.
        existing_compressed = target.read_bytes()
        try:
            existing_raw = gzip.decompress(existing_compressed)
            existing_rows = parse_list_response(existing_raw, DAILY_MEMBER)
            existing_qa = validate_daily_rows(existing_rows, day)
        except Exception as exc:
            raise ExtractionError(f"existing raw artifact is corrupt; preserve and inspect: {target}") from exc
        entry = {
            "date": key, "status": "PASS" if existing_rows else "NO_DATA",
            "url": url, "http_status": None, "content_type": "application/json; recovered",
            "attempts": 0, "retrieved_at_utc": utc_now(),
            "raw_bytes": len(existing_raw), "compressed_bytes": len(existing_compressed),
            "raw_sha256": sha256(existing_raw), "compressed_sha256": sha256(existing_compressed),
            **existing_qa, "elapsed_seconds": round(time.monotonic() - started, 3),
            "raw_path": str(target), "recovered_orphan": True,
        }
        append_manifest(manifest_path, entry)
        return entry

    raw, status, ctype, attempts = request_bytes(
        url, timeout=timeout, retries=3, max_bytes=max_bytes
    )
    rows = parse_list_response(raw, DAILY_MEMBER)
    qa = validate_daily_rows(rows, day)
    compressed = gzip.compress(raw, compresslevel=6, mtime=0)
    write_immutable(target, compressed)
    entry = {
        "date": key, "status": "PASS" if rows else "NO_DATA",
        "url": url, "http_status": status, "content_type": ctype,
        "attempts": attempts, "retrieved_at_utc": utc_now(),
        "raw_bytes": len(raw), "compressed_bytes": len(compressed),
        "raw_sha256": sha256(raw), "compressed_sha256": sha256(compressed),
        **qa, "elapsed_seconds": round(time.monotonic() - started, 3),
        "raw_path": str(target),
    }
    append_manifest(manifest_path, entry)
    return entry


def build_instrument_master(root: Path, output_path: Path) -> dict[str, Any]:
    master: dict[str, dict[str, Any]] = {}
    files = sorted(root.glob("*/*.json.gz"))
    for path in files:
        key = path.stem.replace(".json", "")
        with gzip.open(path, "rb") as handle:
            rows = parse_list_response(handle.read(), DAILY_MEMBER)
        for row in rows:
            code = str(row["insCode"])
            item = master.setdefault(code, {
                "insCode": code, "instrumentID": row.get("instrumentID"),
                "first_seen": key, "last_seen": key,
                "symbols": set(), "names": set(), "observed_days": 0,
            })
            item["first_seen"] = min(item["first_seen"], key)
            item["last_seen"] = max(item["last_seen"], key)
            if row.get("lVal18AFC"):
                item["symbols"].add(row["lVal18AFC"])
            if row.get("lVal30"):
                item["names"].add(row["lVal30"])
            item["observed_days"] += 1
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        raise ExtractionError(f"refusing to overwrite existing instrument master: {output_path}")
    temp = output_path.with_suffix(output_path.suffix + ".tmp")
    if temp.exists():
        raise ExtractionError(f"stale instrument-master temp file exists; inspect before retry: {temp}")
    with temp.open("x", encoding="utf-8") as handle:
        for code in sorted(master):
            item = master[code]
            item["symbols"] = sorted(item["symbols"])
            item["names"] = sorted(item["names"])
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    if output_path.exists():
        raise ExtractionError(f"refusing to overwrite instrument master created concurrently: {output_path}")
    os.rename(temp, output_path)
    return {"raw_day_files": len(files), "unique_instruments": len(master),
            "master_path": str(output_path), "master_sha256": sha256(output_path.read_bytes())}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2003-01-01")
    parser.add_argument("--end", default="2026-12-13")
    parser.add_argument("--root", default="data/raw/tsetmc_market_daily")
    parser.add_argument("--manifest", default="data/manifests/tsetmc_daily_manifest.jsonl")
    parser.add_argument("--master", default="data/derived/tsetmc_instrument_master_full.jsonl")
    parser.add_argument("--probe-days", type=int, default=2)
    parser.add_argument("--max-sessions", type=int, default=None,
                        help="Cap this resumable bulk chunk; repeated runs skip verified dates")
    parser.add_argument("--bulk", action="store_true")
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--max-bytes", type=int, default=25 * 1024 * 1024)
    parser.add_argument("--sleep", type=float, default=1.0)
    args = parser.parse_args()
    start = date.fromisoformat(args.start)
    end = date.fromisoformat(args.end)
    if start > end:
        raise SystemExit("--start must be <= --end")
    root, manifest = Path(args.root), Path(args.manifest)
    done = load_manifest(manifest)
    all_sessions = candidate_market_dates(start, end)
    pending = []
    for day in all_sessions:
        key = day.strftime("%Y%m%d")
        entry = done.get(key)
        if entry and verify_existing(Path(entry["raw_path"]), entry):
            continue
        pending.append(day)
    if args.bulk:
        sessions = pending
        if args.max_sessions is None:
            args.max_sessions = 100
        if not 1 <= args.max_sessions <= 100:
            raise SystemExit("--max-sessions must be between 1 and 100; use bounded sequential chunks")
        sessions = sessions[:args.max_sessions]
    else:
        sessions = pending[:max(1, args.probe_days)]

    print(json.dumps({
        "mode": "BULK" if args.bulk else "PROBE",
        "sessions": len(sessions),
        "start": sessions[0].isoformat() if sessions else None,
        "end": sessions[-1].isoformat() if sessions else None,
        "already_checkpointed": len(done),
        "persist": True,
    }, ensure_ascii=False), flush=True)

    passed = no_data = failed = 0
    for index, day in enumerate(sessions, 1):
        key = day.strftime("%Y%m%d")
        try:
            result = extract_day(day, root, manifest, args.max_bytes, args.timeout)
            if result["status"] == "PASS":
                passed += 1
            else:
                no_data += 1
            print(json.dumps({"progress": index, "total": len(sessions), **result},
                             ensure_ascii=False), flush=True)
        except Exception as exc:
            failed += 1
            failure = {
                "date": key, "status": "FAIL", "error": type(exc).__name__,
                "detail": str(exc), "at_utc": utc_now(),
            }
            append_manifest(manifest, failure)
            print(json.dumps({"progress": index, "total": len(sessions), **failure},
                             ensure_ascii=False), flush=True)
            if not args.bulk:
                break
        time.sleep(max(0.5, args.sleep))

    print(json.dumps({
        "summary": {"pass": passed, "no_data": no_data, "fail": failed,
                    "manifest": str(manifest), "root": str(root)}
    }, ensure_ascii=False), flush=True)
    if args.bulk and failed == 0:
        latest = load_latest_manifest_entries(manifest)
        unresolved = unresolved_candidate_dates(all_sessions, latest)
        if unresolved:
            print(json.dumps({
                "instrument_master": {
                    "status": "DEFERRED_INCOMPLETE",
                    "terminal_dates": len(all_sessions) - len(unresolved),
                    "candidate_dates": len(all_sessions),
                    "unresolved_dates": len(unresolved),
                    "unresolved_sample": unresolved[:20],
                    "note": "Instrument master is not built until every candidate date has a verified PASS/NO_DATA artifact."
                }
            }, ensure_ascii=False), flush=True)
        else:
            print(json.dumps({
                "instrument_master": {
                    "status": "BUILDING_COMPLETE_HISTORY",
                    **build_instrument_master(root, Path(args.master))
                }
            }, ensure_ascii=False), flush=True)
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())

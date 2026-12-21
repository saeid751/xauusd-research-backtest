#!/usr/bin/env python3
"""Repair the 40 recovery and 3 closure-probe XAUUSD months in the committed QA scope.

Run from repository root:
  python scripts/repair_xauusd_reported_gap_months.py
  python scripts/repair_xauusd_reported_gap_months.py --apply

Default mode downloads and validates candidates but changes no canonical raw file.
--apply installs only candidates that pass every gate; originals are backed up
byte-for-byte and both sides are rolled back if either replacement fails.
No candle is fabricated or forward-filled.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCOPE = ROOT / "XAUUSD_BACKTEST_READY_2026-12-21" / "QA_REPORTS" / "xauusd_incomplete_recovery_scope_2026-12-21.json"
REPORT_DIR = ROOT / "reports" / "data_quality"
RAW = ROOT / "data" / "raw" / "dukascopy"
SIDES = ("bid", "ask")
EXPECTED_SOURCE_GIT_BLOB_SHA1 = {
    "scripts/download_xauusd.py": "a8f6faa9bf4eba97e6700cd0c0de18c2e7f21699",
    "scripts/validate_existing_data.py": "d0d01ec0c5bbe85845def8894e6853932747cc0a",
    "market_sessions.py": "0f1dd9cf4f39add4a9af559a798a43ad2244fc5f",
}
EXPECTED_SCOPE_GIT_BLOB_SHA1 = "c0cb119a730afdabf3745a618206838dc6c747d8"
OHLC = ("open", "high", "low", "close")
REQUIRED = ("timestamp", "open", "high", "low", "close", "volume")


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import project module: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_downloader():
    return load_module("xauusd_downloader_for_repair", ROOT / "scripts" / "download_xauusd.py")


def load_independent_validator():
    return load_module("xauusd_independent_validator_for_repair", ROOT / "scripts" / "validate_existing_data.py")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def git_blob_sha1(path: Path) -> str:
    """Read the committed blob id; GitHub file 'sha' is a Git blob SHA-1."""
    rel = path.relative_to(ROOT).as_posix()
    changed = subprocess.run(
        ["git", "diff", "--quiet", "HEAD", "--", rel], cwd=ROOT, check=False
    ).returncode
    if changed != 0:
        raise RuntimeError(f"Tracked project file has local modifications: {rel}")
    return subprocess.check_output(
        ["git", "rev-parse", f"HEAD:{rel}"], cwd=ROOT, text=True
    ).strip()


def read_csv(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = set(REQUIRED) - set(frame.columns)
    if missing:
        raise ValueError(f"{path}: missing columns {sorted(missing)}")
    ts = pd.to_numeric(frame["timestamp"], errors="coerce")
    if ts.isna().any() or (ts % 1 != 0).any():
        raise ValueError(f"{path}: invalid epoch-millisecond timestamps")
    frame["timestamp"] = ts.astype("int64")
    for col in (*OHLC, "volume"):
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    if frame[list(REQUIRED)].isna().any().any():
        raise ValueError(f"{path}: null/non-numeric required values")
    if not np.isfinite(frame[list(OHLC) + ["volume"]].to_numpy(dtype="float64")).all():
        raise ValueError(f"{path}: non-finite numeric values")
    if (frame[list(OHLC)] <= 0).any().any() or (frame["volume"] < 0).any():
        raise ValueError(f"{path}: non-positive price or negative volume")
    bad = (
        (frame["high"] < frame[["open", "close", "low"]].max(axis=1))
        | (frame["low"] > frame[["open", "close", "high"]].min(axis=1))
        | (frame["high"] < frame["low"])
    )
    if bad.any():
        raise ValueError(f"{path}: {int(bad.sum())} invalid OHLC rows")
    if frame["timestamp"].duplicated().any():
        raise ValueError(f"{path}: duplicate timestamps")
    if not frame["timestamp"].is_monotonic_increasing:
        raise ValueError(f"{path}: timestamps not strictly increasing")
    return frame


def merge_without_rewriting_existing(old: pd.DataFrame, new: pd.DataFrame, label: str):
    """Keep every original row; append only genuinely missing timestamps.

    If the provider returns a different value for an existing timestamp, stop:
    this may be a provider revision and must not be silently selected.
    """
    old_i = old.set_index("timestamp", drop=True)
    new_i = new.set_index("timestamp", drop=True)
    common = old_i.index.intersection(new_i.index)
    compare_cols = [c for c in (*OHLC, "volume") if c in old_i.columns and c in new_i.columns]
    if len(common):
        left = old_i.loc[common, compare_cols].sort_index()
        right = new_i.loc[common, compare_cols].sort_index()
        equal = np.equal(left.to_numpy(dtype="float64"), right.to_numpy(dtype="float64"))
        if not bool(equal.all()):
            bad_rows = int((~equal.all(axis=1)).sum())
            raise ValueError(f"{label}: provider changed {bad_rows} overlapping candle(s); refusing automatic overwrite")
    additions = new_i.loc[~new_i.index.isin(old_i.index)]
    merged = pd.concat([old_i, additions], axis=0).sort_index()
    if merged.index.has_duplicates or not merged.index.is_monotonic_increasing:
        raise ValueError(f"{label}: merged timestamps are not unique and ordered")
    merged = merged.reset_index()
    return merged, int(len(additions))


def target_timestamps_ms(month_item: dict) -> set[int]:
    targets: set[int] = set()
    for run in month_item.get("runs", []):
        start = pd.Timestamp(run["start_utc"])
        end = pd.Timestamp(run["end_exclusive_utc"])
        if start.tzinfo is None or end.tzinfo is None:
            raise ValueError(f"{month_item['month']}: gap boundaries must be UTC-aware")
        if start.second or start.microsecond or end.second or end.microsecond:
            raise ValueError(f"{month_item['month']}: gap boundaries are not minute-aligned")
        idx = pd.date_range(start, end, freq="1min", inclusive="left")
        targets.update((idx.view("int64") // 1_000_000).astype("int64").tolist())
    return targets


def write_csv(frame: pd.DataFrame, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, lineterminator="\n")
    # Read-back the exact staged bytes, not just the in-memory frame.
    check = read_csv(path)
    if len(check) != len(frame):
        raise RuntimeError(f"read-back row count changed for {path}")


def download_candidate(mod, side: str, a: date, b: date, temp_raw: Path, retries: int, delay: float):
    mod.RAW = temp_raw
    target = mod.expected_file(side, a, b)
    last = ("FAILED", "not attempted")
    for attempt in range(1, retries + 1):
        status, detail = mod.attempt_download(side, a, b)
        last = (status, detail)
        if status == mod.STATUS_OK and target.is_file():
            ok, why = mod.validate_csv_file(target)
            if ok:
                return target, why
            last = ("FAILED", f"candidate failed downloader validation: {why}")
        if attempt < retries:
            time.sleep(delay * (2 ** (attempt - 1)))
    raise RuntimeError(f"{side} {a:%Y-%m}: download failed after {retries} attempts: {last}")


def atomic_install_pair(pairs: list[tuple[Path, Path]], backup_dir: Path, validator):
    """Install BID and ASK as a pair; rollback already-installed side on failure."""
    backup_dir.mkdir(parents=True, exist_ok=True)
    backups: dict[Path, Path | None] = {}
    installed: list[Path] = []
    try:
        for target, staged in pairs:
            if target.exists():
                backup = backup_dir / f"{target.name}.{sha256(target)}.bak"
                if not backup.exists():
                    shutil.copy2(target, backup)
                if sha256(backup) != sha256(target):
                    raise RuntimeError(f"backup SHA-256 verification failed: {backup}")
                backups[target] = backup
            else:
                backups[target] = None
        for target, staged in pairs:
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staged, target)
            installed.append(target)
            if not target.is_file():
                raise RuntimeError(f"installed file missing: {target}")
            ok, why = validator(target)
            if not ok:
                raise RuntimeError(f"post-install validation failed for {target}: {why}")
    except Exception:
        for target in reversed(installed):
            backup = backups.get(target)
            if backup is None:
                target.unlink(missing_ok=True)
            else:
                restore = target.with_name(target.name + ".rollback.tmp")
                shutil.copy2(backup, restore)
                os.replace(restore, target)
        raise


def rollback_from_verified_backups(pairs: list[tuple[Path, Path]], backup_dir: Path, original: dict):
    for target, _ in pairs:
        side = target.parent.name
        digest = original[side]["sha256"]
        backup = backup_dir / f"{target.name}.{digest}.bak"
        if not backup.is_file() or sha256(backup) != digest:
            raise RuntimeError(f"cannot safely roll back {target}: verified backup missing")
        restore = target.with_name(target.name + ".rollback.tmp")
        shutil.copy2(backup, restore)
        if sha256(restore) != digest:
            restore.unlink(missing_ok=True)
            raise RuntimeError(f"rollback copy checksum failed for {target}")
        os.replace(restore, target)


def process_month(mod, independent, item: dict, args, results: list[dict]):
    month = item["month"]
    y, m = map(int, month.split("-"))
    a = date(y, m, 1)
    b = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
    mod.RAW = RAW
    expected_targets = target_timestamps_ms(item)
    record = {
        "month": month,
        "expected_gap_minutes_from_audit": len(expected_targets),
        "status": "STARTED",
        "original": {},
        "candidate": {},
        "added_rows": {},
        "resolved_target_minutes": 0,
    }
    with tempfile.TemporaryDirectory(prefix=f"xauusd-repair-{month}-", dir=str(RAW)) as td:
        temp_root = Path(td) / "candidate_raw"
        stage_root = Path(td) / "staged"
        candidates, staged_pairs, final_frames = {}, [], {}
        for side in SIDES:
            target = RAW / side / f"xauusd-m1-{side}-{a.isoformat()}-{b.isoformat()}.csv"
            if not target.is_file():
                raise RuntimeError(f"{month} {side}: canonical raw file missing: {target}")
            old = read_csv(target)
            record["original"][side] = {
                "rows": len(old), "sha256": sha256(target), "bytes": target.stat().st_size
            }
            candidate_path, candidate_detail = download_candidate(
                mod, side, a, b, temp_root, args.retries, args.retry_delay
            )
            candidate = read_csv(candidate_path)
            record["candidate"][side] = {
                "rows": len(candidate), "sha256": sha256(candidate_path),
                "bytes": candidate_path.stat().st_size, "validation": candidate_detail
            }
            merged, added = merge_without_rewriting_existing(old, candidate, f"{month} {side}")
            missing_targets = expected_targets - set(merged["timestamp"].astype("int64"))
            if missing_targets:
                preview = sorted(missing_targets)[:5]
                raise RuntimeError(
                    f"{month} {side}: provider did not return {len(missing_targets)} audited gap minute(s); "
                    f"first_missing_epoch_ms={preview}"
                )
            stage = stage_root / target.name
            write_csv(merged, stage)
            ok, why = mod.validate_csv_file(stage)
            if not ok:
                raise RuntimeError(f"{month} {side}: merged file failed validation: {why}")
            record["added_rows"][side] = added
            final_frames[side] = merged
            candidates[side] = stage
            staged_pairs.append((target, stage))

        bid_idx = set(final_frames["bid"]["timestamp"].astype("int64"))
        ask_idx = set(final_frames["ask"]["timestamp"].astype("int64"))
        if bid_idx != ask_idx:
            raise RuntimeError(
                f"{month}: BID/ASK timestamp parity failed; bid_only={len(bid_idx-ask_idx)}, "
                f"ask_only={len(ask_idx-bid_idx)}"
            )
        record["resolved_target_minutes"] = len(expected_targets)
        record["final_rows"] = len(bid_idx)
        added_total = sum(record["added_rows"].values())
        audit_root = Path(td) / "audit_raw"
        for side in SIDES:
            audit_file = audit_root / side / f"xauusd-m1-{side}-{a.isoformat()}-{b.isoformat()}.csv"
            write_csv(final_frames[side], audit_file)
        independent.RAW = audit_root
        independent_report = independent.audit(a, b, SIDES)
        independent_problems = independent.certification_errors(independent_report, SIDES)
        record["independent_validation"] = {
            "certification": "BLOCKED" if independent_problems else "NO_BLOCKERS_FOUND",
            "blockers": independent_problems,
            "bid_ask_alignment": independent_report.get("bid_ask_alignment"),
            "bid_gap_analysis": independent_report.get("sides", {}).get("bid", {}).get("gap_analysis"),
            "ask_gap_analysis": independent_report.get("sides", {}).get("ask", {}).get("gap_analysis"),
        }
        if independent_problems:
            raise RuntimeError(f"{month}: merged candidate failed independent validation; canonical raw files were not changed: {independent_problems}")
        record["status"] = "ALREADY_RESOLVED" if added_total == 0 else ("VALIDATED_NOT_APPLIED" if not args.apply else "APPLIED")
        if args.apply and added_total:
            backup_dir = RAW / ".repair_backups" / month
            atomic_install_pair(staged_pairs, backup_dir, mod.validate_csv_file)
            independent.RAW = RAW
            post_report = independent.audit(a, b, SIDES)
            post_problems = independent.certification_errors(post_report, SIDES)
            record["post_install_independent_validation"] = {
                "certification": "BLOCKED" if post_problems else "NO_BLOCKERS_FOUND",
                "blockers": post_problems,
                "bid_ask_alignment": post_report.get("bid_ask_alignment"),
            }
            if post_problems:
                rollback_from_verified_backups(staged_pairs, backup_dir, record["original"])
                raise RuntimeError(f"{month}: post-install independent validation failed; original BID/ASK restored: {post_problems}")
            for side in SIDES:
                target = RAW / side / f"xauusd-m1-{side}-{a.isoformat()}-{b.isoformat()}.csv"
                ok, why = mod.validate_csv_file(target)
                if not ok:
                    raise RuntimeError(f"{month} {side}: post-install validation failed: {why}")
                record.setdefault("final", {})[side] = {
                    "rows": len(read_csv(target)), "sha256": sha256(target),
                    "bytes": target.stat().st_size, "validation": why
                }
        else:
            record["final_sha256_if_applied"] = {
                side: sha256(candidates[side]) for side in SIDES
            }
    results.append(record)
    logging.info("%s: %s; target gap minutes resolved in candidate=%d; added=%s",
                 month, record["status"], record["resolved_target_minutes"], record["added_rows"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true",
                        help="atomically install validated merged BID/ASK; original files are backed up")
    parser.add_argument("--months", nargs="*", help="optional subset, e.g. 2013-05 2014-08")
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--retry-delay", type=float, default=5.0)
    parser.add_argument("--skip-tests", action="store_true", help="skip the repository regression suite (not recommended)")
    args = parser.parse_args()
    if not SCOPE.is_file():
        raise SystemExit(f"Missing committed repair scope JSON: {SCOPE}")
    if git_blob_sha1(SCOPE) != EXPECTED_SCOPE_GIT_BLOB_SHA1:
        raise SystemExit("Repair scope Git blob SHA-1 mismatch; refusing to run against an unknown audit scope")
    for rel, expected in EXPECTED_SOURCE_GIT_BLOB_SHA1.items():
        source = ROOT / rel
        if not source.is_file() or git_blob_sha1(source) != expected:
            raise SystemExit(f"Project source Git blob SHA-1 mismatch for {rel}; fetch the exact project files from the repair branch before running")
    if not RAW.is_dir():
        raise SystemExit(f"Raw archive directory not found: {RAW}")
    if args.retries < 1 or args.retry_delay < 0:
        parser.error("retries must be >=1 and retry-delay >=0")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    scope = json.loads(SCOPE.read_text(encoding="utf-8"))
    # Probe the three closure-boundary cases too. If Dukascopy returns the
    # missing minutes they can be repaired; if not, the month remains blocked
    # and must be reconciled with the provider's exact historical calendar.
    items = scope["groups"]["recovery_required"] + scope["groups"]["closure_boundary_review"]
    if args.months:
        wanted = set(args.months)
        unknown = wanted - {x["month"] for x in items}
        if unknown:
            parser.error(f"months not in approved recovery list: {sorted(unknown)}")
        items = [x for x in items if x["month"] in wanted]

    if not args.skip_tests:
        logging.info("Running repository regression suite before any network download")
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT, check=True)
    mod = load_downloader()
    independent = load_independent_validator()
    results: list[dict] = []
    failures = []
    for item in items:
        try:
            process_month(mod, independent, item, args, results)
        except Exception as exc:
            failures.append({"month": item["month"], "error": repr(exc)})
            results.append({"month": item["month"], "status": "BLOCKED", "error": repr(exc)})
            logging.exception("Month %s was not changed", item["month"])

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_DIR / "xauusd_reported_gap_repair_run.json"
    payload = {
        "scope_file": str(SCOPE.relative_to(ROOT)),
        "mode": "APPLY_WITH_VERIFIED_BACKUPS" if args.apply else "DOWNLOAD_AND_VALIDATE_ONLY",
        "months_requested": len(items),
        "months_passed": sum(x["status"] in ("ALREADY_RESOLVED", "VALIDATED_NOT_APPLIED", "APPLIED") for x in results),
        "months_blocked": len(failures),
        "raw_files_modified": bool(args.apply and any(x["status"] == "APPLIED" for x in results)),
        "results": results,
        "failures": failures,
        "important": [
            "No synthetic or forward-filled candle was created.",
            "Existing candle values are never silently overwritten; any overlap conflict blocks that month.",
            "A month is not certified merely because this repair script passed; run the independent archive validator and rebuild all derived timeframes.",
            "The 2 quarantined version conflicts, 95 pre-launch months, PASS_WITH_FLAGS month and 2026-12 partial are deliberately outside this repair batch. Three closure-boundary months are probed, but are only repaired if the provider actually returns every flagged minute."
        ]
    }
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("mode", "months_requested", "months_passed", "months_blocked", "raw_files_modified")}, ensure_ascii=False, indent=2))
    print(f"REPORT={out}")
    return 0 if not failures else 2


if __name__ == "__main__":
    raise SystemExit(main())

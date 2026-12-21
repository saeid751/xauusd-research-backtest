#!/usr/bin/env python3
# xauusd_repair_not_verified_95.py
# Scope: 2003-05 through 2011-03 only.
# No source file is replaced unless BOTH --download and --apply are supplied.

import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

START = date(2003, 5, 1)
END = date(2011, 4, 1)       # exclusive
NAME = re.compile(
    r"^XAUUSD_(\d{4}-\d{2})_M1_(BID|ASK)\.csv$", re.I
)
SKIP = {".git", "node_modules", ".venv", ".cache", "__pycache__"}


def months():
    y, m = START.year, START.month
    while (y, m) < (END.year, END.month):
        yield f"{y:04d}-{m:02d}"
        if m == 12:
            y, m = y + 1, 1
        else:
            m += 1


def scan(root):
    found = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        for filename in files:
            match = NAME.match(filename)
            if match and match.group(1) in TARGET:
                key = (match.group(1), match.group(2).lower())
                found.setdefault(key, []).append(Path(base) / filename)
    return found


def parse_csv(path, month):
    """Return parsed rows and validation errors; retain parseable rows for comparison."""
    rows, errors = {}, []
    if not path or not path.is_file():
        return rows, ["FILE_MISSING"]

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                return rows, ["EMPTY_OR_NO_HEADER"]

            columns = {c.strip().lower(): c for c in reader.fieldnames}
            required = {"timestamp", "open", "high", "low", "close"}
            if not required.issubset(columns):
                return rows, ["MISSING_COLUMNS:" + ",".join(sorted(required - set(columns)))]

            first = date.fromisoformat(month + "-01")
            last = date(first.year + (first.month == 12),
                        1 if first.month == 12 else first.month + 1, 1)
            if month == "2003-05":
                first = date(2003, 5, 5)

            lo = int(datetime(first.year, first.month, first.day,
                              tzinfo=timezone.utc).timestamp() * 1000)
            hi = int(datetime(last.year, last.month, last.day,
                              tzinfo=timezone.utc).timestamp() * 1000)

            previous = None
            for line, row in enumerate(reader, 2):
                try:
                    ts = int(float(row[columns["timestamp"]]))
                    vals = tuple(float(row[columns[k]]) for k in
                                 ("open", "high", "low", "close"))
                    if not all(math.isfinite(x) and x > 0 for x in vals):
                        raise ValueError("invalid OHLC")
                    o, h, l, c = vals
                    if h < max(o, l, c) or l > min(o, h, c):
                        raise ValueError("invalid OHLC geometry")
                    if "volume" in columns:
                        v = float(row[columns["volume"]])
                        if not math.isfinite(v) or v < 0:
                            raise ValueError("invalid volume")
                    if not lo <= ts < hi:
                        raise ValueError("timestamp outside month")
                    if ts % 60000:
                        raise ValueError("timestamp not minute-aligned")
                    if ts in rows:
                        raise ValueError("duplicate timestamp")
                    if previous is not None and ts <= previous:
                        raise ValueError("timestamps not strictly increasing")
                    rows[ts] = vals
                    previous = ts
                except Exception as e:
                    errors.append(f"ROW_{line}:{e}")
    except Exception as e:
        errors.append(f"READ_ERROR:{type(e).__name__}:{e}")

    if not rows:
        errors.append("NO_VALID_ROWS")
    return rows, errors


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def same_values(local, remote):
    common = local.keys() & remote.keys()
    for ts in common:
        if any(not math.isclose(a, b, rel_tol=0, abs_tol=1e-8)
               for a, b in zip(local[ts], remote[ts])):
            return False, len(common), ts
    return True, len(common), None


def download_month(month, side, outdir):
    first = date.fromisoformat(month + "-01")
    if month == "2003-05":
        first = date(2003, 5, 5)
    last = date(first.year + (first.month == 12),
                1 if first.month == 12 else first.month + 1, 1)

    cmd = [
        "npx", "--yes", "dukascopy-node@1.52.0",
        "-i", "xauusd", "-from", first.isoformat(), "-to", last.isoformat(),
        "-t", "m1", "-p", side, "-f", "csv",
        "-v", "-fl", "-utc", "0", "-dir", str(outdir),
        "--cache", "--cache-path", str(outdir / ".cache"),
        "--retries", "3", "--rate-limit-retries", "3",
        "--batch-size", "5", "--batch-pause", "1500"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    outputs = list(outdir.glob("*.csv"))
    if result.returncode != 0:
        raise RuntimeError(
            f"{month} {side}: Dukascopy CLI exit={result.returncode}; "
            f"{(result.stderr or result.stdout)[-1200:]}"
        )
    if len(outputs) != 1:
        raise RuntimeError(
            f"{month} {side}: expected exactly one CSV, found {len(outputs)}"
        )
    return outputs[0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".",
                        help="Folder containing the existing XAUUSD monthly CSV archive")
    parser.add_argument("--download", action="store_true",
                        help="Download all 95 months from Dukascopy for comparison")
    parser.add_argument("--apply", action="store_true",
                        help="Replace only after validation; requires --download")
    args = parser.parse_args()

    if args.apply and not args.download:
        parser.error("--apply requires --download")

    root = Path(args.root).resolve()
    if not root.is_dir():
        raise SystemExit(f"Root folder not found: {root}")

    global TARGET
    TARGET = set(months())
    found = scan(root)

    # Refuse ambiguous archives rather than choosing an arbitrary copy.
    ambiguous = {str(k): [str(p) for p in v]
                 for k, v in found.items() if len(v) > 1}
    if ambiguous:
        raise SystemExit("Duplicate archive paths found; no changes made:\n" +
                         json.dumps(ambiguous, indent=2))

    # Prefer the directory containing the largest number of discovered archive files.
    dirs = Counter(p.parent for paths in found.values() for p in paths)
    archive_dir = dirs.most_common(1)[0][0] if dirs else root

    report = {
        "scope": "2003-05..2011-03",
        "months_expected": 95,
        "archive_directory": str(archive_dir),
        "download_requested": args.download,
        "apply_requested": args.apply,
        "results": [],
        "status_counts": {},
        "total_rows_bid": 0,
        "total_rows_ask": 0,
        "final_sha256": {}
    }

    for month in months():
        entry = {"month": month, "sides": {}, "status": None}
        local_data = {}
        bp = os.path.join(archive_dir, f"XAUUSD_{month}_M1_BID.csv")
        ap = os.path.join(archive_dir, f"XAUUSD_{month}_M1_ASK.csv")
        local_paths = {}

        for side in ("bid", "ask"):
            paths = found.get((month, side), [])
            path = paths[0] if paths else archive_dir / f"XAUUSD_{month}_M1_{side.upper()}.csv"
            local_paths[side] = path
            rows, errors = parse_csv(path, month)
            local_data[side] = rows
            entry["sides"][side] = {
                "path": str(path),
                "exists": path.is_file(),
                "valid": not errors,
                "rows": len(rows),
                "errors": errors,
                "sha256": sha256(path) if path.is_file() else None
            }

        bid, ask = local_data["bid"], local_data["ask"]
        entry["local_bid_ask_timestamp_parity"] = (
            len(bid.keys() - ask.keys()) == 0 and
            len(ask.keys() - bid.keys()) == 0
        )
        entry["local_bid_only_timestamps"] = len(bid.keys() - ask.keys())
        entry["local_ask_only_timestamps"] = len(ask.keys() - bid.keys())

        if not args.download:
            entry["status"] = (
                "NOT_VERIFIED_STRUCTURAL_PASS" if
                all(entry["sides"][s]["valid"] for s in ("bid", "ask"))
                and entry["local_bid_ask_timestamp_parity"]
                else "NEEDS_REPAIR_OR_REVIEW"
            )
            bid_rows = local_data["bid"]
            ask_rows = local_data["ask"]
            report["final_sha256"][f"XAUUSD_{month}_M1_BID.csv"]=sha256(bp) if os.path.exists(bp) else None
            report["final_sha256"][f"XAUUSD_{month}_M1_ASK.csv"]=sha256(ap) if os.path.exists(ap) else None
            report["total_rows_bid"]+=len(bid_rows)
            report["total_rows_ask"]+=len(ask_rows)
            report["results"].append(entry)
            continue

        with tempfile.TemporaryDirectory(prefix=f"xauusd_{month}_") as temp:
            tempdir = Path(temp)
            remote_paths, remote_data = {}, {}

            try:
                for side in ("bid", "ask"):
                    remote = download_month(month, side, tempdir / side)
                    remote_paths[side] = remote
                    remote_data[side], remote_errors = parse_csv(remote, month)
                    if remote_errors:
                        raise RuntimeError(
                            f"Downloaded {side} failed validation: {remote_errors[:8]}"
                        )

                rb, ra = remote_data["bid"], remote_data["ask"]
                if rb.keys() != ra.keys():
                    raise RuntimeError(
                        f"Downloaded BID/ASK timestamp mismatch: "
                        f"bid_only={len(rb.keys()-ra.keys())}, "
                        f"ask_only={len(ra.keys()-rb.keys())}"
                    )

                comparisons = {}
                safe_to_replace = True
                for side in ("bid", "ask"):
                    local = local_data[side]
                    remote = remote_data[side]
                    values_ok, common, mismatch_ts = same_values(local, remote)
                    is_superset = local.keys().issubset(remote.keys())
                    comparisons[side] = {
                        "local_parseable_rows": len(local),
                        "remote_rows": len(remote),
                        "common_timestamps": common,
                        "remote_contains_all_local_timestamps": is_superset,
                        "common_values_match": values_ok,
                        "first_mismatch_timestamp_ms": mismatch_ts
                    }
                    if not is_superset or not values_ok:
                        safe_to_replace = False

                entry["provider_comparison"] = comparisons

                if not safe_to_replace:
                    entry["status"] = "SOURCE_CONFLICT_OR_REMOTE_NOT_SUPERSET"
                else:
                    changed = any(
                        not entry["sides"][s]["valid"] or
                        local_data[s].keys() != remote_data[s].keys()
                        for s in ("bid", "ask")
                    )
                    if not changed:
                        entry["status"] = "ALREADY_MATCHES_PROVIDER"
                    elif not args.apply:
                        entry["status"] = "REPAIR_READY_NOT_APPLIED"
                    else:
                        backup_dir = archive_dir / "_backup_not_verified_95" / month
                        backup_dir.mkdir(parents=True, exist_ok=True)
                        staged = {}
                        for side in ("bid", "ask"):
                            target = local_paths[side]
                            target.parent.mkdir(parents=True, exist_ok=True)
                            if target.exists():
                                backup = backup_dir / target.name
                                if not backup.exists():
                                    shutil.copy2(target, backup)
                                if sha256(target) != sha256(backup):
                                    raise RuntimeError(f"Backup verification failed: {target}")
                            staged[side] = target.with_name(target.name + ".repair_tmp")
                            shutil.copy2(remote_paths[side], staged[side])

                        replaced = []
                        try:
                            for side in ("bid", "ask"):
                                os.replace(staged[side], local_paths[side])
                                replaced.append(side)
                            # Read-back verification after replacement.
                            for side in ("bid", "ask"):
                                check, errors = parse_csv(local_paths[side], month)
                                if errors or check.keys() != remote_data[side].keys():
                                    raise RuntimeError(
                                        f"Read-back verification failed for {side}: {errors}"
                                    )
                        except Exception:
                            # Restore both original files from verified backups.
                            for side in replaced:
                                backup = backup_dir / local_paths[side].name
                                if backup.exists():
                                    shutil.copy2(backup, local_paths[side])
                            raise

                        entry["status"] = "REPAIRED_AND_READBACK_VERIFIED"

            except Exception as e:
                entry["status"] = "DOWNLOAD_OR_VALIDATION_FAILED"
                entry["error"] = f"{type(e).__name__}: {e}"

        report["results"].append(entry)
        print(month, entry["status"])

    counts = Counter(x["status"] for x in report["results"])
    report["status_counts"] = dict(counts)
    report["completed_months"] = len(report["results"])

    out = root / "xauusd_not_verified_95_repair_report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nREPORT:", out)
    print(json.dumps(report["status_counts"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
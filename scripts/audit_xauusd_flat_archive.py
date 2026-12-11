#!/usr/bin/env python3
"""Strict audit for the single flat folder containing ten_year/recovery_21m bundles.

This audit never downloads, copies, overwrites, deletes, or modifies archive files.
It verifies the exact 120-month and 21-month source sets and compares every
shared month at timestamp + OHLCV level before a combined backtest is allowed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

from scripts.backtest_xauusd_range import parse_csv_bytes
from scripts.package_xauusd_month import verify_bundle

TEN_MONTHS = pd.date_range("2016-12-01", "2026-11-01", freq="MS").strftime("%Y-%m").tolist()
RECOVERY_MONTHS = pd.date_range("2025-03-01", "2026-11-01", freq="MS").strftime("%Y-%m").tolist()
NAME_RE = re.compile(r"^xauusd-(\d{4}-\d{2})(?:-(ten_year|recovery_21m))?\.tar\.gz$")
OHLCV = ["open", "high", "low", "close", "volume"]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def classify_flat_directory(directory: Path) -> tuple[dict[str, Path], dict[str, Path], list[str]]:
    ten: dict[str, Path] = {}
    recovery: dict[str, Path] = {}
    unexpected: list[str] = []
    for path in sorted(directory.glob("*.tar.gz")):
        match = NAME_RE.fullmatch(path.name)
        if not match:
            unexpected.append(path.name)
            continue
        month, kind = match.groups()
        if kind == "recovery_21m":
            target = recovery
        else:
            # Unsuffixed bundles are the ten_year source for non-overlap months.
            target = ten
        if month in target:
            raise ValueError(f"duplicate {kind or 'ten_year'} bundle for {month}: {target[month].name}, {path.name}")
        target[month] = path
    return ten, recovery, unexpected


def load_verified_bundle(path: Path, month: str) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    manifest, members = verify_bundle(path, month, 10_000)
    if manifest.get("status") != "QC_PASSED" or manifest.get("research_eligible") is not True:
        raise ValueError(f"{path.name}: bundle is not QC_PASSED/research_eligible")
    bid_name = manifest["files"]["bid"]["file"]
    ask_name = manifest["files"]["ask"]["file"]
    bid_key, ask_key = f"bid/{bid_name}", f"ask/{ask_name}"
    if bid_key not in members or ask_key not in members:
        raise ValueError(f"{path.name}: manifest-referenced Bid/Ask member missing")
    bid = parse_csv_bytes(members[bid_key], f"bid:{path.name}")
    ask = parse_csv_bytes(members[ask_key], f"ask:{path.name}")
    if not bid.index.equals(ask.index):
        raise ValueError(f"{path.name}: Bid/Ask timestamp mismatch")
    return bid[OHLCV], ask[OHLCV], {
        "file": path.name, "sha256": sha256_file(path),
        "bid_rows": len(bid), "ask_rows": len(ask),
        "status": manifest["status"], "research_eligible": manifest["research_eligible"],
    }


def compare_frames(a: pd.DataFrame, b: pd.DataFrame, month: str, side: str) -> dict:
    if not a.index.equals(b.index):
        raise ValueError(f"{side} overlap timestamp mismatch in {month}: ten_year={len(a)}, recovery_21m={len(b)}")
    if not a.equals(b):
        changed = (a.astype("float64") != b.astype("float64")).any(axis=1)
        first = changed[changed].index[0].isoformat() if changed.any() else "unknown"
        raise ValueError(f"{side} overlap OHLCV mismatch in {month}; first differing timestamp={first}")
    return {"month": month, "rows": len(a), "identical": True}


def audit(directory: Path) -> dict:
    ten, recovery, unexpected = classify_flat_directory(directory)
    missing_ten = sorted(set(TEN_MONTHS) - set(ten))
    extra_ten = sorted(set(ten) - set(TEN_MONTHS))
    missing_recovery = sorted(set(RECOVERY_MONTHS) - set(recovery))
    extra_recovery = sorted(set(recovery) - set(RECOVERY_MONTHS))

    # Verify all supplied bundles, including files outside expected windows,
    # before any result is labelled QC-passed.
    verified_ten, verified_recovery = {}, {}
    errors = []
    for label, source, target in (("ten_year", ten, verified_ten), ("recovery_21m", recovery, verified_recovery)):
        for month, path in sorted(source.items()):
            try:
                target[month] = load_verified_bundle(path, month)
            except Exception as exc:
                errors.append({"source": label, "month": month, "file": path.name, "error": str(exc)})

    shared = sorted(set(ten) & set(recovery))
    overlap_bid, overlap_ask = [], []
    for month in shared:
        if month not in verified_ten or month not in verified_recovery:
            continue
        ten_bid, ten_ask, _ = verified_ten[month]
        rec_bid, rec_ask, _ = verified_recovery[month]
        try:
            overlap_bid.append(compare_frames(ten_bid, rec_bid, month, "Bid"))
            overlap_ask.append(compare_frames(ten_ask, rec_ask, month, "Ask"))
        except Exception as exc:
            errors.append({"source": "overlap", "month": month, "error": str(exc)})

    ten_qc_failed = sorted(set(ten) - set(verified_ten))
    recovery_qc_failed = sorted(set(recovery) - set(verified_recovery))
    strict_pass = not any((missing_ten, extra_ten, missing_recovery, extra_recovery,
                           unexpected, ten_qc_failed, recovery_qc_failed, errors)) \
                  and len(shared) == 21 and len(overlap_bid) == 21 and len(overlap_ask) == 21
    return {
        "status": "PASS" if strict_pass else "BLOCKED_INCOMPLETE_OR_INVALID",
        "directory": str(directory),
        "expected": {"ten_year_months": 120, "recovery_21m_months": 21, "shared_months": 21},
        "found": {"ten_year_bundles": len(ten), "recovery_21m_bundles": len(recovery),
                  "shared_months": len(shared), "ten_year_qc_pass": len(verified_ten),
                  "recovery_21m_qc_pass": len(verified_recovery)},
        "missing": {"ten_year": missing_ten, "recovery_21m": missing_recovery},
        "unexpected": {"ten_year": extra_ten, "recovery_21m": extra_recovery, "filenames": unexpected},
        "qc_failed": {"ten_year": ten_qc_failed, "recovery_21m": recovery_qc_failed},
        "overlap": {"bid": overlap_bid, "ask": overlap_ask},
        "errors": errors,
        "backtest_allowed": strict_pass,
        "note": "This audit does not run a strategy backtest and never repairs or downloads data.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, required=True,
                        help="the one flat directory containing all monthly .tar.gz files")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    report = audit(args.archive_dir)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if report["backtest_allowed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only evidence for XAUUSD zero-volume non-flat M1 candles."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

OHLC = ["open", "high", "low", "close"]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_frame(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    required = {"timestamp", *OHLC, "volume"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"{path.name}: missing columns {missing}")
    ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"),
                        unit="ms", utc=True, errors="coerce")
    if ts.isna().any():
        raise ValueError(f"{path.name}: invalid timestamp rows={int(ts.isna().sum())}")
    frame = frame.copy()
    frame["_ts"] = ts
    return frame


def _row_record(row: pd.Series, position: int) -> dict:
    values = {c: float(pd.to_numeric(pd.Series([row[c]]), errors="coerce").iloc[0])
              for c in OHLC}
    return {
        "row_number_1based": int(position) + 2,
        "timestamp_utc": pd.Timestamp(row["_ts"]).isoformat(),
        **values,
        "volume": float(pd.to_numeric(pd.Series([row["volume"]]), errors="coerce").iloc[0]),
    }


def inspect(path: Path, month: str | None = None) -> dict:
    """Inspect one CSV and include raw-file identity and +/-5-minute context."""
    path = Path(path)
    frame = _load_frame(path)
    prices = frame[OHLC].apply(pd.to_numeric, errors="coerce")
    volume = pd.to_numeric(frame["volume"], errors="coerce")
    zero_volume = volume.eq(0)
    flat = (
        prices["open"].eq(prices["high"])
        & prices["open"].eq(prices["low"])
        & prices["open"].eq(prices["close"])
    )
    nonflat_mask = zero_volume & ~flat

    records = []
    for pos in frame.index[nonflat_mask]:
        row = frame.loc[pos]
        ts = pd.Timestamp(row["_ts"])
        context_mask = frame["_ts"].between(ts - pd.Timedelta(minutes=5),
                                            ts + pd.Timedelta(minutes=5))
        context = [
            _row_record(frame.loc[idx], int(idx))
            for idx in frame.index[context_mask] if idx != pos
        ]
        records.append({
            **_row_record(row, int(pos)),
            "ohlc_all_equal": False,
            "flat_zero_volume": False,
            "zero_volume_nonflat": True,
            "context_minus_plus_5_minutes": context,
        })

    result = {
        "schema_version": 3,
        "file": path.name,
        "path": str(path),
        "bytes": path.stat().st_size,
        "sha256": _sha256(path),
        "rows_total": int(len(frame)),
        "first_timestamp_utc": frame["_ts"].min().isoformat() if len(frame) else None,
        "last_timestamp_utc": frame["_ts"].max().isoformat() if len(frame) else None,
        "zero_volume_rows": int(zero_volume.sum()),
        "zero_volume_flat_rows": int((zero_volume & flat).sum()),
        "zero_volume_nonflat_rows": int(nonflat_mask.sum()),
        "zero_volume_nonflat_records": records,
        "diagnostic_status": "BLOCKED" if bool(nonflat_mask.any()) else "NO_ANOMALY_FOUND",
        "certification": "NOT_CERTIFIED_DIAGNOSTIC_ONLY",
    }
    if month is not None:
        result["month"] = month
    return result


# Backward/alias-friendly names for existing callers.
diagnose = inspect
analyze = inspect
detect = inspect
detect_zero_volume_nonflat = inspect
diagnose_zero_volume_nonflat = inspect
run = inspect


def _scan_side(raw_root: Path, side: str, month: str) -> dict:
    matches = sorted((raw_root / side.lower()).glob(
        f"xauusd-m1-{side.lower()}-{month}-*.csv"))
    if not matches:
        matches = sorted(raw_root.glob(f"XAUUSD_{month}_M1_{side}.csv"))
    if len(matches) != 1:
        return {"side": side, "error": f"expected exactly one CSV; found {len(matches)}",
                "matches": [p.name for p in matches]}
    report = inspect(matches[0], month)
    report["side"] = side
    return report


def _timestamp_parity(bid: dict, ask: dict) -> dict:
    bid_path, ask_path = Path(bid["path"]), Path(ask["path"])
    bid_frame, ask_frame = _load_frame(bid_path), _load_frame(ask_path)
    bid_index, ask_index = pd.DatetimeIndex(bid_frame["_ts"]), pd.DatetimeIndex(ask_frame["_ts"])
    bid_only, ask_only = bid_index.difference(ask_index), ask_index.difference(bid_index)
    matched = bid_frame.merge(ask_frame, on="_ts", how="inner", suffixes=("_bid", "_ask"))
    ohlc = {}
    for field in OHLC:
        bid_values = pd.to_numeric(matched[f"{field}_bid"], errors="coerce")
        ask_values = pd.to_numeric(matched[f"{field}_ask"], errors="coerce")
        spread = ask_values - bid_values
        ohlc[field] = {
            "matched_rows": int(spread.notna().sum()),
            "ask_below_bid_count": int((spread < 0).sum()),
            "ask_equals_bid_count": int((spread == 0).sum()),
            "ask_above_bid_count": int((spread > 0).sum()),
            "spread_min": float(spread.min()) if spread.notna().any() else None,
            "spread_median": float(spread.median()) if spread.notna().any() else None,
            "spread_max": float(spread.max()) if spread.notna().any() else None,
        }
    return {
        "evaluated": True,
        "aligned": len(bid_only) == 0 and len(ask_only) == 0,
        "bid_rows": int(len(bid_index)),
        "ask_rows": int(len(ask_index)),
        "matched_timestamp_rows": int(len(matched)),
        "bid_only_count": int(len(bid_only)),
        "ask_only_count": int(len(ask_only)),
        "bid_only_examples": [x.isoformat() for x in bid_only[:50]],
        "ask_only_examples": [x.isoformat() for x in ask_only[:50]],
        "ohlc_bid_ask_comparison": ohlc,
    }


def assess_root_cause(sides: list[dict], parity: dict, errors: list[dict] | None = None) -> dict:
    """Keep cause unresolved unless independent source/provenance evidence exists."""
    errors = errors or []
    anomaly_sets = []
    for side in sides:
        anomaly_sets.append({
            row["timestamp_utc"]
            for row in side.get("zero_volume_nonflat_records", [])
        })
    shared_anomaly_times = sorted(set.intersection(*anomaly_sets)) if len(anomaly_sets) == 2 else []
    any_anomaly = any(side.get("zero_volume_nonflat_rows", 0) > 0 for side in sides)
    if shared_anomaly_times:
        verdict = "UNKNOWN_WITH_PATTERN"
        pattern = "zero-volume non-flat anomalies occur at shared BID/ASK timestamps"
    elif any_anomaly or not parity.get("aligned", False) or errors:
        verdict = "UNKNOWN"
        pattern = "anomalies, timestamp mismatch, or read errors exist but do not establish origin"
    else:
        verdict = "UNKNOWN"
        pattern = "no anomaly pattern establishes a root cause"
    return {
        "status": "BLOCKED",
        "verdict": verdict,
        "observed_pattern": pattern,
        "shared_zero_volume_nonflat_timestamps": len(shared_anomaly_times),
        "shared_timestamp_examples": shared_anomaly_times[:50],
        "reason": (
            "Root cause cannot be established from BID/ASK candle files alone; "
            "independent provider/source provenance or upstream tick evidence is required."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", default=None, help="YYYY-MM (for BID/ASK scan)")
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/dukascopy"))
    parser.add_argument("--source-dir", type=Path, default=None,
                        help="flat archive directory (e.g. data/output/xauusd_all)")
    parser.add_argument("--input", type=Path, default=None, help="single CSV file to inspect")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    if args.input is not None:
        result = inspect(args.input, args.month)
        result["bid_ask_timestamp_parity"] = {
            "evaluated": False, "reason": "single-file mode; opposite side not supplied"}
        result["root_cause_assessment"] = assess_root_cause(
            [result], result["bid_ask_timestamp_parity"],
            [{"error": "opposite BID/ASK file not supplied"}])
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                                   encoding="utf-8")
        print(json.dumps({"file": result["file"], "bytes": result["bytes"],
                          "sha256": result["sha256"],
                          "zero_volume_nonflat_rows": result["zero_volume_nonflat_rows"],
                          "certification": result["certification"]}, indent=2))
        return 0 if result["diagnostic_status"] == "NO_ANOMALY_FOUND" else 2

    if args.month is None:
        parser.error("--month is required unless --input is used")
    sides, errors = [], []
    for side in ("BID", "ASK"):
        try:
            if args.source_dir is not None:
                matches = sorted(args.source_dir.glob(f"XAUUSD_{args.month}_M1_{side}.csv"))
                if len(matches) != 1:
                    raise FileNotFoundError(f"expected one CSV; found {len(matches)}")
                rep = inspect(matches[0], args.month)
                rep["side"] = side
            else:
                rep = _scan_side(args.raw_root, side, args.month)
            if "error" in rep:
                errors.append(rep)
            else:
                sides.append(rep)
        except Exception as exc:  # noqa: BLE001 - continue collecting both sides
            errors.append({"side": side, "error": repr(exc)})

    parity = _timestamp_parity(sides[0], sides[1]) if len(sides) == 2 else {
        "evaluated": False, "reason": "both BID and ASK files were not readable"}
    blocked = bool(errors) or not sides or any(
        item.get("zero_volume_nonflat_rows", 0) > 0 for item in sides
    ) or not parity.get("aligned", False)
    root_cause = assess_root_cause(sides, parity, errors)
    result = {
        "schema_version": 3,
        "instrument": "XAUUSD",
        "month": args.month,
        "purpose": "read-only diagnostic; does not modify or certify raw data",
        "sides": sides,
        "bid_ask_timestamp_parity": parity,
        "root_cause_assessment": root_cause,
        "errors": errors,
        "final_status": "BLOCKED" if blocked else "NO_ANOMALY_FOUND_DIAGNOSTIC_ONLY",
        "certification": "NOT_CERTIFIED_DIAGNOSTIC_ONLY",
    }
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                               encoding="utf-8")
    print(json.dumps({
        "month": args.month,
        "sides": [{"side": r.get("side"), "bytes": r.get("bytes"),
                   "sha256": r.get("sha256"),
                   "zero_volume_nonflat_rows": r.get("zero_volume_nonflat_rows")}
                  for r in sides],
        "bid_ask_timestamp_parity": parity,
        "root_cause_assessment": root_cause,
        "errors": errors,
        "final_status": result["final_status"],
    }, indent=2))
    return 2 if blocked else 0


if __name__ == "__main__":
    raise SystemExit(main())

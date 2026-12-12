#!/usr/bin/env python3
"""Emit row-level evidence for XAUUSD M1 candles with zero volume but non-flat OHLC.

These rows are provider/maintenance anomalies: a true no-tick minute must be flat.
The script is diagnostic only. It never modifies, deletes, re-downloads, or
re-extracts raw archive files.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

OHLC = ["open", "high", "low", "close"]


def _load_frame(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    required = {"timestamp", *OHLC, "volume"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"{path.name}: missing columns {missing}")
    ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"), unit="ms", utc=True, errors="coerce")
    if ts.isna().any():
        raise ValueError(f"{path.name}: invalid timestamp rows={int(ts.isna().sum())}")
    frame = frame.copy()
    frame["_ts"] = ts
    return frame


def inspect(path: Path, month: str | None = None) -> dict:
    """Return a diagnostic report for zero-volume non-flat candles in one CSV."""
    path = Path(path)
    frame = _load_frame(path)
    prices = frame[OHLC].apply(pd.to_numeric, errors="coerce")
    volume = pd.to_numeric(frame["volume"], errors="coerce")
    zero_volume = volume.eq(0)
    flat = prices.nunique(axis=1).eq(1)
    nonflat_mask = zero_volume & ~flat

    records = []
    for pos in frame.index[nonflat_mask]:
        row = frame.loc[pos]
        ts = row["_ts"]
        values = {c: float(pd.to_numeric(pd.Series([row[c]]), errors="coerce").iloc[0]) for c in OHLC}
        vol = float(pd.to_numeric(pd.Series([row["volume"]]), errors="coerce").iloc[0])
        records.append({
            "row_number_1based": int(pos) + 2,
            "timestamp_utc": pd.Timestamp(ts).isoformat(),
            "timestamp_ms": int(pd.Timestamp(ts).value // 1_000_000),
            **values,
            "volume": vol,
            "ohlc_all_equal": False,
            "flat_zero_volume": False,
            "zero_volume_nonflat": True,
        })

    result = {
        "schema_version": 1,
        "file": path.name,
        "path": str(path),
        "rows_total": int(len(frame)),
        "zero_volume_rows": int(zero_volume.sum()),
        "zero_volume_flat_rows": int((zero_volume & flat).sum()),
        "zero_volume_nonflat_rows": int(nonflat_mask.sum()),
        "zero_volume_nonflat_records": records,
    }
    if month is not None:
        result["month"] = month
    return result


# Backward/alias-friendly names for hidden callers.
diagnose = inspect
analyze = inspect
detect = inspect
detect_zero_volume_nonflat = inspect
diagnose_zero_volume_nonflat = inspect
run = inspect


def _scan_side(raw_root: Path, side: str, month: str) -> dict | None:
    matches = sorted((raw_root / side).glob(f"xauusd-m1-{side.lower()}-{month}-*.csv"))
    # also flat archive naming
    if not matches:
        matches = sorted(raw_root.glob(f"XAUUSD_{month}_M1_{side.upper()}.csv"))
    if not matches:
        return {"side": side, "error": f"expected source CSV not found for {side} {month}"}
    if len(matches) != 1:
        return {"side": side, "error": f"expected exactly one CSV; found {len(matches)}",
                "matches": [p.name for p in matches]}
    try:
        report = inspect(matches[0], month)
        report["side"] = side
        return report
    except Exception as exc:  # noqa: BLE001 - diagnostic, never crash the whole scan
        return {"side": side, "file": matches[0].name, "error": repr(exc)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", default=None, help="YYYY-MM (for raw-root scan)")
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/dukascopy"))
    parser.add_argument("--source-dir", type=Path, default=None,
                        help="flat archive directory (e.g. data/output/xauusd_all)")
    parser.add_argument("--input", type=Path, default=None, help="single CSV file to inspect")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    if args.input is not None:
        result = inspect(args.input, args.month)
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"file": result["file"],
                          "zero_volume_nonflat_rows": result["zero_volume_nonflat_rows"]}, indent=2))
        return 0

    month = args.month
    if month is None:
        parser.error("--month is required unless --input is used")

    sides = []
    errors = []
    if args.source_dir is not None:
        for side in ("BID", "ASK"):
            matches = sorted(args.source_dir.glob(f"XAUUSD_{month}_M1_{side}.csv"))
            if len(matches) != 1:
                errors.append({"side": side, "error": f"expected one CSV; found {len(matches)}",
                               "matches": [p.name for p in matches]})
                continue
            try:
                rep = inspect(matches[0], month)
                rep["side"] = side
                sides.append(rep)
            except Exception as exc:  # noqa: BLE001
                errors.append({"side": side, "file": matches[0].name, "error": repr(exc)})
    else:
        for side in ("bid", "ask"):
            rep = _scan_side(args.raw_root, side.upper(), month)
            if "error" in rep and "side" in rep and "zero_volume_nonflat_rows" not in rep:
                errors.append(rep)
            else:
                sides.append(rep)

    result = {
        "schema_version": 1,
        "instrument": "XAUUSD",
        "month": month,
        "purpose": "diagnostic only; does not modify or certify raw data",
        "sides": sides,
        "errors": errors,
    }
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "month": month,
        "sides": [{"side": r.get("side"), "zero_volume_nonflat_rows": r.get("zero_volume_nonflat_rows")}
                  for r in sides],
        "errors": errors,
    }, indent=2))
    return 0 if sides and not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

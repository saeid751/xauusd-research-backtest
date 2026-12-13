#!/usr/bin/env python3
"""Build a corrected M1 working copy and all timeframes from it.

Rules
-----
* The raw archive `data/output/xauusd_all/` is only read. It is never written.
* A corrected working copy of M1 goes to `data/corrected/xauusd_m1/`.
  - For 2026-12 ASK the superset file (`*_PARTIAL.csv`) is used, because the
    plain file dropped five real ASK candles. Real candles are never deleted.
  - Every other file is copied byte-for-byte.
* Timeframes M5, M15, H1, H4, D1, W1, MN1 are built per month, per side, from
  the corrected M1 rows. No row is dropped and no bar is synthesised.
* Every bar records how many source M1 rows and expected session minutes it
  covers, so an incomplete bar is visible and never silently completed.
* UTC boundaries: intraday rules are anchored to the UTC epoch, D1 to UTC
  midnight, W1 to Monday 00:00 UTC, MN1 to the first day of the UTC month.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_sessions import session_open_minute_series  # noqa: E402

SRC = ROOT / "data" / "output" / "xauusd_all"
CORRECTED_M1 = ROOT / "data" / "corrected" / "xauusd_m1"
OUT = ROOT / "data" / "corrected" / "xauusd_timeframes"
REPORT_DIR = ROOT / "reports" / "full_audit"
OHLC = ["open", "high", "low", "close"]
COLS = ["timestamp", *OHLC, "volume"]
FILE_RE = re.compile(r"^XAUUSD_(\d{4}-\d{2})_M1_(BID|ASK)\.csv$")
TF_RULES = {"M5": "5min", "M15": "15min", "H1": "1h", "H4": "4h", "D1": "1D", "MN1": "MS"}
AGG = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def select_sources() -> dict[tuple[str, str], Path]:
    """Pick, for every month and side, the file with the most real candles."""
    chosen: dict[tuple[str, str], Path] = {}
    for path in sorted(SRC.glob("XAUUSD_*_M1_*.csv")):
        m = re.fullmatch(r"XAUUSD_(\d{4}-\d{2})_M1_(BID|ASK)(_PARTIAL)?\.csv", path.name)
        if not m:
            continue
        key = (m.group(1), m.group(2))
        rows = sum(1 for _ in path.open("rb")) - 1
        if key not in chosen or rows > chosen[key][0]:
            chosen[key] = (rows, path)
    return {k: v[1] for k, v in chosen.items()}


def stage_corrected_m1(sources: dict[tuple[str, str], Path]) -> dict:
    CORRECTED_M1.mkdir(parents=True, exist_ok=True)
    records = []
    for (month, side), path in sorted(sources.items()):
        target = CORRECTED_M1 / f"XAUUSD_{month}_M1_{side}.csv"
        shutil.copyfile(path, target)
        records.append({
            "month": month,
            "side": side,
            "source_file": path.name,
            "source_sha256": sha256_file(path),
            "corrected_file": target.name,
            "corrected_sha256": sha256_file(target),
            "action": "copy_unchanged" if path.name == target.name else "restore_full_month_file",
        })
    restore = [r for r in records if r["action"] != "copy_unchanged"]
    return {
        "corrected_m1_dir": str(CORRECTED_M1),
        "file_count": len(records),
        "files": records,
        "actions": {
            "copy_unchanged": len(records) - len(restore),
            "restore_full_month_file": len(restore),
        },
        "restored_files": restore,
        "raw_archive_modified": False,
    }


def read_month(path: Path, month: str) -> pd.DataFrame:
    frame = pd.read_csv(path)
    ts = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="coerce"), unit="ms", utc=True, errors="coerce")
    if ts.isna().any() or ts.duplicated().any() or not ts.is_monotonic_increasing:
        raise ValueError(f"{path.name}: timestamp integrity failure")
    frame = frame[COLS].apply(pd.to_numeric, errors="coerce")
    if frame.isna().any().any() or not np.isfinite(frame.to_numpy(dtype="float64")).all():
        raise ValueError(f"{path.name}: non-finite OHLCV")
    bad = ((frame["high"] < frame[["open", "close", "low"]].max(axis=1))
           | (frame["low"] > frame[["open", "close", "high"]].min(axis=1)))
    if bad.any():
        raise ValueError(f"{path.name}: {int(bad.sum())} OHLC geometry violations")
    start = pd.Timestamp(month + "-01", tz="UTC")
    if (ts < start).any() or (ts >= start + pd.offsets.MonthBegin(1)).any():
        raise ValueError(f"{path.name}: rows outside month")
    out = frame.copy()
    out.index = pd.DatetimeIndex(ts, name="timestamp")
    return out


def bars_from(frame: pd.DataFrame, rule: str) -> pd.DataFrame:
    bars = frame.resample(rule, label="left", closed="left", origin="epoch").agg(AGG)
    bars = bars.dropna(subset=OHLC)
    if bars.empty:
        return bars
    counts = frame["close"].resample(rule, label="left", closed="left", origin="epoch").count()
    if "zero_vol_nonflat" in frame.columns:
        flag = frame["zero_vol_nonflat"]
    else:
        flat = ((frame["open"] == frame["high"])
                & (frame["high"] == frame["low"])
                & (frame["low"] == frame["close"]))
        flag = frame["volume"].eq(0) & ~flat
    artefact = flag.resample(rule, label="left", closed="left", origin="epoch").sum()
    bars["source_m1_count"] = counts.reindex(bars.index).fillna(0).astype("int64")
    bars["zero_volume_nonflat_count"] = artefact.reindex(bars.index).fillna(0).astype("int64")
    return bars


def expected_for_bars(expected: pd.Series, rule: str) -> pd.Series:
    grouped = expected.resample(rule, label="left", closed="left", origin="epoch").sum()
    return grouped.astype("int64")


def expected_session_for(month_start: pd.Timestamp, month_end: pd.Timestamp) -> pd.Series:
    """Expected session minutes for the full UTC month, not only the observed span."""
    return session_open_minute_series(month_start, month_end).astype(bool)


def finalise(bars: pd.DataFrame, expected: pd.Series, session_rows: pd.Series,
             partial_month: bool) -> pd.DataFrame:
    """Keep every bar that has source rows; flag completeness only in session.

    Bars that fall wholly outside the session calendar are real provider
    prints and are kept. They are marked ``in_session = False`` and never
    count as complete research bars.
    """
    bars = bars.copy()
    bars["source_m1_count"] = bars["source_m1_count"].fillna(0).astype("int64")
    bars["zero_volume_nonflat_count"] = bars["zero_volume_nonflat_count"].fillna(0).astype("int64")
    bars["expected_m1_count"] = expected.reindex(bars.index).fillna(0).astype("int64")
    bars["source_session_m1_count"] = session_rows.reindex(bars.index).fillna(0).astype("int64")
    bars = bars.dropna(subset=OHLC)
    bars["in_session"] = bars["expected_m1_count"] > 0
    bars["is_complete"] = (
        bars["in_session"]
        & (bars["source_session_m1_count"] == bars["expected_m1_count"])
    )
    bars["is_partial_month"] = bool(partial_month)
    bars["has_volume_artifact"] = bars["zero_volume_nonflat_count"] > 0
    return bars


def write_atomic(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    frame.to_parquet(tmp, index=True, compression="zstd")
    check = pd.read_parquet(tmp)
    if not check.index.equals(frame.index) or list(check.columns) != list(frame.columns):
        tmp.unlink(missing_ok=True)
        raise IOError(f"readback mismatch: {path.name}")
    tmp.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit-months", type=int, default=0, help="debug: only first N months")
    parser.add_argument("--months", default="", help="comma list, rebuild only these months and merge the manifest")
    parser.add_argument("--skip-staging", action="store_true", help="do not recopy M1 into the corrected dir")
    args = parser.parse_args()

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    sources = select_sources()
    if args.skip_staging:
        registry_path = REPORT_DIR / "xauusd_corrections_registry.json"
        corrections = json.loads(registry_path.read_text(encoding="utf-8")) if registry_path.exists() else {
            "corrected_m1_dir": str(CORRECTED_M1), "file_count": len(sources),
            "actions": {}, "restored_files": [], "raw_archive_modified": False,
        }
    else:
        corrections = stage_corrected_m1(sources)
    all_months = sorted({m for (m, _s) in sources})
    selected = [m.strip() for m in args.months.split(",") if m.strip()]
    if selected:
        unknown = [m for m in selected if m not in all_months]
        if unknown:
            raise SystemExit(f"unknown months: {unknown}")
        months = selected
        for month in all_months:
            for side in ("BID", "ASK"):
                if not (CORRECTED_M1 / f"XAUUSD_{month}_M1_{side}.csv").exists():
                    raise SystemExit(f"corrected M1 missing for {month} {side}; run without --skip-staging")
    else:
        months = all_months
    if args.limit_months:
        months = months[: args.limit_months]

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "instrument": "XAUUSD",
        "source_dir": str(SRC),
        "corrected_m1_dir": str(CORRECTED_M1),
        "output_dir": str(OUT),
        "timeframes": ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"],
        "months": months,
        "outputs": [],
        "errors": [],
        "status": "RUNNING",
    }
    weekly_parts: dict[str, list[pd.DataFrame]] = {"BID": [], "ASK": []}

    for month in months:
        month_start = pd.Timestamp(month + "-01", tz="UTC")
        month_end = month_start + pd.offsets.MonthBegin(1)
        for side in ("BID", "ASK"):
            path = CORRECTED_M1 / f"XAUUSD_{month}_M1_{side}.csv"
            if not path.exists():
                manifest["errors"].append({"month": month, "side": side, "error": "missing corrected M1"})
                continue
            try:
                frame = read_month(path, month)
                flat = ((frame["open"] == frame["high"])
                        & (frame["high"] == frame["low"])
                        & (frame["low"] == frame["close"]))
                frame["zero_vol_nonflat"] = frame["volume"].eq(0) & ~flat
                expected = expected_session_for(month_start, month_end)
                expected_index = expected.index[expected.to_numpy()]
                # A month is PARTIAL only when the archive starts inside it, or when
                # more than one trading day of expected session is missing at the end.
                # An early close of a few minutes is a closure, not a partial month.
                head_missing = int((expected_index < frame.index[0]).sum())
                tail_missing = int((expected_index > frame.index[-1]).sum())
                partial_month = bool(head_missing > 1440 or tail_missing > 1440)
                session_mask = expected.reindex(frame.index).fillna(False).astype(bool)
                session_rows = frame["close"].where(session_mask, np.nan)

                for tf, rule in TF_RULES.items():
                    bars = finalise(
                        bars_from(frame, rule),
                        expected_for_bars(expected, rule),
                        session_rows.resample(rule, label="left", closed="left", origin="epoch").count(),
                        partial_month,
                    )
                    if bars.empty:
                        raise ValueError(f"{tf}: no bars")
                    out_path = OUT / f"XAUUSD_{month}_{tf}_{side}.parquet"
                    write_atomic(bars, out_path)
                    manifest["outputs"].append({
                        "file": out_path.name, "month": month, "side": side, "timeframe": tf,
                        "rows": int(len(bars)),
                        "bytes": out_path.stat().st_size,
                        "sha256": sha256_file(out_path),
                        "complete_bars": int(bars["is_complete"].sum()),
                        "incomplete_bars": int((bars["in_session"] & ~bars["is_complete"]).sum()),
                        "out_of_session_bars": int((~bars["in_session"]).sum()),
                        "partial_month": partial_month,
                        "source_m1_count": int(bars["source_m1_count"].sum()),
                        "expected_m1_count": int(bars["expected_m1_count"].sum()),
                    })

                weekly = bars_from(frame, "W-MON")
                weekly = finalise(
                    weekly,
                    expected_for_bars(expected, "W-MON"),
                    session_rows.resample("W-MON", label="left", closed="left", origin="epoch").count(),
                    partial_month,
                )
                weekly_parts[side].append(weekly)
            except Exception as exc:  # noqa: BLE001 - reported
                manifest["errors"].append({"month": month, "side": side, "error": repr(exc)})
        if month.endswith("-12") or month.endswith("-05"):
            print(f"built {month}", flush=True)

    # Weekly bars: merge parts that share a Monday, then split by label month.
    for side in ("BID", "ASK"):
        if not weekly_parts[side]:
            continue
        joined = pd.concat(weekly_parts[side]).sort_index()
        joined = joined.groupby(level=0).agg({
            "open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum",
            "source_m1_count": "sum", "expected_m1_count": "sum",
            "source_session_m1_count": "sum", "zero_volume_nonflat_count": "sum",
        })
        joined["in_session"] = joined["expected_m1_count"] > 0
        joined["is_complete"] = (
            joined["in_session"]
            & (joined["source_session_m1_count"] == joined["expected_m1_count"])
        )
        joined["is_partial_month"] = False
        joined["has_volume_artifact"] = joined["zero_volume_nonflat_count"] > 0
        covered = (joined.index >= pd.Timestamp(months[0] + "-01", tz="UTC")) & (
            joined.index < pd.Timestamp(months[-1] + "-01", tz="UTC") + pd.offsets.MonthBegin(1)
        )
        joined = joined.loc[covered]
        for label, group in joined.groupby(joined.index.strftime("%Y-%m")):
            out_path = OUT / f"XAUUSD_{label}_W1_{side}.parquet"
            write_atomic(group, out_path)
            manifest["outputs"].append({
                "file": out_path.name, "month": label, "side": side, "timeframe": "W1",
                "rows": int(len(group)),
                "bytes": out_path.stat().st_size,
                "sha256": sha256_file(out_path),
                "complete_bars": int(group["is_complete"].sum()),
                "incomplete_bars": int((group["in_session"] & ~group["is_complete"]).sum()),
                "out_of_session_bars": int((~group["in_session"]).sum()),
                "partial_month": False,
                "source_m1_count": int(group["source_m1_count"].sum()),
                "expected_m1_count": int(group["expected_m1_count"].sum()),
            })

    manifest_path = REPORT_DIR / "xauusd_timeframe_build_manifest_corrected.json"
    if selected and manifest_path.exists():
        previous = json.loads(manifest_path.read_text(encoding="utf-8"))
        # Keep every previous output whose label month is not rebuilt.
        keep = [o for o in previous.get("outputs", []) if o.get("month") not in selected]
        manifest["outputs"] = keep + manifest["outputs"]
        manifest["months"] = previous.get("months", all_months)
        manifest["rebuilt_months"] = selected
        manifest["rebuilt_at_utc"] = manifest["generated_at_utc"]

    total_complete = sum(int(o["complete_bars"]) for o in manifest["outputs"])
    total_incomplete = sum(int(o["incomplete_bars"]) for o in manifest["outputs"])
    total_out_of_session = sum(int(o["out_of_session_bars"]) for o in manifest["outputs"])
    manifest["total_output_bars"] = total_complete + total_incomplete + total_out_of_session
    manifest["total_complete_bars"] = total_complete
    manifest["total_incomplete_session_bars"] = total_incomplete
    manifest["total_out_of_session_bars"] = total_out_of_session
    manifest["partial_months"] = sorted({o["month"] for o in manifest["outputs"] if o["partial_month"]})
    manifest["status"] = "FAIL" if manifest["errors"] else (
        "PASS_WITH_INCOMPLETE_BARS" if total_incomplete else "PASS"
    )
    manifest["incomplete_bar_policy"] = (
        "complete means every expected session minute in the bar is present; "
        "out-of-session provider prints are kept and marked in_session=false; "
        "no bar is forward-filled or synthesised"
    )
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (REPORT_DIR / "xauusd_corrections_registry.json").write_text(
        json.dumps(corrections, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps({
        "status": manifest["status"],
        "output_files": len(manifest["outputs"]),
        "complete_bars": total_complete,
        "incomplete_bars": total_incomplete,
        "errors": len(manifest["errors"]),
        "partial_months": manifest["partial_months"],
        "corrected_m1_files": corrections["file_count"],
        "restored_files": [r["source_file"] for r in corrections["restored_files"]],
    }, ensure_ascii=False, indent=2))
    for err in manifest["errors"][:20]:
        print("ERROR", err)
    return 0 if manifest["status"] != "FAIL" else 2


if __name__ == "__main__":
    raise SystemExit(main())

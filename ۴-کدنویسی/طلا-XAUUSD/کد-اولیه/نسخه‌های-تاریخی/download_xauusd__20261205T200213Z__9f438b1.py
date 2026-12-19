#!/usr/bin/env python3
"""Download XAUUSD M1 bid/ask history and build validated multi-timeframe Parquet files."""
from __future__ import annotations
import argparse, json, logging, shutil, subprocess, sys
from datetime import date, datetime, timezone
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "dukascopy"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports" / "data_quality"
LOGS = ROOT / "logs"
TIMEFRAMES = {"M1": None, "M5": "5min", "M15": "15min", "H1": "1h",
              "H4": "4h", "D1": "1D", "W1": "W-MON"}
OHLC = ["open", "high", "low", "close"]

def month_ranges(start: date, end: date):
    y, m = start.year, start.month
    while date(y, m, 1) < end:
        first = date(y, m, 1)
        nxt = date(y + (m == 12), 1 if m == 12 else m + 1, 1)
        a, b = max(first, start), min(nxt, end)
        if a < b:
            yield a, b
        y, m = nxt.year, nxt.month

def setup_logging():
    LOGS.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(LOGS / "download_xauusd.log", encoding="utf-8"),
                  logging.StreamHandler(sys.stdout)])

def expected_file(side, a, b):
    return RAW / side / f"xauusd-m1-{side}-{a.isoformat()}-{b.isoformat()}.csv"

def download_month(side, a, b):
    out = expected_file(side, a, b)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_size > 100:
        return True, "existing monthly file reused"
    cmd = ["npx", "--yes", "dukascopy-node", "-i", "xauusd",
        "-from", a.isoformat(), "-to", b.isoformat(), "-t", "m1",
        "-p", side, "-f", "csv", "-v", "-dir", str(out.parent), "-fn", out.stem,
        "--cache", "--cache-path", str(RAW / ".cache"), "--retries", "3",
         "--batch-pause", "1500", "--retry-on-empty"]
    logging.info("Downloading %s %s to %s", side, a, b)
    result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if result.stdout:
        logging.info(result.stdout[-3000:])
    if result.returncode:
        logging.error("Failed %s %s-%s: %s", side, a, b, result.stderr[-2000:])
        return False, result.stderr[-1000:]
    if not out.exists() or out.stat().st_size <= 100:
        candidates = list(out.parent.glob(out.stem + "*.csv"))
        if candidates:
            out = candidates[0]
        else:
            return False, "CLI returned success but expected CSV was not found"
    return True, str(out)

def read_side(side):
    files = sorted((RAW / side).glob("*.csv"))
    frames, failures = [], []
    for path in files:
        try:
            frame = pd.read_csv(path)
            required = {"timestamp", *OHLC}
            if not required.issubset(frame.columns):
                failures.append({"file": str(path), "error": "required columns missing"})
                continue
            frame["timestamp"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True, errors="coerce")
            for col in OHLC + (["volume"] if "volume" in frame.columns else []):
                frame[col] = pd.to_numeric(frame[col], errors="coerce")
            frame = frame.dropna(subset=["timestamp"] + OHLC)
            keep = ["timestamp"] + OHLC + (["volume"] if "volume" in frame.columns else [])
            frames.append(frame[keep])
        except Exception as exc:
            failures.append({"file": str(path), "error": repr(exc)})
    if not frames:
        raise RuntimeError(f"No valid {side} CSV files found in {RAW / side}")
    data = pd.concat(frames, ignore_index=True).sort_values("timestamp")
    duplicates = int(data.duplicated("timestamp").sum())
    data = data.drop_duplicates("timestamp", keep="last").set_index("timestamp").sort_index()
    invalid = ((data[OHLC] <= 0).any(axis=1)
        | (data["high"] < data[["open", "close", "low"]].max(axis=1))
        | (data["low"] > data[["open", "close", "high"]].min(axis=1))
        | (data["high"] < data["low"]))
    invalid_count = int(invalid.sum())
    if invalid_count:
        REPORTS.mkdir(parents=True, exist_ok=True)
        data.loc[invalid].to_csv(REPORTS / f"xauusd_{side}_invalid_rows.csv")
        data = data.loc[~invalid]
    stats = {"side": side, "files_found": len(files), "read_failures": failures,
        "duplicates_removed": duplicates, "invalid_rows_removed": invalid_count,
        "rows": int(len(data)), "first_timestamp_utc": data.index.min().isoformat(),
        "last_timestamp_utc": data.index.max().isoformat()}
    return data, stats

def resample_side(data, side):
    outputs = {}
    for tf, rule in TIMEFRAMES.items():
        if rule is None:
            bars = data.copy()
        else:
            agg = {"open": "first", "high": "max", "low": "min", "close": "last"}
            if "volume" in data.columns:
                agg["volume"] = "sum"
            bars = data.resample(rule, label="left", closed="left", origin="start_day").agg(agg)
            bars = bars.dropna(subset=OHLC)
        path = PROCESSED / f"xauusd_{side}_{tf.lower()}.parquet"
        path.parent.mkdir(parents=True, exist_ok=True)
        bars.to_parquet(path, index=True, compression="zstd")
        outputs[tf] = {"rows": int(len(bars)), "file": str(path.relative_to(ROOT))}
    return outputs

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default=datetime.now(timezone.utc).date().isoformat(),
        help="Exclusive UTC date; defaults to today, excluding the current day")
    parser.add_argument("--sides", nargs="+", choices=["bid", "ask"], default=["bid", "ask"])
    parser.add_argument("--no-download", action="store_true")
    args = parser.parse_args()
    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    if start >= end:
        parser.error("--start must be earlier than --end")
    setup_logging()
    RAW.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    failures = []
    expected = []
    ranges = list(month_ranges(start, end))
    if not args.no_download:
        if shutil.which("npx") is None:
            raise SystemExit("npx not found: run in a Node.js/npm environment")
        for a, b in ranges:
            for side in args.sides:
                ok, detail = download_month(side, a, b)
                if not ok:
                    failures.append({"side": side, "from": a.isoformat(),
                                     "to": b.isoformat(), "error": detail})
    missing_files = []
    for a, b in ranges:
        for side in args.sides:
            path = expected_file(side, a, b)
            expected.append(str(path.relative_to(ROOT)))
            if not path.exists() or path.stat().st_size <= 100:
                missing_files.append({"side": side, "from": a.isoformat(),
                                      "to": b.isoformat(), "expected_file": str(path.relative_to(ROOT))})
    manifest = {"instrument": "XAUUSD", "provider": "Dukascopy via dukascopy-node",
        "requested_start_utc": start.isoformat(), "requested_end_exclusive_utc": end.isoformat(),
        "expected_monthly_files": expected, "missing_monthly_files": missing_files,
        "download_failures": failures, "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "sides": {}}
    side_frames = {}
    for side in args.sides:
        frame, stats = read_side(side)
        stats["timeframes"] = resample_side(frame, side)
        manifest["sides"][side] = stats
        side_frames[side] = frame
    if "bid" in side_frames and "ask" in side_frames:
        aligned = side_frames["ask"][["close"]].join(
            side_frames["bid"][["close"]], how="inner", lsuffix="_ask", rsuffix="_bid")
        aligned["close_spread"] = aligned["close_ask"] - aligned["close_bid"]
        aligned.to_parquet(PROCESSED / "xauusd_spread_m1.parquet", compression="zstd")
        manifest["bid_ask_overlap"] = {"rows": int(len(aligned)),
            "mean_close_spread": float(aligned["close_spread"].mean()) if len(aligned) else None,
            "median_close_spread": float(aligned["close_spread"].median()) if len(aligned) else None,
            "negative_spread_rows": int((aligned["close_spread"] < 0).sum())}
    manifest["status"] = "INCOMPLETE" if (failures or missing_files) else "DOWNLOADED_PENDING_REVIEW"
    (REPORTS / "xauusd_data_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    logging.info("Manifest: %s", REPORTS / "xauusd_data_manifest.json")
    logging.info("Download failures: %d; missing monthly files: %d. Review manifest before calling data complete.",
                 len(failures), len(missing_files))
    if failures or missing_files:
        raise SystemExit(2)

if __name__ == "__main__":
    main()

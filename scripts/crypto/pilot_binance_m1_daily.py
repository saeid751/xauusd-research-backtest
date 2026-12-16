#!/usr/bin/env python3
"""Small, checksum-verified Binance Vision daily M1 pilot. Never overwrites raw ZIPs."""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shutil
import sys
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import numpy as np
import requests

BASE = "https://data.binance.vision"
MAX_FILE_BYTES = 1_000_000
TIMEOUT = (15, 60)
COLUMNS = [
    "open_time", "open", "high", "low", "close", "volume", "close_time",
    "quote_asset_volume", "number_of_trades", "taker_buy_base_asset_volume",
    "taker_buy_quote_asset_volume", "ignore",
]
SAMPLES = [
    ("spot", "BTCUSDT", date(2024, 12, 31)),
    ("spot", "BTCUSDT", date(2025, 1, 1)),
    ("spot", "ETHUSDT", date(2025, 1, 1)),
    ("um_futures", "BTCUSDT", date(2025, 1, 1)),
    ("um_futures", "ETHUSDT", date(2025, 1, 1)),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


MARKET_PATHS = {
    "spot": "spot",
    "um_futures": "futures/um",
    "cm_futures": "futures/cm",
}
PILOT_SUPPORTED_MARKETS = {"spot", "um_futures", "cm_futures"}

def source_path(market: str, symbol: str, day: date) -> str:
    if market not in MARKET_PATHS:
        raise ValueError(f"Unsupported Binance market type: {market}")
    market_root = MARKET_PATHS[market]
    name = f"{symbol}-1m-{day.isoformat()}.zip"
    return f"data/{market_root}/daily/klines/{symbol}/1m/{name}"


def validate_kline_frame(df: pd.DataFrame, market: str, day: date, rel: str):
    """Validate normalized Binance 1m kline fields before declaring a file valid."""
    if market not in {"spot", "um_futures"}:
        raise NotImplementedError(
            "COIN-M uses a distinct field schema; use scripts.crypto.coinm_kline_validation"
        )
    df = df.copy()
    for col in COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if df.empty or df.isna().any().any():
        raise ValueError(f"Null, non-numeric, or empty kline data in {rel}")
    if not np.isfinite(df[COLUMNS].to_numpy(dtype="float64")).all():
        raise ValueError(f"Non-finite numeric values in {rel}")
    for col in ("open_time", "close_time", "number_of_trades"):
        if (df[col] % 1 != 0).any():
            raise ValueError(f"Non-integer {col} values in {rel}")

    unit = "us" if market == "spot" and day >= date(2025, 1, 1) else "ms"
    ts = pd.to_datetime(df["open_time"], unit=unit, utc=True, errors="coerce")
    if ts.isna().any():
        raise ValueError(f"Unparseable open_time in {rel}")
    if not ts.is_monotonic_increasing or ts.duplicated().any():
        raise ValueError(f"Unordered or duplicate open_time in {rel}")
    if (ts != ts.dt.floor("min")).any():
        raise ValueError(f"Non-minute-aligned open_time in {rel}")
    start = pd.Timestamp(day, tz="UTC")
    end = start + pd.Timedelta(days=1)
    if (ts < start).any() or (ts >= end).any():
        raise ValueError(f"Timestamp outside requested UTC day in {rel}")

    prices = df[["open", "high", "low", "close"]]
    invalid_ohlc = (
        (prices["high"] < prices[["open", "close", "low"]].max(axis=1))
        | (prices["low"] > prices[["open", "close", "high"]].min(axis=1))
        | (prices["high"] < prices["low"])
        | (prices <= 0).any(axis=1)
    )
    if invalid_ohlc.any():
        raise ValueError(f"OHLC invariant violations in {rel}: {int(invalid_ohlc.sum())}")

    volume_cols = [
        "volume", "quote_asset_volume",
        "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume",
    ]
    if (df[volume_cols] < 0).any().any():
        raise ValueError(f"Negative volume fields in {rel}")
    base_tol = np.maximum(1e-12, df["volume"].abs().to_numpy(dtype="float64") * 1e-12)
    quote_tol = np.maximum(1e-12, df["quote_asset_volume"].abs().to_numpy(dtype="float64") * 1e-12)
    if (df["taker_buy_base_asset_volume"].to_numpy(dtype="float64")
            > df["volume"].to_numpy(dtype="float64") + base_tol).any():
        raise ValueError(f"Taker-buy base volume exceeds total base volume in {rel}")
    if (df["taker_buy_quote_asset_volume"].to_numpy(dtype="float64")
            > df["quote_asset_volume"].to_numpy(dtype="float64") + quote_tol).any():
        raise ValueError(f"Taker-buy quote volume exceeds total quote volume in {rel}")

    expected_close_delta = 60_000_000 - 1 if unit == "us" else 60_000 - 1
    close_delta = df["close_time"] - df["open_time"]
    if not close_delta.eq(expected_close_delta).all():
        raise ValueError(f"close_time does not equal interval end in {rel}")

    expected = pd.date_range(start, end, freq="min", inclusive="left")
    missing = expected.difference(pd.DatetimeIndex(ts))
    return df, ts, missing, unit, expected_close_delta, close_delta


def download_one(session: requests.Session, market: str, symbol: str, day: date) -> dict:
    if market not in PILOT_SUPPORTED_MARKETS:
        raise NotImplementedError(
            f"{market} is not in the validated pilot; COIN-M requires its own field schema"
        )
    rel = source_path(market, symbol, day)
    url = f"{BASE}/{rel}"
    filename = rel.rsplit("/", 1)[-1]
    checksum_response = session.get(url + ".CHECKSUM", timeout=TIMEOUT)
    checksum_response.raise_for_status()
    tokens = checksum_response.text.strip().split()
    if len(tokens) != 2 or not re.fullmatch(r"[0-9a-fA-F]{64}", tokens[0]) or tokens[1] != filename:
        raise ValueError(f"Malformed or mismatched checksum sidecar: {rel}.CHECKSUM")
    expected_sha = tokens[0].lower()

    head = session.head(url, timeout=TIMEOUT, allow_redirects=True)
    head.raise_for_status()
    length_header = head.headers.get("Content-Length")
    if not length_header:
        raise ValueError(f"Missing Content-Length; refusing unbounded pilot download: {rel}")
    expected_bytes = int(length_header)
    if expected_bytes <= 0 or expected_bytes > MAX_FILE_BYTES:
        raise ValueError(f"Pilot file exceeds size guard: {rel} ({expected_bytes} bytes)")

    dest = Path("raw") / "binance" / market / symbol / "1m" / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        existing_sha = sha256_file(dest)
        if existing_sha != expected_sha:
            raise FileExistsError(f"Existing raw file hash conflict; preserved without overwrite: {dest}")
        zip_bytes = dest.read_bytes()
        source_status = "REUSED_VERIFIED"
    else:
        staging = Path("raw") / ".staging"
        staging.mkdir(parents=True, exist_ok=True)
        part = staging / f"{filename}.{market}.{symbol}.part"
        if part.exists():
            written = part.stat().st_size
            actual_sha = sha256_file(part)
            if written != expected_bytes or actual_sha != expected_sha:
                raise FileExistsError(
                    f"Existing staged file is not checksum-valid; preserved for review: {part}; "
                    f"bytes={written}/{expected_bytes}; sha256={actual_sha}/{expected_sha}"
                )
            source_status = "RESUMED_STAGED_CHECKSUM_PASS"
        else:
            response = session.get(url, timeout=TIMEOUT, stream=True)
            response.raise_for_status()
            h = hashlib.sha256()
            written = 0
            with part.open("xb") as f:
                for chunk in response.iter_content(chunk_size=1024 * 128):
                    if not chunk:
                        continue
                    written += len(chunk)
                    if written > MAX_FILE_BYTES:
                        raise ValueError(f"Download exceeded size guard: {rel}")
                    h.update(chunk)
                    f.write(chunk)
            actual_sha = h.hexdigest()
            if written != expected_bytes or actual_sha != expected_sha:
                raise ValueError(
                    f"Integrity mismatch for {rel}: bytes {written}/{expected_bytes}, "
                    f"sha256 {actual_sha}/{expected_sha}; partial preserved at {part}"
                )
            source_status = "DOWNLOADED_CHECKSUM_PASS"

        # This workspace filesystem does not support hard links. Publish by
        # exclusive destination creation and copy; never overwrite an existing file.
        # If interrupted mid-copy, the partial destination is preserved as a conflict.
        try:
            with dest.open("xb") as dst, part.open("rb") as src:
                shutil.copyfileobj(src, dst, length=1024 * 128)
                dst.flush()
                os.fsync(dst.fileno())
        except FileExistsError:
            raise FileExistsError(f"Destination appeared during no-clobber publish; preserved: {dest}")
        published_sha = sha256_file(dest)
        if published_sha != expected_sha:
            raise ValueError(
                f"Published file hash mismatch; destination preserved for review: {dest}; "
                f"sha256={published_sha}/{expected_sha}"
            )
        part.unlink()
        zip_bytes = dest.read_bytes()

    if market == "cm_futures":
        from scripts.crypto.coinm_kline_validation import load_coinm_zip
        coinm_frame, coinm_info = load_coinm_zip(dest, day)
        coinm_volume_cols = [
            "volume_contracts", "base_asset_volume",
            "taker_buy_volume_contracts", "taker_buy_base_asset_volume",
        ]
        return {
            "market": market, "symbol": symbol, "date_utc": day.isoformat(),
            "source_url": url, "source_zip": rel, "csv_member": coinm_info["csv_member"],
            "source_bytes": len(zip_bytes), "expected_bytes": expected_bytes,
            "source_checksum_sha256": expected_sha,
            "downloaded_sha256": sha256_bytes(zip_bytes),
            "csv_sha256": coinm_info["sha256_csv"], "source_status": source_status,
            "zip_crc": "PASS", "header_present": coinm_info["header_present"],
            "row_count": len(coinm_frame), "expected_minutes": 1440,
            "missing_minutes": coinm_info["missing_minutes"], "missing_examples_utc": [],
            "duplicate_count": 0, "ordered": True, "timestamp_unit": "ms",
            "first_timestamp_utc": coinm_frame.index[0].isoformat(),
            "last_timestamp_utc": coinm_frame.index[-1].isoformat(),
            "minute_aligned": True, "ohlc_violations": 0,
            "negative_volume_rows": int((coinm_frame[coinm_volume_cols] < 0).any(axis=1).sum()),
            "trade_count_noninteger_rows": 0,
            "close_time_delta_min": 59999, "close_time_delta_max": 59999,
            "expected_close_time_delta": 59999,
            "row_coverage": len(coinm_frame) / 1440,
            "volume_semantics": coinm_info["volume_semantics"],
        }

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        bad_member = zf.testzip()
        if bad_member:
            raise ValueError(f"ZIP CRC failure in {rel}: {bad_member}")
        csv_members = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if len(csv_members) != 1:
            raise ValueError(f"Expected exactly one CSV member in {rel}, found {csv_members}")
        csv_bytes = zf.read(csv_members[0])

    raw = pd.read_csv(io.BytesIO(csv_bytes), header=None)
    has_header = not pd.to_numeric(raw.iloc[0, 0], errors="coerce") == raw.iloc[0, 0]
    if has_header:
        df = pd.read_csv(io.BytesIO(csv_bytes))
        normalized = [str(x).strip().lower().replace(" ", "_") for x in df.columns]
        df.columns = normalized
        # Binance USD-M Futures uses alternate names for four Kline fields.
        aliases = {
            "quote_volume": "quote_asset_volume",
            "count": "number_of_trades",
            "taker_buy_volume": "taker_buy_base_asset_volume",
            "taker_buy_quote_volume": "taker_buy_quote_asset_volume",
        }
        df = df.rename(columns=aliases)
        if not set(COLUMNS).issubset(df.columns):
            raise ValueError(f"Unexpected CSV header in {rel}: {list(df.columns)}")
        df = df[COLUMNS]
    else:
        if raw.shape[1] != len(COLUMNS):
            raise ValueError(f"Expected 12 columns in {rel}, found {raw.shape[1]}")
        df = raw.copy()
        df.columns = COLUMNS

    df, ts, missing, unit, expected_close_delta, close_delta = validate_kline_frame(df, market, day, rel)

    return {
        "market": market, "symbol": symbol, "date_utc": day.isoformat(),
        "source_url": url, "source_zip": rel, "csv_member": csv_members[0],
        "source_bytes": len(zip_bytes), "expected_bytes": expected_bytes,
        "source_checksum_sha256": expected_sha, "downloaded_sha256": sha256_bytes(zip_bytes),
        "csv_sha256": sha256_bytes(csv_bytes), "source_status": source_status,
        "zip_crc": "PASS", "header_present": bool(has_header),
        "row_count": int(len(df)), "expected_minutes": 1440,
        "missing_minutes": int(len(missing)), "missing_examples_utc": [x.isoformat() for x in missing[:10]],
        "duplicate_count": int(ts.duplicated().sum()), "ordered": bool(ts.is_monotonic_increasing),
        "timestamp_unit": unit, "first_timestamp_utc": ts.iloc[0].isoformat(),
        "last_timestamp_utc": ts.iloc[-1].isoformat(),
        "minute_aligned": True, "ohlc_violations": 0,
        "negative_volume_rows": int((df["volume"] < 0).sum()),
        "trade_count_noninteger_rows": int((df["number_of_trades"] % 1 != 0).sum()),
        "close_time_delta_min": int(close_delta.min()),
        "close_time_delta_max": int(close_delta.max()),
        "expected_close_time_delta": int(expected_close_delta),
        "row_coverage": float(len(df) / 1440),
    }


def main() -> int:
    session = requests.Session()
    session.headers.update({"User-Agent": "personal-market-data-extraction-qa/1.0"})
    results, errors = [], []
    for market, symbol, day in SAMPLES:
        try:
            results.append(download_one(session, market, symbol, day))
        except Exception as exc:
            errors.append({
                "market": market, "symbol": symbol, "date_utc": day.isoformat(),
                "error": f"{type(exc).__name__}: {exc}",
            })
    passed = len(results) == len(SAMPLES) and not errors and all(
        r["zip_crc"] == "PASS" and r["duplicate_count"] == 0 and
        r["minute_aligned"] and r["ohlc_violations"] == 0 and
        r["negative_volume_rows"] == 0 and r["missing_minutes"] == 0
        for r in results
    )
    source_counts = {
        "new_downloads": sum(r["source_status"] == "DOWNLOADED_CHECKSUM_PASS" for r in results),
        "resumed_staged_files": sum(r["source_status"] == "RESUMED_STAGED_CHECKSUM_PASS" for r in results),
        "reused_verified_files": sum(r["source_status"] == "REUSED_VERIFIED" for r in results),
    }
    report = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "five daily M1 files; BTC/ETH Spot and USD-M Futures; Spot timestamp boundary check",
        "runtime": {"python": sys.version.split()[0], "pandas": pd.__version__, "requests": requests.__version__},
        "status": "PILOT_PASS" if passed else "PILOT_BLOCKED",
        "files_validated": len(results),
        "expected_files": len(SAMPLES),
        **source_counts,
        "errors": errors,
        "files": results,
        "no_fill_or_forward_fill": True,
    }
    out = Path("reports")
    out.mkdir(parents=True, exist_ok=True)
    report_path = out / "binance_m1_daily_pilot_2024-12-31_2025-01-01.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print("REPORT_PATH", str(report_path))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())

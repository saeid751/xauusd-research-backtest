"""Strict local parser and inverse-PnL primitive for Binance COIN-M klines.

The synthetic full-day QA suite covers headered/headerless ZIPs, integrity, coverage and inverse PnL.

COIN-M volume fields are contract/base-asset quantities, not USD-M quote-volume
fields. This module preserves those semantics and never guesses contract size.
"""
from __future__ import annotations

import hashlib
import io
import zipfile
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

COINM_COLUMNS = [
    "open_time", "open", "high", "low", "close", "volume_contracts",
    "close_time", "base_asset_volume", "number_of_trades",
    "taker_buy_volume_contracts", "taker_buy_base_asset_volume", "ignore",
]
# Binance Vision COIN-M files may label fields 7 and 10 as
# quote_volume / taker_buy_quote_volume. In the COIN-M 12-field schema,
# those positions are BASE-ASSET volume fields (unlike USD-M). Keep this
# mapping local to the COIN-M parser; never reuse it for Spot or USD-M.
HEADER_ALIASES = {
    "volume": "volume_contracts",
    "quote_volume": "base_asset_volume",
    "count": "number_of_trades",
    "taker_buy_volume": "taker_buy_volume_contracts",
    "taker_buy_quote_volume": "taker_buy_base_asset_volume",
}

def _normalize_header(columns):
    normalized = [str(c).strip().lower().replace(" ", "_") for c in columns]
    normalized = [HEADER_ALIASES.get(c, c) for c in normalized]
    return normalized

def validate_coinm_frame(frame: pd.DataFrame, expected_day: str | date,
                         require_full_day: bool = True) -> tuple[pd.DataFrame, dict]:
    """Validate Binance COIN-M 1m Klines using the official 12-field schema."""
    if isinstance(expected_day, str):
        expected_day = date.fromisoformat(expected_day)
    df = frame.copy()
    if list(df.columns) != COINM_COLUMNS:
        df.columns = _normalize_header(df.columns)
        missing_cols = sorted(set(COINM_COLUMNS) - set(df.columns))
        if missing_cols:
            raise ValueError(f"Missing COIN-M columns: {missing_cols}")
        df = df[COINM_COLUMNS]

    for col in COINM_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if df.empty or df[COINM_COLUMNS].isna().any().any():
        raise ValueError("Empty, null, or non-numeric COIN-M kline data")
    if not np.isfinite(df[COINM_COLUMNS].to_numpy(dtype="float64")).all():
        raise ValueError("Non-finite COIN-M kline values")

    for col in ("open_time", "close_time", "number_of_trades"):
        if (df[col] % 1 != 0).any():
            raise ValueError(f"Non-integer {col}")

    ts = pd.to_datetime(df["open_time"], unit="ms", utc=True, errors="coerce")
    if ts.isna().any():
        raise ValueError("Unparseable COIN-M open_time")
    if ts.duplicated().any() or not ts.is_monotonic_increasing:
        raise ValueError("Duplicate or unordered COIN-M timestamps")
    if (ts != ts.dt.floor("min")).any():
        raise ValueError("COIN-M timestamps are not minute-aligned")

    start = pd.Timestamp(expected_day, tz="UTC")
    end = start + pd.Timedelta(days=1)
    if (ts < start).any() or (ts >= end).any():
        raise ValueError("COIN-M timestamp outside expected UTC day")

    prices = df[["open", "high", "low", "close"]]
    invalid_ohlc = (
        (prices["high"] < prices[["open", "close", "low"]].max(axis=1))
        | (prices["low"] > prices[["open", "close", "high"]].min(axis=1))
        | (prices["high"] < prices["low"])
        | (prices <= 0).any(axis=1)
    )
    if invalid_ohlc.any():
        raise ValueError(f"COIN-M OHLC invariant violations: {int(invalid_ohlc.sum())}")

    nonnegative = [
        "volume_contracts", "base_asset_volume",
        "taker_buy_volume_contracts", "taker_buy_base_asset_volume",
    ]
    if (df[nonnegative] < 0).any().any():
        raise ValueError("Negative COIN-M volume")
    tol_contracts = np.maximum(1e-12, df["volume_contracts"].abs().to_numpy() * 1e-12)
    tol_base = np.maximum(1e-12, df["base_asset_volume"].abs().to_numpy() * 1e-12)
    if (df["taker_buy_volume_contracts"].to_numpy()
            > df["volume_contracts"].to_numpy() + tol_contracts).any():
        raise ValueError("Taker-buy contract volume exceeds total contract volume")
    if (df["taker_buy_base_asset_volume"].to_numpy()
            > df["base_asset_volume"].to_numpy() + tol_base).any():
        raise ValueError("Taker-buy base volume exceeds total base-asset volume")

    close_delta = df["close_time"] - df["open_time"]
    if not close_delta.eq(59_999).all():
        raise ValueError("COIN-M 1m close_time must be open_time + 59,999 ms")

    expected = pd.date_range(start, end, freq="min", inclusive="left")
    missing = expected.difference(pd.DatetimeIndex(ts))
    if require_full_day and len(missing):
        raise ValueError(f"Incomplete COIN-M UTC day: {len(missing)} missing minutes")

    info = {
        "market": "cm_futures",
        "timestamp_unit": "ms",
        "rows": int(len(df)),
        "expected_rows": 1440,
        "missing_minutes": int(len(missing)),
        "first_timestamp_utc": ts.iloc[0].isoformat(),
        "last_timestamp_utc": ts.iloc[-1].isoformat(),
        "sha256_csv": hashlib.sha256(
            df.to_csv(index=False, float_format="%.16g").encode("utf-8")
        ).hexdigest(),
        "volume_semantics": {
            "volume_contracts": "contract count/quantity from COIN-M Kline field 5",
            "base_asset_volume": "base-asset quantity from field 7",
            "taker_buy_volume_contracts": "taker-buy contract quantity from field 9",
            "taker_buy_base_asset_volume": "taker-buy base-asset quantity from field 10",
        },
    }
    df.index = pd.DatetimeIndex(ts, name="timestamp")
    return df, info

def load_coinm_zip(path: str | Path, expected_day: str | date) -> tuple[pd.DataFrame, dict]:
    """Load one daily Binance COIN-M ZIP, checking CRC and its single CSV member."""
    path = Path(path)
    raw_zip = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
        bad_member = zf.testzip()
        if bad_member:
            raise ValueError(f"ZIP CRC failure: {bad_member}")
        members = [name for name in zf.namelist() if name.lower().endswith(".csv")]
        if len(members) != 1:
            raise ValueError(f"Expected exactly one CSV member, found {members}")
        payload = zf.read(members[0])

    first = payload.splitlines()[0].decode("utf-8-sig").strip().lower()
    has_header = not first.split(",")[0].replace(".", "", 1).isdigit()
    if has_header:
        frame = pd.read_csv(io.BytesIO(payload))
        frame.columns = _normalize_header(frame.columns)
    else:
        frame = pd.read_csv(io.BytesIO(payload), header=None)
        if frame.shape[1] != len(COINM_COLUMNS):
            raise ValueError(f"Expected 12 COIN-M columns, got {frame.shape[1]}")
        frame.columns = COINM_COLUMNS

    result, info = validate_coinm_frame(frame, expected_day, require_full_day=True)
    info.update({
        "source_zip": path.name,
        "source_zip_bytes": len(raw_zip),
        "source_zip_sha256": hashlib.sha256(raw_zip).hexdigest(),
        "csv_member": members[0],
        "header_present": has_header,
        "zip_crc": "PASS",
    })
    result.attrs.update(info)
    return result, info

def coinm_inverse_pnl_base_asset(entry_price: float, exit_price: float,
                                 contracts: float, contract_multiplier_usd: float,
                                 direction: int) -> float:
    """Gross COIN-M inverse PnL in base asset; fees/funding are deliberately excluded.

    Binance formula: direction * contracts * contract_multiplier_usd *
    (1 / entry_price - 1 / exit_price). Contract multiplier must come from
    the symbol's contract specifications; it is never inferred here.
    """
    values = (entry_price, exit_price, contracts, contract_multiplier_usd)
    if not all(np.isfinite(values)):
        raise ValueError("COIN-M PnL inputs must be finite")
    if entry_price <= 0 or exit_price <= 0 or contracts <= 0 or contract_multiplier_usd <= 0:
        raise ValueError("Prices, contracts and contract multiplier must be positive")
    if direction not in (-1, 1):
        raise ValueError("direction must be +1 (long) or -1 (short)")
    return float(direction * contracts * contract_multiplier_usd *
                 (1.0 / entry_price - 1.0 / exit_price))

#!/usr/bin/env python3
"""Shared multi-market storage, validation and safety helpers.

Scope: storage layout, disk preflight, no-clobber publishing, manifests,
checkpoints, UTC timeframe boundaries, market configuration, and separate
Binance Spot / USD-M Futures / COIN-M Futures kline parsing.

This module never downloads data. It only audits local state and provides
building blocks for resumable extraction scripts.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
import stat
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

TIMEFRAMES = ["M1", "M5", "M15", "M30", "H1", "H4", "D1", "W1", "MN1"]
HEADROOM_RATIO = 0.30

# Each layer is a separate directory so raw, validated, processed and temporary
# files cannot overwrite each other.
STORAGE_LAYERS = {
    "raw_incoming": "raw/incoming",
    "immutable_raw": "raw/immutable",
    "validated_raw": "raw/validated",
    "processed": "processed",
    "quality_control": "quality_control",
    "manifests": "manifests",
    "checkpoints": "checkpoints",
    "backtest_inputs": "backtest_inputs",
    "backtest_results": "backtest_results",
    "tmp": "tmp",
}

# Official/verified source facts used for capacity planning and config checks.
# "status" describes what is proven; it is never a claim of backtest readiness.
MARKETS: dict[str, dict[str, Any]] = {
    "XAUUSD": {
        "market": "metals_otc",
        "display_symbol": "XAUUSD",
        "provider": "Dukascopy via dukascopy-node@1.52.0",
        "provider_instrument_id": "xauusd",
        "instrument_type": "spot_otc",
        "price_sides": ["BID", "ASK"],
        "timeframes": TIMEFRAMES,
        "timezone": "UTC",
        "coverage_start": "2003-05",
        "coverage_end": "2026-11",
        "license": "provider_terms_review_required",
        "status": "existing_archive_preserved_NEEDS_REVIEW",
        "archive_policy": "47-private-kaggle-parts",
    },
    "CRYPTO": {
        "market": "crypto",
        "display_symbol": "12 core USDT pairs",
        "provider": "Binance Vision public archive",
        "provider_instrument_id": "spot,um_futures,cm_futures",
        "instrument_type": "spot_and_futures_separate",
        "price_sides": ["TRADE"],
        "timeframes": TIMEFRAMES,
        "timezone": "UTC",
        "coverage_start": "2017-09",
        "coverage_end": "2026-11",
        "license": "CC BY-NC-SA 4.0 (non-commercial; keep raw private)",
        "status": "nov2026_verified_full_history_blocked",
        "verified_dataset": "crypto/processed/*_2026-11.parquet (108 files)",
    },
    "EURUSD": {
        "market": "fx_otc",
        "display_symbol": "EURUSD",
        "provider": "Dukascopy via dukascopy-node@1.52.0",
        "provider_instrument_id": "eurusd",
        "instrument_type": "spot_fx",
        "price_sides": ["BID", "ASK"],
        "timeframes": TIMEFRAMES,
        "timezone": "UTC",
        "coverage_start": "2003-05",
        "coverage_end": "2026-11",
        "license": "provider_terms_review_required",
        "status": "source_identified_no_extraction",
    },
    "DOW_JONES": {
        "market": "equity_index",
        "display_symbol": "US30 / YM / DJIA",
        "provider": "Dukascopy usa30idxusd (CFD proxy)",
        "provider_candidates": [
            "Dukascopy usa30idxusd CFD proxy (M1 from 2013-09-30, unverified)",
            "FirstRate Data YM continuous futures (paid, M1 from 2008)",
            "CME Group DataMine YM (paid, entitlement)",
            "S&P Dow Jones Indices DJIA (licensed, M1 offering unverified)",
        ],
        "provider_instrument_id": "usa30idxusd",
        "instrument_type": "cfd_proxy_or_futures_or_cash_index",
        "price_sides": ["BID", "ASK"],
        "timeframes": TIMEFRAMES,
        "timezone": "UTC",
        "coverage_start": "2013-09",
        "coverage_end": "2026-11",
        "license": "user_decision_required",
        "status": "user_decision_required_instrument_and_source",
    },
    "NASDAQ": {
        "market": "equity_index",
        "display_symbol": "US100 / NQ / NDX / IXIC",
        "provider": "Dukascopy usatechidxusd (CFD proxy)",
        "provider_candidates": [
            "Dukascopy usatechidxusd CFD proxy (M1 from 2011, unverified)",
            "FirstRate Data NQ continuous futures (paid, M1 from 2008)",
            "CME Group DataMine NQ (paid, entitlement)",
            "Nasdaq official index data (paid/licensed, M1 offering unverified)",
        ],
        "provider_instrument_id": "usatechidxusd",
        "instrument_type": "cfd_proxy_or_futures_or_cash_index",
        "price_sides": ["BID", "ASK"],
        "timeframes": TIMEFRAMES,
        "timezone": "UTC",
        "coverage_start": "2011-01",
        "coverage_end": "2026-11",
        "license": "user_decision_required",
        "status": "user_decision_required_instrument_and_source",
    },
}

REQUIRED_MARKET_KEYS = (
    "market",
    "display_symbol",
    "provider",
    "instrument_type",
    "timeframes",
    "timezone",
    "coverage_start",
    "coverage_end",
    "license",
    "status",
)


# --------------------------------------------------------------------------
# Hashing and layout
# --------------------------------------------------------------------------
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | os.PathLike[str], chunk_size: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_layout(root: str | os.PathLike[str]) -> dict[str, str]:
    """Create and return the separated storage layers under *root*."""
    root_path = Path(root)
    paths: dict[str, str] = {}
    for name, rel in STORAGE_LAYERS.items():
        target = root_path / rel
        target.mkdir(parents=True, exist_ok=True)
        paths[name] = str(target)
    return paths


# --------------------------------------------------------------------------
# Disk preflight and capacity planning
# --------------------------------------------------------------------------
def disk_stats(path: str | os.PathLike[str]) -> dict[str, Any]:
    st = os.statvfs(path)
    total = st.f_blocks * st.f_frsize
    free = st.f_bavail * st.f_frsize
    used = total - free
    return {
        "path": str(path),
        "total_bytes": total,
        "free_bytes": free,
        "used_bytes": used,
        "total_gib": round(total / (1024**3), 3),
        "free_gib": round(free / (1024**3), 3),
        "used_gib": round(used / (1024**3), 3),
        "inodes_total": st.f_files,
        "inodes_free": st.f_ffree,
        "filesystem_type": "9p" if st.f_bsize else "unknown",
    }


def disk_preflight(
    path: str | os.PathLike[str],
    required_bytes: int,
    headroom_ratio: float = HEADROOM_RATIO,
) -> dict[str, Any]:
    """Return a fail-closed preflight decision.

    ``required_bytes`` is the raw payload. The workload is allowed to start only
    when free space also covers ``headroom_ratio`` of the payload.
    """
    if required_bytes < 0:
        raise ValueError("required_bytes must be non-negative")
    stats = disk_stats(path)
    required_with_headroom = math.ceil(required_bytes * (1.0 + headroom_ratio))
    margin = stats["free_bytes"] - required_bytes
    return {
        "path": str(path),
        "required_bytes": required_bytes,
        "headroom_ratio": headroom_ratio,
        "required_with_headroom_bytes": required_with_headroom,
        "free_bytes": stats["free_bytes"],
        "margin_bytes": margin,
        "headroom_ok": stats["free_bytes"] >= required_with_headroom,
        "ok": stats["free_bytes"] >= required_with_headroom,
    }


def plan_capacity(
    workloads: Iterable[dict[str, Any]],
    headroom_ratio: float = HEADROOM_RATIO,
) -> dict[str, Any]:
    """Sum measured workloads and apply the safety headroom."""
    rows = []
    total = 0
    for item in workloads:
        units = int(item["units"])
        per_unit = int(item["bytes_per_unit"])
        subtotal = units * per_unit
        total += subtotal
        rows.append(
            {
                "name": item["name"],
                "units": units,
                "bytes_per_unit": per_unit,
                "total_bytes": subtotal,
                "total_gib": round(subtotal / (1024**3), 3),
            }
        )
    safe = math.ceil(total * (1.0 + headroom_ratio))
    return {
        "workloads": rows,
        "total_bytes": total,
        "total_gib": round(total / (1024**3), 3),
        "headroom_ratio": headroom_ratio,
        "safe_required_bytes": safe,
        "safe_required_gib": round(safe / (1024**3), 3),
    }


# --------------------------------------------------------------------------
# Atomic / exclusive publishing and no-overwrite rules
# --------------------------------------------------------------------------
class ConflictError(RuntimeError):
    """Raised when a destination exists with different verified bytes."""


def is_healthy(
    path: str | os.PathLike[str],
    expected_sha256: str | None = None,
    expected_size: int | None = None,
) -> bool:
    p = Path(path)
    if not p.is_file():
        return False
    if expected_size is not None and p.stat().st_size != expected_size:
        return False
    if expected_sha256 is not None and sha256_file(p) != expected_sha256:
        return False
    if expected_sha256 is None and p.stat().st_size == 0:
        return False
    return True


def publish_exclusive(
    src: str | os.PathLike[str],
    dest: str | os.PathLike[str],
    expected_sha256: str | None = None,
) -> str:
    """Publish *src* to *dest* without ever overwriting verified bytes.

    - Existing healthy destination with the same SHA-256: skipped.
    - Existing destination with different bytes: ConflictError, left untouched.
    - New destination: created exclusively (O_EXCL), copied, fsync'd and checked.
      An interrupted copy stays on disk for diagnosis and is never overwritten.
    Returns ``"skipped_existing_verified"`` or ``"published"``.
    """
    src_path, dest_path = Path(src), Path(dest)
    if not src_path.is_file():
        raise FileNotFoundError(src_path)
    src_sha = expected_sha256 or sha256_file(src_path)
    src_size = src_path.stat().st_size

    if dest_path.exists():
        if dest_path.is_file() and is_healthy(dest_path, src_sha, src_size):
            return "skipped_existing_verified"
        raise ConflictError(f"destination exists with different bytes: {dest_path}")

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    try:
        fd = os.open(dest_path, flags, 0o644)
    except FileExistsError as exc:
        raise ConflictError(f"destination appeared during publish: {dest_path}") from exc
    try:
        with os.fdopen(fd, "wb") as out, src_path.open("rb") as inp:
            for chunk in iter(lambda: inp.read(1 << 20), b""):
                out.write(chunk)
            out.flush()
            os.fsync(out.fileno())
    except Exception:
        # Keep the partial file for diagnosis; never delete or silently overwrite.
        raise
    if sha256_file(dest_path) != src_sha or dest_path.stat().st_size != src_size:
        raise ConflictError(f"post-copy verification failed; partial kept: {dest_path}")
    return "published"


def atomic_write_bytes(dest: str | os.PathLike[str], data: bytes) -> None:
    """Write small metadata files atomically (temp file + rename)."""
    dest_path = Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=dest_path.parent, prefix=f".{dest_path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, dest_path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def atomic_write_json(dest: str | os.PathLike[str], payload: Any) -> None:
    atomic_write_bytes(dest, (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


# --------------------------------------------------------------------------
# Manifests, checkpoints and resume planning
# --------------------------------------------------------------------------
def manifest_entry(
    path: str | os.PathLike[str],
    root: str | os.PathLike[str] | None = None,
    **meta: Any,
) -> dict[str, Any]:
    p = Path(path)
    rel = str(p.relative_to(root)) if root is not None else str(p)
    entry = {
        "path": rel,
        "size_bytes": p.stat().st_size,
        "sha256": sha256_file(p),
    }
    entry.update(meta)
    return entry


def build_manifest(entries: Iterable[dict[str, Any]], **meta: Any) -> dict[str, Any]:
    items = list(entries)
    manifest: dict[str, Any] = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "file_count": len(items),
        "total_bytes": sum(int(e["size_bytes"]) for e in items),
        "files": items,
    }
    manifest.update(meta)
    return manifest


def verify_manifest(
    manifest: dict[str, Any],
    root: str | os.PathLike[str] | None = None,
) -> dict[str, Any]:
    root_path = Path(root) if root is not None else Path(".")
    checked = 0
    missing: list[str] = []
    mismatches: list[str] = []
    for entry in manifest.get("files", []):
        p = root_path / entry["path"]
        checked += 1
        if not p.is_file():
            missing.append(entry["path"])
            continue
        if p.stat().st_size != int(entry["size_bytes"]):
            mismatches.append(entry["path"])
        elif sha256_file(p) != entry["sha256"]:
            mismatches.append(entry["path"])
    return {
        "ok": checked > 0 and not missing and not mismatches,
        "checked": checked,
        "missing": missing,
        "mismatches": mismatches,
        "hash_mismatch_count": len(mismatches),
    }


def load_checkpoint(path: str | os.PathLike[str]) -> dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        return {"batches_done": [], "files": {}, "updated_utc": None}
    data = json.loads(p.read_text(encoding="utf-8"))
    data.setdefault("batches_done", [])
    data.setdefault("files", {})
    return data


def save_checkpoint(path: str | os.PathLike[str], checkpoint: dict[str, Any]) -> None:
    payload = dict(checkpoint)
    payload["updated_utc"] = datetime.now(timezone.utc).isoformat()
    atomic_write_json(path, payload)


def plan_resume(items: Iterable[dict[str, Any]]) -> dict[str, list[str]]:
    """Split work into already-healthy (skip) and still-needed (fetch)."""
    skip: list[str] = []
    fetch: list[str] = []
    for item in items:
        item_id = str(item["id"])
        healthy = is_healthy(
            item["path"],
            expected_sha256=item.get("sha256"),
            expected_size=item.get("size"),
        )
        (skip if healthy else fetch).append(item_id)
    return {"skip": skip, "fetch": fetch}


# --------------------------------------------------------------------------
# UTC timeframe boundaries
# --------------------------------------------------------------------------
_TF_FLOORS = {
    "M1": "1min",
    "M5": "5min",
    "M15": "15min",
    "M30": "30min",
    "H1": "1h",
    "H4": "4h",
    "D1": "1D",
}


def _to_utc(ts: Any) -> pd.Timestamp:
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        return t.tz_localize("UTC")
    return t.tz_convert("UTC")


def tf_bucket_start(ts: Any, timeframe: str) -> pd.Timestamp:
    """Return the UTC start of the bucket that contains *ts*."""
    t = _to_utc(ts)
    if timeframe in _TF_FLOORS:
        return t.floor(_TF_FLOORS[timeframe])
    if timeframe == "W1":
        # Monday-anchored UTC week.
        start = t - pd.Timedelta(days=t.dayofweek)
        return start.floor("1D")
    if timeframe == "MN1":
        return t.to_period("M").start_time.tz_localize("UTC")
    raise ValueError(f"unknown timeframe: {timeframe}")


def tf_close_time(open_ts: Any, timeframe: str) -> pd.Timestamp:
    """Return the last microsecond of the bucket starting at *open_ts*."""
    start = tf_bucket_start(open_ts, timeframe)
    if timeframe == "MN1":
        nxt = (start + pd.offsets.MonthBegin(1)).tz_localize("UTC") if (start + pd.offsets.MonthBegin(1)).tzinfo is None else (start + pd.offsets.MonthBegin(1)).tz_convert("UTC")
    elif timeframe == "W1":
        nxt = start + pd.Timedelta(days=7)
    elif timeframe in _TF_FLOORS:
        nxt = start + _offset_for(timeframe)
    else:
        raise ValueError(f"unknown timeframe: {timeframe}")
    return nxt - pd.Timedelta(microseconds=1)


def _offset_for(timeframe: str) -> pd.Timedelta:
    return {
        "M1": pd.Timedelta(minutes=1),
        "M5": pd.Timedelta(minutes=5),
        "M15": pd.Timedelta(minutes=15),
        "M30": pd.Timedelta(minutes=30),
        "H1": pd.Timedelta(hours=1),
        "H4": pd.Timedelta(hours=4),
        "D1": pd.Timedelta(days=1),
    }[timeframe]


def validate_timeframe_frame(df: pd.DataFrame, timeframe: str) -> dict[str, Any]:
    """Validate UTC boundary alignment for an OHLCV frame."""
    errors: list[str] = []
    required = {"open_time", "open", "high", "low", "close", "volume"}
    missing = sorted(required - set(df.columns))
    if missing:
        return {"timeframe": timeframe, "ok": False, "errors": [f"missing columns: {missing}"]}
    if len(df) == 0:
        return {"timeframe": timeframe, "ok": False, "errors": ["empty frame"]}
    times = df["open_time"]
    if not pd.api.types.is_datetime64_any_dtype(times):
        times = pd.to_datetime(times, utc=True)
    if getattr(times.dt, "tz", None) is None:
        errors.append("open_time is not timezone-aware UTC")
    else:
        times = times.dt.tz_convert("UTC")
    if not times.is_monotonic_increasing:
        errors.append("open_time not sorted ascending")
    dups = int(times.duplicated().sum())
    if dups:
        errors.append(f"duplicate open_time: {dups}")
    bad_start = [t for t in times if tf_bucket_start(t, timeframe) != t]
    if bad_start:
        errors.append(f"open_time not aligned to {timeframe} UTC bucket: {len(bad_start)}")
    if "close_time" in df.columns:
        closes = pd.to_datetime(df["close_time"], utc=True)
        # Millisecond-precision sources store 59.999000 for a minute end; accept
        # up to 999 microseconds below the exact microsecond end of the bucket.
        bad_close = []
        for t, c in zip(times, closes):
            gap = tf_close_time(t, timeframe) - c
            if not (pd.Timedelta(0) <= gap <= pd.Timedelta(microseconds=999)):
                bad_close.append(t)
        if bad_close:
            errors.append(f"close_time mismatch: {len(bad_close)}")
    ohlc_ok = (
        (df["high"] >= df["low"])
        & (df["high"] >= df["open"])
        & (df["high"] >= df["close"])
        & (df["low"] <= df["open"])
        & (df["low"] <= df["close"])
    ).all()
    if not bool(ohlc_ok):
        errors.append("OHLC invariant violation")
    if bool((df["volume"] < 0).any()):
        errors.append("negative volume")
    return {"timeframe": timeframe, "ok": not errors, "errors": errors, "rows": int(len(df))}


# --------------------------------------------------------------------------
# Multi-market configuration checks
# --------------------------------------------------------------------------
def validate_market_config(config: dict[str, dict[str, Any]] | None = None) -> list[str]:
    cfg = config if config is not None else MARKETS
    errors: list[str] = []
    for name, item in cfg.items():
        for key in REQUIRED_MARKET_KEYS:
            if key not in item or item[key] in (None, "", []):
                errors.append(f"{name}: missing {key}")
        if "timeframes" in item and item["timeframes"] != TIMEFRAMES:
            errors.append(f"{name}: timeframes must be {TIMEFRAMES}")
        if "timezone" in item and item["timezone"] != "UTC":
            errors.append(f"{name}: timezone must be UTC")
    return errors


# --------------------------------------------------------------------------
# Binance kline parsers (Spot / USD-M / COIN-M kept separate)
# --------------------------------------------------------------------------
SPOT_COLUMNS = [
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "close_time",
    "quote_volume",
    "trades",
    "taker_buy_base",
    "taker_buy_quote",
    "ignore",
]
FUTURES_ALIASES = {
    "open_time": "open_time",
    "open": "open",
    "high": "high",
    "low": "low",
    "close": "close",
    "volume": "volume",
    "close_time": "close_time",
    "quote_volume": "quote_volume",
    "count": "trades",
    "taker_buy_volume": "taker_buy_base",
    "taker_buy_quote_volume": "taker_buy_quote",
}
_NUMERIC = ["open", "high", "low", "close", "volume", "quote_volume", "taker_buy_base", "taker_buy_quote"]
_TIMESTAMP_UNIT_THRESHOLD = 10**14  # ms ~1.7e12, us ~1.7e15


def detect_timestamp_unit(values: pd.Series) -> str:
    """Detect milliseconds vs microseconds from observed integer values."""
    numeric = pd.to_numeric(values, errors="coerce").dropna()
    if numeric.empty:
        raise ValueError("cannot detect timestamp unit from empty data")
    return "ms" if int(numeric.max()) < _TIMESTAMP_UNIT_THRESHOLD else "us"


def _read_kline_table(raw: bytes, market: str) -> pd.DataFrame:
    first_line = raw.decode("utf-8", errors="replace").splitlines()[0]
    first_field = first_line.split(",")[0].strip().lstrip("\ufeff")
    has_header = not first_field.replace(".", "", 1).lstrip("-").isdigit()
    if market == "spot":
        # Binance Spot archive is headerless with 12 positional columns. A header
        # is tolerated only by skipping it positionally; do not guess aliases.
        skip = 1 if has_header else 0
        df = pd.read_csv(io.BytesIO(raw), header=None, skiprows=skip)
        if df.shape[1] < 12:
            raise ValueError(f"spot file has {df.shape[1]} columns, expected 12")
        df = df.iloc[:, :12]
        df.columns = SPOT_COLUMNS
    elif market == "um_futures":
        if has_header:
            df = pd.read_csv(io.BytesIO(raw))
            df.columns = [c.strip() for c in df.columns]
            df = df.rename(columns=FUTURES_ALIASES)
            missing = [c for c in SPOT_COLUMNS if c not in df.columns and c != "ignore"]
            if missing:
                raise ValueError(f"um_futures header missing fields: {missing}")
            df["ignore"] = 0
        else:
            df = pd.read_csv(io.BytesIO(raw), header=None)
            if df.shape[1] < 11:
                raise ValueError(f"um_futures headerless file has {df.shape[1]} columns")
            df = df.iloc[:, :12]
            df.columns = SPOT_COLUMNS
    elif market == "cm_futures":
        raise NotImplementedError(
            "COIN-M futures schema is distinct and not implemented; do not parse it with Spot or USD-M logic"
        )
    else:
        raise ValueError(f"unknown Binance market: {market}")
    return df


def parse_binance_kline_csv(raw: bytes, market: str) -> dict[str, Any]:
    """Parse and validate one Binance Vision daily 2020-11 style kline CSV.

    Returns ``{"dataframe": df, "timestamp_unit": "ms"|"us", "checks": ...}``.
    Raises ValueError on schema or integrity failure. Spot and Futures use
    separate code paths; COIN-M is explicitly rejected until its schema exists.
    """
    df = _read_kline_table(raw, market)
    if len(df) == 0:
        raise ValueError("empty kline file")
    raw_open = pd.to_numeric(df["open_time"], errors="raise")
    raw_close = pd.to_numeric(df["close_time"], errors="raise")
    unit = detect_timestamp_unit(raw_open)
    expected_delta = 59_999 if unit == "ms" else 59_999_999
    if not ((raw_close - raw_open) == expected_delta).all():
        raise ValueError("close_time - open_time is not exactly 59,999 ms / 59,999,999 us")
    if not ((raw_open.round() == raw_open).all() and (raw_close.round() == raw_close).all()):
        raise ValueError("timestamps must be integers")
    trades = pd.to_numeric(df["trades"], errors="raise")
    if not (trades.round() == trades).all():
        raise ValueError("trade count must be an integer")
    for col in _NUMERIC:
        values = pd.to_numeric(df[col], errors="raise").astype("float64")
        if not values.map(math.isfinite).all():
            raise ValueError(f"non-finite values in {col}")
        df[col] = values
    if bool((df[["open", "high", "low", "close"]] <= 0).any().any()):
        raise ValueError("non-positive prices")
    ohlc_ok = (
        (df["high"] >= df["low"])
        & (df["high"] >= df["open"])
        & (df["high"] >= df["close"])
        & (df["low"] <= df["open"])
        & (df["low"] <= df["close"])
    ).all()
    if not bool(ohlc_ok):
        raise ValueError("OHLC invariant violation")
    if bool((df["volume"] < 0).any()) or bool((df["quote_volume"] < 0).any()):
        raise ValueError("negative volume")
    tol = 1e-6
    if bool((df["taker_buy_base"] > df["volume"] * (1 + tol) + tol).any()):
        raise ValueError("taker_buy_base exceeds volume")
    if bool((df["taker_buy_quote"] > df["quote_volume"] * (1 + tol) + tol).any()):
        raise ValueError("taker_buy_quote exceeds quote_volume")

    unit_arg = "ms" if unit == "ms" else "us"
    open_dt = pd.to_datetime(raw_open, unit=unit_arg, utc=True)
    close_dt = pd.to_datetime(raw_close, unit=unit_arg, utc=True)
    if not open_dt.is_monotonic_increasing:
        raise ValueError("open_time not sorted ascending")
    if int(open_dt.duplicated().sum()) != 0:
        raise ValueError("duplicate open_time")

    out = pd.DataFrame(
        {
            "open_time": open_dt,
            "open": df["open"],
            "high": df["high"],
            "low": df["low"],
            "close": df["close"],
            "volume": df["volume"],
            "close_time": close_dt,
            "quote_volume": df["quote_volume"],
            "trades": trades.astype("int64"),
            "taker_buy_base": df["taker_buy_base"],
            "taker_buy_quote": df["taker_buy_quote"],
        }
    )
    checks = validate_timeframe_frame(out, "M1")
    if not checks["ok"]:
        raise ValueError(f"M1 boundary checks failed: {checks['errors']}")
    return {
        "dataframe": out,
        "timestamp_unit": unit,
        "market": market,
        "rows": int(len(out)),
        "checks": checks,
    }

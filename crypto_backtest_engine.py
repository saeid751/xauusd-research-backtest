"""Deterministic, local-only Binance Kline loader and EMA research baseline.

This is an engineering QA harness, not a production trading simulator.
Signals are calculated on completed closes and executed at the next bar open.
Costs are explicit round-trip fee + slippage assumptions; funding, borrow,
liquidation, market impact and exchange-specific execution are not modeled.
"""
from __future__ import annotations

import hashlib
import io
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

CANONICAL = [
    "open_time", "open", "high", "low", "close", "volume", "close_time",
    "quote_asset_volume", "number_of_trades",
    "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume", "ignore",
]
ALIASES = {
    "quote_volume": "quote_asset_volume",
    "count": "number_of_trades",
    "taker_buy_volume": "taker_buy_base_asset_volume",
    "taker_buy_quote_volume": "taker_buy_quote_asset_volume",
}
PRICE_COLS = ["open", "high", "low", "close"]
VOLUME_COLS = ["volume", "quote_asset_volume",
               "taker_buy_base_asset_volume", "taker_buy_quote_asset_volume"]


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_binance_zip(path: str | Path, market: str, expected_day: str | None = None) -> pd.DataFrame:
    """Load and strictly validate one Binance daily 1m ZIP without network access."""
    if market not in {"spot", "um_futures", "cm_futures"}:
        raise ValueError(f"Unsupported market for this engine: {market}")
    path = Path(path)
    if market == "cm_futures":
        if expected_day is None:
            match = re.search(r"-(\d{4}-\d{2}-\d{2})\.zip$", path.name)
            if not match:
                raise ValueError(f"Cannot infer UTC day from filename: {path.name}")
            expected_day = match.group(1)
        from scripts.crypto.coinm_kline_validation import load_coinm_zip
        coinm_frame, coinm_info = load_coinm_zip(path, expected_day)
        coinm_frame = coinm_frame.drop(columns=["open_time", "close_time", "ignore"])
        coinm_frame.attrs.update({
            "market": "cm_futures",
            "timestamp_unit": "ms",
            "source_file": path.name,
            "source_sha256": sha256_file(path),
            "coinm_info": coinm_info,
        })
        return coinm_frame

    with zipfile.ZipFile(path) as zf:
        if zf.testzip() is not None:
            raise ValueError(f"ZIP CRC failure: {path}")
        members = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if len(members) != 1:
            raise ValueError(f"Expected one CSV member, found {len(members)}: {path}")
        raw_bytes = zf.read(members[0])

    first = raw_bytes.splitlines()[0].decode("utf-8-sig").strip().lower()
    has_header = first.startswith("open_time") or first.startswith("open time")
    frame = pd.read_csv(io.BytesIO(raw_bytes), header=0 if has_header else None)
    if has_header:
        frame.columns = [str(c).strip().lower().replace(" ", "_") for c in frame.columns]
        frame = frame.rename(columns=ALIASES)
        missing_cols = sorted(set(CANONICAL) - set(frame.columns))
        if missing_cols:
            raise ValueError(f"Missing canonical columns {missing_cols} in {path}")
        frame = frame[CANONICAL]
    else:
        if frame.shape[1] != 12:
            raise ValueError(f"Expected 12 headerless columns, got {frame.shape[1]} in {path}")
        frame.columns = CANONICAL

    for col in CANONICAL:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    if frame.empty or frame[CANONICAL].isna().any().any():
        raise ValueError(f"Empty or non-numeric rows in {path}")
    if not np.isfinite(frame[CANONICAL].to_numpy(dtype="float64")).all():
        raise ValueError(f"Non-finite values in {path}")
    for col in ("open_time", "close_time", "number_of_trades"):
        if (frame[col] % 1 != 0).any():
            raise ValueError(f"Non-integer {col} in {path}")

    # Detect actual timestamp precision from the data, not a hard-coded date boundary.
    unit = "us" if float(frame["open_time"].median()) > 1e14 else "ms"
    ts = pd.to_datetime(frame["open_time"], unit=unit, utc=True, errors="coerce")
    if ts.isna().any() or ts.duplicated().any() or not ts.is_monotonic_increasing:
        raise ValueError(f"Invalid, duplicate or unordered timestamps in {path}")
    if (ts != ts.dt.floor("min")).any():
        raise ValueError(f"Non-minute-aligned timestamps in {path}")
    if expected_day is None:
        match = re.search(r"-(\d{4}-\d{2}-\d{2})\.zip$", path.name)
        if not match:
            raise ValueError(f"Cannot infer UTC day from filename: {path.name}")
        expected_day = match.group(1)
    day = pd.Timestamp(expected_day, tz="UTC")
    expected_index = pd.date_range(day, day + pd.Timedelta(days=1),
                                   freq="min", inclusive="left")
    if len(ts) != 1440 or not pd.DatetimeIndex(ts).equals(expected_index):
        missing = len(expected_index.difference(pd.DatetimeIndex(ts)))
        raise ValueError(f"Daily coverage failure in {path}: rows={len(ts)}, missing={missing}")

    prices = frame[PRICE_COLS]
    invalid = (
        (prices["high"] < prices[["open", "close", "low"]].max(axis=1))
        | (prices["low"] > prices[["open", "close", "high"]].min(axis=1))
        | (prices["high"] < prices["low"])
        | (prices <= 0).any(axis=1)
    )
    if invalid.any():
        raise ValueError(f"OHLC invariant failures: {int(invalid.sum())} in {path}")
    if (frame[VOLUME_COLS] < 0).any().any():
        raise ValueError(f"Negative volume in {path}")
    delta = frame["close_time"] - frame["open_time"]
    expected_delta = 60_000_000 - 1 if unit == "us" else 60_000 - 1
    if not delta.eq(expected_delta).all():
        raise ValueError(f"Incorrect 1m close_time interval in {path}")

    frame.index = pd.DatetimeIndex(ts, name="timestamp")
    frame.index = frame.index.tz_convert("UTC")
    frame = frame.drop(columns=["open_time", "close_time", "ignore"])
    frame.attrs.update({"market": market, "timestamp_unit": unit,
                        "source_file": path.name, "source_sha256": sha256_file(path)})
    return frame


def resample_ohlcv(frame: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Aggregate Spot/USD-M 1m candles into left-labeled UTC OHLCV bars."""
    if frame.attrs.get("market") == "cm_futures":
        raise NotImplementedError("Use resample_coinm_ohlcv; COIN-M volume fields are not quote-volume fields")
    if not isinstance(frame.index, pd.DatetimeIndex) or frame.index.tz is None:
        raise ValueError("Input must have a timezone-aware DatetimeIndex")
    agg = {
        "open": "first", "high": "max", "low": "min", "close": "last",
        "volume": "sum", "quote_asset_volume": "sum",
        "number_of_trades": "sum",
        "taker_buy_base_asset_volume": "sum",
        "taker_buy_quote_asset_volume": "sum",
    }
    out = frame.resample(rule, label="left", closed="left", origin="start_day").agg(agg)
    out = out.dropna(subset=["open", "high", "low", "close"])
    return out


def resample_coinm_ohlcv(frame: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Resample COIN-M candles without relabeling contracts/base volume as quote volume."""
    if frame.attrs.get("market") != "cm_futures":
        raise ValueError("Input must be a frame loaded as market='cm_futures'")
    if not isinstance(frame.index, pd.DatetimeIndex) or frame.index.tz is None:
        raise ValueError("Input must have a timezone-aware DatetimeIndex")
    agg = {
        "open": "first", "high": "max", "low": "min", "close": "last",
        "volume_contracts": "sum", "base_asset_volume": "sum",
        "number_of_trades": "sum",
        "taker_buy_volume_contracts": "sum",
        "taker_buy_base_asset_volume": "sum",
    }
    out = frame.resample(rule, label="left", closed="left", origin="start_day").agg(agg)
    out = out.dropna(subset=["open", "high", "low", "close"])
    out.attrs.update(frame.attrs)
    return out


def ema_crossover_backtest(
    bars: pd.DataFrame,
    fast: int = 9,
    slow: int = 21,
    fee_bps_per_side: float = 4.0,
    slippage_bps_per_side: float = 2.0,
    allow_short: bool = False,
) -> dict:
    """EMA cross, close-confirmed and next-open executed; non-overlapping trades."""
    if bars.attrs.get("market") == "cm_futures":
        raise NotImplementedError(
            "COIN-M requires inverse-contract PnL, contract multiplier and settlement-asset accounting"
        )
    if fast < 1 or slow <= fast:
        raise ValueError("Require 1 <= fast < slow")
    if fee_bps_per_side < 0 or slippage_bps_per_side < 0:
        raise ValueError("Costs cannot be negative")
    if len(bars) < slow + 2:
        raise ValueError("Not enough bars for warm-up and execution")
    if not bars.index.is_monotonic_increasing or bars.index.has_duplicates:
        raise ValueError("Bars must be strictly ordered with unique timestamps")
    if (bars["open"] <= 0).any() or not np.isfinite(bars[["open", "close"]]).all().all():
        raise ValueError("Invalid prices")

    close = bars["close"].astype(float)
    fast_ema = close.ewm(span=fast, adjust=False, min_periods=fast).mean()
    slow_ema = close.ewm(span=slow, adjust=False, min_periods=slow).mean()
    raw_signal = pd.Series(0, index=bars.index, dtype=int)
    valid = fast_ema.notna() & slow_ema.notna()
    raw_signal.loc[valid & (fast_ema > slow_ema)] = 1
    if allow_short:
        raw_signal.loc[valid & (fast_ema < slow_ema)] = -1
    # Crucial anti-lookahead: a close signal only becomes a position next bar.
    position = raw_signal.shift(1).fillna(0).astype(int).to_numpy()

    per_side_cost = (fee_bps_per_side + slippage_bps_per_side) / 10_000.0
    trades = []
    i = 0
    n = len(bars)
    opens = bars["open"].to_numpy(dtype=float)
    closes = bars["close"].to_numpy(dtype=float)
    idx = bars.index
    while i < n:
        direction = int(position[i])
        if direction == 0:
            i += 1
            continue
        j = i + 1
        while j < n and int(position[j]) == direction:
            j += 1
        entry = float(opens[i])
        exit_price = float(opens[j]) if j < n else float(closes[-1])
        gross = direction * (exit_price / entry - 1.0)
        net = gross - 2.0 * per_side_cost
        trades.append({
            "direction": "long" if direction > 0 else "short",
            "entry_time": idx[i].isoformat(),
            "exit_time": (idx[j] if j < n else idx[-1]).isoformat(),
            "entry_price": entry, "exit_price": exit_price,
            "gross_return_pct": gross * 100.0,
            "net_return_pct": net * 100.0,
            "bars_held": max(1, j - i),
        })
        i = j

    returns = np.array([t["net_return_pct"] / 100.0 for t in trades], dtype=float)
    equity = np.cumprod(1.0 + returns) if len(returns) else np.array([], dtype=float)
    peak = np.maximum.accumulate(np.r_[1.0, equity]) if len(equity) else np.array([1.0])
    dd = (equity / peak[1:] - 1.0) if len(equity) else np.array([])
    wins = int((returns > 0).sum())
    gross_profit = float(returns[returns > 0].sum())
    gross_loss = float(-returns[returns < 0].sum())
    return {
        "fast": fast, "slow": slow, "allow_short": allow_short,
        "fee_bps_per_side": fee_bps_per_side,
        "slippage_bps_per_side": slippage_bps_per_side,
        "bars": int(n), "trades": len(trades), "wins": wins,
        "win_rate_pct": (wins / len(trades) * 100.0) if trades else 0.0,
        "net_return_pct": ((float(equity[-1]) - 1.0) * 100.0) if len(equity) else 0.0,
        "profit_factor": (gross_profit / gross_loss) if gross_loss > 0 else (float("inf") if gross_profit > 0 else 0.0),
        "max_drawdown_pct": (float(dd.min()) * 100.0) if len(dd) else 0.0,
        "trades_detail": trades,
        "research_warning": "Engineering smoke test only; sample is far too short for edge inference.",
    }

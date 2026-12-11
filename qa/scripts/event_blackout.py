"""Time-zone-safe blackout masks for timestamped US macro/FOMC releases."""
from __future__ import annotations

import numpy as np
import pandas as pd


def event_blackout_mask(index, events: pd.DataFrame, window_minutes: int = 15,
                        include_inferred: bool = True) -> pd.Series:
    """Return True when an index timestamp is within +/- window_minutes of an event.

    The input index must be timezone-aware. Event timestamps are read from the
    event calendar's timestamp_utc column. The default includes historically
    inferred FOMC times; set include_inferred=False for a strict explicit-only
    sensitivity run.
    """
    idx = pd.DatetimeIndex(index)
    if idx.tz is None:
        raise ValueError("input index must be timezone-aware")
    if window_minutes < 0:
        raise ValueError("window_minutes must be non-negative")
    required = {"timestamp_utc", "time_status"}
    if not required.issubset(events.columns):
        raise ValueError(f"events must include {sorted(required)}")

    selected = events
    if not include_inferred:
        selected = events.loc[events["time_status"].str.startswith(
            "EXPLICIT_", na=False
        )]
    if selected.empty:
        return pd.Series(False, index=idx, name="event_blackout")

    event_times = pd.to_datetime(selected["timestamp_utc"], utc=True, errors="raise")
    event_ns = np.sort(event_times.astype("int64").to_numpy())
    index_ns = idx.tz_convert("UTC").asi8
    pos = np.searchsorted(event_ns, index_ns, side="left")
    distance = np.full(len(index_ns), np.iinfo(np.int64).max, dtype=np.int64)
    right = pos < len(event_ns)
    left = pos > 0
    distance[right] = np.minimum(distance[right], np.abs(event_ns[pos[right]] - index_ns[right]))
    distance[left] = np.minimum(distance[left], np.abs(index_ns[left] - event_ns[pos[left] - 1]))
    limit_ns = int(window_minutes * 60 * 1_000_000_000)
    return pd.Series(distance <= limit_ns, index=idx, name="event_blackout")


def apply_event_blackout(trades: pd.DataFrame, events: pd.DataFrame,
                         window_minutes: int = 15,
                         time_column: str = "entry_time",
                         include_inferred: bool = True) -> pd.DataFrame:
    """Return a copy with event_blackout and eligible columns; never mutates trades."""
    if time_column not in trades.columns:
        raise ValueError(f"trades missing {time_column!r}")
    out = trades.copy()
    timestamps = pd.to_datetime(out[time_column], utc=True, errors="raise")
    mask = event_blackout_mask(
        pd.DatetimeIndex(timestamps), events, window_minutes, include_inferred
    ).to_numpy()
    out["event_blackout"] = mask
    out["eligible_after_event_filter"] = ~mask
    return out

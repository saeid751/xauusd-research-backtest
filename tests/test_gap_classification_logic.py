from __future__ import annotations

import pandas as pd

from scripts.classify_xauusd_gaps import scan_gap_minutes


def test_empty_downloaded_hour_counts_every_expected_minute_as_no_tick() -> None:
    hour = pd.Timestamp("2003-08-04T16:00:00Z")
    minutes = pd.DatetimeIndex([hour + pd.Timedelta(minutes=14),
                                hour + pd.Timedelta(minutes=15)])
    have, absent, candles = scan_gap_minutes(
        minutes, {hour: pd.DataFrame()}, "bid", "bid_volume"
    )
    assert have == []
    assert absent == list(minutes)
    assert candles == []


def test_populated_hour_builds_real_minute_ohlc_and_counts_empty_minute() -> None:
    hour = pd.Timestamp("2024-10-09T23:00:00Z")
    minute = hour + pd.Timedelta(minutes=5)
    ticks = pd.DataFrame(
        {
            "bid": [2650.0, 2651.0],
            "ask": [2650.2, 2651.2],
            "bid_volume": [1.0, 2.0],
            "ask_volume": [1.5, 2.5],
        },
        index=pd.DatetimeIndex([
            minute + pd.Timedelta(seconds=5),
            minute + pd.Timedelta(seconds=40),
        ]),
    )
    minutes = pd.DatetimeIndex([minute, minute + pd.Timedelta(minutes=1)])
    have, absent, candles = scan_gap_minutes(
        minutes, {hour: ticks}, "bid", "bid_volume"
    )
    assert have == [minute]
    assert absent == [minute + pd.Timedelta(minutes=1)]
    assert candles == [{
        "open": 2650.0, "high": 2651.0, "low": 2650.0,
        "close": 2651.0, "volume": 3.0, "timestamp": minute,
    }]

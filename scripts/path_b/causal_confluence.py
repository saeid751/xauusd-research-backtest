#!/usr/bin/env python3
"""Freshness-bounded, timestamp-causal M30 -> M5 -> M1 confluence.

breakout_time is the OPEN timestamp of the breakout candle. The event becomes
knowable only at that candle's close (open + timeframe duration). By default,
M30 context expires after 30 minutes and M5 confirmation after 5 minutes.
"""
from __future__ import annotations

import pandas as pd

TF_SECONDS = {"M1": 60, "M5": 300, "M30": 1800}


def build_causal_m30_m5_m1(
    events: pd.DataFrame,
    max_m30_age: str | pd.Timedelta | None = "30min",
    max_m5_age: str | pd.Timedelta | None = "5min",
) -> pd.DataFrame:
    required = {"timeframe", "direction", "split", "breakout_time"}
    missing = required - set(events.columns)
    if missing:
        raise ValueError(f"Missing event columns: {sorted(missing)}")

    m30_tolerance = None if max_m30_age is None else pd.Timedelta(max_m30_age)
    m5_tolerance = None if max_m5_age is None else pd.Timedelta(max_m5_age)
    if (m30_tolerance is not None and m30_tolerance < pd.Timedelta(0)) or (
        m5_tolerance is not None and m5_tolerance < pd.Timedelta(0)
    ):
        raise ValueError("Confluence freshness tolerances must be non-negative")

    e = events.copy().reset_index(drop=True)
    e["breakout_time"] = pd.to_datetime(e["breakout_time"], utc=True, errors="coerce")
    e = e.dropna(subset=["breakout_time"]).copy()
    e = e[e["timeframe"].isin(TF_SECONDS)].copy()
    e = e[e["direction"].isin(["LONG", "SHORT"])].copy()
    if "breakout_found" in e:
        valid_breakout = e["breakout_found"].astype(str).str.lower().isin(
            ["true", "1", "yes"]
        )
        e = e.loc[valid_breakout].copy()
    if "event_id" not in e:
        if "candidate_id" in e:
            e["event_id"] = e["candidate_id"].astype(str) + "::" + e.index.astype(str)
        else:
            e["event_id"] = e.index.astype(str)
    else:
        e["event_id"] = e["event_id"].astype(str)
    if "pattern" not in e:
        e["pattern"] = "UNKNOWN"
    for optional in ("pivot_prices", "atr", "quality_heuristic"):
        if optional not in e:
            e[optional] = pd.NA

    e["known_at"] = e["breakout_time"] + pd.to_timedelta(
        e["timeframe"].map(TF_SECONDS), unit="s"
    )
    base_cols = [
        "split", "direction", "event_id", "pattern", "breakout_time",
        "known_at", "pivot_prices", "atr", "quality_heuristic",
    ]
    m30 = e.loc[e.timeframe.eq("M30"), base_cols].rename(columns={
        "event_id": "m30_event_id", "pattern": "m30_pattern",
        "breakout_time": "m30_breakout_time", "known_at": "m30_known_at",
        "pivot_prices": "m30_pivot_prices", "atr": "m30_atr",
        "quality_heuristic": "m30_quality",
    })
    m5 = e.loc[e.timeframe.eq("M5"), base_cols].rename(columns={
        "event_id": "m5_event_id", "pattern": "m5_pattern",
        "breakout_time": "m5_breakout_time", "known_at": "m5_known_at",
        "pivot_prices": "m5_pivot_prices", "atr": "m5_atr",
        "quality_heuristic": "m5_quality",
    })
    m1 = e.loc[e.timeframe.eq("M1"), base_cols].rename(columns={
        "event_id": "m1_event_id", "pattern": "m1_pattern",
        "breakout_time": "m1_breakout_time", "known_at": "m1_known_at",
        "pivot_prices": "m1_pivot_prices", "atr": "m1_atr",
        "quality_heuristic": "m1_quality",
    })

    output_cols = [
        "split", "direction", "m30_event_id", "m30_pattern",
        "m5_event_id", "m5_pattern", "m1_event_id", "m1_pattern",
        "m30_breakout_time", "m30_known_at", "m5_breakout_time",
        "m5_known_at", "m1_breakout_time", "m1_known_at",
        "m30_age_minutes", "m5_age_minutes", "entry_time",
        "breakout_time", "timeframe", "pivot_prices", "atr",
        "m30_quality", "m5_quality", "m1_quality", "candidate_id",
    ]

    def empty_result():
        return pd.DataFrame(columns=output_cols)

    if m30.empty or m5.empty or m1.empty:
        return empty_result()

    m5_chain = pd.merge_asof(
        m5.sort_values("m5_breakout_time"),
        m30.sort_values("m30_known_at"),
        left_on="m5_breakout_time",
        right_on="m30_known_at",
        by=["split", "direction"],
        direction="backward",
        tolerance=m30_tolerance,
        allow_exact_matches=True,
    ).dropna(subset=["m30_event_id"])
    if m5_chain.empty:
        return empty_result()

    chain = pd.merge_asof(
        m1.sort_values("m1_breakout_time"),
        m5_chain.sort_values("m5_known_at"),
        left_on="m1_breakout_time",
        right_on="m5_known_at",
        by=["split", "direction"],
        direction="backward",
        tolerance=m5_tolerance,
        allow_exact_matches=True,
    ).dropna(subset=["m5_event_id", "m30_event_id"])
    if chain.empty:
        return empty_result()

    chain["m30_age_minutes"] = (
        chain["m5_breakout_time"] - chain["m30_known_at"]
    ).dt.total_seconds() / 60.0
    chain["m5_age_minutes"] = (
        chain["m1_breakout_time"] - chain["m5_known_at"]
    ).dt.total_seconds() / 60.0
    chain["entry_time"] = chain["m1_known_at"]
    chain["breakout_time"] = chain["m1_breakout_time"]
    chain["timeframe"] = "M1"
    chain["pivot_prices"] = chain["m1_pivot_prices"]
    chain["atr"] = chain["m1_atr"]
    chain["candidate_id"] = (
        chain["m30_event_id"].astype(str) + ">" +
        chain["m5_event_id"].astype(str) + ">" +
        chain["m1_event_id"].astype(str)
    )

    if not (chain.m30_known_at <= chain.m5_breakout_time).all():
        raise AssertionError("M30 look-ahead detected")
    if not (chain.m5_known_at <= chain.m1_breakout_time).all():
        raise AssertionError("M5 look-ahead detected")
    if m30_tolerance is not None and not (
        chain.m30_age_minutes <= m30_tolerance.total_seconds() / 60
    ).all():
        raise AssertionError("Stale M30 context survived freshness gate")
    if m5_tolerance is not None and not (
        chain.m5_age_minutes <= m5_tolerance.total_seconds() / 60
    ).all():
        raise AssertionError("Stale M5 confirmation survived freshness gate")
    return chain[output_cols].sort_values("entry_time").reset_index(drop=True)

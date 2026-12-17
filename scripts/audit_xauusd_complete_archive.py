#!/usr/bin/env python3
"""Strict, read-only audit of XAUUSD_COMPLETE_DATA.tar.gz.

This script never modifies the archive or any CSV in it.  It verifies the
archive and manifest, validates every OHLCV row with strict numeric and
geometry rules, verifies exact BID/ASK timestamp and spread alignment, records
pre/post SHA-256 hashes of every raw CSV, measures all timestamp gaps, applies
the documented XAU/USD session model with America/New_York DST and dated
provider-calendar evidence, and writes machine-readable audit results.

Usage:
  python3 scripts/audit_xauusd_complete_archive.py \
    --archive release_assets/xauusd_complete_data/XAUUSD_COMPLETE_DATA.tar.gz \
    --out-dir reports/audits/xauusd_complete_archive_2026-12-17/data
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import sys
import tarfile
import tempfile
import time
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, time as dtime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NEW_YORK = ZoneInfo("America/New_York")
UTC = ZoneInfo("UTC")
EXPECTED_HEADER = b"timestamp,open,high,low,close,volume"
ARCHIVE_ROOT = "XAUUSD_COMPLETE_DATA"
ARCHIVE_NAME = "XAUUSD_COMPLETE_DATA.tar.gz"
FIRST_MONTH = "2003-05"
LAST_MONTH = "2026-11"
COVERAGE_START_UTC = pd.Timestamp("2003-05-05T00:01:00Z")
GOLD_LIVE_LAUNCH_UTC = pd.Timestamp("2011-04-10T22:00:00Z")
LAUNCH_MS = int(GOLD_LIVE_LAUNCH_UTC.value // 1_000_000)
ONE_MINUTE_MS = 60_000
EXPECTED_MONTHS = 283
EXPECTED_FILES = 566
EXPECTED_ROWS_PER_SIDE = 10_364_649
EXPECTED_TOTAL_GAP_RUNS = 1632
EXPECTED_TOTAL_GAP_MINUTES = 2_035_190
EXPECTED_REFERENCE_UNCLASSIFIED_RUNS = 812
EXPECTED_REFERENCE_UNCLASSIFIED_MINUTES = 697_020
EXPECTED_REFERENCE_INCOMPLETE_MONTHS = 127
EXPECTED_REFERENCE_MISSING_EXPECTED_OPEN = 4_885
EXPECTED_REFERENCE_INCOMPLETE_PRELAUNCH_MONTHS = 81
EXPECTED_REFERENCE_INCOMPLETE_TRANSITION_MONTHS = 1
EXPECTED_REFERENCE_INCOMPLETE_LIVE_MONTHS = 45
EXPECTED_REFERENCE_PRELAUNCH_MISSING_MINUTES = 4_183
EXPECTED_REFERENCE_POSTLAUNCH_MISSING_MINUTES = 702
EXPECTED_REFERENCE_POSTLAUNCH_CLOSURE_BOUNDARY_MINUTES = 235
EXPECTED_REFERENCE_POSTLAUNCH_ACTIVE_SESSION_MINUTES = 390
EXPECTED_REFERENCE_POSTLAUNCH_SESSION_END_MINUTES = 77
EXPECTED_REFERENCE_SESSION_END_RUNS = 77
EXPECTED_REFERENCE_SESSION_END_MINUTES = 77
EXPECTED_REFERENCE_APRIL_2011_MISSING_MINUTES = 1
EXPECTED_REFERENCE_APRIL_2011_ACTIVE_SESSION_MINUTES = 1
REGIME_PRE_LAUNCH = "PRE_LAUNCH_UNVERIFIED"
REGIME_TRANSITION = "LAUNCH_TRANSITION"
REGIME_LIVE = "LIVE_MODEL_KNOWN"
LAUNCH_MONTH = "2011-04"
CAUSE_PRE_LAUNCH = "PRE_LAUNCH_UNVERIFIED"
CAUSE_CLOSURE_BOUNDARY = "DOCUMENTED_CLOSURE_BOUNDARY_MISSING"
CAUSE_ACTIVE_SESSION = "ACTIVE_SESSION_MISSING"
CAUSE_SESSION_END = "EXPECTED_OPEN_MISSING_AT_SESSION_END"
STATUS_SESSION_END = "EXPECTED_OPEN_MISSING_AT_SESSION_END"

DUKASCOPY_VOLUME_DEFINITION = {
    "source_title": "Dukascopy Price feed FAQ",
    "source_url": "https://www.dukascopy.com/wiki/en/faq/JForex/feed/",
    "source_url_secondary": "https://www.dukascopy.com/wiki/en/faq/feed",
    "quote": "How do you form the Volume data? We sum all the volumes of the Best Bid or Best Ask in the given period.",
    "quote_secondary": "We only show the historical Best BID and Best ASK prices and their volumes.",
    "meaning": (
        "Volume in the Best Bid/Best Ask feed is the sum of top-of-book quote volume at the Best Bid or Best Ask "
        "during the period. It is quote-side volume, not executed trade volume. BID and ASK files represent two "
        "different order-book sides, so different Bid and Ask volume values are expected and are not an error."
    ),
    "executed_trade_volume": False,
    "bid_ask_volume_difference_is_error": False,
}

DUKASCOPY_OFFICIAL_HOURS = {
    "source_title": "Dukascopy General features - Trading Hours",
    "source_url": "https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link",
    "source_title_secondary": "Dukascopy JForex Trading Sessions",
    "source_url_secondary": "https://www.dukascopy.com/wiki/en/manuals/jforex4-desktop/trading-sessions",
    "quote": (
        "Most instruments trade from market opening Sunday 21:00 GMT summer / 22:00 GMT winter until market close "
        "Friday 21:00 GMT summer / 22:00 GMT winter; XAU/USD has a trading break 21:00-22:00 summer / 22:00-23:00 winter."
    ),
    "quote_secondary": "XAU (Gold): America/New_York trading hours 18:00-17:00; XAG (Silver): America/New_York 18:00-17:00.",
    "interpretation": (
        "The Friday session ends at 17:00 America/New_York (21:00 UTC in summer, 22:00 UTC in winter). "
        "The minute 16:59-17:00 America/New_York is the last minute of the expected-open session, not a closure."
    ),
}

OFFICIAL_NOTICE_SOURCES = [
    {
        "id": "dukascopy-opening-hours-christmas-new-year-2011-12-14",
        "title": "Opening hours during Christmas and New Year",
        "url": "https://www.dukascopy.com/swiss/english/about/ournews/-dbl199170",
        "exact_text": (
            "Friday 23 December 2011: Normal Market Closure at 22:00 GMT; "
            "Sunday 25 December 2011: Normal Market Opening at 22:00 GMT; "
            "Friday 30 December 2011: Normal Market Closure at 22:00 GMT; "
            "Sunday 1st January 2012: Normal Market Opening at 22:00 GMT; "
            "Gold and Silver (XAU/USD and XAG/USD) will remain closed all day on Monday 26 December 2011 and Monday 2 January 2012."
        ),
    },
    {
        "id": "dukascopy-trading-hours-easter-2012-04-05",
        "title": "Trading hours during Easter 2012",
        "url": "https://www.dukascopy.com/swiss/pt/about/ournews/trading-hours-during-easter-2012/",
        "exact_text": (
            "Friday 6 April 2012: Regular Market Closing at 21:00 GMT; "
            "Sunday 8 April 2012: Regular Market Opening at 21:00 GMT; "
            "Gold and Silver (XAU/USD and XAG/USD) will remain closed all day on Friday 6 April 2012."
        ),
    },
    {
        "id": "dukascopy-holiday-trading-hours-2012-12-19",
        "title": "Holiday trading hours schedule",
        "url": "https://www.dukascopy.com/europe/english/about/ournews/holiday-trading-hours-schedule-dbl199690",
        "exact_text": (
            "Gold and Silver X-mas week: Monday 24 December - Trading stops at 18:30 GMT; "
            "Tuesday 25 December - Trading resumes at 23:00 GMT. New Years Eve: Monday 31 December - Trading stops at 22:00 GMT; "
            "Tuesday 1 January - Trading resumes at 23:00 GMT."
        ),
    },
    {
        "id": "dukascopy-holiday-trading-hours-2013-12-09",
        "title": "Holiday trading hours schedule",
        "url": "https://www.dukascopy.com/swiss/english/about/ournews/holiday-trading-hours-schedule-dbl199995",
        "exact_text": (
            "Gold and Silver X-mas week: Tuesday 24 December - Trading stops at 18:30 GMT; "
            "Wednesday 25 December - Trading resumes at 23:00 GMT. New Years Eve: Tuesday 31 December - Trading stops at 22:00 GMT; "
            "Wednesday 1 January - Trading resumes at 23:00 GMT."
        ),
    },
    {
        "id": "dukascopy-general-trading-hours",
        "title": "General features - Trading Hours",
        "url": "https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link",
        "exact_text": (
            "Market opens Sunday 21:00 GMT summer / 22:00 GMT winter and closes Friday 21:00 GMT summer / 22:00 GMT winter; "
            "XAU/USD trading break 21:00-22:00 summer / 22:00-23:00 winter."
        ),
    },
    {
        "id": "dukascopy-jforex-trading-sessions",
        "title": "Trading Sessions - Precious Metals",
        "url": "https://www.dukascopy.com/wiki/en/manuals/jforex4-desktop/trading-sessions",
        "exact_text": "XAU (Gold): America/New_York trading hours 18:00-17:00; XAG (Silver): America/New_York 18:00-17:00.",
    },
]

LIVE_GAP_NOTICE_REVIEW = {
    793: {
        "notices": ["dukascopy-opening-hours-christmas-new-year-2011-12-14"],
        "reason": "Official 2011 Christmas/New Year notice covers 23/25/26 December and 1/2 January, not 21 April 2011. No official Dukascopy notice matching XAU/USD at 2011-04-21 23:59 UTC was found.",
    },
    829: {
        "notices": ["dukascopy-opening-hours-christmas-new-year-2011-12-14"],
        "reason": "Notice closes Gold/Silver all day Monday 26 December 2011. The unresolved 60 minutes are Sunday 25 December 23:00-23:59 UTC, before that closure day; the notice does not close that XAU/USD window.",
    },
    831: {
        "notices": ["dukascopy-opening-hours-christmas-new-year-2011-12-14"],
        "reason": "Notice closes Gold/Silver all day Monday 2 January 2012. The unresolved 53 minutes are Sunday 1 January 23:07-23:59 UTC, before that closure day; the notice does not close that XAU/USD window.",
    },
    845: {
        "notices": ["dukascopy-trading-hours-easter-2012-04-05"],
        "reason": "Notice closes Gold/Silver all day Friday 6 April 2012. The unresolved 2 minutes are Thursday 5 April 23:58-23:59 UTC, before that closure day; the notice does not close that XAU/USD window.",
    },
    884: {
        "notices": ["dukascopy-holiday-trading-hours-2012-12-19"],
        "reason": "Notice says Gold/Silver stops 18:30 GMT 24 December and resumes 23:00 GMT 25 December. The documented closure is applied; the unresolved 60 minutes are 25 December 23:00-23:59 UTC, after the documented reopen, so no closure covers them.",
    },
    938: {
        "notices": ["dukascopy-holiday-trading-hours-2013-12-09"],
        "reason": "Notice says Gold/Silver stops 18:30 GMT 24 December and resumes 23:00 GMT 25 December. The documented closure is applied; the unresolved 60 minutes are 25 December 23:00-23:59 UTC, after the documented reopen, so no closure covers them.",
    },
    907: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 24 May 2013. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED."},
    908: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 31 May 2013. The 20 minutes are Friday 16:40-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED."},
    918: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 9 August 2013. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED."},
    922: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 6 September 2013. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED."},
    974: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 22-24 August 2014. The unresolved 120 minutes are Sunday 18:00-19:59 America/New_York after the regular Sunday reopen; missing remains UNRESOLVED."},
    1021: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 30 June 2015. The unresolved 120 minutes are Tuesday 18:00-19:59 America/New_York after the regular daily break; missing remains UNRESOLVED."},
    1116: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 21 April 2017. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED."},
    1217: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 10 March 2019. The unresolved 60 minutes are Sunday 19:00-19:59 America/New_York after the regular Sunday reopen; missing remains UNRESOLVED."},
    1224: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 22 April 2019. The minute is Monday 19:59 America/New_York inside the regular session; missing remains UNRESOLVED."},
    1240: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 9 August 2019. The 2 minutes are Friday 16:58-16:59 America/New_York, inside the official Friday session ending 17:00; missing remains UNRESOLVED."},
    1270: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 18 February 2020. The minute is Tuesday 18:59 America/New_York inside the regular session; missing remains UNRESOLVED."},
    1452: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 10 August 2023. The minute is Thursday 19:59 America/New_York inside the regular session; missing remains UNRESOLVED."},
    1484: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 11 March 2024. The minute is Monday 19:59 America/New_York inside the regular session; missing remains UNRESOLVED."},
    1515: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 9 October 2024. The 54 minutes are Wednesday 19:06-19:59 America/New_York inside the regular session; missing remains UNRESOLVED."},
    1525: {"notices": ["dukascopy-general-trading-hours", "dukascopy-jforex-trading-sessions"], "reason": "No official Dukascopy holiday notice matches 11 December 2024. The minute is Wednesday 18:59 America/New_York inside the regular session; missing remains UNRESOLVED."},
}

CATEGORY_HOLIDAY = "OFFICIAL_MARKET_HOLIDAY"
CATEGORY_HALT = "TRADING_HALT_OR_SESSION_CHANGE"
CATEGORY_CLOSURE = "NORMAL_MARKET_CLOSURE"
CATEGORY_EXTRACTION = "POSSIBLE_EXTRACTION_GAP"
CATEGORY_REAL_GAP = "REAL_DATA_GAP"
CATEGORY_UNKNOWN = "UNKNOWN_PRE_LAUNCH_UNVERIFIED"
CATEGORY_ARCHIVE_DERIVED = "UNKNOWN_ARCHIVE_DERIVED_CLOSURE"

HOLIDAY_KEYWORDS = (
    "christmas", "new year", "easter", "good friday", "thanksgiving",
    "independence", "labor", "memorial", "martin luther", "president",
    "washington", "juneteenth", "holiday",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def ms_to_dt(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc)


def ms_to_iso(ms: int) -> str:
    return ms_to_dt(ms).strftime("%Y-%m-%dT%H:%M:%SZ")


def dt_to_ms(value: pd.Timestamp | datetime) -> int:
    if isinstance(value, pd.Timestamp):
        return int(value.tz_convert("UTC").value // 1_000_000)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return int(value.timestamp() * 1000)


def month_list(start: str = FIRST_MONTH, end: str = LAST_MONTH) -> list[str]:
    def parse(value: str) -> tuple[int, int]:
        match = re.fullmatch(r"(\d{4})-(\d{2})", value)
        if not match:
            raise ValueError(f"month must be YYYY-MM: {value}")
        year, month = int(match.group(1)), int(match.group(2))
        if not 1 <= month <= 12:
            raise ValueError(f"invalid month: {value}")
        return year, month

    year, month = parse(start)
    end_year, end_month = parse(end)
    months: list[str] = []
    while (year, month) <= (end_year, end_month):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year += 1
            month = 1
    return months


def month_window_ms(month: str) -> tuple[int, int]:
    year, mon = (int(x) for x in month.split("-"))
    start_day = 5 if month == "2003-05" else 1
    start = pd.Timestamp(year=year, month=mon, day=start_day, tz="UTC")
    end = pd.Timestamp(year=year, month=mon, day=1, tz="UTC") + pd.offsets.MonthBegin(1)
    return dt_to_ms(start), dt_to_ms(end)


def month_window_ts(month: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    year, mon = (int(x) for x in month.split("-"))
    start = pd.Timestamp(year=year, month=mon, day=1, tz="UTC")
    end = start + pd.offsets.MonthBegin(1)
    return start, end


def month_regime_for_window(start_ms: int, end_ms: int, launch_ms: int = LAUNCH_MS) -> str:
    """Classify a calendar window relative to the exact launch timestamp."""
    if end_ms <= launch_ms:
        return REGIME_PRE_LAUNCH
    if start_ms >= launch_ms:
        return REGIME_LIVE
    return REGIME_TRANSITION


def split_run_at_boundary(run_start: int, run_end: int, boundary_ms: int = LAUNCH_MS) -> list[tuple[int, int]]:
    """Split a missing-minute run at the launch boundary when it crosses it."""
    if run_end <= boundary_ms or run_start >= boundary_ms:
        return [(run_start, run_end)]
    return [(run_start, boundary_ms), (boundary_ms, run_end)]


def is_expected_open_at_session_end(start_ms: int, end_ms: int) -> bool:
    """True for the single expected-open minute 16:59-17:00 America/New_York.

    The session ends at 17:00 New York (official Dukascopy XAU/USD hours).
    This minute is inside expected-open hours and must not be turned into a
    closure or holiday.  It is reported with the independent status
    EXPECTED_OPEN_MISSING_AT_SESSION_END and flagged as a possible data gap.
    """
    if end_ms - start_ms != ONE_MINUTE_MS:
        return False
    start_local = ms_to_dt(start_ms).astimezone(NEW_YORK)
    end_local = ms_to_dt(end_ms).astimezone(NEW_YORK)
    return (
        start_local.hour == 16
        and start_local.minute == 59
        and end_local.hour == 17
        and end_local.minute == 0
        and start_local.date() == end_local.date()
    )


def month_final_status(regime: str, missing_count: int, causes: Counter[str] | dict[str, int]) -> str:
    if missing_count == 0:
        if regime == REGIME_PRE_LAUNCH:
            return "COMPLETE_PRE_LAUNCH_UNVERIFIED"
        if regime == REGIME_TRANSITION:
            return "COMPLETE_LAUNCH_TRANSITION"
        return "COMPLETE_VERIFIED_LIVE_REGIME"
    if regime == REGIME_PRE_LAUNCH:
        return "INCOMPLETE_PRE_LAUNCH_UNVERIFIED"
    if regime == REGIME_TRANSITION:
        if set(causes) == {CAUSE_CLOSURE_BOUNDARY}:
            return "INCOMPLETE_TRANSITION_CLOSURE_ONLY"
        if ({CAUSE_ACTIVE_SESSION, CAUSE_CLOSURE_BOUNDARY, CAUSE_SESSION_END} & set(causes)):
            return "INCOMPLETE_TRANSITION_REQUIRES_RECOVERY"
        return "INCOMPLETE_TRANSITION_PRE_LAUNCH_UNVERIFIED"
    if set(causes) == {CAUSE_CLOSURE_BOUNDARY}:
        return "INCOMPLETE_CLOSURE_ONLY"
    return "INCOMPLETE_REQUIRES_RECOVERY"


def aggregate_monthly_totals(monthly_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate monthly rows by actual pre-launch/post-launch timestamps and causes."""
    incomplete = [r for r in monthly_rows if r["missing_expected_open_minutes"] > 0]
    pre_missing = sum(r["prelaunch_missing_expected_open_minutes"] for r in monthly_rows)
    post_missing = sum(r["postlaunch_missing_expected_open_minutes"] for r in monthly_rows)
    total_missing = sum(r["missing_expected_open_minutes"] for r in monthly_rows)
    if pre_missing + post_missing != total_missing:
        raise ValueError("pre-launch + post-launch missing minutes do not sum to total missing")
    pre_causes: Counter[str] = Counter()
    post_causes: Counter[str] = Counter()
    for row in monthly_rows:
        pre_causes.update(row.get("prelaunch_missing_cause_minutes", {}))
        post_causes.update(row.get("postlaunch_missing_cause_minutes", {}))
    if sum(pre_causes.values()) != pre_missing:
        raise ValueError("pre-launch cause minutes do not sum to pre-launch missing minutes")
    if sum(post_causes.values()) != post_missing:
        raise ValueError("post-launch cause minutes do not sum to post-launch missing minutes")
    if set(pre_causes) - {CAUSE_PRE_LAUNCH}:
        raise ValueError(f"unexpected pre-launch causes: {sorted(set(pre_causes) - {CAUSE_PRE_LAUNCH})}")
    allowed_post = {CAUSE_CLOSURE_BOUNDARY, CAUSE_ACTIVE_SESSION, CAUSE_SESSION_END}
    if set(post_causes) - allowed_post:
        raise ValueError(f"unexpected post-launch causes: {sorted(set(post_causes))}")
    post_closure = post_causes.get(CAUSE_CLOSURE_BOUNDARY, 0)
    post_active = post_causes.get(CAUSE_ACTIVE_SESSION, 0)
    post_session_end = post_causes.get(CAUSE_SESSION_END, 0)
    if post_closure + post_active + post_session_end != post_missing:
        raise ValueError("post-launch causes do not sum to post-launch missing minutes")
    total_causes: Counter[str] = Counter()
    total_causes.update(pre_causes)
    total_causes.update(post_causes)
    live_rows = [r for r in monthly_rows if r["regime"] == REGIME_LIVE]
    transition_rows = [r for r in monthly_rows if r["regime"] == REGIME_TRANSITION]
    april_rows = [r for r in monthly_rows if r["month"] == LAUNCH_MONTH]
    april_summary = None
    if len(april_rows) == 1:
        april = april_rows[0]
        april_summary = {
            "month": april["month"],
            "regime": april["regime"],
            "transition_month": april["transition_month"],
            "expected_open_minutes": april["expected_open_minutes"],
            "observed_expected_open_minutes": april["observed_expected_open_minutes"],
            "missing_expected_open_minutes": april["missing_expected_open_minutes"],
            "prelaunch_missing_expected_open_minutes": april["prelaunch_missing_expected_open_minutes"],
            "postlaunch_missing_expected_open_minutes": april["postlaunch_missing_expected_open_minutes"],
            "postlaunch_active_session_missing_minutes": april["postlaunch_missing_cause_minutes"].get(CAUSE_ACTIVE_SESSION, 0),
            "postlaunch_closure_boundary_missing_minutes": april["postlaunch_missing_cause_minutes"].get(CAUSE_CLOSURE_BOUNDARY, 0),
            "postlaunch_session_end_missing_minutes": april["postlaunch_missing_cause_minutes"].get(CAUSE_SESSION_END, 0),
            "missing_runs": april["missing_runs"],
            "postlaunch_missing_runs": april["postlaunch_missing_runs"],
            "final_status": april["final_status"],
            "missing_cause_minutes": april["missing_cause_minutes"],
        }
    return {
        "expected_open_minutes": sum(r["expected_open_minutes"] for r in monthly_rows),
        "observed_expected_open_minutes": sum(r["observed_expected_open_minutes"] for r in monthly_rows),
        "missing_expected_open_minutes": total_missing,
        "missing_runs": sum(r["missing_runs"] for r in monthly_rows),
        "incomplete_months": len(incomplete),
        "complete_months": len(monthly_rows) - len(incomplete),
        "incomplete_prelaunch_months": sum(1 for r in incomplete if r["regime"] == REGIME_PRE_LAUNCH),
        "incomplete_transition_months": sum(1 for r in incomplete if r["regime"] == REGIME_TRANSITION),
        "incomplete_live_months": sum(1 for r in incomplete if r["regime"] == REGIME_LIVE),
        "complete_prelaunch_months": sum(1 for r in monthly_rows if r["regime"] == REGIME_PRE_LAUNCH and r["missing_expected_open_minutes"] == 0),
        "complete_transition_months": sum(1 for r in monthly_rows if r["regime"] == REGIME_TRANSITION and r["missing_expected_open_minutes"] == 0),
        "complete_live_months": sum(1 for r in monthly_rows if r["regime"] == REGIME_LIVE and r["missing_expected_open_minutes"] == 0),
        "incomplete_live_closure_only_months": sum(
            1 for r in live_rows
            if r["missing_expected_open_minutes"] > 0
            and set(r["missing_cause_minutes"]) == {CAUSE_CLOSURE_BOUNDARY}
        ),
        "incomplete_live_active_missing_months": sum(
            1 for r in live_rows
            if r["missing_expected_open_minutes"] > 0
            and CAUSE_ACTIVE_SESSION in r["missing_cause_minutes"]
        ),
        "incomplete_live_session_end_months": sum(
            1 for r in live_rows
            if r["missing_expected_open_minutes"] > 0
            and CAUSE_SESSION_END in r["missing_cause_minutes"]
        ),
        "incomplete_transition_active_missing_months": sum(
            1 for r in transition_rows
            if r["missing_expected_open_minutes"] > 0
            and CAUSE_ACTIVE_SESSION in r["missing_cause_minutes"]
        ),
        "prelaunch_expected_open_minutes": sum(r["prelaunch_expected_open_minutes"] for r in monthly_rows),
        "prelaunch_observed_expected_open_minutes": sum(r["prelaunch_observed_expected_open_minutes"] for r in monthly_rows),
        "postlaunch_expected_open_minutes": sum(r["postlaunch_expected_open_minutes"] for r in monthly_rows),
        "postlaunch_observed_expected_open_minutes": sum(r["postlaunch_observed_expected_open_minutes"] for r in monthly_rows),
        "missing_prelaunch_minutes": pre_missing,
        "missing_prelaunch_unverified_minutes": pre_missing,
        "missing_postlaunch_minutes": post_missing,
        "missing_postlaunch_closure_boundary_minutes": post_closure,
        "missing_postlaunch_active_session_minutes": post_active,
        "missing_postlaunch_session_end_minutes": post_session_end,
        "missing_postlaunch_expected_open_session_end_minutes": post_session_end,
        "missing_session_end_minutes": post_session_end,
        "missing_live_minutes": sum(r["missing_expected_open_minutes"] for r in live_rows),
        "missing_live_closure_boundary_minutes": sum(r["postlaunch_missing_cause_minutes"].get(CAUSE_CLOSURE_BOUNDARY, 0) for r in live_rows),
        "missing_live_active_session_minutes": sum(r["postlaunch_missing_cause_minutes"].get(CAUSE_ACTIVE_SESSION, 0) for r in live_rows),
        "missing_live_session_end_minutes": sum(r["postlaunch_missing_cause_minutes"].get(CAUSE_SESSION_END, 0) for r in live_rows),
        "missing_transition_month_minutes": sum(r["missing_expected_open_minutes"] for r in transition_rows),
        "missing_transition_month_prelaunch_minutes": sum(r["prelaunch_missing_expected_open_minutes"] for r in transition_rows),
        "missing_transition_month_postlaunch_minutes": sum(r["postlaunch_missing_expected_open_minutes"] for r in transition_rows),
        "missing_transition_month_postlaunch_active_session_minutes": sum(
            r["postlaunch_missing_cause_minutes"].get(CAUSE_ACTIVE_SESSION, 0) for r in transition_rows
        ),
        "missing_transition_month_postlaunch_session_end_minutes": sum(
            r["postlaunch_missing_cause_minutes"].get(CAUSE_SESSION_END, 0) for r in transition_rows
        ),
        "missing_expected_open_by_cause": dict(total_causes),
        "missing_prelaunch_by_cause": dict(pre_causes),
        "missing_postlaunch_by_cause": dict(post_causes),
        "april_2011": april_summary,
    }


def _nth_weekday(year: int, month: int, weekday: int, occurrence: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (occurrence - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    last = date(year, 12, 31) if month == 12 else date(year, month + 1, 1) - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _observed(day: date) -> date:
    if day.weekday() == 5:
        return day - timedelta(days=1)
    if day.weekday() == 6:
        return day + timedelta(days=1)
    return day


def us_federal_holidays(year: int) -> set[date]:
    """Major US market holidays used by the Dukascopy XAU/USD fallback rule."""
    actual = {
        date(year, 1, 1),
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _last_weekday(year, 5, 0),
        date(year, 7, 4),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4),
        date(year, 12, 25),
    }
    if year >= 2021:
        actual.add(date(year, 6, 19))
    result = set(actual)
    result.update(_observed(day) for day in actual)
    return result


def merge_ms(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for start, end in sorted(intervals):
        if end <= start:
            continue
        if merged and start <= merged[-1][1]:
            if end > merged[-1][1]:
                merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return merged


def overlap_ms(intervals: list[tuple[int, int]], merged_layer: list[tuple[int, int]]) -> int:
    """Total overlap in milliseconds (all endpoints are minute-aligned)."""
    total = 0
    for start, end in intervals:
        for layer_start, layer_end in merged_layer:
            if layer_end <= start:
                continue
            if layer_start >= end:
                break
            total += max(0, min(end, layer_end) - max(start, layer_start))
    return total


def subtract_ms(intervals: list[tuple[int, int]], layer: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Return parts of intervals not covered by layer."""
    if not intervals or not layer:
        return list(intervals)
    out: list[tuple[int, int]] = []
    layer_starts = [x[0] for x in layer]
    for start, end in intervals:
        cursor = start
        idx = max(0, bisect_right(layer_starts, start) - 1)
        while idx < len(layer) and layer[idx][0] < end:
            ls, le = layer[idx]
            if le <= cursor:
                idx += 1
                continue
            if ls > cursor:
                out.append((cursor, min(ls, end)))
            cursor = max(cursor, le)
            if cursor >= end:
                break
            idx += 1
        if cursor < end:
            out.append((cursor, end))
    return out


def split_runs_ms(values: np.ndarray) -> list[tuple[int, int]]:
    """Split sorted minute timestamps into contiguous runs [start, end_exclusive)."""
    if len(values) == 0:
        return []
    runs: list[tuple[int, int]] = []
    start = prev = int(values[0])
    for value in values[1:]:
        value = int(value)
        if value - prev == ONE_MINUTE_MS:
            prev = value
            continue
        runs.append((start, prev + ONE_MINUTE_MS))
        start = prev = value
    runs.append((start, prev + ONE_MINUTE_MS))
    return runs


def is_holiday_text(text: str) -> bool:
    low = text.lower().replace("-", " ")
    return any(keyword in low for keyword in HOLIDAY_KEYWORDS)


def source_is_official(source: str) -> bool:
    """True when the source cites an external provider/exchange document."""
    s = (source or "").strip().lower()
    if not s:
        return False
    if "http://" in s or "https://" in s:
        return True
    if s.startswith("cme "):
        return True
    return False


class SessionModel:
    """Documented live XAU/USD session model with launch guard and dated evidence.

    The weekly/daily geometry and GapReport behaviour match the project's
    documented model (2011-04-10 22:00 UTC launch guard, America/New_York DST,
    provider breaks from data/calendar/dukascopy_xauusd_breaks_*.json and the
    dated evidence overrides file).
    """

    def __init__(self, calendar_dir: Path, overrides_path: Path | None = None):
        self.calendar_dir = Path(calendar_dir)
        if overrides_path is None:
            candidate = self.calendar_dir / "xauusd_documented_overrides_2026-12-16.json"
            overrides_path = candidate if candidate.is_file() else self.calendar_dir / "xauusd_documented_overrides.json"
        self.overrides_path = Path(overrides_path)
        self.evidence_files: list[dict[str, Any]] = []
        self._load_provider_breaks()
        self._load_overrides()
        self._build_evidence_layers()
        self._holiday_cache: dict[int, set[date]] = {}

    # ------------------------------------------------------------------
    # Evidence loading
    # ------------------------------------------------------------------
    def _load_provider_breaks(self) -> None:
        by_id: dict[str, dict[str, Any]] = {}
        coverage: list[tuple[pd.Timestamp, pd.Timestamp]] = []
        for path in sorted(self.calendar_dir.glob("dukascopy_xauusd_breaks_*.json")):
            raw = path.read_bytes()
            data = json.loads(raw.decode("utf-8"))
            self.evidence_files.append({
                "path": str(path),
                "sha256": sha256_bytes(raw),
                "entries": len(data.get("entries", [])),
            })
            scope = data.get("calendar_scope")
            start_text = data.get("query_window_start_utc")
            end_text = data.get("query_window_end_exclusive_utc")
            if scope != "single_closure" and start_text and end_text:
                start = pd.Timestamp(start_text).tz_convert("UTC")
                end = pd.Timestamp(end_text).tz_convert("UTC")
                if end <= start:
                    raise ValueError(f"invalid provider calendar coverage in {path}")
                coverage.append((start, end))
            for entry in data.get("entries", []):
                start = pd.Timestamp(entry["start_utc"]).tz_convert("UTC")
                end = pd.Timestamp(entry["end_utc"]).tz_convert("UTC")
                if end <= start:
                    raise ValueError(f"invalid provider break interval in {path}: {entry}")
                key = str(entry.get("id") or f"{start.isoformat()}|{end.isoformat()}")
                reason = str(entry.get("reason", "dukascopy_provider_break"))
                by_id[key] = {
                    "id": key,
                    "start": start,
                    "end": end,
                    "reason": reason,
                    "source_file": path.name,
                    "source_url": data.get("source_url", ""),
                    "official": True,
                    "category": CATEGORY_HOLIDAY if is_holiday_text(reason + " " + key) else CATEGORY_HALT,
                }
        self.provider_breaks = sorted(by_id.values(), key=lambda x: (x["start"], x["end"], x["id"]))
        self.provider_coverage = tuple(sorted(coverage, key=lambda x: x[0]))

    def _load_overrides(self) -> None:
        raw = self.overrides_path.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        self.overrides_sha256 = sha256_bytes(raw)
        self.evidence_files.append({
            "path": str(self.overrides_path),
            "sha256": self.overrides_sha256,
            "entries": len(data.get("entries", [])),
        })
        self.documented_closures: list[dict[str, Any]] = []
        self.truncations: dict[pd.Timestamp, pd.Timestamp] = {}
        self.boundary_prints: set[int] = set()
        for entry in data.get("entries", []):
            kind = entry.get("type")
            ident = str(entry.get("id", ""))
            source = str(entry.get("source", ""))
            reason = str(entry.get("reason", ""))
            official = source_is_official(source)
            if kind == "close":
                start = pd.Timestamp(entry["start_utc"]).tz_convert("UTC")
                end = pd.Timestamp(entry["end_utc"]).tz_convert("UTC")
                if end <= start:
                    raise ValueError(f"override {ident}: close window is empty")
                low_id = ident.lower()
                if any(k in low_id for k in ("early-close", "early_close", "eve", "reopen")):
                    category = CATEGORY_HALT
                else:
                    category = CATEGORY_HOLIDAY if is_holiday_text(reason + " " + ident) else CATEGORY_HALT
                self.documented_closures.append({
                    "id": ident,
                    "start": start,
                    "end": end,
                    "reason": reason,
                    "source": source,
                    "official": official,
                    "category": category,
                })
            elif kind == "truncate_provider_break":
                key = pd.Timestamp(entry["provider_break_start_utc"]).tz_convert("UTC")
                corrected = pd.Timestamp(entry["corrected_end_utc"]).tz_convert("UTC")
                if key in self.truncations:
                    raise ValueError(f"override {ident}: duplicate provider break key {key}")
                self.truncations[key] = corrected
                self.documented_closures.append({
                    "id": ident,
                    "start": None,
                    "end": None,
                    "reason": reason,
                    "source": source,
                    "official": official,
                    "category": CATEGORY_HALT,
                    "truncation": (key, corrected),
                })
            elif kind == "boundary_print":
                ts = pd.Timestamp(entry["timestamp_utc"]).tz_convert("UTC").floor("min")
                self.boundary_prints.add(dt_to_ms(ts))
            else:
                raise ValueError(f"override {ident}: unknown type {kind!r}")
        # Apply break truncations to provider breaks.
        known_starts = {item["start"] for item in self.provider_breaks}
        unknown = set(self.truncations) - known_starts
        if unknown:
            raise ValueError(f"overrides reference unknown provider breaks: {sorted(unknown)}")
        self.effective_breaks: list[dict[str, Any]] = []
        for item in self.provider_breaks:
            item = dict(item)
            corrected = self.truncations.get(item["start"])
            if corrected is not None:
                if not item["start"] < corrected < item["end"]:
                    raise ValueError(f"override for {item['start']} must shorten the break")
                item["end"] = corrected
            self.effective_breaks.append(item)

    def _build_evidence_layers(self) -> None:
        official_holiday: list[tuple[int, int]] = []
        trading_halt: list[tuple[int, int]] = []
        archive_derived: list[tuple[int, int]] = []
        # Provider breaks (effective, after documented truncations).
        for item in self.effective_breaks:
            start_ms = dt_to_ms(item["start"])
            end_ms = dt_to_ms(item["end"].ceil("min"))
            target = official_holiday if item["category"] == CATEGORY_HOLIDAY else trading_halt
            target.append((start_ms, end_ms))
        # Documented overrides: close windows only (truncations modify breaks).
        for item in self.documented_closures:
            if item["start"] is None:
                continue
            start_ms = dt_to_ms(item["start"].floor("min"))
            end_ms = dt_to_ms(item["end"].ceil("min"))
            if item["official"]:
                target = official_holiday if item["category"] == CATEGORY_HOLIDAY else trading_halt
                target.append((start_ms, end_ms))
            else:
                archive_derived.append((start_ms, end_ms))
        self.official_holiday_intervals = merge_ms(official_holiday)
        self.trading_halt_intervals = merge_ms(trading_halt)
        self.archive_derived_intervals = merge_ms(archive_derived)

        # Live regular closures and filler-row windows from launch onward.
        regular: list[tuple[int, int]] = []
        filler: list[tuple[int, int]] = []
        day = date(2011, 4, 9)
        while day <= date(2026, 11, 30):
            if day.weekday() in (0, 1, 2, 3):
                start = pd.Timestamp(datetime.combine(day, dtime(17, 0), NEW_YORK)).tz_convert("UTC")
                end = pd.Timestamp(datetime.combine(day, dtime(18, 0), NEW_YORK)).tz_convert("UTC")
                s_ms, e_ms = dt_to_ms(start), dt_to_ms(end)
                if e_ms > LAUNCH_MS:
                    regular.append((max(s_ms, LAUNCH_MS), e_ms))
                    filler.append((max(s_ms, LAUNCH_MS), e_ms))
            elif day.weekday() == 4:
                start = pd.Timestamp(datetime.combine(day, dtime(17, 0), NEW_YORK)).tz_convert("UTC")
                end = pd.Timestamp(datetime.combine(day + timedelta(days=2), dtime(18, 0), NEW_YORK)).tz_convert("UTC")
                s_ms, e_ms = dt_to_ms(start), dt_to_ms(end)
                if e_ms > LAUNCH_MS:
                    regular.append((max(s_ms, LAUNCH_MS), e_ms))
                    # Friday 17-18 NY is a maintenance filler window; Sunday
                    # 00:00 UTC to Sunday 18:00 NY is also normally emitted as
                    # flat zero-volume filler rows.
                    fri18 = pd.Timestamp(datetime.combine(day, dtime(18, 0), NEW_YORK)).tz_convert("UTC")
                    filler.append((max(s_ms, LAUNCH_MS), dt_to_ms(fri18)))
                    for sunday_offset in (2,):
                        sunday = day + timedelta(days=sunday_offset)
                        s0 = pd.Timestamp(datetime.combine(sunday, dtime(0, 0), timezone.utc))
                        s1 = pd.Timestamp(datetime.combine(sunday, dtime(18, 0), NEW_YORK)).tz_convert("UTC")
                        s0_ms, s1_ms = dt_to_ms(s0), dt_to_ms(s1)
                        if s1_ms > LAUNCH_MS:
                            filler.append((max(s0_ms, LAUNCH_MS), s1_ms))
            day += timedelta(days=1)
        self.live_regular_closure_intervals = merge_ms(regular)
        self.live_filler_intervals = merge_ms(filler)

        # US federal holiday fallback windows (used by model outside provider coverage).
        holiday_fallback: list[tuple[int, int]] = []
        for year in range(2011, 2027):
            for hday in us_federal_holidays(year):
                if hday.weekday() in (0, 1, 2, 3):
                    start = pd.Timestamp(datetime.combine(hday, dtime(13, 0), NEW_YORK)).tz_convert("UTC")
                    end = pd.Timestamp(datetime.combine(hday, dtime(18, 0), NEW_YORK)).tz_convert("UTC")
                elif hday.weekday() == 4:
                    start = pd.Timestamp(datetime.combine(hday, dtime(13, 0), NEW_YORK)).tz_convert("UTC")
                    end = pd.Timestamp(datetime.combine(hday + timedelta(days=2), dtime(18, 0), NEW_YORK)).tz_convert("UTC")
                else:
                    continue
                s_ms, e_ms = dt_to_ms(start), dt_to_ms(end)
                if e_ms > LAUNCH_MS:
                    holiday_fallback.append((max(s_ms, LAUNCH_MS), e_ms))
        self.holiday_fallback_intervals = merge_ms(holiday_fallback)

    # ------------------------------------------------------------------
    # Model functions matching the documented project session model
    # ------------------------------------------------------------------
    def _holidays(self, year: int) -> set[date]:
        if year not in self._holiday_cache:
            self._holiday_cache[year] = us_federal_holidays(year)
        return self._holiday_cache[year]

    def _provider_covers_day(self, day: date) -> bool:
        start = datetime.combine(day, dtime.min, NEW_YORK).astimezone(UTC)
        end = datetime.combine(day + timedelta(days=1), dtime.min, NEW_YORK).astimezone(UTC)
        return any(a.to_pydatetime() < end and b.to_pydatetime() > start
                   for a, b in self.provider_coverage)

    def _closure_windows(self, start: datetime, end: datetime):
        launch = GOLD_LIVE_LAUNCH_UTC.to_pydatetime()
        local_start = start.astimezone(NEW_YORK).date() - timedelta(days=1)
        local_end = end.astimezone(NEW_YORK).date() + timedelta(days=1)
        holidays: set[date] = set()
        for year in range(local_start.year - 1, local_end.year + 2):
            holidays.update(self._holidays(year))
        day = local_start
        while day <= local_end:
            if not self._provider_covers_day(day):
                if day in holidays and day.weekday() in (0, 1, 2, 3):
                    close_start = datetime.combine(day, dtime(13, 0), NEW_YORK)
                    close_end = datetime.combine(day, dtime(18, 0), NEW_YORK)
                    if close_end > launch:
                        yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "us_holiday_proxy"
                elif day in holidays and day.weekday() == 4:
                    close_start = datetime.combine(day, dtime(13, 0), NEW_YORK)
                    close_end = datetime.combine(day + timedelta(days=2), dtime(18, 0), NEW_YORK)
                    if close_end > launch:
                        yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "us_holiday_weekend_proxy"
            if day.weekday() in (0, 1, 2, 3):
                close_start = datetime.combine(day, dtime(17, 0), NEW_YORK)
                close_end = datetime.combine(day, dtime(18, 0), NEW_YORK)
                if close_end > launch:
                    yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "daily_break"
            elif day.weekday() == 4:
                close_start = datetime.combine(day, dtime(17, 0), NEW_YORK)
                close_end = datetime.combine(day + timedelta(days=2), dtime(18, 0), NEW_YORK)
                if close_end > launch:
                    yield max(close_start, launch).astimezone(UTC), close_end.astimezone(UTC), "weekend"
            day += timedelta(days=1)
        for item in self.documented_closures:
            if item["start"] is None:
                continue
            close_start = item["start"].to_pydatetime()
            close_end = item["end"].to_pydatetime()
            if close_end > launch and close_start < end and close_end > start:
                yield max(close_start, launch), close_end, item["id"]
        for item in self.effective_breaks:
            break_start = item["start"].to_pydatetime()
            break_end = item["end"].to_pydatetime()
            if break_end > launch and break_start < end and break_end > start:
                yield max(break_start, launch), break_end, item["id"]

    def is_expected_regular_closure(self, start_utc: datetime, end_utc: datetime,
                                    tolerance_minutes: int = 2) -> str | None:
        tolerance = timedelta(minutes=tolerance_minutes)
        expanded = sorted(
            (close_start - tolerance, close_end + tolerance, kind)
            for close_start, close_end, kind in self._closure_windows(start_utc, end_utc)
            if close_end + tolerance > start_utc and close_start - tolerance < end_utc
        )
        cursor = start_utc
        kind_used = None
        for close_start, close_end, kind in expanded:
            if close_start > cursor:
                return None
            cursor = max(cursor, close_end)
            kind_used = kind
            if cursor >= end_utc:
                return kind_used
        return None

    def session_open_minute_series(self, start_utc: pd.Timestamp, end_utc: pd.Timestamp) -> pd.Series:
        start, end = pd.Timestamp(start_utc), pd.Timestamp(end_utc)
        if start.tzinfo is None or end.tzinfo is None:
            raise ValueError("session calendar boundaries must be timezone-aware")
        start, end = start.tz_convert("UTC").floor("min"), end.tz_convert("UTC").ceil("min")
        if end <= start:
            return pd.Series(dtype="int8")
        index = pd.date_range(start, end, freq="1min", inclusive="left")
        local = index.tz_convert(NEW_YORK)
        weekday = local.dayofweek
        minute = local.hour * 60 + local.minute
        is_open = (((weekday <= 3) & ((minute < 17 * 60) | (minute >= 18 * 60)))
                   | ((weekday == 4) & (minute < 17 * 60))
                   | ((weekday == 6) & (minute >= 18 * 60)))
        holidays: set[date] = set()
        for year in range(local[0].year - 1, local[-1].year + 2):
            holidays.update(self._holidays(year))
        dates = pd.Index(local.date)
        holiday_mask = dates.isin(holidays)
        provider_coverage = pd.Series(False, index=index)
        for a, b in self.provider_coverage:
            provider_coverage |= (index >= a) & (index < b)
        holiday_proxy = (
            holiday_mask & (~provider_coverage.to_numpy())
            & (minute >= 13 * 60) & (minute < 18 * 60)
        )
        provider_break_mask = pd.Series(False, index=index)
        window_start = index[0]
        window_end = index[-1] + pd.Timedelta("1min")
        minute_end = index + pd.Timedelta("1min")
        for item in self.effective_breaks:
            a, b = item["start"], item["end"]
            if a >= window_end or b <= window_start:
                continue
            provider_break_mask |= (index < b) & (minute_end > a)
        for item in self.documented_closures:
            if item["start"] is None:
                continue
            a, b = item["start"], item["end"]
            if a >= window_end or b <= window_start:
                continue
            provider_break_mask |= (index < b) & (minute_end > a)
        is_open &= ~holiday_proxy & ~provider_break_mask.to_numpy()
        return pd.Series(is_open.astype("int8"), index=index)

    def is_adjacent_to_documented_closure(self, run_start_ms: int, run_end_ms: int,
                                          tolerance_minutes: int = 2) -> dict[str, Any] | None:
        """Return closure evidence when a missing run touches a dated closure boundary."""
        tolerance_ms = tolerance_minutes * ONE_MINUTE_MS
        candidates = []
        for intervals, kind in ((self.official_holiday_intervals, "official_holiday_window"),
                                (self.trading_halt_intervals, "trading_halt_window")):
            for start, end in intervals:
                if end + tolerance_ms >= run_start_ms and start - tolerance_ms <= run_end_ms:
                    touching = (run_end_ms == start or run_start_ms == end or
                                (run_start_ms >= start and run_end_ms <= end))
                    if touching or (abs(start - run_end_ms) <= tolerance_ms) or (abs(end - run_start_ms) <= tolerance_ms):
                        candidates.append({"kind": kind, "start_utc": ms_to_iso(start),
                                           "end_utc": ms_to_iso(end)})
        return candidates[0] if candidates else None


# ----------------------------------------------------------------------
# Archive extraction and hashing
# ----------------------------------------------------------------------
def safe_extract(archive: Path, extract_dir: Path) -> None:
    if extract_dir.exists() and any(extract_dir.iterdir()):
        raise RuntimeError(f"extract directory must be empty or absent: {extract_dir}")
    extract_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "r:gz") as tar:
        bad = []
        for member in tar.getmembers():
            name = member.name
            if name.startswith("/") or ".." in Path(name).parts:
                bad.append(name)
            elif not (name == ARCHIVE_ROOT or name.startswith(ARCHIVE_ROOT + "/")):
                bad.append(name)
            if member.issym() or member.islnk() or member.isdev():
                bad.append(name)
        if bad:
            raise RuntimeError(f"unsafe or unexpected archive members: {bad[:10]}")
        if hasattr(tarfile, "data_filter"):
            tar.extractall(path=extract_dir, filter="data")
        else:
            tar.extractall(path=extract_dir)


def hash_tree(root: Path, rel_paths: list[str]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for rel in rel_paths:
        path = root / rel
        result[rel] = {
            "exists": path.is_file(),
            "bytes": path.stat().st_size if path.is_file() else None,
            "sha256": sha256_file(path) if path.is_file() else None,
        }
    return result


def parse_sha256sums(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, sep, name = line.partition("  ")
        if not sep:
            raise RuntimeError(f"malformed SHA256SUMS line: {line!r}")
        entries[name] = digest
    return entries


def verify_metadata(root: Path, pre_hashes: dict[str, dict[str, Any]], archive_name: str,
                    archive_sha256: str, sidecar_sha256: str | None) -> tuple[dict[str, Any], dict[str, Any]]:
    errors: list[str] = []
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sums = parse_sha256sums(root / "SHA256SUMS.txt")
    records = manifest.get("files", [])
    by_key = {(r["month"], r["side"]): r for r in records}
    expected_rel = {
        "README.md", "manifest.json", "manifest.csv", "SHA256SUMS.txt",
    } | {r["path"] for r in records}
    actual_rel = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    missing = sorted(expected_rel - actual_rel)
    extra = sorted(actual_rel - expected_rel)
    if missing:
        errors.append(f"missing archive files: {missing[:10]}")
    if extra:
        errors.append(f"unexpected archive files: {extra[:10]}")
    if len(records) != EXPECTED_FILES:
        errors.append(f"manifest file count {len(records)} != {EXPECTED_FILES}")
    if len({r["month"] for r in records}) != EXPECTED_MONTHS:
        errors.append("manifest month count differs from 283")
    metadata_checks: dict[str, Any] = {}
    for name in ("README.md", "manifest.json", "manifest.csv"):
        actual = sha256_file(root / name)
        metadata_checks[name] = {
            "sha256": actual,
            "sha256sums_match": sums.get(name) == actual,
            "pre_hash_match": pre_hashes.get(name, {}).get("sha256") == actual,
        }
        if sums.get(name) != actual:
            errors.append(f"metadata checksum mismatch: {name}")
        if pre_hashes.get(name, {}).get("sha256") != actual:
            errors.append(f"metadata changed during extraction: {name}")
    data_sum_entries = {k: v for k, v in sums.items()
                        if k not in ("README.md", "manifest.json", "manifest.csv", "SHA256SUMS.txt")}
    if len(data_sum_entries) != EXPECTED_FILES:
        errors.append(f"SHA256SUMS data entries {len(data_sum_entries)} != {EXPECTED_FILES}")
    for record in records:
        if sums.get(record["path"]) != record["sha256"]:
            errors.append(f"SHA256SUMS mismatch for {record['path']}")
        pre = pre_hashes.get(record["path"], {})
        if pre.get("sha256") != record["sha256"]:
            errors.append(f"pre-hash mismatch for {record['path']}")
        if pre.get("bytes") != record["bytes"]:
            errors.append(f"byte size mismatch for {record['path']}")
    meta = {
        "manifest_sha256": sha256_file(manifest_path),
        "sha256sums_sha256": sha256_file(root / "SHA256SUMS.txt"),
        "readme_sha256": sha256_file(root / "README.md"),
        "archive_name": archive_name,
        "archive_sha256_before": archive_sha256,
        "sidecar_sha256": sidecar_sha256,
        "sidecar_match": sidecar_sha256 == archive_sha256 if sidecar_sha256 else None,
        "file_count": len(actual_rel),
        "expected_file_count": len(expected_rel),
        "missing_files": missing,
        "unexpected_files": extra,
        "manifest_file_count": len(records),
        "manifest_months": manifest.get("coverage", {}).get("months"),
        "manifest_totals": manifest.get("totals"),
        "metadata_checks": metadata_checks,
        "errors": errors,
    }
    if sidecar_sha256 and sidecar_sha256 != archive_sha256:
        errors.append("archive SHA-256 does not match sidecar")
    manifest_records = {
        "by_key": by_key,
        "records": records,
        "sums": sums,
        "manifest": manifest,
    }
    return meta, manifest_records


def build_monthly_row(month: str, year: int, window_start_ms: int, window_end_ms: int,
                      expected_ms: np.ndarray, present_mask: np.ndarray, model: "SessionModel",
                      launch_ms: int = LAUNCH_MS) -> dict[str, Any]:
    """Build one monthly coverage row with exact launch-boundary phase accounting."""
    expected_ms = np.asarray(expected_ms, dtype=np.int64)
    present_mask = np.asarray(present_mask, dtype=bool)
    if len(expected_ms) != len(present_mask):
        raise ValueError("expected_ms and present_mask must have the same length")
    if len(expected_ms) and np.any(np.diff(expected_ms) <= 0):
        raise ValueError("expected_ms must be strictly increasing")
    missing_ms = expected_ms[~present_mask]
    expected_count = int(len(expected_ms))
    missing_count = int(len(missing_ms))
    observed_expected = expected_count - missing_count
    pre_expected = int((expected_ms < launch_ms).sum())
    post_expected = expected_count - pre_expected
    pre_missing = int((missing_ms < launch_ms).sum())
    post_missing = missing_count - pre_missing
    pre_observed = pre_expected - pre_missing
    post_observed = post_expected - post_missing

    runs = split_runs_ms(missing_ms)
    run_records: list[dict[str, Any]] = []
    run_causes: Counter[str] = Counter()
    pre_causes: Counter[str] = Counter()
    post_causes: Counter[str] = Counter()
    pre_run_count = 0
    post_run_count = 0
    for run_start, run_end in runs:
        segments = split_run_at_boundary(run_start, run_end, launch_ms)
        for seg_start, seg_end in segments:
            minutes = (seg_end - seg_start) // ONE_MINUTE_MS
            if seg_start < launch_ms:
                phase = "pre_launch"
                cause = CAUSE_PRE_LAUNCH
                closure = None
                pre_run_count += 1
                pre_causes[cause] += minutes
            else:
                phase = "post_launch"
                if is_expected_open_at_session_end(seg_start, seg_end):
                    closure = None
                    cause = CAUSE_SESSION_END
                else:
                    closure = model.is_adjacent_to_documented_closure(seg_start, seg_end)
                    cause = CAUSE_CLOSURE_BOUNDARY if closure else CAUSE_ACTIVE_SESSION
                post_run_count += 1
                post_causes[cause] += minutes
            run_causes[cause] += minutes
            rec = {
                "month": month,
                "start_utc": ms_to_iso(seg_start),
                "end_exclusive_utc": ms_to_iso(seg_end),
                "missing_minutes": int(minutes),
                "phase": phase,
                "cause": cause,
                "adjacent_closure": closure,
                "session_end_status": STATUS_SESSION_END if cause == CAUSE_SESSION_END else None,
                "session_end_possible_data_gap": cause == CAUSE_SESSION_END,
                "split_at_launch": len(segments) > 1,
            }
            run_records.append(rec)

    regime = month_regime_for_window(window_start_ms, window_end_ms, launch_ms)
    transition_month = regime == REGIME_TRANSITION
    if transition_month:
        segment_defs = [
            ("pre_launch", REGIME_PRE_LAUNCH, window_start_ms, launch_ms,
             pre_expected, pre_observed, pre_missing, pre_run_count, pre_causes),
            ("post_launch", REGIME_LIVE, launch_ms, window_end_ms,
             post_expected, post_observed, post_missing, post_run_count, post_causes),
        ]
    elif regime == REGIME_PRE_LAUNCH:
        segment_defs = [
            ("pre_launch", REGIME_PRE_LAUNCH, window_start_ms, window_end_ms,
             pre_expected, pre_observed, pre_missing, pre_run_count, pre_causes),
        ]
    else:
        segment_defs = [
            ("post_launch", REGIME_LIVE, window_start_ms, window_end_ms,
             post_expected, post_observed, post_missing, post_run_count, post_causes),
        ]
    regime_segments = [
        {
            "phase": phase,
            "regime": seg_regime,
            "start_utc": ms_to_iso(seg_start),
            "end_exclusive_utc": ms_to_iso(seg_end),
            "expected_open_minutes": seg_expected,
            "observed_expected_open_minutes": seg_observed,
            "missing_expected_open_minutes": seg_missing,
            "missing_runs": seg_runs,
            "missing_cause_minutes": dict(seg_causes),
        }
        for phase, seg_regime, seg_start, seg_end, seg_expected, seg_observed, seg_missing, seg_runs, seg_causes in segment_defs
    ]
    final_status = month_final_status(regime, missing_count, run_causes)
    return {
        "month": month,
        "year": year,
        "regime": regime,
        "transition_month": transition_month,
        "launch_boundary_utc": ms_to_iso(launch_ms),
        "window_start_utc": ms_to_iso(window_start_ms),
        "window_end_exclusive_utc": ms_to_iso(window_end_ms),
        "expected_open_minutes": expected_count,
        "observed_expected_open_minutes": observed_expected,
        "missing_expected_open_minutes": missing_count,
        "prelaunch_expected_open_minutes": pre_expected,
        "prelaunch_observed_expected_open_minutes": pre_observed,
        "prelaunch_missing_expected_open_minutes": pre_missing,
        "prelaunch_missing_runs": pre_run_count,
        "postlaunch_expected_open_minutes": post_expected,
        "postlaunch_observed_expected_open_minutes": post_observed,
        "postlaunch_missing_expected_open_minutes": post_missing,
        "postlaunch_missing_runs": post_run_count,
        "missing_runs": len(runs),
        "coverage_ratio": round(observed_expected / expected_count, 9) if expected_count else None,
        "completeness_status": "COMPLETE_EXPECTED_OPEN" if missing_count == 0 else "INCOMPLETE_EXPECTED_OPEN",
        "final_status": final_status,
        "missing_cause_minutes": dict(run_causes),
        "prelaunch_missing_cause_minutes": dict(pre_causes),
        "postlaunch_missing_cause_minutes": dict(post_causes),
        "regime_segments": regime_segments,
        "dst_transitions": dst_transitions_for_month(year, int(month[5:])),
        "missing_run_details": run_records,
    }


# ----------------------------------------------------------------------
# Strict OHLCV validation
# ----------------------------------------------------------------------
def validate_csv_file(path: Path, month: str, side: str) -> dict[str, Any]:
    start_ms, end_ms = month_window_ms(month)
    digest = hashlib.sha256()
    size = 0
    data_lines = 0
    blank_lines = 0
    rows = 0
    valid_rows = 0
    errors: Counter[str] = Counter()
    error_samples: list[dict[str, Any]] = []
    duplicates = 0
    duplicate_exact_rows = 0
    out_of_order = 0
    non_minute = 0
    out_of_month = 0
    non_positive = 0
    negative_volume = 0
    geometry_errors = 0
    non_numeric = 0
    non_finite = 0
    zero_volume_rows = 0
    zero_volume_flat_rows = 0
    zero_volume_nonflat_rows: list[dict[str, Any]] = []
    flat_positive_volume_rows = 0
    flat_positive_samples: list[dict[str, Any]] = []
    active_rows = 0
    timestamps: list[int] = []
    opens: list[float] = []
    highs: list[float] = []
    lows: list[float] = []
    closes: list[float] = []
    volumes: list[float] = []
    prev_ts: int | None = None
    prev_line: bytes | None = None
    header_ok = False
    first_ts: int | None = None
    last_ts: int | None = None

    def add_error(kind: str, line_no: int, detail: str, ts: int | None = None) -> None:
        errors[kind] += 1
        if len(error_samples) < 50:
            error_samples.append({
                "line": line_no,
                "timestamp_ms": ts,
                "timestamp_utc": ms_to_iso(ts) if ts is not None else None,
                "kind": kind,
                "detail": detail,
            })

    with path.open("rb") as stream:
        header = stream.readline()
        digest.update(header)
        size += len(header)
        header_ok = header.rstrip(b"\r\n") == EXPECTED_HEADER
        if not header_ok:
            add_error("HEADER_MISMATCH", 1, repr(header[:120]))
        for line_no, raw in enumerate(stream, start=2):
            digest.update(raw)
            size += len(raw)
            stripped = raw.rstrip(b"\r\n")
            if not stripped.strip():
                blank_lines += 1
                add_error("BLANK_LINE", line_no, "blank data line")
                continue
            data_lines += 1
            rows += 1
            parts = stripped.split(b",")
            if len(parts) != 6:
                add_error("FIELD_COUNT", line_no, f"expected 6 fields, got {len(parts)}")
                continue
            ts_field = parts[0].strip()
            if not re.fullmatch(rb"-?\d+", ts_field):
                add_error("TIMESTAMP_NOT_INTEGER", line_no, repr(parts[0][:80]))
                continue
            try:
                ts = int(ts_field)
            except ValueError:
                add_error("TIMESTAMP_NOT_INTEGER", line_no, repr(parts[0][:80]))
                continue
            if first_ts is None:
                first_ts = ts
            last_ts = ts
            if ts % ONE_MINUTE_MS != 0:
                non_minute += 1
                add_error("TIMESTAMP_NOT_MINUTE_ALIGNED", line_no, f"ts={ts} remainder={ts % ONE_MINUTE_MS}", ts)
            if ts < start_ms or ts >= end_ms:
                out_of_month += 1
                add_error("TIMESTAMP_OUTSIDE_FILE_MONTH", line_no, f"ts={ts} month={month}", ts)
            if prev_ts is not None:
                if ts == prev_ts:
                    duplicates += 1
                    if stripped == prev_line:
                        duplicate_exact_rows += 1
                        add_error("DUPLICATE_ROW", line_no, "identical timestamp and row", ts)
                    else:
                        add_error("DUPLICATE_TIMESTAMP", line_no, "timestamp repeated with different values", ts)
                elif ts < prev_ts:
                    out_of_order += 1
                    add_error("TIMESTAMP_OUT_OF_ORDER", line_no, f"ts={ts} < previous={prev_ts}", ts)
            prev_ts = ts
            prev_line = stripped

            values: list[float] = []
            bad_numeric = False
            for idx, field in enumerate(parts[1:], start=1):
                text = field.strip()
                if not text:
                    bad_numeric = True
                    non_numeric += 1
                    add_error("NON_NUMERIC_VALUE", line_no, f"empty OHLCV field {idx}", ts)
                    break
                try:
                    val = float(text)
                except ValueError:
                    bad_numeric = True
                    non_numeric += 1
                    add_error("NON_NUMERIC_VALUE", line_no, f"field {idx}={text[:60]!r}", ts)
                    break
                if not math.isfinite(val):
                    non_finite += 1
                    add_error("NON_FINITE_VALUE", line_no, f"field {idx}={text[:60]!r}", ts)
                    bad_numeric = True
                    break
                values.append(val)
            if bad_numeric:
                continue
            o, h, l, c, v = values

            row_errors = 0
            if o <= 0 or h <= 0 or l <= 0 or c <= 0:
                non_positive += 1
                row_errors += 1
                add_error("NON_POSITIVE_PRICE", line_no, f"OHLC=({o},{h},{l},{c})", ts)
            if v < 0:
                negative_volume += 1
                row_errors += 1
                add_error("NEGATIVE_VOLUME", line_no, f"volume={v}", ts)
            if h < max(o, c, l) or l > min(o, c, h) or h < l:
                geometry_errors += 1
                row_errors += 1
                add_error("OHLC_GEOMETRY", line_no, f"O={o} H={h} L={l} C={c}", ts)
            if row_errors:
                continue
            valid_rows += 1
            timestamps.append(ts)
            opens.append(o)
            highs.append(h)
            lows.append(l)
            closes.append(c)
            volumes.append(v)

            if v == 0:
                zero_volume_rows += 1
                if o == h == l == c:
                    zero_volume_flat_rows += 1
                else:
                    zero_volume_nonflat_rows.append({
                        "file": path.name,
                        "side": side,
                        "month": month,
                        "line": line_no,
                        "timestamp_ms": ts,
                        "timestamp_utc": ms_to_iso(ts),
                        "open": o, "high": h, "low": l, "close": c, "volume": v,
                    })
                    active_rows += 1
            elif not (o == h == l == c):
                active_rows += 1
            elif o == h == l == c:
                flat_positive_volume_rows += 1
                if len(flat_positive_samples) < 100:
                    flat_positive_samples.append({
                        "file": path.name, "side": side, "month": month,
                        "line": line_no, "timestamp_utc": ms_to_iso(ts),
                        "open": o, "high": h, "low": l, "close": c, "volume": v,
                    })

    result = {
        "file": path.name,
        "month": month,
        "side": side,
        "bytes": size,
        "sha256": digest.hexdigest(),
        "header_ok": header_ok,
        "data_lines": data_lines,
        "rows": rows,
        "valid_rows": valid_rows,
        "blank_lines": blank_lines,
        "first_timestamp_ms": first_ts,
        "first_timestamp_utc": ms_to_iso(first_ts) if first_ts is not None else None,
        "last_timestamp_ms": last_ts,
        "last_timestamp_utc": ms_to_iso(last_ts) if last_ts is not None else None,
        "duplicate_timestamps": duplicates,
        "duplicate_exact_rows": duplicate_exact_rows,
        "out_of_order_timestamps": out_of_order,
        "non_minute_timestamps": non_minute,
        "out_of_month_timestamps": out_of_month,
        "non_numeric_values": non_numeric,
        "non_finite_values": non_finite,
        "non_positive_price_rows": non_positive,
        "negative_volume_rows": negative_volume,
        "ohlc_geometry_error_rows": geometry_errors,
        "zero_volume_rows": zero_volume_rows,
        "zero_volume_flat_rows": zero_volume_flat_rows,
        "zero_volume_nonflat_rows": len(zero_volume_nonflat_rows),
        "flat_positive_volume_rows": flat_positive_volume_rows,
        "active_rows": active_rows,
        "error_counts": dict(errors),
        "error_total": int(sum(errors.values())),
        "error_samples": error_samples,
        "_zero_volume_nonflat_rows": zero_volume_nonflat_rows,
        "_flat_positive_samples": flat_positive_samples,
        "_timestamps": timestamps,
        "_ohlc": (opens, highs, lows, closes, volumes),
    }
    return result


def compare_bid_ask_arrays(bid_res: dict[str, Any], ask_res: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    bts = np.asarray(bid_res["_timestamps_np"], dtype=np.int64)
    ats = np.asarray(ask_res["_timestamps_np"], dtype=np.int64)
    identical = len(bts) == len(ats) and bool(np.array_equal(bts, ats))
    if not identical:
        bid_only = np.setdiff1d(bts, ats, assume_unique=False)
        ask_only = np.setdiff1d(ats, bts, assume_unique=False)
        return {
            "identical_timestamps": False,
            "bid_only": int(len(bid_only)),
            "ask_only": int(len(ask_only)),
            "bid_only_sample": [ms_to_iso(int(x)) for x in bid_only[:10]],
            "ask_only_sample": [ms_to_iso(int(x)) for x in ask_only[:10]],
            "negative_spread_rows": None,
            "errors": [f"BID/ASK timestamp mismatch in {bid_res['month']}"],
        }
    bo, bh, bl, bc, bv = (np.asarray(a, dtype=np.float64) for a in bid_res["_ohlc_np"])
    ao, ah, al, ac, av = (np.asarray(a, dtype=np.float64) for a in ask_res["_ohlc_np"])
    neg_o = ao < bo
    neg_h = ah < bh
    neg_l = al < bl
    neg_c = ac < bc
    any_neg = neg_o | neg_h | neg_l | neg_c
    close_spread = ac - bc
    sample_rows = []
    if any_neg.any():
        idx = np.where(any_neg)[0][:20]
        for i in idx:
            sample_rows.append({
                "timestamp_utc": ms_to_iso(int(bts[i])),
                "bid": [float(bo[i]), float(bh[i]), float(bl[i]), float(bc[i])],
                "ask": [float(ao[i]), float(ah[i]), float(al[i]), float(ac[i])],
            })
        errors.append(f"negative BID/ASK spread rows in {bid_res['month']}: {int(any_neg.sum())}")
    return {
        "identical_timestamps": True,
        "bid_only": 0,
        "ask_only": 0,
        "negative_spread_rows": int(any_neg.sum()),
        "negative_spread_by_field": {
            "open": int(neg_o.sum()), "high": int(neg_h.sum()),
            "low": int(neg_l.sum()), "close": int(neg_c.sum()),
        },
        "zero_close_spread_rows": int((close_spread == 0).sum()),
        "negative_close_spread_rows": int((close_spread < 0).sum()),
        "mean_close_spread": float(close_spread.mean()) if len(close_spread) else None,
        "min_close_spread": float(close_spread.min()) if len(close_spread) else None,
        "max_close_spread": float(close_spread.max()) if len(close_spread) else None,
        "volume_diff_rows": int((av != bv).sum()),
        "negative_spread_sample": sample_rows,
        "errors": errors,
    }


# ----------------------------------------------------------------------
# DST helpers
# ----------------------------------------------------------------------
def dst_transitions_for_month(year: int, month: int) -> list[dict[str, Any]]:
    start = datetime(year, month, 1, tzinfo=timezone.utc)
    end = datetime(year + (month == 12), 1 if month == 12 else month + 1, 1, tzinfo=timezone.utc)
    # Detect UTC hours where the New York UTC offset changes.
    transitions: list[dict[str, Any]] = []
    prev_hour = start
    prev_offset = prev_hour.astimezone(NEW_YORK).utcoffset()
    cursor = start + timedelta(hours=1)
    while cursor < end:
        offset = cursor.astimezone(NEW_YORK).utcoffset()
        if offset != prev_offset:
            local_before = (cursor - timedelta(hours=1)).astimezone(NEW_YORK)
            local_after = cursor.astimezone(NEW_YORK)
            transitions.append({
                "utc": cursor.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "kind": "spring_forward" if offset > prev_offset else "fall_back",
                "offset_before_hours": prev_offset.total_seconds() / 3600.0,
                "offset_after_hours": offset.total_seconds() / 3600.0,
                "local_before": local_before.isoformat(),
                "local_after": local_after.isoformat(),
                "historical_rule": "pre-2007 US rule" if year < 2007 else "2007+ US rule",
            })
        prev_offset = offset
        cursor += timedelta(hours=1)
    return transitions


# ----------------------------------------------------------------------
# Main audit pipeline
# ----------------------------------------------------------------------
def run_audit(archive: Path, out_dir: Path, calendar_dir: Path,
              overrides_path: Path | None = None, keep_extract: bool = False) -> dict[str, Any]:
    started = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)
    archive = archive.resolve()
    if not archive.is_file():
        raise RuntimeError(f"archive not found: {archive}")
    archive_sha_before = sha256_file(archive)
    sidecar = archive.with_name(archive.name + ".sha256")
    sidecar_sha = sidecar.read_text(encoding="utf-8").split()[0] if sidecar.is_file() else None

    temp_root = Path(tempfile.mkdtemp(prefix="xauusd_complete_archive_audit_"))
    extract_dir = temp_root / "extracted"
    try:
        safe_extract(archive, extract_dir)
        root = extract_dir / ARCHIVE_ROOT
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        records = manifest["files"]
        by_key = {(r["month"], r["side"]): r for r in records}
        pre_rel_paths = [r["path"] for r in records] + ["README.md", "manifest.json", "manifest.csv", "SHA256SUMS.txt"]
        pre_hashes = hash_tree(root, pre_rel_paths)
        meta, manifest_info = verify_metadata(root, pre_hashes, archive.name, archive_sha_before, sidecar_sha)
        sums = manifest_info["sums"]

        model = SessionModel(calendar_dir, overrides_path)
        months = month_list()

        # Validate every CSV and compare BID/ASK per month.
        file_results: list[dict[str, Any]] = []
        zero_nonflat_all: list[dict[str, Any]] = []
        flat_positive_samples: list[dict[str, Any]] = []
        bid_ask_monthly: list[dict[str, Any]] = []
        bid_ts_parts: list[np.ndarray] = []
        ask_ts_parts: list[np.ndarray] = []
        validation_errors: list[str] = []
        global_error_counts: Counter[str] = Counter()
        aggregate = {
            "files": 0, "rows_bid": 0, "rows_ask": 0, "bytes_bid": 0, "bytes_ask": 0,
            "zero_volume_rows_bid": 0, "zero_volume_rows_ask": 0,
            "zero_volume_flat_rows_bid": 0, "zero_volume_flat_rows_ask": 0,
            "zero_volume_nonflat_rows_bid": 0, "zero_volume_nonflat_rows_ask": 0,
            "flat_positive_volume_rows_bid": 0, "flat_positive_volume_rows_ask": 0,
            "active_rows_bid": 0, "active_rows_ask": 0,
        }
        bid_ask_totals = {
            "months_identical_timestamps": 0,
            "negative_spread_rows": 0,
            "negative_spread_by_field": {"open": 0, "high": 0, "low": 0, "close": 0},
            "zero_close_spread_rows": 0,
            "volume_diff_rows": 0,
            "mean_close_spread_sum": 0.0,
            "mean_close_spread_months": 0,
            "min_close_spread": None,
            "max_close_spread": None,
            "negative_spread_samples": [],
        }

        for month in months:
            month_records: dict[str, dict[str, Any]] = {}
            month_arrays: dict[str, dict[str, Any]] = {}
            for side in ("BID", "ASK"):
                record = by_key[(month, side)]
                path = root / record["path"]
                res = validate_csv_file(path, month, side)
                # Manifest / checksum checks.
                if res["sha256"] != record["sha256"]:
                    validation_errors.append(f"{side} {month}: SHA-256 differs from manifest")
                if res["bytes"] != record["bytes"]:
                    validation_errors.append(f"{side} {month}: byte size differs from manifest")
                if res["rows"] != record["rows"]:
                    validation_errors.append(f"{side} {month}: row count differs from manifest")
                if res["first_timestamp_ms"] != record["first_timestamp_ms"]:
                    validation_errors.append(f"{side} {month}: first timestamp differs from manifest")
                if res["last_timestamp_ms"] != record["last_timestamp_ms"]:
                    validation_errors.append(f"{side} {month}: last timestamp differs from manifest")
                if sums.get(record["path"]) != res["sha256"]:
                    validation_errors.append(f"{side} {month}: SHA-256 differs from SHA256SUMS")
                if res["error_total"]:
                    validation_errors.append(f"{side} {month}: {res['error_total']} validation errors")
                    for kind, count in res["error_counts"].items():
                        global_error_counts[kind] += count
                zero_nonflat_all.extend(res.pop("_zero_volume_nonflat_rows"))
                flat_positive_samples.extend(res.pop("_flat_positive_samples"))
                ts_list = res.pop("_timestamps")
                ohlc = res.pop("_ohlc")
                res["_timestamps_np"] = np.asarray(ts_list, dtype=np.int64)
                res["_ohlc_np"] = tuple(np.asarray(a, dtype=np.float64) for a in ohlc)
                # Store per-file record without heavy arrays or internal keys.
                file_record = {k: v for k, v in res.items() if not k.startswith("_")}
                file_record["manifest_sha256_match"] = res["sha256"] == record["sha256"]
                file_record["pre_post_unchanged"] = pre_hashes.get(record["path"], {}).get("sha256") == res["sha256"]
                file_results.append(file_record)
                month_records[side] = file_record
                month_arrays[side] = res
                aggregate["files"] += 1
                key_side = side.lower()
                aggregate[f"rows_{key_side}"] += res["rows"]
                aggregate[f"bytes_{key_side}"] += res["bytes"]
                aggregate[f"zero_volume_rows_{key_side}"] += res["zero_volume_rows"]
                aggregate[f"zero_volume_flat_rows_{key_side}"] += res["zero_volume_flat_rows"]
                aggregate[f"zero_volume_nonflat_rows_{key_side}"] += res["zero_volume_nonflat_rows"]
                aggregate[f"flat_positive_volume_rows_{key_side}"] += res["flat_positive_volume_rows"]
                aggregate[f"active_rows_{key_side}"] += res["active_rows"]
            bid_ts_parts.append(month_arrays["BID"]["_timestamps_np"])
            ask_ts_parts.append(month_arrays["ASK"]["_timestamps_np"])
            cross = compare_bid_ask_arrays(month_arrays["BID"], month_arrays["ASK"])
            cross["month"] = month
            if not cross["identical_timestamps"]:
                validation_errors.extend(cross.get("errors", []))
            else:
                bid_ask_totals["months_identical_timestamps"] += 1
                bid_ask_totals["negative_spread_rows"] += cross["negative_spread_rows"]
                for field in ("open", "high", "low", "close"):
                    bid_ask_totals["negative_spread_by_field"][field] += cross["negative_spread_by_field"][field]
                bid_ask_totals["zero_close_spread_rows"] += cross["zero_close_spread_rows"]
                bid_ask_totals["volume_diff_rows"] += cross["volume_diff_rows"]
                if cross["mean_close_spread"] is not None:
                    bid_ask_totals["mean_close_spread_sum"] += cross["mean_close_spread"]
                    bid_ask_totals["mean_close_spread_months"] += 1
                    if bid_ask_totals["min_close_spread"] is None or cross["min_close_spread"] < bid_ask_totals["min_close_spread"]:
                        bid_ask_totals["min_close_spread"] = cross["min_close_spread"]
                    if bid_ask_totals["max_close_spread"] is None or cross["max_close_spread"] > bid_ask_totals["max_close_spread"]:
                        bid_ask_totals["max_close_spread"] = cross["max_close_spread"]
                if cross["negative_spread_sample"] and len(bid_ask_totals["negative_spread_samples"]) < 30:
                    bid_ask_totals["negative_spread_samples"].extend(cross["negative_spread_sample"][:30])
            if cross.get("errors"):
                validation_errors.extend(cross["errors"])
            bid_ask_monthly.append(cross)
            # Release heavy arrays for this month.
            del month_arrays

        bid_ts_all = np.concatenate(bid_ts_parts) if bid_ts_parts else np.array([], dtype=np.int64)
        ask_ts_all = np.concatenate(ask_ts_parts) if ask_ts_parts else np.array([], dtype=np.int64)
        bid_ts_parts.clear()
        ask_ts_parts.clear()
        global_identical = len(bid_ts_all) == len(ask_ts_all) and bool(np.array_equal(bid_ts_all, ask_ts_all))
        global_diffs = np.diff(bid_ts_all) if len(bid_ts_all) > 1 else np.array([], dtype=np.int64)
        global_order = {
            "strictly_increasing": bool(np.all(global_diffs > 0)),
            "duplicate_timestamps": int((global_diffs == 0).sum()),
            "out_of_order_steps": int((global_diffs < 0).sum()),
            "non_minute_steps": int(((global_diffs % ONE_MINUTE_MS) != 0).sum()) if len(global_diffs) else 0,
            "first_timestamp_utc": ms_to_iso(int(bid_ts_all[0])) if len(bid_ts_all) else None,
            "last_timestamp_utc": ms_to_iso(int(bid_ts_all[-1])) if len(bid_ts_all) else None,
            "rows_bid": int(len(bid_ts_all)),
            "rows_ask": int(len(ask_ts_all)),
            "bid_ask_timestamps_identical": global_identical,
        }

        # --------------------------------------------------------------
        # Expected-open coverage per month + DST checks
        # --------------------------------------------------------------
        monthly_rows: list[dict[str, Any]] = []
        monthly_missing_parts: list[np.ndarray] = []
        monthly_missing_runs_all: list[dict[str, Any]] = []
        for month in months:
            year, mon = int(month[:4]), int(month[5:])
            m_start, m_end = month_window_ts(month)
            window_start = max(m_start, COVERAGE_START_UTC) if month == "2003-05" else m_start
            window_start_ms = dt_to_ms(window_start)
            month_end_ms = dt_to_ms(m_end)
            expected_series = model.session_open_minute_series(window_start, m_end)
            expected_ms = (expected_series.index.tz_convert("UTC").asi8 // 1_000_000).astype(np.int64)[
                expected_series.to_numpy() == 1
            ]
            expected_ms.sort()
            observed = bid_ts_all[(bid_ts_all >= window_start_ms) & (bid_ts_all < month_end_ms)]
            pos = np.searchsorted(observed, expected_ms)
            pos_clip = np.clip(pos, 0, max(len(observed) - 1, 0))
            if len(observed):
                present_mask = (pos < len(observed)) & (observed[pos_clip] == expected_ms)
            else:
                present_mask = np.zeros(len(expected_ms), dtype=bool)
            monthly_missing_parts.append(expected_ms[~present_mask])
            row = build_monthly_row(month, year, window_start_ms, month_end_ms,
                                    expected_ms, present_mask, model)
            monthly_rows.append(row)
            monthly_missing_runs_all.extend(row["missing_run_details"])

        missing_all_ms = np.sort(np.concatenate(monthly_missing_parts)) if monthly_missing_parts else np.array([], dtype=np.int64)

        # --------------------------------------------------------------
        # All timestamp gaps and classification of the 812 unclassified gaps
        # --------------------------------------------------------------
        gap_indices = np.where(global_diffs > ONE_MINUTE_MS)[0]
        all_gaps: list[dict[str, Any]] = []
        classified_gaps: list[dict[str, Any]] = []
        for gap_no, idx in enumerate(gap_indices, start=1):
            last_present = int(bid_ts_all[idx])
            next_present = int(bid_ts_all[idx + 1])
            missing_start = last_present + ONE_MINUTE_MS
            missing_minutes = (next_present - last_present) // ONE_MINUTE_MS - 1
            last_dt = ms_to_dt(last_present)
            next_dt = ms_to_dt(next_present)
            kind = model.is_expected_regular_closure(last_dt, next_dt)
            start_month = f"{last_dt.year:04d}-{last_dt.month:02d}"
            end_month = f"{next_dt.year:04d}-{next_dt.month:02d}"
            gap = {
                "gap_id": gap_no,
                "last_present_ms": last_present,
                "next_present_ms": next_present,
                "last_present_utc": ms_to_iso(last_present),
                "next_present_utc": ms_to_iso(next_present),
                "missing_start_utc": ms_to_iso(missing_start),
                "missing_end_inclusive_utc": ms_to_iso(next_present - ONE_MINUTE_MS),
                "missing_minutes": int(missing_minutes),
                "month": start_month,
                "end_month": end_month,
                "year": last_dt.year,
                "crosses_month_boundary": start_month != end_month,
                "crosses_year_boundary": last_dt.year != next_dt.year,
                "prelaunch_unverified": missing_start < LAUNCH_MS,
                "last_present_weekday_utc": last_dt.strftime("%A"),
                "next_present_weekday_utc": next_dt.strftime("%A"),
                "model_closure_class": kind,
                "model_classified": kind is not None,
                "expected_open_missing_minutes": int(
                    np.searchsorted(missing_all_ms, next_present) - np.searchsorted(missing_all_ms, missing_start)
                ),
            }
            local_missing_start = ms_to_dt(missing_start).astimezone(NEW_YORK)
            is_session_end_expected_open = (
                kind is not None
                and gap["expected_open_missing_minutes"] == 1
                and is_expected_open_at_session_end(missing_start, missing_start + ONE_MINUTE_MS)
            )
            gap["missing_start_new_york_local"] = local_missing_start.strftime("%Y-%m-%dT%H:%M:%S%z")
            gap["session_end_expected_open_minutes"] = 1 if is_session_end_expected_open else 0
            gap["session_end_status"] = STATUS_SESSION_END if is_session_end_expected_open else None
            gap["session_end_possible_data_gap"] = bool(is_session_end_expected_open)
            all_gaps.append(gap)
            if kind is None:
                # Minute-level partition of the gap.
                remaining = [(missing_start, next_present)]
                total_ms = next_present - missing_start

                def take(layer: list[tuple[int, int]]) -> int:
                    nonlocal remaining
                    taken = overlap_ms(remaining, layer)
                    remaining = subtract_ms(remaining, layer)
                    return taken // ONE_MINUTE_MS

                official_min = take(model.official_holiday_intervals)
                halt_min = take(model.trading_halt_intervals)
                remaining_before_live = list(remaining)
                live_closure_min = take(model.live_regular_closure_intervals)
                filler_min = overlap_ms(remaining_before_live, model.live_filler_intervals) // ONE_MINUTE_MS
                archive_derived_min = take(model.archive_derived_intervals)
                holiday_fallback_min = take(model.holiday_fallback_intervals)
                pre_min = 0
                live_intervals: list[tuple[int, int]] = []
                for s, e in remaining:
                    if s < LAUNCH_MS:
                        cut = min(e, LAUNCH_MS)
                        pre_min += (cut - s) // ONE_MINUTE_MS
                        if e > LAUNCH_MS:
                            live_intervals.append((LAUNCH_MS, e))
                    else:
                        live_intervals.append((s, e))
                unresolved_live_min = sum((e - s) // ONE_MINUTE_MS for s, e in live_intervals)
                # Verify partition.
                partition_total = (official_min + halt_min + live_closure_min + archive_derived_min +
                                   holiday_fallback_min + pre_min + unresolved_live_min)
                partition_ok = partition_total == missing_minutes
                is_weekly_profile = (
                    gap["prelaunch_unverified"]
                    and last_dt.weekday() == 4
                    and next_dt.weekday() in (6, 0)
                    and next_dt.hour == 0 and next_dt.minute == 0
                    and missing_minutes > 600
                )
                if pre_min == missing_minutes:
                    category = CATEGORY_UNKNOWN
                    subcategory = "PRE_LAUNCH_WEEKLY_PROFILE" if is_weekly_profile else "PRE_LAUNCH_IN_SESSION_HOLE"
                elif unresolved_live_min == 0 and archive_derived_min == 0 and holiday_fallback_min == 0:
                    if official_min > 0:
                        category = CATEGORY_HOLIDAY
                    elif halt_min > 0:
                        category = CATEGORY_HALT
                    elif live_closure_min > 0:
                        category = CATEGORY_CLOSURE
                    else:
                        category = CATEGORY_UNKNOWN
                    subcategory = category
                else:
                    if unresolved_live_min > 0:
                        category = CATEGORY_EXTRACTION
                        subcategory = "UNRESOLVED_LIVE_ACTIVE_MISSING_POSSIBLE_EXTRACTION_OR_SOURCE_GAP"
                    elif archive_derived_min > 0:
                        category = CATEGORY_ARCHIVE_DERIVED
                        subcategory = CATEGORY_ARCHIVE_DERIVED
                    elif holiday_fallback_min > 0:
                        category = CATEGORY_CLOSURE
                        subcategory = "US_HOLIDAY_FALLBACK_CLOSURE"
                    else:
                        category = CATEGORY_UNKNOWN
                        subcategory = CATEGORY_UNKNOWN
                classified = dict(gap)
                classified.update({
                    "official_holiday_minutes": official_min,
                    "trading_halt_minutes": halt_min,
                    "live_regular_closure_minutes": live_closure_min,
                    "live_filler_rows_missing_minutes": filler_min,
                    "archive_derived_closure_minutes": archive_derived_min,
                    "us_holiday_fallback_minutes": holiday_fallback_min,
                    "prelaunch_unverified_minutes": pre_min,
                    "unresolved_live_missing_minutes": unresolved_live_min,
                    "partition_ok": partition_ok,
                    "prelaunch_weekly_profile": is_weekly_profile,
                    "category": category,
                    "subcategory": subcategory,
                })
                classified_gaps.append(classified)

        unclassified_runs = len(classified_gaps)
        unclassified_minutes = sum(g["missing_minutes"] for g in classified_gaps)
        category_minutes: Counter[str] = Counter()
        category_run_counts: Counter[str] = Counter()
        category_runs_touching: Counter[str] = Counter()
        subcategory_minutes: Counter[str] = Counter()
        subcategory_runs: Counter[str] = Counter()
        for g in classified_gaps:
            subcategory_minutes[g["subcategory"]] += g["missing_minutes"]
            subcategory_runs[g["subcategory"]] += 1
            category_minutes[g["category"]] += g["missing_minutes"]
            category_run_counts[g["category"]] += 1
            for key in ("official_holiday_minutes", "trading_halt_minutes", "live_regular_closure_minutes",
                        "archive_derived_closure_minutes", "us_holiday_fallback_minutes",
                        "prelaunch_unverified_minutes", "unresolved_live_missing_minutes"):
                if g[key] > 0:
                    category_runs_touching[key] += 1
        # Minute-level totals across all 812 unclassified gaps (disjoint partition).
        # Note: live filler rows are a subset of normal live closure, not an
        # additional partition member; exclude them from the disjoint sum.
        minute_totals = {
            "official_market_holiday": sum(g["official_holiday_minutes"] for g in classified_gaps),
            "trading_halt_or_session_change": sum(g["trading_halt_minutes"] for g in classified_gaps),
            "normal_market_closure_live": sum(g["live_regular_closure_minutes"] for g in classified_gaps),
            "of_which_live_filler_rows_normally_emitted": sum(g["live_filler_rows_missing_minutes"] for g in classified_gaps),
            "unknown_archive_derived_closure": sum(g["archive_derived_closure_minutes"] for g in classified_gaps),
            "us_holiday_fallback_closure": sum(g["us_holiday_fallback_minutes"] for g in classified_gaps),
            "unknown_prelaunch_unverified": sum(g["prelaunch_unverified_minutes"] for g in classified_gaps),
            "unresolved_live_missing_active_possible_extraction_or_source_gap": sum(
                g["unresolved_live_missing_minutes"] for g in classified_gaps
            ),
            "real_data_gap_confirmed_at_source": 0,
        }
        disjoint_keys = [
            "official_market_holiday", "trading_halt_or_session_change",
            "normal_market_closure_live", "unknown_archive_derived_closure",
            "us_holiday_fallback_closure", "unknown_prelaunch_unverified",
            "unresolved_live_missing_active_possible_extraction_or_source_gap",
            "real_data_gap_confirmed_at_source",
        ]
        minute_partition_sum = int(sum(minute_totals[k] for k in disjoint_keys))
        partition_ok = minute_partition_sum == unclassified_minutes
        prelaunch_classified = [g for g in classified_gaps if g["prelaunch_unverified_minutes"] > 0]
        live_classified = [g for g in classified_gaps if not g["prelaunch_unverified"]]
        prelaunch_partition = {
            "runs": len(prelaunch_classified),
            "minutes": sum(g["missing_minutes"] for g in prelaunch_classified),
            "expected_open_missing_minutes": sum(g["expected_open_missing_minutes"] for g in prelaunch_classified),
            "unknown_prelaunch_unverified_minutes": sum(g["prelaunch_unverified_minutes"] for g in prelaunch_classified),
        }
        live_partition = {
            "runs": len(live_classified),
            "minutes": sum(g["missing_minutes"] for g in live_classified),
            "official_market_holiday_minutes": sum(g["official_holiday_minutes"] for g in live_classified),
            "trading_halt_minutes": sum(g["trading_halt_minutes"] for g in live_classified),
            "normal_market_closure_live_minutes": sum(g["live_regular_closure_minutes"] for g in live_classified),
            "of_which_live_filler_rows_normally_emitted": sum(g["live_filler_rows_missing_minutes"] for g in live_classified),
            "unresolved_live_missing_minutes": sum(g["unresolved_live_missing_minutes"] for g in live_classified),
            "expected_open_missing_minutes": sum(g["expected_open_missing_minutes"] for g in live_classified),
            "unresolved_expected_open_minutes": sum(g["unresolved_live_missing_minutes"] for g in live_classified),
            "gaps_with_official_holiday": sum(1 for g in live_classified if g["official_holiday_minutes"] > 0),
            "gaps_with_regular_closure": sum(1 for g in live_classified if g["live_regular_closure_minutes"] > 0),
        }
        sub_weekly_minutes = sum(g["missing_minutes"] for g in classified_gaps if g["prelaunch_weekly_profile"])
        sub_weekly_runs = sum(1 for g in classified_gaps if g["prelaunch_weekly_profile"])
        sub_pre_hole_minutes = sum(
            g["missing_minutes"] for g in classified_gaps
            if g["category"] == CATEGORY_UNKNOWN and not g["prelaunch_weekly_profile"]
        )
        sub_pre_hole_runs = sum(
            1 for g in classified_gaps
            if g["category"] == CATEGORY_UNKNOWN and not g["prelaunch_weekly_profile"]
        )

        # --------------------------------------------------------------
        # Pre-2011 provenance statistics
        # --------------------------------------------------------------
        provenance_months = [r for r in monthly_rows if r["month"] <= LAUNCH_MONTH]
        prelaunch_only_months = [r for r in provenance_months if r["regime"] == REGIME_PRE_LAUNCH]
        transition_months = [r for r in provenance_months if r["regime"] == REGIME_TRANSITION]
        provenance_month_set = {r["month"] for r in provenance_months}
        prelaunch_files = [r for r in file_results if r["month"] in provenance_month_set]
        prelaunch_by_year: dict[str, dict[str, Any]] = {}
        for r in provenance_months:
            y = str(r["year"])
            entry = prelaunch_by_year.setdefault(y, {
                "year": r["year"], "months": 0, "pure_prelaunch_months": 0, "transition_months": 0,
                "bid_files": 0, "rows_per_side": 0, "bytes_per_side": 0,
                "incomplete_months": 0, "incomplete_prelaunch_months": 0, "incomplete_transition_months": 0,
                "missing_expected_open_minutes": 0, "missing_prelaunch_minutes": 0,
                "missing_postlaunch_minutes": 0, "missing_runs": 0,
                "zero_volume_flat_rows_per_side": 0, "zero_volume_nonflat_rows_per_side": 0,
                "active_rows_per_side": 0, "sunday_rows_per_side": 0, "saturday_rows_per_side": 0,
            })
            entry["months"] += 1
            if r["regime"] == REGIME_PRE_LAUNCH:
                entry["pure_prelaunch_months"] += 1
            elif r["regime"] == REGIME_TRANSITION:
                entry["transition_months"] += 1
            is_incomplete = bool(r["missing_expected_open_minutes"])
            entry["incomplete_months"] += 1 if is_incomplete else 0
            if is_incomplete and r["regime"] == REGIME_PRE_LAUNCH:
                entry["incomplete_prelaunch_months"] += 1
            if is_incomplete and r["regime"] == REGIME_TRANSITION:
                entry["incomplete_transition_months"] += 1
            entry["missing_expected_open_minutes"] += r["missing_expected_open_minutes"]
            entry["missing_prelaunch_minutes"] += r["prelaunch_missing_expected_open_minutes"]
            entry["missing_postlaunch_minutes"] += r["postlaunch_missing_expected_open_minutes"]
            entry["missing_runs"] += r["missing_runs"]
        for fr in prelaunch_files:
            y = str(int(fr["month"][:4]))
            if y not in prelaunch_by_year:
                continue
            entry = prelaunch_by_year[y]
            if fr["side"] == "BID":
                entry["bid_files"] += 1
                entry["rows_per_side"] += fr["rows"]
                entry["bytes_per_side"] += fr["bytes"]
                entry["zero_volume_flat_rows_per_side"] += fr["zero_volume_flat_rows"]
                entry["zero_volume_nonflat_rows_per_side"] += fr["zero_volume_nonflat_rows"]
                entry["active_rows_per_side"] += fr["active_rows"]
        pre_launch_bid_ts = bid_ts_all[bid_ts_all < LAUNCH_MS]
        if len(pre_launch_bid_ts):
            day_nums = pre_launch_bid_ts // 86_400_000
            dows = (day_nums + 3) % 7  # Monday=0
            years = pd.to_datetime(pre_launch_bid_ts, unit="ms", utc=True).year.to_numpy()
            for y in sorted(set(years)):
                entry = prelaunch_by_year.get(str(int(y)))
                if entry is None:
                    continue
                mask = years == y
                entry["sunday_rows_per_side"] = int(((dows == 6) & mask).sum())
                entry["saturday_rows_per_side"] = int(((dows == 5) & mask).sum())
        prelaunch_gaps = [g for g in all_gaps if g["prelaunch_unverified"]]
        prelaunch_provider_meta = []
        for path in sorted(calendar_dir.glob("dukascopy_xauusd_breaks_*.json")):
            d = json.loads(path.read_text(encoding="utf-8"))
            prelaunch_provider_meta.append({
                "file": path.name,
                "calendar_scope": d.get("calendar_scope"),
                "query_window_start_utc": d.get("query_window_start_utc"),
                "query_window_end_exclusive_utc": d.get("query_window_end_exclusive_utc"),
                "entries": len(d.get("entries", [])),
                "source": d.get("source"),
                "source_url": d.get("source_url"),
            })
        override_dates = [x["start"].isoformat() for x in model.documented_closures if x["start"] is not None]
        provenance = {
            "months": len(provenance_months),
            "calendar_month_range": [provenance_months[0]["month"], provenance_months[-1]["month"]],
            "month_range": [provenance_months[0]["month"], provenance_months[-1]["month"]],
            "pure_prelaunch_months": len(prelaunch_only_months),
            "transition_months": len(transition_months),
            "prelaunch_month_range": [prelaunch_only_months[0]["month"], prelaunch_only_months[-1]["month"]],
            "transition_months_list": [r["month"] for r in transition_months],
            "pre_launch_phase_end_utc": GOLD_LIVE_LAUNCH_UTC.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "files": len(prelaunch_files),
            "rows_per_side": int(sum(r["rows_per_side"] for r in prelaunch_by_year.values())),
            "bytes_per_side": int(sum(r["bytes_per_side"] for r in prelaunch_by_year.values())),
            "first_timestamp_utc": monthly_rows[0]["window_start_utc"],
            "last_timestamp_utc": ms_to_iso(int(bid_ts_all[bid_ts_all < LAUNCH_MS][-1])),
            "missing_prelaunch_minutes_per_side": int(sum(r["prelaunch_missing_expected_open_minutes"] for r in provenance_months)),
            "missing_prelaunch_unverified_minutes_per_side": int(sum(r["prelaunch_missing_expected_open_minutes"] for r in provenance_months)),
            "missing_postlaunch_minutes_per_side": int(sum(r["postlaunch_missing_expected_open_minutes"] for r in provenance_months)),
            "missing_postlaunch_active_session_minutes_per_side": int(sum(
                r["postlaunch_missing_cause_minutes"].get("ACTIVE_SESSION_MISSING", 0) for r in provenance_months
            )),
            "missing_expected_open_minutes_per_side": int(sum(r["missing_expected_open_minutes"] for r in provenance_months)),
            "incomplete_months": int(sum(1 for r in provenance_months if r["missing_expected_open_minutes"])),
            "incomplete_prelaunch_months": int(sum(1 for r in prelaunch_only_months if r["missing_expected_open_minutes"])),
            "incomplete_transition_months": int(sum(1 for r in transition_months if r["missing_expected_open_minutes"])),
            "complete_months": int(sum(1 for r in provenance_months if not r["missing_expected_open_minutes"])),
            "gap_runs": len(prelaunch_gaps),
            "gap_minutes": int(sum(g["missing_minutes"] for g in prelaunch_gaps)),
            "weekly_profile_gap_runs": sub_weekly_runs,
            "by_year": [prelaunch_by_year[y] for y in sorted(prelaunch_by_year)],
            "provider_calendar_files": prelaunch_provider_meta,
            "documented_overrides_earliest_start_utc": min(override_dates) if override_dates else None,
            "documented_overrides_file": str(model.overrides_path),
            "documented_overrides_sha256": model.overrides_sha256,
            "launch_guard_utc": GOLD_LIVE_LAUNCH_UTC.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "launch_guard_note": "Exact launch boundary 2011-04-10T22:00:00Z; 2011-04 is split into pre-launch and post-launch phases, with the single 2011-04-21 23:59 UTC missing minute classified as post-launch ACTIVE_SESSION_MISSING.",
            "source_manifest_provider": manifest.get("provider"),
            "source_manifest_coverage": manifest.get("coverage"),
            "verdict": "UNVERIFIED_PRE_LAUNCH",
            "verdict_reasons": [
                "No dated external document in this project specifies pre-2011 XAU/USD session hours or feed provenance.",
                "The dated Dukascopy provider-break calendar starts at 2018-07-04 (query_window_start_utc); the dated override evidence starts in 2011.",
                "The archive shows a different pre-launch row profile (incomplete Sunday coverage, recurring daily 23:xx UTC holes) from the documented live schedule; it cannot be certified as the live schedule.",
                "April 2011 is a mixed LAUNCH_TRANSITION month: the pre-launch phase has 0 missing expected-open minutes, and the one 2011-04-21 23:59 UTC missing minute is post-launch ACTIVE_SESSION_MISSING.",
                "All raw files are byte-consistent with the manifest and UTC timestamps are structurally valid, but structural integrity does not prove historical session semantics.",
            ],
        }

        # --------------------------------------------------------------
        # 2015-07 zero-volume non-flat rows and context
        # --------------------------------------------------------------
        volume_context: dict[str, Any] = {}
        for side in ("BID", "ASK"):
            rows_side = [r for r in zero_nonflat_all if r["side"] == side and r["month"] == "2015-07"]
            rows_side.sort(key=lambda x: x["timestamp_ms"])
            context: list[dict[str, Any]] = []
            path = root / f"{side.lower()}/XAUUSD_2015-07_M1_{side}.csv"
            if rows_side and path.is_file():
                line_nos = {r["line"] for r in rows_side}
                lines = path.read_text(encoding="utf-8").splitlines()
                wanted: set[int] = set()
                for ln in line_nos:
                    for delta in range(-2, 3):
                        wanted.add(ln + delta)
                for ln in sorted(wanted):
                    if 1 <= ln <= len(lines):
                        context.append({"line": ln, "raw": lines[ln - 1]})
            volume_context[side] = {
                "zero_volume_nonflat_rows": rows_side,
                "context_lines": context,
                "file_sha256": next((r["sha256"] for r in file_results if r["month"] == "2015-07" and r["side"] == side), None),
                "file_bytes": next((r["bytes"] for r in file_results if r["month"] == "2015-07" and r["side"] == side), None),
                "file_rows": next((r["rows"] for r in file_results if r["month"] == "2015-07" and r["side"] == side), None),
            }
        # Spread stats for the 17 rows.
        bid17 = {r["timestamp_ms"]: r for r in volume_context["BID"]["zero_volume_nonflat_rows"]}
        ask17 = {r["timestamp_ms"]: r for r in volume_context["ASK"]["zero_volume_nonflat_rows"]}
        spreads: list[dict[str, Any]] = []
        for ts in sorted(set(bid17) & set(ask17)):
            b, a = bid17[ts], ask17[ts]
            spreads.append({
                "timestamp_utc": b["timestamp_utc"],
                "close_spread": round(a["close"] - b["close"], 6),
                "open_spread": round(a["open"] - b["open"], 6),
                "high_spread": round(a["high"] - b["high"], 6),
                "low_spread": round(a["low"] - b["low"], 6),
            })
        volume_report = {
            "archive_total_zero_volume_nonflat_rows": len(zero_nonflat_all),
            "by_side": {side: len([r for r in zero_nonflat_all if r["side"] == side]) for side in ("BID", "ASK")},
            "files_with_warning": sorted({f"{r['month']} {r['side']}" for r in zero_nonflat_all}),
            "july_2015": volume_context,
            "july_2015_spreads": spreads,
            "july_2015_all_spreads_positive": all(
                s["open_spread"] > 0 and s["high_spread"] > 0 and s["low_spread"] > 0 and s["close_spread"] > 0
                for s in spreads
            ) if spreads else None,
            "archive_total_flat_positive_volume_rows": {
                side: aggregate[f"flat_positive_volume_rows_{side.lower()}"] for side in ("BID", "ASK")
            },
            "flat_positive_volume_samples": flat_positive_samples[:50],
            "verdict": "UNRESOLVED_VOLUME_SEMANTICS",
            "volume_definition_verdict": "DOCUMENTED_BEST_BID_BEST_ASK_QUOTE_VOLUME",
            "dukascopy_definition": DUKASCOPY_VOLUME_DEFINITION,
            "bid_ask_volume_difference_is_error": False,
            "volume_is_executed_trade_volume": False,
            "warning_affects_price_only_readiness": False,
            "origin_assessment": (
                "The 17 rows per side are 2015-07-20 09:16-09:32 UTC, consecutive, BID/ASK aligned, "
                "with finite positive non-flat OHLC and volume exactly 0. Adjacent minutes have positive volume. "
                "The archive contains no provider document or independent tick/volume source that explains why "
                "volume is zero while price moves. Possible causes (provider volume aggregation outage, source "
                "field convention, or extraction/formatting) cannot be distinguished from the archive alone."
            ),
            "action_taken": "No volume or OHLC value was changed. Raw rows preserved exactly.",
        }

        # --------------------------------------------------------------
        # Post-run hashes and verification of no raw-data mutation
        # --------------------------------------------------------------
        post_hashes = hash_tree(root, pre_rel_paths)
        archive_sha_after = sha256_file(archive)
        raw_hash_comparison = {
            "archive_path": str(archive),
            "archive_sha256_before": archive_sha_before,
            "archive_sha256_after": archive_sha_after,
            "archive_unchanged": archive_sha_before == archive_sha_after,
            "file_count": len(pre_rel_paths),
            "raw_csv_count": len(records),
            "metadata_count": 4,
            "files_unchanged": sum(
                1 for rel in pre_rel_paths if pre_hashes[rel] == post_hashes[rel]
            ),
            "changed_files": [
                rel for rel in pre_rel_paths if pre_hashes[rel] != post_hashes[rel]
            ],
            "all_files_unchanged": all(pre_hashes[rel] == post_hashes[rel] for rel in pre_rel_paths),
            "before": pre_hashes,
            "after": post_hashes,
        }

        # --------------------------------------------------------------
        # Assemble structural results
        # --------------------------------------------------------------
        validation_summary = {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive": str(archive),
            "archive_sha256": archive_sha_before,
            "files_checked": aggregate["files"],
            "rows_bid": aggregate["rows_bid"],
            "rows_ask": aggregate["rows_ask"],
            "rows_total": aggregate["rows_bid"] + aggregate["rows_ask"],
            "bytes_bid": aggregate["bytes_bid"],
            "bytes_ask": aggregate["bytes_ask"],
            "bytes_total": aggregate["bytes_bid"] + aggregate["bytes_ask"],
            "declared_expected_rows_per_side": EXPECTED_ROWS_PER_SIDE,
            "rows_match_expected": aggregate["rows_bid"] == EXPECTED_ROWS_PER_SIDE and aggregate["rows_ask"] == EXPECTED_ROWS_PER_SIDE,
            "error_counts": dict(global_error_counts),
            "validation_errors": validation_errors,
            "metadata_integrity": meta,
            "checks": {
                "archive_sha256_vs_sidecar": meta["sidecar_match"],
                "metadata_checksums_ok": all(x["sha256sums_match"] for x in meta["metadata_checks"].values()),
                "manifest_files_present": len(meta["missing_files"]) == 0,
                "file_hashes_match_manifest": all(r["manifest_sha256_match"] for r in file_results),
                "row_counts_match_manifest": all(
                    r["rows"] == by_key[(r["month"], r["side"])]["rows"] for r in file_results
                ),
                "bytes_match_manifest": all(
                    r["bytes"] == by_key[(r["month"], r["side"])]["bytes"] for r in file_results
                ),
                "headers_exact": all(r["header_ok"] for r in file_results),
                "all_ohlcv_numeric_and_finite": global_error_counts["NON_NUMERIC_VALUE"] == 0 and global_error_counts["NON_FINITE_VALUE"] == 0,
                "all_prices_positive": global_error_counts["NON_POSITIVE_PRICE"] == 0,
                "ohlc_geometry_valid": global_error_counts["OHLC_GEOMETRY"] == 0,
                "volume_non_negative": global_error_counts["NEGATIVE_VOLUME"] == 0,
                "no_duplicate_timestamps": global_order["duplicate_timestamps"] == 0 and global_error_counts["DUPLICATE_TIMESTAMP"] == 0 and global_error_counts["DUPLICATE_ROW"] == 0,
                "strictly_increasing_timestamps": global_order["strictly_increasing"] and global_error_counts["TIMESTAMP_OUT_OF_ORDER"] == 0,
                "all_timestamps_minute_aligned": global_order["non_minute_steps"] == 0 and global_error_counts["TIMESTAMP_NOT_MINUTE_ALIGNED"] == 0,
                "all_timestamps_inside_file_month": global_error_counts["TIMESTAMP_OUTSIDE_FILE_MONTH"] == 0,
                "bid_ask_timestamps_identical": global_order["bid_ask_timestamps_identical"],
                "no_negative_spread": bid_ask_totals["negative_spread_rows"] == 0,
            },
            "global_timestamp_order": global_order,
            "bid_ask_alignment": {k: v for k, v in bid_ask_totals.items() if k != "negative_spread_samples"},
            "bid_ask_negative_spread_samples": bid_ask_totals["negative_spread_samples"],
            "zero_volume_rows_bid": aggregate["zero_volume_rows_bid"],
            "zero_volume_rows_ask": aggregate["zero_volume_rows_ask"],
            "zero_volume_flat_rows_bid": aggregate["zero_volume_flat_rows_bid"],
            "zero_volume_flat_rows_ask": aggregate["zero_volume_flat_rows_ask"],
            "zero_volume_nonflat_rows_bid": aggregate["zero_volume_nonflat_rows_bid"],
            "zero_volume_nonflat_rows_ask": aggregate["zero_volume_nonflat_rows_ask"],
            "flat_positive_volume_rows_bid": aggregate["flat_positive_volume_rows_bid"],
            "flat_positive_volume_rows_ask": aggregate["flat_positive_volume_rows_ask"],
            "active_rows_bid": aggregate["active_rows_bid"],
            "active_rows_ask": aggregate["active_rows_ask"],
            "per_file": file_results,
        }
        validation_summary["verdict"] = (
            "PASS" if not validation_errors and all(validation_summary["checks"].values()) else "FAIL"
        )

        # Independent 77-minute session-end expected-open discovery.
        session_end_gaps = [g for g in all_gaps if g["session_end_status"] == STATUS_SESSION_END]
        friday_session_end = sum(
            1 for g in session_end_gaps
            if ms_to_dt(g["last_present_ms"]).astimezone(NEW_YORK).weekday() == 4
        )
        session_end_rows = [
            {
                "gap_id": g["gap_id"],
                "month": g["month"],
                "last_present_utc": g["last_present_utc"],
                "missing_start_utc": g["missing_start_utc"],
                "missing_end_inclusive_utc": g["missing_end_inclusive_utc"],
                "missing_start_new_york_local": g["missing_start_new_york_local"],
                "missing_minutes": g["missing_minutes"],
                "expected_open_missing_minutes": g["expected_open_missing_minutes"],
                "model_closure_class": g["model_closure_class"],
                "session_end_status": g["session_end_status"],
                "session_end_possible_data_gap": g["session_end_possible_data_gap"],
            }
            for g in session_end_gaps
        ]
        session_end_summary = {
            "status": STATUS_SESSION_END,
            "possible_data_gap": True,
            "is_holiday_or_closure": False,
            "runs": len(session_end_gaps),
            "minutes": int(sum(g["session_end_expected_open_minutes"] for g in session_end_gaps)),
            "expected_open_minutes": int(sum(g["session_end_expected_open_minutes"] for g in session_end_gaps)),
            "reference_expected_runs": EXPECTED_REFERENCE_SESSION_END_RUNS,
            "reference_expected_minutes": EXPECTED_REFERENCE_SESSION_END_MINUTES,
            "reference_match": (
                len(session_end_gaps) == EXPECTED_REFERENCE_SESSION_END_RUNS
                and sum(g["session_end_expected_open_minutes"] for g in session_end_gaps) == EXPECTED_REFERENCE_SESSION_END_MINUTES
            ),
            "friday_session_end_runs": friday_session_end,
            "other_session_end_runs": len(session_end_gaps) - friday_session_end,
            "tolerance_minutes": 2,
            "why_two_minute_tolerance_accepted_them": (
                "The live model accepts a gap as a regular closure when the closure window, expanded by +/-2 minutes, "
                "covers the whole gap. The Friday weekend closure starts at 17:00 America/New_York. The last present row "
                "is at 16:58 and the missing minute is 16:59-17:00. Expanding the closure start by 2 minutes moves it "
                "to 16:58, so the model accepts the whole weekend gap and hides the one expected-open minute at 16:59. "
                "The same mechanism accepts 2 Thursday 16:59 minutes immediately before documented Good Friday closures."
            ),
            "official_hours_evidence": DUKASCOPY_OFFICIAL_HOURS,
            "rows": session_end_rows,
        }

        live_gap_review_rows: list[dict[str, Any]] = []
        for g in classified_gaps:
            if g["prelaunch_unverified"] or g["unresolved_live_missing_minutes"] <= 0:
                continue
            note = LIVE_GAP_NOTICE_REVIEW.get(g["gap_id"], {
                "notices": ["dukascopy-general-trading-hours"],
                "reason": "No official Dukascopy notice matching date/time/symbol XAU/USD was found for the unresolved minutes; kept UNRESOLVED.",
            })
            g["live_gap_review_decision"] = "UNRESOLVED"
            g["live_gap_review_notices"] = note["notices"]
            g["live_gap_review_reason"] = note["reason"]
            live_gap_review_rows.append({
                "gap_id": g["gap_id"],
                "month": g["month"],
                "missing_start_utc": g["missing_start_utc"],
                "missing_end_inclusive_utc": g["missing_end_inclusive_utc"],
                "unresolved_live_missing_minutes": g["unresolved_live_missing_minutes"],
                "reviewed_official_notices": note["notices"],
                "documented_closure_covers_unresolved": False,
                "decision": "UNRESOLVED",
                "reason": note["reason"],
            })
        live_gap_review = {
            "reviewed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "official_notice_sources": OFFICIAL_NOTICE_SOURCES,
            "rows": live_gap_review_rows,
            "summary": {
                "runs": len(live_gap_review_rows),
                "unresolved_minutes": int(sum(r["unresolved_live_missing_minutes"] for r in live_gap_review_rows)),
                "newly_accepted_documented_closure_minutes": 0,
                "unresolved_runs_after_review": len(live_gap_review_rows),
                "unresolved_minutes_after_review": int(sum(r["unresolved_live_missing_minutes"] for r in live_gap_review_rows)),
                "decision": "ALL 21 REMAIN UNRESOLVED; no undocumented closure accepted and no candle created or forward-filled.",
            },
        }

        # Gap report JSON.
        gap_summary = {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive": str(archive),
            "archive_sha256": archive_sha_before,
            "total_gap_runs": len(all_gaps),
            "total_gap_minutes": int(sum(g["missing_minutes"] for g in all_gaps)),
            "model_classified_gap_runs": len(all_gaps) - len(classified_gaps),
            "model_classified_gap_minutes": int(sum(g["missing_minutes"] for g in all_gaps if g["model_classified"])),
            "unclassified_gap_runs": unclassified_runs,
            "unclassified_gap_minutes": unclassified_minutes,
            "reference_check": {
                "expected_total_gap_runs": EXPECTED_TOTAL_GAP_RUNS,
                "expected_total_gap_minutes": EXPECTED_TOTAL_GAP_MINUTES,
                "expected_unclassified_gap_runs": EXPECTED_REFERENCE_UNCLASSIFIED_RUNS,
                "expected_unclassified_gap_minutes": EXPECTED_REFERENCE_UNCLASSIFIED_MINUTES,
                "total_runs_match": len(all_gaps) == EXPECTED_TOTAL_GAP_RUNS,
                "total_minutes_match": int(sum(g["missing_minutes"] for g in all_gaps)) == EXPECTED_TOTAL_GAP_MINUTES,
                "unclassified_runs_match": unclassified_runs == EXPECTED_REFERENCE_UNCLASSIFIED_RUNS,
                "unclassified_minutes_match": unclassified_minutes == EXPECTED_REFERENCE_UNCLASSIFIED_MINUTES,
            },
            "minute_partition_of_697020": minute_totals,
            "minute_partition_disjoint_keys": disjoint_keys,
            "minute_partition_sum": minute_partition_sum,
            "minute_partition_ok": partition_ok,
            "prelaunch_partition": prelaunch_partition,
            "live_partition": live_partition,
            "session_end_expected_open": session_end_summary,
            "live_gap_21_notice_review": live_gap_review,
            "categories": {
                "official_market_holiday": CATEGORY_HOLIDAY,
                "trading_halt_or_session_change": CATEGORY_HALT,
                "normal_market_closure": CATEGORY_CLOSURE,
                "possible_extraction_gap": CATEGORY_EXTRACTION,
                "real_data_gap_confirmed_at_source": CATEGORY_REAL_GAP,
                "unknown": CATEGORY_UNKNOWN,
            },
            "subcategory_summary": {
                "prelaunch_weekly_profile_runs": sub_weekly_runs,
                "prelaunch_weekly_profile_minutes": sub_weekly_minutes,
                "prelaunch_in_session_hole_runs": sub_pre_hole_runs,
                "prelaunch_in_session_hole_minutes": sub_pre_hole_minutes,
            },
            "run_count_by_evidence_layer": dict(category_runs_touching),
            "run_count_by_category": dict(category_run_counts),
            "minutes_by_category": dict(category_minutes),
            "evidence_files": model.evidence_files,
            "provider_calendar_coverage": [
                {"start_utc": a.isoformat(), "end_exclusive_utc": b.isoformat()}
                for a, b in model.provider_coverage
            ],
            "gaps_812": classified_gaps,
            "all_gap_runs": all_gaps,
        }

        monthly_totals = aggregate_monthly_totals(monthly_rows)
        session_end_summary["reconciliation"] = {
            "monthly_missing_expected_open_minutes": monthly_totals["missing_expected_open_minutes"],
            "in_unclassified_812_expected_open_minutes": int(sum(g["expected_open_missing_minutes"] for g in classified_gaps)),
            "in_model_accepted_session_end_gaps_minutes": monthly_totals["missing_session_end_minutes"],
            "sum_of_both": int(sum(g["expected_open_missing_minutes"] for g in classified_gaps)) + monthly_totals["missing_session_end_minutes"],
            "postlaunch_minutes": monthly_totals["missing_postlaunch_minutes"],
            "postlaunch_active_session_minutes": monthly_totals["missing_postlaunch_active_session_minutes"],
            "postlaunch_closure_boundary_minutes": monthly_totals["missing_postlaunch_closure_boundary_minutes"],
            "postlaunch_session_end_minutes": monthly_totals["missing_postlaunch_session_end_minutes"],
            "postlaunch_cause_sum": (
                monthly_totals["missing_postlaunch_active_session_minutes"]
                + monthly_totals["missing_postlaunch_closure_boundary_minutes"]
                + monthly_totals["missing_postlaunch_session_end_minutes"]
            ),
            "no_double_counting": (
                int(sum(g["expected_open_missing_minutes"] for g in classified_gaps))
                + monthly_totals["missing_session_end_minutes"]
                == monthly_totals["missing_expected_open_minutes"]
                and monthly_totals["missing_postlaunch_active_session_minutes"]
                + monthly_totals["missing_postlaunch_closure_boundary_minutes"]
                + monthly_totals["missing_postlaunch_session_end_minutes"]
                == monthly_totals["missing_postlaunch_minutes"]
            ),
        }
        april = monthly_totals.get("april_2011") or {}
        monthly_reference_check = {
            "expected_incomplete_months": EXPECTED_REFERENCE_INCOMPLETE_MONTHS,
            "expected_incomplete_prelaunch_months": EXPECTED_REFERENCE_INCOMPLETE_PRELAUNCH_MONTHS,
            "expected_incomplete_transition_months": EXPECTED_REFERENCE_INCOMPLETE_TRANSITION_MONTHS,
            "expected_incomplete_live_months": EXPECTED_REFERENCE_INCOMPLETE_LIVE_MONTHS,
            "expected_missing_expected_open_minutes": EXPECTED_REFERENCE_MISSING_EXPECTED_OPEN,
            "expected_prelaunch_missing_minutes": EXPECTED_REFERENCE_PRELAUNCH_MISSING_MINUTES,
            "expected_postlaunch_missing_minutes": EXPECTED_REFERENCE_POSTLAUNCH_MISSING_MINUTES,
            "expected_postlaunch_closure_boundary_minutes": EXPECTED_REFERENCE_POSTLAUNCH_CLOSURE_BOUNDARY_MINUTES,
            "expected_postlaunch_active_session_minutes": EXPECTED_REFERENCE_POSTLAUNCH_ACTIVE_SESSION_MINUTES,
            "expected_postlaunch_session_end_minutes": EXPECTED_REFERENCE_POSTLAUNCH_SESSION_END_MINUTES,
            "expected_session_end_runs": EXPECTED_REFERENCE_SESSION_END_RUNS,
            "expected_session_end_minutes": EXPECTED_REFERENCE_SESSION_END_MINUTES,
            "expected_april_2011_missing_minutes": EXPECTED_REFERENCE_APRIL_2011_MISSING_MINUTES,
            "expected_april_2011_active_session_minutes": EXPECTED_REFERENCE_APRIL_2011_ACTIVE_SESSION_MINUTES,
            "incomplete_months_match": monthly_totals["incomplete_months"] == EXPECTED_REFERENCE_INCOMPLETE_MONTHS,
            "incomplete_prelaunch_months_match": monthly_totals["incomplete_prelaunch_months"] == EXPECTED_REFERENCE_INCOMPLETE_PRELAUNCH_MONTHS,
            "incomplete_transition_months_match": monthly_totals["incomplete_transition_months"] == EXPECTED_REFERENCE_INCOMPLETE_TRANSITION_MONTHS,
            "incomplete_live_months_match": monthly_totals["incomplete_live_months"] == EXPECTED_REFERENCE_INCOMPLETE_LIVE_MONTHS,
            "missing_minutes_match": monthly_totals["missing_expected_open_minutes"] == EXPECTED_REFERENCE_MISSING_EXPECTED_OPEN,
            "prelaunch_missing_minutes_match": monthly_totals["missing_prelaunch_minutes"] == EXPECTED_REFERENCE_PRELAUNCH_MISSING_MINUTES,
            "postlaunch_missing_minutes_match": monthly_totals["missing_postlaunch_minutes"] == EXPECTED_REFERENCE_POSTLAUNCH_MISSING_MINUTES,
            "postlaunch_closure_boundary_minutes_match": monthly_totals["missing_postlaunch_closure_boundary_minutes"] == EXPECTED_REFERENCE_POSTLAUNCH_CLOSURE_BOUNDARY_MINUTES,
            "postlaunch_active_session_minutes_match": monthly_totals["missing_postlaunch_active_session_minutes"] == EXPECTED_REFERENCE_POSTLAUNCH_ACTIVE_SESSION_MINUTES,
            "postlaunch_session_end_minutes_match": monthly_totals["missing_postlaunch_session_end_minutes"] == EXPECTED_REFERENCE_POSTLAUNCH_SESSION_END_MINUTES,
            "session_end_runs_match": len(session_end_gaps) == EXPECTED_REFERENCE_SESSION_END_RUNS,
            "session_end_minutes_match": session_end_summary["minutes"] == EXPECTED_REFERENCE_SESSION_END_MINUTES,
            "session_end_reconciliation_reconciles": session_end_summary.get("reconciliation", {}).get("no_double_counting") is True,
            "april_2011_missing_minutes_match": april.get("missing_expected_open_minutes") == EXPECTED_REFERENCE_APRIL_2011_MISSING_MINUTES,
            "april_2011_postlaunch_active_minutes_match": april.get("postlaunch_active_session_missing_minutes") == EXPECTED_REFERENCE_APRIL_2011_ACTIVE_SESSION_MINUTES,
            "april_2011_prelaunch_missing_minutes_zero": april.get("prelaunch_missing_expected_open_minutes") == 0,
            "april_2011_regime_transition": april.get("regime") == REGIME_TRANSITION and april.get("transition_month") is True,
            "pre_post_reconcile": monthly_totals["missing_prelaunch_minutes"] + monthly_totals["missing_postlaunch_minutes"] == monthly_totals["missing_expected_open_minutes"],
            "causes_reconcile": sum(monthly_totals["missing_expected_open_by_cause"].values()) == monthly_totals["missing_expected_open_minutes"],
            "postlaunch_causes_reconcile": (
                monthly_totals["missing_postlaunch_closure_boundary_minutes"]
                + monthly_totals["missing_postlaunch_active_session_minutes"]
                + monthly_totals["missing_postlaunch_session_end_minutes"]
                == monthly_totals["missing_postlaunch_minutes"]
            ),
            "incomplete_split_reconcile": (
                monthly_totals["incomplete_prelaunch_months"]
                + monthly_totals["incomplete_transition_months"]
                + monthly_totals["incomplete_live_months"]
            ) == monthly_totals["incomplete_months"],
        }
        monthly_json = {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive": str(archive),
            "archive_sha256": archive_sha_before,
            "months": len(monthly_rows),
            "launch_boundary": {
                "utc": GOLD_LIVE_LAUNCH_UTC.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "month": LAUNCH_MONTH,
                "month_regime": REGIME_TRANSITION,
                "prelaunch_regime": REGIME_PRE_LAUNCH,
                "postlaunch_regime": REGIME_LIVE,
                "rule": "Months before 2011-04 are PRE_LAUNCH_UNVERIFIED; 2011-04 is LAUNCH_TRANSITION split at 2011-04-10T22:00:00Z; months from 2011-05 are LIVE_MODEL_KNOWN.",
            },
            "totals": monthly_totals,
            "reference_check": monthly_reference_check,
            "session_model": {
                "launch_guard_utc": GOLD_LIVE_LAUNCH_UTC.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "launch_boundary_accounting": "Exact launch timestamp split; 2011-04 is LAUNCH_TRANSITION with separate pre-launch and post-launch expected/observed/missing counts.",
                "timezone": "America/New_York with historical US DST rules via zoneinfo",
                "regular_hours": "Sunday 18:00 through Friday 17:00 America/New_York; Mon-Fri 17:00-18:00 maintenance break",
                "evidence_files": model.evidence_files,
                "dst_transition_months": [
                    {"month": r["month"], "transitions": r["dst_transitions"]}
                    for r in monthly_rows if r["dst_transitions"]
                ],
            },
            "months_detail": monthly_rows,
            "missing_run_records": monthly_missing_runs_all,
        }

        session_model_report = {
            "launch_guard_utc": GOLD_LIVE_LAUNCH_UTC.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "launch_boundary_accounting": "Months are split at exact timestamp 2011-04-10T22:00:00Z; 2011-04 is LAUNCH_TRANSITION with separate pre-launch and post-launch counts.",
            "dst_handling": "America/New_York ZoneInfo; automatic DST shifts: pre-2007 first Sunday April / last Sunday October; 2007+ second Sunday March / first Sunday November.",
            "dst_validation": {
                "pre_2007_transitions_detected": [
                    t for r in monthly_rows if r["dst_transitions"] for t in r["dst_transitions"]
                    if t["historical_rule"] == "pre-2007 US rule"
                ][:10],
                "post_2007_transitions_detected": [
                    t for r in monthly_rows if r["dst_transitions"] for t in r["dst_transitions"]
                    if t["historical_rule"] == "2007+ US rule"
                ][:10],
                "all_transition_months_count": sum(1 for r in monthly_rows if r["dst_transitions"]),
            },
            "historical_regime_split": {
                "prelaunch_months": sum(1 for r in monthly_rows if r["regime"] == REGIME_PRE_LAUNCH),
                "transition_months": sum(1 for r in monthly_rows if r["regime"] == REGIME_TRANSITION),
                "live_model_known_months": sum(1 for r in monthly_rows if r["regime"] == REGIME_LIVE),
                "prelaunch_months_list": [r["month"] for r in monthly_rows if r["regime"] == REGIME_PRE_LAUNCH],
                "transition_months_list": [r["month"] for r in monthly_rows if r["regime"] == REGIME_TRANSITION],
                "prelaunch_month_range": ["2003-05", "2011-03"],
            },
            "historical_hours_changes": {
                "evidence": "Dated provider breaks start 2018-07-04; dated holiday/session overrides start 2011; no dated pre-2011 session schedule exists in the repository.",
                "live_weekly_geometry": "Sunday 18:00 NY -> Friday 17:00 NY plus weekday 17:00-18:00 NY break; observed archive filler rows match this live geometry after launch.",
                "prelaunch_geometry": "Pre-launch archive rows differ: sparse Sunday coverage and recurring daily 23:xx UTC holes; cannot certify as the live schedule.",
                "launch_transition": "2011-04 is a mixed month: 2011-04-01..2011-04-10T21:59 UTC is pre-launch (UNVERIFIED); 2011-04-10T22:00..2011-04-30 is post-launch (live model); the missing minute on 2011-04-21 23:59 UTC is post-launch ACTIVE_SESSION_MISSING.",
            },
            "session_end_expected_open": {
                "status": STATUS_SESSION_END,
                "possible_data_gap": True,
                "runs": len(session_end_gaps),
                "minutes": session_end_summary["minutes"],
                "tolerance_acceptance_reason": session_end_summary["why_two_minute_tolerance_accepted_them"],
                "official_hours_evidence": DUKASCOPY_OFFICIAL_HOURS,
            },
            "monthly_causes": {
                "PRE_LAUNCH_UNVERIFIED": monthly_totals["missing_prelaunch_minutes"],
                "DOCUMENTED_CLOSURE_BOUNDARY_MISSING": monthly_totals["missing_postlaunch_closure_boundary_minutes"],
                "ACTIVE_SESSION_MISSING": monthly_totals["missing_postlaunch_active_session_minutes"],
                "EXPECTED_OPEN_MISSING_AT_SESSION_END": monthly_totals["missing_postlaunch_session_end_minutes"],
            },
            "dukascopy_volume_definition": DUKASCOPY_VOLUME_DEFINITION,
        }

        # --------------------------------------------------------------
        # Write result files
        # --------------------------------------------------------------
        def write_json(name: str, payload: Any) -> None:
            (out_dir / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        write_json("raw_sha256_before_after.json", raw_hash_comparison)
        write_json("ohlcv_validation.json", validation_summary)
        write_json("gap_classification.json", gap_summary)
        write_json("monthly_coverage.json", monthly_json)
        write_json("session_model_review.json", session_model_report)
        write_json("pre_2011_provenance.json", provenance)
        write_json("volume_2015_07.json", volume_report)

        # CSV: all gaps (1632) and the 812 unclassified subset.
        with (out_dir / "gaps_all_1632.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = ["gap_id", "month", "end_month", "year", "last_present_utc", "next_present_utc",
                      "missing_start_utc", "missing_end_inclusive_utc", "missing_minutes",
                      "crosses_month_boundary", "crosses_year_boundary", "prelaunch_unverified",
                      "model_closure_class", "model_classified", "expected_open_missing_minutes",
                      "missing_start_new_york_local", "session_end_expected_open_minutes",
                      "session_end_status", "session_end_possible_data_gap"]
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
            writer.writeheader()
            for g in all_gaps:
                writer.writerow(g)
        with (out_dir / "gaps_812.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = ["gap_id", "month", "end_month", "year", "last_present_utc", "next_present_utc",
                      "missing_start_utc", "missing_end_inclusive_utc", "missing_minutes",
                      "expected_open_missing_minutes", "prelaunch_unverified", "prelaunch_weekly_profile",
                      "category", "subcategory", "official_holiday_minutes", "trading_halt_minutes",
                      "live_regular_closure_minutes", "live_filler_rows_missing_minutes",
                      "archive_derived_closure_minutes", "us_holiday_fallback_minutes",
                      "prelaunch_unverified_minutes", "unresolved_live_missing_minutes",
                      "partition_ok", "model_closure_class", "live_gap_review_decision",
                      "live_gap_review_notices", "live_gap_review_reason"]
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
            writer.writeheader()
            for g in classified_gaps:
                writer.writerow(g)
        with (out_dir / "session_end_expected_open_77.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = ["gap_id", "month", "last_present_utc", "missing_start_utc",
                      "missing_end_inclusive_utc", "missing_start_new_york_local", "missing_minutes",
                      "expected_open_missing_minutes", "model_closure_class", "session_end_status",
                      "session_end_possible_data_gap"]
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
            writer.writeheader()
            for row in session_end_rows:
                writer.writerow(row)
        with (out_dir / "live_gap_21_notice_review.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = ["gap_id", "month", "missing_start_utc", "missing_end_inclusive_utc",
                      "unresolved_live_missing_minutes", "reviewed_official_notices",
                      "documented_closure_covers_unresolved", "decision", "reason"]
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
            writer.writeheader()
            for row in live_gap_review_rows:
                out = dict(row)
                out["reviewed_official_notices"] = ";".join(row["reviewed_official_notices"])
                writer.writerow(out)
        write_json("live_gap_21_notice_review.json", live_gap_review)
        with (out_dir / "monthly_coverage.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = ["month", "year", "regime", "transition_month", "launch_boundary_utc",
                      "window_start_utc", "window_end_exclusive_utc",
                      "expected_open_minutes", "observed_expected_open_minutes",
                      "missing_expected_open_minutes",
                      "prelaunch_expected_open_minutes", "prelaunch_observed_expected_open_minutes",
                      "prelaunch_missing_expected_open_minutes", "prelaunch_missing_runs",
                      "postlaunch_expected_open_minutes", "postlaunch_observed_expected_open_minutes",
                      "postlaunch_missing_expected_open_minutes", "postlaunch_missing_runs",
                      "missing_runs", "coverage_ratio", "completeness_status", "final_status",
                      "missing_cause_minutes", "prelaunch_missing_cause_minutes",
                      "postlaunch_missing_cause_minutes", "regime_segments", "dst_transitions"]
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
            writer.writeheader()
            for r in monthly_rows:
                out = dict(r)
                for key in ("missing_cause_minutes", "prelaunch_missing_cause_minutes",
                            "postlaunch_missing_cause_minutes", "regime_segments", "dst_transitions"):
                    out[key] = json.dumps(r[key], sort_keys=True)
                writer.writerow(out)
        with (out_dir / "ohlcv_file_results.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = ["file", "month", "side", "bytes", "rows", "sha256", "first_timestamp_utc",
                      "last_timestamp_utc", "duplicate_timestamps", "out_of_order_timestamps",
                      "non_minute_timestamps", "out_of_month_timestamps", "non_numeric_values",
                      "non_finite_values", "non_positive_price_rows", "negative_volume_rows",
                      "ohlc_geometry_error_rows", "zero_volume_rows", "zero_volume_flat_rows",
                      "zero_volume_nonflat_rows", "flat_positive_volume_rows", "active_rows",
                      "error_total", "manifest_sha256_match"]
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
            writer.writeheader()
            for r in file_results:
                writer.writerow(r)

        elapsed = round(time.time() - started, 3)
        summary = {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "elapsed_seconds": elapsed,
            "archive": str(archive),
            "archive_sha256_before": archive_sha_before,
            "archive_sha256_after": archive_sha_after,
            "archive_unchanged": archive_sha_before == archive_sha_after,
            "raw_files_unchanged": raw_hash_comparison["all_files_unchanged"],
            "raw_files_checked": raw_hash_comparison["file_count"],
            "structural_validation_verdict": validation_summary["verdict"],
            "validation_error_total": len(validation_errors),
            "validation_error_counts": dict(global_error_counts),
            "gap_reference_check": gap_summary["reference_check"],
            "monthly_reference_check": monthly_json["reference_check"],
            "monthly_totals": monthly_totals,
            "minute_partition_ok": gap_summary["minute_partition_ok"],
            "live_partition": live_partition,
            "prelaunch_partition": prelaunch_partition,
            "minute_partition": minute_totals,
            "prelaunch_verdict": provenance["verdict"],
            "volume_verdict": volume_report["verdict"],
            "volume_definition_verdict": volume_report["volume_definition_verdict"],
            "readiness": {
                "structural_integrity": "PASS" if validation_summary["verdict"] == "PASS" and raw_hash_comparison["all_files_unchanged"] else "FAIL",
                "full_temporal_completeness": "BLOCKED",
                "prelaunch_provenance": "UNVERIFIED_PRE_LAUNCH",
                "volume_semantics": "WARNING_UNRESOLVED_2015_07",
                "volume_definition": "DOCUMENTED_BEST_BID_BEST_ASK_QUOTE_VOLUME",
                "volume_warning_affects_price_only_readiness": False,
                "archive_ready_for_full_research_and_backtest": False,
                "price_only_ready": False,
                "volume_dependent_ready": False,
                "price_only_blockers": [
                    "Temporal completeness remains BLOCKED by unresolved gaps and 4,885 expected-open missing minutes in 127 incomplete months.",
                    "Pre-2011 session/provenance remains UNVERIFIED_PRE_LAUNCH.",
                ],
                "volume_dependent_blockers": [
                    "All price-only blockers apply.",
                    "Volume in the Best Bid/Best Ask feed is documented as quote-side volume, not executed trade volume; 17 BID + 17 ASK zero-volume non-flat rows in 2015-07 remain UNRESOLVED_VOLUME_SEMANTICS.",
                ],
                "blockers": [
                    f"{len(classified_gaps)} gap runs ({unclassified_minutes:,} gap minutes) remain outside live-model regular closure classification; "
                    f"minute-level partition: {json.dumps(minute_totals)}",
                    f"{monthly_totals['incomplete_months']} months incomplete expected-open coverage "
                    f"({monthly_totals['missing_expected_open_minutes']:,} expected-open minutes per side: "
                    f"{monthly_totals['missing_prelaunch_minutes']:,} pre-launch + "
                    f"{monthly_totals['missing_postlaunch_minutes']:,} post-launch "
                    f"[{monthly_totals['missing_postlaunch_closure_boundary_minutes']:,} closure-boundary, "
                    f"{monthly_totals['missing_postlaunch_active_session_minutes']:,} active-session, "
                    f"{monthly_totals['missing_postlaunch_session_end_minutes']:,} expected-open-at-session-end]): "
                    f"{monthly_totals['incomplete_prelaunch_months']} pre-launch unverified + "
                    f"{monthly_totals['incomplete_transition_months']} launch-transition + "
                    f"{monthly_totals['incomplete_live_months']} later live-regime "
                    f"({monthly_totals['incomplete_live_active_missing_months']} with active-session missing, "
                    f"{monthly_totals['incomplete_live_closure_only_months']} closure-boundary only)",
                    "Pre-2011 session/provenance remains UNVERIFIED_PRE_LAUNCH.",
                    "2015-07 BID and ASK each have 17 zero-volume non-flat rows; volume semantics unresolved and raw values preserved.",
                    "No independent provider tick/volume evidence is available; possible extraction gaps and source-side data gaps cannot be distinguished.",
                ],
            },
            "evidence_files": model.evidence_files,
            "result_files": sorted(p.name for p in out_dir.iterdir() if p.is_file()),
        }
        write_json("audit_run_summary.json", summary)
        return summary
    finally:
        if keep_extract:
            print(f"Extraction kept at: {extract_dir}", file=sys.stderr)
        else:
            shutil.rmtree(temp_root, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--archive", type=Path, required=True, help="Path to XAUUSD_COMPLETE_DATA.tar.gz")
    parser.add_argument("--out-dir", type=Path,
                        default=ROOT / "reports" / "audits" / "xauusd_complete_archive_2026-12-17" / "data")
    parser.add_argument("--calendar-dir", type=Path, default=ROOT / "data" / "calendar")
    parser.add_argument("--overrides", type=Path, default=None)
    parser.add_argument("--keep-extract", action="store_true")
    args = parser.parse_args()
    try:
        summary = run_audit(args.archive, args.out_dir, args.calendar_dir,
                            args.overrides, args.keep_extract)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": "AUDIT_RUN_COMPLETE",
        "elapsed_seconds": summary["elapsed_seconds"],
        "structural_validation_verdict": summary["structural_validation_verdict"],
        "raw_files_unchanged": summary["raw_files_unchanged"],
        "archive_unchanged": summary["archive_unchanged"],
        "unclassified_gap_runs": summary["gap_reference_check"]["unclassified_runs_match"],
        "readiness": summary["readiness"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Regression tests for evidence-based gap classification.

The tests prove that gap length, weekday and generic holiday lists cannot
produce a verified closure on their own.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.audit_xauusd_m1_calendar_evidence import classify_gap  # noqa: E402


def entry(start: str, end: str, source_id: str = "cal-1") -> dict:
    return {
        "start_utc": pd.Timestamp(start),
        "end_utc": pd.Timestamp(end),
        "kind": "provider_calendar",
        "source_file": "dukascopy_probe.json",
        "source_id": source_id,
        "reason": "test closure",
    }


@pytest.mark.parametrize("minutes", [2, 60, 1440, 3000, 10080])
def test_length_alone_never_verifies_a_gap(minutes: int) -> None:
    start = pd.Timestamp("2020-01-03T21:00:00Z")
    end = start + pd.Timedelta(minutes=minutes + 1)
    result = classify_gap(start, end, [])
    assert result["status"] == "UNVERIFIED"
    assert result["minutes"] == minutes
    assert result["evidence"] == []


def test_weekend_length_gap_without_evidence_is_unverified() -> None:
    # Friday 21:00 UTC to Sunday 23:00 UTC: the shape of a weekend closure.
    start = pd.Timestamp("2015-06-05T21:00:00Z")
    end = pd.Timestamp("2015-06-07T23:00:00Z")
    result = classify_gap(start, end, [entry("2015-06-01T00:00:00Z", "2015-06-02T00:00:00Z")])
    assert result["status"] == "UNVERIFIED"
    assert result["minutes"] > 2000


def test_dated_entry_covering_whole_window_verifies_gap() -> None:
    start = pd.Timestamp("2026-01-01T00:00:00Z")
    end = pd.Timestamp("2026-01-02T00:00:00Z")
    result = classify_gap(start, end, [entry("2025-12-31T21:00:00Z", "2026-01-02T22:00:00Z", "id-9")])
    assert result["status"] == "CLOSED_VERIFIED"
    assert result["evidence"][0]["source_id"] == "id-9"
    assert result["evidence"][0]["source_file"]


def test_partial_coverage_is_unverified() -> None:
    start = pd.Timestamp("2026-01-01T00:00:00Z")
    end = pd.Timestamp("2026-01-02T00:00:00Z")
    result = classify_gap(start, end, [entry("2026-01-01T00:00:00Z", "2026-01-01T12:00:00Z")])
    assert result["status"] == "UNVERIFIED"


def test_gap_keeps_dates_times_and_neighbours() -> None:
    start = pd.Timestamp("2021-12-24T18:29:00Z")
    end = pd.Timestamp("2021-12-26T23:00:00Z")
    result = classify_gap(start, end, [])
    assert result["last_present_utc"] == "2021-12-24T18:29:00+00:00"
    assert result["first_present_utc"] == "2021-12-26T23:00:00+00:00"
    assert result["missing_start_utc"] == "2021-12-24T18:30:00+00:00"
    assert result["missing_end_utc"] == "2021-12-26T22:59:00+00:00"
    assert result["date_utc"] == "2021-12-24"


from scripts.audit_xauusd_m1_calendar_evidence import expected_minutes_for_month  # noqa: E402


def test_partial_month_start_is_clamped_to_coverage() -> None:
    # May 2003 data starts on Monday 2003-05-05; earlier session minutes are not missing data.
    coverage_start = pd.Timestamp("2003-05-05T00:01:00Z")
    coverage_end = pd.Timestamp("2003-05-30T20:59:00Z")
    expected = expected_minutes_for_month("2003-05", coverage_start, coverage_end)
    assert len(expected) > 0
    assert expected.min() >= coverage_start
    assert expected.max() <= coverage_end


def test_partial_month_end_is_clamped_to_coverage() -> None:
    coverage_start = pd.Timestamp("2026-11-01T00:00:00Z")
    coverage_end = pd.Timestamp("2026-11-13T12:00:00Z")
    expected = expected_minutes_for_month("2026-11", coverage_start, coverage_end)
    assert len(expected) > 0
    assert expected.max() <= coverage_end


def test_full_month_keeps_every_session_minute() -> None:
    coverage_start = pd.Timestamp("2019-06-01T00:00:00Z")
    coverage_end = pd.Timestamp("2019-06-30T23:59:00Z")
    expected = expected_minutes_for_month("2019-06", coverage_start, coverage_end)
    assert expected.min() >= coverage_start
    assert expected.max() <= coverage_end
    assert len(expected) > 20000


from scripts.audit_xauusd_m1_calendar_evidence import (  # noqa: E402
    archive_coverage, missing_session_runs,
)
from market_sessions import session_open_minute_series  # noqa: E402


def _expected_month(month: str) -> pd.DatetimeIndex:
    start = pd.Timestamp(f"{month}-01", tz="UTC")
    end = start + pd.offsets.MonthBegin(1)
    slots = session_open_minute_series(start, end)
    return pd.DatetimeIndex(slots.index[slots.to_numpy() == 1])


def test_missing_runs_full_month_with_all_minutes_is_zero() -> None:
    expected = _expected_month("2019-06")
    total, runs, run_list = missing_session_runs(expected, ["2019-06"])
    assert total == 0
    assert runs == 0
    assert run_list == []


def test_missing_runs_ignores_partial_start_of_first_month() -> None:
    expected = _expected_month("2019-06")
    late_start = expected[500:]
    total, runs, run_list = missing_session_runs(late_start, ["2019-06"])
    assert archive_coverage(late_start)[0] == expected[500]
    assert total == 0, "minutes before the first archived minute are not missing data"
    assert runs == 0
    assert run_list == []


def test_missing_runs_ignores_partial_end_of_last_month() -> None:
    expected = _expected_month("2019-06")
    early_end = expected[:500]
    total, runs, run_list = missing_session_runs(early_end, ["2019-06"])
    archive_bound_end = archive_coverage(early_end)[1]
    assert archive_bound_end == expected[499]
    assert total == 0, "minutes after the last archived minute are not missing data"
    assert runs == 0


def test_missing_runs_counts_only_holes_inside_coverage() -> None:
    expected = _expected_month("2019-06")
    hole = expected[700:760]
    present = expected.drop(hole)
    total, runs, run_list = missing_session_runs(present, ["2019-06"])
    assert total == len(hole)
    assert runs == 1
    assert run_list[0]["start_utc"] == hole[0].isoformat()
    assert run_list[0]["end_utc"] == hole[-1].isoformat()

"""Regression tests for evidence-based gap classification and coverage clamping."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.audit_xauusd_m1_calendar_evidence import (  # noqa: E402
    archive_coverage,
    classify_gap,
    expected_minutes_for_month,
    missing_session_runs,
)
from market_sessions import GOLD_LIVE_LAUNCH_UTC, session_open_minute_series  # noqa: E402


def entry(start: str, end: str, source_id: str = "cal-1") -> dict:
    return {
        "start_utc": pd.Timestamp(start),
        "end_utc": pd.Timestamp(end),
        "kind": "provider_calendar",
        "source_file": "dukascopy_probe.json",
        "source_id": source_id,
        "reason": "test closure",
    }


def _expected_month(month: str) -> pd.DatetimeIndex:
    start = pd.Timestamp(f"{month}-01", tz="UTC")
    end = start + pd.offsets.MonthBegin(1)
    slots = session_open_minute_series(start, end)
    known = slots.index >= GOLD_LIVE_LAUNCH_UTC
    return pd.DatetimeIndex(slots.index[(slots.to_numpy() == 1) & known])


class CalendarEvidenceTests(unittest.TestCase):
    def test_length_alone_never_verifies_a_gap(self) -> None:
        for minutes in [2, 60, 1440, 3000, 10080]:
            with self.subTest(minutes=minutes):
                start = pd.Timestamp("2020-01-03T21:00:00Z")
                end = start + pd.Timedelta(minutes=minutes + 1)
                result = classify_gap(start, end, [])
                self.assertEqual(result["status"], "UNVERIFIED_EXPECTED_OPEN_GAP")
                self.assertEqual(result["minutes"], minutes)
                self.assertEqual(result["evidence"], [])

    def test_us_national_holiday_gap_is_schedule_closed_by_official_rule(self) -> None:
        gap = classify_gap(
            pd.Timestamp("2017-11-23T18:00:00Z"),
            pd.Timestamp("2017-11-23T21:00:00Z"),
            evidence=[],
        )
        self.assertEqual(gap["status"], "REGULAR_SCHEDULE_CLOSED")
        self.assertIn("US-national-holiday fallback", gap["evidence_note"])

    def test_provider_break_boundary_minute_overlaps_second_59_start(self) -> None:
        gap = classify_gap(
            pd.Timestamp("2025-01-07T14:59:00Z"),
            pd.Timestamp("2025-01-07T15:01:00Z"),
            evidence=[entry("2025-01-07T15:00:59Z", "2025-01-07T15:01:00Z")],
        )
        self.assertEqual(gap["status"], "CLOSED_VERIFIED")
        self.assertEqual(gap["uncovered_regular_hours_minutes"], 0)

    def test_provider_break_boundary_minute_overlaps_second_59_end(self) -> None:
        gap = classify_gap(
            pd.Timestamp("2025-01-07T14:59:00Z"),
            pd.Timestamp("2025-01-07T15:01:00Z"),
            evidence=[entry("2025-01-07T15:00:00Z", "2025-01-07T15:00:59Z")],
        )
        self.assertEqual(gap["status"], "CLOSED_VERIFIED")
        self.assertEqual(gap["uncovered_regular_hours_minutes"], 0)

    def test_weekend_gap_without_expected_open_minutes_is_regular_schedule_closed(self) -> None:
        start = pd.Timestamp("2015-06-05T21:00:00Z")
        end = pd.Timestamp("2015-06-07T22:00:00Z")
        result = classify_gap(start, end, [])
        self.assertEqual(result["status"], "REGULAR_SCHEDULE_CLOSED")
        self.assertGreater(result["minutes"], 2000)

    def test_prelaunch_gap_is_not_classified_by_live_product_hours(self) -> None:
        start = pd.Timestamp("2005-05-06T21:00:00Z")
        end = pd.Timestamp("2005-05-08T22:00:00Z")
        result = classify_gap(start, end, [])
        self.assertEqual(result["status"], "UNVERIFIED_PRE_LAUNCH_SESSION_REGIME")
        self.assertGreater(result["prelaunch_unverified_minutes"], 2000)

    def test_live_launch_month_expected_minutes_are_clipped_to_launch(self) -> None:
        start = pd.Timestamp("2011-04-01T00:00:00Z")
        end = pd.Timestamp("2011-05-01T00:00:00Z")
        expected = expected_minutes_for_month("2011-04", start, end)
        self.assertGreater(len(expected), 0)
        self.assertGreaterEqual(expected.min(), GOLD_LIVE_LAUNCH_UTC)

    def test_dated_entry_covering_whole_window_verifies_gap(self) -> None:
        start = pd.Timestamp("2026-01-01T00:00:00Z")
        end = pd.Timestamp("2026-01-02T00:00:00Z")
        result = classify_gap(start, end, [
            entry("2025-12-31T21:00:00Z", "2026-01-02T22:00:00Z", "id-9")
        ])
        self.assertEqual(result["status"], "CLOSED_VERIFIED")
        self.assertEqual(result["evidence"][0]["source_id"], "id-9")
        self.assertTrue(result["evidence"][0]["source_file"])

    def test_partial_coverage_is_unverified(self) -> None:
        start = pd.Timestamp("2026-01-01T00:00:00Z")
        end = pd.Timestamp("2026-01-02T00:00:00Z")
        result = classify_gap(start, end, [
            entry("2026-01-01T00:00:00Z", "2026-01-01T12:00:00Z")
        ])
        self.assertEqual(result["status"], "UNVERIFIED_EXPECTED_OPEN_GAP")

    def test_gap_keeps_dates_times_and_neighbours(self) -> None:
        start = pd.Timestamp("2021-12-24T18:29:00Z")
        end = pd.Timestamp("2021-12-26T23:00:00Z")
        result = classify_gap(start, end, [])
        self.assertEqual(result["last_present_utc"], "2021-12-24T18:29:00+00:00")
        self.assertEqual(result["first_present_utc"], "2021-12-26T23:00:00+00:00")
        self.assertEqual(result["missing_start_utc"], "2021-12-24T18:30:00+00:00")
        self.assertEqual(result["missing_end_utc"], "2021-12-26T22:59:00+00:00")
        self.assertEqual(result["date_utc"], "2021-12-24")

    def test_prelaunch_month_has_no_verified_expected_session_minutes(self) -> None:
        coverage_start = pd.Timestamp("2003-05-05T00:01:00Z")
        coverage_end = pd.Timestamp("2003-05-30T20:59:00Z")
        expected = expected_minutes_for_month("2003-05", coverage_start, coverage_end)
        self.assertEqual(len(expected), 0)

    def test_partial_month_end_is_clamped_to_coverage(self) -> None:
        coverage_start = pd.Timestamp("2026-11-01T00:00:00Z")
        coverage_end = pd.Timestamp("2026-11-13T12:00:00Z")
        expected = expected_minutes_for_month("2026-11", coverage_start, coverage_end)
        self.assertGreater(len(expected), 0)
        self.assertLessEqual(expected.max(), coverage_end)

    def test_full_month_keeps_every_session_minute(self) -> None:
        coverage_start = pd.Timestamp("2019-06-01T00:00:00Z")
        coverage_end = pd.Timestamp("2019-06-30T23:59:00Z")
        expected = expected_minutes_for_month("2019-06", coverage_start, coverage_end)
        self.assertGreaterEqual(expected.min(), coverage_start)
        self.assertLessEqual(expected.max(), coverage_end)
        self.assertGreater(len(expected), 20000)

    def test_missing_runs_full_month_with_all_minutes_is_zero(self) -> None:
        expected = _expected_month("2019-06")
        total, runs, run_list = missing_session_runs(expected, ["2019-06"])
        self.assertEqual(total, 0)
        self.assertEqual(runs, 0)
        self.assertEqual(run_list, [])

    def test_missing_runs_ignores_partial_start_of_first_month(self) -> None:
        expected = _expected_month("2019-06")
        late_start = expected[500:]
        total, runs, run_list = missing_session_runs(late_start, ["2019-06"])
        self.assertEqual(archive_coverage(late_start)[0], expected[500])
        self.assertEqual(total, 0, "minutes before the first archived minute are not missing data")
        self.assertEqual(runs, 0)
        self.assertEqual(run_list, [])

    def test_missing_runs_ignores_partial_end_of_last_month(self) -> None:
        expected = _expected_month("2019-06")
        early_end = expected[:500]
        total, runs, run_list = missing_session_runs(early_end, ["2019-06"])
        archive_bound_end = archive_coverage(early_end)[1]
        self.assertEqual(archive_bound_end, expected[499])
        self.assertEqual(total, 0, "minutes after the last archived minute are not missing data")
        self.assertEqual(runs, 0)

    def test_missing_runs_counts_only_holes_inside_coverage(self) -> None:
        expected = _expected_month("2019-06")
        hole = expected[700:760]
        present = expected.drop(hole)
        total, runs, run_list = missing_session_runs(present, ["2019-06"])
        self.assertEqual(total, len(hole))
        self.assertEqual(runs, 1)
        self.assertEqual(run_list[0]["start_utc"], hole[0].isoformat())
        self.assertEqual(run_list[0]["end_utc"], hole[-1].isoformat())


if __name__ == "__main__":
    unittest.main()

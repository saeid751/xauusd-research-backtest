import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from market_sessions import (gap_report, is_expected_regular_closure, is_provider_boundary_partial_m1, provider_boundary_partial_m1_slots, session_open_minute_series)

UTC = ZoneInfo("UTC")


class GoldSessionCalendarTests(unittest.TestCase):
    def test_winter_daily_break_is_expected(self):
        start = datetime.fromisoformat("2025-01-06T21:59:00+00:00")
        end = datetime.fromisoformat("2025-01-06T23:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "daily_break")

    def test_summer_daily_break_uses_dst_automatically(self):
        start = datetime.fromisoformat("2025-07-07T20:59:00+00:00")
        end = datetime.fromisoformat("2025-07-07T22:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "daily_break")

    def test_weekend_closure_is_expected(self):
        start = datetime.fromisoformat("2025-01-03T21:59:00+00:00")
        end = datetime.fromisoformat("2025-01-05T23:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "weekend")

    def test_gap_after_holiday_window_is_not_silently_accepted(self):
        start = datetime.fromisoformat("2025-01-20T22:00:00+00:00")
        end = datetime.fromisoformat("2025-01-21T02:00:00+00:00")
        self.assertIsNone(is_expected_regular_closure(start, end))

    def test_federal_holiday_extended_closure_is_expected(self):
        start = datetime.fromisoformat("2025-11-27T17:59:00+00:00")
        end = datetime.fromisoformat("2025-11-27T23:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "us_federal_holiday_proxy")

    def test_observed_friday_holiday_extends_weekend_closure(self):
        start = datetime.fromisoformat("2021-12-31T17:59:00+00:00")
        end = datetime.fromisoformat("2022-01-02T23:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "us_federal_holiday_weekend_proxy")

    def test_good_friday_is_not_silently_assumed_to_be_a_federal_holiday(self):
        start = datetime.fromisoformat("2025-04-18T16:59:00+00:00")
        end = datetime.fromisoformat("2025-04-18T22:01:00+00:00")
        self.assertIsNone(is_expected_regular_closure(start, end))

    def test_mid_session_gap_over_threshold_is_reported(self):
        index = pd.DatetimeIndex([
            "2025-01-06T10:00:00Z",
            "2025-01-06T10:20:00Z",
        ])
        result = gap_report(index)
        self.assertEqual(result["unexpected_over_threshold"], 1)
        self.assertEqual(result["unexpected_runs"], 1)

    def test_daily_break_gap_is_not_counted_as_unexpected(self):
        index = pd.DatetimeIndex([
            "2025-01-06T21:59:00Z",
            "2025-01-06T23:01:00Z",
        ])
        result = gap_report(index)
        self.assertEqual(result["expected_closure_runs"], 1)
        self.assertEqual(result["unexpected_over_threshold"], 0)

    def test_regular_monday_has_1380_expected_trading_minutes(self):
        expected = session_open_minute_series(
            pd.Timestamp("2025-01-06T00:00:00Z"),
            pd.Timestamp("2025-01-07T00:00:00Z"))
        self.assertEqual(int(expected.sum()), 1380)

    def test_saturday_has_no_expected_trading_minutes(self):
        expected = session_open_minute_series(
            pd.Timestamp("2025-01-04T00:00:00Z"),
            pd.Timestamp("2025-01-05T00:00:00Z"))
        self.assertEqual(int(expected.sum()), 0)

    def test_sunday_open_matches_dukascopy_gold_winter_schedule(self):
        expected = session_open_minute_series(
            pd.Timestamp("2025-01-05T22:00:00Z"),
            pd.Timestamp("2025-01-06T00:00:00Z"))
        self.assertEqual(int(expected.sum()), 60)
        self.assertEqual(int(expected.loc["2025-01-05T22:59:00Z"]), 0)
        self.assertEqual(int(expected.loc["2025-01-05T23:00:00Z"]), 1)

    def test_sunday_open_matches_dukascopy_gold_summer_schedule(self):
        expected = session_open_minute_series(
            pd.Timestamp("2025-07-06T21:00:00Z"),
            pd.Timestamp("2025-07-06T23:00:00Z"))
        self.assertEqual(int(expected.sum()), 60)
        self.assertEqual(int(expected.loc["2025-07-06T21:59:00Z"]), 0)
        self.assertEqual(int(expected.loc["2025-07-06T22:00:00Z"]), 1)



    def test_provider_boundary_partial_m1_slots_match_exact_2026_break_minutes(self):
        slots = provider_boundary_partial_m1_slots(
            pd.Timestamp("2026-11-01T00:00:00Z"),
            pd.Timestamp("2026-12-01T00:00:00Z"))
        self.assertIn(pd.Timestamp("2026-11-26T19:29:00Z"), slots)
        self.assertIn(pd.Timestamp("2026-11-27T19:44:00Z"), slots)
        self.assertNotIn(pd.Timestamp("2026-11-26T19:28:00Z"), slots)
        self.assertNotIn(pd.Timestamp("2026-11-27T19:43:00Z"), slots)
        self.assertTrue(is_provider_boundary_partial_m1(pd.Timestamp("2026-11-26T19:29:00Z")))
        self.assertTrue(is_provider_boundary_partial_m1(pd.Timestamp("2026-11-27T19:44:00Z")))
        self.assertFalse(is_provider_boundary_partial_m1(pd.Timestamp("2026-11-26T19:28:00Z")))

    def test_2026_memorial_day_uses_official_dukascopy_142959_et_break(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-05-25T17:00:00Z"),
            pd.Timestamp("2026-05-25T18:31:00Z"))
        self.assertEqual(int(expected.loc["2026-05-25T17:00:00Z"]), 1)
        self.assertEqual(int(expected.loc["2026-05-25T18:28:00Z"]), 1)
        self.assertEqual(int(expected.loc["2026-05-25T18:29:00Z"]), 0)
        self.assertEqual(int(expected.loc["2026-05-25T18:30:00Z"]), 0)

    def test_2026_juneteenth_excludes_minute_intersecting_165959_utc_break(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-06-19T16:57:00Z"),
            pd.Timestamp("2026-06-19T17:01:00Z"))
        self.assertEqual(int(expected.loc["2026-06-19T16:58:00Z"]), 1)
        self.assertEqual(int(expected.loc["2026-06-19T16:59:00Z"]), 0)

    def test_2026_independence_day_observed_uses_official_125959_et_break(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-07-03T16:57:00Z"),
            pd.Timestamp("2026-07-03T17:01:00Z"))
        self.assertEqual(int(expected.loc["2026-07-03T16:58:00Z"]), 1)
        self.assertEqual(int(expected.loc["2026-07-03T16:59:00Z"]), 0)

    def test_2026_labor_day_uses_official_142959_et_break(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-09-07T18:27:00Z"),
            pd.Timestamp("2026-09-07T18:31:00Z"))
        self.assertEqual(int(expected.loc["2026-09-07T18:28:00Z"]), 1)
        self.assertEqual(int(expected.loc["2026-09-07T18:29:00Z"]), 0)

    def test_2026_thanksgiving_and_friday_breaks_use_exact_provider_minutes(self):
        thursday = session_open_minute_series(
            pd.Timestamp("2026-11-26T19:27:00Z"),
            pd.Timestamp("2026-11-26T19:31:00Z"))
        friday = session_open_minute_series(
            pd.Timestamp("2026-11-27T19:42:00Z"),
            pd.Timestamp("2026-11-27T19:46:00Z"))
        self.assertEqual(int(thursday.loc["2026-11-26T19:28:00Z"]), 1)
        self.assertEqual(int(thursday.loc["2026-11-26T19:29:00Z"]), 0)
        self.assertEqual(int(friday.loc["2026-11-27T19:43:00Z"]), 1)
        self.assertEqual(int(friday.loc["2026-11-27T19:44:00Z"]), 0)

    def test_2026_christmas_eve_uses_exact_provider_break_minute(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-12-24T18:42:00Z"),
            pd.Timestamp("2026-12-24T18:46:00Z"))
        self.assertEqual(int(expected.loc["2026-12-24T18:43:00Z"]), 1)
        self.assertEqual(int(expected.loc["2026-12-24T18:44:00Z"]), 0)

    def test_2026_new_years_day_break_covers_entire_local_trading_day(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-01-01T00:00:00Z"),
            pd.Timestamp("2026-01-01T23:00:00Z"))
        self.assertEqual(int(expected.sum()), 0)

    def test_2026_columbus_day_does_not_use_unverified_federal_proxy(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-10-12T17:29:00Z"),
            pd.Timestamp("2026-10-12T17:31:00Z"))
        self.assertEqual(int(expected.loc["2026-10-12T17:30:00Z"]), 1)

    def test_2026_memorial_day_early_close_gap_is_expected(self):
        start = datetime.fromisoformat("2026-05-25T18:28:00+00:00")
        end = datetime.fromisoformat("2026-05-25T18:30:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end),
                         "dukascopy_special:Memorial Day")

    def test_2026_juneteenth_early_close_gap_is_expected(self):
        start = datetime.fromisoformat("2026-06-19T16:58:00+00:00")
        end = datetime.fromisoformat("2026-06-19T17:00:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end),
                         "dukascopy_special:Juneteenth Holiday")

    def test_federal_holiday_has_five_hour_regular_session_extension(self):
        expected = session_open_minute_series(
            pd.Timestamp("2025-01-20T00:00:00Z"),
            pd.Timestamp("2025-01-21T00:00:00Z"))
        self.assertEqual(int(expected.sum()), 1140)


if __name__ == "__main__":
    unittest.main()

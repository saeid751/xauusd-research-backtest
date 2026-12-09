import unittest
from datetime import date, datetime
from zoneinfo import ZoneInfo

import pandas as pd

from market_sessions import (
    easter_sunday,
    gap_report,
    good_friday,
    is_expected_regular_closure,
    session_open_minute_series,
    us_federal_holidays,
)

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
        self.assertEqual(is_expected_regular_closure(start, end), "us_federal_holiday")

    def test_observed_friday_holiday_extends_weekend_closure(self):
        start = datetime.fromisoformat("2021-12-31T17:59:00+00:00")
        end = datetime.fromisoformat("2022-01-02T23:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "us_federal_holiday_weekend")

    def test_good_friday_2026_closure_is_expected(self):
        start = datetime.fromisoformat("2026-04-02T20:58:00+00:00")
        end = datetime.fromisoformat("2026-04-05T00:00:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "good_friday")

    def test_good_friday_is_not_derived_from_the_federal_holiday_calendar(self):
        self.assertEqual(easter_sunday(2026), date(2026, 4, 5))
        self.assertEqual(good_friday(2026), date(2026, 4, 3))
        self.assertNotIn(date(2026, 4, 3), us_federal_holidays(2026))
        start = datetime.fromisoformat("2025-04-17T20:58:00+00:00")
        end = datetime.fromisoformat("2025-04-20T00:00:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "good_friday")

    def test_good_friday_has_no_expected_session_minutes(self):
        for day in (date(2024, 3, 29), date(2025, 4, 18),
                    date(2026, 4, 3), date(2027, 3, 26)):
            expected = session_open_minute_series(
                pd.Timestamp(day, tz="UTC"),
                pd.Timestamp(day, tz="UTC") + pd.Timedelta("1D"))
            self.assertEqual(int(expected.sum()), 0, day)

    def test_thursday_before_good_friday_closes_at_17_new_york(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-04-02T20:00:00Z"),
            pd.Timestamp("2026-04-02T22:00:00Z"))
        self.assertEqual(int(expected.loc["2026-04-02T20:58:00Z"]), 1)
        self.assertEqual(int(expected.loc["2026-04-02T21:00:00Z"]), 0)
        self.assertEqual(int(expected.loc["2026-04-02T21:59:00Z"]), 0)

    def test_days_around_good_friday_keep_their_normal_schedule(self):
        saturday = session_open_minute_series(
            pd.Timestamp("2026-04-04T00:00:00Z"),
            pd.Timestamp("2026-04-05T00:00:00Z"))
        self.assertEqual(int(saturday.sum()), 0)
        sunday = session_open_minute_series(
            pd.Timestamp("2026-04-05T21:00:00Z"),
            pd.Timestamp("2026-04-05T23:00:00Z"))
        self.assertEqual(int(sunday.loc["2026-04-05T21:59:00Z"]), 0)
        self.assertEqual(int(sunday.loc["2026-04-05T22:00:00Z"]), 1)
        # A UTC-midnight window on a regular Friday also contains the Thursday
        # evening New York session (240 min) plus Friday 00:00-17:00 New York.
        regular_friday = session_open_minute_series(
            pd.Timestamp("2026-04-10T00:00:00Z"),
            pd.Timestamp("2026-04-11T00:00:00Z"))
        self.assertEqual(int(regular_friday.sum()), 1260)
        self.assertEqual(
            is_expected_regular_closure(
                datetime.fromisoformat("2026-04-10T20:59:00+00:00"),
                datetime.fromisoformat("2026-04-12T22:00:00+00:00")),
            "weekend")

    def test_april_2026_expected_minutes_drop_by_exactly_1380(self):
        expected = session_open_minute_series(
            pd.Timestamp("2026-04-01T00:00:00Z"),
            pd.Timestamp("2026-05-01T00:00:00Z"))
        self.assertEqual(int(expected.sum()), 28980)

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

    def test_federal_holiday_has_five_hour_regular_session_extension(self):
        expected = session_open_minute_series(
            pd.Timestamp("2025-01-20T00:00:00Z"),
            pd.Timestamp("2025-01-21T00:00:00Z"))
        self.assertEqual(int(expected.sum()), 1140)


if __name__ == "__main__":
    unittest.main()

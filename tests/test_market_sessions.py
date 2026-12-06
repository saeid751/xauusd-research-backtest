import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from market_sessions import gap_report, is_expected_regular_closure, session_open_minute_series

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

    def test_extended_us_holiday_closure_is_not_silently_accepted(self):
        start = datetime.fromisoformat("2025-01-20T22:00:00+00:00")
        end = datetime.fromisoformat("2025-01-21T02:00:00+00:00")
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


if __name__ == "__main__":
    unittest.main()

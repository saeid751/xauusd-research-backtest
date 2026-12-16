import unittest
from datetime import datetime, date
from zoneinfo import ZoneInfo

import pandas as pd

from market_sessions import (
    gap_report, is_expected_regular_closure, session_open_minute_series,
    is_provider_break_boundary_minute, is_documented_closed_minute,
    last_expected_open_minute_mask,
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
        start = datetime.fromisoformat("2017-11-23T17:59:00+00:00")
        end = datetime.fromisoformat("2017-11-23T23:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "us_holiday_proxy")

    def test_prelaunch_observed_friday_holiday_is_not_classified_by_live_product_rule(self):
        start = datetime.fromisoformat("2010-12-31T17:59:00+00:00")
        end = datetime.fromisoformat("2011-01-02T23:01:00+00:00")
        # The live-product schedule starts in April 2011; it cannot certify 2010.
        self.assertIsNone(is_expected_regular_closure(start, end))

    def test_good_friday_is_not_assumed_closed_without_dated_provider_evidence(self):
        # The weekly schedule has an open interval after Thursday's daily break.
        # A Good-Friday label alone is not evidence that XAUUSD was closed.
        start = datetime.fromisoformat("2027-03-25T21:59:00+00:00")
        end = datetime.fromisoformat("2027-03-28T22:01:00+00:00")
        self.assertIsNone(is_expected_regular_closure(start, end))

    def test_good_friday_regular_hours_remain_expected_without_dated_evidence(self):
        expected = session_open_minute_series(
            pd.Timestamp("2027-03-25T21:00:00Z"),
            pd.Timestamp("2027-03-26T21:00:00Z"))
        self.assertEqual(int(expected.sum()), 1380)

    def test_good_friday_date_calculation_does_not_create_a_generic_closure_rule(self):
        from market_sessions import _good_friday
        self.assertEqual(_good_friday(2027), date(2027, 3, 26))
        self.assertEqual(_good_friday(2018), date(2018, 3, 30))
        # 2027 lies beyond the current provider-calendar coverage and has no dated closure record, so the date
        # calculation alone must not remove the ordinary Thursday evening session.
        expected = session_open_minute_series(
            pd.Timestamp("2027-03-25T21:00:00Z"),
            pd.Timestamp("2027-03-26T21:00:00Z"))
        self.assertEqual(int(expected.sum()), 1380)

    def test_official_provider_calendar_is_loaded_for_2018_through_2026(self):
        from market_sessions import DUKASCOPY_XAUUSD_BREAKS_2026, _PROVIDER_COVERAGE
        self.assertEqual(len(DUKASCOPY_XAUUSD_BREAKS_2026), 88)
        self.assertEqual(_PROVIDER_COVERAGE[0][0], pd.Timestamp("2018-07-04T00:00:00Z"))
        holiday_break = session_open_minute_series(
            pd.Timestamp("2018-07-04T17:00:00Z"),
            pd.Timestamp("2018-07-04T23:00:00Z"))
        self.assertEqual(int(holiday_break.sum()), 120)
        # Columbus Day has no XAUUSD break in the official provider calendar.
        columbus_2018 = session_open_minute_series(
            pd.Timestamp("2018-10-08T17:00:00Z"),
            pd.Timestamp("2018-10-08T21:00:00Z"))
        self.assertEqual(int(columbus_2018.sum()), 240)

    def test_columbus_and_veterans_days_are_not_assumed_gold_closures(self):
        columbus = session_open_minute_series(
            pd.Timestamp("2017-10-09T17:00:00Z"),
            pd.Timestamp("2017-10-09T21:00:00Z"))
        veterans = session_open_minute_series(
            pd.Timestamp("2017-11-10T18:00:00Z"),
            pd.Timestamp("2017-11-10T21:00:00Z"))
        self.assertEqual(int(columbus.sum()), 240)
        self.assertEqual(int(veterans.sum()), 180)

    def test_documented_2014_thanksgiving_metals_early_close(self):
        expected = session_open_minute_series(
            pd.Timestamp("2014-11-28T18:44:00Z"),
            pd.Timestamp("2014-11-28T22:00:00Z"))
        self.assertEqual(int(expected.sum()), 1)
        self.assertEqual(int(expected.loc["2014-11-28T18:44:00Z"]), 1)
        self.assertEqual(int(expected.loc["2014-11-28T18:45:00Z"]), 0)
        start = datetime.fromisoformat("2014-11-28T18:45:00+00:00")
        end = datetime.fromisoformat("2014-11-28T22:00:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end),
                         "dukascopy-xauusd-thanksgiving-2014-friday-early-close")

    def test_documented_2015_dukascopy_thanksgiving_boundary_print_is_excluded(self):
        boundary = pd.Timestamp("2015-11-27T18:45:00Z")
        expected = session_open_minute_series(
            boundary, pd.Timestamp("2015-11-27T22:00:00Z"))
        self.assertEqual(int(expected.sum()), 0)
        self.assertEqual(int(expected.loc[boundary]), 0)
        self.assertTrue(is_documented_closed_minute(boundary))
        self.assertTrue(is_provider_break_boundary_minute(boundary))
        self.assertTrue(is_documented_closed_minute(pd.Timestamp("2015-11-27T18:46:00Z")))

    def test_documented_2016_dukascopy_thanksgiving_early_close(self):
        expected = session_open_minute_series(
            pd.Timestamp("2016-11-25T18:44:00Z"),
            pd.Timestamp("2016-11-25T22:00:00Z"))
        self.assertEqual(int(expected.sum()), 1)
        self.assertEqual(int(expected.loc["2016-11-25T18:44:00Z"]), 1)
        self.assertEqual(int(expected.loc["2016-11-25T18:45:00Z"]), 0)
        start = datetime.fromisoformat("2016-11-25T18:45:00+00:00")
        end = datetime.fromisoformat("2016-11-25T22:00:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end),
                         "dukascopy-xauusd-thanksgiving-2016-friday-early-close")

    def test_last_expected_open_minute_mask_marks_2015_early_close_boundary(self):
        index = pd.DatetimeIndex([
            "2015-11-27T18:43:00Z",
            "2015-11-27T18:44:00Z",
            "2015-11-29T23:00:00Z",
        ])
        mask = last_expected_open_minute_mask(index)
        self.assertEqual(mask.tolist(), [False, True, False])

    def test_last_expected_open_minute_mask_flattens_before_missing_friday_close_minute(self):
        # The 20:59 UTC final expected minute is absent on these Fridays.
        # Flatten at the immediately preceding observed bar, not next Sunday.
        index = pd.DatetimeIndex([
            "2019-03-15T20:58:00Z",
            "2019-03-17T22:00:00Z",
        ])
        mask = last_expected_open_minute_mask(index)
        self.assertEqual(mask.tolist(), [True, False])

    def test_last_expected_open_minute_mask_does_not_infer_close_at_truncated_chunk_end(self):
        # With no later observed bar, the final row may simply be a truncated
        # input boundary; do not mistake it for a confirmed session close.
        index = pd.DatetimeIndex(["2019-03-15T20:58:00Z"])
        mask = last_expected_open_minute_mask(index)
        self.assertEqual(mask.tolist(), [False])

    def test_official_2017_thanksgiving_early_close_is_excluded(self):
        expected = session_open_minute_series(
            pd.Timestamp("2017-11-24T18:45:00Z"),
            pd.Timestamp("2017-11-26T23:00:00Z"))
        self.assertEqual(int(expected.sum()), 0)

    def test_only_exact_documented_close_boundary_timestamps_are_flagged(self):
        from market_sessions import is_provider_break_start_timestamp, is_us_holiday_close_boundary
        self.assertTrue(is_us_holiday_close_boundary(pd.Timestamp("2017-05-29T17:00:00Z")))
        self.assertFalse(is_us_holiday_close_boundary(pd.Timestamp("2017-05-29T17:01:00Z")))
        self.assertTrue(is_provider_break_start_timestamp(pd.Timestamp("2017-11-24T18:45:00Z")))

    def test_provider_break_boundary_minute_with_second_59_is_recognized(self):
        self.assertTrue(is_provider_break_boundary_minute(pd.Timestamp("2026-11-26T19:29:00Z")))
        self.assertFalse(is_provider_break_boundary_minute(pd.Timestamp("2026-11-26T19:28:00Z")))

    def test_documented_holiday_closure_minutes_are_classified(self):
        self.assertTrue(is_documented_closed_minute(pd.Timestamp("2018-02-19T18:25:00Z")))
        self.assertTrue(is_documented_closed_minute(pd.Timestamp("2019-07-04T17:00:00Z")))
        self.assertTrue(is_documented_closed_minute(pd.Timestamp("2019-09-02T17:27:00Z")))
        self.assertTrue(is_documented_closed_minute(pd.Timestamp("2019-11-29T18:45:00Z")))
        self.assertFalse(is_documented_closed_minute(pd.Timestamp("2019-07-04T16:59:00Z")))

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

    def test_provider_calendar_uses_exact_2025_mlk_break(self):
        expected = session_open_minute_series(
            pd.Timestamp("2025-01-20T00:00:00Z"),
            pd.Timestamp("2025-01-21T00:00:00Z"))
        self.assertEqual(int(expected.sum()), 1229)
        start = datetime.fromisoformat("2025-01-20T19:29:59+00:00")
        end = datetime.fromisoformat("2025-01-20T23:01:00+00:00")
        self.assertEqual(is_expected_regular_closure(start, end), "Martin Luther King Jr. Day")


    def test_dated_dukascopy_good_friday_closures_2013_2018(self):
        cases = (
            ("2013-03-28T21:00:00Z", "2013-03-31T22:00:00Z",
             "dukascopy-xauusd-good-friday-2013"),
            ("2014-04-17T21:00:00Z", "2014-04-20T22:00:00Z",
             "dukascopy-xauusd-good-friday-2014"),
            ("2015-04-02T21:00:00Z", "2015-04-05T22:00:00Z",
             "dukascopy-xauusd-good-friday-2015"),
            ("2016-03-24T21:00:00Z", "2016-03-25T21:00:00Z",
             "dukascopy-xauusd-good-friday-2016"),
            ("2017-04-13T21:00:00Z", "2017-04-14T21:00:00Z",
             "dukascopy-xauusd-good-friday-2017"),
            ("2018-03-29T21:00:00Z", "2018-03-30T21:00:00Z",
             "dukascopy-xauusd-good-friday-2018"),
        )
        for start_text, end_text, reason in cases:
            start = pd.Timestamp(start_text)
            end = pd.Timestamp(end_text)
            expected = session_open_minute_series(start, end)
            self.assertEqual(int(expected.sum()), 0)
            self.assertEqual(
                is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime()),
                reason,
            )

        # The 2018 archive still lacks the final minute before the documented
        # 17:00 ET close; do not extend the Good-Friday closure backward to hide it.
        final_minute = session_open_minute_series(
            pd.Timestamp("2018-03-29T20:59:00Z"),
            pd.Timestamp("2018-03-29T21:00:00Z"),
        )
        self.assertEqual(int(final_minute.sum()), 1)



    def test_v15_residual_gap_minutes_remain_expected_open(self):
        cases = (
            ("2019-03-10T23:00:00Z", "2019-03-11T00:00:00Z", 60),
            ("2024-10-09T23:06:00Z", "2024-10-10T00:00:00Z", 54),
            ("2023-08-10T23:59:00Z", "2023-08-11T00:00:00Z", 1),
            ("2024-03-11T23:59:00Z", "2024-03-12T00:00:00Z", 1),
            ("2024-12-11T23:59:00Z", "2024-12-12T00:00:00Z", 1),
            ("2018-03-29T20:59:00Z", "2018-03-29T21:00:00Z", 1),
            ("2019-04-18T20:59:00Z", "2019-04-18T21:00:00Z", 1),
        )
        for start_text, end_text, expected_minutes in cases:
            with self.subTest(start=start_text):
                actual = session_open_minute_series(
                    pd.Timestamp(start_text), pd.Timestamp(end_text)
                )
                self.assertEqual(int(actual.sum()), expected_minutes)


    def test_dated_2011_2012_holiday_closures_end_at_archive_reopen(self):
        cases = (
            ("2011-12-26T00:00:00Z", "2011-12-26T22:00:00Z",
             "dukascopy-xauusd-christmas-2011"),
            ("2012-01-02T00:00:00Z", "2012-01-02T22:00:00Z",
             "dukascopy-xauusd-new-year-2012"),
        )
        for start_text, end_text, reason in cases:
            start, end = pd.Timestamp(start_text), pd.Timestamp(end_text)
            self.assertEqual(int(session_open_minute_series(start, end).sum()), 0)
            self.assertEqual(
                is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime(),
                                            tolerance_minutes=0),
                reason,
            )

    def test_dated_2013_2014_new_year_closures(self):
        cases = (
            ("2013-12-31T22:00:00Z", "2014-01-01T23:00:00Z",
             "dukascopy-xauusd-new-year-2013-2014"),
            ("2014-12-31T22:00:00Z", "2015-01-01T23:00:00Z",
             "dukascopy-xauusd-new-year-2014-2015-archive-derived"),
        )
        for start_text, end_text, reason in cases:
            start, end = pd.Timestamp(start_text), pd.Timestamp(end_text)
            self.assertEqual(int(session_open_minute_series(start, end).sum()), 0)
            self.assertEqual(
                is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime(),
                                            tolerance_minutes=0),
                reason,
            )

    def test_dated_2012_new_year_closure_is_exact(self):
        # The published Gold/Silver schedule closes at 22:00 and resumes at 23:00.
        start = pd.Timestamp("2012-12-31T22:00:00Z")
        end = pd.Timestamp("2013-01-01T23:00:00Z")
        self.assertEqual(int(session_open_minute_series(start, end).sum()), 0)
        self.assertEqual(
            is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime(),
                                         tolerance_minutes=0),
            "dukascopy-xauusd-new-year-2013",
        )
        self.assertEqual(int(session_open_minute_series(end, end + pd.Timedelta(minutes=1)).sum()), 1)

    def test_dated_2012_good_friday_closure_is_limited_to_friday(self):
        # Dukascopy's dated 2012 notice closes XAU/XAG for Friday 6 April only.
        # The raw archive has active bars inside this closure; those remain a
        # provenance conflict and must not widen the documented closure window.
        start = pd.Timestamp("2012-04-06T00:00:00Z")
        end = pd.Timestamp("2012-04-07T00:00:00Z")
        self.assertEqual(int(session_open_minute_series(start, end).sum()), 0)
        self.assertEqual(
            is_expected_regular_closure(start.to_pydatetime(), end.to_pydatetime(),
                                         tolerance_minutes=0),
            "dukascopy-xauusd-good-friday-2012",
        )
        thursday = session_open_minute_series(
            pd.Timestamp("2012-04-05T22:00:00Z"),
            pd.Timestamp("2012-04-06T00:00:00Z"),
        )
        sunday = session_open_minute_series(
            pd.Timestamp("2012-04-08T22:00:00Z"),
            pd.Timestamp("2012-04-09T00:00:00Z"),
        )
        self.assertEqual(int(thursday.sum()), 120)
        self.assertEqual(int(sunday.sum()), 120)




if __name__ == "__main__":
    unittest.main()

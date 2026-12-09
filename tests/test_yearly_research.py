import importlib.util
import unittest
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_yearly", ROOT / "scripts" / "build_xauusd_yearly_research.py")
yearly = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(yearly)

import market_sessions  # noqa: E402


def session_minutes(start: str, end: str) -> pd.Series:
    return market_sessions.session_open_minute_series(pd.Timestamp(start, tz="UTC"),
                                                      pd.Timestamp(end, tz="UTC"))


class ProviderCalendarTests(unittest.TestCase):
    def test_memorial_day_2026_uses_provider_break_not_opm_proxy(self):
        series = session_minutes("2026-05-25T16:00:00Z", "2026-05-25T19:00:00Z")
        self.assertEqual(int(series.loc["2026-05-25T17:00:00Z"]), 1)
        self.assertEqual(int(series.loc["2026-05-25T18:28:00Z"]), 1)
        self.assertEqual(int(series.loc["2026-05-25T18:29:00Z"]), 0)
        self.assertEqual(int(series.loc["2026-05-25T18:59:00Z"]), 0)

    def test_provider_holiday_proxy_is_suppressed_for_covered_years(self):
        self.assertIn(2026, market_sessions._PROVIDER_BREAK_YEARS)
        closed = session_minutes("2026-07-03T17:00:00Z", "2026-07-05T22:00:00Z")
        self.assertEqual(int(closed.sum()), 0)
        before_break = session_minutes("2026-07-03T13:00:00Z", "2026-07-03T17:00:00Z")
        self.assertEqual(int(before_break.sum()), 239)

    def test_break_loader_has_unique_ascending_start_times(self):
        starts = [entry[0] for entry in market_sessions.DUKASCOPY_XAUUSD_BREAKS_2026]
        self.assertEqual(len(starts), len(set(starts)))
        self.assertEqual(starts, sorted(starts))
        for start, end, _reason in market_sessions.DUKASCOPY_XAUUSD_BREAKS_2026:
            self.assertLess(start, end)


class CalendarFetchParsingTests(unittest.TestCase):
    def test_parse_documented_list_shape(self):
        from scripts import fetch_dukascopy_breaks as fetch

        parsed = fetch.parse_entries([
            {"id": "1", "start": 1767225600000, "end": 1767312000000, "name": "Test"},
        ])
        self.assertEqual(parsed[0]["start_utc"], "2026-01-01T00:00:00Z")
        self.assertEqual(parsed[0]["reason"], "Test")

    def test_parse_wrapped_shape(self):
        from scripts import fetch_dukascopy_breaks as fetch

        parsed = fetch.parse_entries({"breaks": [
            {"start": "2026-01-01T00:00:00Z", "end": "2026-01-02T00:00:00Z", "reason": "Holiday"},
        ]})
        self.assertEqual(len(parsed), 1)


class TimeframeTests(unittest.TestCase):
    def frame(self):
        index = pd.date_range("2026-01-05T00:00:00Z", periods=600, freq="1min")
        return pd.DataFrame({
            "open": range(600),
            "high": [value + 2 for value in range(600)],
            "low": [value - 1 for value in range(600)],
            "close": [value + 1 for value in range(600)],
            "volume": [1.0] * 600,
        }, index=index)

    def test_independent_bins_match_pandas_resample(self):
        data = self.frame()
        expected = pd.Series(1, index=data.index)
        for timeframe, rule in yearly.TIMEFRAMES.items():
            if rule is None:
                continue
            bars = yearly.resample_bars(data, rule, expected)
            bins = yearly.independent_bin(data.index, timeframe)
            self.assertEqual(pd.DatetimeIndex(bars.index).tolist(),
                             sorted(set(bins.tolist())), timeframe)

    def test_h4_and_weekly_bars_are_verified(self):
        data = self.frame()
        expected = pd.Series(1, index=data.index)
        for timeframe in ("H4", "W1", "D1"):
            bars = yearly.resample_bars(data, yearly.TIMEFRAMES[timeframe], expected)
            result = yearly.verify_timeframes(data, bars, timeframe)
            self.assertEqual(result["mismatches"], 0)
            self.assertGreater(result["bars"], 0)

    def test_incomplete_bar_is_flagged(self):
        complete = self.frame()
        data = complete.drop(complete.index[3])
        expected = pd.Series(1, index=complete.index)
        bars = yearly.resample_bars(data, "5min", expected)
        self.assertEqual(int(bars.iloc[0]["source_m1_count"]), 4)
        self.assertFalse(bool(bars.iloc[0]["is_complete"]))

    def test_range_must_be_twelve_complete_months(self):
        ranges = list(yearly.months(date(2025, 12, 1), date(2026, 12, 1)))
        self.assertEqual(len(ranges), 12)
        self.assertEqual(ranges[0], (date(2025, 12, 1), date(2026, 1, 1)))
        self.assertEqual(ranges[-1], (date(2026, 11, 1), date(2026, 12, 1)))


if __name__ == "__main__":
    unittest.main()

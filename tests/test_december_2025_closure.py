import unittest

import pandas as pd

import market_sessions


class December2025ProviderClosureTests(unittest.TestCase):
    def test_christmas_eve_closure_matches_the_archived_provider_feed(self):
        series = market_sessions.session_open_minute_series(
            pd.Timestamp("2025-12-01", tz="UTC"), pd.Timestamp("2026-01-01", tz="UTC"))
        # 31,439 proxy minutes minus the 256 provider minutes absent on both sides.
        self.assertEqual(int(series.sum()), 31183)
        self.assertEqual(int(series.loc["2025-12-24T18:44:00Z"]), 0)
        self.assertEqual(int(series.loc["2025-12-24T21:59:00Z"]), 0)
        self.assertEqual(int(series.loc["2025-12-24T23:00:00Z"]), 0)
        self.assertEqual(int(series.loc["2025-12-24T23:59:00Z"]), 0)
        self.assertEqual(int(series.loc["2025-12-25T00:00:00Z"]), 1)

    def test_single_closure_does_not_replace_the_proxy_for_2025(self):
        self.assertNotIn(2025, market_sessions._PROVIDER_BREAK_YEARS)
        series = market_sessions.session_open_minute_series(
            pd.Timestamp("2025-12-25T18:00:00Z"), pd.Timestamp("2025-12-25T23:00:00Z"))
        self.assertEqual(int(series.sum()), 0)


if __name__ == "__main__":
    unittest.main()

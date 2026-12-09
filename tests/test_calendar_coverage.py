import unittest

import market_sessions


class ProviderCalendarCoverageTests(unittest.TestCase):
    def test_partial_leading_year_keeps_the_opm_proxy(self):
        # The repository calendar covers 2026 only; 2025 dates must still use the proxy.
        self.assertIn(2026, market_sessions._PROVIDER_BREAK_YEARS)
        self.assertNotIn(2025, market_sessions._PROVIDER_BREAK_YEARS)
        self.assertNotIn(2027, market_sessions._PROVIDER_BREAK_YEARS)

    def test_provider_breaks_are_applied_whatever_the_year(self):
        # 2026-12-24/25 provider break must close the market even though 2026-12
        # is the last requested month.
        import pandas as pd

        series = market_sessions.session_open_minute_series(
            pd.Timestamp("2026-12-24T19:00:00Z"), pd.Timestamp("2026-12-26T00:00:00Z"))
        self.assertEqual(int(series.sum()), 0)

    def test_good_friday_rule_is_unchanged(self):
        import pandas as pd

        series = market_sessions.session_open_minute_series(
            pd.Timestamp("2026-04-02T21:00:00Z"), pd.Timestamp("2026-04-05T22:00:00Z"))
        self.assertEqual(int(series.sum()), 0)


if __name__ == "__main__":
    unittest.main()

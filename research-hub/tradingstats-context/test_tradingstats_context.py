import unittest

import pandas as pd

from research_hub_tradingstats_context import (
    initial_balance, london_breakout, reversion_grader,
)


def minute_frame(start, end, tz="UTC", base=2000.0):
    idx = pd.date_range(start, end, freq="min", inclusive="left", tz=tz)
    close = pd.Series(base, index=idx, dtype=float)
    return pd.DataFrame({
        "open": close,
        "high": close + 0.2,
        "low": close - 0.2,
        "close": close,
    }, index=idx)


class ContextFeatureTests(unittest.TestCase):
    def test_reversion_is_causal_and_uses_prior_atr(self):
        df = minute_frame("2026-06-01 12:00", "2026-06-01 13:00")
        df.loc[df.index[20], ["open", "high", "low", "close"]] = [2000, 2010, 1999, 2009]
        df.loc[df.index[21], ["open", "high", "low", "close"]] = [2009, 2009, 2005, 2005]
        out = reversion_grader(df, atr_period=5)
        self.assertEqual(out.index, df.index)
        self.assertGreater(out.retrace_from_relevant_extreme_atr.iloc[21], 0)

    def test_initial_balance_only_ready_after_full_window(self):
        df = minute_frame("2026-06-01 13:00", "2026-06-01 16:30")
        out = initial_balance(df, min_range_bars=55)
        # June is EDT: 09:30 New York = 13:30 UTC.
        before = out.loc["2026-06-01 13:29:00+00:00":"2026-06-01 14:29:00+00:00"]
        after = out.loc["2026-06-01 14:30:00+00:00":"2026-06-01 14:31:00+00:00"]
        self.assertFalse(before.ib_range_ready.any())
        self.assertTrue(after.ib_range_ready.any())

    def test_initial_balance_respects_winter_dst(self):
        df = minute_frame("2026-12-01 14:00", "2026-12-01 17:30")
        out = initial_balance(df, min_range_bars=55)
        # December is EST: 09:30 New York = 14:30 UTC; IB ends 15:30 UTC.
        self.assertFalse(out.loc["2026-12-01 15:29:00+00:00", "ib_range_ready"])
        self.assertTrue(out.loc["2026-12-01 15:30:00+00:00", "ib_range_ready"])

    def test_london_range_is_frozen_before_monitor_window(self):
        df = minute_frame("2026-06-01 00:00", "2026-06-01 12:00")
        # London is BST: 08:00 local = 07:00 UTC.
        df.loc["2026-06-01 07:01:00+00:00", ["open", "high", "low", "close"]] = [2001, 2002, 2001, 2002]
        out = london_breakout(df, min_range_bars=400)
        self.assertTrue(out.loc["2026-06-01 07:00:00+00:00", "london_range_ready"])
        self.assertTrue(out.loc["2026-06-01 07:01:00+00:00", "london_breakout_up"])

    def test_future_bars_do_not_change_past_reversion_features(self):
        df = minute_frame("2026-06-01 12:00", "2026-06-01 13:00")
        baseline = reversion_grader(df, atr_period=5)
        changed = df.copy()
        changed.iloc[40:, :] = changed.iloc[40:, :] * 1.5
        altered = reversion_grader(changed, atr_period=5)
        pd.testing.assert_series_equal(
            baseline.retrace_from_relevant_extreme_atr.iloc[:40],
            altered.retrace_from_relevant_extreme_atr.iloc[:40],
        )

    def test_incomplete_initial_balance_stays_unavailable(self):
        df = minute_frame("2026-06-01 13:30", "2026-06-01 14:00")
        out = initial_balance(df, min_range_bars=45)
        self.assertFalse(out.ib_range_ready.any())

    def test_naive_timestamps_rejected(self):
        df = minute_frame("2026-06-01", "2026-06-01 00:10").tz_localize(None)
        with self.assertRaises(ValueError):
            reversion_grader(df)


if __name__ == "__main__":
    unittest.main()

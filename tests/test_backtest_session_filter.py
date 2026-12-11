import unittest

import pandas as pd

from scripts.backtest_xauusd_range import filter_research_session


class BacktestSessionFilterTests(unittest.TestCase):
    def test_only_tradable_session_minutes_reach_strategy(self):
        index = pd.DatetimeIndex([
            "2025-01-20T20:00:00Z",  # MLK holiday closure
            "2025-01-21T15:00:00Z",  # regular Tuesday session
            "2025-01-25T12:00:00Z",  # Saturday
        ])
        frame = pd.DataFrame(
            {"open": [1.0, 2.0, 3.0], "high": [1.1, 2.1, 3.1],
             "low": [0.9, 1.9, 2.9], "close": [1.0, 2.0, 3.0],
             "volume": [1.0, 1.0, 0.0]},
            index=index,
        )
        filtered = filter_research_session(frame)
        self.assertEqual(list(filtered.index), [pd.Timestamp("2025-01-21T15:00:00Z")])
        self.assertEqual(len(frame), 3)  # raw in-memory source was not mutated


if __name__ == "__main__":
    unittest.main()

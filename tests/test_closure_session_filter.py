import unittest

import pandas as pd

from scripts.backtest_xauusd_range import filter_research_session


class ClosureSessionFilterTests(unittest.TestCase):
    def test_only_regular_session_rows_remain(self):
        index = pd.DatetimeIndex([
            "2025-01-20T20:00:00Z",  # official holiday closure
            "2025-01-21T15:00:00Z",  # regular trading session
            "2025-01-25T12:00:00Z",  # weekend
        ])
        frame = pd.DataFrame(
            {"open": [1.0, 2.0, 3.0], "high": [1.1, 2.1, 3.1],
             "low": [0.9, 1.9, 2.9], "close": [1.0, 2.0, 3.0],
             "volume": [1.0, 1.0, 0.0]},
            index=index,
        )
        result = filter_research_session(frame)
        self.assertEqual(list(result.index), [pd.Timestamp("2025-01-21T15:00:00Z")])
        self.assertEqual(len(frame), 3)


if __name__ == "__main__":
    unittest.main()

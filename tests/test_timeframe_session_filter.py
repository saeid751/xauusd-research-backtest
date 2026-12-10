"""Regression tests for session-filtered XAUUSD timeframe aggregation."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from scripts import download_xauusd as module


class TimeframeSessionFilterTests(unittest.TestCase):
    def test_out_of_session_extreme_is_preserved_in_m1_but_excluded_from_higher_timeframes(self):
        # 2025-01-06 is Monday in New York (EST): 17:00-18:00 is maintenance.
        index = pd.DatetimeIndex(pd.to_datetime([
            "2025-01-06T21:59:00Z",  # 16:59 EST: tradable
            "2025-01-06T22:30:00Z",  # 17:30 EST: maintenance closure
            "2025-01-06T23:00:00Z",  # 18:00 EST: tradable
        ], utc=True))
        data = pd.DataFrame({
            "open": [2600.0, 9000.0, 2602.0],
            "high": [2601.0, 9999.0, 2603.0],
            "low": [2599.0, 8000.0, 2601.0],
            "close": [2600.5, 9500.0, 2602.5],
            "volume": [1.0, 999.0, 2.0],
        }, index=index)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(module, "ROOT", root), patch.object(module, "PROCESSED", root / "processed"):
                outputs = module.resample_side(data, "bid")
                m1 = pd.read_parquet(root / "processed" / "xauusd_bid_m1.parquet")
                m5 = pd.read_parquet(root / "processed" / "xauusd_bid_m5.parquet")
                h1 = pd.read_parquet(root / "processed" / "xauusd_bid_h1.parquet")

        closure_ts = pd.Timestamp("2025-01-06T22:30:00Z")
        self.assertIn(closure_ts, m1.index)
        self.assertFalse(bool(m1.loc[closure_ts, "is_session_open"]))
        self.assertNotIn(closure_ts.floor("5min"), m5.index)
        self.assertNotIn(closure_ts.floor("h"), h1.index)
        self.assertLess(float(m5["high"].max()), 9000.0)
        self.assertEqual(outputs["M5"]["out_of_session_m1_rows"], 1)
        self.assertEqual(outputs["H1"]["out_of_session_m1_rows"], 1)
        self.assertEqual(outputs["M1"]["rows"], 3)
        self.assertEqual(outputs["M5"]["research_input_m1_rows"], 2)


if __name__ == "__main__":
    unittest.main()

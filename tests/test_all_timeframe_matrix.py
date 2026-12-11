"""End-to-end synthetic regression matrix for every XAUUSD timeframe and both sides.

Uses generated fixtures only. It does not download, alter, or certify market data.
"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts import download_xauusd as module
from market_sessions import session_open_minute_series


class AllTimeframeMatrixTests(unittest.TestCase):
    def _fixture(self):
        # Crosses the US spring DST transition and spans multiple UTC weeks.
        start = pd.Timestamp("2025-03-07T00:00:00Z")
        end = pd.Timestamp("2025-04-04T00:00:00Z")
        expected = session_open_minute_series(start, end)
        index = expected.index[expected.eq(1)]
        n = len(index)
        close = 2600.0 + np.arange(n, dtype="float64") * 0.001
        frame = pd.DataFrame({
            "open": close - 0.05, "high": close + 0.10,
            "low": close - 0.10, "close": close,
            "volume": np.ones(n, dtype="float64"),
        }, index=index)
        # Keep a deliberately extreme maintenance-break print in raw M1 only.
        closure_ts = pd.Timestamp("2025-03-10T21:30:00Z")  # 17:30 EDT
        frame.loc[closure_ts] = [9000.0, 9999.0, 8000.0, 9500.0, 999.0]
        return frame.sort_index(), closure_ts, n

    def test_all_timeframes_for_bid_and_ask(self):
        frame, closure_ts, expected_open_rows = self._fixture()
        required = {"M1", "M5", "M15", "H1", "H4", "D1", "W1", "MN1"}
        rules = {"M5": "5min", "M15": "15min", "H1": "1h",
                 "H4": "4h", "D1": "1D", "W1": "W-MON", "MN1": "MS"}
        for side in ("bid", "ask"):
            with self.subTest(side=side), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                with patch.object(module, "ROOT", root), patch.object(module, "PROCESSED", root / "processed"):
                    outputs = module.resample_side(frame, side)
                    bars = {
                        tf: pd.read_parquet(root / "processed" / f"xauusd_{side}_{tf.lower()}.parquet")
                        for tf in required
                    }

                self.assertEqual(set(outputs), required)
                self.assertEqual(len(bars["M1"]), len(frame))
                self.assertIn(closure_ts, bars["M1"].index)
                self.assertFalse(bool(bars["M1"].loc[closure_ts, "is_session_open"]))
                self.assertEqual(outputs["M1"]["out_of_session_m1_rows"], 1)

                for tf, rule in rules.items():
                    out = bars[tf]
                    with self.subTest(side=side, timeframe=tf):
                        self.assertFalse(out.empty)
                        self.assertTrue(out.index.is_monotonic_increasing)
                        self.assertFalse(out.index.has_duplicates)
                        self.assertTrue((out["high"] >= out[["open", "close", "low"]].max(axis=1)).all())
                        self.assertTrue((out["low"] <= out[["open", "close", "high"]].min(axis=1)).all())
                        self.assertTrue((out["volume"] >= 0).all())
                        self.assertEqual(int(out["source_m1_count"].sum()), expected_open_rows)
                        self.assertTrue((out["expected_m1_count"] >= out["source_m1_count"]).all())
                        self.assertLess(float(out["high"].max()), 9000.0)
                        self.assertEqual(outputs[tf]["research_input_m1_rows"], expected_open_rows)
                        self.assertEqual(outputs[tf]["complete_bars"] + outputs[tf]["incomplete_bars"], len(out))
    
                self.assertGreater(len(bars["W1"]), 1)
                monthly = bars["MN1"]
                self.assertEqual(list(monthly.index), [
                    pd.Timestamp("2025-03-01T00:00:00Z"),
                    pd.Timestamp("2025-04-01T00:00:00Z"),
                ])
                self.assertEqual(int(monthly["source_m1_count"].sum()), expected_open_rows)
                self.assertTrue((monthly["expected_m1_count"] > monthly["source_m1_count"]).all())
                self.assertFalse(monthly["is_complete"].any())  # both edge months are partial in this fixture
                self.assertEqual(outputs["MN1"]["complete_bars"] + outputs["MN1"]["incomplete_bars"], 2)


    def test_full_calendar_month_mn1_is_marked_complete(self):
        start = pd.Timestamp("2025-03-01T00:00:00Z")
        end = pd.Timestamp("2025-04-01T00:00:00Z")
        expected = session_open_minute_series(start, end)
        index = expected.index[expected.eq(1)]
        close = 2600.0 + np.arange(len(index), dtype="float64") * 0.001
        frame = pd.DataFrame({
            "open": close - 0.05, "high": close + 0.10,
            "low": close - 0.10, "close": close,
            "volume": np.ones(len(index), dtype="float64"),
        }, index=index)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(module, "ROOT", root), patch.object(module, "PROCESSED", root / "processed"):
                outputs = module.resample_side(frame, "bid")
                monthly = pd.read_parquet(root / "processed" / "xauusd_bid_mn1.parquet")

        self.assertEqual(len(monthly), 1)
        self.assertEqual(monthly.index[0], start)
        self.assertTrue(bool(monthly["is_complete"].iloc[0]))
        self.assertEqual(
            int(monthly["source_m1_count"].iloc[0]),
            int(monthly["expected_m1_count"].iloc[0]),
        )
        self.assertEqual(outputs["MN1"]["complete_bars"], 1)


if __name__ == "__main__":
    unittest.main()

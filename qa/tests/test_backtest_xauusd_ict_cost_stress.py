from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "qa" / "scripts"))

from backtest_xauusd_ict_research import (  # noqa: E402
    development_validation_selection_window,
    scale_bid_ask_spread,
)


class SourceSpreadMultiplierTests(unittest.TestCase):
    def setUp(self) -> None:
        self.index = pd.date_range("2016-01-04T00:00:00Z", periods=2, freq="min")
        self.bid = pd.DataFrame(
            {
                "open": [100.0, 101.0],
                "high": [101.0, 102.0],
                "low": [99.0, 100.0],
                "close": [100.5, 101.5],
                "volume": [2.0, 3.0],
            },
            index=self.index,
        )
        self.ask = self.bid.copy()
        for column in ("open", "high", "low", "close"):
            self.ask[column] = self.bid[column] + 0.2

    def test_multiplier_preserves_midpoint_and_scales_spread(self) -> None:
        for multiplier in (1.0, 1.5, 2.0):
            bid_scaled, ask_scaled = scale_bid_ask_spread(self.bid, self.ask, multiplier)
            for column in ("open", "high", "low", "close"):
                original_mid = (self.bid[column] + self.ask[column]) / 2.0
                scaled_mid = (bid_scaled[column] + ask_scaled[column]) / 2.0
                original_spread = self.ask[column] - self.bid[column]
                scaled_spread = ask_scaled[column] - bid_scaled[column]
                np.testing.assert_allclose(scaled_mid, original_mid, rtol=0, atol=1e-12)
                np.testing.assert_allclose(scaled_spread, original_spread * multiplier, rtol=0, atol=1e-12)
            np.testing.assert_array_equal(bid_scaled["volume"], self.bid["volume"])
            np.testing.assert_array_equal(ask_scaled["volume"], self.ask["volume"])

    def test_multiplier_one_preserves_original_prices(self) -> None:
        bid_scaled, ask_scaled = scale_bid_ask_spread(self.bid, self.ask, 1.0)
        for column in ("open", "high", "low", "close"):
            np.testing.assert_allclose(bid_scaled[column], self.bid[column], rtol=0, atol=1e-12)
            np.testing.assert_allclose(ask_scaled[column], self.ask[column], rtol=0, atol=1e-12)

    def test_negative_multiplier_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            scale_bid_ask_spread(self.bid, self.ask, -0.5)

    def test_negative_source_spread_is_rejected(self) -> None:
        crossed_ask = self.ask.copy()
        crossed_ask.loc[self.index[0], "close"] = self.bid.loc[self.index[0], "close"] - 0.1
        with self.assertRaises(ValueError):
            scale_bid_ask_spread(self.bid, crossed_ask, 1.5)

    def test_misaligned_bid_ask_indexes_are_rejected(self) -> None:
        shifted_ask = self.ask.copy()
        shifted_ask.index = shifted_ask.index + pd.Timedelta(minutes=1)
        with self.assertRaises(ValueError):
            scale_bid_ask_spread(self.bid, shifted_ask, 1.5)


class DevValidationSelectionWindowTests(unittest.TestCase):
    def test_one_year_smoke_test_is_marked_partial(self) -> None:
        result = development_validation_selection_window(
            pd.Timestamp("2016-01-01", tz="UTC"),
            pd.Timestamp("2017-01-01", tz="UTC"),
        )
        self.assertTrue(result["has_data"])
        self.assertFalse(result["is_full_dev_validation"])
        self.assertEqual(result["start"], "2016-01-01T00:00:00+00:00")
        self.assertEqual(result["end_exclusive"], "2017-01-01T00:00:00+00:00")

    def test_full_dev_validation_window_is_marked_complete(self) -> None:
        result = development_validation_selection_window(
            pd.Timestamp("2016-01-01", tz="UTC"),
            pd.Timestamp("2025-01-01", tz="UTC"),
        )
        self.assertTrue(result["has_data"])
        self.assertTrue(result["is_full_dev_validation"])

    def test_lockbox_only_has_no_dev_validation_selection_window(self) -> None:
        result = development_validation_selection_window(
            pd.Timestamp("2025-01-01", tz="UTC"),
            pd.Timestamp("2026-01-01", tz="UTC"),
        )
        self.assertFalse(result["has_data"])
        self.assertIsNone(result["start"])
        self.assertIsNone(result["end_exclusive"])


if __name__ == "__main__":
    unittest.main()

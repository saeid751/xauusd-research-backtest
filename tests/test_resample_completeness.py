import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "download_xauusd.py"
SPEC = importlib.util.spec_from_file_location("download_xauusd_resample_test", SCRIPT)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class ResampleCompletenessTests(unittest.TestCase):
    def make_data(self, missing_index=None):
        index = pd.date_range("2025-01-06T10:00:00Z", periods=5, freq="1min")
        if missing_index is not None:
            index = index.delete(missing_index)
        return pd.DataFrame({
            "open": [2600.0] * len(index),
            "high": [2601.0] * len(index),
            "low": [2599.0] * len(index),
            "close": [2600.5] * len(index),
        }, index=index)

    def test_missing_source_minute_marks_m5_bar_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.multiple(module, ROOT=root, PROCESSED=root / "processed",
                                TIMEFRAMES={"M5": "5min"}):
                module.resample_side(self.make_data(missing_index=2), "bid")
            result = pd.read_parquet(root / "processed" / "xauusd_bid_m5.parquet")
            self.assertEqual(int(result.iloc[0]["source_m1_count"]), 4)
            self.assertEqual(int(result.iloc[0]["expected_m1_count"]), 5)
            self.assertFalse(bool(result.iloc[0]["is_complete"]))

    def test_full_source_m5_bar_is_marked_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.multiple(module, ROOT=root, PROCESSED=root / "processed",
                                TIMEFRAMES={"M5": "5min"}):
                module.resample_side(self.make_data(), "bid")
            result = pd.read_parquet(root / "processed" / "xauusd_bid_m5.parquet")
            self.assertEqual(int(result.iloc[0]["source_m1_count"]), 5)
            self.assertEqual(int(result.iloc[0]["expected_m1_count"]), 5)
            self.assertTrue(bool(result.iloc[0]["is_complete"]))


if __name__ == "__main__":
    unittest.main()

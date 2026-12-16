import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.diagnose_xauusd_zero_volume_nonflat import inspect


class DiagnoseZeroVolumeNonflatTests(unittest.TestCase):
    def test_detects_zero_volume_nonflat_candle(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.csv"
            frame = pd.DataFrame({
                "timestamp": [1735689600000, 1735689660000],
                "open": [2600.0, 2601.0],
                "high": [2601.0, 2602.0],
                "low": [2599.0, 2600.0],
                "close": [2600.5, 2601.5],
                "volume": [0.0, 1.0],
            })
            frame.to_csv(path, index=False)
            # make first row non-flat zero-volume
            frame.loc[0, ["open", "high", "low", "close"]] = [2600.0, 2601.0, 2599.0, 2600.5]
            frame.loc[0, "volume"] = 0.0
            frame.to_csv(path, index=False)
            result = inspect(path)
            self.assertEqual(result["zero_volume_nonflat_rows"], 1)
            self.assertEqual(len(result["zero_volume_nonflat_records"]), 1)

    def test_flat_zero_volume_not_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.csv"
            frame = pd.DataFrame({
                "timestamp": [1735689600000],
                "open": [2600.0], "high": [2600.0], "low": [2600.0], "close": [2600.0],
                "volume": [0.0],
            })
            frame.to_csv(path, index=False)
            result = inspect(path)
            self.assertEqual(result["zero_volume_nonflat_rows"], 0)
            self.assertEqual(result["zero_volume_flat_rows"], 1)


if __name__ == "__main__":
    unittest.main()

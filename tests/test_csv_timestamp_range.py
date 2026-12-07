import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.download_xauusd import validate_csv_file


class TestCsvTimestampRange(unittest.TestCase):
    def _write(self, directory: str, timestamp: str) -> Path:
        path = Path(directory) / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
        epoch_ms = int(pd.Timestamp(timestamp, tz="UTC").timestamp() * 1000)
        pd.DataFrame([{
            "timestamp": epoch_ms,
            "open": 2600.0,
            "high": 2601.0,
            "low": 2599.0,
            "close": 2600.5,
            "volume": 1.0,
        }]).to_csv(path, index=False)
        return path

    def test_rejects_timestamp_at_exclusive_end(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "2025-02-01 00:00:00")
            valid, detail = validate_csv_file(path, min_rows=1)
            self.assertFalse(valid)
            self.assertIn("outside", detail)

    def test_accepts_timestamp_inside_requested_range(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self._write(directory, "2025-01-15 12:00:00")
            valid, detail = validate_csv_file(path, min_rows=1)
            self.assertTrue(valid, detail)


if __name__ == "__main__":
    unittest.main()

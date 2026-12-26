import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.diagnose_xauusd_session_rows import inspect


class DiagnoseXauusdSessionRowsTests(unittest.TestCase):
    def test_reports_out_of_session_timestamp_and_price_volume_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "xauusd-m1-bid-2025-01-01-2025-02-01.csv"
            stamps = pd.to_datetime(
                ["2025-01-04T12:00:00Z", "2025-01-06T15:00:00Z"],
                utc=True,
            )
            frame = pd.DataFrame({
                "timestamp": stamps.astype("datetime64[ns, UTC]").astype("int64") // 10**6,
                "open": [2650.0, 2651.0],
                "high": [2652.0, 2652.0],
                "low": [2649.0, 2650.0],
                "close": [2651.0, 2651.5],
                "volume": [7.0, 3.0],
            })
            frame.to_csv(path, index=False)

            result = inspect(path, "2025-01")

            self.assertEqual(result["out_of_session_rows"], 1)
            row = result["out_of_session_records"][0]
            self.assertEqual(row["timestamp_utc"], "2025-01-04T12:00:00+00:00")
            self.assertEqual(row["reason_from_modeled_calendar"], "Saturday")
            self.assertEqual(row["open"], 2650.0)
            self.assertEqual(row["volume"], 7.0)
            self.assertFalse(row["flat_zero_volume"])


if __name__ == "__main__":
    unittest.main()

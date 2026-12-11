import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.build_xauusd_timeframes_flat import build
from market_sessions import session_open_minute_series


class FlatArchiveTimeframeBuildTests(unittest.TestCase):
    def test_monthly_build_stitches_weekly_boundary_and_marks_missing_bins(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for month, ts in (
                ("2025-03", pd.Timestamp("2025-03-31T20:00:00Z")),
                ("2025-04", pd.Timestamp("2025-04-01T20:00:00Z")),
            ):
                for side, shift in (("BID", 0.0), ("ASK", 0.2)):
                    pd.DataFrame([{
                        "timestamp": int(ts.timestamp() * 1000),
                        "open": 3000.0 + shift, "high": 3001.0 + shift,
                        "low": 2999.0 + shift, "close": 3000.5 + shift,
                        "volume": 0.0,
                    }]).to_csv(root / f"XAUUSD_{month}_M1_{side}.csv", index=False)

            result = build(root, "2025-03", "2025-05")
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["source_file_count"], 4)
            self.assertEqual(result["output_file_count"], 28)

            for side in ("BID", "ASK"):
                weekly_path = root / f"XAUUSD_2025-03_W1_{side}.parquet"
                weekly = pd.read_parquet(weekly_path)
                boundary = weekly.loc[pd.Timestamp("2025-03-31T00:00:00Z")]
                self.assertEqual(int(boundary["source_m1_count"]), 2)
                self.assertGreater(int(boundary["expected_m1_count"]), 2)
                self.assertFalse(bool(boundary["is_complete"]))

                m5 = pd.read_parquet(root / f"XAUUSD_2025-03_M5_{side}.parquet")
                missing_bin = m5.loc[pd.Timestamp("2025-03-31T20:05:00Z")]
                self.assertEqual(int(missing_bin["source_m1_count"]), 0)
                self.assertFalse(bool(missing_bin["is_complete"]))
                self.assertTrue(pd.isna(missing_bin["open"]))

                mn1 = pd.read_parquet(root / f"XAUUSD_2025-03_MN1_{side}.parquet")
                self.assertEqual(len(mn1), 1)
                self.assertFalse(bool(mn1["is_complete"].iloc[0]))

    def test_missing_month_side_blocks_manifest_and_keeps_expected_week_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ts = pd.Timestamp("2025-03-31T20:00:00Z")
            for side in ("BID",):
                pd.DataFrame([{
                    "timestamp": int(ts.timestamp() * 1000),
                    "open": 3000.0, "high": 3001.0, "low": 2999.0,
                    "close": 3000.5, "volume": 0.0,
                }]).to_csv(root / f"XAUUSD_2025-03_M1_{side}.csv", index=False)
            result = build(root, "2025-03", "2025-04")
            self.assertEqual(result["status"], "BLOCKED_INCOMPLETE_SOURCE_OR_BUILD")
            self.assertIn("XAUUSD_2025-03_M1_ASK.csv", result["missing_source_files"])


if __name__ == "__main__":
    unittest.main()

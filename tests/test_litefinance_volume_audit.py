import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.path_a.audit_litefinance_volume_fields import audit_csv

class VolumeAuditTests(unittest.TestCase):
    def test_tick_real_volume_and_spread_points(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "x.csv"
            p.write_text(
                "time,open,high,low,close,tick_volume,real_volume,spread\n"
                "1,1,2,0,1,12,0,0\n"
                "2,1,2,0,1,0,4,5\n"
                "3,1,2,0,1,1,0,1001\n"
                "4,1,2,0,1,2,0,6\n",
                encoding="utf-8",
            )
            r = audit_csv(p)
            self.assertEqual(r["volume_candidates"]["tick_volume"]["positive"], 3)
            self.assertEqual(r["volume_candidates"]["real_volume"]["zero"], 3)
            self.assertEqual(r["spread_stats"]["zero"], 1)
            self.assertEqual(r["spread_stats"]["positive"], 3)
            self.assertEqual(r["spread_frequency"], {"0": 1, "5": 1, "1001": 1, "6": 1})
            self.assertEqual(len(r["spread_outliers"]), 1)
            self.assertEqual(r["spread_threshold_counts"]["1000"], 1)
            self.assertEqual(r["spread_outliers"][0]["prev_time"], "2")
            self.assertEqual(r["spread_outliers"][0]["next_time"], "4")
            self.assertEqual(r["spread_outliers"][0]["prev_spread_points"], "5")
            self.assertEqual(r["spread_outliers"][0]["next_spread_points"], "6")

    def test_bad_schema(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "x.csv"
            p.write_text("time,open,close\n1,1,1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                audit_csv(p)

if __name__ == "__main__":
    unittest.main()

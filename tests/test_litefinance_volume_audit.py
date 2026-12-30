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
                "2,1,2,0,1,0,4,5\n",
                encoding="utf-8",
            )
            r = audit_csv(p)
            self.assertEqual(r["volume_candidates"]["tick_volume"]["positive"], 1)
            self.assertEqual(r["volume_candidates"]["real_volume"]["zero"], 1)
            self.assertEqual(r["spread_stats"]["zero"], 1)
            self.assertEqual(r["spread_stats"]["positive"], 1)
            self.assertEqual(r["spread_frequency"], {"0": 1, "5": 1})

    def test_bad_schema(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "x.csv"
            p.write_text("time,open,close\n1,1,1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                audit_csv(p)

if __name__ == "__main__":
    unittest.main()

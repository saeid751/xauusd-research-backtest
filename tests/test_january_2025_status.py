import json
import unittest
from pathlib import Path


class January2025ArchiveTests(unittest.TestCase):
    def test_legacy_invalid_samples_are_removed_and_canonical_month_is_verified(self):
        root = Path(__file__).resolve().parents[1]

        # The old data/xauusd tree was removed after its only candle samples
        # were proven to be invalid and replaced in the canonical flat archive.
        self.assertFalse((root / "data/xauusd").exists())

        cleanup_report = (
            root / "reports/data_quality/"
            "xauusd_legacy_directory_cleanup_2026-12-12.md"
        )
        report_text = cleanup_report.read_text(encoding="utf-8")
        self.assertIn("977 bytes", report_text)
        self.assertIn("20 rows", report_text)
        self.assertIn("INVALID_SAMPLE_DO_NOT_USE", report_text)

        manifest = json.loads(
            (root / "data/output/xauusd_all/manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["total_months"], 283)
        self.assertEqual(len(manifest["bundles"]), 283)
        january = next(item for item in manifest["bundles"] if item["month"] == "2025-01")

        self.assertEqual(january["bid_rows"], 38280)
        self.assertEqual(january["ask_rows"], 38280)
        self.assertEqual(january["bid_size"], 2167603)
        self.assertEqual(january["ask_size"], 2167481)
        self.assertEqual(january["QC"], "PASS")
        self.assertNotEqual(january["bid_sha256"], january["ask_sha256"])


if __name__ == "__main__":
    unittest.main()

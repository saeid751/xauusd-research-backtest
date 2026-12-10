import io
import json
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.audit_missing_21m_sources import (
    TARGET_MONTHS,
    archive_members,
    inspect_csv_bytes,
    relevant_name,
)


class Missing21MonthSourceAuditTests(unittest.TestCase):
    def test_target_range_is_nine_missing_months(self):
        self.assertEqual(len(TARGET_MONTHS), 9)
        self.assertEqual(TARGET_MONTHS[0], "2025-03")
        self.assertEqual(TARGET_MONTHS[-1], "2025-11")

    def test_relevant_name_requires_symbol_and_target_month(self):
        self.assertTrue(relevant_name("data/xauusd/bid/xauusd-m1-bid-2025-03-01-2025-04-01.csv"))
        self.assertFalse(relevant_name("data/eurusd/eurusd-m1-bid-2025-03.csv"))
        self.assertFalse(relevant_name("data/xauusd/xauusd-m1-bid-2026-03.csv"))
        self.assertFalse(relevant_name("data/xauusd/bid/xauusd-m1-bid-2025-02-01-2025-03-01.csv"))

    def test_csv_inspection_counts_rows_and_checks_timestamp_order(self):
        raw = (
            "timestamp,open,high,low,close,volume\n"
            "1740873600000,1,2,0.5,1.5,1\n"
            "1740873660000,1.5,2,1,1.7,1\n"
        ).encode()
        result = inspect_csv_bytes(raw, "xauusd-m1-bid-2025-03.csv")
        self.assertEqual(result["csv_status"], "PARSED")
        self.assertEqual(result["rows"], 2)
        self.assertEqual(result["duplicates_adjacent"], 0)
        self.assertEqual(result["out_of_order_adjacent"], 0)
        self.assertEqual(result["invalid_timestamps"], 0)

    def test_csv_inspection_flags_duplicate_timestamp(self):
        raw = (
            "timestamp,open,high,low,close,volume\n"
            "1740873600000,1,2,0.5,1.5,1\n"
            "1740873600000,1.5,2,1,1.7,1\n"
        ).encode()
        result = inspect_csv_bytes(raw, "xauusd-m1-bid-2025-03.csv")
        self.assertEqual(result["duplicates_adjacent"], 1)

    def test_zip_inventory_lists_matching_month_member_without_extracting(self):
        with TemporaryDirectory() as tmp:
            archive_path = Path(tmp) / "archive.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(
                    "data/xauusd/bid/xauusd-m1-bid-2025-03-01-2025-04-01.csv",
                    "timestamp,open,high,low,close,volume\n",
                )
                archive.writestr("data/xauusd/bid/xauusd-m1-bid-2026-03.csv", "ignore")
            members = archive_members(archive_path)
            self.assertEqual(len(members), 1)
            self.assertIn("2025-03", members[0]["member"])


    def test_inventory_finds_target_month_inside_generic_archive_name(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive_path = root / "backup_bundle.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr(
                    "data/xauusd/bid/xauusd-m1-bid-2025-03-01-2025-04-01.csv",
                    "timestamp,open,high,low,close,volume\\n",
                )
            script = Path(__file__).resolve().parents[1] / "scripts" / "audit_missing_21m_sources.py"
            output = root / "audit-output"
            result = subprocess.run(
                [sys.executable, str(script), "--root", str(root), "--output-dir", str(output)],
                cwd=root, text=True, capture_output=True, check=True,
            )
            payload = json.loads((output / "xauusd_2025-03_2025-11_source_inventory.json").read_text())
            self.assertEqual(payload["month_hits"]["2025-03"], 1)
            self.assertIn("2025-04", payload["missing_months_in_scanned_sources"])


if __name__ == "__main__":
    unittest.main()

"""Unit tests for the read-only PD-00 data inventory."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pd00_inventory.py"


class PD00InventoryTest(unittest.TestCase):
    def test_inventory_detects_bid_ask_ohlc_and_manifest_without_modifying_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bid = root / "data/raw/dukascopy/bid"
            ask = root / "data/raw/dukascopy/ask"
            bid.mkdir(parents=True)
            ask.mkdir(parents=True)
            bid_file = bid / "xauusd-m1-bid-2025-01.csv"
            ask_file = ask / "xauusd-m1-ask-2025-01.csv"
            bid_file.write_text(
                "timestamp,open,high,low,close,volume\n"
                "1735772400000,2030,2031,2029,2030.5,10\n",
                encoding="utf-8",
            )
            ask_file.write_text(
                "timestamp,open,high,low,close,volume\n"
                "1735772400000,2030.1,2031.1,2029.1,2030.6,10\n",
                encoding="utf-8",
            )
            manifest_dir = root / "data/xauusd/2025-01"
            manifest_dir.mkdir(parents=True)
            (manifest_dir / "manifest.json").write_text(
                json.dumps({"month": "2025-01", "side": "bid", "status": "COMPLETE"}),
                encoding="utf-8",
            )
            before = {p: p.read_bytes() for p in (bid_file, ask_file)}
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--root", str(root), "--json"],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr or completed.stdout)
            report = json.loads(completed.stdout)
            self.assertEqual(report["summary"]["candidate_data_files"], 3)
            self.assertEqual(report["summary"]["csv_files_with_ohlc_header"], 2)
            by_name = {Path(x["path"]).name: x for x in report["files"]}
            self.assertEqual(by_name[bid_file.name]["side"], "bid")
            self.assertEqual(by_name[ask_file.name]["side"], "ask")
            self.assertEqual(by_name[bid_file.name]["timeframe"], "M1")
            self.assertEqual({p: p.read_bytes() for p in before}, before)

    def test_missing_root_returns_error_without_creating_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "not-created"
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--root", str(missing)],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()

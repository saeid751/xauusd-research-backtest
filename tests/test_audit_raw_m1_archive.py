"""Synthetic regression test for the read-only raw M1 archive auditor."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_raw_m1_archive.py"


class RawM1AuditTest(unittest.TestCase):
    def test_antijoin_duplicate_conflict_and_source_immutability(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            bid_dir = root / "data/raw/dukascopy/bid"
            ask_dir = root / "data/raw/dukascopy/ask"
            bid_dir.mkdir(parents=True)
            ask_dir.mkdir(parents=True)
            bid_file = bid_dir / "sample.csv"
            ask_file = ask_dir / "sample.csv"
            bid_file.write_text(
                "timestamp,open,high,low,close\n"
                "2026-12-02T23:59:00Z,100,102,99,101\n"
                "2026-12-02T23:59:00Z,100,103,99,101\n"
                "2026-12-03T23:59:00Z,101,104,100,103\n",
                encoding="utf-8",
            )
            ask_file.write_text(
                "timestamp,open,high,low,close\n"
                "2026-12-02T23:59:00Z,101,103,100,102\n"
                "2026-12-04T23:59:00Z,102,105,101,104\n",
                encoding="utf-8",
            )
            before = {
                str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in (bid_file, ask_file)
            }
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--root", str(root)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr or completed.stdout)
            report_path = root / "reports/data_quality/full_archive_audit.json"
            report = json.loads(report_path.read_text(encoding="utf-8"))
            after = {
                str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in (bid_file, ask_file)
            }

            self.assertEqual(report["bid_ask"]["common_unique_timestamps"], 1)
            self.assertEqual(len(report["bid_ask"]["bid_only"]), 1)
            self.assertEqual(len(report["bid_ask"]["ask_only"]), 1)
            self.assertEqual(
                report["bid_ask"]["bid_only"][0]["timestamp_utc"],
                "2026-12-03T23:59:00+00:00",
            )
            self.assertEqual(
                report["bid_ask"]["ask_only"][0]["timestamp_utc"],
                "2026-12-04T23:59:00+00:00",
            )
            self.assertEqual(
                report["sides"]["bid"]["summary"]["conflicting_duplicate_timestamp_groups"],
                1,
            )
            largest_bid_gap = report["sides"]["bid"]["gaps"]["largest_gaps"][0]
            self.assertEqual(largest_bid_gap["from_utc"], "2026-12-02T23:59:00+00:00")
            self.assertEqual(largest_bid_gap["to_utc"], "2026-12-03T23:59:00+00:00")
            self.assertEqual(report["sides"]["bid"]["gaps"]["session_calendar"]["unexpected_runs"], 1)
            self.assertEqual(before, after, "source CSVs must remain byte-identical")


if __name__ == "__main__":
    unittest.main()

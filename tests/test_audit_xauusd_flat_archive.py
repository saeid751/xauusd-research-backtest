import tempfile
import unittest
from pathlib import Path

from scripts.audit_xauusd_flat_archive import (
    TEN_MONTHS, RECOVERY_MONTHS, classify_flat_directory,
    compare_frames, audit,
)
import pandas as pd


class FlatArchiveAuditTests(unittest.TestCase):
    def test_expected_ranges(self):
        self.assertEqual(len(TEN_MONTHS), 120)
        self.assertEqual((TEN_MONTHS[0], TEN_MONTHS[-1]), ("2016-12", "2026-11"))
        self.assertEqual(len(RECOVERY_MONTHS), 21)
        self.assertEqual((RECOVERY_MONTHS[0], RECOVERY_MONTHS[-1]), ("2025-03", "2026-11"))

    def test_classifies_flat_suffixes_without_subfolders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in (
                "xauusd-2016-12.tar.gz",
                "xauusd-2025-03-ten_year.tar.gz",
                "xauusd-2025-03-recovery_21m.tar.gz",
            ):
                (root / name).touch()
            ten, recovery, unexpected = classify_flat_directory(root)
            self.assertEqual(set(ten), {"2016-12", "2025-03"})
            self.assertEqual(set(recovery), {"2025-03"})
            self.assertEqual(unexpected, [])

    def test_rejects_duplicate_source_month(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "xauusd-2025-03.tar.gz").touch()
            (root / "xauusd-2025-03-ten_year.tar.gz").touch()
            with self.assertRaisesRegex(ValueError, "duplicate ten_year bundle"):
                classify_flat_directory(root)

    def test_overlap_compares_timestamps_and_all_ohlcv(self):
        idx = pd.DatetimeIndex(pd.to_datetime(["2025-03-01T00:00:00Z"], utc=True))
        frame = pd.DataFrame(
            {"open":[1.0], "high":[2.0], "low":[0.5], "close":[1.5], "volume":[3.0]},
            index=idx,
        )
        self.assertTrue(compare_frames(frame, frame.copy(), "2025-03", "Bid")["identical"])
        changed = frame.copy()
        changed.loc[idx[0], "close"] = 1.6
        with self.assertRaisesRegex(ValueError, "OHLCV mismatch"):
            compare_frames(frame, changed, "2025-03", "Ask")
        shifted = frame.copy()
        shifted.index = shifted.index + pd.Timedelta(minutes=1)
        with self.assertRaisesRegex(ValueError, "timestamp mismatch"):
            compare_frames(frame, shifted, "2025-03", "Bid")

    def test_missing_months_block_backtest(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = audit(Path(tmp))
            self.assertEqual(report["status"], "BLOCKED_INCOMPLETE_OR_INVALID")
            self.assertFalse(report["backtest_allowed"])
            self.assertEqual(len(report["missing"]["ten_year"]), 120)
            self.assertEqual(len(report["missing"]["recovery_21m"]), 21)


if __name__ == "__main__":
    unittest.main()

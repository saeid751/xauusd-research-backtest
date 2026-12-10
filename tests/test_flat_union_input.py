import tempfile
import unittest
from pathlib import Path

from scripts.backtest_xauusd_archive_union import (
    TEN_MONTHS if False else month_labels,
    TEN_START, TEN_END, RECOVERY_START, RECOVERY_END,
    prepare_flat_source_dirs,
)


class FlatUnionInputTests(unittest.TestCase):
    def make_flat_archive(self, root: Path):
        ten_months = month_labels(TEN_START, TEN_END)
        recovery_months = month_labels(RECOVERY_START, RECOVERY_END)
        for month in ten_months:
            suffix = "-ten_year" if month in recovery_months else ""
            (root / f"xauusd-{month}{suffix}.tar.gz").touch()
        for month in recovery_months:
            (root / f"xauusd-{month}-recovery_21m.tar.gz").touch()
        return ten_months, recovery_months

    def test_flat_141_bundle_layout_creates_only_temporary_symlinks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "monthly"
            root.mkdir()
            ten_months, recovery_months = self.make_flat_archive(root)
            work = Path(temp) / "work"
            ten_dir, recovery_dir, canonical_dir, count = prepare_flat_source_dirs(root, work)
            self.assertEqual(len(ten_months), 120)
            self.assertEqual(len(recovery_months), 21)
            self.assertEqual(count, 141)
            self.assertEqual(len(list(root.glob("*.tar.gz"))), 141)
            self.assertEqual(len(list(canonical_dir.glob("*.tar.gz"))), 120)
            self.assertTrue(all(p.is_symlink() for p in canonical_dir.glob("*.tar.gz")))
            selected = canonical_dir / "xauusd-2025-03.tar.gz"
            self.assertEqual(selected.resolve().name, "xauusd-2025-03-recovery_21m.tar.gz")
            self.assertEqual(len(list(ten_dir.glob("*.tar.gz"))), 120)
            self.assertEqual(len(list(recovery_dir.glob("*.tar.gz"))), 21)

    def test_missing_month_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "monthly"
            root.mkdir()
            self.make_flat_archive(root)
            (root / "xauusd-2018-02.tar.gz").unlink()
            with self.assertRaisesRegex(ValueError, "coverage mismatch"):
                prepare_flat_source_dirs(root, Path(temp) / "work")


if __name__ == "__main__":
    unittest.main()

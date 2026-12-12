import unittest

from scripts.backtest_xauusd_archive_union import (
    assert_month_coverage, month_labels, TEN_START, TEN_END,
    RECOVERY_START, RECOVERY_END,
)


class ExactArchiveCoverageGateTests(unittest.TestCase):
    def info(self, months):
        return [{"month": month} for month in months]

    def test_exact_120_month_source_passes(self):
        expected = month_labels(TEN_START, TEN_END)
        self.assertEqual(len(expected), 120)
        assert_month_coverage(self.info(expected), expected, "10-year source")

    def test_112_month_source_fails_closed(self):
        expected = month_labels(TEN_START, TEN_END)
        partial = expected[:112]
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            assert_month_coverage(self.info(partial), expected, "10-year source")

    def test_exact_21_month_recovery_passes(self):
        expected = month_labels(RECOVERY_START, RECOVERY_END)
        self.assertEqual(len(expected), 21)
        assert_month_coverage(self.info(expected), expected, "21-month recovery source")

    def test_20_month_recovery_fails_closed(self):
        expected = month_labels(RECOVERY_START, RECOVERY_END)
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            assert_month_coverage(self.info(expected[:-1]), expected, "21-month recovery source")

    def test_duplicate_month_fails_closed(self):
        expected = month_labels(RECOVERY_START, RECOVERY_END)
        duplicate = self.info(expected + [expected[-1]])
        with self.assertRaisesRegex(ValueError, "coverage mismatch"):
            assert_month_coverage(duplicate, expected, "21-month recovery source")


if __name__ == "__main__":
    unittest.main()

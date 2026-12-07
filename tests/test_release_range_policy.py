import unittest
from datetime import date

from scripts.restore_xauusd_release_range import month_ranges, release_tag, validate_range


class ReleaseRangePolicyTests(unittest.TestCase):
    def test_only_initial_source_month_may_be_partial(self):
        validate_range(date(2003, 5, 5), date(2003, 7, 1))
        validate_range(date(2025, 1, 1), date(2025, 3, 1))
        with self.assertRaisesRegex(ValueError, "cannot precede"):
            validate_range(date(2003, 5, 4), date(2003, 6, 1))
        with self.assertRaisesRegex(ValueError, "first day of a month"):
            validate_range(date(2025, 1, 15), date(2025, 2, 1))
        with self.assertRaisesRegex(ValueError, "first day of a month"):
            validate_range(date(2025, 1, 1), date(2025, 2, 15))

    def test_partial_initial_month_and_full_months_have_canonical_release_tags(self):
        windows = list(month_ranges(date(2003, 5, 5), date(2003, 7, 1)))
        self.assertEqual(
            windows,
            [(date(2003, 5, 5), date(2003, 6, 1)),
             (date(2003, 6, 1), date(2003, 7, 1))],
        )
        self.assertEqual(
            release_tag(*windows[0]),
            "xauusd-data-2003-05-2003-05-05-2003-06-01-v1",
        )


if __name__ == "__main__":
    unittest.main()

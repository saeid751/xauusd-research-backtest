import importlib.util
import unittest
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "freebuff_xauusd_yearly.py"
SPEC = importlib.util.spec_from_file_location("freebuff_xauusd_yearly", SCRIPT)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class FreebuffMonthPlannerTests(unittest.TestCase):
    def test_partial_year_month_boundaries_are_correct(self):
        actual = list(runner.iter_months(date(2025, 1, 15), date(2025, 4, 1)))
        self.assertEqual(actual, [
            (date(2025, 1, 15), date(2025, 2, 1)),
            (date(2025, 2, 1), date(2025, 3, 1)),
            (date(2025, 3, 1), date(2025, 4, 1)),
        ])

    def test_full_year_has_twelve_months(self):
        actual = list(runner.iter_months(date(2025, 1, 1), date(2026, 1, 1)))
        self.assertEqual(len(actual), 12)

    def test_ten_year_range_can_be_planned_as_120_months(self):
        actual = list(runner.iter_months(date(2015, 1, 1), date(2025, 1, 1)))
        self.assertEqual(len(actual), 120)


if __name__ == "__main__":
    unittest.main()

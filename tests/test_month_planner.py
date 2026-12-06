import importlib.util
import unittest
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "plan_months.py"
SPEC = importlib.util.spec_from_file_location("xauusd_plan_months", SCRIPT)
planner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(planner)


class PlannerTests(unittest.TestCase):
    def test_calendar_year_produces_twelve_independent_months(self):
        items = list(planner.months(date(2025, 1, 1), date(2026, 1, 1)))
        self.assertEqual(len(items), 12)
        self.assertEqual(items[0], (date(2025, 1, 1), date(2025, 2, 1)))
        self.assertEqual(items[-1], (date(2025, 12, 1), date(2026, 1, 1)))

    def test_ten_years_exceed_single_run_limit_of_sixty_months(self):
        items = list(planner.months(date(2015, 1, 1), date(2025, 1, 1)))
        self.assertEqual(len(items), 120)
        self.assertGreater(len(items), 60)


if __name__ == "__main__":
    unittest.main()

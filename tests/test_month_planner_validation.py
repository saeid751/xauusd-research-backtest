import unittest
from datetime import date

from scripts.plan_months import build_matrix, months


class PlannerTests(unittest.TestCase):
    def test_calendar_year_produces_twelve_independent_months(self):
        items = list(months(date(2025, 1, 1), date(2026, 1, 1)))
        self.assertEqual(len(items), 12)
        self.assertEqual(items[0], (date(2025, 1, 1), date(2025, 2, 1)))
        self.assertEqual(items[-1], (date(2025, 12, 1), date(2026, 1, 1)))

    def test_initial_partial_month_is_preserved(self):
        items = build_matrix(date(2003, 5, 5), date(2003, 7, 1))
        self.assertEqual(items[0]["from"], "2003-05-05")
        self.assertEqual(items[0]["to"], "2003-06-01")
        self.assertEqual(items[0]["label"], "2003-05")

    def test_ten_years_exceed_single_run_limit_of_sixty_months(self):
        with self.assertRaisesRegex(ValueError, "limit is 60"):
            build_matrix(date(2015, 1, 1), date(2025, 1, 1))

    def test_rejects_empty_or_reversed_range(self):
        for start, end in [
            (date(2025, 1, 1), date(2025, 1, 1)),
            (date(2025, 2, 1), date(2025, 1, 1)),
        ]:
            with self.subTest(start=start, end=end):
                with self.assertRaisesRegex(ValueError, "earlier than"):
                    build_matrix(start, end)

    def test_rejects_zero_or_negative_batch_limit(self):
        for limit in (0, -1):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError, "at least 1"):
                    build_matrix(date(2025, 1, 1), date(2025, 2, 1), max_months=limit)

    def test_rejects_unknown_or_duplicate_sides(self):
        with self.assertRaisesRegex(ValueError, "unsupported side"):
            build_matrix(date(2025, 1, 1), date(2025, 2, 1), sides="bid mid")
        with self.assertRaisesRegex(ValueError, "exactly once"):
            build_matrix(date(2025, 1, 1), date(2025, 2, 1), sides="bid bid")

    def test_matrix_has_stable_month_labels_and_side_values(self):
        items = build_matrix(date(2025, 11, 1), date(2026, 2, 1), sides="ask")
        self.assertEqual(
            [(x["label"], x["from"], x["to"], x["sides"]) for x in items],
            [
                ("2025-11", "2025-11-01", "2025-12-01", "ask"),
                ("2025-12", "2025-12-01", "2026-01-01", "ask"),
                ("2026-01", "2026-01-01", "2026-02-01", "ask"),
            ],
        )


if __name__ == "__main__":
    unittest.main()

import importlib.util
import unittest
import contextlib
import io
from unittest.mock import patch
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "freebuff_xauusd_yearly.py"
SPEC = importlib.util.spec_from_file_location("freebuff_xauusd_yearly", SCRIPT)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class FreebuffMonthPlannerTests(unittest.TestCase):
    def test_runner_is_marked_noncanonical(self):
        self.assertIn("not the canonical durable archive publisher", runner.__doc__)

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

    def test_plan_only_does_not_invoke_download_runner(self):
        argv = ["freebuff_xauusd_yearly.py", "--start", "2025-01-01",
                "--end", "2026-01-01", "--plan-only"]
        output = io.StringIO()
        with patch("sys.argv", argv), patch.object(runner, "run") as run_mock:
            with contextlib.redirect_stdout(output):
                result = runner.main()
        self.assertEqual(result, 0)
        run_mock.assert_not_called()
        self.assertIn("PLAN ONLY", output.getvalue())

    def test_download_requires_explicit_confirmation(self):
        argv = ["freebuff_xauusd_yearly.py", "--start", "2025-01-01",
                "--end", "2026-01-01"]
        with patch("sys.argv", argv), patch.object(runner, "run") as run_mock:
            with self.assertRaises(SystemExit) as raised:
                runner.main()
        self.assertEqual(raised.exception.code, 2)
        run_mock.assert_not_called()

    def test_m1_request_before_provider_history_is_rejected(self):
        argv = ["freebuff_xauusd_yearly.py", "--start", "2003-05-04",
                "--end", "2004-05-04", "--plan-only"]
        with patch("sys.argv", argv), patch.object(runner, "run") as run_mock:
            with self.assertRaises(SystemExit) as raised:
                runner.main()
        self.assertEqual(raised.exception.code, 2)
        run_mock.assert_not_called()


if __name__ == "__main__":
    unittest.main()

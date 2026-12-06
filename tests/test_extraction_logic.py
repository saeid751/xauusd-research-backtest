from datetime import date
import importlib.util
import unittest
from unittest.mock import patch
import subprocess
import tempfile
from pathlib import Path

import pandas as pd

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "download_xauusd.py"
SPEC = importlib.util.spec_from_file_location("download_xauusd", MODULE_PATH)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


class MonthRangeTests(unittest.TestCase):
    def test_partial_year_is_split_at_calendar_months(self):
        ranges = list(module.month_ranges(date(2025, 1, 15), date(2025, 4, 1)))
        self.assertEqual(
            ranges,
            [
                (date(2025, 1, 15), date(2025, 2, 1)),
                (date(2025, 2, 1), date(2025, 3, 1)),
                (date(2025, 3, 1), date(2025, 4, 1)),
            ],
        )

    def test_year_is_twelve_months(self):
        ranges = list(module.month_ranges(date(2025, 1, 1), date(2026, 1, 1)))
        self.assertEqual(len(ranges), 12)


class DownloadClassificationTests(unittest.TestCase):
    def run_mock_download(self, stdout, stderr="", returncode=0):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(module, "RAW", Path(tmp)):
                completed = subprocess.CompletedProcess(
                    args=["dukascopy-node"], returncode=returncode,
                    stdout=stdout, stderr=stderr
                )
                with patch.object(module, "_run_cli", return_value=completed):
                    return module.attempt_download(
                        "bid", date(2025, 1, 1), date(2025, 2, 1)
                    )

    def test_silent_success_without_csv_is_not_confirmed_no_data(self):
        status, _ = self.run_mock_download("")
        self.assertEqual(status, module.STATUS_FAILED)

    def test_explicit_empty_dataset_is_classified_as_no_data(self):
        status, _ = self.run_mock_download("Error: empty dataset")
        self.assertEqual(status, module.STATUS_NO_DATA)


class GapReportTests(unittest.TestCase):
    def report(self, start, end):
        index = pd.DatetimeIndex([pd.Timestamp(start), pd.Timestamp(end)])
        return module.gap_report(index)

    def test_weekend_closure_is_not_unexpected(self):
        result = self.report("2025-01-03T21:00:00Z", "2025-01-05T22:00:00Z")
        self.assertEqual(result["unexpected_runs"], 0)

    def test_multi_year_archive_hole_is_unexpected(self):
        result = self.report("2003-10-31T21:00:00Z", "2025-01-01T00:00:00Z")
        self.assertEqual(result["unexpected_runs"], 1)
        self.assertGreater(result["unexpected_minutes"], 72 * 60)

    def test_midweek_long_gap_is_not_hidden_as_market_closure(self):
        result = self.report("2025-01-06T10:00:00Z", "2025-01-07T10:00:00Z")
        self.assertEqual(result["unexpected_runs"], 1)


if __name__ == "__main__":
    unittest.main()

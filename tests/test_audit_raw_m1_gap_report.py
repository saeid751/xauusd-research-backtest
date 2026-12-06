"""Regression tests for the raw M1 gap-report timestamp alignment."""
import unittest

import pandas as pd

from scripts.audit_raw_m1_archive import gap_report


def frame(times):
    index = pd.DatetimeIndex(times)
    return pd.DataFrame(index=index)


class GapReportTests(unittest.TestCase):
    def test_first_interval_gap_uses_correct_endpoints(self):
        report = gap_report(frame([
            "2025-01-01T00:00:00Z",
            "2025-01-01T00:15:00Z",
        ]))
        self.assertEqual(report["gaps_over_10_minutes"], 1)
        self.assertEqual(
            report["largest_gaps"][0],
            {
                "from_utc": "2025-01-01T00:00:00+00:00",
                "to_utc": "2025-01-01T00:15:00+00:00",
                "duration_minutes": 15.0,
            },
        )

    def test_gap_after_normal_interval_uses_correct_endpoints(self):
        report = gap_report(frame([
            "2025-01-01T00:00:00Z",
            "2025-01-01T00:01:00Z",
            "2025-01-01T00:15:00Z",
        ]))
        self.assertEqual(
            report["largest_gaps"][0]["from_utc"],
            "2025-01-01T00:01:00+00:00",
        )
        self.assertEqual(
            report["largest_gaps"][0]["to_utc"],
            "2025-01-01T00:15:00+00:00",
        )
        self.assertEqual(report["largest_gaps"][0]["duration_minutes"], 14.0)

    def test_multiple_gaps_are_sorted_by_duration_not_shifted(self):
        report = gap_report(frame([
            "2025-01-01T00:00:00Z",
            "2025-01-01T00:01:00Z",
            "2025-01-01T00:15:00Z",
            "2025-01-01T00:16:00Z",
            "2025-01-01T02:00:00Z",
        ]))
        self.assertEqual(report["gaps_over_10_minutes"], 2)
        self.assertEqual(
            report["largest_gaps"][0]["from_utc"],
            "2025-01-01T00:16:00+00:00",
        )
        self.assertEqual(
            report["largest_gaps"][0]["to_utc"],
            "2025-01-01T02:00:00+00:00",
        )
        self.assertEqual(report["largest_gaps"][0]["duration_minutes"], 104.0)


if __name__ == "__main__":
    unittest.main()

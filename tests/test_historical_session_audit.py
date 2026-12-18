import unittest

import pandas as pd

from scripts.audit_xauusd_historical_sessions import analyze_frame
from market_sessions import session_open_minute_series


class HistoricalSessionAuditTests(unittest.TestCase):
    def _frame(self, start, end, extra_outside=()):
        expected = session_open_minute_series(start, end)
        expected_open = pd.DatetimeIndex(expected.index[expected.astype(bool)])
        missing_stamp = pd.Timestamp("2025-01-06T21:57:00Z")
        observed = expected_open.delete(expected_open.get_loc(missing_stamp)) if missing_stamp in expected_open else expected_open
        if extra_outside:
            observed = observed.append(pd.DatetimeIndex(extra_outside))
        observed = observed.sort_values()
        rows = []
        for stamp in observed:
            if stamp in extra_outside:
                rows.append({
                    "timestamp": int(stamp.timestamp() * 1000),
                    "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.5,
                    "volume": 2.0,
                })
            else:
                rows.append({
                    "timestamp": int(stamp.timestamp() * 1000),
                    "open": 100.0, "high": 100.0, "low": 100.0, "close": 100.0,
                    "volume": 1.0,
                })
        return pd.DataFrame(rows)

    def test_reports_exact_missing_expected_minute_and_active_outside_rows(self):
        start = pd.Timestamp("2025-01-06T21:55:00Z")
        end = pd.Timestamp("2025-01-06T23:05:00Z")
        outside = [pd.Timestamp("2025-01-06T22:00:00Z"),
                   pd.Timestamp("2025-01-06T22:02:00Z")]
        report = analyze_frame(self._frame(start, end, outside), start, end)
        self.assertEqual(report["missing_expected_open_minutes"], 1)
        self.assertEqual(report["longest_missing_expected_runs"][0]["from_utc"],
                         "2025-01-06T21:57:00+00:00")
        self.assertEqual(report["out_of_session_rows"], 2)
        self.assertEqual(report["out_of_session_active_rows"], 2)
        self.assertEqual(report["certification"], "NOT_CERTIFIED")

    def test_flat_zero_volume_outside_rows_are_counted_separately(self):
        start = pd.Timestamp("2025-01-06T21:59:00Z")
        end = pd.Timestamp("2025-01-06T23:02:00Z")
        outside = [pd.Timestamp("2025-01-06T22:00:00Z")]
        frame = self._frame(start, end, outside)
        pos = frame.index[frame["timestamp"] == int(outside[0].timestamp() * 1000)][0]
        frame.loc[pos, ["open", "high", "low", "close"]] = 100.0
        frame.loc[pos, "volume"] = 0.0
        report = analyze_frame(frame, start, end)
        self.assertEqual(report["out_of_session_rows"], 1)
        self.assertEqual(report["out_of_session_flat_zero_volume_rows"], 1)
        self.assertEqual(report["out_of_session_active_rows"], 0)

    def test_non_finite_prices_are_rejected(self):
        start = pd.Timestamp("2025-01-06T21:55:00Z")
        end = pd.Timestamp("2025-01-06T23:05:00Z")
        frame = self._frame(start, end)
        frame.loc[0, "close"] = float("inf")
        with self.assertRaisesRegex(ValueError, "non-finite"):
            analyze_frame(frame, start, end)

    def test_duplicate_timestamps_are_rejected(self):
        start = pd.Timestamp("2025-01-06T21:55:00Z")
        end = pd.Timestamp("2025-01-06T23:05:00Z")
        frame = self._frame(start, end)
        frame = pd.concat([frame, frame.iloc[[0]]], ignore_index=True).sort_values("timestamp")
        with self.assertRaisesRegex(ValueError, "duplicate timestamps"):
            analyze_frame(frame, start, end)


if __name__ == "__main__":
    unittest.main()

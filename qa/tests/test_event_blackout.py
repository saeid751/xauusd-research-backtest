import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
QA_SCRIPTS = ROOT / "qa" / "scripts"
if str(QA_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(QA_SCRIPTS))

from event_blackout import event_blackout_mask, apply_event_blackout


class EventBlackoutTests(unittest.TestCase):
    def setUp(self):
        self.events = pd.DataFrame({
            "timestamp_utc": [
                "2025-01-06T12:00:00+00:00",
                "2025-01-07T13:30:00+00:00",
            ],
            "time_status": [
                "EXPLICIT_BLS_TIME",
                "INFERRED_FED_PRE_2013_TYPICAL_PATTERN",
            ],
        })

    def test_inclusive_plus_minus_window_boundaries(self):
        index = pd.DatetimeIndex([
            "2025-01-06T11:44:00Z",
            "2025-01-06T11:45:00Z",
            "2025-01-06T12:00:00Z",
            "2025-01-06T12:15:00Z",
            "2025-01-06T12:16:00Z",
        ])
        mask = event_blackout_mask(index, self.events, window_minutes=15)
        self.assertEqual(mask.tolist(), [False, True, True, True, False])

    def test_explicit_only_sensitivity_excludes_inferred_fomc(self):
        index = pd.DatetimeIndex([
            "2025-01-07T13:15:00Z",
            "2025-01-07T13:30:00Z",
            "2025-01-07T13:45:00Z",
        ])
        mask = event_blackout_mask(index, self.events, window_minutes=15, include_inferred=False)
        self.assertEqual(mask.tolist(), [False, False, False])

    def test_trade_filter_preserves_rows_and_marks_eligibility(self):
        trades = pd.DataFrame({
            "entry_time": ["2025-01-06T11:50:00Z", "2025-01-06T12:20:00Z"],
            "r_multiple": [1.0, -1.0],
        })
        result = apply_event_blackout(trades, self.events, window_minutes=15)
        self.assertEqual(len(result), 2)
        self.assertEqual(result["event_blackout"].tolist(), [True, False])
        self.assertEqual(result["eligible_after_event_filter"].tolist(), [False, True])
        self.assertNotIn("event_blackout", trades.columns)

    def test_naive_timestamp_index_is_rejected(self):
        with self.assertRaises(ValueError):
            event_blackout_mask(pd.date_range("2025-01-06", periods=2, freq="1min"), self.events)


if __name__ == "__main__":
    unittest.main()

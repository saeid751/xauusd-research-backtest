import unittest
import pandas as pd

from market_sessions_official_2026 import (
    provider_boundary_partial_m1_slots,
    session_open_minute_series,
)


class OfficialDukascopyCalendarTests(unittest.TestCase):
    def test_may_2026_uses_official_memorial_day_break_not_opm_proxy(self):
        start = pd.Timestamp("2026-05-01T00:00:00Z")
        end = pd.Timestamp("2026-06-01T00:00:00Z")
        slots = session_open_minute_series(start, end)
        expected = slots.index[slots.astype(bool)]
        self.assertEqual(len(expected), 28829)
        # Dukascopy's break starts at 18:29:59 UTC (14:29:59 EDT).
        # The M1 interval beginning 18:29 overlaps that break and is excluded.
        self.assertIn(pd.Timestamp("2026-05-25T18:28:00Z"), expected)
        self.assertNotIn(pd.Timestamp("2026-05-25T18:29:00Z"), expected)
        self.assertEqual(
            list(provider_boundary_partial_m1_slots(start, end)),
            [pd.Timestamp("2026-05-25T18:29:00Z")],
        )


if __name__ == "__main__":
    unittest.main()

import unittest
import pandas as pd
from scripts.backtest_xauusd_archive_union import (
    compare_overlap, merge_prefer_recovery, assert_aligned, month_labels
)

class ArchiveUnionTests(unittest.TestCase):
    def frame(self, times, offset=0.0):
        idx = pd.DatetimeIndex(pd.to_datetime(times, utc=True))
        vals = [1.0 + offset + i for i in range(len(idx))]
        return pd.DataFrame({
            "open": vals, "high": [x + 0.2 for x in vals],
            "low": [x - 0.2 for x in vals], "close": vals,
            "volume": [1.0] * len(vals)
        }, index=idx)

    def test_exact_21m_overlap_is_verified_and_counted_once(self):
        ten = self.frame(["2025-03-01T00:00:00Z","2025-03-01T00:01:00Z",
                          "2025-04-01T00:00:00Z"])
        recovery = self.frame(["2025-03-01T00:00:00Z","2025-03-01T00:01:00Z"])
        audit = compare_overlap(ten, recovery, ["2025-03"], "Bid")
        self.assertTrue(audit["all_identical"])
        merged = merge_prefer_recovery(ten, recovery, ["2025-03"])
        self.assertEqual(len(merged), 3)
        self.assertFalse(merged.index.has_duplicates)

    def test_conflicting_price_fails_closed(self):
        ten = self.frame(["2025-03-01T00:00:00Z"])
        recovery = self.frame(["2025-03-01T00:00:00Z"], offset=0.01)
        with self.assertRaisesRegex(ValueError, "OHLCV conflict"):
            compare_overlap(ten, recovery, ["2025-03"], "Ask")

    def test_missing_overlap_timestamp_fails_closed(self):
        ten = self.frame(["2025-03-01T00:00:00Z","2025-03-01T00:01:00Z"])
        recovery = self.frame(["2025-03-01T00:00:00Z"])
        with self.assertRaisesRegex(ValueError, "timestamp mismatch"):
            compare_overlap(ten, recovery, ["2025-03"], "Bid")

    def test_month_plan_boundaries(self):
        self.assertEqual(len(month_labels("2016-12-01","2026-12-01")), 120)
        self.assertEqual(len(month_labels("2025-03-01","2026-12-01")), 21)

    def test_bid_ask_alignment_is_required(self):
        bid = self.frame(["2025-03-01T00:00:00Z"])
        ask = self.frame(["2025-03-01T00:01:00Z"])
        with self.assertRaisesRegex(ValueError, "not exactly aligned"):
            assert_aligned(bid, ask, "test")

if __name__ == "__main__":
    unittest.main()

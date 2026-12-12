import tempfile
import unittest
from pathlib import Path
import pandas as pd
from scripts.backtest_xauusd_archive_union import (
    compare_overlap, assert_aligned, month_labels, build_canonical_archive
)

class CanonicalArchiveTests(unittest.TestCase):
    def frame(self, times, offset=0.0):
        idx = pd.DatetimeIndex(pd.to_datetime(times, utc=True))
        vals = [1.0 + offset + i for i in range(len(idx))]
        return pd.DataFrame({"open":vals,"high":[x+.2 for x in vals],"low":[x-.2 for x in vals],
                             "close":vals,"volume":[1.0]*len(vals)}, index=idx)

    def test_exact_overlap(self):
        ten=self.frame(["2025-03-01T00:00:00Z","2025-03-01T00:01:00Z","2025-04-01T00:00:00Z"])
        rec=self.frame(["2025-03-01T00:00:00Z","2025-03-01T00:01:00Z"])
        self.assertTrue(compare_overlap(ten,rec,["2025-03"],"Bid")["all_identical"])

    def test_conflict_rejected(self):
        with self.assertRaisesRegex(ValueError,"OHLCV conflict"):
            compare_overlap(self.frame(["2025-03-01T00:00:00Z"]),
                            self.frame(["2025-03-01T00:00:00Z"],.1),["2025-03"],"Ask")

    def test_timestamp_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError,"timestamp conflict"):
            compare_overlap(self.frame(["2025-03-01T00:00:00Z","2025-03-01T00:01:00Z"]),
                            self.frame(["2025-03-01T00:00:00Z"]),["2025-03"],"Bid")

    def test_month_ranges(self):
        self.assertEqual(len(month_labels("2016-12-01","2026-12-01")),120)
        self.assertEqual(len(month_labels("2025-03-01","2026-12-01")),21)

    def test_bid_ask_alignment(self):
        with self.assertRaisesRegex(ValueError,"Bid/Ask mismatch"):
            assert_aligned(self.frame(["2025-03-01T00:00:00Z"]),
                           self.frame(["2025-03-01T00:01:00Z"]),"test")

if __name__ == "__main__":
    unittest.main()

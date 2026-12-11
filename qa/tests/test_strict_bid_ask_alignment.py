import sys
import unittest
from pathlib import Path
import pandas as pd

QA_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(QA_ROOT))
from scripts.backtest_xauusd_range import align_bid_ask


class StrictBidAskAlignmentTests(unittest.TestCase):
    def _frame(self, stamps):
        idx = pd.DatetimeIndex(stamps)
        return pd.DataFrame({"open": [1.0] * len(idx)}, index=idx)

    def test_exact_alignment_passes_without_dropping_rows(self):
        idx = pd.date_range("2025-01-06T00:00:00Z", periods=3, freq="1min")
        bid, ask, bid_only, ask_only = align_bid_ask(self._frame(idx), self._frame(idx))
        self.assertTrue(bid.index.equals(ask.index))
        self.assertEqual((bid_only, ask_only), (0, 0))
        self.assertEqual(len(bid), 3)

    def test_one_sided_timestamp_mismatch_fails_closed(self):
        bid_idx = pd.date_range("2025-01-06T00:00:00Z", periods=3, freq="1min")
        ask_idx = bid_idx.delete(1)
        with self.assertRaisesRegex(ValueError, "not exactly aligned.*bid_only=1"):
            align_bid_ask(self._frame(bid_idx), self._frame(ask_idx))

    def test_naive_timestamp_index_is_rejected(self):
        idx = pd.date_range("2025-01-06T00:00:00", periods=2, freq="1min")
        with self.assertRaisesRegex(ValueError, "timezone-aware UTC"):
            align_bid_ask(self._frame(idx), self._frame(idx))


if __name__ == "__main__":
    unittest.main()

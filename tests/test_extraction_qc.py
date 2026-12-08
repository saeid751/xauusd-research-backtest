#!/usr/bin/env python3
"""Synthetic regression tests for extraction QC enforcement functions."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.download_xauusd import (
    check_negative_spread_count,
    check_bid_ask_overlap_ratio,
    has_excessive_gap,
    check_coverage_ratio,
)


class TestExtractionQC(unittest.TestCase):
    def test_negative_spread_zero(self):
        """No negative spreads allowed."""
        spreads = [0.5, 1.0, 0.3, 0.0]
        self.assertEqual(check_negative_spread_count(spreads), 0)

    def test_negative_spread_detected(self):
        """Negative spreads are counted."""
        spreads = [0.5, -0.1, 0.3, -0.2]
        self.assertEqual(check_negative_spread_count(spreads), 2)

    def test_bid_ask_overlap_full(self):
        """Full overlap gives 1.0."""
        bid = [1, 2, 3, 4, 5]
        ask = [1, 2, 3, 4, 5]
        self.assertAlmostEqual(check_bid_ask_overlap_ratio(bid, ask), 1.0)

    def test_bid_ask_overlap_partial(self):
        """Partial overlap gives correct ratio."""
        bid = [1, 2, 3, 4, 5]
        ask = [1, 2, 3, 6, 7]
        # union = {1,2,3,4,5,6,7} = 7, intersection = {1,2,3} = 3
        self.assertAlmostEqual(check_bid_ask_overlap_ratio(bid, ask), 3 / 7)

    def test_bid_ask_overlap_threshold(self):
        """99.99% threshold check."""
        # 10000 timestamps, 1 missing = 99.99%
        bid = list(range(10000))
        ask = list(range(1, 10001))  # shifted by 1
        ratio = check_bid_ask_overlap_ratio(bid, ask)
        # intersection = 9999, union = 10001
        self.assertLess(ratio, 0.9999)

    def test_excessive_gap_detected(self):
        """Gap > 10 min is excessive."""
        gaps = [5, 15, 3]
        self.assertTrue(has_excessive_gap(gaps, threshold=10))

    def test_no_excessive_gap(self):
        """All gaps <= 10 min is OK."""
        gaps = [5, 8, 3, 10]
        self.assertFalse(has_excessive_gap(gaps, threshold=10))

    def test_coverage_full(self):
        """Full coverage gives 1.0."""
        self.assertAlmostEqual(check_coverage_ratio(1000, 1000), 1.0)

    def test_coverage_below_threshold(self):
        """Below 99.5% coverage."""
        ratio = check_coverage_ratio(990, 1000)
        self.assertLess(ratio, 0.995)

    def test_coverage_above_threshold(self):
        """Above 99.5% coverage."""
        ratio = check_coverage_ratio(996, 1000)
        self.assertGreaterEqual(ratio, 0.995)


if __name__ == "__main__":
    unittest.main()

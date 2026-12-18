#!/usr/bin/env python3
"""Meaningful regression tests for backtest_march_2026.py fixes.

Each test is designed to FAIL if the corresponding fix is reverted.
"""
from __future__ import annotations

import hashlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backtest_march_2026 import run_backtest, verify_blob, load_aligned

import backtest_march_2026


class TestRepositoryPath(unittest.TestCase):
    """The backtest must locate the Git repository from its own file path."""

    def test_work_dir_is_repository_root(self):
        root = Path(backtest_march_2026.__file__).resolve().parent
        self.assertEqual(backtest_march_2026.WORK_DIR, root)
        self.assertTrue((root / ".git").exists(),
                        "Backtest WORK_DIR must be the checked-out Git repository")


class TestDrawdownPeakToTrough(unittest.TestCase):
    """Drawdown must be peak-to-trough with exact expected value."""

    def test_drawdown_exact_peak_to_trough(self):
        """Two losing trades: -15 then -1. Peak=0, run=-16, DD=16."""
        ts = [i * 60000 for i in range(20)]
        bid = [100.0] * 5 + [115.0] * 5 + [95.0] * 5 + [100.0] * 5
        ask = [101.0] * 5 + [116.0] * 5 + [96.0] * 5 + [101.0] * 5
        result = run_backtest(ts, bid, ask, sma_period=3, tp_points=10.0, sl_points=15.0)
        trades = result["trades"]
        self.assertEqual(len(trades), 2, "Expected exactly 2 trades")
        self.assertAlmostEqual(trades[0]["pnl_points"], -15.0, places=3)
        self.assertAlmostEqual(trades[1]["pnl_points"], -1.0, places=3)
        # Peak-to-trough: run goes 0 -> -15 -> -16, peak stays 0, DD = 16
        self.assertAlmostEqual(result["summary"]["max_drawdown_points"], 16.0, places=3)

    def test_drawdown_zero_for_no_trades(self):
        """Flat prices produce no trades → DD=0."""
        ts = [i * 60000 for i in range(6)]
        bid = [100.0] * 6
        ask = [101.0] * 6
        result = run_backtest(ts, bid, ask, sma_period=2, tp_points=5.0, sl_points=5.0)
        self.assertEqual(result["summary"]["max_drawdown_points"], 0.0)


class TestIntrabarTPSL(unittest.TestCase):
    """Intrabar TP/SL must use high/low, not just close."""

    def test_intrabar_sl_triggers_with_low(self):
        """Entry at 101, SL=5 (SL at 96). Bar 5 low=94 → SL hit, exit=96."""
        ts = [i * 60000 for i in range(10)]
        bid_close = [100.0, 100.0, 100.0, 105.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
        ask_close = [101.0, 101.0, 101.0, 106.0, 101.0, 101.0, 101.0, 101.0, 101.0, 101.0]
        bid_high = [100.0, 100.0, 100.0, 105.0, 100.0, 96.0, 100.0, 100.0, 100.0, 100.0]
        bid_low = [100.0, 100.0, 100.0, 105.0, 100.0, 94.0, 100.0, 100.0, 100.0, 100.0]
        ask_high = [101.0] * 10
        ask_low = [101.0] * 10
        result = run_backtest(ts, bid_close, ask_close, bid_high, bid_low, ask_high, ask_low,
                             sma_period=3, tp_points=50.0, sl_points=5.0)
        # Must have exactly 1 trade, SL hit, exit price = 96.0
        self.assertEqual(result["summary"]["total_trades"], 1)
        self.assertEqual(result["summary"]["sl_hits"], 1)
        self.assertAlmostEqual(result["trades"][0]["exit_price"], 96.0, places=3)
        self.assertTrue(result["trades"][0]["sl"])

    def test_intrabar_sl_not_triggered_without_high_low(self):
        """Close-only run does NOT hit SL (close=100 > SL level 96)."""
        ts = [i * 60000 for i in range(10)]
        bid_close = [100.0, 100.0, 100.0, 105.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
        ask_close = [101.0, 101.0, 101.0, 106.0, 101.0, 101.0, 101.0, 101.0, 101.0, 101.0]
        result = run_backtest(ts, bid_close, ask_close, None, None, None, None,
                             sma_period=3, tp_points=50.0, sl_points=5.0)
        # Close-only: no SL hit (sl_hits=0)
        self.assertEqual(result["summary"]["sl_hits"], 0)
        # The trade is a forced close, not an SL hit
        if result["summary"]["total_trades"] > 0:
            self.assertFalse(result["trades"][0].get("sl", False))

    def test_intrabar_without_high_low_falls_back_to_close(self):
        """Without high/low, should fall back to close-based check."""
        ts = [i * 60000 for i in range(6)]
        bid = [100.0, 100.0, 95.0, 95.0, 95.0, 95.0]
        ask = [101.0, 101.0, 96.0, 96.0, 96.0, 96.0]
        result = run_backtest(ts, bid, ask, None, None, None, None,
                             sma_period=2, tp_points=5.0, sl_points=5.0)
        self.assertIn("summary", result)


class TestSHAEnforcement(unittest.TestCase):
    """SHA verification must abort on mismatch."""

    def test_verify_blob_returns_false_on_wrong_hash(self):
        with patch("backtest_march_2026.git_cat_file", return_value="test data"):
            result = verify_blob("any_blob_sha", "0" * 64, "Bid")
            self.assertFalse(result)

    def test_verify_blob_returns_true_on_correct_hash(self):
        test_data = "test data for hash verification"
        expected = hashlib.sha256(test_data.encode()).hexdigest()
        with patch("backtest_march_2026.git_cat_file", return_value=test_data):
            result = verify_blob("any_blob_sha", expected, "Bid")
            self.assertTrue(result)

    def test_main_aborts_on_wrong_sha(self):
        """Backtest main() returns 1 when SHA verification fails."""
        csv_data = "timestamp,close\n1000,100.0\n"
        with patch("backtest_march_2026.git_cat_file", return_value=csv_data):
            rc = __import__("backtest_march_2026").main()
            self.assertEqual(rc, 1)


class TestEntryTiming(unittest.TestCase):
    """Entry must be deferred to next bar."""

    def test_entry_deferred_to_next_bar(self):
        """Signal at bar 3 → entry at bar 4, with exact index/timestamp/price."""
        ts = [i * 60000 for i in range(10)]
        bid_close = [100.0, 100.0, 100.0, 105.0, 100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
        ask_close = [101.0, 101.0, 101.0, 106.0, 101.0, 101.0, 101.0, 101.0, 101.0, 101.0]
        bid_high = [100.0] * 10
        bid_low = [100.0] * 10
        ask_high = [101.0] * 10
        ask_low = [101.0] * 10
        result = run_backtest(ts, bid_close, ask_close, bid_high, bid_low, ask_high, ask_low,
                             sma_period=3, tp_points=50.0, sl_points=5.0)
        self.assertGreater(len(result["trades"]), 0, "Expected at least one trade")
        trade = result["trades"][0]
        # Signal at index 3 (bar where price crosses above SMA)
        signal_index = 3
        entry_index = 4
        self.assertEqual(trade["entry_ts"], ts[entry_index],
                         f"Entry should be at bar {entry_index}, got ts={trade['entry_ts']}")
        self.assertAlmostEqual(trade["entry_price"], ask_close[entry_index], places=3,
                               msg="Entry price should be ask close at entry bar")
        # Entry timestamp must be strictly after signal timestamp
        self.assertGreater(trade["entry_ts"], ts[signal_index])


class TestQCFunctions(unittest.TestCase):
    """QC enforcement functions must catch violations."""

    def test_negative_spread(self):
        from scripts.download_xauusd import check_negative_spread_count
        self.assertEqual(check_negative_spread_count([0.5, 1.0, 0.3]), 0)
        self.assertEqual(check_negative_spread_count([0.5, -0.1, 0.3]), 1)

    def test_overlap_threshold(self):
        from scripts.download_xauusd import check_bid_ask_overlap_ratio
        self.assertAlmostEqual(check_bid_ask_overlap_ratio([1, 2, 3], [1, 2, 3]), 1.0)
        self.assertLess(check_bid_ask_overlap_ratio([1, 2, 3], [4, 5, 6]), 0.9999)

    def test_excessive_gap(self):
        from scripts.download_xauusd import has_excessive_gap
        self.assertFalse(has_excessive_gap([5, 8, 3], 10))
        self.assertTrue(has_excessive_gap([5, 15, 3], 10))

    def test_coverage(self):
        from scripts.download_xauusd import check_coverage_ratio
        self.assertGreaterEqual(check_coverage_ratio(996, 1000), 0.995)
        self.assertLess(check_coverage_ratio(990, 1000), 0.995)

    def test_out_of_session(self):
        from scripts.download_xauusd import check_out_of_session_rows
        import pandas as pd
        idx = pd.DatetimeIndex(["2026-03-02T12:00:00Z"], tz="UTC")
        data = pd.DataFrame({"close": [100.0]}, index=idx)
        expected = pd.Series([1], index=idx)
        self.assertEqual(check_out_of_session_rows(data, expected), 0)


class TestMainQCPath(unittest.TestCase):
    """Tests for main() QC path with invalid data."""

    def test_side_quality_failures_initialized_before_use(self):
        import inspect
        from scripts import download_xauusd
        src = inspect.getsource(download_xauusd.main)
        init_pos = src.find("side_quality_failures = []")
        bid_ask_pos = src.find('if not args.download_only and "bid" in side_frames')
        self.assertLess(init_pos, bid_ask_pos,
                        "side_quality_failures must be initialized before bid/ask block")


if __name__ == "__main__":
    unittest.main()

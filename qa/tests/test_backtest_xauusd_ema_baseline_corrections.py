import unittest
import sys
from pathlib import Path

import pandas as pd

# Prefer the exact engine under test, independent of any installed/root package.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from backtest_xauusd_ema_baseline import make_signals, simulate


class BaselineEngineCorrectionTests(unittest.TestCase):
    def make_quotes(self, index, opens=None, highs=None, lows=None, closes=None):
        n = len(index)
        opens = opens or [100.0] * n
        highs = highs or [100.5] * n
        lows = lows or [99.5] * n
        closes = closes or [100.0] * n
        frame = pd.DataFrame(
            {"open": opens, "high": highs, "low": lows, "close": closes},
            index=index,
        )
        return frame.copy(), frame.copy()

    def test_naive_m1_timestamps_are_rejected(self):
        index = pd.date_range("2025-01-06T00:00:00", periods=30, freq="1min")
        bid, ask = self.make_quotes(index)
        with self.assertRaisesRegex(ValueError, "timezone-aware UTC"):
            make_signals(bid, ask)

    def test_m15_atr_uses_real_m1_high_low_not_close_sequence(self):
        index = pd.date_range("2025-01-06T00:00:00Z", periods=60 * 15, freq="1min")
        bid, ask = self.make_quotes(
            index,
            opens=[100.0] * len(index),
            highs=[105.0] * len(index),
            lows=[95.0] * len(index),
            closes=[100.0] * len(index),
        )
        signals = make_signals(bid, ask)
        self.assertEqual(signals.index[0], index[0] + pd.Timedelta(minutes=15))
        self.assertAlmostEqual(float(signals["atr"].dropna().iloc[-1]), 10.0, places=8)

    def test_event_blackout_blocks_entry_at_release_timestamp(self):
        index = pd.date_range("2025-01-06T14:59:00Z", periods=2, freq="1min")
        bid, ask = self.make_quotes(index)
        signals = pd.DataFrame({"signal": [1], "atr": [1.0]}, index=[index[0]])
        events = pd.DataFrame({
            "timestamp_utc": [index[0].isoformat()],
            "time_status": ["EXPLICIT_BLS_TIME"],
        })
        trades = simulate(bid, ask, signals, events=events, event_blackout_minutes=15)
        self.assertEqual(len(trades), 0)

    def test_short_stop_gap_fills_at_worse_ask_open(self):
        index = pd.date_range("2025-01-06T14:59:00Z", periods=3, freq="1min")
        bid, ask = self.make_quotes(
            index,
            opens=[100.0, 100.0, 100.0],
            highs=[100.2, 100.2, 100.2],
            lows=[99.8, 99.8, 99.8],
            closes=[100.0, 100.0, 100.0],
        )
        ask.loc[index[1], ["open", "high", "low", "close"]] = [103.0, 103.2, 102.8, 103.0]
        signals = pd.DataFrame({"signal": [-1], "atr": [1.0]}, index=[index[0]])
        trades = simulate(bid, ask, signals, stop_atr=1.5, target_r=2.0, slippage=0.1)
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades.iloc[0]["exit_reason"], "stop_gap")
        self.assertAlmostEqual(float(trades.iloc[0]["exit_price"]), 103.1, places=8)
        self.assertLess(float(trades.iloc[0]["r_multiple"]), -2.0)

    def test_m15_bucket_with_missing_minute_is_excluded(self):
        index = pd.date_range("2025-01-06T00:00:00Z", periods=60 * 15, freq="1min")
        index = index.delete(10)
        bid, ask = self.make_quotes(
            index,
            opens=[100.0] * len(index),
            highs=[105.0] * len(index),
            lows=[95.0] * len(index),
            closes=[100.0] * len(index),
        )
        signals = make_signals(bid, ask)
        missing_bucket_close = pd.Timestamp("2025-01-06T00:15:00Z")
        self.assertNotIn(missing_bucket_close, signals.index)

    def test_long_stop_gap_fills_at_worse_bid_open(self):
        index = pd.date_range("2025-01-06T14:59:00Z", periods=3, freq="1min")
        bid, ask = self.make_quotes(
            index,
            opens=[100.0, 97.0, 97.0],
            highs=[100.2, 98.0, 97.5],
            lows=[99.8, 96.0, 96.5],
            closes=[100.0, 97.0, 97.0],
        )
        signals = pd.DataFrame({"signal": [1], "atr": [1.0]}, index=[index[0]])
        trades = simulate(bid, ask, signals, stop_atr=1.5, target_r=2.0, slippage=0.1)
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades.iloc[0]["exit_reason"], "stop_gap")
        self.assertAlmostEqual(float(trades.iloc[0]["exit_price"]), 96.9, places=8)
        self.assertLess(float(trades.iloc[0]["r_multiple"]), -2.0)

    def test_same_bar_stop_and_target_is_stop_first(self):
        index = pd.date_range("2025-01-06T14:59:00Z", periods=1, freq="1min")
        bid, ask = self.make_quotes(
            index, opens=[100.0], highs=[104.0], lows=[97.0], closes=[100.0]
        )
        signals = pd.DataFrame({"signal": [1], "atr": [1.0]}, index=[index[0]])
        trades = simulate(bid, ask, signals, stop_atr=1.5, target_r=2.0)
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades.iloc[0]["exit_reason"], "stop")
        self.assertAlmostEqual(float(trades.iloc[0]["r_multiple"]), -1.0, places=8)

    def test_zero_spread_mode_executes_both_sides_at_midpoint(self):
        index = pd.date_range("2025-01-06T14:59:00Z", periods=2, freq="1min")
        bid = pd.DataFrame({
            "open": [99.9, 100.9], "high": [100.2, 101.2],
            "low": [99.8, 100.8], "close": [100.0, 101.0],
        }, index=index)
        ask = pd.DataFrame({
            "open": [100.1, 101.1], "high": [100.4, 101.4],
            "low": [100.0, 101.0], "close": [100.2, 101.2],
        }, index=index)
        signals = pd.DataFrame({"signal": [1], "atr": [1.0]}, index=[index[0]])
        source_spread = simulate(
            bid, ask, signals, stop_atr=10.0, target_r=10.0,
            session_close_mask=[False, True], zero_spread=False,
        )
        zero_spread = simulate(
            bid, ask, signals, stop_atr=10.0, target_r=10.0,
            session_close_mask=[False, True], zero_spread=True,
        )
        self.assertEqual(len(source_spread), 1)
        self.assertEqual(len(zero_spread), 1)
        self.assertAlmostEqual(float(source_spread.iloc[0]["entry_price"]), 100.1)
        self.assertAlmostEqual(float(zero_spread.iloc[0]["entry_price"]), 100.0)
        self.assertAlmostEqual(float(source_spread.iloc[0]["exit_price"]), 101.0)
        self.assertAlmostEqual(float(zero_spread.iloc[0]["exit_price"]), 101.1)
        self.assertEqual(source_spread.iloc[0]["spread_mode"], "source_bid_ask")
        self.assertEqual(zero_spread.iloc[0]["spread_mode"], "zero_spread_midpoint")

    def test_daily_loss_limit_blocks_new_entries_after_limit_reached(self):
        index = pd.date_range("2025-01-06T14:55:00Z", periods=5, freq="1min")
        bid, ask = self.make_quotes(
            index,
            opens=[100.0, 98.0, 100.0, 100.0, 100.0],
            highs=[100.2, 98.2, 100.2, 100.2, 100.2],
            lows=[99.8, 97.8, 99.8, 99.8, 99.8],
            closes=[100.0, 98.0, 100.0, 100.0, 100.0],
        )
        signals = pd.DataFrame(
            {"signal": [1, 1], "atr": [1.0, 1.0]},
            index=[index[0], index[3]],
        )
        trades = simulate(
            bid, ask, signals, stop_atr=1.5, target_r=2.0,
            max_trades_per_day=3, daily_loss_limit_r=1.0,
        )
        self.assertEqual(len(trades), 1)
        self.assertLessEqual(float(trades.iloc[0]["r_multiple"]), -1.0)

    def test_daily_loss_limit_closes_open_trade_at_remaining_daily_risk(self):
        index = pd.date_range("2025-01-06T14:55:00Z", periods=5, freq="1min")
        bid, ask = self.make_quotes(
            index,
            opens=[100.0, 98.2, 100.0, 100.0, 100.0],
            highs=[100.2, 98.4, 100.2, 100.2, 100.2],
            lows=[99.8, 98.0, 99.8, 99.8, 98.5],
            closes=[100.0, 98.2, 100.0, 100.0, 99.0],
        )
        signals = pd.DataFrame(
            {"signal": [1, 1], "atr": [1.0, 1.0]},
            index=[index[0], index[3]],
        )
        trades = simulate(
            bid, ask, signals, stop_atr=1.5, target_r=10.0,
            max_trades_per_day=2, daily_loss_limit_r=2.0,
        )
        self.assertEqual(len(trades), 2)
        self.assertAlmostEqual(float(trades.iloc[0]["r_multiple"]), -1.2, places=8)
        self.assertEqual(trades.iloc[1]["exit_reason"], "daily_loss_stop")
        self.assertAlmostEqual(float(trades.iloc[1]["exit_price"]), 98.8, places=8)
        self.assertAlmostEqual(float(trades["r_multiple"].sum()), -2.0, places=8)

    def test_scheduled_early_session_close_flattens_at_last_open_bar_close(self):
        index = pd.DatetimeIndex([
            "2015-11-27T14:30:00Z",
            "2015-11-27T14:31:00Z",
            "2015-11-29T23:00:00Z",
        ])
        bid, ask = self.make_quotes(index)
        bid.loc[index[1], "close"] = 101.0
        ask.loc[index[1], "close"] = 101.2
        signals = pd.DataFrame({"signal": [1], "atr": [1.0]}, index=[index[0]])
        trades = simulate(
            bid, ask, signals, stop_atr=1.5, target_r=2.0,
            session_close_mask=[False, True, False],
        )
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades.iloc[0]["exit_time"], index[1].isoformat())
        self.assertEqual(trades.iloc[0]["exit_reason"], "session_close")
        self.assertAlmostEqual(trades.iloc[0]["exit_price"], 101.0)

    def test_session_close_mask_must_align_with_m1_index(self):
        index = pd.date_range("2025-01-06T14:00:00Z", periods=2, freq="1min")
        bid, ask = self.make_quotes(index)
        signals = pd.DataFrame(columns=["signal", "atr"], index=pd.DatetimeIndex([], tz="UTC"))
        with self.assertRaisesRegex(ValueError, "length must match"):
            simulate(bid, ask, signals, session_close_mask=[True])

    def test_end_of_day_flatten_uses_first_open_at_or_after_1600_et(self):
        index = pd.DatetimeIndex([
            "2025-01-06T14:59:00Z",  # 10:00 ET entry
            "2025-01-06T20:59:00Z",
            "2025-01-06T21:00:00Z",  # 16:00 ET flatten
        ])
        bid, ask = self.make_quotes(
            index,
            opens=[100.0, 101.0, 101.25],
            highs=[100.2, 101.2, 101.4],
            lows=[99.8, 100.8, 101.1],
            closes=[100.0, 101.0, 101.3],
        )
        signals = pd.DataFrame({"signal": [1], "atr": [2.0]}, index=[index[0]])
        trades = simulate(
            bid, ask, signals, stop_atr=1.5, target_r=10.0,
            flat_time_et="16:00",
        )
        self.assertEqual(len(trades), 1)
        self.assertEqual(trades.iloc[0]["exit_reason"], "end_of_day")
        self.assertEqual(trades.iloc[0]["exit_time"], index[-1].isoformat())
        self.assertAlmostEqual(float(trades.iloc[0]["exit_price"]), 101.25, places=8)


if __name__ == "__main__":
    unittest.main()

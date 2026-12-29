import importlib.util
import pathlib
import sys
import unittest

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "portfolio_simulator", ROOT / "scripts/path_b/portfolio_simulator.py"
)
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def make_bars(start="2024-01-02 14:00:00+00:00", n=20, low=99.8, high=100.2, opens=None):
    ts = pd.date_range(start, periods=n, freq="min", tz="UTC")
    op = [100.0] * n if opens is None else list(opens)
    return pd.DataFrame({"timestamp": ts, "open": op, "high": [high]*n,
                         "low": [low]*n, "close": [100.0]*n})


def event(at="2024-01-02 13:59:00+00:00", candidate="A"):
    return {"candidate_id": candidate, "breakout_time": pd.Timestamp(at),
            "timeframe": "M1", "direction": "LONG",
            "pivot_prices": "99.0;99.0", "atr": 1.0}


class PortfolioSimulatorTests(unittest.TestCase):
    def test_account_wide_lock_blocks_overlapping_candidate(self):
        bars = make_bars(n=10)
        events = pd.DataFrame([event(candidate="A"),
                               event("2024-01-02 14:00:00+00:00", "B")])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=5, max_hold_m1_bars=3)
        trades, skips = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(len(trades), 1)
        self.assertEqual(skips[0]["reason"], "ACCOUNT_POSITION_OCCUPIED")

    def test_max_two_trades_per_ny_day_is_global(self):
        bars = make_bars(n=12, low=99.8, high=100.2)
        events = pd.DataFrame([event(candidate="A"),
            event("2024-01-02 14:01:00+00:00", "B"),
            event("2024-01-02 14:02:00+00:00", "C")])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=5, max_hold_m1_bars=1)
        trades, skips = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(len(trades), 2)
        self.assertIn("NY_DAILY_TRADE_CAP", [x["reason"] for x in skips])

    def test_daily_minus_two_r_stop_blocks_next_signal(self):
        bars = make_bars(n=12, low=98.5, high=100.2)
        events = pd.DataFrame([event(candidate="A"),
            event("2024-01-02 14:01:00+00:00", "B"),
            event("2024-01-02 14:02:00+00:00", "C")])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=5, max_hold_m1_bars=1)
        trades, skips = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(len(trades), 2)
        self.assertAlmostEqual(sum(t["R"] for t in trades), -2.0)
        self.assertIn("NY_DAILY_LOSS_LIMIT", [x["reason"] for x in skips])

    def test_1600_new_york_exit(self):
        bars = make_bars(start="2024-01-02 20:59:00+00:00", n=4)
        events = pd.DataFrame([event("2024-01-02 20:58:00+00:00")])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=5, max_hold_m1_bars=4)
        trades, _ = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(trades[0]["exit_reason"], "NY_1600_TIME_EXIT")
        self.assertEqual(trades[0]["exit_time"], "2024-01-02 21:00:00+00:00")

    def test_stop_gap_fills_at_open_not_stop_price(self):
        bars = make_bars(n=4, low=99.8, high=100.2, opens=[100, 98, 100, 100])\n        bars.loc[1, "low"] = 98.0
        events = pd.DataFrame([event()])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=5, max_hold_m1_bars=4)
        trades, _ = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(trades[0]["exit_reason"], "STOP_GAP")
        self.assertEqual(trades[0]["exit"], 98.0)
        self.assertAlmostEqual(trades[0]["R"], -2.0)

    def test_same_bar_stop_and_target_resolves_stop_first(self):
        bars = make_bars(n=4, low=98.0, high=102.0)
        events = pd.DataFrame([event()])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=1, max_hold_m1_bars=4)
        trades, _ = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(trades[0]["exit_reason"], "STOP")
        self.assertAlmostEqual(trades[0]["R"], -1.0)

    def test_data_gap_exits_at_last_observed_close(self):
        bars = make_bars(n=5)
        bars.loc[2, "timestamp"] = bars.loc[1, "timestamp"] + pd.Timedelta(minutes=10)
        bars.loc[1, "low"] = 99.5\n        bars.loc[1, "close"] = 99.5
        events = pd.DataFrame([event()])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=5, max_hold_m1_bars=5)
        trades, _ = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(trades[0]["exit_reason"], "DATA_GAP_EXIT")
        self.assertEqual(trades[0]["exit"], 99.5)

    def test_rejects_duplicate_timestamps(self):
        bars = make_bars(n=4)
        bars.loc[1, "timestamp"] = bars.loc[0, "timestamp"]
        with self.assertRaises(ValueError):
            mod.simulate_portfolio(pd.DataFrame([event()]), bars)


if __name__ == "__main__":
    unittest.main(verbosity=2)

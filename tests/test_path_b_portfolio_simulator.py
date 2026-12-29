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

    def test_structural_stop_below_half_atr_is_skipped(self):
        bars = make_bars(n=4)
        ev = event()
        ev["pivot_prices"] = "99.8;99.8"
        cfg = mod.PortfolioConfig(buffer_atr=0, min_stop_atr=0.5, max_stop_atr=2.0)
        trades, skips = mod.simulate_portfolio(pd.DataFrame([ev]), bars, cfg)
        self.assertEqual(trades, [])
        self.assertEqual(skips[0]["reason"], "STOP_DISTANCE_BELOW_MIN_ATR")

    def test_structural_stop_above_two_atr_is_skipped(self):
        bars = make_bars(n=4)
        ev = event()
        ev["pivot_prices"] = "97.0;97.0"
        cfg = mod.PortfolioConfig(buffer_atr=0, min_stop_atr=0.5, max_stop_atr=2.0)
        trades, skips = mod.simulate_portfolio(pd.DataFrame([ev]), bars, cfg)
        self.assertEqual(trades, [])
        self.assertEqual(skips[0]["reason"], "STOP_DISTANCE_ABOVE_MAX_ATR")

    def test_1600_new_york_exit(self):
        bars = make_bars(start="2024-01-02 20:59:00+00:00", n=4)
        events = pd.DataFrame([event("2024-01-02 20:58:00+00:00")])
        cfg = mod.PortfolioConfig(buffer_atr=0, tp_r=5, max_hold_m1_bars=4)
        trades, _ = mod.simulate_portfolio(events, bars, cfg)
        self.assertEqual(trades[0]["exit_reason"], "NY_1600_TIME_EXIT")
        self.assertEqual(trades[0]["exit_time"], "2024-01-02 21:00:00+00:00")

    def test_stop_gap_fills_at_open_not_stop_price(self):
        bars = make_bars(n=4, low=99.8, high=100.2, opens=[100, 98, 100, 100])
        bars.loc[1, "low"] = 98.0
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
        bars = make_bars(n=2)
        bars.loc[1, "timestamp"] = bars.loc[0, "timestamp"] + pd.Timedelta(minutes=10)
        bars.loc[0, "low"] = 99.5
        bars.loc[0, "close"] = 99.5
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


CONFLUENCE_SPEC = importlib.util.spec_from_file_location(
    "causal_confluence", ROOT / "scripts/path_b/causal_confluence.py"
)
confluence = importlib.util.module_from_spec(CONFLUENCE_SPEC)
sys.modules[CONFLUENCE_SPEC.name] = confluence
CONFLUENCE_SPEC.loader.exec_module(confluence)


def confluence_event(event_id, timeframe, at, direction="LONG", split="DEV"):
    return {"event_id": event_id, "timeframe": timeframe,
            "breakout_time": pd.Timestamp(at), "direction": direction,
            "split": split}


class CausalConfluenceTests(unittest.TestCase):
    def test_valid_m30_m5_m1_chain_uses_only_previously_known_context(self):
        events = pd.DataFrame([
            confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00"),
            confluence_event("M5", "M5", "2024-01-02 08:30:00+00:00"),
            confluence_event("M1", "M1", "2024-01-02 08:35:00+00:00"),
        ])
        out = confluence.build_causal_m30_m5_m1(events)
        self.assertEqual(len(out), 1)
        self.assertEqual(out.iloc[0].m30_event_id, "M30")
        self.assertEqual(out.iloc[0].m5_event_id, "M5")
        self.assertEqual(out.iloc[0].m1_event_id, "M1")
        self.assertLessEqual(out.iloc[0].m30_known_at, out.iloc[0].m5_breakout_time)
        self.assertLessEqual(out.iloc[0].m5_known_at, out.iloc[0].m1_breakout_time)
        self.assertEqual(out.iloc[0].entry_time, pd.Timestamp("2024-01-02 08:36:00+00:00"))

    def test_latest_previously_known_m30_context_is_selected(self):
        events = pd.DataFrame([
            confluence_event("M30_OLD", "M30", "2024-01-02 08:00:00+00:00"),
            confluence_event("M30_NEW", "M30", "2024-01-02 08:30:00+00:00"),
            confluence_event("M5", "M5", "2024-01-02 09:00:00+00:00"),
            confluence_event("M1", "M1", "2024-01-02 09:05:00+00:00"),
        ])
        out = confluence.build_causal_m30_m5_m1(events)
        self.assertEqual(len(out), 1)
        self.assertEqual(out.iloc[0].m30_event_id, "M30_NEW")

    def test_rejects_m30_context_that_closes_after_m5_starts(self):
        events = pd.DataFrame([
            confluence_event("M30_LATE", "M30", "2024-01-02 09:01:00+00:00"),
            confluence_event("M5", "M5", "2024-01-02 09:30:00+00:00"),
            confluence_event("M1", "M1", "2024-01-02 09:35:00+00:00"),
        ])
        self.assertTrue(confluence.build_causal_m30_m5_m1(events).empty)

    def test_rejects_m5_confirmation_that_closes_after_m1_starts(self):
        events = pd.DataFrame([
            confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00"),
            confluence_event("M5_LATE", "M5", "2024-01-02 09:31:00+00:00"),
            confluence_event("M1", "M1", "2024-01-02 09:35:00+00:00"),
        ])
        self.assertTrue(confluence.build_causal_m30_m5_m1(events).empty)

    def test_direction_and_split_must_match(self):
        events = pd.DataFrame([
            confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00", split="DEV"),
            confluence_event("M5", "M5", "2024-01-02 08:30:00+00:00", split="DEV"),
            confluence_event("M1_WRONG", "M1", "2024-01-02 08:35:00+00:00", direction="SHORT", split="DEV"),
        ])
        self.assertTrue(confluence.build_causal_m30_m5_m1(events).empty)



    def test_no_new_entry_at_or_after_1600_ny(self):
        bars = make_bars(start="2024-01-02 21:00:00+00:00", n=4)
        events = pd.DataFrame([event("2024-01-02 20:59:00+00:00")])
        trades, skips = mod.simulate_portfolio(
            events, bars, mod.PortfolioConfig(buffer_atr=0, tp_r=2)
        )
        self.assertEqual(trades, [])
        self.assertIn("ENTRY_AT_OR_AFTER_NY_CUTOFF", [x["reason"] for x in skips])

    def test_split_must_match_for_confluence(self):
        events = pd.DataFrame([
            confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00", split="DEV"),
            confluence_event("M5", "M5", "2024-01-02 08:30:00+00:00", split="DEV"),
            confluence_event("M1", "M1", "2024-01-02 08:35:00+00:00", split="VAL"),
        ])
        self.assertTrue(confluence.build_causal_m30_m5_m1(events).empty)

    def test_repeated_candidate_signatures_receive_unique_occurrence_ids(self):
        events = pd.DataFrame([
            {"candidate_id": "same", "timeframe": "M30", "breakout_time": pd.Timestamp("2024-01-02 08:00:00+00:00"), "direction": "LONG", "split": "DEV"},
            {"candidate_id": "same", "timeframe": "M30", "breakout_time": pd.Timestamp("2024-01-02 08:30:00+00:00"), "direction": "LONG", "split": "DEV"},
            {"candidate_id": "same", "timeframe": "M5", "breakout_time": pd.Timestamp("2024-01-02 09:00:00+00:00"), "direction": "LONG", "split": "DEV"},
            {"candidate_id": "same", "timeframe": "M1", "breakout_time": pd.Timestamp("2024-01-02 09:05:00+00:00"), "direction": "LONG", "split": "DEV"},
        ])
        out = confluence.build_causal_m30_m5_m1(events)
        self.assertEqual(len(out), 1)
        self.assertEqual(out.iloc[0].m30_event_id, "same::1")


    def test_stale_m30_context_expires_after_one_m30_bar(self):
        events = pd.DataFrame([
            confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00"),
            confluence_event("M5", "M5", "2024-01-02 09:01:00+00:00"),
            confluence_event("M1", "M1", "2024-01-02 09:06:00+00:00"),
        ])
        self.assertTrue(confluence.build_causal_m30_m5_m1(events).empty)

    def test_stale_m5_confirmation_expires_after_one_m5_bar(self):
        events = pd.DataFrame([
            confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00"),
            confluence_event("M5", "M5", "2024-01-02 08:30:00+00:00"),
            confluence_event("M1", "M1", "2024-01-02 08:41:00+00:00"),
        ])
        self.assertTrue(confluence.build_causal_m30_m5_m1(events).empty)

    def test_non_breakout_events_are_excluded(self):
        events = pd.DataFrame([
            {**confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00"), "breakout_found": False},
            {**confluence_event("M5", "M5", "2024-01-02 08:30:00+00:00"), "breakout_found": True},
            {**confluence_event("M1", "M1", "2024-01-02 08:35:00+00:00"), "breakout_found": True},
        ])
        self.assertTrue(confluence.build_causal_m30_m5_m1(events).empty)

    def test_output_preserves_pattern_families_and_m1_risk_inputs(self):
        events = pd.DataFrame([
            {**confluence_event("M30", "M30", "2024-01-02 08:00:00+00:00"), "pattern": "DOUBLE_TOP"},
            {**confluence_event("M5", "M5", "2024-01-02 08:30:00+00:00"), "pattern": "HEAD_AND_SHOULDERS"},
            {**confluence_event("M1", "M1", "2024-01-02 08:35:00+00:00"), "pattern": "DOUBLE_TOP",
             "pivot_prices": "100;101;100.5", "atr": 0.8, "quality_heuristic": 0.7},
        ])
        out = confluence.build_causal_m30_m5_m1(events)
        self.assertEqual(len(out), 1)
        self.assertEqual(out.iloc[0].m30_pattern, "DOUBLE_TOP")
        self.assertEqual(out.iloc[0].m5_pattern, "HEAD_AND_SHOULDERS")
        self.assertEqual(out.iloc[0].m1_pattern, "DOUBLE_TOP")
        self.assertEqual(out.iloc[0].timeframe, "M1")
        self.assertEqual(out.iloc[0].pivot_prices, "100;101;100.5")
        self.assertAlmostEqual(float(out.iloc[0].atr), 0.8)
        self.assertEqual(out.iloc[0].breakout_time, out.iloc[0].m1_breakout_time)
        self.assertTrue(out.iloc[0].candidate_id)

if __name__ == "__main__":
    unittest.main(verbosity=2)

import importlib.util
import pathlib
import unittest

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
SPEC = importlib.util.spec_from_file_location(
    "frozen_atr_replay",
    ROOT / "scripts/path_b/replay_frozen_confluence_event_time_atr.py",
)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


def make_m1(n=40):
    x = np.arange(n, dtype=float)
    close = 2000.0 + x * 0.03
    return pd.DataFrame({
        "timestamp": pd.date_range("2024-01-02", periods=n, freq="min", tz="UTC"),
        "open": close,
        "high": close + 0.1 + (x % 4) * 0.02,
        "low": close - 0.1 - (x % 3) * 0.03,
        "close": close,
    })


def make_chains(m1, at=25):
    t = m1.timestamp.iloc[at]
    return pd.DataFrame([{
        "candidate_id": "M30>M5>M1",
        "split": "DEV",
        "direction": "LONG",
        "m30_known_at": t - pd.Timedelta(minutes=35),
        "m5_breakout_time": t - pd.Timedelta(minutes=5),
        "m5_known_at": t,
        "m1_breakout_time": t,
        "m1_known_at": t + pd.Timedelta(minutes=1),
        "entry_time": t + pd.Timedelta(minutes=1),
        "breakout_time": t,
        "timeframe": "M1",
        "pivot_prices": "1999.0;1999.2",
        "atr": 0.15,
    }])


class FrozenEventTimeAtrTests(unittest.TestCase):
    def test_atr_is_repriced_at_exact_breakout_bar(self):
        m1 = make_m1()
        chains = make_chains(m1)
        out = mod.recalculate_event_time_atr(chains, m1)
        expected = mod.atr(m1)[25]
        self.assertAlmostEqual(out.iloc[0].atr, expected)
        self.assertAlmostEqual(out.iloc[0].atr_confirmation_snapshot, 0.15)
        self.assertEqual(out.iloc[0].atr_index, 25)
        self.assertEqual(out.iloc[0].atr_time, str(m1.timestamp.iloc[25]))

    def test_event_time_atr_is_independent_of_future_bars(self):
        m1 = make_m1()
        chains = make_chains(m1)
        before = mod.recalculate_event_time_atr(chains, m1).iloc[0].atr
        altered = m1.copy()
        altered.loc[26:, ["open", "high", "low", "close"]] += 500.0
        after = mod.recalculate_event_time_atr(chains, altered).iloc[0].atr
        self.assertAlmostEqual(before, after)

    def test_missing_breakout_bar_fails_closed(self):
        m1 = make_m1()
        chains = make_chains(m1)
        chains.loc[0, "m1_breakout_time"] += pd.Timedelta(seconds=30)
        with self.assertRaises(ValueError):
            mod.recalculate_event_time_atr(chains, m1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

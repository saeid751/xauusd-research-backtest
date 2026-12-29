import importlib.util
import pathlib
import unittest
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "litefinance_detector", ROOT / "scripts/path_b/discover_litefinance_classic_swing_patterns.py"
)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)

def frame(n=700):
    t = np.arange(n, dtype=float)
    close = 2000.0 + 2.8*np.sin(t/13.0) + 0.7*np.sin(t/3.7)
    return pd.DataFrame({
        "timestamp": pd.date_range("2020-01-01", periods=n, freq="min", tz="UTC"),
        "open": close,
        "high": close + 0.12 + 0.03*np.sin(t),
        "low": close - 0.12 - 0.03*np.cos(t),
        "close": close,
    })

class CausalDetectorTests(unittest.TestCase):
    def test_atr_warmup_stays_missing(self):
        a = mod.atr(frame())
        self.assertTrue(np.isnan(a[:14]).all())
        self.assertTrue(np.isfinite(a[14:]).all())

    def test_pivot_confirmation_delay(self):
        d = frame()
        piv = mod.swings(d, 3, 0.1)
        self.assertGreater(len(piv), 5)
        self.assertTrue(all(confirm == index + 3 for index, _, _, confirm in piv))

    def test_past_pivots_do_not_repaint_when_future_changes(self):
        d = frame()
        full = mod.swings(d, 3, 0.1)
        cut = 420
        prefix = mod.swings(d.iloc[:cut].copy(), 3, 0.1)
        expected = [p for p in full if p[3] < cut]
        self.assertEqual(prefix, expected)

        altered = d.copy()
        altered.loc[cut:, ["open", "high", "low", "close"]] += 500.0
        changed = mod.swings(altered, 3, 0.1)
        unchanged_past = [p for p in changed if p[3] < cut]
        self.assertEqual(unchanged_past, expected)

    def test_same_direction_pivots_are_not_replaced(self):
        d = frame()
        piv = mod.swings(d, 3, 0.1)
        self.assertTrue(all(piv[i][1] != piv[i-1][1] for i in range(1, len(piv))))

    def test_breakout_must_follow_confirmation_bar(self):
        d = frame(120)
        # A neckline break on the final pivot's confirmation bar is not tradable.
        d.loc[33, ["open", "high", "low", "close"]] = [1989.5, 1990.2, 1988.8, 1989.0]
        piv = [(10, "H", 2005.0, 13), (20, "L", 1990.0, 23), (30, "H", 2005.1, 33)]
        found = mod.detect(d, piv, "M1", "DEV", 3, 0.75)
        double_tops = [x for x in found if x["pattern"] == "DOUBLE_TOP"]
        self.assertEqual(len(double_tops), 1)
        self.assertFalse(double_tops[0]["breakout_found"])
        self.assertEqual(double_tops[0]["confirmation_index"], 33)

    def test_intraday_resampling_rejects_noncontiguous_minutes(self):
        d = frame(10).drop(index=2).reset_index(drop=True)
        tfs = mod.timeframes(d)
        self.assertEqual(len(tfs["M5"]), 1)
        self.assertEqual(tfs["M5"].iloc[0]["timestamp"], pd.Timestamp("2020-01-01 00:05:00", tz="UTC"))

if __name__ == "__main__":
    unittest.main(verbosity=2)

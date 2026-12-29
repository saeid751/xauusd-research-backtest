import importlib.util
import pathlib
import sys
import unittest

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "stop_anchor_sensitivity",
    ROOT / "scripts/path_b/run_stop_anchor_sensitivity.py",
)
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


class StopAnchorSensitivityTests(unittest.TestCase):
    def test_long_uses_last_local_pivot_low(self):
        self.assertEqual(
            mod.latest_protective_swing([10, 7, 9, 6, 8], "LONG"), 6.0
        )

    def test_short_uses_last_local_pivot_high(self):
        self.assertEqual(
            mod.latest_protective_swing([5, 9, 7, 10, 8], "SHORT"), 10.0
        )

    def test_confirmed_endpoint_can_be_latest_protective_swing(self):
        self.assertEqual(
            mod.latest_protective_swing([100, 110, 102, 112, 104], "LONG"), 104.0
        )
        self.assertEqual(
            mod.latest_protective_swing([110, 100, 108, 98, 106], "SHORT"), 106.0
        )

    def test_flat_invalid_pivot_sequence_returns_none(self):
        self.assertIsNone(mod.latest_protective_swing([100, 100, 100], "LONG"))
        self.assertIsNone(mod.latest_protective_swing([100, 100, 100], "SHORT"))

    def test_latest_swing_policy_replaces_only_stop_anchor(self):
        events = pd.DataFrame([{
            "candidate_id": "x",
            "direction": "LONG",
            "pivot_prices": "10;7;9;6;8",
            "atr": 1.0,
        }])
        out, skips = mod.apply_stop_policy(events, "latest_protective_swing")
        self.assertEqual(len(skips), 0)
        self.assertEqual(out.iloc[0].pivot_prices, "6.0000000000")
        self.assertEqual(out.iloc[0].stop_anchor_policy, "latest_protective_swing")

    def test_missing_swing_is_skipped_not_fallback_to_pattern_extreme(self):
        events = pd.DataFrame([{
            "candidate_id": "x",
            "direction": "LONG",
            "pivot_prices": "",
            "atr": 1.0,
        }])
        out, skips = mod.apply_stop_policy(events, "latest_protective_swing")
        self.assertTrue(out.empty)
        self.assertEqual(skips[0]["reason"], "NO_CONFIRMED_PROTECTIVE_SWING")


if __name__ == "__main__":
    unittest.main(verbosity=2)

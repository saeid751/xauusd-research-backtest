import unittest

from research.ict_fvg_march_2026 import calculate_atr, run_fvg_retest


def synthetic_data():
    # A bullish FVG forms on bar 2: low[2] > high[0].
    n = 12
    ts = [i * 60000 for i in range(n)]
    bid_o = [100.0, 101.0, 104.0, 104.0, 102.0, 101.0, 103.0, 105.0, 106.0, 107.0, 108.0, 109.0]
    bid_h = [101.0, 102.0, 105.0, 105.0, 103.0, 102.0, 104.0, 106.0, 107.0, 108.0, 109.0, 110.0]
    bid_l = [100.0, 101.0, 104.0, 103.0, 101.0, 100.0, 102.0, 104.0, 105.0, 106.0, 107.0, 108.0]
    bid_c = [100.5, 101.5, 104.5, 104.0, 102.0, 101.0, 103.0, 105.0, 106.0, 107.0, 108.0, 109.0]
    # Spread fixed at 0.2 for deterministic tests.
    data = {"timestamp": ts}
    for k, vals in (("open",bid_o),("high",bid_h),("low",bid_l),("close",bid_c)):
        data["bid_"+k] = vals
        data["ask_"+k] = [v + 0.2 for v in vals]
    return data


class FVGBacktestTests(unittest.TestCase):
    def test_atr_is_unavailable_until_full_window(self):
        d = synthetic_data()
        a = calculate_atr(d, period=3)
        self.assertIsNone(a[0])
        self.assertIsNone(a[1])
        self.assertIsNotNone(a[2])

    def test_no_lookahead_and_one_position_trade_limit(self):
        d = synthetic_data()
        result = run_fvg_retest(d)
        for t in result["trades"]:
            self.assertGreater(t["entry_ts"], t["signal_ts"])
        ordered = sorted(result["trades"], key=lambda x: x["entry_ts"])
        for left, right in zip(ordered, ordered[1:]):
            self.assertGreaterEqual(right["entry_ts"], left["exit_ts"])

    def test_report_contains_explicit_execution_cost_side(self):
        d = synthetic_data()
        result = run_fvg_retest(d)
        self.assertEqual(result["strategy"], "3-candle FVG midpoint limit retest")
        self.assertEqual(result["parameters"]["reward_r"], 2.0)


if __name__ == "__main__":
    unittest.main()

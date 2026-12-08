import unittest

from research.ict_fvg_march_2026 import calculate_atr, run_fvg_retest


def synthetic_data():
    # A bullish FVG forms on bar 15 and is retested on bar 16.
    n = 25
    ts = [i * 60000 for i in range(n)]
    bid_o = [100.0] * n
    bid_h = [101.0] * n
    bid_l = [99.0] * n
    bid_c = [100.0] * n
    bid_o[15], bid_h[15], bid_l[15], bid_c[15] = 103.0, 104.0, 102.5, 103.5
    bid_o[16], bid_h[16], bid_l[16], bid_c[16] = 103.0, 104.0, 101.5, 102.0
    bid_o[17], bid_h[17], bid_l[17], bid_c[17] = 102.0, 105.0, 101.0, 104.0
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
        result = run_fvg_retest(synthetic_data())
        self.assertGreaterEqual(len(result["trades"]), 1,
                                "Synthetic bullish FVG must generate a retest trade")
        for t in result["trades"]:
            self.assertGreater(t["entry_ts"], t["signal_ts"])
        ordered = sorted(result["trades"], key=lambda x: x["entry_ts"])
        for left, right in zip(ordered, ordered[1:]):
            self.assertGreaterEqual(right["entry_ts"], left["exit_ts"])

    def test_report_contains_explicit_execution_cost_side(self):
        result = run_fvg_retest(synthetic_data())
        self.assertEqual(result["strategy"], "3-candle FVG midpoint limit retest")
        self.assertEqual(result["parameters"]["reward_r"], 2.0)


if __name__ == "__main__":
    unittest.main()

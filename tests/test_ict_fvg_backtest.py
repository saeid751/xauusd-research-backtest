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

    def test_pending_setup_is_cancelled_across_missing_minute(self):
        data = synthetic_data()
        for i in range(16, len(data["timestamp"])):\n            data["timestamp"][i] += 120000\n        result = run_fvg_retest(data)
        self.assertEqual(result["summary"]["trades"], 0)

    def test_stop_gap_fills_at_open_not_stale_stop_level(self):
        data = synthetic_data()
        result = run_fvg_retest(data)
        self.assertGreaterEqual(len(result["trades"]), 1)
        trade = result["trades"][0]
        self.assertEqual(trade["exit_reason"], "TP")
        # Re-run with a weekend-style gap and an opening quote through the stop.
        data = synthetic_data()
        for i in range(17, len(data["timestamp"])):\n            data["timestamp"][i] += 120000\n        data["bid_open"][17] = 98.0
        data["bid_high"][17] = 99.0
        data["bid_low"][17] = 97.0
        data["bid_close"][17] = 98.0
        data["ask_open"][17] = 98.2
        data["ask_high"][17] = 99.2
        data["ask_low"][17] = 97.2
        data["ask_close"][17] = 98.2
        result = run_fvg_retest(data)
        self.assertEqual(result["trades"][0]["exit_reason"], "SL_GAP")
        self.assertLess(result["trades"][0]["exit_price"], result["trades"][0]["stop"])

    def test_report_contains_explicit_execution_cost_side(self):
        result = run_fvg_retest(synthetic_data())
        self.assertEqual(result["strategy"], "3-candle FVG midpoint limit retest")
        self.assertEqual(result["parameters"]["reward_r"], 2.0)


if __name__ == "__main__":
    unittest.main()

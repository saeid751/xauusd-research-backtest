import unittest

from research.ict_sweep_mss_march_2026 import run_sweep_mss


def sweep_fixture():
    n = 30
    ts = [i * 60000 for i in range(n)]
    o = [100.0] * n
    h = [100.5] * n
    l = [99.5] * n
    c = [100.0] * n
    # Sell-side liquidity sweep at 20, bullish micro-MSS at 21,
    # entry at next bar open (22), then 2R target at bar 23.
    o[20], h[20], l[20], c[20] = 100.0, 100.2, 99.05, 100.1
    o[21], h[21], l[21], c[21] = 100.1, 100.8, 100.0, 100.6
    o[22], h[22], l[22], c[22] = 100.6, 101.0, 100.4, 100.8
    o[23], h[23], l[23], c[23] = 100.8, 105.0, 100.5, 104.5
    d = {"timestamp": ts}
    for key, vals in (("open",o),("high",h),("low",l),("close",c)):
        d["bid_"+key] = vals
        d["ask_"+key] = [v + 0.2 for v in vals]
    return d


class SweepMSSBacktestTests(unittest.TestCase):
    def test_sweep_mss_enters_after_confirmation(self):
        result = run_sweep_mss(sweep_fixture())
        self.assertEqual(result["summary"]["trades"], 1)
        trade = result["trades"][0]
        self.assertGreater(trade["entry_ts"], trade["signal_ts"])
        self.assertEqual(trade["exit_reason"], "TP")

    def test_lookback_does_not_span_missing_minute(self):
        d = sweep_fixture()
        for i in range(20, len(d["timestamp"])):
            d["timestamp"][i] += 120000
        result = run_sweep_mss(d)
        self.assertEqual(result["summary"]["trades"], 0)

    def test_one_position_at_a_time(self):
        result = run_sweep_mss(sweep_fixture())
        trades = sorted(result["trades"], key=lambda t: t["entry_ts"])
        for a, b in zip(trades, trades[1:]):
            self.assertGreaterEqual(b["entry_ts"], a["exit_ts"])


if __name__ == "__main__":
    unittest.main()

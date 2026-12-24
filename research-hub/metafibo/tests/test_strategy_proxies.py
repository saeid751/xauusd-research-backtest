import unittest
from strategy_proxies import mf_engulfing_signal, mf_squeeze_signal


def b(o, h, l, c, t=None):
    return {"open": o, "high": h, "low": l, "close": c, "timestamp": t}


class MetaFiboProxyTests(unittest.TestCase):
    def test_bullish_engulfing_exact_conditions(self):
        bars = [b(102, 103, 99, 100, 1), b(99.99, 104, 98, 103, 2)]
        out = mf_engulfing_signal(bars)
        self.assertIsNotNone(out)
        self.assertEqual(out["type"], "bull")
        self.assertEqual(out["timestamp"], 2)

    def test_bearish_engulfing_exact_conditions(self):
        bars = [b(100, 103, 99, 102, 1), b(102.01, 104, 98, 99, 2)]
        out = mf_engulfing_signal(bars)
        self.assertIsNotNone(out)
        self.assertEqual(out["type"], "bear")

    def test_engulfing_requires_full_range_engulf(self):
        bars = [b(102, 103, 99, 100), b(99.99, 104, 99.1, 103)]
        self.assertIsNone(mf_engulfing_signal(bars))

    def test_engulfing_rejects_small_body(self):
        bars = [b(102, 103, 99, 100), b(100, 103.5, 98.5, 101)]
        self.assertIsNone(mf_engulfing_signal(bars))

    def test_engulfing_requires_previous_body_gt_15pct_range(self):
        bars = [b(100.1, 105, 95, 100), b(99.99, 106, 94, 101)]
        self.assertIsNone(mf_engulfing_signal(bars))

    def test_invalid_ohlc_rejected(self):
        with self.assertRaises(ValueError):
            mf_engulfing_signal([b(10, 9, 8, 9), b(9, 11, 8, 10)])

    def test_squeeze_minimum_history(self):
        self.assertIsNone(mf_squeeze_signal([b(100, 101, 99, 100)] * 119))

    def test_squeeze_returns_none_on_flat_series_without_transition(self):
        self.assertIsNone(mf_squeeze_signal([b(100, 100.1, 99.9, 100)] * 130))

    def test_squeeze_output_is_prefix_causal(self):
        bars = []
        p = 100.0
        for i in range(140):
            p += 0.02 if i % 3 else -0.01
            bars.append(b(p - 0.01, p + 0.03, p - 0.03, p, i))
        extended = bars + [b(200, 201, 199, 200, 141), b(201, 202, 200, 201, 142)]
        self.assertEqual(
            mf_squeeze_signal(bars, index=139),
            mf_squeeze_signal(extended, index=139),
        )


if __name__ == "__main__":
    unittest.main()

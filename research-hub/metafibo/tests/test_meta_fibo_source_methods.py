import unittest
from meta_fibo_source_methods import mf_pivot, mf_zone, mf_target, mf_causal_entry_signal


def bar(o,h,l,c,t):
    return {"open":o,"high":h,"low":l,"close":c,"timestamp":t}


class MetaFiboSourcePortTests(unittest.TestCase):
    def test_pivot_requires_right_side_confirmation(self):
        bars=[bar(10,11,9,10,i) for i in range(5)]
        bars[2]["low"]=8
        self.assertTrue(mf_pivot(bars,2,2,"low"))
        self.assertFalse(mf_pivot(bars[:4],2,2,"low"))

    def test_zone_requires_112_bars(self):
        bars=[bar(100,101,99,100.5,i) for i in range(111)]
        self.assertIsNone(mf_zone(bars))

    def test_zone_detects_cluster_sweep_and_close_above(self):
        bars=[bar(100,101,99,100.5,i) for i in range(120)]
        bars[-12]=bar(99,100,98.8,99.5,108)
        bars[-11]=bar(99.5,100.4,99.0,100.0,109)
        out=mf_zone(bars)
        self.assertIsNotNone(out)
        self.assertEqual(out["cluster_votes"],7)
        self.assertIsNotNone(out["buy_bar"])
        self.assertEqual(out["buy_timestamp"],109)
        self.assertGreater(out["top"],out["cluster_max"])
        self.assertLess(out["bottom"],out["cluster_min"])

    def test_latest_bar_is_not_used_as_buy_confirmation(self):
        bars=[bar(100,101,99,100.5,i) for i in range(120)]
        bars[-1]=bar(99,100.4,98.8,100.0,119)
        out=mf_zone(bars)
        self.assertIsNotNone(out)
        self.assertIsNone(out["buy_bar"])

    def test_daily_target_requires_confirmed_pivot_and_target_above_seen(self):
        d=[bar(100,110,95,100,i) for i in range(100)]
        d[50]=bar(110,160,100,120,50)
        d[80]=bar(100,101,90,100,80)
        for i in range(81,100):
            d[i]=bar(95,99,92,96,i)
        target=mf_target(d,100)
        self.assertIsNotNone(target)
        self.assertGreater(target,100)
        self.assertAlmostEqual(target,90+0.2262*(160-90))

    def test_no_target_when_future_high_has_already_exceeded_target(self):
        d=[bar(100,110,95,100,i) for i in range(100)]
        d[50]=bar(110,160,100,120,50)
        d[80]=bar(100,101,90,100,80)
        d[81]=bar(95,150,92,96,81)
        for i in range(82,100):
            d[i]=bar(95,99,92,96,i)
        self.assertIsNone(mf_target(d,100))



    def test_causal_entry_waits_one_completed_bar_after_buy_candle(self):
        bars=[bar(100,101,99,100.5,i) for i in range(120)]
        bars[-3]=bar(99,100,98.8,99.5,117)
        bars[-2]=bar(99.5,100.4,99.0,100.0,118)
        d=[bar(100,110,95,100,i) for i in range(100)]
        d[50]=bar(110,160,100,120,50)
        d[80]=bar(100,101,90,100,80)
        for i in range(81,100):
            d[i]=bar(95,99,92,96,i)
        sig=mf_causal_entry_signal(bars,d)
        self.assertIsNotNone(sig)
        self.assertEqual(sig["event_timestamp"],118)
        self.assertEqual(sig["confirmation_timestamp"],119)
        self.assertGreater(sig["target"],sig["entry_reference"])
        self.assertLess(sig["stop"],sig["entry_reference"])

if __name__ == "__main__":
    unittest.main()

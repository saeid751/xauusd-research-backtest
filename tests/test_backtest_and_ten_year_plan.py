import unittest
from datetime import date
import pandas as pd
from scripts.plan_xauusd_ten_year import build_plan
from scripts.backtest_xauusd_ema_baseline import metrics, in_killzone

class TenYearPlanTests(unittest.TestCase):
    def test_exact_120_months_and_nonoverlap(self):
        p=build_plan("2016-12-01","2026-12-01")
        self.assertEqual(len(p),120)
        self.assertEqual(p[0]["label"],"2016-12")
        self.assertEqual(p[-1]["to"],"2026-12-01")
        self.assertEqual(len({x["label"] for x in p}),120)
    def test_rejects_not_ten_years(self):
        with self.assertRaises(ValueError): build_plan("2016-12-01","2026-11-01")
    def test_rejects_invalid_month_boundary(self):
        with self.assertRaises(ValueError): build_plan("2016-12-02","2026-12-01")

class BacktestMetricTests(unittest.TestCase):
    def test_metrics_empty(self):
        self.assertEqual(metrics(pd.DataFrame())["trades"],0)
    def test_metrics_known_r_series(self):
        t=pd.DataFrame({"r_multiple":[1.0,-0.5,2.0],"entry_time":["2026-01-01T00:00Z"]*3,
                        "exit_time":["2026-01-01T00:15Z"]*3})
        m=metrics(t)
        self.assertEqual(m["trades"],3)
        self.assertAlmostEqual(m["expectancy_r"],2.5/3)
        self.assertAlmostEqual(m["profit_factor"],6.0)
    def test_drawdown_first_trade_negative_not_zero(self):
        t=pd.DataFrame({"r_multiple":[-1.0],"entry_time":["2026-01-01T00:00Z"],
                        "exit_time":["2026-01-01T00:15Z"]})
        m=metrics(t)
        self.assertAlmostEqual(m["max_drawdown_r"], -1.0)
    def test_drawdown_exact_sequence(self):
        # equity path: -1, +1, -2 ; max drawdown -3
        t=pd.DataFrame({"r_multiple":[-1.0, 2.0, -3.0],"entry_time":["2026-01-01T00:00Z"]*3,
                        "exit_time":["2026-01-01T00:15Z"]*3})
        m=metrics(t)
        self.assertAlmostEqual(m["max_drawdown_r"], -3.0)
        self.assertAlmostEqual(m["net_r"], -2.0)
    def test_killzone_uses_new_york_dst_aware_time(self):
        self.assertTrue(in_killzone(pd.Timestamp("2026-01-05T08:00:00Z")))
        self.assertFalse(in_killzone(pd.Timestamp("2026-01-05T15:00:00Z")))

if __name__=="__main__": unittest.main()

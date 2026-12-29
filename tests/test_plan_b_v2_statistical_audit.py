import importlib.util
import pathlib
import unittest
import numpy as np

ROOT=pathlib.Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("plan_b_v2_statistical",ROOT/"scripts/path_b/plan_b_v2_statistical_audit.py")
mod=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(mod)

class StatisticalAuditTests(unittest.TestCase):
    def test_half_year_block_count(self):
        self.assertEqual(len(mod.HALFYEARS),14)

    def test_cscv_split_count(self):
        import math
        self.assertEqual(math.comb(14,7),3432)

    def test_dsr_is_bounded(self):
        r=mod.deflated_sharpe(np.random.default_rng(42).normal(0.01,0.2,1000),trials=126)
        self.assertEqual(r["status"],"COMPLETED")
        self.assertGreaterEqual(r["DSR"],0.0)
        self.assertLessEqual(r["DSR"],1.0)

    def test_target_is_explicit_and_fixed(self):
        self.assertEqual(mod.TARGET,"TREND_PULLBACK|LB20|ANY|LONG|TP3R")

if __name__=="__main__": unittest.main()

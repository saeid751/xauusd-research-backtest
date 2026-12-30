import unittest
import numpy as np,pandas as pd
from scripts.path_a.analyze_pa_batch_statistics import analyze
from scripts.path_a.run_pa_robustness_diagnostics import build_daily_matrices,romano_wolf_stepdown,deflated_sharpe

class StatisticalEligibilityTests(unittest.TestCase):
 def setUp(self):
  days=pd.bdate_range("2016-01-04",periods=300)
  rows=[]
  for i,d in enumerate(days):
   rows.append({"split":"DEV","family":"large","target_r":1.0,"pnl_r":0.2,"new_york_day":d.strftime("%Y-%m-%d")})
  for i,d in enumerate(days[:5]):
   rows.append({"split":"DEV","family":"tiny","target_r":1.0,"pnl_r":1.0,"new_york_day":d.strftime("%Y-%m-%d")})
  self.trades=pd.DataFrame(rows)
  self.metrics=pd.DataFrame([
   {"split":"DEV","family":"large","target_r":1.0,"trades":300,"mean_r":0.2,"profit_factor":2.0,"max_drawdown_r":0.0},
   {"split":"DEV","family":"tiny","target_r":1.0,"trades":5,"mean_r":1.0,"profit_factor":float("inf"),"max_drawdown_r":0.0},
   {"split":"VAL","family":"large","target_r":1.0,"trades":0,"mean_r":None,"profit_factor":None,"max_drawdown_r":0.0},
   {"split":"VAL","family":"tiny","target_r":1.0,"trades":0,"mean_r":None,"profit_factor":None,"max_drawdown_r":0.0},
  ])
 def test_holm_ineligible_below_300_dev_trades(self):
  r=analyze(self.trades,self.metrics,reps=200)
  tiny=r[r.family=="tiny"].iloc[0]
  large=r[r.family=="large"].iloc[0]
  self.assertFalse(tiny.dev_inference_eligible)
  self.assertEqual(tiny.dev_p_one_sided,1.0)
  self.assertFalse(tiny.dev_holm_significant)
  self.assertTrue(large.dev_inference_eligible)
  self.assertTrue(large.dev_holm_significant)
 def test_romano_wolf_and_dsr_require_300_trades(self):
  candidates,days,rm,nm=build_daily_matrices(self.trades)
  rw=romano_wolf_stepdown(candidates,rm,nm,reps=200)
  tiny=rw[rw.family=="tiny"].iloc[0]
  self.assertEqual(tiny.romano_wolf_stepdown_p,1.0)
  dsr=deflated_sharpe(candidates,rm,nm,n_trials=2)
  tiny=dsr[dsr.family=="tiny"].iloc[0]
  large=dsr[dsr.family=="large"].iloc[0]
  self.assertFalse(tiny.dsr_eligible)
  self.assertTrue(np.isnan(tiny.dsr))
  self.assertTrue(large.dsr_eligible)
if __name__=="__main__":unittest.main()

# Regression trigger: small-sample hypotheses must never become inferential survivors.

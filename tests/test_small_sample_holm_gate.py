import unittest
import pandas as pd
from scripts.path_a.analyze_pa_batch_statistics import analyze
class SmallSampleHolmGateTests(unittest.TestCase):
 def test_under_300_dev_trades_cannot_be_holm_significant(self):
  trades=pd.DataFrame({
   "family":["sparse"]*5,"target_r":[2.0]*5,"split":["DEV"]*5,
   "pnl_r":[1.0,1.0,1.0,1.0,-1.0],
   "new_york_day":["2016-01-04","2016-01-05","2016-01-06","2016-01-07","2016-01-08"],
   "entry_time_utc":["2016-01-04T08:00:00Z","2016-01-05T08:00:00Z","2016-01-06T08:00:00Z","2016-01-07T08:00:00Z","2016-01-08T08:00:00Z"]
  })
  metrics=pd.DataFrame([
   {"family":"sparse","target_r":2.0,"split":"DEV","trades":5,"mean_r":0.6,"profit_factor":4.0,"max_drawdown_r":-1.0},
   {"family":"sparse","target_r":2.0,"split":"VAL","trades":0,"mean_r":None,"profit_factor":None,"max_drawdown_r":0.0}
  ])
  result=analyze(trades,metrics,reps=100,block=2)
  row=result.iloc[0]
  self.assertFalse(bool(row.dev_inference_eligible))
  self.assertEqual(float(row.dev_p_one_sided),1.0)
  self.assertEqual(float(row.dev_holm_adjusted_p),1.0)
  self.assertFalse(bool(row.dev_holm_significant))
if __name__=="__main__":unittest.main()

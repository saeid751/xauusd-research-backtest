import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m20_classical_chart_patterns import build_signals,FAMILIES
class M20ChartPatternTests(unittest.TestCase):
 def setUp(self):
  idx=pd.date_range("2024-01-01",periods=180,freq="5min",tz="UTC")
  base=2000+0.01*np.arange(180)+0.2*np.sin(np.arange(180)/5)
  self.d=pd.DataFrame({"open":base-.05,"high":base+.25,"low":base-.25,"close":base},index=idx)
 def test_four_separate_families_and_direction_contract(self):
  s,a=build_signals(self.d)
  self.assertEqual(tuple(s),FAMILIES)
  for name,v in s.items():self.assertTrue(set(v.unique()).issubset({-1,0,1}),name)
  self.assertEqual(len(s),4)
 def test_future_prefix_invariance(self):
  s,_=build_signals(self.d)
  changed=self.d.copy();changed.loc[self.d.index[120]:,["open","high","low","close"]]+=100
  ss,_=build_signals(changed)
  for name in s:pd.testing.assert_series_equal(s[name].iloc[:120],ss[name].iloc[:120],check_names=False)
 def test_duplicate_index_rejected(self):
  bad=self.d.copy();bad.index=pd.DatetimeIndex(list(self.d.index[:20])+list(self.d.index[19:]))
  with self.assertRaises(ValueError):build_signals(bad)
 def test_missing_ohlc_rejected(self):
  with self.assertRaises(ValueError):build_signals(self.d.drop(columns=["high"]))
if __name__=="__main__":unittest.main()

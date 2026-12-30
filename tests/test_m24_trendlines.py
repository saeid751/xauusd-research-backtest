import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m24_trendlines import build_signals,FAMILIES,fit_line
class M24Tests(unittest.TestCase):
 def test_two_families_and_line_fit(self):
  self.assertEqual(fit_line([(0,1),(1,2),(2,3)]),(1.0,1.0))
  idx=pd.date_range("2024-01-01",periods=240,freq="5min",tz="UTC");x=np.arange(240);base=2000+0.02*x+2*np.sin(x/10)
  d=pd.DataFrame({"open":base-.2,"high":base+.6,"low":base-.6,"close":base},index=idx)
  s,a=build_signals(d);self.assertEqual(set(x["family"] for x in s).issubset(set(FAMILIES)),True)
 def test_future_prefix_invariance(self):
  idx=pd.date_range("2024-01-01",periods=240,freq="5min",tz="UTC");x=np.arange(240);base=2000+0.02*x+2*np.sin(x/10)
  d=pd.DataFrame({"open":base-.2,"high":base+.6,"low":base-.6,"close":base},index=idx);s,_=build_signals(d)
  d.loc[idx[180]:,["open","high","low","close"]]+=100;z,_=build_signals(d)
  self.assertEqual([x for x in s if x["signal_time"]<idx[180]],[x for x in z if x["signal_time"]<idx[180]])
 def test_duplicate_index_rejected(self):
  idx=pd.date_range("2024-01-01",periods=240,freq="5min",tz="UTC");base=np.full(240,2000.)
  d=pd.DataFrame({"open":base,"high":base+1,"low":base-1,"close":base},index=idx)
  d.index=pd.DatetimeIndex(list(idx[:20])+list(idx[19:-1]))
  with self.assertRaises(ValueError):build_signals(d)
if __name__=="__main__":unittest.main()

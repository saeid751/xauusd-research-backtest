import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m21_japanese_candlesticks import build_signals,FAMILIES
class M21Tests(unittest.TestCase):
 def test_eight_families_direction_contract(self):
  idx=pd.date_range("2024-01-01",periods=180,freq="5min",tz="UTC");x=np.arange(180);base=2000+0.02*x+0.2*np.sin(x/5)
  d=pd.DataFrame({"open":base-.05,"high":base+.3,"low":base-.3,"close":base},index=idx)
  s=build_signals(d);self.assertEqual(tuple(s),FAMILIES)
  for k,v in s.items():self.assertTrue(set(v.unique()).issubset({-1,0,1}),k)
 def test_causal_prefix_invariance(self):
  idx=pd.date_range("2024-01-01",periods=180,freq="5min",tz="UTC");x=np.arange(180);base=2000+0.02*x+0.2*np.sin(x/5)
  d=pd.DataFrame({"open":base-.05,"high":base+.3,"low":base-.3,"close":base},index=idx);s=build_signals(d)
  d.loc[idx[120]:,["open","high","low","close"]]+=100;z=build_signals(d)
  for k in s:pd.testing.assert_series_equal(s[k].iloc[:120],z[k].iloc[:120],check_names=False)
 def test_rejects_duplicate_index(self):
  idx=pd.date_range("2024-01-01",periods=180,freq="5min",tz="UTC");base=np.full(180,2000.)
  d=pd.DataFrame({"open":base,"high":base+1,"low":base-1,"close":base},index=idx)
  d.index=pd.DatetimeIndex(list(idx[:20])+list(idx[19:-1]))
  with self.assertRaises(ValueError):build_signals(d)
if __name__=="__main__":unittest.main()

import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m25_vsa import build_signals,FAMILIES
class M25VSATests(unittest.TestCase):
 def test_six_vsa_families_and_direction_contract(self):
  idx=pd.date_range("2024-01-01",periods=240,freq="5min",tz="UTC");x=np.arange(240);base=2000+0.02*x+2*np.sin(x/9)
  d=pd.DataFrame({"open":base-.2,"high":base+.6,"low":base-.6,"close":base,"tick_volume":100+10*np.sin(x/4)},index=idx)
  s,a=build_signals(d);self.assertEqual(tuple(s),FAMILIES);self.assertEqual(a["families"],6)
  for k,v in s.items():self.assertTrue(set(v.unique()).issubset({-1,0,1}),k)
 def test_tick_volume_required(self):
  idx=pd.date_range("2024-01-01",periods=100,freq="5min",tz="UTC");base=np.full(100,2000.)
  d=pd.DataFrame({"open":base,"high":base+1,"low":base-1,"close":base},index=idx)
  with self.assertRaises(ValueError):build_signals(d)
 def test_causal_prefix_invariance(self):
  idx=pd.date_range("2024-01-01",periods=240,freq="5min",tz="UTC");x=np.arange(240);base=2000+0.02*x+2*np.sin(x/9)
  d=pd.DataFrame({"open":base-.2,"high":base+.6,"low":base-.6,"close":base,"tick_volume":100+10*np.sin(x/4)},index=idx);s,_=build_signals(d)
  d.loc[idx[180]:,["open","high","low","close","tick_volume"]]+=100;z,_=build_signals(d)
  for k in s:pd.testing.assert_series_equal(s[k].iloc[:180],z[k].iloc[:180],check_names=False)
if __name__=="__main__":unittest.main()

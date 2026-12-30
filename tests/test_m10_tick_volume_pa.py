import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m10_tick_volume_pa import build_m10_signals,resample_m5
class M10Tests(unittest.TestCase):
 def test_requires_tick_volume(self):
  idx=pd.date_range("2024-01-01",periods=80,freq="5min",tz="UTC")
  d=pd.DataFrame({"open":1.,"high":2.,"low":0.,"close":1.,"tick_volume":10.},index=idx)
  with self.assertRaises(ValueError):build_m10_signals(d.drop(columns=["tick_volume"]))
 def test_families_are_directional_and_causal(self):
  idx=pd.date_range("2024-01-01",periods=300,freq="5min",tz="UTC")
  base=2000+0.02*np.arange(300)+2*np.sin(np.arange(300)/7)
  d=pd.DataFrame({"open":base-.1,"high":base+.6,"low":base-.6,"close":base,"tick_volume":100+10*np.sin(np.arange(300)/3)},index=idx)
  s=build_m10_signals(d)
  self.assertEqual(len(s),5)
  for k,v in s.items():self.assertTrue(set(v.unique()).issubset({-1,0,1}),k)
  changed=d.copy();changed.loc[idx[200]:,"high"]+=100;changed.loc[idx[200]:,"low"]-=100;changed.loc[idx[200]:,"close"]+=50
  ss=build_m10_signals(changed)
  for k in s:pd.testing.assert_series_equal(s[k].iloc[:200],ss[k].iloc[:200],check_names=False)
 def test_m5_tick_volume_is_sum_and_partial_buckets_dropped(self):
  idx=pd.to_datetime(["2024-01-01T00:00:00Z","2024-01-01T00:01:00Z","2024-01-01T00:02:00Z","2024-01-01T00:03:00Z","2024-01-01T00:04:00Z","2024-01-01T00:05:00Z"])
  d=pd.DataFrame({"open":[1.]*6,"high":[2.]*6,"low":[.5]*6,"close":[1.5]*6,"tick_volume":[1,2,3,4,5,6]},index=idx)
  y=resample_m5(d);self.assertEqual(len(y),1);self.assertEqual(y.tick_volume.iloc[0],15)
if __name__=="__main__":unittest.main()

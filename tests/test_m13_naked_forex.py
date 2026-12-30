import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m13_naked_forex import build_signals,FAMILIES,registered_family_name
class NakedForexTests(unittest.TestCase):
 def test_m5_family_ids_are_namespaced_from_h1(self):
  self.assertEqual(registered_family_name('naked_last_kiss'),'naked_m5_last_kiss')
  self.assertEqual(registered_family_name('naked_big_belt'),'naked_m5_big_belt')
 def test_six_named_families_are_directional_and_causal(self):
  idx=pd.date_range("2020-01-01",periods=800,freq="5min",tz="UTC")
  base=2000+0.02*np.arange(800)+1.2*np.sin(np.arange(800)/11)
  d=pd.DataFrame({"open":base-0.08,"high":base+0.35,"low":base-0.35,"close":base},index=idx)
  s=build_signals(d)
  self.assertEqual(set(s),set(FAMILIES))
  for name,v in s.items():
   self.assertEqual(len(v),len(d),name)
   self.assertTrue(set(v.unique()).issubset({-1,0,1}),name)
  changed=d.copy()
  changed.loc[idx[500]:,"open"]+=500
  changed.loc[idx[500]:,"high"]+=500
  changed.loc[idx[500]:,"low"]+=500
  changed.loc[idx[500]:,"close"]+=500
  altered=build_signals(changed)
  for name in s:
   pd.testing.assert_series_equal(s[name].iloc[:500],altered[name].iloc[:500],check_names=False)
if __name__=="__main__":unittest.main()

# Trigger namespaced M5 family-ID regression.

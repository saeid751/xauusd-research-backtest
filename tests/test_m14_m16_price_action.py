import unittest,numpy as np,pandas as pd
from scripts.path_a.run_m14_m16_price_action import build_signals,FAMILIES,resample_exact
class M14M16Tests(unittest.TestCase):
 def test_all_methods_have_separate_causal_families(self):
  n=1200;idx=pd.date_range("2024-01-01",periods=n,freq="h",tz="UTC")
  base=2000+0.02*np.arange(n)+3*np.sin(np.arange(n)/8)
  d=pd.DataFrame({"open":base-.2,"high":base+.8,"low":base-.8,"close":base},index=idx)
  s,a=build_signals(d)
  self.assertEqual(len(FAMILIES),12);self.assertEqual(a["families"],12)
  self.assertEqual(set(a["signals_by_family"]),set(FAMILIES))
  self.assertTrue(all(x["signal_close_time"]>x["signal_time"] for x in s))
 def test_exact_h1_resampling_rejects_gaps(self):
  idx=pd.date_range("2024-01-01",periods=120,freq="min",tz="UTC").delete(35)
  d=pd.DataFrame({"open":1.,"high":2.,"low":0.,"close":1.},index=idx)
  h=resample_exact(d,60)
  self.assertEqual(len(h),1)
if __name__=="__main__":unittest.main()

# Regression trigger: method-specific signals stay separated by family id.

# Trigger complete regression run after test path registration.

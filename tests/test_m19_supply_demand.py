import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m19_supply_demand import build_signals,FAMILIES

def fixture(direction=1,failed_first=False):
 idx=pd.date_range("2024-01-01",periods=60,freq="h",tz="UTC")
 o=np.full(60,100.0);h=np.full(60,100.5);l=np.full(60,99.5);c=np.full(60,100.1)
 for j in (20,21,22):
  o[j]=100.0;h[j]=100.2;l[j]=99.8;c[j]=100.05
 if direction==1:
  o[23]=100.0;h[23]=103.0;l[23]=99.9;c[23]=102.8
  for j in (24,25):o[j]=102.;h[j]=102.5;l[j]=101.5;c[j]=102.2
  if failed_first:
   o[26]=100.0;h[26]=100.1;l[26]=99.9;c[26]=100.0
   o[27]=100.1;h[27]=100.5;l[27]=99.9;c[27]=100.3
  else:
   o[26]=100.2;h[26]=100.6;l[26]=99.9;c[26]=100.3
 else:
  o[23]=100.0;h[23]=100.1;l[23]=97.0;c[23]=97.2
  for j in (24,25):o[j]=98.;h[j]=98.5;l[j]=97.5;c[j]=97.8
  o[26]=100.0;h[26]=100.1;l[26]=99.5;c[26]=99.8
 return pd.DataFrame({"open":o,"high":h,"low":l,"close":c},index=idx)

class M19SupplyDemandTests(unittest.TestCase):
 def test_demand_first_retest(self):
  s,a=build_signals(fixture(1))
  self.assertTrue(any(x["family"]==FAMILIES[0] and x["signal_time"].hour==2 for x in s))
 def test_supply_first_retest(self):
  s,a=build_signals(fixture(-1))
  self.assertTrue(any(x["family"]==FAMILIES[1] and x["signal_time"].hour==2 for x in s))
 def test_failed_first_touch_consumes_zone(self):
  s,a=build_signals(fixture(1,True))
  self.assertFalse(any(x["family"]==FAMILIES[0] for x in s))
  self.assertEqual(a["zones_invalidated"],1)
if __name__=="__main__":unittest.main()

# Trigger M19 supply-demand regression.

# Trigger M19 tests after unit command correction.

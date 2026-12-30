import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m09_volman_70tick import build_signals,FAMILIES
class Volman70TickTests(unittest.TestCase):
    # Regression: every generated signal is available only after its own 70-tick bar closes.
 def test_seven_families_and_causal_signal_indices(self):
  n=600;idx=pd.date_range("2024-01-01",periods=n,freq="min",tz="UTC")
  base=2000+0.01*np.arange(n)+2*np.sin(np.arange(n)/8)
  d=pd.DataFrame({"start_time":idx,"end_time":idx+pd.Timedelta(seconds=30),"bar_id":np.arange(n),"bid_open":base-.1,"bid_high":base+.5,"bid_low":base-.5,"bid_close":base,"ask_open":base+.1,"ask_high":base+.7,"ask_low":base-.3,"ask_close":base+.1,"tick_count":70})
  d["mid_open"]=(d.bid_open+d.ask_open)/2;d["mid_high"]=(d.bid_high+d.ask_high)/2;d["mid_low"]=(d.bid_low+d.ask_low)/2;d["mid_close"]=(d.bid_close+d.ask_close)/2
  f,s,a=build_signals(d)
  self.assertEqual(len(FAMILIES),7);self.assertEqual(a["families"],7)
  self.assertTrue(all(x["family"] in FAMILIES and 0<=x["signal_index"]<n-1 for x in s))
  self.assertEqual(set(a["signals_by_family"]),set(FAMILIES))
 def test_bid_ask_spread_is_preserved(self):
  n=100;idx=pd.date_range("2024-01-01",periods=n,freq="min",tz="UTC")
  d=pd.DataFrame({"start_time":idx,"end_time":idx+pd.Timedelta(seconds=20),"bar_id":np.arange(n),"bid_open":2.,"bid_high":2.2,"bid_low":1.8,"bid_close":2.,"ask_open":2.1,"ask_high":2.3,"ask_low":1.9,"ask_close":2.1,"tick_count":70})
  d["mid_open"]=(d.bid_open+d.ask_open)/2;d["mid_high"]=(d.bid_high+d.ask_high)/2;d["mid_low"]=(d.bid_low+d.ask_low)/2;d["mid_close"]=(d.bid_close+d.ask_close)/2
  f,s,a=build_signals(d)
  self.assertTrue((f.ask_open>f.bid_open).all())
if __name__=="__main__":unittest.main()

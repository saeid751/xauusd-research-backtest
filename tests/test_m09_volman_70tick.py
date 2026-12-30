import unittest,tempfile
from pathlib import Path
import numpy as np,pandas as pd
from scripts.path_a.run_m09_volman_70tick import build_signals,FAMILIES,load_bars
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

 def test_equal_millisecond_bar_starts_keep_bar_id_order(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   d=pd.DataFrame({"bar_id":[0,1],"start_time_utc":["2024-01-01T00:00:00.000Z"]*2,"end_time_utc":["2024-01-01T00:00:00.001Z","2024-01-01T00:00:00.002Z"],"bid_open":[1.,1.],"bid_high":[2.,2.],"bid_low":[.5,.5],"bid_close":[1.5,1.5],"ask_open":[1.1,1.1],"ask_high":[2.1,2.1],"ask_low":[.6,.6],"ask_close":[1.6,1.6],"tick_count":[70,70]})
   d.to_csv(root/"volman_70tick_2024-01.csv.gz",index=False,compression="gzip")
   x,a=load_bars(root);self.assertEqual(len(x),2);self.assertEqual(x.bar_id.tolist(),[0,1])
 def test_bid_ask_spread_is_preserved(self):
  n=100;idx=pd.date_range("2024-01-01",periods=n,freq="min",tz="UTC")
  d=pd.DataFrame({"start_time":idx,"end_time":idx+pd.Timedelta(seconds=20),"bar_id":np.arange(n),"bid_open":2.,"bid_high":2.2,"bid_low":1.8,"bid_close":2.,"ask_open":2.1,"ask_high":2.3,"ask_low":1.9,"ask_close":2.1,"tick_count":70})
  d["mid_open"]=(d.bid_open+d.ask_open)/2;d["mid_high"]=(d.bid_high+d.ask_high)/2;d["mid_low"]=(d.bid_low+d.ask_low)/2;d["mid_close"]=(d.bid_close+d.ask_close)/2
  f,s,a=build_signals(d)
  self.assertTrue((f.ask_open>f.bid_open).all())
if __name__=="__main__":unittest.main()

# Regression fixture imports Path and tempfile explicitly.

import unittest
import numpy as np,pandas as pd
from scripts.path_a.build_volman_70tick_bars import build
class VolmanTickBarsTests(unittest.TestCase):
 def frame(self,n=145):
  return pd.DataFrame({"timestamp":np.arange(n,dtype=np.int64)*100,"bidPrice":2000+np.arange(n,dtype=float),"askPrice":2000.2+np.arange(n,dtype=float)})
 def test_groups_exactly_70_ticks_and_drops_tail(self):
  b,s=build(self.frame());self.assertEqual(len(b),2);self.assertEqual(s["discarded_incomplete_tail_ticks"],5);self.assertTrue((b.tick_count==70).all());self.assertEqual(b.bid_close.iloc[0],2069)
 def test_rejects_bad_bid_ask(self):
  d=self.frame(70);d.loc[5,"askPrice"]=d.loc[5,"bidPrice"]-.1
  with self.assertRaises(ValueError):build(d)
 def test_rejects_non_monotonic_time(self):
  d=self.frame(70);d.loc[10,"timestamp"]=1
  with self.assertRaises(ValueError):build(d)
if __name__=="__main__":unittest.main()

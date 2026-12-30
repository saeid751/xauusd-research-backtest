import unittest,tempfile
from pathlib import Path
import pandas as pd,numpy as np
from scripts.path_a.build_volman_70tick_archive import bars_from_ticks
class VolmanArchiveTests(unittest.TestCase):
 def test_carries_ticks_across_month_boundary(self):
  a=pd.DataFrame({"timestamp":np.arange(69,dtype=np.int64)*100,"bidPrice":2000+np.arange(69,dtype=float),"askPrice":2000.2+np.arange(69,dtype=float)})
  b=pd.DataFrame({"timestamp":6900+np.arange(71,dtype=np.int64)*100,"bidPrice":2069+np.arange(71,dtype=float),"askPrice":2069.2+np.arange(71,dtype=float)})
  bars,carry,n=bars_from_ticks(a,0);self.assertEqual(len(bars),0);self.assertEqual(len(carry),69)
  bars,carry,n=bars_from_ticks(pd.concat([carry,b],ignore_index=True),n)
  self.assertEqual(len(bars),2);self.assertEqual(len(carry),0);self.assertEqual(n,2);self.assertTrue((bars.tick_count==70).all())
if __name__=="__main__":unittest.main()

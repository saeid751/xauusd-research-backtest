import unittest,tempfile
from pathlib import Path
import pandas as pd,numpy as np
from scripts.path_a.build_volman_70tick_stream import process_month,finalize
class VolmanStreamTests(unittest.TestCase):
 def test_cross_month_carry_and_manifest(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);src=root/"src";out=root/"bars";state=root/"state";src.mkdir()
   a=src/"xauusd-ticks-2024-01.csv";b=src/"xauusd-ticks-2024-02.csv"
   pd.DataFrame({"timestamp":np.arange(69)*100,"bidPrice":2000+np.arange(69),"askPrice":2000.2+np.arange(69)}).to_csv(a,index=False)
   pd.DataFrame({"timestamp":6900+np.arange(71)*100,"bidPrice":2069+np.arange(71),"askPrice":2069.2+np.arange(71)}).to_csv(b,index=False)
   _,s1=process_month(a,out,state,chunksize=20);self.assertEqual(len(s1["carry"]),69)
   _,s2=process_month(b,out,state,chunksize=20);self.assertEqual(len(s2["carry"]),0);self.assertEqual(s2["total_bars"],2)
   f=pd.read_csv(out/"volman_70tick_2024-02.csv.gz");self.assertEqual(len(f),2);self.assertTrue((f.tick_count==70).all())
 def test_rejects_bad_quote(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);p=root/"xauusd-ticks-2024-01.csv"
   pd.DataFrame({"timestamp":[1],"bidPrice":[2],"askPrice":[1]}).to_csv(p,index=False)
   with self.assertRaises(ValueError):process_month(p,root/"out",root/"state")
if __name__=="__main__":unittest.main()

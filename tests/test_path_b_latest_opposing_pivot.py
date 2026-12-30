import importlib.util, pathlib, sys, unittest
import pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
SPEC=importlib.util.spec_from_file_location("latest_pivot",ROOT/"scripts/path_b/replay_latest_opposing_pivot.py")
mod=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(mod)

class LatestOpposingPivotTests(unittest.TestCase):
 def test_long_uses_last_ohlc_verified_low(self):
  self.assertEqual(mod.latest_opposing_pivot("INVERSE_HEAD_AND_SHOULDERS","LONG",[1,2,3,4,5],[10,15,8,12,9],"LHLHL"),(5,9.0,"L"))
 def test_short_uses_last_ohlc_verified_high(self):
  self.assertEqual(mod.latest_opposing_pivot("HEAD_AND_SHOULDERS","SHORT",[1,2,3,4,5],[15,10,20,11,16],"HLHLH"),(5,16.0,"H"))
 def test_ascending_triangle_accepts_either_real_starting_side(self):
  self.assertEqual(mod.latest_opposing_pivot("ASCENDING_TRIANGLE","LONG",[10,11,12,13],[10,7,11,7],"HLHL"),(13,7.0,"L"))
  self.assertEqual(mod.latest_opposing_pivot("ASCENDING_TRIANGLE","LONG",[10,11,12,13],[7,10,7,11],"LHLH"),(12,7.0,"L"))
 def test_descending_triangle_accepts_either_real_starting_side(self):
  self.assertEqual(mod.latest_opposing_pivot("DESCENDING_TRIANGLE","SHORT",[1,2,3,4],[10,7,11,7],"HLHL"),(3,11.0,"H"))
  self.assertEqual(mod.latest_opposing_pivot("DESCENDING_TRIANGLE","SHORT",[1,2,3,4],[7,10,7,11],"LHLH"),(4,11.0,"H"))
 def test_ohlc_classification_uses_bar_extremes(self):
  bars=pd.DataFrame({"high":[10.,8.,11.,8.],"low":[9.,7.,10.,6.]})
  self.assertEqual(mod.classify_pivot_types([0,1,2,3],[10.,7.,11.,6.],bars),"HLHL")
 def test_pivot_price_must_match_exactly_one_extreme(self):
  bars=pd.DataFrame({"high":[10.],"low":[9.]})
  with self.assertRaises(ValueError): mod.classify_pivot_types([0],[9.5],bars)
  flat=pd.DataFrame({"high":[10.],"low":[10.]})
  with self.assertRaises(ValueError): mod.classify_pivot_types([0],[10.],flat)
 def test_pattern_sequence_mismatch_fails_closed(self):
  with self.assertRaises(ValueError): mod.latest_opposing_pivot("ASCENDING_TRIANGLE","LONG",[1,2,3,4],[8,12,9,13],"HLHLH")
  with self.assertRaises(ValueError): mod.latest_opposing_pivot("DOUBLE_BOTTOM","LONG",[1,2,3],[8,12,9],"HLH")

if __name__=="__main__": unittest.main(verbosity=2)

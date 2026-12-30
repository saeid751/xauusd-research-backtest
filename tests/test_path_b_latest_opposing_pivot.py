import importlib.util, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
SPEC=importlib.util.spec_from_file_location("latest_pivot",ROOT/"scripts/path_b/replay_latest_opposing_pivot.py")
mod=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(mod)
class LatestOpposingPivotTests(unittest.TestCase):
 def test_long_uses_last_low(self):
  self.assertEqual(mod.latest_opposing_pivot("INVERSE_HEAD_AND_SHOULDERS","LONG",[1,2,3,4,5],[10,15,8,12,9]),(5,9.0,"L"))
 def test_short_uses_last_high(self):
  self.assertEqual(mod.latest_opposing_pivot("HEAD_AND_SHOULDERS","SHORT",[1,2,3,4,5],[15,10,20,11,16]),(5,16.0,"H"))
 def test_double_bottom_last_low(self):
  self.assertEqual(mod.latest_opposing_pivot("DOUBLE_BOTTOM","LONG",[1,2,3],[8,12,9]),(3,9.0,"L"))
 def test_bad_sequence_fails_closed(self):
  with self.assertRaises(ValueError): mod.latest_opposing_pivot("DOUBLE_BOTTOM","LONG",[1,2],[8,12])
  with self.assertRaises(ValueError): mod.latest_opposing_pivot("SYMMETRICAL_TRIANGLE","LONG",[1,2,3,4],[8,12,9,13])
if __name__=="__main__": unittest.main(verbosity=2)

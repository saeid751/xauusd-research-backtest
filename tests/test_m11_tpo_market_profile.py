import unittest
import pandas as pd
from scripts.path_a.run_m11_tpo_market_profile import build_tpo_profile
class TPOProfileTests(unittest.TestCase):
 def test_poc_and_value_area_cover_at_least_seventy_percent(self):
  d=pd.DataFrame({"low":[100.0,100.0,100.2,100.3],"high":[100.3,100.4,100.5,100.6]})
  p=build_tpo_profile(d,row_size=.1)
  self.assertGreaterEqual(p["coverage"],.70)
  self.assertGreaterEqual(p["vah"],p["poc"])
  self.assertLessEqual(p["val"],p["poc"])
 def test_poc_is_deterministic_for_equal_counts(self):
  d=pd.DataFrame({"low":[100.0,100.2],"high":[100.2,100.4]})
  a=build_tpo_profile(d,row_size=.1);b=build_tpo_profile(d,row_size=.1)
  self.assertEqual(a["poc"],b["poc"])
if __name__=="__main__":unittest.main()

# Regression test retained with the independent M11 TPO experiment.

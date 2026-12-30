import unittest,numpy as np,pandas as pd
from scripts.path_a.run_m14_m16_price_action import build_signals,FAMILIES,resample_exact,validate_h1_trades
class M14M16Tests(unittest.TestCase):
 def test_all_methods_have_separate_causal_families(self):
  n=1200;idx=pd.date_range("2024-01-01",periods=n,freq="h",tz="UTC")
  base=2000+0.02*np.arange(n)+3*np.sin(np.arange(n)/8)
  d=pd.DataFrame({"open":base-.2,"high":base+.8,"low":base-.8,"close":base},index=idx)
  s,a=build_signals(d)
  self.assertEqual(len(FAMILIES),12);self.assertEqual(a["families"],12)
  self.assertEqual(set(a["signals_by_family"]),set(FAMILIES))
  self.assertTrue(all(x["signal_close_time"]>x["signal_time"] for x in s))

 def test_h1_trade_qa_requires_entry_after_completed_hour(self):
  d=pd.DataFrame([{"split":"DEV","family":"test","target_r":1.0,"signal_time_utc":"2016-01-04T12:00:00+00:00","entry_time_utc":"2016-01-04T12:30:00+00:00","exit_time_utc":"2016-01-04T15:00:00+00:00","risk_price":1.0,"atr_h1":1.0,"pnl_r":1.0}])
  q=validate_h1_trades(d);self.assertIn("ENTRY_BEFORE_COMPLETED_H1_CLOSE",q["violations"])
  d.loc[0,"entry_time_utc"]="2016-01-04T13:00:00+00:00"
  q=validate_h1_trades(d);self.assertNotIn("ENTRY_BEFORE_COMPLETED_H1_CLOSE",q["violations"])
 def test_exact_h1_resampling_rejects_gaps(self):
  idx=pd.date_range("2024-01-01",periods=120,freq="min",tz="UTC").delete(35)
  d=pd.DataFrame({"open":1.,"high":2.,"low":0.,"close":1.},index=idx)
  h=resample_exact(d,60)
  self.assertEqual(len(h),1)
if __name__=="__main__":unittest.main()

# Regression trigger: method-specific signals stay separated by family id.

# Trigger complete regression run after test path registration.

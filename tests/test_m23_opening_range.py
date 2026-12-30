import unittest
import numpy as np,pandas as pd
from datetime import timedelta
from zoneinfo import ZoneInfo
from scripts.path_a.run_m23_opening_range import build_signals,SESSIONS,WINDOWS,FAMILIES,validate_trades_m1
class M23Tests(unittest.TestCase):
 def test_family_universe(self):
  self.assertEqual(len(FAMILIES),12)
  self.assertEqual(len(SESSIONS),2)
  self.assertEqual(WINDOWS,(15,30,60))
 def test_complete_range_only_and_causal_prefix(self):
  idx=pd.date_range("2024-01-02T12:00:00Z",periods=300,freq="min");base=np.full(300,2000.)
  o=base.copy();h=base+.3;l=base-.3;c=base.copy()
  local=idx.tz_convert(ZoneInfo("America/New_York"));start=pd.Timestamp("2024-01-02 07:00",tz=ZoneInfo("America/New_York"))
  for i,t in enumerate(local):
   if start+timedelta(minutes=15)<=t<start+timedelta(minutes=16):
    o[i]=2000.2;c[i]=2001.;h[i]=2001.2;l[i]=2000.1
  m=pd.DataFrame({"open":o,"high":h,"low":l,"close":c},index=idx)
  m5=m.resample("5min",origin="epoch",label="left",closed="left").agg({"open":"first","high":"max","low":"min","close":"last"})
  m5=m5.loc[m.resample("5min",origin="epoch",label="left",closed="left").close.count()==5].dropna()
  s,a=build_signals(m,m5);self.assertTrue(set(x["family"] for x in s).issubset(set(FAMILIES)))
  changed=m.copy();changed.loc[idx[200]:,["open","high","low","close"]]+=100
  ss,_=build_signals(changed,m5)
  self.assertEqual([x for x in s if x["signal_time"]<idx[200]],[x for x in ss if x["signal_time"]<idx[200]])
 def test_m1_close_validation_uses_one_minute_not_five(self):
  signal=pd.Timestamp("2022-01-02T12:15:00Z");entry=signal+pd.Timedelta(minutes=1);exit_time=entry+pd.Timedelta(minutes=1)
  d=pd.DataFrame([{"entry_time_utc":entry.isoformat(),"signal_time_utc":signal.isoformat(),"exit_time_utc":exit_time.isoformat(),"risk_price":1.0,"atr_m5":1.0,"split":"DEV","family":"orb","target_r":1.0,"pnl_r":1.0}])
  self.assertEqual(validate_trades_m1(d)["violations"],[])
  d.loc[0,"entry_time_utc"]=signal.isoformat()
  self.assertIn("ENTRY_BEFORE_SIGNAL_CLOSE",validate_trades_m1(d)["violations"])
 def test_rejects_duplicate_m1_timestamps(self):
  idx=pd.date_range("2024-01-02T12:00:00Z",periods=20,freq="min");base=np.full(20,2000.)
  m=pd.DataFrame({"open":base,"high":base+1,"low":base-1,"close":base},index=idx)
  m.index=pd.DatetimeIndex(list(idx[:10])+list(idx[9:-1]))
  m5=m.resample("5min").agg({"open":"first","high":"max","low":"min","close":"last"})
  with self.assertRaises(ValueError):build_signals(m,m5)
if __name__=="__main__":unittest.main()

import unittest
import numpy as np,pandas as pd
from scripts.path_a.run_m17_m18_price_action import build_dibs_signals,build_turtle_signals,build_ny_daily,resample_exact,simulate_trigger_portfolio,validate_trades,FAMILIES

class M17M18Tests(unittest.TestCase):
 def test_dibs_inside_bar_signal_uses_daily_open_filter(self):
  idx=pd.date_range("2024-01-02",periods=24,freq="h",tz="UTC")
  base=np.linspace(2000,2005,24)
  d=pd.DataFrame({"open":base,"high":base+2,"low":base-2,"close":base+0.5},index=idx)
  d.loc[idx[6],"open"]=2000.0
  d.loc[idx[12],["high","low","close"]]=[2010,1990,2004]
  d.loc[idx[13],["high","low","close"]]=[2008,2002,2005]
  s=build_dibs_signals(d)
  self.assertTrue(any(x["direction"]==1 and x["signal_time"]==idx[13] for x in s))
 def test_turtle_soup_20day_failure_and_plus_one(self):
  starts=pd.date_range("2024-01-01T22:00:00Z",periods=25,freq="24h")
  low=np.array([100]+[102+i for i in range(19)]+[95,94,96,97,98],float)
  high=low+10;close=low+5;close[20]=98;close[21]=99
  rows=[];times=[]
  for j,start in enumerate(starts):
   for k in range(23):
    ts=start+pd.Timedelta(hours=k);times.append(ts)
    rows.append({"open":close[j]-.5,"high":high[j],"low":low[j],"close":close[j]})
  h1=pd.DataFrame(rows,index=pd.DatetimeIndex(times));d1=build_ny_daily(h1)
  s=build_turtle_signals(h1,d1)
  self.assertTrue(any(x["family"]=="turtle_soup_20day_failure" and x["direction"]==1 for x in s))
  self.assertTrue(any(x["family"]=="turtle_soup_plus_one" and x["direction"]==1 for x in s))
 def test_trigger_entry_executes_only_after_signal_close(self):
  idx=pd.date_range("2016-01-04T12:00:00Z",periods=5,freq="min")
  m1=pd.DataFrame({"open":[100,100.5,101,101,101],"high":[100.6,101.6,101.2,101.2,101.2],"low":[99.9,100.4,100.8,100.8,100.8],"close":[100.5,101.5,101,101,101]},index=idx)
  s=[{"family":FAMILIES[0],"direction":1,"signal_time":idx[0]-pd.Timedelta(hours=1),"signal_close_time":idx[0],"entry_trigger":100.5,"structural_stop":99.5,"atr_signal":1.0,"expiry_time":idx[-1]+pd.Timedelta(minutes=1)}]
  t=simulate_trigger_portfolio(m1,s,FAMILIES[0],1.0,"DEV")
  self.assertEqual(len(t),1);self.assertEqual(t[0]["entry_time_utc"],idx[0].isoformat());self.assertEqual(t[0]["pnl_r"],1.0)

 def test_exact_m1_close_open_boundary_is_not_overlap(self):
  d=pd.DataFrame([
   {"split":"DEV","family":"x","target_r":1.0,"direction":1,"signal_close_time_utc":"2016-01-04T11:00:00+00:00","entry_time_utc":"2016-01-04T12:00:00+00:00","exit_time_utc":"2016-01-04T12:02:00+00:00","risk_price":1.0,"atr_signal":1.0,"pnl_r":1.0},
   {"split":"DEV","family":"x","target_r":1.0,"direction":1,"signal_close_time_utc":"2016-01-04T12:01:00+00:00","entry_time_utc":"2016-01-04T12:02:00+00:00","exit_time_utc":"2016-01-04T12:04:00+00:00","risk_price":1.0,"atr_signal":1.0,"pnl_r":1.0},
  ])
  q=validate_trades(d);self.assertNotIn("OVERLAPPING_POSITIONS",q["violations"])
 def test_ny_daily_bars_use_real_h1_bars_only(self):
  idx=pd.date_range("2024-01-01",periods=5*24*60,freq="min",tz="UTC")
  base=2000+np.sin(np.arange(len(idx))/20)
  m1=pd.DataFrame({"open":base,"high":base+.5,"low":base-.5,"close":base+.1},index=idx)
  h1=resample_exact(m1,60);d1=build_ny_daily(h1)
  self.assertGreaterEqual(len(d1),3);self.assertTrue((d1.h1_bars>=20).all())
if __name__=="__main__":unittest.main()

# Trigger the full DIBS and Turtle Soup regression suite.

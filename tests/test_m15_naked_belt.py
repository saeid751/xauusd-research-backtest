import unittest,numpy as np,pandas as pd
from scripts.path_a.run_m15_naked_belt import build_signals
class NakedBeltTests(unittest.TestCase):
 def test_belt_signal_requires_gap_reversal_and_confirmed_zone(self):
  n=120;idx=pd.date_range("2020-01-01",periods=n,freq="h",tz="UTC")
  base=np.full(n,2000.0)
  d=pd.DataFrame({"open":base.copy(),"high":base+5,"low":base-5,"close":base+1},index=idx)
  # Confirmed support pivot at bar 40.
  d.loc[idx[39],"low"]=1992;d.loc[idx[40],"low"]=1980;d.loc[idx[41],"low"]=1992
  d.loc[idx[50],["open","high","low","close"]]=[1989,1996,1980,1995]
  # The previous close is 2001: gap down followed by a strong bullish close at support.
  s=build_signals(d)
  self.assertTrue(any(x["signal_time"]==idx[50] and x["direction"]==1 for x in s))
 def test_future_changes_do_not_rewrite_earlier_belt_signals(self):
  n=120;idx=pd.date_range("2020-01-01",periods=n,freq="h",tz="UTC")
  base=2000+0.02*np.arange(n)+np.sin(np.arange(n)/5)
  d=pd.DataFrame({"open":base-.2,"high":base+1,"low":base-1,"close":base},index=idx)
  a=build_signals(d);changed=d.copy();changed.loc[idx[90]:,["open","high","low","close"]]+=500
  b=build_signals(changed)
  self.assertEqual([(x["signal_time"],x["direction"]) for x in a if x["signal_time"]<idx[90]],[(x["signal_time"],x["direction"]) for x in b if x["signal_time"]<idx[90]])
if __name__=="__main__":unittest.main()

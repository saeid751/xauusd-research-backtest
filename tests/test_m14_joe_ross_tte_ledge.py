import unittest,numpy as np,pandas as pd
from scripts.path_a.run_m14_joe_ross_tte_ledge import build_signals,FAMILIES
class JoeRossTteLedgeTests(unittest.TestCase):
 def test_ledge_breakout_after_matching_highs_lows_in_trend(self):
  n=100;idx=pd.date_range("2020-01-01",periods=n,freq="h",tz="UTC")
  base=100+0.5*np.arange(n)
  o=base-0.1;h=base+1;l=base-1;c=base
  # Four-bar ledge: matching highs and lows, each pair separated.
  for k in [50,52]:h[k]=126.0
  l[50]=124.5
  for k in [51,53]:l[k]=124.0
  o[54]=126.1;c[54]=127.0;h[54]=127.2;l[54]=125.8
  d=pd.DataFrame({"open":o,"high":h,"low":l,"close":c},index=idx)
  s=build_signals(d)
  self.assertTrue(any(x["family"]=="joe_ross_ledge" and x["signal_time"]==idx[54] and x["direction"]==1 for x in s))
 def test_tte_and_ledge_families_are_directional_and_prefix_causal(self):
  n=500;idx=pd.date_range("2020-01-01",periods=n,freq="h",tz="UTC")
  base=2000+0.05*np.arange(n)+2*np.sin(np.arange(n)/8)
  d=pd.DataFrame({"open":base-.1,"high":base+.6,"low":base-.6,"close":base},index=idx)
  s=build_signals(d)
  self.assertTrue(set(x["family"] for x in s).issubset(set(FAMILIES)))
  self.assertTrue(all(x["direction"] in (-1,1) for x in s))
  changed=d.copy();changed.loc[idx[350]:,["open","high","low","close"]]+=500
  a=build_signals(changed)
  prefix=lambda xs:[(x["family"],x["signal_time"],x["direction"]) for x in xs if x["signal_time"]<idx[350]]
  self.assertEqual(prefix(s),prefix(a))
if __name__=="__main__":unittest.main()

# Trigger regression after correcting separated Ledge touch fixture.

# Trigger Ledge regression after correcting touch-frequency selection.

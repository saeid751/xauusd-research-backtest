import sys
from pathlib import Path
import unittest
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import backtest_choch_ote_sr as m

class TestCausalChoch(unittest.TestCase):
    def test_pivot_confirmation_delay(self):
        d=pd.DataFrame({"timestamp":pd.date_range("2020-01-01",periods=9,freq="min",tz="UTC"),
          "open":[1]*9,"high":[1,2,3,5,3,2,1,2,1],"low":[0,0,0,0,0,0,0,0,0],"close":[1]*9})
        self.assertIn((3,5,"R",5.0),m.pivots(d,left=2,right=2))

    def test_bearish_fvg_clipped_to_ote(self):
        d=pd.DataFrame({"timestamp":pd.date_range("2020-01-01",periods=8,freq="5min",tz="UTC"),
          "open":[110,109,108,107,108.2,107.2,106.5,105.5],"high":[111,110,109,108,108.5,107.8,107,106],
          "low":[109,108,107,106,108,106.8,105.5,105],"close":[110,109,108,107,108.2,107.2,106,105.5]})
        ev={"i":6,"side":-1,"origin_idx":1,"origin_price":110.0,"choch_extreme":100.0}
        z=m.zone_components(d,ev)
        self.assertIsNotNone(z)
        self.assertAlmostEqual(z["ote"][0],106.18,places=2)
        self.assertLess(z["ote"][0],z["ote"][1])
        self.assertIn(z["fvg"],m.combine_zones(z,"EITHER"))

    def test_either_keeps_separate_nonoverlap_zones(self):
        z={"fvg":(10.,11.),"ob":(12.,13.)}
        self.assertEqual(m.combine_zones(z,"EITHER"),[(10.,11.),(12.,13.)])
        self.assertEqual(m.combine_zones(z,"OVERLAP"),[])

    def test_sell_sl_behind_rejection_high_and_next_open_fill(self):
        t=pd.date_range("2020-01-01",periods=6,freq="min",tz="UTC")
        d=pd.DataFrame({"timestamp":t,"open":[100,100,101.5,100.5,99.5,99],
          "high":[100,100,102,101.5,100,99.5],"low":[99,99.5,100.5,99.5,99,98.5],
          "close":[100,100,101.5,99.8,99,99],"spread":[20]*6})
        ev={"side":-1,"time":t[0],"tf":"M1"}
        e=m.find_entry_and_sim(d,ev,(101,102),pd.DataFrame(),max_wait_bars=5)
        self.assertIsNotNone(e)
        self.assertGreater(e["sl"],e["entry"])
        self.assertGreater(e["risk"],0)
        self.assertEqual(e["entry_i"],4)

    def test_same_bar_sl_first(self):
        t=pd.date_range("2020-01-01",periods=3,freq="min",tz="UTC")
        d=pd.DataFrame({"timestamp":t,"open":[100,100,100],"high":[100,103,100],"low":[100,97,100],
          "close":[100,101,100],"spread":[1]*3})
        e={"entry_i":0,"entry":100.,"sl":98.,"risk":2.,"side":1}
        r=m.simulate(d,e,1)
        self.assertEqual(r["exit_reason"],"SL_TP_SAME_BAR_SL_FIRST")
        self.assertAlmostEqual(r["R"],-1.)

    def test_sr_levels_only_available_after_confirmation(self):
        sr=pd.DataFrame({"confirmed_at":pd.to_datetime(["2020-01-01T04:00:00Z","2020-01-02T04:00:00Z"]),
          "price":[2000.,2010.],"kind":["R","R"],"pivot_at":pd.to_datetime(["2020-01-01T00:00:00Z","2020-01-02T00:00:00Z"])})
        before=pd.Timestamp("2020-01-01T03:59:00Z")
        after=pd.Timestamp("2020-01-01T04:01:00Z")
        self.assertIsNone(m.levels_near(sr,before,2000.,"R",10.,180))
        self.assertIsNotNone(m.levels_near(sr,after,2000.,"R",10.,180))

    def test_resample_drops_incomplete_bucket(self):
        t=pd.date_range("2020-01-01",periods=61,freq="min",tz="UTC")
        d=pd.DataFrame({"timestamp":t,"open":1.,"high":2.,"low":0.,"close":1.,"spread":1.})
        h1=m.aggregate(d,60)
        self.assertEqual(len(h1),1)
        self.assertEqual(int(h1.iloc[0].timestamp.minute),0)

if __name__=="__main__": unittest.main(verbosity=2)

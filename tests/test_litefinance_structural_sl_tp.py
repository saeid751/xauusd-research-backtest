import importlib.util
import pathlib
import unittest
import pandas as pd

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("sl_tp",ROOT/"scripts/path_b/simulate_litefinance_structural_sl_tp.py")
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

def bars():
    ts=pd.date_range("2024-01-02 10:00",periods=8,freq="min",tz="UTC")
    return pd.DataFrame({"timestamp":ts,"open":[100.0]*8,"high":[100.0]*8,
      "low":[100.0]*8,"close":[100.0]*8})

def event(tf="M1",side="LONG",breakout="2024-01-02 10:00:00+00:00",piv="99;99.2"):
    return pd.DataFrame([{"pattern":"DOUBLE_BOTTOM" if side=="LONG" else "DOUBLE_TOP",
      "direction":side,"timeframe":tf,"split":"DEV","breakout_time":pd.Timestamp(breakout),
      "pivot_prices":piv,"atr":1.0,"quality_heuristic":0.9}])

class StructuralSLTPTests(unittest.TestCase):
    def test_entry_is_first_m1_bar_after_timeframe_breakout_close(self):
        d=bars(); d.loc[5,"open"]=101.0
        e=event(tf="M5")
        out=mod.simulate_one(e,d,0.1,1.0,"FIXED")
        self.assertTrue(out)
        self.assertEqual(out[0]["entry_time"],str(d.timestamp.iloc[5]))
        self.assertEqual(out[0]["entry"],101.0)

    def test_delayed_entry_after_market_closure_is_skipped(self):
        d=bars()
        d=d.iloc[5:].reset_index(drop=True)
        d["timestamp"]=pd.date_range("2024-01-02 10:10",periods=len(d),freq="min",tz="UTC")
        out=mod.simulate_one(event(tf="M5"),d,0.1,1.0,"FIXED")
        self.assertEqual(out,[])

    def test_same_bar_stop_and_target_resolves_stop_first(self):
        d=bars()
        d.loc[1,"high"]=105.0; d.loc[1,"low"]=95.0
        out=mod.simulate_one(event(),d,0.1,1.0,"FIXED")
        self.assertTrue(out)
        self.assertEqual(out[0]["exit_reason"],"STOP")
        self.assertLess(out[0]["R"],0)

    def test_breakeven_stop_remains_active_after_first_one_r(self):
        d=bars()
        d.loc[1,"high"]=101.5; d.loc[1,"low"]=100.0
        d.loc[2,"low"]=100.0
        out=mod.simulate_one(event(),d,0.1,3.0,"BREAKEVEN_1R")
        self.assertTrue(out)
        self.assertEqual(out[0]["exit_reason"],"STOP")
        self.assertAlmostEqual(out[0]["R"],0.0,places=8)

    def test_position_exits_before_missing_m1_data_gap(self):
        d=bars()
        d.loc[3,"timestamp"]=d.loc[2,"timestamp"]+pd.Timedelta(minutes=10)
        out=mod.simulate_one(event(),d,0.1,3.0,"FIXED")
        self.assertTrue(out)
        self.assertEqual(out[0]["exit_reason"],"DATA_GAP_EXIT")
        self.assertEqual(out[0]["exit_time"],str(d.timestamp.iloc[2]))

    def test_short_stop_uses_structural_high(self):
        d=bars(); d.loc[1,"high"]=103.0
        out=mod.simulate_one(event(side="SHORT",piv="101;102"),d,0.1,1.0,"FIXED")
        self.assertTrue(out)
        self.assertEqual(out[0]["exit_reason"],"STOP")
        self.assertGreater(out[0]["initial_stop"],out[0]["entry"])

if __name__=="__main__": unittest.main(verbosity=2)

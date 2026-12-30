import unittest
import pandas as pd
from scripts.path_a.run_independent_hypothesis_screen import build_signals, resample, event_metrics

class PlanATests(unittest.TestCase):
    def test_resample_does_not_fill_empty_intervals(self):
        idx=pd.to_datetime(["2024-01-01T00:00:00Z","2024-01-01T00:02:00Z"])
        x=pd.DataFrame({"open":[1.,2.],"high":[1.2,2.2],"low":[.8,1.8],"close":[1.1,2.1]},index=idx)
        y=resample(x,"1min")
        self.assertEqual(len(y),2)
        self.assertNotIn(pd.Timestamp("2024-01-01T00:01:00Z"),y.index)

    def test_signal_values_are_directional_and_unique(self):
        idx=pd.date_range("2024-01-01",periods=100,freq="min",tz="UTC")
        c=pd.Series(range(100),index=idx,dtype=float)
        d=pd.DataFrame({"open":c-.1,"high":c+.2,"low":c-.2,"close":c})
        s=build_signals(d)
        self.assertNotIn("momentum_breakout", s)
        self.assertTrue(set(s["market_structure_break"].unique()).issubset({-1,0,1}))
        self.assertTrue(set(s["liquidity_sweep_reversal"].unique()).issubset({-1,0,1}))

    def test_event_entry_is_next_bar_open_and_split_bounded(self):
        idx=pd.date_range("2023-01-01",periods=40,freq="min",tz="UTC")
        d=pd.DataFrame({"open":[100.]*40,"high":[101.]*40,"low":[99.]*40,"close":[100.]*40},index=idx)
        sig=pd.Series(0,index=idx); sig.iloc[2]=1
        rows=event_metrics(d,sig,"VAL","M1","test")
        self.assertEqual(rows[0]["events"],1)
        self.assertEqual(rows[0]["mean_signed_return"],0.0)


    def test_event_cannot_exit_outside_its_split(self):
        idx=pd.date_range("2022-12-31T23:40:00Z",periods=40,freq="min")
        vals=[100.+i for i in range(40)]
        d=pd.DataFrame({"open":vals,"high":[v+1 for v in vals],"low":[v-1 for v in vals],"close":vals},index=idx)
        sig=pd.Series(0,index=idx); sig.iloc[18]=1
        rows=event_metrics(d,sig,"DEV","M1","boundary")
        # Signal is in DEV, but its five-bar exit lands in 2023 (VAL), so it is excluded.
        self.assertEqual(rows[0]["events"],0)

    def test_horizon_exit_is_exactly_h_bars_after_entry(self):
        idx=pd.date_range("2023-01-01",periods=20,freq="min",tz="UTC")
        vals=[100.+i for i in range(20)]
        d=pd.DataFrame({"open":vals,"high":[v+1 for v in vals],"low":[v-1 for v in vals],"close":vals},index=idx)
        sig=pd.Series(0,index=idx); sig.iloc[2]=1
        row=event_metrics(d,sig,"VAL","M1","test")[0]
        self.assertAlmostEqual(row["mean_signed_return"],(107.-103.)/103.)

if __name__=="__main__": unittest.main()

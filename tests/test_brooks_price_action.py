import unittest
import numpy as np
import pandas as pd
from scripts.path_a.run_brooks_price_action_study import (
    resample_complete, confirmed_pivots, in_session, simulate_candidate, build_signals
)

class BrooksEngineTests(unittest.TestCase):
    def test_resample_drops_incomplete_bars_without_filling(self):
        idx=pd.to_datetime(["2024-01-01T00:00:00Z","2024-01-01T00:01:00Z",
                            "2024-01-01T00:02:00Z","2024-01-01T00:03:00Z",
                            "2024-01-01T00:04:00Z","2024-01-01T00:05:00Z"])
        x=pd.DataFrame({"open":[1.]*6,"high":[2.]*6,"low":[.5]*6,"close":[1.5]*6},index=idx)
        y=resample_complete(x,"5min",5)
        self.assertEqual(len(y),1)
        self.assertEqual(y.index[0],pd.Timestamp("2024-01-01T00:00:00Z"))
        self.assertNotIn(pd.Timestamp("2024-01-01T00:05:00Z"),y.index)

    def test_pivot_is_not_available_until_right_side_confirmation(self):
        idx=pd.date_range("2024-01-01",periods=7,freq="5min",tz="UTC")
        high=[1,2,5,2,1,2,3]
        low=[0,1,2,1,0,1,2]
        d=pd.DataFrame({"open":low,"high":high,"low":low,"close":low},index=idx)
        piv_hi,piv_lo,last_hi,last_lo=confirmed_pivots(d,left=2,right=2)
        self.assertIn((4,2,5.0),piv_hi)
        self.assertTrue(np.isnan(last_hi[3]))
        self.assertEqual(last_hi[4],5.0)

    def test_multi_timeframe_context_alignment_executes_without_future_join(self):
        def bars(n,freq,step):
            idx=pd.date_range("2020-01-01",periods=n,freq=freq,tz="UTC")
            c=100+np.arange(n)*step+np.sin(np.arange(n)/3)
            return pd.DataFrame({"open":c-.1,"high":c+.5,"low":c-.5,"close":c},index=idx)
        m5=bars(300,"5min",.01)
        m15=bars(100,"15min",.03)
        h1=bars(30,"1h",.12)
        signals,audit=build_signals(m5,h1,m15)
        self.assertEqual(audit["m5_bars"],300)
        self.assertIsInstance(signals,list)
        for s in signals:
            self.assertLessEqual(s["signal_time"],s["signal_close_time"])
            self.assertIn(s["direction"],(-1,1))
            self.assertTrue(np.isfinite(s["structural_stop"]))

    def test_session_windows_are_new_york_dst_aware(self):
        winter=pd.Timestamp("2024-01-15T07:00:00Z")
        summer=pd.Timestamp("2024-07-15T11:00:00Z")
        self.assertTrue(in_session(winter))
        self.assertTrue(in_session(summer))
        self.assertFalse(in_session(pd.Timestamp("2024-07-15T15:00:00Z")))

    def test_same_minute_stop_and_target_collision_is_stop_first(self):
        idx=pd.DatetimeIndex([pd.Timestamp("2024-01-15T08:00:00Z")])
        m1=pd.DataFrame({"open":[100.],"high":[103.],"low":[98.],"close":[101.]},index=idx)
        sig=[{"family":"test","tag":"collision","direction":1,
              "signal_time":pd.Timestamp("2024-01-15T07:55:00Z"),
              "signal_close_time":pd.Timestamp("2024-01-15T08:00:00Z"),
              "atr":1.0,"structural_stop":99.0,"h1_regime":1,"m15_structure":1}]
        trades,_=simulate_candidate(m1,sig,"test",2.0,"VAL")
        self.assertEqual(len(trades),1)
        self.assertEqual(trades[0]["exit_reason"],"SL")
        self.assertAlmostEqual(trades[0]["pnl_r"],-1.0)

    def test_stop_outside_atr_contract_is_rejected(self):
        idx=pd.DatetimeIndex([pd.Timestamp("2024-01-15T08:00:00Z")])
        m1=pd.DataFrame({"open":[100.],"high":[101.],"low":[99.],"close":[100.]},index=idx)
        sig=[{"family":"test","tag":"too_wide","direction":1,
              "signal_time":pd.Timestamp("2024-01-15T07:55:00Z"),
              "signal_close_time":pd.Timestamp("2024-01-15T08:00:00Z"),
              "atr":1.0,"structural_stop":97.0,"h1_regime":1,"m15_structure":1}]
        trades,_=simulate_candidate(m1,sig,"test",1.0,"VAL")
        self.assertEqual(trades,[])

if __name__=="__main__":
    unittest.main()

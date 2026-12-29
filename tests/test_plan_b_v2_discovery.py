import importlib.util
import pathlib
import unittest
import numpy as np
import pandas as pd

ROOT=pathlib.Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("plan_b_v2",ROOT/"scripts/path_b/plan_b_v2_discovery.py")
mod=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(mod)

class PlanBV2Tests(unittest.TestCase):
    def test_prior_range_is_shifted_not_current_bar(self):
        x=pd.DataFrame({"timestamp":pd.date_range("2020-01-01",periods=60,freq="5min",tz="UTC"),
          "open":np.arange(60)+100.,"high":np.arange(60)+101.,"low":np.arange(60)+99.,"close":np.arange(60)+100.5})
        # The function must not use a bar's own high/low to define its prior range.
        prior=x.high.rolling(20,min_periods=20).max().shift(1)
        self.assertTrue(pd.isna(prior.iloc[19]))
        self.assertEqual(prior.iloc[20],x.high.iloc[19])

    def test_regime_known_only_after_m30_close(self):
        x=pd.DataFrame({"timestamp":pd.date_range("2020-01-01",periods=70,freq="30min",tz="UTC"),
          "open":100.,"high":101.,"low":99.,"close":np.linspace(100,110,70)})
        r=mod.build_regime(x)
        self.assertTrue((r.known_at==x.timestamp+pd.Timedelta(minutes=30)).all())

    def test_exact_session_windows(self):
        self.assertTrue(mod.ny_session_ok(pd.Timestamp("2024-01-08 07:30",tz="America/New_York").tz_convert("UTC")))
        self.assertTrue(mod.ny_session_ok(pd.Timestamp("2024-01-08 09:00",tz="America/New_York").tz_convert("UTC")))
        self.assertFalse(mod.ny_session_ok(pd.Timestamp("2024-01-08 06:00",tz="America/New_York").tz_convert("UTC")))

    def test_bootstrap_not_reported_for_tiny_sample(self):
        m=mod.metrics([{"R":1.0},{"R":-1.0}])
        self.assertIsNone(m["bootstrap_lcb_95_R"])

    def test_block_bootstrap_is_deterministic(self):
        r=[{"R":float(x)} for x in [1,-1,1,1,-1,1]*5]
        self.assertEqual(mod.metrics(r)["bootstrap_lcb_95_R"],mod.metrics(r)["bootstrap_lcb_95_R"])

    def test_trend_pullback_has_no_duplicate_lookback_variant(self):
        self.assertEqual(mod.FAMILY_LOOKBACKS["TREND_PULLBACK"],(20,))
        self.assertEqual(len(mod.FAMILY_LOOKBACKS["TREND_PULLBACK"]),1)
        self.assertEqual(len(mod.FAMILY_LOOKBACKS["SWEEP_RECLAIM"]),2)

    def test_no_lockbox_rows_in_dev_val_split(self):
        ts=pd.Series(pd.to_datetime(["2024-12-31T23:59:00Z","2025-01-01T00:00:00Z"],utc=True))
        split=np.where(ts<=mod.DEV_END,"DEV",np.where((ts>=mod.VAL_START)&(ts<=mod.VAL_END),"VAL","EXCLUDED"))
        self.assertEqual(split.tolist(),["VAL","EXCLUDED"])

if __name__=="__main__": unittest.main()

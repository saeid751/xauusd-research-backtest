import importlib.util
import pathlib
import unittest
import pandas as pd
import numpy as np

ROOT=pathlib.Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("plan_b_v3_htf",ROOT/"scripts/path_b/plan_b_v3_htf_regime.py")
mod=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(mod)

class HTFTests(unittest.TestCase):
    def test_candidate_grid_unique_and_size(self):
        specs=mod.candidate_specs()
        ids=[x["candidate_id"] for x in specs]
        self.assertEqual(len(ids),252)
        self.assertEqual(len(ids),len(set(ids)))

    def test_higher_timeframe_context_is_only_known_at_close(self):
        x=pd.DataFrame({"timestamp":pd.date_range("2020-01-01",periods=100,freq="1h",tz="UTC"),
          "open":100.,"high":101.,"low":99.,"close":np.linspace(100,110,100)})
        r=mod.build_tf_regime(x,60)
        self.assertTrue((r.known_at==x.timestamp+pd.Timedelta(minutes=60)).all())

    def test_context_alignment_requires_same_direction_and_trend(self):
        x=pd.DataFrame({
          "direction_sign":[1,1,-1,-1],
          "m30_regime":["TREND","RANGE","TREND","TREND"],
          "m30_trend_dir":[1,1,-1,1],
          "h1_regime":["TREND","TREND","TREND","TREND"],
          "h1_trend_dir":[1,1,-1,1],
          "h4_regime":["TREND","TREND","RANGE","TREND"],
          "h4_trend_dir":[1,1,-1,1]})
        got=mod.context_subset(x,"H1_H4_ALIGN")
        self.assertEqual(len(got),2)
        self.assertEqual(got.index.tolist(),[0,1])
        m30_h1=mod.context_subset(x,"M30_H1_ALIGN")
        self.assertEqual(m30_h1.index.tolist(),[0,2])

    def test_unknown_context_rejected(self):
        with self.assertRaises(ValueError):
            mod.context_subset(pd.DataFrame({"direction_sign":[1]}),"UNKNOWN")

if __name__=="__main__": unittest.main()

import importlib.util
import pathlib
import sys
import unittest

import numpy as np
import pandas as pd

ROOT=pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
SPEC=importlib.util.spec_from_file_location("multitf_stops",ROOT/"scripts/path_b/compare_multitf_structural_stop_anchors.py")
mod=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(mod)

def bars(n=90):
    x=np.arange(n,dtype=float)
    close=2000+x*0.02+np.sin(x/4)*0.1
    return pd.DataFrame({
        "timestamp":pd.date_range("2024-01-02",periods=n,freq="min",tz="UTC"),
        "open":close,"high":close+0.12+(x%3)*0.01,
        "low":close-0.11-(x%4)*0.01,"close":close
    })

class MultiTimeframeStopTests(unittest.TestCase):
    def test_atr_is_causal_at_event_bar(self):
        d=bars()
        a=mod.atr_sma14(d)
        altered=d.copy()
        altered.loc[30:,["open","high","low","close"]]+=250
        b=mod.atr_sma14(altered)
        self.assertAlmostEqual(a[25],b[25],places=12)

    def test_resample_requires_complete_timeframe_bars(self):
        d=bars(60)
        m5=mod.resample_tf(d,"5min",5)
        self.assertEqual(len(m5),12)
        broken=d.drop(index=12).reset_index(drop=True)
        m5_broken=mod.resample_tf(broken,"5min",5)
        self.assertEqual(len(m5_broken),11)

    def test_stop_buffer_uses_its_own_timeframe_atr(self):
        long_stop=mod.stop_from_anchor(2000.0,1,2.0,0.25)
        short_stop=mod.stop_from_anchor(2000.0,-1,3.0,0.25)
        self.assertAlmostEqual(long_stop,1999.5)
        self.assertAlmostEqual(short_stop,2000.75)

    def test_invalid_atr_fails_closed(self):
        with self.assertRaises(ValueError): mod.stop_from_anchor(2000.0,1,0.0,0.25)
        with self.assertRaises(ValueError): mod.stop_from_anchor(2000.0,0,1.0,0.25)

if __name__=="__main__": unittest.main(verbosity=2)

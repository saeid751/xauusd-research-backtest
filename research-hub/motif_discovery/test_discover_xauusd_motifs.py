import sys, unittest
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import discover_xauusd_motifs as m

class MotifTests(unittest.TestCase):
    def test_signature_is_scale_invariant(self):
        n=16; x=np.linspace(2000,2010,n)+np.sin(np.arange(n)*0.7)
        o=x-np.sin(np.arange(n))*0.2; h=np.maximum(o,x)+0.4; l=np.minimum(o,x)-0.3
        a=pd.DataFrame({"open":o,"high":h,"low":l,"close":x})
        b=a*3.0+100
        self.assertEqual(m.motif_signature(a),m.motif_signature(b))

    def test_signature_rejects_flat_window(self):
        x=np.ones(16)*2000
        a=pd.DataFrame({"open":x,"high":x,"low":x,"close":x})
        self.assertIsNone(m.motif_signature(a))

    def test_m5_bars_require_complete_minutes_and_split_gaps(self):
        t=pd.date_range("2026-01-05 00:00",periods=15,freq="min",tz="UTC").delete(7)
        n=len(t); vals=np.arange(n,dtype=float)+2000
        d=pd.DataFrame({"timestamp":t,"ns":t.astype("int64"),"seg":0,"mopen":vals,"mhigh":vals+1,"mlow":vals-1,"mclose":vals+.2,
          "bopen":vals-.1,"bhigh":vals+.9,"blow":vals-1.1,"bclose":vals+.1,"aopen":vals+.1,"ahigh":vals+1.1,"alow":vals-.9,"aclose":vals+.3})
        b=m.make_bars(d,5)
        self.assertEqual(len(b),2)
        self.assertTrue((b.motif_seg.to_numpy()==np.array([0,1])).all())

    def test_vectorized_keys_match_single_window_signature(self):
        n=40; x=2000+np.cumsum(np.sin(np.arange(n)*.37)+.15)
        a=pd.DataFrame({"open":x-.25,"high":x+.6,"low":x-.55,"close":x})
        got=m._signature_keys_for_segment(a,16,3)
        expected=[m.motif_signature(a.iloc[i:i+16]) for i in range(0,n-16+1,3)]
        self.assertEqual(got,expected)

    def test_discovery_uses_dev_only_and_requires_nonoverlap_count(self):
        base=np.array([0,.2,.1,.4,.15,.55,.3,.7,.45,.9,.6,.8],dtype=float)
        vals=np.r_[base,base+20,base+40]
        ts=pd.date_range("2016-01-01",periods=len(vals),freq="min",tz="UTC")
        b=pd.DataFrame({"timestamp":ts,"open":2000+vals-.1,"high":2000+vals+.3,"low":2000+vals-.3,
          "close":2000+vals,"seg":0,"motif_seg":0})
        trained=m.discover_keys(b,8,1,min_occ=2,max_patterns=20,stride=1)
        self.assertTrue(trained)
        self.assertTrue(all(v["pattern_id"].startswith("M1-L08-") for v in trained.values()))
        self.assertTrue(all(v["train_occurrences"]>=2 for v in trained.values()))

    def test_event_study_marks_pre_pattern_and_post_candles(self):
        t=pd.date_range("2026-01-05 00:00",periods=100,freq="min",tz="UTC")
        x=2000+np.arange(100,dtype=float)*.05
        d=pd.DataFrame({"timestamp":t,"ns":t.astype("int64"),"seg":0,"mopen":x,"mhigh":x+.2,"mlow":x-.2,"mclose":x+.05,
          "bopen":x-.02,"bhigh":x+.18,"blow":x-.22,"bclose":x+.03,"aopen":x+.02,"ahigh":x+.22,"alow":x-.18,"aclose":x+.07})
        b=m.make_bars(d,1)
        events,candles=m.event_study(d,b,1,[("M1-L08-P0001",20,27,"deadbeef")])
        self.assertEqual(len(events),4)
        self.assertEqual(sum(r["phase"]=="pre" for r in candles),5)
        self.assertEqual(sum(r["phase"]=="pattern" for r in candles),8)
        self.assertEqual(sum(r["phase"]=="post" for r in candles),20)

    def test_paa_signature_has_expected_size(self):
        n=16; x=2000+np.cumsum(np.sin(np.arange(n)*.4)+.1)
        a=pd.DataFrame({"open":x-.2,"high":x+.5,"low":x-.5,"close":x})
        sig=m.motif_signature(a)
        self.assertIsNotNone(sig)
        self.assertEqual(len(sig),24)

if __name__=="__main__": unittest.main()

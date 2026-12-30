import importlib.util
import pathlib
import sys
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("motif_stop",ROOT/"scripts/path_b/run_motif_structure_stop.py")
mod=importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name]=mod
SPEC.loader.exec_module(mod)

class MotifStructureStopTests(unittest.TestCase):
    def test_inverse_shape_is_not_same_motif(self):
        import numpy as np
        a=np.array([1.0,1.3,1.8,1.4,2.1,2.4,2.0,2.8])
        self.assertLess(mod.corr_with_score(a, -a), mod.discovery.CORR_THRESHOLD)

    def test_reversed_shape_is_not_same_motif(self):
        import numpy as np
        a=np.array([1.0,1.3,1.8,1.4,2.1,2.4,2.0,2.8])
        self.assertLess(mod.corr_with_score(a, a[::-1]), mod.discovery.CORR_THRESHOLD)

    def test_long_uses_actual_low_of_completed_shape(self):
        self.assertEqual(mod.shape_stop_anchor(2300.5,2312.0,"LONG"),2300.5)
    def test_short_uses_actual_high_of_completed_shape(self):
        self.assertEqual(mod.shape_stop_anchor(2300.5,2312.0,"SHORT"),2312.0)
    def test_rejects_bad_envelope(self):
        with self.assertRaises(ValueError):
            mod.shape_stop_anchor(2313.0,2312.0,"LONG")
    def test_rejects_unknown_direction(self):
        with self.assertRaises(ValueError):
            mod.shape_stop_anchor(2300.0,2312.0,"FLAT")

if __name__=="__main__":
    unittest.main(verbosity=2)

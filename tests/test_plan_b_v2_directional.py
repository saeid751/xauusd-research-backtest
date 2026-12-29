import importlib.util
import pathlib
import unittest
import pandas as pd

ROOT=pathlib.Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("plan_b_v2_directional",ROOT/"scripts/path_b/plan_b_v2_directional.py")
mod=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(mod)

class DirectionalTests(unittest.TestCase):
    def test_candidate_grid_is_unique_and_directional(self):
        specs=mod.candidate_specs()
        ids=[x["candidate_id"] for x in specs]
        self.assertEqual(len(ids),126)
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual({x["direction"] for x in specs},{"LONG","SHORT"})

    def test_direction_subset_never_leaks_opposite_side(self):
        e=pd.DataFrame({"direction":["LONG","SHORT","LONG"],"event":[1,2,3]})
        self.assertEqual(mod.direction_subset(e,"LONG").event.tolist(),[1,3])
        self.assertEqual(mod.direction_subset(e,"SHORT").event.tolist(),[2])

    def test_invalid_direction_rejected(self):
        with self.assertRaises(ValueError):
            mod.direction_subset(pd.DataFrame({"direction":["LONG"]}),"BOTH")

if __name__=="__main__": unittest.main()

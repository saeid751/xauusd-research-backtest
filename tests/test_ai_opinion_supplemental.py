import unittest
from scripts.path_a.run_ai_opinion_supplemental import FAMILIES, self_test

class OpinionSupplementalTests(unittest.TestCase):
    def test_registered_universe_is_frozen(self):
        self.assertEqual(len(FAMILIES), 11)
        self.assertEqual(len(set(FAMILIES)), 11)

    def test_causal_prefix_and_input_contracts(self):
        # Includes prefix-invariance, duplicate-index rejection and signal-domain checks.
        self_test()

if __name__ == "__main__":
    unittest.main()

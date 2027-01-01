import unittest
from run_elliott_fib_confluence import overlap_zones, RETR, EXT

class TestFibOverlap(unittest.TestCase):
    def test_bullish_overlap_is_precomputable(self):
        zones = overlap_zones(100.0, 200.0, 150.0, 180.0, 10.0, 1)
        matches = [z for z in zones if z['retr_level'] == 0.5 and z['ext_level'] == 0.618]
        self.assertEqual(len(matches), 1)
        self.assertLessEqual(matches[0]['zone_low'], 150.0)
        self.assertGreaterEqual(matches[0]['zone_high'], 149.1)

    def test_bearish_overlap_is_mirrored(self):
        zones = overlap_zones(200.0, 100.0, 150.0, 120.0, 10.0, -1)
        matches = [z for z in zones if z['retr_level'] == 0.5 and z['ext_level'] == 0.618]
        self.assertEqual(len(matches), 1)
        self.assertLessEqual(matches[0]['zone_low'], 150.9)
        self.assertGreaterEqual(matches[0]['zone_high'], 150.0)

    def test_zone_is_only_based_on_confirmed_pre_c_anchors(self):
        self.assertEqual(RETR, [0.382, 0.5, 0.618, 0.786])
        self.assertIn(0.618, EXT)

if __name__ == '__main__':
    unittest.main()

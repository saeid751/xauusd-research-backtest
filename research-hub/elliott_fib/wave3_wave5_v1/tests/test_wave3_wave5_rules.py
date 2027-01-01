import unittest
from rules import wave3_target, wave5_target, wave5_combined_target, target_r_from_entry, overlap_zone

class TestWave3Wave5Rules(unittest.TestCase):
    def test_wave3_extension_from_w2_end(self):
        self.assertAlmostEqual(wave3_target(2000, 1, 100, 1.618), 2161.8)
        self.assertAlmostEqual(wave3_target(2000, -1, 100, 2.0), 1800.0)

    def test_wave5_uses_wave1_not_wave3_length(self):
        self.assertAlmostEqual(wave5_target(2100, 1, 80, 1.0), 2180.0)
        self.assertAlmostEqual(wave5_target(2100, -1, 80, 0.618), 2050.56)

    def test_wave5_combined_projection(self):
        self.assertAlmostEqual(wave5_combined_target(2100, 1, 80, 160), 2248.32)

    def test_target_must_be_ahead_of_entry(self):
        self.assertAlmostEqual(target_r_from_entry(101, 99, 105, 1), 2.0)
        self.assertAlmostEqual(target_r_from_entry(99, 101, 95, -1), 2.0)
        self.assertIsNone(target_r_from_entry(106, 99, 105, 1))
        self.assertIsNone(target_r_from_entry(94, 101, 95, -1))
        self.assertIsNone(target_r_from_entry(100, 101, 105, 1))

    def test_overlap_requires_intersection(self):
        self.assertEqual(overlap_zone(100, 101, 1), (100, 101))
        self.assertIsNone(overlap_zone(100, 103, 1))

if __name__ == "__main__":
    unittest.main(verbosity=2)

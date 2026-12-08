import unittest

from research.ict_sweep_mss_fvg_march_2026 import run_sequence


def sequence_fixture():
    n = 32
    ts = [i * 60000 for i in range(n)]
    o = [100.0] * n
    h = [100.5] * n
    l = [99.5] * n
    c = [100.0] * n
    # Sell-side sweep -> bullish MSS -> bullish FVG -> midpoint retest -> 2R.
    o[20], h[20], l[20], c[20] = 100.0, 100.2, 99.05, 100.1
    o[21], h[21], l[21], c[21] = 100.1, 100.8, 100.0, 100.6
    o[22], h[22], l[22], c[22] = 100.2, 100.3, 100.0, 100.2
    o[23], h[23], l[23], c[23] = 100.2, 100.4, 100.1, 100.3
    o[24], h[24], l[24], c[24] = 101.0, 101.2, 100.9, 101.1
    o[25], h[25], l[25], c[25] = 101.0, 101.2, 100.3, 100.8
    o[26], h[26], l[26], c[26] = 100.8, 110.0, 100.7, 109.5
    d = {"timestamp": ts}
    for key, vals in (("open",o),("high",h),("low",l),("close",c)):
        d["bid_"+key] = vals
        d["ask_"+key] = [v + 0.2 for v in vals]
    return d


class SweepMSSFVGTests(unittest.TestCase):
    def test_full_sequence_enters_only_after_fvg_retest(self):
        result = run_sequence(sequence_fixture())
        self.assertEqual(result["summary"]["trades"], 1)
        t = result["trades"][0]
        self.assertGreater(t["mss_ts"], t["sweep_ts"])
        self.assertGreater(t["fvg_ts"], t["mss_ts"])
        self.assertGreater(t["entry_ts"], t["fvg_ts"])
        self.assertEqual(t["exit_reason"], "TP")

    def test_sequence_is_invalidated_by_missing_minute(self):
        d = sequence_fixture()
        for i in range(24, len(d["timestamp"])):
            d["timestamp"][i] += 120000
        result = run_sequence(d)
        self.assertEqual(result["summary"]["trades"], 0)


if __name__ == "__main__":
    unittest.main()

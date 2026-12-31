import unittest
from g4_execution_v3 import Signal, simulate_trade


def bar(bo=100, bh=102, bl=98, bc=100, ao=100.2, ah=102.2, al=98.2, ac=100.2):
    return {"bid_open":bo,"bid_high":bh,"bid_low":bl,"bid_close":bc,
            "ask_open":ao,"ask_high":ah,"ask_low":al,"ask_close":ac}


class G4V3Tests(unittest.TestCase):
    def sig(self, side="long", stop=99, target=103, expiry=2):
        return Signal("evt", 0, side, stop, target, expiry)

    def test_long_target_gap_at_open_precedes_later_stop(self):
        bars=[bar(),bar(bo=104,bh=105,bl=98,bc=99,ao=104.2,ah=105.2,al=98.2,ac=99.2)]
        out=simulate_trade(bars,self.sig())
        self.assertEqual(out["reason"],"target_gap_open")
        self.assertEqual(out["exit"],104)

    def test_short_target_gap_at_open_precedes_later_stop(self):
        bars=[bar(),bar(bo=96,bh=102,bl=95,bc=101,ao=96.2,ah=102.2,al=95.2,ac=101.2)]
        out=simulate_trade(bars,self.sig("short",101,97))
        self.assertEqual(out["reason"],"target_gap_open")
        self.assertEqual(out["exit"],96.2)

    def test_long_stop_gap_at_open(self):
        out=simulate_trade([bar(),bar(bo=97,bh=100,bl=96,bc=98,ao=97.2,ah=100.2,al=96.2,ac=98.2)],self.sig(),stop_slippage_ticks=2,tick_size=.1)
        self.assertEqual(out["reason"],"stop_gap_open")
        self.assertAlmostEqual(out["exit"],96.8)

    def test_short_stop_gap_at_open(self):
        out=simulate_trade([bar(),bar(bo=102,bh=103,bl=100,bc=102,ao=102.2,ah=103.2,al=100.2,ac=102.2)],self.sig("short",101,97),stop_slippage_ticks=1,tick_size=.1)
        self.assertEqual(out["reason"],"stop_gap_open")
        self.assertAlmostEqual(out["exit"],102.3)

    def test_intrabar_both_touched_defaults_stop_first(self):
        out=simulate_trade([bar(),bar(bo=100,bh=104,bl=98,bc=101,ao=100.2,ah=104.2,al=98.2,ac=101.2)],self.sig())
        self.assertEqual(out["reason"],"stop_both_touched")
        self.assertEqual(out["pnl_r"],-1)

    def test_open_already_at_target_is_not_ambiguous(self):
        out=simulate_trade([bar(),bar(bo=103,bh=104,bl=102,bc=103,ao=103.2,ah=104.2,al=102.2,ac=103.2)],self.sig())
        self.assertEqual(out["reason"],"target_gap_open")

    def test_short_quote_side(self):
        out=simulate_trade([bar(),bar(bo=100,bh=100.5,bl=96,bc=97,ao=100.2,ah=100.7,al=96.2,ac=97.2)],self.sig("short",101,97))
        self.assertEqual(out["entry_quote_side"],"bid")
        self.assertEqual(out["exit_quote_side"],"ask")
        self.assertEqual(out["reason"],"target")

    def test_crossed_quote_rejected(self):
        bad=bar()
        bad["ask_open"]=99
        with self.assertRaises(ValueError):
            simulate_trade([bar(),bad],self.sig())

    def test_invalid_ohlc_rejected(self):
        bad=bar()
        bad["bid_low"]=101
        with self.assertRaises(ValueError):
            simulate_trade([bar(),bad],self.sig())

    def test_next_bar_entry_and_expiry(self):
        quiet=bar(bo=100,bh=101,bl=99.5,bc=100,ao=100.2,ah=101.2,al=99.7,ac=100.2)
        out=simulate_trade([bar(),quiet,bar(bo=100,bh=104,bl=99.5,bc=103,ao=100.2,ah=104.2,al=99.7,ac=103.2)],self.sig(expiry=2))
        self.assertEqual(out["entry_bar"],1)
        self.assertEqual(out["exit_bar"],2)


if __name__ == "__main__":
    unittest.main()

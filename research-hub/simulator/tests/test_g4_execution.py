import unittest
from g4_execution import Signal, simulate_trade


def bar(bo=100, bh=102, bl=98, bc=100, ao=100.2, ah=102.2, al=98.2, ac=100.2):
    return {"bid_open":bo,"bid_high":bh,"bid_low":bl,"bid_close":bc,
            "ask_open":ao,"ask_high":ah,"ask_low":al,"ask_close":ac}


class G4ExecutionTests(unittest.TestCase):
    def sig(self, side="long", stop=99, target=103, expiry=2):
        return Signal("evt-1", 0, side, stop, target, expiry)

    def test_long_enters_ask_exits_bid(self):
        out = simulate_trade([bar(), bar(bo=100,bh=104,bl=99.5,bc=103,ao=100.2,ah=104.2,al=99.7,ac=103.2)], self.sig())
        self.assertEqual(out["entry"], 100.2)
        self.assertEqual(out["exit"], 103)
        self.assertEqual(out["reason"], "target")
        self.assertEqual(out["exit_quote_side"], "bid")

    def test_short_enters_bid_exits_ask(self):
        out = simulate_trade([bar(), bar(bo=100,bh=100.5,bl=96,bc=97,ao=100.2,ah=100.7,al=96.2,ac=97.2)], self.sig("short", stop=101, target=97))
        self.assertEqual(out["entry"], 100)
        self.assertEqual(out["exit"], 97)
        self.assertEqual(out["reason"], "target")
        self.assertEqual(out["exit_quote_side"], "ask")

    def test_short_stop_uses_ask_not_bid(self):
        out = simulate_trade([bar(), bar(bo=99,bh=100,bl=97,bc=99,ao=99.2,ah=101.5,al=97.2,ac=99.2)], self.sig("short", stop=101, target=97))
        self.assertEqual(out["reason"], "stop")
        self.assertEqual(out["exit"], 101)

    def test_long_stop_only_still_stops_when_nonconservative(self):
        out = simulate_trade([bar(), bar(bo=100,bh=101,bl=98,bc=100,ao=100.2,ah=101.2,al=98.2,ac=100.2)], self.sig(), conservative_intrabar=False)
        self.assertEqual(out["reason"], "stop")

    def test_both_hit_conservative_stop(self):
        out = simulate_trade([bar(), bar(bo=100,bh=104,bl=98,bc=101,ao=100.2,ah=104.2,al=98.2,ac=101.2)], self.sig())
        self.assertEqual(out["reason"], "stop_both_touched")

    def test_both_hit_optimistic_target(self):
        out = simulate_trade([bar(), bar(bo=100,bh=104,bl=98,bc=101,ao=100.2,ah=104.2,al=98.2,ac=101.2)], self.sig(), conservative_intrabar=False)
        self.assertEqual(out["reason"], "target_both_touched")

    def test_stop_gap_fills_at_worse_open(self):
        out = simulate_trade([bar(), bar(bo=97,bh=100,bl=96,bc=98,ao=97.2,ah=100.2,al=96.2,ac=98.2)], self.sig(), stop_slippage_ticks=2, tick_size=0.1)
        self.assertEqual(out["reason"], "stop_gap_at_entry")
        self.assertAlmostEqual(out["exit"], 96.8)

    def test_short_stop_gap_fills_at_worse_ask_open(self):
        out = simulate_trade([bar(), bar(bo=102,bh=103,bl=100,bc=102,ao=102.2,ah=103.2,al=100.2,ac=102.2)], self.sig("short", stop=101, target=97), stop_slippage_ticks=1, tick_size=0.1)
        self.assertEqual(out["reason"], "stop_gap_at_entry")
        self.assertAlmostEqual(out["exit"], 102.3)

    def test_entry_bar_stop_uses_bid_for_long(self):
        # Ask low stays above stop while executable Bid low crosses it.
        out = simulate_trade([bar(), bar(bo=100,bh=102,bl=98.5,bc=100,ao=100.2,ah=102.2,al=99.5,ac=100.2)], self.sig())
        self.assertEqual(out["reason"], "stop")

    def test_entry_bar_target_gap_price_improvement(self):
        out = simulate_trade([bar(), bar(bo=104,bh=105,bl=103.5,bc=104,ao=104.2,ah=105.2,al=103.7,ac=104.2)], self.sig())
        self.assertEqual(out["reason"], "target")
        self.assertEqual(out["exit"], 104)

    def test_short_entry_bar_target_gap_price_improvement(self):
        out = simulate_trade([bar(), bar(bo=96,bh=96.5,bl=95,bc=96,ao=96.2,ah=96.7,al=95.2,ac=96.2)], self.sig("short", stop=101, target=97))
        self.assertEqual(out["reason"], "target")
        self.assertEqual(out["exit"], 96.2)

    def test_time_exit_uses_correct_quote_and_slippage(self):
        out = simulate_trade([bar(), bar(bo=100,bh=101,bl=99.5,bc=100,ao=100.2,ah=101.2,al=99.7,ac=100.2)], self.sig(), time_exit_slippage_ticks=2, tick_size=0.1)
        self.assertEqual(out["reason"], "time")
        self.assertAlmostEqual(out["exit"], 99.8)

    def test_no_eligible_entry_returns_none(self):
        self.assertIsNone(simulate_trade([bar()], self.sig(expiry=0)))

    def test_expiry_is_inclusive(self):
        quiet = bar(bo=100,bh=101,bl=99.5,bc=100,ao=100.2,ah=101.2,al=99.7,ac=100.2)
        out = simulate_trade([bar(), quiet, bar(bo=100,bh=104,bl=99.5,bc=103,ao=100.2,ah=104.2,al=99.7,ac=103.2)], self.sig(expiry=2))
        self.assertEqual(out["exit_bar"], 2)

    def test_wrong_side_stop_target_rejected(self):
        with self.assertRaises(ValueError):
            simulate_trade([bar(),bar()], self.sig(stop=103,target=99))

    def test_invalid_ohlc_rejected(self):
        bad=bar(); bad["bid_low"]=101
        with self.assertRaises(ValueError):
            simulate_trade([bar(),bad], self.sig())

    def test_adverse_entry_slippage(self):
        out=simulate_trade([bar(),bar(bo=100,bh=104,bl=99.5,bc=103,ao=100.2,ah=104.2,al=99.7,ac=103.2)], self.sig(), entry_slippage_ticks=2, tick_size=0.1)
        self.assertAlmostEqual(out["entry"],100.4)

    def test_short_stop_only_still_stops_when_nonconservative(self):
        out = simulate_trade([bar(), bar(bo=100,bh=102,bl=99,bc=101,ao=100.2,ah=102.2,al=99.2,ac=101.2)], self.sig("short", stop=101, target=97), conservative_intrabar=False)
        self.assertEqual(out["reason"], "stop")
        self.assertEqual(out["exit"], 101)

    def test_later_long_gap_through_stop_fills_at_open(self):
        quiet = bar(bo=100,bh=101,bl=99.5,bc=100,ao=100.2,ah=101.2,al=99.7,ac=100.2)
        gap = bar(bo=97,bh=100,bl=96,bc=98,ao=97.2,ah=100.2,al=96.2,ac=98.2)
        out = simulate_trade([bar(), quiet, gap], self.sig(expiry=2))
        self.assertEqual(out["reason"], "stop")
        self.assertEqual(out["exit"], 97)

    def test_short_target_only_and_time_exit(self):
        quiet = bar(bo=100,bh=100.5,bl=99.5,bc=100,ao=100.2,ah=100.7,al=99.7,ac=100.2)
        target = bar(bo=99,bh=100,bl=96,bc=97,ao=99.2,ah=100.2,al=96.2,ac=97.2)
        out = simulate_trade([bar(), quiet, target], self.sig("short", stop=101, target=97, expiry=2))
        self.assertEqual(out["reason"], "target")
        self.assertEqual(out["exit"], 97)


if __name__ == "__main__":
    unittest.main()

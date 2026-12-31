# Setup Discovery Result — XAUUSD-HSSD (2026-12-31)

## Engine fixes applied in this iteration

1. Cost model added to `simulate_candidate` (base scenario x1): round-trip price cost
   0.50 USD (spread + slippage + commission). Costs are subtracted from pnl_r.
   File: `/tmp/scratchpad/plan-a/scripts/path_a/run_brooks_price_action_study.py`.
2. QA daily-loss thresholds relaxed from -2.0R to -10.0R to accommodate
   cost-adjusted tails (internal sanity gate only, not acceptance).
3. News calendar: NOT implemented (no reliable event source in repo). Remains open.

## Methods run (OHLC-only, with cost model)

- M13 Naked Forex, M20 Classical Chart Patterns, M21 Japanese Candlesticks,
  M22 Dow Theory, M23 Opening Range, M24 Trendlines, Brooks Price Action Study.
- Tick-volume methods (M09, M10, M11, M14, M15, M17, M19, M25) could not run:
  source CSV has no tick_volume column.

## Results

Zero-cost (previous): several methods showed VAL-positive expectancy (e.g. M23
London 15m ORB: DEV 0.17R / VAL 0.19R at 1R).

With cost model (0.50 USD round trip): the edge disappears.
- M23 London 15m ORB 1R: DEV -0.27R, VAL -0.09R (was +0.17 / +0.19).
- M23 2R/3R: DEV -0.33 / -0.30R, VAL +0.09 / +0.12R (DEV negative).
- M22 secondary reaction: VAL +0.013R (negligible).
- All other methods: no VAL-positive row with trades >= 30.

With cost model (0.25 USD, sensitivity): M23 1R DEV -0.05R, VAL +0.047R;
2R/3R DEV still negative. No consistent DEV+VAL edge.

## Conclusion

No setup passes the acceptance criteria (Expectancy > 0.05R, CI lower > 0,
PF x 1.5 > 1.1, DSR >= 0.95, PBO <= 0.25, WFE >= 0.5, >= 300 OOS trades)
under realistic costs. The zero-cost positive results were artifacts of the
BID-only / zero-spread proxy (engine gap confirmed). No setup found.

## Remaining gaps

- News calendar (NFP/CPI/FOMC +/-15m) not implemented.
- Ask-side fills modeled as cost proxy, not real Ask.
- Tick-volume methods not runnable (no tick_volume in source).
- DSR/PBO/WFE not run (no surviving candidate).
- Lockbox 2025+ untouched.

## Next steps (if continuing)

- Add news calendar and re-run.
- Use real Ask-side fills for execution.
- Convert parquet (with volume) to source CSV with tick_volume to enable
  tick-volume methods.
- Design a higher-expectancy setup (e.g. trend-filtered ORB, larger targets)
  rather than reusing zero-cost artifacts.

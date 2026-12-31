# Discovery Summary — HSSD Setup Discovery Failure Mission

Date: 2026-12-31

## Independent hypothesis screen

- Run: 9 causal families x 4 timeframes (M1, M5, M15, H1) x 3 horizons (5, 10, 20).
- Data: 2016-2024 BID M1, 108 months, 3,949,356 rows after dedup.
- Candidates: 276. Flags (>=100 DEV events, positive DEV mean): 64.
- Families: 23.
- VAL sign agreement among flagged: 29/64 (45%).
- Median abs DEV mean: 2.47e-5 price-return units.
- Median abs VAL mean: 1.53e-5 price-return units.
- Bars: M1 DEV 3,071,126 / VAL 878,230; M5 DEV 614,159 / VAL 175,637;
  M15 DEV 204,664 / VAL 58,538; H1 DEV 51,099 / VAL 14,627.

## Conclusion

Discovery rules are too permissive: 64 flags on tiny, overlapping, non-independent
events with no multiple-testing correction. No candidate shows consistent
positive signed return across DEV and VAL.

## Evidence

- /tmp/scratchpad/hssd_results/screen/independent_hypothesis_results.csv
- /tmp/scratchpad/hssd_results/screen/screen_flags_not_strategy_approval.csv
- /tmp/scratchpad/hssd_results/screen/timeframe_split_coverage.csv
- /tmp/scratchpad/hssd_results/screen/audit.json

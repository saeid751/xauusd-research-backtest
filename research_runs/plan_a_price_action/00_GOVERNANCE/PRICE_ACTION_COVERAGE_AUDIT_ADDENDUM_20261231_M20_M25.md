# Price Action Coverage Addendum — M20 to M25 (2026-12-31)

## Current scope and counts

This addendum supersedes the M01–M12 scope summary where later methods have been added. It does not claim that every proprietary discretionary variant in the market has been exhaustively reproduced.

- Method catalog now extends through M24.
- M01–M21 have been included in the latest global correction: 231 family/target hypotheses.
- M22 adds 9 family/target hypotheses; M23 adds 36; M24 adds 6; M25 adds 18 adjacent VSA hypotheses. EXP0010 is running with 300 total family/target hypotheses.
- M25 adds 18 VSA-adjacent hypotheses and has completed: 3,744 trades, 1/18 descriptive flags, 0/18 Holm/RW, DSR max 0.0384, no rolling-origin candidate. Its tick_volume field is broker activity, not consolidated traded volume.
- M09's native 70-tick Volman experiment adds 21 hypotheses when completed, but uses a separate Dukascopy feed and must be clearly separated from LiteFinance broker-equivalence claims.
- No 2025+ lockbox data has been used.

## M20–M24 independent results

| ID | Family | Evidence | Current verdict |
|---|---|---|---|
| M20 | Western chart patterns: H&S, triangles, flags/pennants, rectangles | 11,504 signals; 1,493 trades; zero QA violations; 0/12 Holm-eligible/significant; one rolling fold selected and failed next-year | NOT_APPROVED |
| M21 | Japanese candlesticks: hammer, shooting star, morning/evening star, harami, piercing/dark cloud | 29,854 signals; 5,425 trades; zero QA violations; 0/24 Holm-eligible/significant; PBO 0.7341; one selected fold failed next-year | NOT_APPROVED |
| M22 | Dow-inspired single-instrument swing structure | 2,465 signals; 885 trades; zero QA violations; 0/9 Holm-eligible/significant; no rolling-origin candidate | NOT_APPROVED; not strict Dow Theory |
| M23 | London/NY opening range: 15/30/60 minutes, breakout and failed-break reversal | 8,296 signals; 24,642 trades; zero QA violations; 8/36 descriptive flags; 0/36 Holm/RW; DSR max 0.4664; PBO 0.0714; London 60m ORB 3R exploratory only | NOT_APPROVED |
| M24 | Trendline bounce and break/retest | 39,020 signals; 15,158 trades; zero QA violations; 4/6 descriptive DEV flags; 0/6 Holm/RW; DSR max 0.6059; PBO 0.4087; 5/5 rolling folds selected break/retest 2R but only 3/5 positive after 0.05R stress | EXPLORATORY_ONLY / NOT_APPROVED |
| M25 | Tom Williams-style VSA (adjacent) | 10,076 signals; 3,744 trades; zero QA violations; 1/18 descriptive DEV flags; 0/18 Holm/RW; DSR max 0.0384; no rolling-origin candidate | NOT_APPROVED |

## Global statistics currently available

The last completed global run at the time of this addendum is EXP0009, M01–M24, 282 hypotheses; EXP0010 is the pending 300-hypothesis update including M25:
- 0/231 Holm-significant.
- Romano–Wolf retains only YTC trend-pullback 2R/3R.
- DSR max 0.9473, below 0.95.
- CSCV PBO 0.4286.
- Five rolling-origin folds selected 5/5, but only 3/5 next-year gross results and 2/5 after 0.05R stress were positive.

This global result does not include M25. EXP0010 is configured to include the 18 M25 variants (300 total family/target hypotheses); do not describe EXP0009 as the final all-method correction.

## Coverage taxonomy

### Named or recognizable price-action schools / frameworks
- Al Brooks (M01)
- Lance Beggs / YTC (M03)
- Mack / PATs (M04)
- ICT / SMC (M05)
- Wyckoff (M06)
- Nial Fuller-style PA (M08)
- Bob Volman (M09; native 70-tick full study pending)
- The Strat (M12)
- Joe Ross (M14)
- Naked Forex / Nekritin-Peters (M15)
- James16 / candlestick-focused PA (M16)
- DIBS (M17)
- Turtle Soup (M18)
- Sam Seiden-style supply/demand zones (M19)
- Dow-inspired swing structure (M22; classical cross-average confirmation unavailable)

### Standalone pattern or strategy families
- Classical candle patterns (M02)
- Pivot/rolling support-resistance and break-retest (M07)
- Western chart patterns (M20)
- Japanese candlestick pattern suite (M21)
- Session opening range / initial balance (M23)
- Trendline bounce and break/retest (M24)

### Adjacent frameworks, not counted as pure price-action schools
- VPA / tick-volume price response (M10): broker tick activity, not consolidated traded volume.
- Market Profile / TPO (M11): OHLC-derived TPO proxy, not true volume-at-price.
- Naked Price Action (M13): a cross-cutting chart-reading approach, not a separate standalone method.

## Remaining fidelity gaps / not claimed complete

1. Native Volman 70-tick full-history run (M09) is still running on Dukascopy data; results cannot be called LiteFinance-native.
2. M23 needs a successful full-data run with the M1-specific signal-close validator; do not use earlier failed-run outputs.
3. VSA (Tom Williams) is not separately reproduced as a native volume-spread method. M10 is a broader tick-activity/price-response proxy, not full VSA.
4. True Market Profile volume-at-price, order-flow footprint, time-and-sales/tape reading and DOM/liquidity data are not present in the current LiteFinance M1 archive. These remain outside the validated scope unless an appropriate source is acquired.
5. Wyckoff volume/effort-result confirmation is not reproduced in the M06 price-only proxy. M25 VSA tests a separate six-pattern tick-volume proxy, but does not establish real traded-volume confirmation.
6. Elliott Wave, Harmonic patterns and Fibonacci systems are intentionally not counted as price-action schools; they are separate wave/ratio-based technical-analysis frameworks.
7. Discretionary chart-reading systems cannot be exhaustively reduced to a single deterministic rule set. Every proxy is explicitly labelled and cannot inherit a source author's discretionary edge.

## Decision rule

No family advances to combinations or is called profitable merely because its mean R or PF is positive. It must first pass its own frozen contract, minimum sample, Holm/Romano–Wolf, DSR/PBO, rolling-origin and later broker-realistic Ask/cost/news validation. The untouched lockbox remains last.

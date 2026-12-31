# Price Action Method Catalog — Plan A

Scope: LiteFinance MT5 XAUUSD_l only. A coded proxy is not claimed to reproduce a discretionary method in full.

Harmonic patterns and Elliott Wave are explicitly out of scope: they are separate technical-analysis frameworks, not counted as price-action schools.

## Verified method inventory (2026-12-31)
- 24 independently registered method contracts: M01–M12 and M14–M25.
- M13 is a cross-cutting Naked/Classical PA execution style, not a separate school or independent test ID.
- Of the 24 contracts, 21 are core price-action methods; M10 (VPA), M11 (Auction/Market Profile) and M25 (VSA) are adjacent volume/auction frameworks and are not pure price action.
- The 321 global tests are unique family/target hypotheses, not 321 methods: 294 method family/target tests across the 24 registered methods, plus 6 benchmark-control hypotheses (`mean_reversion_z2` and `volatility_expansion`, three targets each), plus 21 additional M09 external 70-tick hypotheses.

## Execution-cost correction (user-confirmed)
- Swap is 0 for this research, as explicitly clarified by the user.
- Spread is NOT zero. The archived M1 source has a populated `spread` field in 188/188 monthly files: 5,517,635 numeric rows; 5,390,008 positive and 127,627 zero. Median 27 points; p95 62 points; max 3,776,000 points.
- Historical spread values are point counts. Do not convert to price until the exact MT5 `XAUUSD_l` `SYMBOL_POINT` is verified. Outlier values require row-level review; do not clamp/drop/winsorize them.
- All earlier BID-only zero-spread proxy results are gross/provisional baselines, not broker-net results. Re-run each frozen method/variant with timestamp-aligned historical spread and correct Bid/Ask-side execution after symbol-point verification. Keep swap at zero; verify commission/account terms separately.

## Research architecture
- One immutable source archive and one validated M1 dataset per batch.
- DEV 2016–2022 is discovery; VAL 2023–2024 is a frozen descriptive holdout; 2025+ is untouched lockbox.
- Every method has separate method ID, rules, code, tests, results and verdict. Combinations get new IDs and preserve parent references.
- Event screens are triage only. Portfolio execution tests use confirmed structural stops, next-observed M1 entries and shared risk controls.
- Positive averages do not establish profitability. Latest global correction (M01–M25 plus M09 external 70-tick) covers 321 unique family/target hypotheses: 0/321 Holm-significant; Romano–Wolf retains only YTC trend-pullback 2R/3R; DSR max 0.9351; CSCV PBO 0.3770. Five rolling-origin folds selected candidates 5/5, but only 3/5 next-year gross results and 2/5 after 0.05R stress were positive. No setup is approved. Full parameter-level nested walk-forward and calibrated cost/news robustness remain required.

## Coverage matrix

| Method / school | ID | Tested families | Status and qualification |
|---|---|---|---|
| Al Brooks | M01 | H1/H2, L1/L2, double top/bottom, failed breakout, range-edge reversal, trend breakout, wedge/three-push | EXP0001 and corrected EXP0002 portfolio runs; provisional only |
| Classical candle PA | M02 | Engulfing, inside-bar breakout | Independent event screen; OHLC rule proxies |
| Lance Beggs / YTC | M03 | Trend pullback, EMA test and resumption | Event screen; simplified proxy, not full YTC discretionary process |
| Mack / PATs | M04 | Second-entry continuation | Event screen; countertrend-close count is a proxy, not exact PATs counting |
| ICT / SMC | M05 | Liquidity sweep, FVG, displacement FVG, order-block retest, CHoCH | Independent proxies; not validation of the entire framework |
| Wyckoff | M06 | Spring/upthrust after low-efficiency range | Range-only proxy; no volume/effort-result confirmation |
| Support/resistance PA | M07 | Market-structure break, break-and-retest | Mechanical rolling/pivot-level proxies |
| Nial Fuller-style PA | M08 | Pin bar, fakey, engulfing | Selected candle setups; not complete reproduction |
| Bob Volman | M09 | Seven entry setups: DD, FB, SB, BB, RB, IRB, ARB; Tipping Point is trade management, not an entry setup | EXP0005 completed: 108 months, 420,194,663 quotes, 6,001,629 gap-reset 70-tick bars, 56,667 trades; all 21 DEV and VAL family/target means negative; 0/21 Holm and 0 Romano–Wolf; no rolling-origin candidate; external Dukascopy, not LiteFinance XAUUSD_l; NOT_APPROVED |
| Volume Price Analysis (adjacent, not pure PA) | M10 | Five tick-activity/price-response hypotheses: effort-result, low-volume pullback, climax reversal, absorption, divergence | EXP0001 completed: 4,228 trades, zero execution-QA violations, 0/15 Holm-significant; broker tick activity only; NOT_APPROVED. See per-method result review. |
| Auction / Market Profile (adjacent, not pure PA) | M11 | TPO, value area, POC, auction acceptance/rejection | EXP0001 completed with M1 OHLC-range TPO proxy: 2,851 trades, 0/12 Holm-significant, NOT_APPROVED; not volume profile and not tick-path exact. |
| The Strat (Rob Smith) | M12 | 2-1-2 continuation/reversal, 3-1-2, 1-2-2 RevStrat | Four bar-sequence proxies completed in PA-PA-BATCH-EXP0004; no Holm-significant result; full timeframe continuity not reproduced |
| Naked/classical PA | M13 | Price-only swing, rejection, compression/expansion | Cross-cutting approach, not an independent school; avoid duplicate counting |
| Joe Ross / Law of Charts | M14 | 1-2-3 breakout, Ross Hook | EXP0001 completed provisionally; EXP0002 TTE/Ledge completed; TTE negative, Ledge under-sampled; no accepted setup |
| Naked Forex (Nekritin/Peters) | M15 | Seven setups: Wammies/Moolahs, Kangaroo Tail, Big Shadow, Last Kiss, Trendy Kangaroo, Bend Trade, Belt | EXP0001 six setups completed; EXP0002 Belt completed with 2 signals and 0 fills; insufficient sample, no accepted result |
| James16 community PA | M16 | Pinbar with location/round-number confluence, outside bar, inside-bar breakout, DBHLC/DBLHC | EXP0001 completed provisionally; no accepted setup; community method is discretionary, proxy only |
| DIBS (Peter Crowns) | M17 | Hourly inside-bar breakout relative to 06:00 GMT open | EXP0001 completed provisionally; DIBS 2R/3R positive DEV but weak/negative VAL, 0 Holm/RW; no accepted setup |
| Turtle Soup / Turtle Soup Plus One | M18 | 20-session breakout failure and delayed reversal entry | EXP0001 completed provisionally; 0 Holm/Romano–Wolf survivors; very small trade sample; New York session-day proxy with M1 trigger execution |
| Classical supply/demand (Sam Seiden-style zones) | M19 | Base/departure, fresh-zone first retest, demand and supply | EXP0001 completed; 306 executions across six variants; all DEV variants under 300 trades; 0 Holm/RW survivors; NOT_APPROVED; deterministic proxy, not discretionary replication |
| Classical Western chart patterns | M20 | Head-and-shoulders/inverse, triangles, flags/pennants, rectangles | EXP0001 completed: 1,493 trades, 0/12 Holm-eligible/significant, no RW survivors; only 1/5 rolling folds selected and it failed next-year test; NOT_APPROVED |

## Expanded 23-family event screen
Original families: market structure break, liquidity sweep reversal, trend pullback, mean-reversion z-score benchmark, geometric FVG, volatility expansion benchmark, engulfing, inside-bar breakout, order-block retest.

Added families: Nial Fuller-style pin bar and fakey, Wyckoff spring/upthrust proxy, YTC trend-pullback proxy, Mack/PATs second-entry proxy, support/resistance break-retest, displacement-qualified FVG, SMC CHoCH proxy, Bob Volman First Break M1 proxy and Tipping Point M1 proxy, plus The Strat 2-1-2 continuation/reversal, 3-1-2 and 1-2-2 RevStrat proxies.

These families overlap and are correlated. Mean-reversion z-score and volatility-expansion are benchmark hypotheses, not named PA schools. The event screen is not a portfolio backtest and its simple DEV flags are not statistical acceptance.

## Data constraints and non-claims
- Current input is BID OHLC plus a historical spread-points column. Swap=0 is user-confirmed; spread is variable and is not zero. Existing backtests used a zero-spread proxy and are not broker-net results. Exact `XAUUSD_l` `SYMBOL_POINT` and Ask-side execution reconstruction remain unverified.
- The event screen has no SL/TP path, costs or daily risk controls. Portfolio batches remain provisional and lack calibrated costs and news exclusions. First-pass DEV moving-block bootstrap/Holm and five annual family/target rolling-origin folds have been completed; Full parameter-level nested walk-forward, calibrated execution-cost/news robustness, full equity-curve WFE and lockbox validation remain outstanding. Global 117-hypothesis diagnostics include approximate DSR and CSCV PBO.
- Wyckoff volume/effort-result confirmation and true volume-at-price Market Profile remain unverified. M10 VPA has been tested using broker tick-activity counts only; M11 is TPO built from OHLC ranges, not volume profile.
- No method is approved as profitable.

| Japanese Candlestick / Nison-style | M21 | Hammer, shooting star, morning/evening star, harami, piercing line, dark-cloud cover | EXP0001 completed: 5,425 trades; 0/24 Holm-eligible/significant; 0 RW; CSCV PBO 0.7341; 1/5 rolling folds selected and failed next-year; NOT_APPROVED |

| Dow Theory (single-instrument adaptation) | M22 | Primary swing continuation, secondary reaction entry, confirmed swing reversal | EXP0001 completed: 885 trades; 0/9 Holm-eligible/significant; no rolling-origin candidate; NOT_APPROVED; cannot apply classical cross-average confirmation |
| Opening Range Breakout / Initial Balance | M23 | London/NY 15/30/60-minute ORB and failed-break reversal | EXP0001 completed: 24,642 trades; 8/36 descriptive flags; 0/36 Holm/RW; DSR max 0.4664; PBO 0.0714; London 60m ORB 3R exploratory only; NOT_APPROVED |

| Trendline trading | M24 | Three-confirmed-pivot trendline bounce and break/retest | EXP0001 completed: 15,158 trades; 4/6 descriptive DEV flags; 0/6 Holm/RW; DSR max 0.6059; PBO 0.4087; break/retest 2R exploratory only; NOT_APPROVED |

| Volume Spread Analysis (Tom Williams-style; adjacent) | M25 | No Demand, No Supply, Stopping Volume, Buying Climax, Upthrust, Spring | EXP0001 completed: 3,744 trades; 1/18 descriptive DEV flag; 0/18 Holm/RW; DSR max 0.0384; no rolling-origin candidate; NOT_APPROVED; broker tick activity only |

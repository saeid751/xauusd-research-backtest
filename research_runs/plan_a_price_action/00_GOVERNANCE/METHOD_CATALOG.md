# Price Action Method Catalog — Plan A

Scope: LiteFinance MT5 XAUUSD_l only. A coded proxy is not claimed to reproduce a discretionary method in full.

Harmonic patterns and Elliott Wave are explicitly out of scope: they are separate technical-analysis frameworks, not counted as price-action schools.

## Research architecture
- One immutable source archive and one validated M1 dataset per batch.
- DEV 2016–2022 is discovery; VAL 2023–2024 is a frozen descriptive holdout; 2025+ is untouched lockbox.
- Every method has separate method ID, rules, code, tests, results and verdict. Combinations get new IDs and preserve parent references.
- Event screens are triage only. Portfolio execution tests use confirmed structural stops, next-observed M1 entries and shared risk controls.
- Positive averages do not establish profitability. First-pass DEV moving-block bootstrap/Holm and five annual family/target rolling-origin folds have been completed; Romano–Wolf, full nested parameter-level walk-forward and calibrated cost/news robustness remain required.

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
| Bob Volman | M09 | Seven entry setups: DD, FB, SB, BB, RB, IRB, ARB; Tipping Point is trade management, not an entry setup | Existing M1 proxies are low fidelity; one-day Dukascopy 70-tick data pilot passed (external feed, not LiteFinance); monthly gap/carry pilot in progress |
| Volume Price Analysis (adjacent, not pure PA) | M10 | Five tick-activity/price-response hypotheses: effort-result, low-volume pullback, climax reversal, absorption, divergence | EXP0001 completed: 4,228 trades, zero execution-QA violations, 0/15 Holm-significant; broker tick activity only; NOT_APPROVED. See per-method result review. |
| Auction / Market Profile (adjacent, not pure PA) | M11 | TPO, value area, POC, auction acceptance/rejection | EXP0001 completed with M1 OHLC-range TPO proxy: 2,851 trades, 0/12 Holm-significant, NOT_APPROVED; not volume profile and not tick-path exact. |
| The Strat (Rob Smith) | M12 | 2-1-2 continuation/reversal, 3-1-2, 1-2-2 RevStrat | Four bar-sequence proxies are being tested in PA-PA-BATCH-EXP0004; full timeframe continuity not reproduced |
| Naked/classical PA | M13 | Price-only swing, rejection, compression/expansion | Cross-cutting approach, not an independent school; avoid duplicate counting |

## Expanded 23-family event screen
Original families: market structure break, liquidity sweep reversal, trend pullback, mean-reversion z-score benchmark, geometric FVG, volatility expansion benchmark, engulfing, inside-bar breakout, order-block retest.

Added families: Nial Fuller-style pin bar and fakey, Wyckoff spring/upthrust proxy, YTC trend-pullback proxy, Mack/PATs second-entry proxy, support/resistance break-retest, displacement-qualified FVG, SMC CHoCH proxy, Bob Volman First Break M1 proxy and Tipping Point M1 proxy, plus The Strat 2-1-2 continuation/reversal, 3-1-2 and 1-2-2 RevStrat proxies.

These families overlap and are correlated. Mean-reversion z-score and volatility-expansion are benchmark hypotheses, not named PA schools. The event screen is not a portfolio backtest and its simple DEV flags are not statistical acceptance.

## Data constraints and non-claims
- Current input is BID OHLC. Brooks used a zero-spread proxy based on the user's stated broker setting; this is not independent Ask verification.
- The event screen has no SL/TP path, costs or daily risk controls. Portfolio batches remain provisional and lack calibrated costs and news exclusions. First-pass DEV moving-block bootstrap/Holm and five annual family/target rolling-origin folds have been completed; Romano–Wolf stepdown, full nested parameter-level walk-forward, DSR/PBO/full equity-curve WFE and lockbox validation remain outstanding.
- Wyckoff volume confirmation, VPA and Market Profile remain blocked pending source-volume verification.
- No method is approved as profitable.

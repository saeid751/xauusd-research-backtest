# Plan A Price Action — Coverage Audit REV2
Date: 2026-12-31
Repository: `saeid751/xauusd-research-backtest`
Branch: `research/plan-a-independent-hypothesis-tests-20261230`
Instrument: LiteFinance MT5 `XAUUSD_l`
This revision supersedes older method-count and execution-cost statements in earlier coverage notes where they conflict.

## 1. Reconciled inventory — authoritative count

A full recursive tree audit found **24 independent method-contract files**:
- M01–M12 (12 methods)
- M14–M25 (12 methods)
- **M13 is not an independent method**: it is the cross-cutting Naked/Classical PA execution style and must not be counted twice.
- **21 core price-action methods**: M01–M09, M12, M14–M24.
- **3 adjacent frameworks, not pure price action**: M10 Volume Price Analysis, M11 Auction/Market Profile, M25 Volume Spread Analysis.
- This is the count in the current registered repository catalogue, not a claim that every price-action method published worldwide has been exhaustively enumerated. Elliott Wave and Harmonic methods are excluded by the project's taxonomy.

There are **321 unique family/target statistical hypotheses**, not 321 methods:
- 294 family/target tests across the 24 registered method contracts (M01–M12 and M14–M25).
- 6 non-method benchmark-control hypotheses: `mean_reversion_z2` and `volatility_expansion`, each at 1R/2R/3R.
- 21 additional M09 Bob Volman external 70-tick hypotheses.
- The latest 321-hypothesis global correction completed successfully in workflow [52872116924](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872116924), artifact `18290842988`; the prior inference was reproduced, with 0/321 Holm-significant.

## 2. Method-by-method test coverage

Every one of the 24 independent method contracts has at least one saved experiment/result review. "Tested" below means the registered coded rule/proxy was executed; it does **not** imply a faithful reproduction of discretionary trading or broker-net validation.

| ID | Method | Saved test coverage and evidence | Current result / qualification |
|---|---|---|---|
| M01 | Al Brooks | EXP0001 and corrected EXP0002; 7 families, 21 family/target/split variants, 22,062 trades | Corrected regime test completed; H1/H2 3R descriptive positive but high VAL drawdown; not approved |
| M02 | Classical candle PA | Engulfing and inside-bar breakout; 6 family/target variants | Engulfing negative in VAL; inside-bar only weakly positive in some VAL targets; no stable edge |
| M03 | Lance Beggs / YTC | Trend-pullback proxy; 3 targets | Strongest global statistical candidate; VAL means only +0.016R/+0.035R at 2R/3R; fails global DSR/PBO and cost stress; not approved |
| M04 | Mack / PATs | Second-entry proxy; 3 targets | DEV positive, VAL near-flat/weak (+0.022R at 2R/3R); not approved |
| M05 | ICT / SMC | Liquidity sweep, FVG, displacement-FVG, OB retest, CHoCH proxies | Mixed family results; some FVG VAL observations positive, but no global statistical approval; proxies are not full ICT/SMC replication |
| M06 | Wyckoff | Spring/upthrust OHLC proxy; 3 targets | VAL negative at all targets; volume/effort-result confirmation absent; partial proxy only |
| M07 | Support/resistance PA | Market-structure break and break/retest; 6 variants | Mostly negative/weak; no stable edge |
| M08 | Nial Fuller-style PA | Pin bar, fakey, engulfing proxies | Pin bar near-flat in VAL but negative DEV; fakey negative VAL; shared engulfing is not independent evidence |
| M09 | Bob Volman | M1 proxy studies plus full 70-tick EXP0005, 7 setups × 3 targets | External Dukascopy study: 56,667 trades; all 21 DEV and VAL means negative; 0/21 Holm and Romano–Wolf; not LiteFinance-native |
| M10 | Volume Price Analysis (adjacent) | 5 tick-activity hypotheses, 15 family/target tests, 4,228 trades | 0/15 Holm; tick_volume only; not consolidated traded volume; not approved |
| M11 | Auction / Market Profile (adjacent) | 4 TPO families, 12 DEV tests, 2,851 trades | 0/12 Holm; OHLC-range TPO proxy, not native volume-at-price; not approved |
| M12 | The Strat | 4 bar-sequence proxies, 12 family/target variants | 0 Holm survivors; OHLC proxy, not full timeframe-continuity method; not approved |
| M14 | Joe Ross | 1-2-3 breakout and Ross Hook; separate TTE/Ledge EXP0002 | No accepted setup; TTE negative; Ledge underpowered. The 0/36 Holm/Romano–Wolf result belongs to the combined M14–M16 corrected-inference universe, not M14 alone |
| M15 | Naked Forex | Six primary setups plus separate Belt test | Primary setups did not establish inferential edge; Belt produced only 2 signals and 0 fills; underpowered |
| M16 | James16 | Four candle/confluence families, 12 tests | No eligible DEV sample and no Holm significance; discretionary method represented by proxies |
| M17 | DIBS | Hourly inside-bar breakout; 3 targets in combined M17–M18 study | DEV positive at 2R/3R but VAL weak/negative; 0 global Holm/RW; not approved |
| M18 | Turtle Soup / Plus One | 20-session breakout failure and delayed reversal in combined M17–M18 study | Extremely small samples (4/1 and 12/4 DEV/VAL examples); insufficient for profitability inference |
| M19 | Supply/demand | Base/departure and first-retest demand/supply; 6 hypotheses, 306 executions | All DEV variants below 300 trades; no Holm/RW survivors; not approved |
| M20 | Classical Western chart patterns | H&S/inverse, triangles, flags/pennants, rectangles; 12 tests, 1,493 trades | No inferentially eligible candidate; no Holm/RW survivor; rolling-origin candidate failed next year |
| M21 | Japanese candlesticks | 8 families, 24 tests, 5,425 trades | 0/24 eligible/ Holm-significant; no rolling-origin stability; not approved |
| M22 | Dow Theory adaptation | 3 families, 9 tests, 885 trades | 0/9 eligible/ Holm-significant; single-instrument adaptation cannot provide classical cross-average confirmation |
| M23 | Opening Range / Initial Balance | London/NY 15/30/60-minute ORB and failed-break variants; 36 tests, 24,642 trades | 8/36 descriptive flags, 0/36 Holm/RW; London 60m ORB 3R exploratory only; not approved |
| M24 | Trendlines | Pivot trendline bounce and break/retest; 6 tests, 15,158 trades | 4/6 descriptive flags, 0/6 Holm/RW; PBO 0.4087; exploratory only, not approved |
| M25 | VSA (adjacent) | 6 patterns, 18 tests, 3,744 trades | 1/18 simple DEV flag, 0/18 Holm/RW; tick-activity proxy only; not approved |

Result files remain separately stored under:
- `research_runs/plan_a_price_action/02_METHODS/Mxx_*/METHOD_CONTRACT.md`
- `research_runs/plan_a_price_action/03_METHOD_RESULTS/Mxx_*/`
Combined result folders are used only where explicitly registered (notably M17–M18); parent method IDs remain separate.

## 3. Global statistical result — 321 hypotheses

From the successful 321-hypothesis global review:
- 64/321 simple DEV descriptive flags (n≥300, mean R>0, PF>1).
- **0/321 Holm-adjusted significant** at p<0.05.
- Romano–Wolf retained only YTC trend-pullback 2R/3R, but these fail DSR/PBO and VAL cost-stress acceptance gates.
- Maximum DSR 0.9351 (<0.95); CSCV PBO 0.3770 (>0.25).
- Five rolling-origin folds selected candidates 5/5, but next-year gross results were positive only 3/5 and after 0.05R stress only 2/5.
- No setup is approved as profitable. 2025+ lockbox remains untouched.

## 4. Corrected execution-cost facts — user clarification

The user explicitly clarified: **swap = 0; spread is not zero**. This replaces the earlier incorrect interpretation that treated the user's zero-swap setting as a zero-spread setting.

Source audit of the immutable LiteFinance archive (workflow [52851497073](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52851497073), artifact `18282297127`):
- 188/188 monthly M1 CSVs audited; 5,517,635 numeric spread rows.
- 5,390,008 positive spread rows; 127,627 zero; no negative values.
- Median 27 points; p95 62 points; p99 92 points; maximum 3,776,000 points.
- MQL5 spread is stored as integer points. Exact MT5 `XAUUSD_l` `SYMBOL_POINT` is still unverified; do not convert points to price by guessing.
- Historical outliers must be classified with timestamp, OHLC and adjacent-bar context; do not clamp, drop, or winsorize source rows.
- Existing backtests used BID-only OHLC and a zero-spread proxy. They are gross/provisional baselines, **not broker-net results**. The 321-hypothesis correction is therefore a gross statistical screen, not a cost-calibrated trading verdict.
- Future replays must use the archived time-aligned spread field once `SYMBOL_POINT` is verified, apply correct buy/sell Bid/Ask sides, retain swap=0, and separately verify commission, slippage and latency. Do not claim independent Ask OHLC or intrabar Ask paths from the spread column alone.


## 4A. Point-size inference versus tick-level spread truth

- The user's 2026-12-20 LiteFinance XAUUSD_l page snapshot showed Sell 3657.36, Buy 3657.62, spread 26 points, 100 Oz per lot and point value USD 1.00. This implies $0.01 per point for that snapshot (0.26 / 26), consistent with the contract/point-value display. It is a strong working inference, not a direct MT5 `SYMBOL_POINT` export and not proof of historical constancy.
- Official MQL5 Book documentation explains that the spread stored in bar history may be the minimum spread within the bar; exact average/maximum spread requires real ticks. The M1 spread column cannot be treated as the exact entry/exit tick spread.
- Thus a 0.01-based M1 replay can be run as a labelled bar-spread sensitivity test, but it cannot be represented as exact broker-net. Exact cost validation requires LiteFinance historical Bid/Ask ticks (or another verified tick-level feed for this same broker/symbol).

## 5. Open work and hard blockers

1. Finish row-level audit of spread values >1,000 points using adjacent-bar context; classify anomalies without altering raw archive.
2. Obtain exact `SYMBOL_POINT`, `SYMBOL_DIGITS`, and contract/commission metadata for the actual MT5 symbol `XAUUSD_l`. Public generic `XAUUSD` specs are not sufficient proof for the suffixed symbol.
3. Build a timestamp-aligned spread-aware replay for each frozen method/target variant; keep each result separate and preserve all prior gross artifacts.
4. Recompute per-method metrics and the global multiple-testing correction on cost-aware results. Swap remains zero.
5. After cost-aware DEV/VAL review, complete full parameter-level nested walk-forward, sourced news exclusions, stability/ablation, and only then consider a separately authorized 2025+ lockbox evaluation.

## 6. No-repeat and preservation rules

- Reuse the existing pinned archive and prior artifacts; do not redownload if a valid artifact is already available.
- Never modify `01_ORIGINAL_ARCHIVE`; never tune on 2025+ lockbox.
- Keep independent method results separate; do not combine until each parent is frozen.
- Keep all work on this Plan A research branch. Do not merge to main.
- The 24-method inventory and 321-hypothesis count are the current registered baseline. Future additions must increment the catalogue and global trial count explicitly rather than silently changing the denominator.

## 7. Follow-up execution and test verification (2026-12-31)

- Plan A unit/regression suite after fixing the fixture that was failing to account for the added next-neighbor row: workflow [52871311327](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52871311327) completed **SUCCESS**; 46 tests ran. The previous failure was an incorrect test expectation (fixture added a positive tick-volume row but the expected count remained unchanged); the implementation was not weakened.
- Full 188-file source audit after adding neighboring-bar context: workflow [52871311255](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52871311255) completed **SUCCESS**; pinned archive SHA-256 matched; artifact `18290831857` contains the complete `SOURCE_VOLUME_AUDIT.json`, `MONTH_MANIFEST.csv`, and `SPREAD_OUTLIERS_OVER_1000_POINTS.csv`.
- The outlier export contains **4,033** rows with spread >1,000 points and now includes previous/next bar timestamp, OHLC and spread fields. Concentration by year: 2018=2,603; 2017=1,069; 2016=327; 2020=22; 2012=10; 2021=2.
- For 3,317/4,033 outliers with a prior row and 3,306/4,033 with a next row, the adjacent observation is exactly 60 seconds away. Among available adjacent rows, only 956/4,010 previous spreads and 973/4,017 next spreads are ≤100 points; many anomalies occur in clusters rather than as isolated single-row spikes.
- This establishes a material historical data anomaly, **not** that every such row is corrupt. No source row was changed, clamped, dropped or winsorized. Classification remains pending comparison with actual `XAUUSD_l` symbol metadata and a more granular session/time analysis.
- The point-size gate remains unresolved: no conversion of spread points into price has been made. The user-confirmed swap setting remains 0.

## 8. Exact MT5 point-size retrieval prepared

- Added `scripts/mt5/PlanA_Export_XAUUSD_l_SymbolSpec.mq5` and usage notes at `scripts/mt5/README_PlanA_SymbolSpec.md`.
- The script reads the exact terminal `SYMBOL_POINT`, `SYMBOL_DIGITS`, tick size/value, contract size and current spread metadata for the literal symbol `XAUUSD_l`; it writes a small CSV and does not trade or export account identifiers.
- The script has **not** been compiled or executed in a LiteFinance MT5 terminal in this environment. Until that output is available, spread-point conversion remains blocked; no assumed point size is used.

## 9. Spread outlier cluster diagnostics

The 4,033 >1,000-point rows are strongly clustered: 2,573 have both neighboring observed rows >1,000 points; 517 consecutive-time runs have at least two outlier minutes; the longest run is 480 minutes. UTC hours 01:00 and 23:00 account for 1,837 and 1,434 rows respectively, with the largest monthly concentrations in 2018-01 (690) and 2017-12 (374). This pattern could be session/rollover-related or a systematic export artifact; it is not classified. Do not remove or clamp rows. Compare with same-broker tick Bid/Ask history before using the series as execution spread.
## 10. Per-method fixed-spread snapshot result (all registered methods)

The fixed-spread sensitivity workflow [52872116924](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872116924), artifact `18291811739`, re-ran the **294 method family/target tests** (the 300 LiteFinance universe also contains 6 benchmark controls). M09's 21 external Dukascopy 70-tick hypotheses were excluded because they already use a separate Bid/Ask feed.

- Snapshot assumptions: 26 points (user's 2026-12-20 LiteFinance page snapshot) and 62 points (p95 of the archived M1 spread field, not a true tick-level p95); USD 1 per point per lot; 100 Oz contract; swap=0; one full spread per round trip.
- **26-point scenario:** 15 DEV variants had positive net mean, but all were below 300 DEV trades; 0/300 net simple flags and 0/300 net Holm-significant. 38 VAL variants were net-positive descriptively, but only 16 had at least 30 VAL trades. Median estimated spread cost: 0.308R per DEV trade and 0.210R per VAL trade.
- **62-point scenario:** 8 DEV variants had positive net mean, all below 300 trades; 0/300 net simple flags and 0/300 net Holm-significant. 15 VAL variants were net-positive descriptively, but only 2 had at least 30 VAL trades. Median estimated spread cost: 0.735R per DEV trade and 0.501R per VAL trade.
- No registered method has a cost-adjusted DEV candidate passing the minimum sample and net-PF gates in either snapshot scenario.

| Method | Method family/target tests | VAL net-positive variants with n≥30 at 26 points | Same at 62 points |
|---|---:|---:|---:|
| M01 Al Brooks | 21 | 0 | 0 |
| M02 Classical candle PA | 6 | 0 | 0 |
| M03 YTC / Lance Beggs | 6 | 0 | 0 |
| M04 Mack / PATs | 3 | 0 | 0 |
| M05 ICT / SMC | 15 | 0 | 0 |
| M06 Wyckoff | 3 | 0 | 0 |
| M07 Support/resistance PA | 6 | 0 | 0 |
| M08 Nial Fuller-style PA | 6 | 0 | 0 |
| M09 Bob Volman M1 proxy only | 6 | 0 | 0 |
| M10 VPA (adjacent) | 15 | 1 | 0 |
| M11 Auction/TPO (adjacent) | 12 | 3 | 0 |
| M12 The Strat | 12 | 0 | 0 |
| M14 Joe Ross | 12 | 3 | 2 |
| M15 Naked Forex | 39 | 1 | 0 |
| M16 James16 | 12 | 0 | 0 |
| M17 DIBS | 3 | 0 | 0 |
| M18 Turtle Soup | 6 | 0 | 0 |
| M19 Supply/demand | 6 | 0 | 0 |
| M20 Classical chart patterns | 12 | 0 | 0 |
| M21 Japanese candlesticks | 24 | 3 | 0 |
| M22 Dow Theory adaptation | 9 | 0 | 0 |
| M23 Opening Range / Initial Balance | 36 | 3 | 0 |
| M24 Trendlines | 6 | 0 | 0 |
| M25 VSA (adjacent) | 18 | 2 | 0 |
| **Total method tests** | **294** | **16** | **2** |

The VAL-positive counts are descriptive only, not approved candidates; all remaining VAL positives are under 30 trades. The 6 benchmark controls are not methods and are not included in this per-method table. These fixed-spread tests are not dynamic historical tick replays and do not include commission, slippage or latency. Exact entry/exit spread requires same-broker Bid/Ask ticks.

# Price Action Coverage Audit — 2026-12-31

## Purpose and scope

This audit reconciles the current Plan A branch against the request to test price-action methods separately, retain every result, and avoid mixing methods before independent testing.

Repository: `saeid751/xauusd-research-backtest`
Branch: `research/plan-a-independent-hypothesis-tests-20261230`
Audited branch HEAD before this record: `74db98f8302fba8d43b19e85abe5b3ee4d85f6f8`
Instrument/source: LiteFinance MT5 `XAUUSD_l`, M1 BID OHLC; DEV 2016–2022, VAL 2023–2024, 2025+ lockbox untouched.

## Verified completed core price-action coverage

The current catalog has 16 method IDs (M01–M16): 13 core price-action schools/frameworks (M01–M09, M12, M14–M16), two adjacent volume/auction frameworks (M10–M11), and M13 Naked/Classical PA as a cross-cutting approach rather than a separate school.

| ID | Method | Verified result record | Scope limitation |
|---|---|---|---|
| M01 | Al Brooks | Corrected EXP0002 portfolio run; 22,062 trades, 21 variants; QA 16/16 tests | Explicit OHLC proxy; BID-only zero-spread; not full discretionary replication |
| M02 | Classical candle PA | Per-method portfolio review under PA-PA-BATCH-EXP0002 | Engulfing/inside-bar proxies |
| M03 | Lance Beggs / YTC | Per-method portfolio review under PA-PA-BATCH-EXP0002 | Simplified trend-pullback proxy |
| M04 | Mack / PATs | Per-method portfolio review under PA-PA-BATCH-EXP0002 | Second-entry proxy; not exact discretionary counting |
| M05 | ICT / SMC | Per-method portfolio review under PA-PA-BATCH-EXP0002 | Liquidity sweep, FVG, displacement-FVG, OB retest and CHoCH proxies |
| M06 | Wyckoff | Per-method portfolio review under PA-PA-BATCH-EXP0002 | Spring/upthrust OHLC proxy; volume/effort-result confirmation omitted |
| M07 | Support/resistance PA | Per-method portfolio review under PA-PA-BATCH-EXP0002 | Mechanical pivot/rolling-level break-retest |
| M08 | Nial Fuller-style PA | Per-method portfolio review under PA-PA-BATCH-EXP0002 | Pin-bar/fakey/engulfing proxies |
| M09 | Bob Volman | M1 proxy batch; PA-M09-EXP0002/0003 acquisition pilots; PA-M09-EXP0004 seven-setup month smoke test; PA-M09-EXP0005 full history completed | Seven entry setups (DD/FB/SB/BB/RB/IRB/ARB); Tipping Point is trade management. EXP0005 completed 2016–2024 Dukascopy external-feed study: 420,194,663 quotes, 6,001,629 gap-reset 70-tick bars, 56,667 trades; all 21 DEV/VAL family-target means negative; 0 Holm/Romano–Wolf and no rolling-origin candidate; not LiteFinance-native. |
| M10 | Volume Price Analysis (adjacent, not pure PA) | PA-M10-EXP0001: five tick-activity hypotheses, 4,228 trades, 0/15 Holm-significant | tick_volume proxy only; real_volume excluded; NOT_APPROVED |
| M11 | Auction / Market Profile (adjacent, not pure PA) | PA-M11-EXP0001: four TPO families, 2,851 trades, 0/12 Holm-significant | M1 OHLC-range TPO approximation; not volume profile or native tick path |
| M12 | The Strat | PA-M12-EXP0001 per-method review | Four bar-sequence proxies; full timeframe continuity not reproduced |
| M14 | Joe Ross | PA-M14-EXP0001: 1-2-3 breakout and Ross Hook | 6 tests; 2 descriptive DEV flags; 0 Holm; Ross Hook underpowered |
| M15 | Naked Forex | PA-M15-EXP0001: six setups; PA-M15-EXP0002 Belt separate | EXP0001: 18 tests, no eligible DEV sample; Belt remains separate/in progress |
| M16 | James16 | PA-M16-EXP0001: four confluence/candle families | 12 tests; no eligible DEV sample; no Holm significance |

The original 23-family batch produced 155,847 trades across 138 family/target/split metric rows with zero independent trade-QA violations. The latest global review covers 153 registered family/target hypotheses: original 90 PA/Brooks + 15 M10 + 12 M11 + 36 M14–M16. M09 Dukascopy results remain separate because the feed differs from LiteFinance.

## Global validation result

Latest global statistics workflow: [52841062468](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52841062468), completed successfully. Artifact `18278527217`, SHA-256 `204b2857bab0aed04f37f628a647ec3c7b5abfe0016f7f613d8b760f6a2c38a0`.

- 153 family/target hypotheses; 44 simple DEV flags; 0/153 Holm-significant after enforcing n>=300 inference eligibility.
- Two Romano–Wolf survivors: YTC trend-pullback 2R/3R. Both fail the 0.05R VAL cost stress (-0.034R and -0.015R net mean).
- DSR: YTC 3R 0.9603; 2R 0.8628. DSR trial count 153 includes nine zero-trade hypotheses.
- CSCV PBO 0.3135 over 252 valid combinations; above the 0.25 gate.
- Five rolling-origin folds selected candidates in 5/5; selected candidates were positive in 3/5 next-year tests and after 0.05R stress in 3/5.
- No strategy is approved. DSR is an approximate daily-R statistic; WFE is a mean-R proxy; baseline execution remains BID-only and not broker-net validated.

## Not yet complete — genuine data or fidelity blockers

1. **Bob Volman:** one-day and monthly acquisition pilots passed; the seven-setup January smoke test had 636 trades but all 21 VAL family/target rows were negative and it used bars crossing inactivity gaps. Full 2016–2024 Dukascopy stream with >15-minute gap resets is running in EXP0005. It is an external feed, not LiteFinance-native.
2. **M10 VPA:** EXP0001 completed using tick_volume as broker quote activity only. No hypothesis survived Holm correction; real_volume remains excluded due extreme anomalies and unverified semantics.
3. **M11 Market Profile / Auction Market Theory:** TPO proxy EXP0001 completed with no Holm-significant result. Native volume-at-price/footprint profile remains untested because M1 OHLC cannot reconstruct true volume-at-price distributions.
4. **M14–M16 and M15 Belt:** Joe Ross/Naked Forex/James16 EXP0001 completed with 0/36 Holm-significant after the corrected small-sample gate. Naked Forex Belt is separate EXP0002 and running. M15 EXP0001 did not include Belt.
5. **Wyckoff and execution realism:** Wyckoff volume/effort-result confirmation remains a price-only proxy. Broker Ask-side validation, calibrated spread/commission/slippage/swap/latency, sourced NFP/CPI/FOMC exclusions, full parameter-level nested walk-forward, ablation/stability and a later lockbox evaluation remain outstanding.

## No-repeat / safety controls

- The user has now explicitly authorized research downloads. Dukascopy full-history download and the pinned LiteFinance archive are permitted for the registered experiments; do not incur paid data, purchase or external service costs.
- Avoid duplicate downloads and repeated runs; reuse artifacts whenever possible.
- Keep each method's contract, experiment parameters, tests, result review and verdict separate. Do not combine methods until their independent assessments are frozen.
- Do not change `01_ORIGINAL_ARCHIVE`, touch the 2025+ lockbox, or merge research changes into `main`.

## Reference sources used for scope classification

- Al Brooks' publisher/course descriptions separate trend, trading-range and reversal price action: https://www.brookstradingcourse.com/price-action-trading-books/ and https://www.wiley.com/en-us/p-9781118066515
- Bob Volman's source text identifies the 70-tick chart context and its dedicated setups: https://raw.githubusercontent.com/criticalinsight/moecapital.com/master/fx/%5BBob_Volman%5D_Forex_Price_Action_Scalping%28rasabourse.com%29.pdf
- Wyckoff Institute describes trend and price/volume analysis as core parts of the method: https://wyckoffstockmarketinstitute.com/Archives/Wyckoff-Method-Step1.pdf

## M10 VPA result update (2026-12-31)

- Source audit: 188/188 monthly files contain numeric tick_volume (5,517,635 rows; 5,517,606 positive; 29 zero).
- real_volume: 2,040,164 positive values; max 14,599,999,999,854. This field is excluded until source/unit semantics are independently verified.
- M10 EXP0001: 5 hypotheses, 15 family/target tests, 4,228 trades, zero execution-QA violations, 0/15 Holm-significant. Low-volume pullback VAL results are descriptive and contradict negative DEV results; no setup approved.
- Run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52835465342; artifact 18275527595; SHA-256 9e3389ef6eaa54c9fc3ac0aedf7ad6110e38844f11322c1a590ccc7f347622fc.
- Detailed review: `research_runs/plan_a_price_action/03_METHOD_RESULTS/M10_VOLUME_PRICE_ACTION/PA-M10-EXP0001/RESULTS_REVIEW.md`.

## M11 TPO Market Profile result update (2026-12-31)

- M11 EXP0001 tested four TPO families across 12 DEV family/target tests: 2,851 trades, zero execution QA violations, 0 simple DEV flags with n>=300 and 0/12 Holm-significant.
- Value-area acceptance breakout 3R: DEV n=196, mean +0.265R, PF 1.388, Holm p=0.335; VAL n=46, mean +0.478R/PF 1.759. Descriptive only, NOT_APPROVED.
- Run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52836926114; artifact 18276358862; SHA-256 93e3118253fe7930504d97118dba0c665cd9bb6e68a5ef5578115412468ff7df.
- TPO is a 30-minute, 0.10 USD, M1 OHLC-range approximation, not volume profile or native tick-path Market Profile.
- Detailed review: `research_runs/plan_a_price_action/03_METHOD_RESULTS/M11_AUCTION_MARKET_PROFILE/PA-M11-EXP0001/RESULTS_REVIEW.md`.

## Audit verdict

**M01–M08, M12 and M14–M16 core method families have independent provisional tests; M09 native-style 70-tick work and M15 Belt are still running. M10/M11 adjacent volume/auction studies are completed as proxies. Overall PA research is not complete.** The global 153-hypothesis review found no Holm-significant strategy and no setup is approved as profitable.


## Latest global update — M09 full 70-tick included (2026-12-31)

- M09 EXP0005 completed on Dukascopy external Bid/Ask: 108 months, 420,194,663 quote rows, 6,001,629 gap-reset 70-tick bars, 56,667 trades; all 21 DEV/VAL family-target means negative; 0/21 Holm and Romano–Wolf; no rolling-origin candidate. It is not LiteFinance XAUUSD_l. See the per-method M09 review.
- Global workflow [52870525966](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52870525966) completed successfully with exactly 321 unique family/target hypotheses (300 previous M01–M25 + 21 M09 70-tick).
- 64/321 simple DEV flags; 0/321 Holm significant; Romano–Wolf only YTC 2R/3R (p=0.0130/0.0025); DSR max 0.9351; CSCV PBO 0.3770; rolling-origin positive 3/5 gross and 2/5 after 0.05R stress.
- No profitable setup is approved. The two YTC survivors still fail DSR/PBO gates and the previously recorded VAL 0.05R stress. Historical spread cost replay remains blocked by unverified XAUUSD_l SYMBOL_POINT and the high-end spread anomaly tail.
- Full global review: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0011/GLOBAL_VALIDATION_REVIEW.md`.

# Price Action Coverage Audit — 2026-12-31

## Purpose and scope

This audit reconciles the current Plan A branch against the request to test price-action methods separately, retain every result, and avoid mixing methods before independent testing.

Repository: `saeid751/xauusd-research-backtest`
Branch: `research/plan-a-independent-hypothesis-tests-20261230`
Audited branch HEAD before this record: `74db98f8302fba8d43b19e85abe5b3ee4d85f6f8`
Instrument/source: LiteFinance MT5 `XAUUSD_l`, M1 BID OHLC; DEV 2016–2022, VAL 2023–2024, 2025+ lockbox untouched.

## Verified completed core price-action coverage

The current catalog has 12 method IDs (M01–M12), of which 10 are core price-action families or schools and two are adjacent volume-based frameworks explicitly excluded from the pure-PA count. M13 Naked/Classical PA is recorded as a cross-cutting approach, not an independent school, to avoid duplicate counting.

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
| M09 | Bob Volman | PA-PA-BATCH-EXP0003 M1 proxies; PA-M09-EXP0002 70-tick acquisition pilot | Correct taxonomy is seven entry setups (DD/FB/SB/BB/RB/IRB/ARB); Tipping Point is trade management. One-day Dukascopy tick pilot passed; external feed, not LiteFinance-native. Monthly gap/carry pilot pending. |
| M10 | Volume Price Analysis (adjacent, not pure PA) | PA-M10-EXP0001: five tick-activity hypotheses, 4,228 trades, 0/15 Holm-significant | tick_volume proxy only; real_volume excluded; NOT_APPROVED |
| M12 | The Strat | PA-M12-EXP0001 per-method review | Four bar-sequence proxies; full timeframe continuity not reproduced |

The completed batch universe is 23 families: 21 PA-related hypotheses plus two non-PA benchmark hypotheses. The 23-family portfolio run produced 155,847 trades across 138 family/target/split metric rows. Independent trade QA reported zero violations. The 90-hypothesis global review combines the 69 family/target variants from that batch with 21 Brooks variants.

## Global validation result

Latest verified global statistics workflow: [52800152684](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52800152684), completed successfully. Artifact: `18261996662`, SHA-256 `f385b099c302f0ac74bf8b8544c4e85eb68f789ae86bc4561301a1c714f7137b`.

- 90 family/target hypotheses; 39 simple DEV flags.
- Two survive first-pass one-sided moving-block bootstrap plus Holm correction: YTC trend-pullback 2R and 3R.
- Both fail the 0.05R VAL cost stress: net mean -0.034R and -0.015R respectively.
- Romano–Wolf stepdown also retains only YTC 2R/3R (p=0.0085/0.0015).
- Approximate DSR: 0.8991/0.9737; CSCV PBO 0.3373 over 252 valid combinations.
- Five rolling-origin folds selected a candidate in all five; selected candidates were positive in only three of five next-year tests.
- No candidate is approved as profitable. The reported DSR is a daily-R approximation, WFE is a mean-R proxy, and the zero-spread BID-only baseline is not broker-net validation.

## Not yet complete — genuine data or fidelity blockers

1. **Bob Volman native method:** the documented method is based on 70-tick chart context and includes multiple distinct setups (including First Break, Second Break and Tipping Point). M1 OHLC proxies are not equivalent. Exact reproduction requires a suitable tick feed and a new experiment.
2. **M10 VPA:** EXP0001 is now completed using the verified tick_volume field as broker-feed quote activity only. No hypothesis survived Holm correction; real_volume remains excluded due extreme anomalies and unverified semantics. See the M10 result review.
3. **M11 Market Profile / Auction Market Theory:** requires validated volume-at-price or tick observations. M1 OHLC cannot reconstruct POC/value-area distributions.
4. **Wyckoff volume confirmation:** the current spring/upthrust proxy does not implement volume/effort-result confirmation; it must remain labelled a price-only proxy.
5. **Execution realism and final validation:** independent ASK-side verification, calibrated historical spread/commission/slippage/swap/latency, sourced NFP/CPI/FOMC exclusions, full parameter-level nested walk-forward and a later lockbox evaluation remain outstanding.

## No-repeat / safety controls

- Do not re-run a full-data workflow that fetches the 79.3 MB source archive merely to reproduce an existing batch.
- The previous repeated archive transfers were recorded as an operational deviation. No additional raw archive or tick-data download is authorized by this audit.
- Use existing artifacts for analysis where possible. Any new heavy archive/tick-data transfer requires the user's explicit approval.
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

**Core OHLC-based PA coverage: completed provisionally for the registered 23-family universe. Overall PA research: not complete.** The outstanding methods and validations above are explicitly blocked by data fidelity or source-field verification, not silently treated as completed. No profitable setup has been established.

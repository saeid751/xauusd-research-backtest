# Plan A Price Action — Current Status

Updated: 2026-12-31 (authoritative inventory and spread-cost correction)

## Current authoritative status — supersedes older snapshots below
- Inventory: **24 independent method contracts** (M01–M12 and M14–M25); M13 is cross-cutting, not an independent method. 21 core PA methods + 3 adjacent volume/auction frameworks (M10, M11, M25).
- Global statistical universe: **321 unique family/target hypotheses**, not 321 methods (294 tests across 24 method contracts + 6 benchmark controls + 21 external M09 70-tick hypotheses).
- Full method-by-method audit: `PRICE_ACTION_COVERAGE_AUDIT_REV2_20261231.md`.
- Latest global workflow [52872116924](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872116924) **SUCCESS**; 321-hypothesis assertion passed. Results agree with [52870525966](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52870525966): 64/321 simple DEV flags; **0/321 Holm-significant**; Romano–Wolf only YTC 2R/3R, but neither passes DSR/PBO/VAL cost-stress gates; DSR max 0.9351; CSCV PBO 0.3770. No profitable setup approved.
- User clarification: **swap = 0; spread is not zero**. Historical source audit: 5,517,635 numeric spread rows, 5,390,008 positive and 127,627 zero; p50 27 points, p95 62, max 3,776,000. Exact `XAUUSD_l` `SYMBOL_POINT` remains unverified. Earlier zero-spread results are gross baselines, not broker-net results.
- Row-level outlier artifact: workflow [52871311255](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52871311255), artifact `18290831857`; 4,033 records above 1,000 points now include previous/next bar OHLC and spread. The high values cluster in 2016–2018; classification is still open.
- Regression fix commit `79b4f77fd9846c872892e087a0b59ed95337d` and spread-net inference test commit `b9e1f162de2589d2a63e9bd6b1eaf36c1014b1e0`: Plan A unit tests [52872065470](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872065470) **PASS** (46 tests); source spread/volume audit [52871311255](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52871311255) **PASS**, pinned archive hash verified.
- Fixed-spread sensitivity workflow [52872116924](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872116924), artifact `18291811739`: 300 LiteFinance hypotheses (294 method tests + 6 benchmark controls), tested at 26 and 62 points. Both scenarios: 0/300 DEV net simple flags and 0/300 net Holm-significant. 26 points: 15 DEV net-positive variants, all under 300 trades; 38 VAL net-positive variants, only 16 with n≥30. 62 points: 8 DEV net-positive variants, all under 300 trades; 15 VAL net-positive, only 2 with n≥30. No method has an accepted net DEV candidate.
- Next gate: exact MT5 `XAUUSD_l` `SYMBOL_POINT` confirmation and same-broker historical Bid/Ask tick data; classify spread anomalies; then replay each frozen method/target with true entry/exit spreads and swap=0. M1 `spread` is a bar field and may represent the minimum within the bar, so it cannot stand in for exact entry/exit tick spread. Commission/slippage/latency require verified values or labelled stress assumptions.
- Exact MT5 metadata export helper added: `scripts/mt5/PlanA_Export_XAUUSD_l_SymbolSpec.mq5`; usage: `scripts/mt5/README_PlanA_SymbolSpec.md`. It is not yet compiled/run in the user's terminal; the spread-aware replay is blocked only at this verified terminal metadata step plus anomaly classification.
- User's 2026-12-20 symbol-page snapshot implies 0.01 USD per point (3657.62−3657.36 = 0.26 for 26 points; 100 Oz and USD 1.00 point value corroborate). This is a strong working inference, not a direct terminal `SYMBOL_POINT` export or proof of historical constancy. Also, MQL5 bar-history spread may represent the minimum spread within a bar; exact execution costs require LiteFinance Bid/Ask ticks. M1 spread-only replays must be labelled proxies.
- A second identical global workflow invocation [52872124086](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872124086) also completed **SUCCESS**; it was triggered by both the workflow-file push path and the explicit trigger file. Removed the workflow file from its own push-path filter in commit `4f5289ac97d647d2213994fdb23760607020c21f` to prevent future self-triggered duplicates. The first run [52872116924](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872116924) and artifact `18291811739` remain the recorded result.
- Preserve raw archive and prior results; keep 2025+ lockbox untouched; do not merge to main.


Updated: 2026-12-30

## Latest consolidated status — 2026-12-31 (EXP0010, M01–M25)

- Latest global review: [GitHub Actions 52850952626](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52850952626), successful; artifact 18282551895, SHA-256 fbe2b8be064b3957466043fd278d2ebe3cda44d6242b9b9824112babef3b8464.
- 300 unique family/target hypotheses: 64 simple DEV flags; **0/300 Holm-significant**. Romano–Wolf retains only YTC trend-pullback 3R (p=0.0020) and 2R (p=0.0115). DSR maximum 0.9377 (<0.95); CSCV PBO 0.4127.
- Five rolling-origin folds selected candidates 5/5; next-year gross results positive in 3/5 and after 0.05R stress in only 2/5. Selected candidates were not stable across years. No profitable setup approved.
- M20: 1,493 trades; no inferential survivors. M21: 5,425 trades; no inferential survivors. M22: 885 trades; no eligible candidate. M23: 24,642 trades; 8/36 descriptive flags but 0/36 Holm/RW; London 60m ORB 3R exploratory only. M24: 15,158 trades; 4/6 descriptive flags but 0/6 Holm/RW; trendline break/retest 2R exploratory only. M25 VSA: 3,744 trades; 1/18 descriptive flag, 0/18 Holm/RW; no rolling-origin candidate.
- Historical spread audit is running: [GitHub Actions 52851497073](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52851497073). The archive has a spread column in all 188 months; official MQL5 semantics identify MqlRates.spread as points. Do not convert to price until XAUUSD_l SYMBOL_POINT is verified.
- M09 native Bob Volman 70-tick EXP0005 is still downloading/stream-building 108 months from Dukascopy: [GitHub Actions 52839483656](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52839483656). It is a separate feed and not LiteFinance-equivalent. It adds 21 hypotheses once complete.
- Next global correction after M09, if completed, will contain 321 hypotheses (300 + 21 Volman).
- 2025+ lockbox remains untouched. All changes remain on the independent Plan A branch; main is not merged.

## Latest coverage audit
- Full method-by-method coverage and outstanding blockers: `PRICE_ACTION_COVERAGE_AUDIT_20261231.md` (commit `c429e822cff23739d15488b2adaa1ebeb345f6b5`).
- Core OHLC-based PA coverage is complete provisionally across the registered 23-family universe; overall PA research is not complete because native Volman tick fidelity, volume-dependent methods and execution/lockbox validation remain outstanding.

## M10 VPA tick-activity experiment — completed provisionally
- Source audit workflow [52834981384](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52834981384) succeeded. All 188 monthly source files contain numeric tick_volume: 5,517,635 rows; 5,517,606 positive and 29 zero. The archive SHA-256 was verified against the pinned source.
- real_volume is excluded: 2,040,164 positive rows and an extreme max of 14,599,999,999,854; source/unit semantics remain unverified.
- M10 EXP0001 full-data workflow [52835465342](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52835465342) succeeded; artifact 18275527595, SHA-256 9e3389ef6eaa54c9fc3ac0aedf7ad6110e38844f11322c1a590ccc7f347622fc.
- 5 hypotheses, 15 family/target tests, 4,228 trades, zero execution QA violations; 3 simple DEV flags but 0/15 Holm-significant. Low-volume pullback 2R VAL mean +0.286R/PF 1.50 is only 49 holdout trades and is negative in DEV; descriptive only. No M10 setup approved.
- Full per-method review: `03_METHOD_RESULTS/M10_VOLUME_PRICE_ACTION/PA-M10-EXP0001/RESULTS_REVIEW.md`.

## M11 TPO Market Profile — completed provisionally
- Full-data workflow [52836926114](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52836926114) succeeded; artifact 18276358862, SHA-256 93e3118253fe7930504d97118dba0c665cd9bb6e68a5ef5578115412468ff7df.
- 2,344 TPO profiles, 105,661 complete 30-minute brackets, 4 independent families, 12 DEV family/target tests, 2,851 trades; zero execution QA violations.
- No family/target passed the DEV n>=300 screen; 0/12 survived Holm. Value-area acceptance breakout 3R is only a descriptive candidate (DEV n=196, Holm p=0.335; VAL n=46); NOT_APPROVED.
- This is a TPO OHLC-range approximation (0.10 USD rows, midnight-New-York session), not volume profile or native tick-path Market Profile. Full review: `03_METHOD_RESULTS/M11_AUCTION_MARKET_PROFILE/PA-M11-EXP0001/RESULTS_REVIEW.md`.
- Tick volume is broker quote activity, not consolidated traded volume. 2025+ lockbox remains untouched.

## Branch integrity
- Research work remains on `research/plan-a-independent-hypothesis-tests-20261230`.
- Main branch was verified restored to its pre-task SHA `ae21c49abf85327606b89d4079c7f22ad5f41112`; a transient default-branch file-creation commit was rolled back with an expected-SHA guard. No research changes remain on main.

## M01 Al Brooks-style method
- Method contract: `research_runs/plan_a_price_action/02_METHODS/M01_AL_BROOKS/METHOD_CONTRACT.md`.
- Engine: `scripts/path_a/run_brooks_price_action_study.py`.
- The engine is an explicit, testable approximation of selected Brooks concepts, not a complete reproduction of discretionary Brooks methodology.

### EXP0001 — initial v0.1 full-data run
- Workflow: [52780449357](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52780449357) — success.
- Artifact ID: `18253557748`; SHA-256: `d2b9b424fa1c0cd613afa0261085aa3494db49c83843c8db00f9a066f54f2d0e`.
- Code revision: `0823460107bef0f0604e74e03f7bf71042176179`.
- 108 M1 monthly files, 3,211,071 unique rows, 11 identical duplicates removed, 0 conflicting duplicate groups.
- 640,570 complete M5 bars, 131,964 signals across 7 families, 22,062 trades across 21 separate family/target/split portfolios.
- Execution-contract QA: 0 off-session entries, 0 stop/ATR violations, max 2 trades/day, daily realized minimum -2R, 0 overlapping positions per candidate, 0 split-boundary violations, 0 exits after 16:00 ET.
- 15/15 regression tests passed for the v0.1 run.
- Review: `research_runs/plan_a_price_action/03_METHOD_RESULTS/M01_AL_BROOKS/PA-M01-EXP0001/RESULTS_REVIEW.md`.
- Verdict: `PROVISIONAL_RESEARCH_ONLY — NOT_APPROVED`. H1/H2 3R had DEV mean +0.122R/PF 1.170 and VAL mean +0.137R/PF 1.191 (819/292 trades), but VAL max drawdown was 37R. No costs, news exclusion, ASK verification, multiple-testing correction or lockbox validation. These are not profitability claims.
- EXP0001's trading-range regime did not include the overlap condition in the method contract; its range-reversal results are not valid evidence for the corrected regime.

### EXP0002 — corrected v0.2 regime
- H1 range now requires both 10-bar directional efficiency <0.20 and 10-pair mean adjacent-H1 range Jaccard overlap >0.25.
- Exact regime definition and code audit fields are recorded in the method contract and engine.
- Code revision: `31c05d7383216ba46eb594f8c0bee8e100193ab8`.
- Unit-test workflow: [52781291929](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52781291929) — success, 16/16 tests passed.
- Full-data workflow: [52789728332](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52789728332) — success; artifact ID `18256004641`, SHA-256 `208ef52023936a20ea0fbcac0a85f35d7624615b40b55531e745818e43532c67`.
- Run code revision: `99d7965ceee7795351b1e5c7e41609ff2b1c5c46`; source archive SHA-256 verified by workflow against the pinned digest.
- 108 monthly files, 3,211,071 unique M1 rows, 11 identical cross-month duplicate rows removed; 640,570 M5 bars; 131,961 signals across 7 families; 22,062 trades (DEV 16,847; VAL 5,215) across 21 family/target variants (42 split-specific metric rows).
- 16/16 unit/regression tests passed before data download. Workflow completed all steps successfully.
- Independent trade-list QA: 22,062 rows checked; entry never precedes signal close; all entries inside allowed sessions; all stop distances 0.5–2.0 ATR; max two trades/day; minimum daily realized result -2R; zero overlapping positions; all exits by 16:00 ET and before split end. All checks passed.
- EXP0002 remains provisional/not approved. The run is BID-only with a zero-spread proxy; no news exclusion, commissions/slippage/swap, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox test.
- Selected VAL results: H1/H2 3R n=292, mean +0.137R, PF 1.191, max DD 37R; H1/H2 2R n=293, mean +0.034R, PF 1.052; double-top/bottom 1R n=138, mean +0.014R, PF 1.029; wedge 2R n=547, mean +0.026R, PF 1.039. Several other families/targets were negative in VAL. These are descriptive, uncorrected results, not profitability evidence.

## Expanded independent price-action screen — code and test status
- `scripts/path_a/run_independent_hypothesis_screen.py` now has 17 separately named event-study families: the original nine plus Nial Fuller-style pin bar/fakey, Wyckoff spring/upthrust proxy, YTC trend-pullback proxy, Mack/PATs second-entry proxy, support/resistance break-retest, displacement-qualified FVG and SMC CHoCH proxy.
- Added causal-prefix-invariance regression test; unit workflow [52790242108](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52790242108) — success.
- The expanded 17-family full-data event screen completed successfully; details are recorded below. Its outputs remain event-study triage, not portfolio results.
- Method coverage, approximations and data-blocked families are recorded in `METHOD_CATALOG.md`.

## Expanded 17-family event screen — completed
- Workflow: [52791087219](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52791087219) — success; artifact ID `18255844953`, artifact SHA-256 `5d6f920c6c04928bff85c8eef5b627315d0ccd110772657a04bc55150649f9d5`.
- Code revision: `d76ea352972029f62d514c5f42108e0ccac0aaba`; 108 source months, 3,211,071 unique rows, 11 identical duplicates removed, zero conflicting duplicates.
- 17 families × 4 timeframes × 3 horizons × 2 splits = 408 event-metric rows; 204 DEV screen rows; 54 DEV-only positive-mean flags under the simple >=100-event threshold.
- Higher-timeframe aggregation now retains only complete M1 buckets; no synthetic or forward-filled candles.
- Top descriptive VAL rows among DEV-flagged candidates included H1 CHoCH proxy (5-bar mean +0.000347), H1 displacement-FVG (5-bar +0.000216), H1 pin-bar (20-bar +0.000205), H1 engulfing (20-bar +0.000176), and H1 support/resistance retest (20-bar +0.000173). These are tiny overlapping event returns, not portfolio results or proof of an edge.
- This event screen has no SL/TP path, execution costs, intrabar ordering, multiple-testing correction or nested walk-forward. VAL remains descriptive only; no candidate is approved.
- Separate method contracts M02–M11 are stored under `research_runs/plan_a_price_action/02_METHODS/`. M10 VPA tick-activity proxy EXP0001 is completed provisionally with no Holm-significant result; M11 TPO proxy EXP0001 is completed provisionally with no Holm-significant result. See `00_GOVERNANCE/METHOD_CATALOG.md`.

## Portfolio-level batch — completed provisionally
- First full-data attempt: [52791716059](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52791716059) failed after the 75.6 MiB archive SHA-256 and 188-file extraction passed. Cause: direct script execution could not import the repository's scripts namespace. No result artifact was produced.
- Fixed the repository-root import path and added a direct CLI smoke test. The 17-family screen/portfolio unit suite passed after the fix.
- Successful retry: [52792153488](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488) — success; artifact ID `18258882884`, artifact SHA-256 `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`.
- 108 source months, 3,211,071 unique M1 rows, 11 identical duplicate rows removed, zero conflicting duplicate groups; 640,570 complete M5 bars; 1,054,813 eligible signals across 17 families.
- 123,990 trades across 102 family/target/split metric rows: DEV 96,175 and VAL 27,815.
- Independent QA passed all 123,990 rows: entry after signal close; allowed sessions only; stop 0.5–2.0 ATR; maximum two trades/day; daily realized loss no worse than -2R; zero overlapping positions; exits by 16:00 ET and before split end.
- The 17-family common execution contract uses confirmed M5 swing stops, next-observed M1 entries, 1R/2R/3R targets, 0.5% risk, one position per candidate, daily/session controls and stop-first same-M1 collision.
- Statistical review: 19/51 DEV variants passed the simple screen; 3/51 passed first-pass one-sided 5-day moving-block bootstrap with Holm correction (YTC proxy 2R/3R and Mack second-entry proxy 3R). Their VAL gross means were only +0.016R, +0.035R and +0.022R, PF 1.024/1.047/1.030; all became negative under a 0.05R-per-trade cost stress.
- ICT displacement-FVG had the strongest VAL descriptive means (+0.168R at 3R and +0.157R at 2R), but its DEV intervals include zero and it failed Holm correction. VAL was not used for selection.
- Result reviews: `03_METHOD_RESULTS/PA_BATCH/PA-PA-BATCH-EXP0001/RESULTS_REVIEW.md`, `PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`, and `PA-PA-BATCH-EXP0002/STATISTICAL_REVIEW.md`.
- Verdict: NOT_APPROVED. Gross results are not a profitability claim; no calibrated costs, news exclusion, Ask verification, Romano–Wolf stepdown, nested walk-forward, DSR/PBO/WFE or lockbox validation.

## Bob Volman M1 proxy extension — next batch
- Source review confirms Volman's book uses 70-tick chart context and seven entry setups: DD, FB, SB, BB, RB, IRB and ARB. Tipping Point is a trade-management technique, not an entry setup. The LiteFinance source is M1 OHLC, so exact broker-native 70-tick reconstruction is not possible. References: https://raw.githubusercontent.com/criticalinsight/moecapital.com/master/fx/%5BBob_Volman%5D_Forex_Price_Action_Scalping%28rasabourse.com%29.pdf and https://itsca-brokers.net/wp-content/uploads/2022/02/Bob-Volman-itsca-brokers-Forex-Price-Action-Scalping-an-in-depth-look-into-the-field-of-professional-scalping-2011.pdf.
- Added two explicitly labelled M1 proxies: First Break after impulse/pullback and a generic compression-break hypothesis historically labelled Tipping Point compression (not the book's Tipping Point exit technique). Contract: `02_METHODS/M09_BOB_VOLMAN/METHOD_CONTRACT.md`.
- New experiment `PA-PA-BATCH-EXP0003` completed successfully: workflow [52795443770](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52795443770), artifact ID `18260171949`, SHA-256 `41737aa890a69321774105983405ae938fb0261e32ca9a2abc96b75640cf4adc`. It adds two Bob Volman M1 proxies; original 17-family artifacts remain immutable.
- Full Volman 70-tick method remains under external-feed research; the one-day pilot passed, January monthly gap audit passed, and the 2016–2024 full archive is running in EXP0005. M10 VPA is an adjacent broker tick-activity framework, not actual market-wide traded volume.

## 19-family batch EXP0003 — completed provisionally
- Source archive SHA-256 verified; 108 months, 3,211,071 unique M1 rows, 11 identical duplicates removed, zero conflicting duplicate groups; 640,570 complete M5 bars.
- 19 families: 17 PA-related signal families plus two benchmark hypotheses (mean-reversion z-score and volatility expansion). Event screen: 456 metric rows (4 timeframes × 3 horizons × 2 splits). Portfolio screen: 114 metric rows and 124,627 trades (DEV 96,650; VAL 27,977).
- 1,058,861 eligible M5 signals with confirmed swing stops. All 124,627 trades passed independent QA: signal-before-entry, session, 0.5–2 ATR stop, max two/day, -2R daily limit, no overlap, 16:00 ET and split boundaries.
- Bob Volman First Break M1 proxy: 146 DEV and 52 VAL trades per target; Tipping Point M1 proxy: 13 DEV and 2 VAL trades per target. Both are under-sampled; the 70-tick method is not reproduced.
- Within-batch DEV-only statistics across 57 family/target hypotheses: 19 simple flags; only YTC trend-pullback 2R and 3R survive the first-pass Holm threshold. Their VAL gross mean R is +0.016 and +0.035, PF 1.024 and 1.047; both turn negative after 0.05R cost stress. Mack second-entry 3R no longer passes Holm after expanding the test universe to 57.
- ICT displacement-FVG remains the strongest descriptive VAL result but fails DEV Holm correction; do not select it based on VAL. Bob Volman Tipping Point has only two VAL trades per target and is not evidence.
- Artifact contains event screen, portfolio trades/metrics, QA audit and statistical review. Result is provisional and NOT_APPROVED.

## Global cross-method validation — completed provisionally
- Workflow [52796523844](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52796523844) downloaded the 19-family artifact and corrected Brooks EXP0002 artifact without another raw-data download; artifact ID `18260441303`, SHA-256 `8aed8c74490ea82e9ba003a9c625d10e44a9bba07b97d0e93eec5f2ff43cdceb`.
- Global universe: 78 family/target variants. 33 passed the simple DEV screen; only YTC trend-pullback 2R and 3R survived one-sided 5-business-day moving-block bootstrap + Holm correction (adjusted p=0.0390 each).
- YTC 2R/3R VAL mean R was only +0.016/+0.035 with PF 1.024/1.047; both turned negative after 0.05R-per-trade cost stress.
- Five DEV-only rolling-origin selection folds selected a candidate in 5/5 years, but the selected candidate was positive in only 3/5 next-year tests; the selected family switched from Wyckoff to double top/bottom, which failed in 2021 and 2022.
- WFE in the raw walk-forward output is a mean-R test/train ratio proxy, not a full equity-curve WFE.
- Full review: `03_METHOD_RESULTS/PA_GLOBAL/GLOBAL_RESULTS_REVIEW.md`.
- Verdict: NO APPROVED PROFITABLE SETUP. Further cost calibration, Ask verification, news exclusions, Romano–Wolf, full nested parameter walk-forward, DSR/PBO and lockbox validation remain outstanding.

## The Strat extension — completed 23-family batch
- M12 contract and four causal bar-sequence proxies are registered: 2-1-2 continuation, 2-1-2 reversal, 3-1-2 and 1-2-2 RevStrat. Full timeframe continuity and broadening-formation analysis are not reproduced.
- Method-level frozen experiment record: `02_METHODS/M12_THE_STRAT/experiments/PA-M12-EXP0001/EXPERIMENT.md` and `parameters.json`.
- Workflow [52797519367](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52797519367) completed successfully; artifact ID `18261635050`, SHA-256 `9c9a62334406cd931b5f0019c6a1ce08ebbe15102c86dc771f2d047f27822695`. It produced 552 event rows, 1,656 session rows and 155,847 trades across 23 families; trade QA reported zero violations.
- Source archive SHA-256 is pinned to `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`. M12 result: `03_METHOD_RESULTS/M12_THE_STRAT/PA-M12-EXP0001/RESULTS_REVIEW.md`. No The Strat proxy survives DEV Holm correction; the best VAL 3-1-2 result is not supported by DEV inference.
- Sources: https://www.thestrat-indicators.com/about and https://alaricsecurities.com/downloads/Alaric_Secuties_The_Strat_Fundamentals_%20Practical_Guide.pdf.
- Full 23-family report: `03_METHOD_RESULTS/PA-PA-BATCH-EXP0004/RESULTS_REVIEW.md`; statistical review: `03_METHOD_RESULTS/PA-PA-BATCH-EXP0004/STATISTICAL_REVIEW.md`.

## 23-family batch EXP0004 — completed provisionally
- 23 families (21 PA-related families plus two benchmark hypotheses): 552 event metrics, 138 portfolio metrics, 155,847 trades (DEV 121,247; VAL 34,600).
- Source: 108 monthly M1 files, 3,211,071 unique rows; 11 identical duplicates removed; zero conflicting duplicate groups; 640,570 complete M5 bars; 1,150,868 eligible M5 signals.
- All 155,847 trade rows passed independent QA: signal-before-entry, permitted sessions, stop 0.5–2 ATR, max two trades/day, daily loss no worse than -2R, zero overlapping positions, exit by 16:00 ET and before split end.
- Within-batch DEV-only review across 69 family/target hypotheses: 25 simple flags; only YTC trend-pullback 3R survived first-pass Holm (adjusted p=0.0345). Its VAL mean was +0.035R, PF 1.047 and net mean after 0.05R stress -0.015R.
- The Strat: 3-1-2 3R had VAL mean +0.126R/PF 1.175, but DEV mean +0.026R/PF 1.034 and did not survive multiple-testing correction. 2-1-2 reversal was negative in both splits. No Strat pattern is approved.
- Bob Volman proxies remain under-sampled: First Break 146 DEV/52 VAL trades per target; Tipping Point 13 DEV/2 VAL per target.
- Top ICT displacement-FVG VAL returns remain descriptive only; they did not pass DEV correction.
- Full artifact and QA evidence are retained in workflow [52797519367](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52797519367). NOT_APPROVED.

## Separate nine-family reference screen
- Workflow [52779567095](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52779567095) — success.
- Artifact ID `18254065046`; review: `research_runs/plan_a_independent_hypothesis_tests_20261230/NINE_FAMILY_SESSION_SCREEN_REVIEW.md`.
- 31/108 DEV-only positive-mean flags; 21/31 also positive in VAL descriptively. This is not a portfolio backtest and does not establish an edge.

## Operational deviation and transfer policy
- The 17-, 19- and 23-family full-data workflows each fetched the same pinned 79.3 MB source archive rather than reusing one prepared data artifact. This repeated transfer was unnecessary; I should have consolidated the batches and obtained separate approval before additional heavy transfers. The SHA-256 was identical each time and the original source data were not modified.
- The user explicitly authorized future downloads for this XAUUSD/price-action research project. Continue to pin source versions, verify SHA-256, reuse artifacts where possible and avoid duplicate transfers. This does not authorize paid purchases or destructive source-data changes.

## Common limitations
- Source is BID-only; the zero-spread proxy follows the user's stated broker setting but is not independent ASK verification.
- Scheduled NFP/CPI/FOMC ±15-minute exclusion is not applied.
- No calibrated commission, slippage, swap or latency model; no scheduled-news exclusion; no full parameter-level nested walk-forward or full equity-curve WFE. First-pass DEV moving-block bootstrap/Holm, common-block Romano–Wolf, daily-R DSR approximation, 10-block CSCV PBO and five annual rolling-origin family/target folds have been completed; 2025+ lockbox remains untouched.
- Keep Brooks, free discovery, path-aware discovery, YTC and all combinations in separate method/experiment folders.
- 2025+ lockbox remains untouched. Main branch remains at pre-task SHA `ae21c49abf85327606b89d4079c7f22ad5f41112`; no research changes remain on main.


## Per-method portfolio result files — PA-PA-BATCH-EXP0002
The successful 17-family portfolio artifact has separate method-level reviews committed under the matching method folders:
- M02 Classical candle PA: `03_METHOD_RESULTS/M02_CLASSICAL_CANDLE_PA/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- M03 Lance Beggs / YTC: `03_METHOD_RESULTS/M03_LANCE_BEGGS_YTC/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- M04 Mack / PATs: `03_METHOD_RESULTS/M04_MACK_PATS/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- M05 ICT / SMC: `03_METHOD_RESULTS/M05_ICT_SMC/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- M06 Wyckoff: `03_METHOD_RESULTS/M06_WYCKOFF/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- M07 Support/resistance: `03_METHOD_RESULTS/M07_SUPPORT_RESISTANCE/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- M08 Nial Fuller: `03_METHOD_RESULTS/M08_NIAL_FULLER/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- Combined batch: `03_METHOD_RESULTS/PA-PA-BATCH-EXP0002/RESULTS_REVIEW.md`
- Preregistered DEV moving-block bootstrap, Holm correction and VAL cost stress: `03_METHOD_RESULTS/PA-PA-BATCH-EXP0002/STATISTICAL_REVIEW.md`.
These reports retain all negative and weak results; M01 Al Brooks remains in its own dedicated experiment folder. M09 Bob Volman proxies are completed and reviewed at `03_METHOD_RESULTS/M09_BOB_VOLMAN/PA-PA-BATCH-EXP0003/RESULTS_REVIEW.md`.


## Global 90-hypothesis review — completed
- Workflow [52799216479](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52799216479) completed successfully; artifact ID `18261232803`, SHA-256 `ecb659a68ccafa5439d5c6c242b7e71bde07ac4bef3aebf78d9566a799ed3606`. It combines the 23-family PA artifact with corrected Brooks EXP0002 across 90 family/target candidates; no raw source archive was re-downloaded.
- 39/90 passed the simple DEV screen; only YTC 2R/3R survived Holm, but both fail the 0.05R VAL cost stress. Rolling-origin selection was positive in 3/5 test years only. No setup approved.
- Full review: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0002/GLOBAL_VALIDATION_REVIEW.md`; statistical review: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0002/STATISTICAL_REVIEW.md`; rolling-origin review: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0002/NESTED_WALKFORWARD_REVIEW.md`.
- The run uses the zero-spread baseline and fixed 0.05R/0.10R/0.20R stress scenarios; it does not use VAL for selection or touch the 2025+ lockbox.
- Supplemental DEV robustness diagnostics are saved at `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0002/ROBUSTNESS_REVIEW.md`: Romano–Wolf p=0.001499/0.008496 for YTC 3R/2R; approximate DSR 0.9737/0.8991; CSCV PBO 0.3373 across 252 combinations. These do not overturn weak VAL/cost results.
- Supplemental calculation from the previously user-supplied XAUUSD_l symbol-page snapshot (26 points, $1/point/lot, 100 oz/lot) implies average spread cost of about 0.21R in VAL for YTC 2R/3R; both become negative in DEV and VAL. Across all 90 candidates, none had positive net mean in DEV or in both splits; the only three positive VAL rows were Volman Tipping Point with two trades each. This does not replace the zero-spread baseline; account type and historical spread series remain unverified. Details in `GLOBAL_VALIDATION_REVIEW.md`.


## Expanded global review — 117 hypotheses
- Workflow [52837814526](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52837814526) completed successfully; artifact ID `18277265890`, SHA-256 `dcfd2ed31367536ab1bec82ba24f857b778998803871b79e5898586eaa04d1d0`.
- Universe combines the 23-family PA portfolio, corrected Brooks EXP0002, M10 VPA and M11 TPO: 117 family/target hypotheses. M10 and M11 are adjacent methods, not pure PA schools, but were included in the global correction.
- 42/117 simple DEV flags; 0/117 Holm-adjusted p<0.05. Romano–Wolf retains YTC 2R/3R (p=0.0105/0.0015), but both fail 0.05R VAL cost stress (-0.034R/-0.015R). No candidate approved.
- CSCV PBO 0.3294 exceeds 0.25 ceiling. Rolling-origin selection was positive after 0.05R stress in only 3/5 folds. DSR now uses actual 114 active DEV candidates; report is an approximate daily-R calculation.
- Full review: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0003/GLOBAL_VALIDATION_REVIEW.md`; statistical summary: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0003/STATISTICAL_REVIEW.md`.
- 2025+ lockbox remains untouched. This is not a profitability approval.


## Corrected global review — 153 hypotheses
- Workflow [52841062468](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52841062468) completed successfully; artifact ID `18278527217`, SHA-256 `204b2857bab0aed04f37f628a647ec3c7b5abfe0016f7f613d8b760f6a2c38a0`.
- Universe: 69 batch variants + 21 Brooks + 15 M10 + 12 M11 + 36 M14–M16 = 153 family/target hypotheses. The earlier 189 DSR trial count was a counting error; the corrected run uses 153.
- 44 simple DEV flags; 0/153 Holm significant. Romano–Wolf retains YTC 2R/3R, but VAL net after 0.05R is -0.034R/-0.015R. Approximate DSR 3R=0.9603, 2R=0.8628; CSCV PBO=0.3135 >0.25. No candidate approved.
- Rolling-origin selected in 5/5 folds, but next-year gross and +0.05R stress were positive in only 3/5. Full parameter-level nested walk-forward and lockbox validation remain outstanding.
- Full report: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0004/GLOBAL_VALIDATION_REVIEW.md`.


## Additional independent schools M14–M16
- Joe Ross, Naked Forex and James16 were run as 12 independent H1-signal families / 36 family-target hypotheses on the pinned LiteFinance M1 archive. Strategy run [52840099156](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52840099156); corrected inference/H1 causal QA run [52841866845](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52841866845), artifact `18279355239`, SHA-256 `24946bdf61f882c048de3fa0de51ee959bfa05364ff6b8bb8fa44800fe53d953`.
- 3,793 portfolio executions summed across family/target/split variants; H1-close causal QA passed with zero violations. 2 simple DEV flags (Joe Ross 1-2-3 2R/3R), but 0 Holm and 0 Romano–Wolf significance; both below expectancy/PF gates. Naked Forex Wammies/Moolahs and Bend Trade produced zero trades in the frozen proxy. James16 has no DEV screen flag.
- Per-method reviews: `03_METHOD_RESULTS/M14_JOE_ROSS/PA-M14-EXP0001/RESULTS_REVIEW.md`, `M15_NAKED_FOREX/PA-M15-EXP0001/RESULTS_REVIEW.md`, `M16_JAMES16/PA-M16-EXP0001/RESULTS_REVIEW.md`.
- These 36 hypotheses were included in corrected global EXP0004; no positive VAL-only row was promoted.

## M09 full 70-tick study
- PA-M09-EXP0005 is preregistered for a 108-month Dukascopy XAUUSD external-feed study. The full monthly download/stream-build workflow is running under [52839483656](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52839483656). It is explicitly not LiteFinance-native and cannot establish broker equivalence. Carry is reset at intertick gaps >15 minutes; discarded tails and source hashes are recorded. Do not start a duplicate run; follow this run ID to completion.


## Additional PA families and timeframe-specific experiments
- **Joe Ross TTE/Ledge EXP0002:** workflow [52843325018](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52843325018), artifact `18277599094`, SHA-256 `c0e48bcc7cade65c43e1d3ac2abe86bcc71226009242cd97ab1dbe0cb4de6fac`. 6 hypotheses; TTE negative; Ledge only 75 DEV / 14 VAL trades per target; 0 Holm/Romano–Wolf survivors.
- **Naked Forex Big Belt H1 EXP0002:** workflow [52841994390](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52841994390); 2 signals, 0 fills. Not a negative profitability test.
- **Naked Forex M5 EXP0003:** reprocessed without new market download to give each M5 family a unique `naked_m5_*` ID; workflow [52845075837](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845075837), artifact `18279228097`, SHA-256 `bd73ea32f9e4fcb3362f25f14fe2ae0bb9d9f8008b616280e02f09fa24a21eb5`. 18 hypotheses; 4 simple DEV flags but 0 Holm/RW survivors; PBO 0.5119 >0.25; max DSR 0.1920.
- **DIBS and Turtle Soup EXP0001:** corrected audit workflow [52844506325](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52844506325), artifact `18279548299`, SHA-256 `443e44068a47a4ff6c48d605da37401abb90141884162db187421b3eeb30ba7b`. 9 hypotheses; DIBS 2R/3R fail VAL; Turtle Soup standard/Plus One under-sampled.

## Global 189-hypothesis correction
- Preliminary run [52844539421](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52844539421) reported only 174 unique family/target keys because five M15 M5 family names collided with H1 names. It is superseded and not used for inference; see `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0005/COUNT_AUDIT.md`.
- M5 identifiers are now namespaced and the frozen M5 artifact has been reprocessed. An orchestration retry [52845300041](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845300041) failed at the TTE/Ledge artifact download due to a wrong run ID; no statistical steps ran. Final corrected run [52845705783](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845705783) completed successfully; hard assertion verified 189 unique family-target keys. Artifact `18279617792`, SHA-256 `d537bf4a283f8c8db4bd56c4136fd69abeb8766e8df399b49a0b595b39f4314a`. Results: 51 simple flags, 0 Holm-significant, 2 YTC Romano-Wolf survivors but both fail 0.05R VAL cost stress; DSR 3R .9539, PBO .3413 >.25, 5-fold stress positive 2/5. No candidate approved. Earlier orchestration failures are documented in COUNT_AUDIT.md.

## Bob Volman full tick-data study
- The 108-month Dukascopy XAUUSD 70-tick download remains active in [52839483656](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52839483656). This is an external-feed robustness study, not LiteFinance-native validation. Do not duplicate the active run.


## Taxonomy
- Complete method scope and category boundaries: `00_GOVERNANCE/PA_SCOPE_AND_TAXONOMY.md`. Elliott Wave and Harmonic methods remain excluded from the price-action catalogue.

## M19 — Classical Supply/Demand
- EXP0001 completed: workflow [52846461030](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52846461030), artifact 18279989349, SHA-256 480a799a85212989c37a7bc5d15ae4c07f6afd4716c09f8beae4e45daafb9d99.
- 1,934 zones; 520 first-retest signals; 306 trades; zero H1 causal QA violations. All six variants are under 300 DEV trades; no inferential survivors and no approved setup. Report: 03_METHOD_RESULTS/M19_SUPPLY_DEMAND/PA-M19-EXP0001/RESULTS_REVIEW.md.
- The 189-hypothesis global review remains valid for M01–M18. New global EXP0006 adds M19's six hypotheses; run [52846827572](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52846827572) is active with a 195-key assertion.

## M09 reprocess gate
- An early no-redownload M09 inference-refresh attempt [52846151703](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52846151703) failed because the 108-month tick artifact does not exist until the still-running full acquisition completes. No additional raw download occurred. Reprocess is gated on REPROCESS_READY.txt; do not trigger it before the source workflow uploads its artifact.

- Updated method-by-method coverage, exact hypothesis counts and remaining data-fidelity gaps are documented in `PRICE_ACTION_COVERAGE_AUDIT_ADDENDUM_20261231_M20_M25.md`.


## Historical spread audit correction — 2026-12-31
- Source audit workflow [52851497073](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52851497073) passed across 188/188 monthly files and 5,517,635 rows. Every row has numeric spread points; 127,627 zero and 5,390,008 positive; median 27 points, p95 62 points.
- Full evidence and conversion gate: [SPREAD_AND_EXECUTION_COST_AUDIT_20261231.md](SPREAD_AND_EXECUTION_COST_AUDIT_20261231.md), commit `8a5e62dee5a9ecbcf3bac3b950bb95e1b1315fa2`.
- Critical correction: prior M01-M25 portfolio results are BID-only / zero-spread proxies, not historical broker-net results. Do not treat them as execution-ready.
- Exact `SYMBOL_POINT` for suffixed `XAUUSD_l` remains unverified; do not convert archived spread points to price until that value is sourced. Keep existing artifacts immutable and rerun cost-aware per-method evaluation after verification.

- Reused the existing immutable 23-family and corrected Brooks artifacts for a preliminary static spread sensitivity check (177,909 trades, 30 families, 90 family/target variants). Under assumed point size 0.01, only 3/90 VAL variants remained positive at both median 27-point and p95 62-point stresses; all three had only two VAL trades. Under assumed point size 0.001, 25/90 and 13/90 respectively remained positive. These are not historical time-aligned costs; exact XAUUSD_l point size remains the blocker. Full scenario and limitations: [STATIC_SPREAD_SCENARIO_STRESS_20261231.md](STATIC_SPREAD_SCENARIO_STRESS_20261231.md).


## M09 full native-style 70-tick proxy study completed — 2026-12-31
- Workflow [52839483656](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52839483656) succeeded; all 14 workflow steps completed. Artifact 18289942280, 243,591,821 bytes, ZIP SHA-256 `cee7d65da545ea2f0e6f5c9f3607f08c16b8e3131656e2a21f55dcb14856e91b`.
- 108 monthly Dukascopy files (2016-01..2024-12), 420,194,663 quote rows, 6,001,629 gap-reset 70-tick bars. Zero duplicate timestamp rows; 2,331 gaps >15m; 80,618 carry ticks discarded at long gaps and 15 final tail ticks discarded. No synthetic bars/fill-forward.
- Seven entry setup proxies, 21 family/target hypotheses, 56,667 trades (DEV 43,370; VAL 13,297). All 21 DEV and all 21 VAL mean R results are negative; zero positive DEV flags; all trade-QA checks passed.
- Holm 0/21; Romano–Wolf 0/21; DSR all 0.0000; CSCV PBO 0.0198; rolling-origin selected no candidate in 0/5 folds. Low PBO does not imply edge; all candidates are loss-making.
- Verdict: all seven deterministic 70-tick proxies NOT_APPROVED. This is external Dukascopy, not LiteFinance XAUUSD_l, and not full discretionary replication. Full per-method results: `03_METHOD_RESULTS/M09_BOB_VOLMAN/PA-M09-EXP0005/RESULTS_REVIEW.md`.
- Next: expand the global correction from 300 to 321 hypotheses by adding these 21 distinct M09 70-tick family/target candidates. 2025+ lockbox remains untouched.


## Spread outlier-tail finding — 2026-12-31
- Further inspection of the source-audit frequency tables found a material high-end tail: 32,993 rows >100 points, 8,704 >200, 4,033 >1,000, and 1,031 >100,000; 41 monthly files contain at least one value >1,000 points. Maximum is 3,776,000 points (M1_2018_10.csv).
- These are anomalies, not yet proven corrupt. Do not clamp, drop, winsorize or convert them without row-level timestamp/OHLC inspection. Full thresholds and top files: [SPREAD_OUTLIER_AUDIT_20261231.md](SPREAD_OUTLIER_AUDIT_20261231.md).
- Historical spread replay now has two separate blockers: verified `SYMBOL_POINT` for `XAUUSD_l` and row-level classification of all spread values >100 points. Existing M01-M25 results remain zero-spread/BID-only research proxies.


## Global M01–M25 + M09 70-tick correction — 321 hypotheses completed
- Workflow [52870525966](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52870525966) succeeded; exact 321 unique family/target assertion passed. Artifact 18290423632, ZIP SHA-256 `b60b7fd446151437b09da3e159f879e1b9e7258847773c313ad8b22cc05d6973`.
- 64/321 simple DEV flags; 0/321 Holm significant. Romano–Wolf retains only YTC trend-pullback 3R (p=0.0025) and 2R (p=0.0130). DSR max 0.9351 (<0.95); CSCV PBO 0.3770 (>0.25).
- Five rolling-origin folds selected candidates 5/5; next-year positive 3/5 gross and 2/5 after 0.05R stress. No approved setup. The two YTC survivors still fail the DSR/PBO gates and previously documented VAL 0.05R cost stress.
- M09 adds 21 distinct negative DEV/VAL 70-tick variants; no M09 candidate survives. Full global review: `03_METHOD_RESULTS/PA-PA-GLOBAL-EXP0011/GLOBAL_VALIDATION_REVIEW.md`.

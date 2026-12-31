# XAUUSD Price-Action Opinion Audit and Experiment Map

**Experiment branch:** `research/chatgpt-opinion-supplemental-tests-20261231`  
**Instrument:** LiteFinance `XAUUSD_l`  
**Scope:** Plan A only. Iran equities are excluded.  
**Audit date:** 2026-12-31

## 1. Source inventory reviewed

### 2026-12-31 AI opinion intake
- `research-hub/ai-opinions/raw/2026-12-31-pa-methods-xauusd-forex-london-ny-sessions.md`
- `research-hub/ai-opinions/raw/2026-12-31-pa-schools-profitability-xauusd.md`
- `research-hub/ai-opinions/raw/2026-12-31-price-action-method-bank-and-testing-proposal.md`
- `research-hub/ai-opinions/raw/2026-12-31-final-roadmap-xauusd-hssd-then-iran-stocks.md`
- Two associated assessment documents under `research-hub/ai-opinions/assessments/`.

### Earlier methodology consultations and independent reviews
- Three archived raw consultation texts under `research-hub/ستاپ سودده/raw/`.
- Five independent reviewer intakes under `research-hub/ستاپ سودده/reviewers/`.
- Consolidated comparison: `research-hub/ستاپ سودده/derived/OPINION_COMPARISON.md`.
- Provenance limitations: `research-hub/ستاپ سودده/provenance/MISSING_OR_UNVERIFIED_SOURCES.md`.

The older consultations and five reviewer submissions are primarily methodology/code/statistical critiques. They do not identify a verified profitable setup. Additional archived material was also reviewed: `research-hub/setup-discovery-method/README.md`, `research-hub/method-reviews/2026-12-15-method-family-review.md`, `research-hub/method-reviews/2026-12-15-discovery-engine-critical-findings.md`, `research-hub/method-reviews/2026-12-15-consolidated-five-reviewers-final-opinion.md`, `research-hub/simulator/G4_SIMULATOR_V2_REPORT.md`, `research-hub/simulator/G4_V2_REVIEW_CHECKPOINT.md`, and `research-hub/experiment-register.md`. The 2026-12-31 AI opinion set contains the explicit setup families mapped below.

## 2. Evidence boundary

The opinions are hypotheses, not performance evidence. Statements such as “this combination works best on gold” are not accepted without independent tests.

The available LiteFinance archive is BID-side M1 OHLC plus a broker tick-activity field and historical spread-points field. It does not provide independently verified Ask OHLC or intrabar Ask paths. Tick volume is not consolidated exchange volume and does not establish institutional order flow.

The current 2025+ lockbox is not used by this supplemental experiment. It remains excluded from discovery and parameter selection.

## 3. Mapping of the six explicit AI setups

| Opinion setup | Existing Plan A coverage | Supplemental experiment | Status before supplemental run |
|---|---|---|---|
| A. Liquidity Sweep Reversal | M05 ICT/SMC liquidity-sweep proxy; failed-breakout and structure families | Session-specific Judas sweep/reclaim | Existing components tested; session-specific variant added |
| B. Order Block + FVG Retest | M05 OB retest and FVG/displacement proxies tested separately | Sweep + displacement + FVG + first retest composite | Components tested; composite added |
| C. MTF Structure Continuation | YTC trend pullback, Brooks context, trend-pullback controls | Explicit H1/M15 alignment + M5 pullback trigger | Partial proxy existed; explicit variant added |
| D. VWAP / Volume Profile Mean Reversion | M10 VPA and M11 TPO approximation | Daily anchored VWAP weighted by broker tick volume | Proxy only; not true volume profile |
| E. Judas Swing / Kill Zone | M23 London/NY opening-range tests | Asia-range sweep/reclaim in DST-aware London/NY windows | Adjacent session methods existed; explicit Judas proxy added |
| F. Pin/Engulfing at Key Levels | M08 Nial Fuller, M16 James16, M21 candle families | Key-level + higher-timeframe confluence | Components tested; confluence variant added |

## 4. Method-bank coverage

| Method-bank item | Existing evidence | Disposition |
|---|---|---|
| Trendline / channel | M24 trendline break/retest and bounce | Tested |
| Pin Bar / Engulfing | M08/M16/M21 and 23-family controls | Tested; key-level confluence added |
| Double Top / Bottom | M20 and 23-family pattern families | Tested |
| Three-Line Break | Not a native line-break construction in the existing 321 tests | New three-bar close-break proxy; not equivalent to native Three-Line Break |
| ATR Squeeze | Volatility expansion existed, but squeeze-then-expansion did not | New test |
| FVG | M05 and FVG continuation/displacement variants | Tested; composite retest added |
| Order Block | M05 OB retest proxy | Tested; combined sequence added |
| Supply & Demand | M19 | Tested |
| Opening Range Breakout | M23 London/NY 15/30/60-minute variants | Tested |
| Momentum / Volatility Breakout | Volatility expansion and ORB families | Tested |
| Mean Reversion / Range Rotation | Z-score and trading-range edge families | Tested |
| Fibonacci Retracement | Not in the existing registered family list | New 61.8%-78.6% pullback test |
| Harmonic Gartley / Bat | Not in the existing registered family list | New pivot-ratio proxies |
| Fractal / Repeated Structure | Separate Plan B occurrence research exists; not a Plan A family in the 321-test universe | New causal five-return KNN motif proxy |
| Support / Resistance Flip | M07 / break-retest family | Tested |
| VSA | M25 | Tested; broker tick volume remains a proxy |
| Liquidity Sweep | M05 | Tested; session-specific Judas added |
| Failed Breakout | 23-family and M23 failed-break variants | Tested |
| Wyckoff Accumulation / Distribution | M06 spring/upthrust proxy | Tested |
| BOS / CHOCH / Market Structure | M05 structure proxies and Brooks context | Tested as proxies |
| Trend Following HH/HL | YTC/Brooks/trend-pullback families | Tested |
| Doji / Spinning Top | M21 Japanese candlestick family | Tested |
| Multi-timeframe confirmation | Existing higher-timeframe context proxies | Explicit H1/M15/M5 variant added |
| ATR structural stop | Confirmed swing stop with 0.5-2.0 ATR eligibility | Tested in current simulator |
| Fixed R targets 1R/2R/3R | Existing global universe | Tested |
| Trailing stop | Not separately tested as an exit policy | Open experiment |
| Partial close | Not separately tested as an exit policy | Open experiment |
| Time-based exit | 16:00 New York time exit exists; separate 2h/4h lifetime policies do not | Partial; open experiment |

## 5. Supplemental families registered

Experiment ID: `PA-OP-EXP0001`

Eleven new mechanical proxy families, each with 1R/2R/3R target variants (33 hypotheses):
1. `op_judas_sweep_reclaim`
2. `op_vwap_tick_activity_reversion`
3. `op_fibonacci_618_786_continuation`
4. `op_harmonic_gartley`
5. `op_harmonic_bat`
6. `op_three_line_break_proxy`
7. `op_mtf_structure_continuation`
8. `op_pin_engulfing_keylevel`
9. `op_atr_squeeze_breakout`
10. `op_causal_motif_knn`
11. `op_ict_sweep_bos_fvg_retest`

The test code is `scripts/path_a/run_ai_opinion_supplemental.py`; regression test is `tests/test_ai_opinion_supplemental.py`.

## 6. Methodological issues extracted from all reviewer opinions

The reviewers converge on these controls:
- Event start, formation, confirmation, executable entry, invalidation, expiry and exit must have explicit timestamps.
- No same-bar signal-close entry; execute on the next available quote/bar.
- Resolve gap-through and intrabar SL/TP conflicts conservatively; episode-level deduplication is required.
- Bid/Ask trigger sides must be correct; spread must be charged once, not double-counted.
- Tick volume is activity, not true traded volume or institutional flow.
- Use causal, DST-aware session definitions.
- Keep Development, Validation and Lockbox governance separate; do not retune on Lockbox.
- Count every hypothesis/parameter/target/timeframe attempt for multiplicity control.
- Bootstrap must preserve serial and cross-candidate dependence; naive row shuffling is not a valid null.
- DSR, PBO and WFE are complementary diagnostics, not proof of edge; effective-trial and return-matrix assumptions must be disclosed.
- Underpowered samples and wide confidence intervals are inconclusive, not proof of profitability or non-profitability.
- Count parent market episodes separately from signals and trades; overlapping signals from one impulse are not independent observations.
- Test t+1 and t+2 entry delays after confirmation; recalculate actual fills and barriers rather than shifting PnL labels.
- Run negative-control/null discovery on dependence-preserving synthetic or block-shifted data to test whether the search engine manufactures false edges.
- Add path-level/time-series bootstrap with strategy re-execution; trade-list resampling alone is insufficient for path-dependent drawdown.
- Add White Reality Check / Hansen SPA or another justified family-wise benchmark test; Holm and Romano-Wolf do not remove the need to document the estimand/null.
- A second independently written execution engine is needed before treating the current simulator as certified.

The current simulator remains BID-only. It cannot certify executable broker-net results without verified Ask/tick replay, commission/slippage calibration and correct side-specific fills. The current fixed-spread 26/62-point results are sensitivity analyses, not timestamp-aligned historical spread replay.

## 7. Sources that cannot honestly be treated as complete

The provenance file records missing or unverified original source texts:
- Full original GPT opinion/email text is not recovered for byte-level comparison.
- Some older Infinall / FreeModel / FreeLLMAPI responses are reported but not independently recoverable.
- Some reviewer submissions survive only as reviewer intake/synthesis, not as the original raw submission.
- Provider/model attribution for some archived consultations is uncertain.

No missing opinion text is reconstructed or attributed to a model without evidence. The currently reviewed corpus is the complete set of recoverable archived texts listed in Section 1, not proof that every historical AI conversation has been recovered.

## 8. Explicitly not yet testable as stated

- Elliott Wave: no unique, causal wave-counting contract was supplied; discretionary recounting would create excessive degrees of freedom. A separately preregistered mechanical Elliott proxy is required before testing.
- Gann: no frozen origin/scale/angle/cycle grid exists; low priority until simple baselines and stronger families are complete.
- Divergence and pure indicator families (RSI/MACD/ADX/Stochastic, etc.) are not comprehensively covered by the 321 price-action hypothesis universe; each requires exact pivot/availability rules and incremental-value ablation.
- Macro/fundamental families (DXY, Treasury yields, Fed/CPI/NFP, ETF flows, central-bank demand) require point-in-time, revision-aware historical data. No such synchronized data set was included in this experiment.
- True Volume Profile / POC / Value Area and footprint order flow: the available OTC feed does not provide consolidated exchange volume or footprint data. M11 TPO and tick-volume VWAP are proxies only.
- Matrix Profile, SAX/SFA, DTW, Shapelets, clustering, HMM/change-point and supervised ML: these are discovery/modeling algorithms, not ready-to-trade setups. The KNN motif experiment is only one supplemental shape-first proxy; the remaining algorithms require a separately budgeted and preregistered discovery comparison.
- Elliott + divergence + oversold + volume + Fibonacci/harmonic + lower-timeframe confirmation as one combined system has not been tested as a whole. It must be decomposed, ablated and compared against simpler nested variants before a combination is considered.
- Trailing stop, partial close and 2h/4h maximum holding-time exits: these are separate execution-policy experiments, not entry-pattern families, and remain open.
- Silver Bullet, Turtle Soup, AMD/Power-of-Three, OTE, breaker/mitigation blocks, equal-high/low liquidity, SMT divergence, Unicorn and liquidity-void variants are not all individually represented by the current 321 tests. Where an existing M05/M23 family is only a primitive proxy, do not label it as a faithful full-school replication.

## 9. Prior global result baseline

The latest completed Plan A global review had 321 family/target hypotheses:
- 64 descriptive DEV flags (n>=300, mean R>0, PF>1).
- 0 Holm-significant DEV hypotheses.
- Romano-Wolf stepdown survivors: YTC Trend Pullback 3R and 2R only.
- YTC 3R DSR was approximately 0.935, below the project gate 0.95.
- CSCV PBO was approximately 0.377, above the project gate 0.25.
- The five rolling-origin folds selected different methods; only 3/5 selected candidates were gross-positive in the next year and 2/5 remained positive after 0.05R stress.
- The 26-point and 62-point fixed-spread sensitivity analyses had zero DEV net simple flags and zero DEV net Holm-significant hypotheses across 300 LiteFinance hypotheses.

These are DEV diagnostics and fixed-spread sensitivities, not broker-net profitability evidence. No setup was approved.

## 10. Completed supplemental execution

PA-OP-EXP0001 completed successfully in GitHub Actions run 52951181189. The 11 new families produced 33 family/target hypotheses; the combined global review covered 354 hypotheses and the LiteFinance-only fixed-spread universe covered 333. The run passed code/data/trade QA, produced zero Holm-significant hypotheses, and no new family survived Romano-Wolf. Global DSR/PBO gates and 26/62-point cost screens were not passed. No setup was approved.

The full trade log, equity curve, metrics, audit JSON, global statistical outputs, nested walk-forward outputs, spread sensitivity CSVs, episode-dependence CSV and final report were committed to `research_runs/plan_a_price_action/05_OPINION_AUDIT/PA-OP-EXP0001/` on the isolated branch. The committed result inventory contains 20 files / 16,482,099 bytes and no raw market data. The experiment registry is marked `COMPLETED_NO_APPROVED_SETUP`.

Final report: `research_runs/plan_a_price_action/05_OPINION_AUDIT/PA-OP-EXP0001/FINAL_REPORT.md`.


## 11. Simulator and data-contract audit across the older opinions

The separate G4 v2 branch reports 20/20 synthetic unit tests passing and explicit Ask/Bid sides, gap-through stop semantics and next-bar entry. However, its own report says it has **not** been validated against historical market data or a second independent engine, and it is a single-trade component without portfolio sequencing, partial fills, commission/swap or broker calibration. Its checkpoint also records unresolved same-bar target-gap ordering and quote-crossing validation. G4 v2 is not the simulator used by the current 321-hypothesis Plan A global review.

The Plan A simulator used for the 321 baseline and PA-OP-EXP0001 is a separate BID-only M1 simulator. It applies SL-first and next-M1 entry, but it does not have independently verified Ask OHLC or intrabar Ask paths. It therefore cannot certify exact long/short executable broker-net fills.

The pinned archive contains a historical M1 `spread` field, but project DATA_POLICY records that the field may represent a bar minimum rather than the spread at the actual execution tick. The field audit reports 5,517,635 numeric rows, 5,390,008 positive rows, median 27 points, p95 62 points and maximum 3,776,000 points. The working point size 0.01 is inferred from a user-supplied snapshot, not independently exported from MT5. Swap is user-confirmed zero; spread is variable and nonzero. The 26/62-point scenarios are fixed-spread sensitivities, not timestamp-aligned Ask replay.

## 12. Remaining methodological work after PA-OP-EXP0001

These items are not silently counted as complete by the 33 supplemental setup tests:
1. Re-run selected candidates at t+2 entry delay and compare with t+1.
2. Parent-episode deduplication, overlap map, raw N, unique-event N and effective sample-size reporting.
3. Dependence-preserving negative controls through the same discovery/ranking pipeline.
4. Path-level block/stationary bootstrap that re-runs signal, execution and portfolio state.
5. White Reality Check / Hansen SPA or a documented equivalent benchmark test across the full registered family.
6. Independent second-engine adversarial fixture comparison; resolve G4 v2's remaining execution ambiguities before integration.
7. Exit-policy ablation: trailing stop, partial close and 2h/4h time exits.
8. Additional mechanical Elliott, Gann (low priority), divergence/indicator, Silver Bullet/Turtle Soup/OTE/Breaker/SMT and point-in-time macro hypotheses, each with a frozen candidate budget.
9. Matrix Profile, SAX/SFA, constrained DTW, Shapelets and causal regime discovery as separately registered discovery-engine comparisons.
10. Reconcile the current 2025+ coverage gaps and keep the Lockbox sealed until the final protocol is frozen.

Plan B shape-first work remains a separate research track and is not merged into this Plan A experiment or its hypothesis count.


## 13. Additional opinion intake — seven price-action families and five XAUUSD examples

New raw source:
`research-hub/ai-opinions/raw/2026-12-31-pa-seven-families-gold-forex.md`
Independent assessment:
`research-hub/ai-opinions/assessments/2026-12-31-pa-seven-families-gold-forex-review.md`

| New opinion setup | Existing Plan A coverage | Current evidence / decision |
|---|---|---|
| EMA50/EMA200 trend + EMA20/structure pullback + pin/engulf confirmation | YTC trend-pullback family; MTF continuation proxy in PA-OP-EXP0001; candle/location methods | Broad components tested, but the exact EMA50/200 + EMA20 pullback recipe is not established as an identical frozen hypothesis. Treat as a distinct ablation only if code audit confirms no exact duplicate. |
| Asian/London range breakout + retest | M23 session/opening-range family; M07 support/resistance flip and break-retest families | Adjacent mechanics tested; exact range definition and retest execution must be compared before any new run. |
| Failed breakout / liquidity sweep | M05 rolling-extreme sweep proxy; M23 session failed-break; PA-OP-EXP0001 Judas sweep/reclaim | Strong overlap. Do not rerun generic sweep; only a demonstrably new level/session/confirmation definition merits a new experiment. |
| Inside Bar continuation | Existing M02 inside-bar family; M16 inside-bar breakout at confirmed zone | Already represented. No duplicate experiment. |
| Pin Bar / Engulfing at key H4/D1 level | M08 pin/fakey; M16 pin/BUOB/BEOB at confirmed zones; M21 reversal candles; PA-OP-EXP0001 key-level confluence | Broad and confluence variants tested. New test only if level construction/timeframe or entry rule differs materially and is preregistered. |

### Disposition

This opinion does not justify a fresh broad sweep of five duplicate strategy names. The exact raw source and separate assessment are archived. Existing experiments and their global corrections remain the evidence base. The only candidate for a genuinely incremental test is the fully specified EMA50/EMA200 + EMA20 pullback variant, contingent on confirming that no existing YTC/MTF experiment already implements the same rule. No new profitability claim follows from this intake.

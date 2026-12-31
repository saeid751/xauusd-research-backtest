# Root-Cause Report — HSSD Setup Discovery Failure

Mission: HSSD-SETUP-DISCOVERY-FAILURE-ROOTCAUSE-20261231
Date: 2026-12-31
Branch: freebuff/539544c497aad1245a044a0d
Symbol: XAUUSD_l (Gold / USD)

## 1. Executive summary

Four candidate causes were tested independently. The evidence supports a
combined conclusion:

- Primary cause: the tested methods do not show a statistically robust edge.
  Of 276 candidate family/timeframe/horizon combinations, 64 pass a weak DEV
  screen (>=100 DEV events and positive DEV mean), but the median absolute DEV
  mean is 2.47e-5 price-return units and only 29 of 64 (45%) keep the same
  sign in VAL 2023-2024. VAL means are near zero or negative.
- Secondary cause: the discovery rules are too permissive. Flags are granted on
  tiny, overlapping, non-independent events with no multiple-testing correction.
- Engine limitations are real but do not explain the absence of edge: the engine
  is BID-only, has no Ask/spread/slippage/commission and no news calendar.
  These gaps mean even a marginal edge would not be tradable, but they do not
  create the edge.
- Data/timeframe/entry/SL/exit choices are plausible and were not found to be
  the dominant cause. The data covers 2016-2024 (108 monthly M1 files, 3.95M
  rows after dedup) with verified gaps (weekend closures only in-sample).

No method is approved. No profitability claim is made. Lockbox 2025-2026 was
not used.

## 2. Data audit

- Source: Dukascopy XAU/USD via pinned dukascopy-node 1.52.0, M1 Bid and Ask.
- Archive: XAUUSD_COMPLETE_DATA (2003-05 .. 2026-11), 566 files, 20.7M rows.
- Working subset converted: 2016-01 .. 2024-12, 108 months x 2 sides = 216 files.
- Bid rows after dedup: 3,949,356 (screen run). Cross-month duplicates: identical
  only, zero conflicts. Gaps: weekend closures (~26h), no unclassified in-session
  gaps in the converted subset.
- BID/ASK kept separate. No forward-fill. Manifest + SHA-256 recorded in
  /tmp/scratchpad/hssd_data/manifests/converted_manifest.json.

## 3. Engine audit (summary)

Full audit: research/price_action/diagnostics/ENGINE_AUDIT_2026-12-31.md

Checks performed:
- Look-ahead bias: PASS (shift(1)/rolling(min_periods), ewm causal, OB retest on
  later touch bar, trigger_close entry).
- Pivot/swing confirmation: PASS (right-side confirmation enforced).
- Intrabar SL/TP order: PASS (SL checked before TP in same bar).
- Entry on closed bar: PASS (first M1 open at/after M5 signal close).
- Data gaps / partial buckets: PASS (only complete buckets kept; no forward-fill).
- Daily risk controls: PASS (-2R stop, 2 trades/day cap, 16:00 NY cutoff).
- Session filters: PASS (NY/DST-aware via ZoneInfo).
- Bid/Ask and spread: GAP (BID-only; no Ask fills, spread, slippage, commission).
- News exclusions (NFP/CPI/FOMC +/-15m): GAP (not integrated).
- Multiple-testing / walk-forward / DSR / PBO / WFE: PARTIAL (DSR/PBO/WFE
  implemented in run_pa_robustness_diagnostics.py; not run on these candidates).
- Tests: 203 passed + 2 subtests, 0 failures (plan-a branch).

## 4. Engine defects found

1. BID-only execution: portfolio_simulator uses open/high/low/close from BID only.
   No Ask-side fills, spread, slippage or commission. Documented as research proxy.
2. No news calendar: results are provisional around NFP/CPI/FOMC.
3. Discovery rules too permissive: screen_flag grants on >=100 DEV events and
   positive DEV mean, with no effect-size threshold, no multiple-testing correction
   and overlapping (non-independent) events.
4. VAL sign agreement weak: only 29/64 flagged candidates keep sign in VAL.
5. Effect sizes tiny: median abs DEV mean 2.47e-5 price-return units; VAL 1.53e-5.
   These are below any plausible transaction-cost floor.

## 5. Engine fixes applied

- No engine code changed in this session (tests already green; no defect reproduced
  by a failing test). The deprecation warning in resample() (NumPy timedelta generic
  unit) is noted but does not affect results.
- Added this diagnostic report and data manifest.
- Data restored and converted (see Section 2).

## 6. Methods tested

- Independent hypothesis screen: 9 causal families x 4 timeframes (M1/M5/M15/H1)
  x 3 horizons = 276 candidates. Families: market_structure_break,
  liquidity_sweep_reversal, trend pullback, mean-reversion Z=2, FVG continuation,
  volatility expansion, engulfing reversal, inside-bar breakout, causal OB retest,
  plus SMC/ICT/Wyckoff/Volman/YTC/strat variants (23 families total).
- Method bank M01-M25 contracts reviewed (each has METHOD_CONTRACT.md); per-method
  portfolio backtests not populated for most methods in this session.

## 7. Rejected / not approved

- None formally approved. 64 weak flags remain candidates only, not strategies.
- Rejection reason for the flagged set: tiny effect size, weak VAL sign agreement,
  no cost modeling, no multiple-testing correction, no walk-forward.

## 8. Best independent method

- Not determined. The largest DEV mean belongs to strat_312 on H1 (5.45e-4 at
  10 bars) but VAL mean is negative (-5.25e-5). No method shows consistent
  positive signed return across DEV and VAL.

## 9. Best combination

- Not determined (confluence pipeline run_strict_confluence_portfolio not re-run in
  this session; prior frozen universe is 767 chains).

## 10. Acceptance criteria status

Thresholds unchanged: Expectancy>0.05R, CI lower>0, PF*1.5>1.1, DSR>=0.95,
PBO<=0.25, WFE>=0.5, >=300 OOS trades. None evaluated to approval. The
screened candidates are measured in price-return units, not R, and have no SL/TP
simulation, so R-based acceptance cannot be assessed.

## 11. OOS and lockbox

- VAL 2023-2024: descriptive only (sign agreement 45%).
- Lockbox 2025-2026: untouched.

## 12. Remaining blockers

1. No profitable edge found; methods likely lack edge (hypothesis 1).
2. Discovery rules too permissive; need effect-size + multiple-testing gates.
3. Cost modeling (Ask/spread/slippage/commission) not integrated.
4. News calendar not integrated.
5. Per-method portfolio backtests (M01-M25) not populated.
6. DSR/PBO/WFE not run on these candidates.
7. Lockbox evaluation pending until a method is frozen.

## Evidence paths

- Engine audit: research/price_action/diagnostics/ENGINE_AUDIT_2026-12-31.md
- Hypothesis screen results: /tmp/scratchpad/hssd_results/screen/
  (independent_hypothesis_results.csv, session_conditioned_results.csv,
   screen_flags_not_strategy_approval.csv, timeframe_split_coverage.csv, audit.json)
- Data manifest: /tmp/scratchpad/hssd_data/manifests/converted_manifest.json
- Plan-a tests: 203 passed + 2 subtests (branch research/plan-a-independent-hypothesis-tests-20261230)

## Answer to the 12 required questions

1. Root cause of no setup found: methods lack statistically robust edge; discovery
   rules too permissive; engine is BID-only with no costs.
2. Engine defects found: BID-only, no news calendar, permissive discovery rules,
   no effect-size/multiple-testing gates.
3. Engine defects fixed: none to code this session (no failing test reproduced);
   documentation and data added.
4. Independent methods tested: 276 candidate combinations (23 families).
5. Rejected methods: 64 weak flags not approved; reason: tiny effect, weak VAL
   agreement, no costs.
6. Methods needing more data/trades: all (none reach 300 OOS trades with edge).
7. Best independent method: none (strat_312 H1 largest DEV mean but negative VAL).
8. Best combination: not determined.
9. Acceptance criteria met: no.
10. OOS validity: VAL sign agreement 45%; not valid.
11. Remaining blockers: listed in Section 12.
12. Evidence: paths above.

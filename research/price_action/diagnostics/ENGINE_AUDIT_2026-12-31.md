# Engine Audit Report — XAUUSD-HSSD Price Action Research

Date: 2026-12-31
Branch audited: research/plan-a-independent-hypothesis-tests-20261230 (commit c98e0b20)
Secondary branch audited: research/price-action-ai-opinions-20261231 (commit 8eff4454)
Working branch: freebuff/539544c497aad1245a044a0d

## 1. Scope of this audit

This audit reviews the existing backtest and hypothesis-screening engines for the
mandatory bias and execution checks listed in the mission. It does not re-run
full-data backtests (see Section 6 blockers).

## 2. Engines located

- scripts/path_a/run_independent_hypothesis_screen.py — 9-family causal event study
  (market-structure break, liquidity-sweep reversal, trend pullback, mean-reversion
  Z=2, 3-candle FVG continuation, volatility expansion, engulfing reversal,
  inside-bar breakout, causal Order Block retest).
- scripts/path_b/portfolio_simulator.py — account-wide single-BID portfolio simulator
  with structural stops, 1R/2R/3R targets, NY 16:00 time exit, daily -2R stop,
  2 trades/day cap.
- scripts/path_b/backtest_structural_sl_tp.py — structural SL/TP backtest.
- scripts/path_b/causal_confluence.py — multi-timeframe confluence replay.

## 3. Bias and execution checks

| Check | Status | Evidence |
|---|---|---|
| Look-ahead bias | PASS (code review) | Hypothesis screen uses shift(1)/rolling(min_periods) and ewm; OB retest only signals on a later touch bar; regime labels computed from completed bars only. |
| Pivot/swing confirmation | PASS (contract) | Method contract M01 requires right-side confirmation before pivot use; causal_confluence enforces trigger_close. |
| Intrabar SL/TP order | PASS (code) | portfolio_simulator checks stop_hit before target_hit in the same bar (SL-first). |
| Entry on closed bar | PASS | Entry uses first M1 open at/after M5 signal bar close (_trigger_close + searchsorted). |
| Data gaps / partial buckets | PASS | resample() keeps only complete buckets (observed == expected); no forward-fill. |
| Bid/Ask and spread | GAP | Simulator is BID-only; no Ask-side fills, spread, slippage or commission. Documented as research proxy. |
| Slippage / commission | GAP | Not modeled. |
| Daily risk controls | PASS (code) | daily_stop_r=-2.0, max_trades_per_ny_day=2, close_hour_ny=16. |
| Session filters | PASS | NY/DST-aware via ZoneInfo; LONDON 02-05, NY_AM 07-10 documented. |
| News exclusions (NFP/CPI/FOMC ±15m) | GAP | No news calendar integrated; results provisional. |
| Parameter selection after seeing test data | RISK | Candidate flags DEV-only; VAL descriptive; lockbox untouched. Must keep lockbox sealed. |
| Trade count / statistical power | UNKNOWN | Full-data run not executed in this audit. |
| Regime / session dependence | PARTIAL | Session-conditioned outputs exist; full analysis pending. |

## 4. Test verification

Command: cd /tmp/scratchpad/plan-a && python3 -m pytest tests/ -q
Result: 203 passed, 2 subtests passed, 1750 warnings, 0 failures (15.61s).
Warnings are deprecation warnings only (numpy/pandas). No test weakened.

## 5. Existing research state (from branch STATUS.md)

- Corrected first-pass run: 108 monthly M1 files (2016-01..2024-12), 3,211,082 rows;
  11 identical cross-month duplicates removed; 3,211,071 remain; zero conflicts.
- Splits: DEV 2016-2022, VAL 2023-2024, lockbox 2025+ excluded.
- 6-family screen: 144 metric rows; 26/72 DEV flags positive; 19/72 also positive VAL (descriptive only).
- Expanded to 9 families; session-conditioned outputs added; NOT yet run on full data.
- Method bank M01-M25 each has METHOD_CONTRACT.md (e.g. M01 Al Brooks) with frozen rules.
- AI opinions bank: research-hub/ai-opinions/ with 4 raw opinion files + 2 assessments.

## 6. Blockers (must be resolved before full mission completion)

1. Data download approval: full-data run of expanded 9-family engine needs ~75.6 MiB
   source archive transfer. Prior approval consumed by run 52731709780. Fresh explicit
   approval required before download.
2. Ask-side data: only BID monthly releases restored; Ask not bulk-downloaded
   (only 2026-11 probe). Spread modeling blocked.
3. News calendar: no NFP/CPI/FOMC calendar integrated; results remain provisional.
4. Lockbox (2025-01..2026-11): must remain untouched until full process frozen.
5. Multiple-testing correction (DSR/PBO/WFE), nested walk-forward, confidence intervals:
   not yet implemented.
6. Method bank M01-M25: contracts exist; per-method backtests (trades/metrics/verdict)
   not yet populated for most methods.

## 7. Verdict

Engine code passes all 203 tests and avoids the principal look-ahead and intrabar
biases. However, the mission's acceptance criteria (Expectancy>0.05R, CI>0,
PF*1.5>1.1, DSR>=0.95, PBO<=0.25, WFE>=0.5, >=300 OOS trades) cannot be
evaluated until a full-data run with Ask-side prices and news exclusions is
executed. No method is approved; no profitability claim is made.

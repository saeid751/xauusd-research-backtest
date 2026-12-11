# XAUUSD ICT-Inspired Research Protocol — v1

**State:** Pre-registered first-pass hypotheses; full-history execution pending.  
**Target archive:** 2003-05 through 2026-11, 283 complete calendar months.  
**Execution source:** Immutable M1 BID/ASK archive in `data/output/xauusd_all/`.  
**Code:** `qa/scripts/backtest_xauusd_ict_research.py`.

This protocol defines mechanical, falsifiable approximations of ICT concepts. It does not claim to encode every discretionary interpretation of ICT. Rules and parameters are fixed before the full-history run; the first pass performs no parameter optimization.

## 1. Signal construction and timing

- Source bars: M1 BID/ASK, UTC.
- Signal timeframe: M15, built from exactly 15 observed M1 rows per bar. Partial M15 bars are discarded; no missing rows are filled.
- ATR: M15 true range, simple rolling mean over 14 complete bars.
- Signals are known only at the completed M15 close.
- Entry: next M1 open at the M15 close timestamp. If that timestamp is not an observed M1 row (for example, the session is closing), the signal is not executable and is ignored.
- H1 context: H1 bars require 60 observed M1 rows. EMA20/EMA50 bias is available only after the H1 bar has closed; no unfinished H1 candle is used.
- All time comparisons and source timestamps remain UTC; killzone logic converts to New York time with DST.

## 2. Fixed mechanical hypotheses

| Candidate | Rule |
|---|---|
| `fvg_retest` | Three-candle M15 fair-value gap; the three bars must be contiguous. Gap size must be at least 0.10 M15 ATR. Enter the first confirmed retrace into the zone within 8 subsequent complete M15 bars. Confirmation closes beyond the zone midpoint in the gap direction. |
| `liquidity_sweep_reversal` | Sweep the prior 20 complete M15-bar high/low by at least 0.05 ATR, then close back inside the prior range. |
| `sweep_mss` | A liquidity sweep is followed within 1-4 complete M15 bars by a close through the prior 5-bar swing in the reversal direction. |
| `ob_retest` | Displacement closes beyond the prior 10-bar extreme with candle body at least 1.0 ATR. The order-block zone is the last opposite-colour candle within the prior 5 bars. Enter the first confirmed retest within 8 subsequent complete bars. |
| `sweep_mss_fvg_retest` | FVG retest only when a same-direction sweep+MSS signal occurred in the preceding 4 complete M15 bars. |
| `sweep_mss_ob_retest` | Order-block retest only when a same-direction sweep+MSS signal occurred in the preceding 4 complete M15 bars. |
| `fvg_retest_h1_bias` | FVG retest, filtered by the latest completed H1 EMA20/EMA50 direction. |
| `sweep_mss_h1_bias` | Sweep+MSS, filtered by the latest completed H1 EMA20/EMA50 direction. |
| `sweep_mss_fvg_retest_h1_bias` | Sweep+MSS+FVG retest, filtered by the latest completed H1 EMA20/EMA50 direction. |

### Zone and invalidation rules

- Bullish FVG: current M15 low is above the high two bars earlier; bearish FVG: current M15 high is below the low two bars earlier.
- A bullish FVG is invalidated by a close below its lower boundary; a bearish FVG by a close above its upper boundary.
- Bullish OB: last bearish candle before a bullish displacement; zone is candle low to candle open. Bearish OB: last bullish candle before bearish displacement; zone is candle open to candle high.
- A bullish OB is invalidated by a close below its lower boundary; a bearish OB by a close above its upper boundary.
- Each zone can generate at most one entry. Expired or invalidated zones are discarded.
- If multiple active zones overlap on one M15 bar, at most one directional signal is emitted for that bar.

## 3. Execution and risk controls

| Control | First-pass setting |
|---|---:|
| Nominal risk per trade | 0.5% (R-multiple research; account compounding not modeled) |
| Maximum concurrent positions | 1 |
| Maximum entries per New York day | 2 |
| Daily loss stop | -2R |
| Take profit | 2R |
| Fallback stop | 1.5 ATR |
| Structural stop bounds | Minimum 0.5 ATR; maximum 2.0 ATR |
| Structural stop buffer | 0.10 ATR beyond sweep/zone boundary |
| Flat time | 16:00 New York |
| Killzones | London 02:00-05:00 ET; New York AM 07:00-10:00 ET |
| Event blackout | 15 minutes before and after NFP/CPI/FOMC events |
| Same-bar stop/target conflict | Stop-first |
| Primary spread mode | Zero-spread midpoint, per user's stated broker assumption |
| First-pass slippage | 0.00; top-two sensitivity at 0.05 and 0.10 price units |

The simulator calculates structural-stop distance from the actual next-M1 executable entry. It clamps valid structural stops to 0.5-2.0 ATR. Missing, non-finite, or wrong-side structural stops use the 1.5 ATR fallback. The selected stop source and reference price are stored in the trade ledger.

The prepared first-pass full-history ICT kernel uses zero-spread midpoint for all nine candidates. The top two cost-stress candidates are selected only by gap-free Dev+Val expectancy (2016-01-01 through 2025-01-01 UTC-exclusive); the 2025-2026 lockbox is never used for this selection. For those candidates, zero-spread 0.05/0.10 price-unit slippage and source BID/ASK spread sensitivity are reported with period-split metrics, including the lockbox. The analyzer gates cost-adjusted lockbox on both zero-spread slippage scenarios; source BID/ASK remains a separate sensitivity. Any additional candidate considered for approval must receive the same chronological stress.

## 4. Data-quality controls

- Verify all 566 raw M1 BID/ASK files against the canonical GitHub manifest before running.
- Keep BID and ASK separate; never add spread twice.
- Use the dated XAUUSD session calendar, including the four documented 2012-2016 provider closure overrides.
- No synthetic bars, forward-filled prices, or gap repairs.
- Record expected-open missing minutes and flag trades that touch quarantined gaps. Clamp the gap-audit start to the first observed M1 timestamp in the partial first month (2003-05-05), so pre-archive minutes are not mislabeled as data loss; retain the exclusive requested end so trailing expected-open gaps remain visible. Also run `gap_report` on observed session rows to separate calendar-classified closures from `UNCLASSIFIED` gaps; all missing expected-open minutes remain quarantined even when a separate closure classifier identifies a possible calendar mismatch.
- Use only complete M15/H1 bars for signals.
- Partial December 2026 is excluded; the full-month archive ends 2026-11.

## 5. Evaluation periods

| Segment | Dates | Role |
|---|---|---|
| Historical context | 2003-05 to 2015-12 | Additional history; not used to tune the first-pass rules |
| Development | 2016-01 to 2022-12 | Development segment |
| Validation | 2023-01 to 2024-12 | Validation segment |
| Lockbox | 2025-01 to 2026-11 | Holdout segment |

The first pass reports full-history and segment metrics, gap-free metrics, and cost sensitivity. It does not optimize parameters on the lockbox.

## 6. What the first pass does not establish

- It does not yet test 1R and 3R targets; the first pass uses 2R.
- It does not yet test H4/D1/W1 directional filters; H1 is the only higher-timeframe filter in v1.
- The post-processing analyzer is implemented and synthetic-tested, but actual bootstrap confidence intervals, Deflated Sharpe Ratio, Probability of Backtest Overfitting, and Walk-Forward Efficiency values remain pending the full-history ICT run. These are required for any candidate that survives the first pass.
- It does not model broker commission, account-specific contract sizing, or compounding.
- Mechanical ICT-inspired rules are not equivalent to discretionary ICT execution.

## 7. Approval gate

No candidate is approved based on this protocol alone. A candidate must show positive cost-adjusted expectancy with confidence intervals excluding zero, survive spread/slippage sensitivity, and pass the project's pre-defined robustness checks (DSR, PBO, WFE, and minimum OOS trade count). Negative and inconclusive results must be retained alongside positive results.


## Robustness diagnostics implementation

The post-processing implementation is qa/scripts/analyze_xauusd_ict_robustness.py; it consumes the machine-readable ICT report and the exact trade-ledger files named in that report.

- **Bootstrap confidence interval:** 95% circular moving-block bootstrap of expectancy per trade, using five New York business-day blocks. Gap-exposed trades are excluded from inferential statistics; all-trade and gap-free metrics are both retained in the output.
- **Deflated Sharpe Ratio:** computed on daily weekday net-R series, including zero-trade weekdays, with a nine-candidate expected-maximum Sharpe adjustment. The implementation records the iid Sharpe standard-error approximation; the block bootstrap separately addresses short-range serial dependence.
- **Probability of Backtest Overfitting:** CSCV across eight contiguous monthly slices of the 2016-2024 development+validation period. The 2025-2026 lockbox is deliberately excluded from PBO selection/ranking.
- **Walk-forward efficiency:** reported as mean monthly net R in the later OOS period divided by mean monthly net R in the preceding IS period, for Dev→Val and Val→Lockbox. This is the project-defined monthly-net-R transfer ratio; it is not presented as the only universal WFE definition. A non-positive IS denominator yields null, not a misleading ratio.
- **Approval boundary:** statistical diagnostics use the zero-spread base ledgers. For the two candidates selected on Dev+Val only, zero-spread 0.05/0.10 slippage is evaluated on the chronological lockbox and the analyzer records PASS/FAIL; source BID/ASK is reported separately as sensitivity. Additional candidates remain cost-stress PENDING until the same lockbox tests are run. No script output alone approves a strategy.

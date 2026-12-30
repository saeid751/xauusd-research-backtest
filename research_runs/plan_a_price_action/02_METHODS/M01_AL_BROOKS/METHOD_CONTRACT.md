# M01 — Al Brooks Price Action: Operational Method Contract v0.1

## Scope and epistemic boundary
This is an explicit, testable operationalization of selected Al Brooks concepts, not a claim to reproduce every discretionary judgement in the books or videos. Each rule is frozen before DEV/VAL analysis. Any concept that cannot be translated into causal OHLC rules is marked qualitative and excluded from automated signals until specified.

## Timeframe responsibilities
- H1 regime/context is computed only from completed H1 bars and becomes available at H1 close.
- M15 swing structure is computed only from confirmed pivots and completed M15 bars; a pivot requiring right-side confirmation becomes available only after those right-side bars close.
- M5 recognizes setups candle-by-candle after close.
- M1 executes the next observed minute and resolves the order of stop/target touches.

## Regime taxonomy
1. Breakout: completed H1 close beyond a prior rolling range boundary with a range-expansion condition.
2. Trend/channel: directional H1 swing progression with sustained directional efficiency; channels are trends with pullbacks, not a separate prediction target.
3. Trading range: both low directional efficiency and persistent overlap are required. The initial frozen numeric proxy is: 10-H1-bar directional efficiency <0.20 AND the rolling mean of the last 10 adjacent-H1-bar range Jaccard overlaps >0.25, with no confirmed directional breakout. For adjacent bars, Jaccard overlap = intersection length of the two High-Low intervals divided by their union length.
4. Transition/uncertain: insufficient or conflicting evidence; no trade.

Regime labels must be causal and have an explicit availability timestamp. Do not backfill a regime label to earlier M5 bars.

## Setup families to test independently
1. H1/H2 bull-trend pullback entries and L1/L2 bear-trend pullback entries.
2. First and second pullback continuation in an established trend/channel.
3. Breakout and failed-breakout reversal.
4. Double top / double bottom with a confirmed intervening swing and neckline trigger.
5. Wedge / three-push exhaustion with confirmed swing sequence and reversal trigger.
6. Trading-range edge reversals, only when range regime is already known.
7. Strong trend bars, weak/overlapping bars and follow-through quality as filters, not standalone entries unless separately pre-registered.

## Causality and swing confirmation
- No signal may use a pivot before its right-side confirmation bars have closed.
- No use of future bars for pattern completion, regime assignment, zone placement or signal filtering.
- Each signal row must contain setup_id, signal_time_utc, signal_bar_close_time_utc, regime_available_time_utc, structure_available_time_utc, direction, setup_family and invalidation_price.
- Entry is the first observed M1 open at or after the M5 signal bar close, never the M5 close itself.

## Stop and target
- Stop is placed beyond the setup's structural invalidation level.
- Compute risk distance from actual entry to structural stop.
- Reject if risk distance is below 0.5 ATR or above 2.0 ATR (ATR known at signal time); do not clamp or shift the stop to force eligibility.
- Evaluate 1R, 2R and 3R as separate candidate variants.
- On M1 path, if SL and TP are both touched in one bar, SL is assumed first.
- Time exit at 16:00 America/New_York. No new entries outside the specified session windows.

## Portfolio controls
- One open position per candidate portfolio.
- Risk 0.5% of current equity per trade.
- Maximum two entries per New York trading day.
- Stop opening new trades after realized daily PnL reaches -2R.
- Sessions: 02:00–05:00 and 07:00–10:00 America/New_York (DST-aware).
- Exclude NFP/CPI/FOMC ±15 minutes using a sourced event calendar. If unavailable, execution results are provisional and must say news exclusions were not applied.

## Split discipline
- DEV 2016–2022: setup definition refinement and pre-registration.
- VAL 2023–2024: holdout report only after the method contract and parameters are frozen.
- 2025+ lockbox: untouched until the full discovery process, including candidate universe and statistical correction, is frozen.

## Mandatory per-run outputs
experiment.yaml, hypothesis.md, method_contract.json, parameters.json, source_manifest.json, code_version.txt, data_quality.json, trades.csv, metrics.json, equity_curve.csv, error_log.txt, limitations.md, verdict.json, SHA256SUMS.

## Known limitations before implementation
- A BID-only source archive cannot independently establish Ask-side fills. If a zero-spread proxy is used based on the user's broker setting, state that explicitly.
- No news calendar has yet been integrated.
- No multiple-testing correction, nested walk-forward or lockbox approval exists for this method.

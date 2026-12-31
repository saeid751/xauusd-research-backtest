# PA-OP-EXP0001 — Supplemental AI-opinion setup tests

**Status:** PRE-REGISTERED / RUNNING  
**Branch:** `research/chatgpt-opinion-supplemental-tests-20261231`  
**Instrument:** LiteFinance `XAUUSD_l`  
**Source archive SHA-256:** `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`

## Hypothesis universe

Eleven additional deterministic proxy families, each evaluated at TP 1R, 2R and 3R (33 family/target hypotheses):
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

## Frozen signal contracts

- **Judas sweep/reclaim:** define the completed 00:00-02:00 America/New_York range. During 02:00-05:00 or 07:00-10:00 New York time, signal after a high/low sweep exceeding 0.10 M5 ATR and a close back inside the range. At most one long and one short signal per New York date.
- **Tick-volume VWAP reversion:** calculate New York-date anchored VWAP using broker tick volume as a quote-activity weight. Signal on a turn back from a deviation beyond 1.5 M5 ATR. This is not exchange volume VWAP.
- **Fibonacci continuation:** use confirmed M15 swing pivots and completed H1 EMA20/EMA50 direction. Require a 0.618-0.786 retracement of the latest directional swing and an M5 close beyond the prior three-bar extreme.
- **Gartley:** confirmed alternating X-A-B-C-D pivots; AB/XA=0.618±0.08, BC/AB in [0.382,0.886], CD/BC in [1.272,1.618], AD/XA=0.786±0.08.
- **Bat:** confirmed alternating X-A-B-C-D pivots; AB/XA in [0.382,0.50], BC/AB in [0.382,0.886], CD/BC in [1.618,2.618], AD/XA=0.886±0.08.
- **Three-line-break proxy:** completed H1 trend direction plus M5 close beyond the prior three-bar high/low. Explicitly not a native line-break chart implementation.
- **MTF continuation:** completed H1 and M15 EMA20/EMA50 alignment; M5 pullback within 0.5 ATR of M15 EMA20; close beyond the prior three-bar extreme.
- **Pin/Engulfing at key level:** bullish/bearish pin (wick at least 2x body, close in outer 25%) or engulfing candle, within 0.25 ATR of a confirmed M15 swing and aligned with H1 EMA trend.
- **ATR squeeze breakout:** 20-bar Bollinger width; squeeze below the lagged 20th percentile of the prior 200 bars; current width expands by more than 10%; close breaks the prior 20-bar extreme in completed H1 trend direction.
- **Causal motif KNN:** every tenth M5 bar, compare its five-return ATR-normalized shape with up to 300 historical motifs from a 3,000-bar lookback; historical five-bar outcomes must have completed before the current signal. k=10, minimum 30 historical motifs, mean forward return threshold ±0.30 ATR and at least 70% directional agreement.
- **ICT composite:** prior-20-bar liquidity sweep, opposing displacement of at least 1.5 ATR, three-bar FVG, then first retest/rejection within 20 M5 bars, aligned with completed H1 trend.

## Shared execution contract

- Development: 2016-01-01 through 2022-12-31.
- Validation: 2023-01-01 through 2024-12-31.
- 2025+ lockbox is excluded.
- Complete observed M5/M15/H1 bars only; no fill-forward or synthetic rows.
- M5 signal close; next observed M1 open for entry.
- 0.5% risk per trade; one position per candidate; maximum two trades per New York day; stop trading after daily -2R.
- Stop: confirmed M5 structural swing or explicit pattern invalidation; reject risk outside 0.5-2.0 M5 ATR.
- Sessions: 02:00-05:00 and 07:00-10:00 America/New_York; close by 16:00 New York.
- Intrabar SL/TP collision: SL-first.
- Targets: 1R, 2R, 3R.
- Source is BID-only. This experiment's base fills are a zero-spread BID proxy; it is not broker-net.
- No sourced news exclusions, commission/slippage calibration, or verified Ask path in this experiment.
- Tick-volume VWAP and all chart-pattern families are proxies, not claims of faithful reproduction of discretionary teaching.

## Pre-registered inference

- New universe: 33 family/target hypotheses.
- Combined global universe: existing 321 + 33 = 354.
- LiteFinance fixed-spread sensitivity: existing 300 + 33 = 333 (exclude 21 external Dukascopy 70-tick variants).
- Run dependent-day moving-block bootstrap and Holm correction; run nested rolling-origin selection and Romano-Wolf/DSR/CSCV-PBO diagnostics.
- 26-point and 62-point one-spread-per-round-trip sensitivity only; these are not timestamp-aligned historical tick costs.
- No family is approved unless the combined, cost-aware OOS evidence meets the project gates. No Lockbox access.

## Regression tests

- Python compilation.
- Frozen 11-family universe and 33 family/target count.
- Synthetic self-test.
- Future-prefix invariance for all generated signals.
- Duplicate/non-monotonic timestamp rejection.

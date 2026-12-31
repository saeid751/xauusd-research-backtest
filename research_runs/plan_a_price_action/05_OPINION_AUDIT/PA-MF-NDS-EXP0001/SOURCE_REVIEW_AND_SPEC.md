# MetaFibo and NDS source review — PA-MF-NDS-EXP0001

**Branch:** `research/plan-a-metafibo-nds-20261231`  
**Scope:** Plan A XAUUSD research only. This does not merge Plan B or Iran-stocks work.

## 1. MetaFibo source provenance

Original archived branch: `research/metafibo-methods-spec-2026-12-24`.

Files copied without editing into this experiment:
- `research-hub/metafibo/meta_fibo_source_methods.py`
- `research-hub/metafibo/strategy_proxies.py`
- `research-hub/metafibo/PUBLIC_SOURCE_AUDIT_2026-12-24.md`
- `research-hub/metafibo/META_FIBO_ENTRY_CONTRACT.md`
- `research-hub/simulator/g4_execution_v3.py`
- Their original unit tests.

The old workflow `.github/workflows/metafibo-backtest.yml` expected the data branch `storage/xauusd-backtest-ready-2026-12-21`, containing a 142-month BID/ASK Parquet dataset. That branch is absent from the current repository branch list and no matching release asset exists. The three archived Actions attempts (51608117619, 51608266005, 51608316765) completed with failure before any job steps ran; there is no completed backtest artifact. Therefore, the old workflow must not be reported as a successful MetaFibo test.

The currently available data source is the pinned LiteFinance M1 release archive, SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`. It contains BID-only M1 OHLC plus tick-activity/spread fields. This experiment restricts it to 108 months (2016-01 through 2024-12). No raw market data is committed.

## 2. MetaFibo public-source methods

### A. `mf_causal_entry_signal` — public mfbZone + mfbTP long-only strategy

The original source port is used unchanged:
- H4 zone construction uses the latest 12-bar window and historical vote/cluster rules.
- The newest H4 bar is excluded from the buy-candle search.
- The causal wrapper only emits when the selected buy candle is the second-last completed H4 bar and the last completed H4 bar confirms it.
- D1 target construction uses the source's 60-bar lookback and pivot logic.
- The original target filter `high >= low * 1.25` is preserved exactly; it is not silently changed to 1.025 or another value.
- The strategy is long-only and uses the source-defined stop/target. In the metrics, `target_r=0` is a sentinel meaning “source-defined target”, not a zero-R target.

### B. MF Squeeze

The original public indicator logic is preserved:
- EMA 5/9/13/21/34 compression.
- ATR(14) range-width condition at 0.6 ATR.
- Directional breakout threshold 0.5 ATR.
- Recent squeeze lookback 7 bars.
- Only fresh bull/bear directional triggers are treated as signals; a squeeze-state alert alone is not traded.

The public implementation is an alert/indicator, not a complete trade plan. The experiment tests it on H4 and supplies a separately disclosed structural swing stop and 1R/2R/3R exits.

### C. MF Engulfing

The original public candle logic is preserved:
- Current range engulfs prior range.
- Prior body exceeds 15% of prior range.
- Current body exceeds 1.1x prior body.
- Directional open/close conditions and 0.02% tolerance.

The public implementation is an alert/indicator, not a complete trade plan. The experiment tests it on H4 and supplies a separately disclosed pattern-extreme stop and 1R/2R/3R exits.

### Transfer limitation

The public-source audit says the app's published indicator scripts are designed for Binance `BASEUSDT` and the XAUUSD page was marked “coming soon”. These tests are portability experiments on XAUUSD, not evidence that MetaFibo has validated XAUUSD performance.

## 3. NDS provenance limitation

The recoverable prior-conversation summary identifies NDS ideas as:
- 1-2-3 / Flag
- Node-to-Node displacement sequencing

The original NDS text, exact definitions, source URL, and complete entry/exit contract were not recovered from the inspected GitHub branches, raw opinion documents or Freebuff inbox. We therefore do not claim to reproduce the original NDS method.

This experiment registers three explicitly named **NDS-inspired proxies**:
1. Confirmed-pivot 1-2-3 reversal: L-H-higher-L then close break of point 2 (and inverse short).
2. Impulse/flag continuation: >=1.5 ATR impulse, 3-10 bar bounded retracement, breakout of flag boundary.
3. Node-to-node displacement: >=2 ATR swing displacement, 38.2-61.8% retracement, then 3-bar directional reclaim.

All pivots are confirmed causally; the signal is not available before the right-side confirmation bars. These proxy rules are authored for this experiment and are not attributed to the original NDS source.

## 4. Execution and data limits

- Signals: H4 for MetaFibo/MF indicators; M5 for NDS-inspired proxies.
- Execution: first observed M1 bar at/after the completed signal close; no same-bar close entry.
- Engine: G4 execution v3 (single-trade component) with portfolio sequencing in the runner.
- Base run: BID-only archive; Ask OHLC reconstructed equal to Bid for zero-spread baseline.
- Long entry side is Ask and long exit side Bid; short entry side Bid and short exit side Ask in the engine contract, but Ask=Bid in this baseline.
- Fixed 26/62-point stress is applied separately using the project spread sensitivity engine; not historical tick Ask replay.
- Structural stop must be 0.5-2.0 timeframe ATR; 0.5% risk assumption; one position at a time; max 2 trades/day; daily stop -2R; London 02-05 and NY AM 07-10 New York time; time exit by 16:00 New York.
- SL-first intrabar collision; G4 v3 handles gap-through opening quotes.
- Lockbox 2025+ is excluded.
- No sourced news exclusion, commission, slippage or swap is included in the base.
- H4/D1 are UTC-resampled from complete M1 bars; incomplete bars are omitted, no fill-forward. Long unsegmented gaps are rejected.

## 5. Registered hypothesis universe

- `metafibo_public_source_long`: 1 source-defined target (target_r sentinel 0.0).
- `mf_squeeze_h4_proxy`: 1R, 2R, 3R.
- `mf_engulfing_h4_proxy`: 1R, 2R, 3R.
- `nds_inspired_123_proxy`: 1R, 2R, 3R.
- `nds_inspired_flag_proxy`: 1R, 2R, 3R.
- `nds_inspired_node_to_node_proxy`: 1R, 2R, 3R.

Total: 16 hypotheses across DEV 2016-2022 and VAL 2023-2024. The full hypothesis list is frozen in `FAMILIES` in the runner. No 2025+ lockbox.

## 6. Approval rule

No method is approved based on a positive backtest alone. It must survive sample-size, confidence interval, multiple-testing, OOS, cost and robustness gates. The 16-hypothesis experiment is a separate G4 v3 proxy test; do not merge its raw metrics with the older BID-only 354 universe without explicitly documenting the mixed-engine caveat and re-running global correction.

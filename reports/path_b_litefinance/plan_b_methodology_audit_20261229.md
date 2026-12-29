# Plan B methodology and implementation audit — 2026-12-29

**Scope:** XAUUSD / LiteFinance XAUUSD_l only. No Iran-stocks project data or code was used.  
**Reviewed base:** `research/plan-b-full-patterns-confluence-20261229` at `f487caaf4336e2f9ff1d1d48fab3f5a4ea98c85f`.  
**Audit branch:** `research/plan-b-stop-anchor-sensitivity-20261229`. No changes were made to `main`.

## Executive conclusion

The failure to produce an accepted setup is not evidence that XAUUSD has no recurring price behavior. The current Plan B pipeline has several design and validation defects that can suppress, mis-rank, or overstate candidate patterns. The strict three-timeframe replay is also not a complete implementation of the user's accepted trading contract. Tuning TP or widening stops would not repair these problems.

## Verified implementation issues

### 1. Shape-first discovery

Files:
- `scripts/path_b/run_path_b_litefinance.py`
- `scripts/path_b/expand_litefinance_occurrences.py`
- `scripts/path_b/backtest_structural_sl_tp.py`

Findings:
- The shape signature canonicalizes a window against direct, reversed, price-inverted and reversed-inverted versions. Correlation matching repeats the same four-way invariance. This is useful for geometric similarity, but it groups chronologically reversed paths with forward paths and bullish with bearish mirrors. The later occurrence code records orientation, but the ranking summaries use raw forward returns; the candidate screen is therefore not consistently direction-normalized.
- The scan uses 8-point PAA signatures, fixed lengths 16–128 bars and deterministic subsampling after 250,000 candidate windows. This can miss variable-duration and multi-stage paths, and its coarse representation can merge distinct shapes.
- The expansion universe was built from signatures common to DEV and VAL (801 candidates). The occurrence expansion also uses a split-specific first occurrence as its prototype, including `first_timestamp_VAL` for VAL. The later trade replay uses the DEV prototype, but the candidate screen/shortlist had already consulted VAL. The 11-candidate shortlist therefore is not an independent VAL evaluation.
- The occurrence summary's raw forward-return statistics are not consistently conditioned on the recorded orientation. This can mis-rank mirrored occurrences.
- The structural motif backtest uses pattern-window extremes as stops and does not apply the account-wide portfolio constraints or the complete accepted execution contract. Its trade count is not comparable to an account-level strategy.

### 2. Classic swing-pattern discovery

File: `scripts/path_b/discover_litefinance_classic_swing_patterns.py`

Findings:
- When two confirmed pivots of the same type occur consecutively, the code keeps the first and discards later same-type pivots, even when a later high is higher or a later low is lower. This can leave stale swing points in the pattern sequence. A better fix is a causal, timestamped swing-state/event stream that preserves already-emitted events while updating the active extreme; simply replacing pivots in a final array would risk retrospective changes.
- Pattern performance summaries include rows where `breakout_found=False`. Those rows are anchored at pattern confirmation rather than an executable breakout. They must be reported separately from breakout-conditioned outcomes.
- The Cup-and-Handle detector is a short four-pivot geometry heuristic (HLHL), not a full rounded-cup/handle structural definition. A candidate label should not be treated as proof of the named chart structure.

### 3. Strict M30→M5→M1 confluence and execution

Files:
- `scripts/path_b/causal_confluence.py`
- `scripts/path_b/run_strict_confluence_portfolio.py`
- `scripts/path_b/portfolio_simulator.py`

Findings:
- The matcher requires a same-direction breakout event on all three timeframes. It is not the more general model of higher-timeframe regime/context, mid-timeframe setup and lower-timeframe entry trigger. This is a major signal-universe bottleneck.
- The original pattern-extreme stop admitted only 7 DEV and 1 VAL account-level trades from the 767 chains. The verified sensitivity replay showed that the last directional swing among each event's confirmed pattern pivots raises this to 25 DEV and 9 VAL trades, without widening the 0.5–2.0 M1 ATR risk gate. This is only a stop-anchor sensitivity; it does not establish an edge.
- The sensitivity replay remained negative in VAL for all tested TP values. The last-pattern-swing variant had VAL expectancy of -0.111R at 1R TP, -0.333R at 2R TP and -0.111R at 3R TP. No TP is selected from VAL.
- The replay uses single-BID OHLC and does not model ASK, spread, slippage, commissions, swap or tick-level fills. The user's zero-spread broker setting is not independently verified by this dataset.
- The replay does not apply the specified London 02:00–05:00 ET and NY AM 07:00–10:00 ET entry windows, NFP/CPI/FOMC ±15-minute exclusions, or 0.5% account-currency position sizing. It therefore is not a full compliance test of the accepted trading contract.
- The strict replay does apply one account-wide position, at most two trades per NY day, -2R daily stop, 16:00 NY forced exit, 0.5–2.0 M1 ATR stop-distance gate, next-M1-open entry and stop-first same-bar handling.

### 4. Statistical validation gaps

- No nested walk-forward selection within DEV.
- No confidence intervals or block-bootstrap uncertainty estimates for the final candidate.
- No DSR, PBO, WFE, SPA/Reality Check or Romano–Wolf correction on the complete tested universe.
- The accepted minimum of 300 out-of-sample trades is not met.
- The 2025+ lockbox remains untouched in the verified stop-anchor replay.

## External evidence reviewed

- Batten et al. (2018), *Does intraday technical trading have predictive power in precious metal markets?*, Journal of International Financial Markets, Institutions & Money, DOI: `10.1016/j.intfin.2017.06.005`. On 5-minute precious-metal spot data, standard moving-average parameters did not predict, while a broad parameter sweep found some longer gold parameter combinations with predictability. This supports broad, disciplined discovery—not picking the best historical parameter after the fact.
- Jin (2022), *Performance of intraday technical trading in China's gold market*, Journal of International Financial Markets, Institutions & Money, DOI: `10.1016/j.intfin.2021.101481`. On 5-minute Shanghai gold futures data, the apparent predictive power was not persistent after data-snooping controls, transaction costs and market-condition analysis. This is a different instrument/venue, but is a warning against uncorrected rule mining.
- Research on intraday periodicity in precious metals finds systematic time-of-day structure around major market openings. This supports testing session/regime conditioning as an explicit hypothesis, not using one pooled all-day pattern distribution.

## Other-AI opinions

The accessible conversation history and repository contain no substantive, attributable Claude/Gemini/DeepSeek/Grok analysis to re-evaluate. The only remembered cross-model item is a prior Claude attempt that failed; no actual opinion text or test evidence was available. No model-specific conclusion is fabricated here.

## Recommended rebuild order

1. Preserve the existing branches and artifacts as historical evidence; do not overwrite the old runs.
2. Rebuild the swing detector as a causal event stream: retain pivot type, pivot time and confirmation time; handle same-direction extremes without retroactively rewriting earlier signals; reject ambiguous same-candle high/low pivots.
3. Separate non-breakout pattern geometry statistics from executable breakout events.
4. Rebuild shape-first as direction- and time-order-aware families. Keep direct, inverse, reverse and reverse-inverse variants separate; compare PAA with PIP/variable-length alignment; use DEV-only prototypes and freeze the complete candidate universe before VAL.
5. Replace three-breakout confluence with a declared set of context/setup/trigger hypotheses: e.g. H1/M30 trend or range regime, M5 setup, M1 trigger; failed breakout/reclaim; prior-day/session range sweep; compression-to-expansion; trend pullback. Every rule must be causal and have an executable contract.
6. Apply the full accepted session, news, risk and execution rules. If the required historical event calendar or ASK data is unavailable, state that explicitly rather than inventing it.
7. Run nested walk-forward and multiple-testing corrections in DEV; evaluate frozen candidates once in VAL; require at least 300 OOS trades and the saved statistical thresholds before opening the 2025+ lockbox.

**Decision:** Do not call the current Plan B a failed search for all recurring patterns. It is a flawed/overconstrained discovery and evaluation pipeline. The verified stop-anchor experiment confirms that execution geometry was one bottleneck, but the negative VAL result shows that stop adjustment alone cannot produce an accepted setup.

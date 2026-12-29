# Plan B integrated evidence assessment — 2026-12-29

## Scope and reproducibility

This is a read-only synthesis of already completed runs. It does not modify source data, download another archive, use the 2025+ lockbox, or merge any branch into `main`.

Active research branch at review time: `research/plan-b-full-patterns-confluence-20261229`
Active branch head before this report: `6ec486a55880c3b6f3ea17c2c48d9b6d3bb83b71`.

The underlying immutable LiteFinance XAUUSD_l source release was verified by the workflows against:
- 79,310,569 bytes
- SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`
- 188 monthly M1 source files in the release archive

The analyzed window in the studies below is 2016-01 through 2024-12 (108 months), with DEV 2016-2022 and VAL 2023-2024. The 2025+ lockbox was excluded.

## Completed research evidence

### A. Shape-first recurring motifs (current branch)

Workflow run [52523502112](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52523502112) completed successfully. Report directory:
`reports/path_b_litefinance/plan_b_shape_first_v1/`

- 3,211,082 source rows were scanned across M1, M5, M15, M30, H1, H4, D1, W1 and MN1.
- 91,167 recurring line-shape motifs were emitted using normalized log-price windows, 8-point PAA signatures, exact correlation confirmation >= 0.90, lengths 16-128 and at least 3 occurrences.
- This is unsupervised motif recurrence plus descriptive forward event study, not a directional or executable strategy.
- The input is single-quote BID only; the manifest audit explicitly says NO_MANIFEST for inherited PASS status. No BID/ASK execution, SL/TP, costs, nested walk-forward or multiple-testing correction is claimed.

### B. Frozen common-signature universe and full occurrences (existing isolated branch)

Workflow run [52317184388](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52317184388) succeeded on `run/path-b-litefinance-20261228`.

- The frozen DEV/VAL common universe contains 801 signatures.
- Full occurrence expansion found 1,112,141 accepted occurrences: 855,776 DEV and 256,365 VAL.
- Timeframe candidate distribution: M1 707, M5 68, M15 7, H4 13, D1 6.
- Across all 801 candidates, only one passed the descriptive H5 positive-mean / >=55%-positive-fraction joint screen, and it had only 12 DEV and 5 VAL observations. None passed that screen with >=10 occurrences in both splits.
- Median H5 positive fractions were 49.72% DEV and 50.30% VAL.
- The report itself concludes that no robust or tradable setup has been established. DEV and VAL were both used in signature selection, so VAL is selection-biased.

Full evidence: [full occurrence assessment](https://github.com/saeid751/xauusd-research-backtest/blob/run/path-b-litefinance-20261228/reports/path_b_litefinance/full_occurrence_expansion/full_occurrence_assessment.md).

### C. Candle-profile screen (existing isolated branch)

The candle expansion reduced the 801-signature universe to 11 exploratory candidates using positive H5 mean and >=55% positive H5 fraction in both DEV and VAL, plus minimum occurrence/observation counts. This screen is descriptive and uses capped forward event studies and representative candle windows; it is not multiple-testing corrected or cost-aware.

[Candidate screen](https://github.com/saeid751/xauusd-research-backtest/blob/run/path-b-litefinance-20261228/reports/path_b_litefinance/candle_expansion/candidate_screen.md).

### D. Structural SL/TP test of the 11 shape candidates (existing isolated branch)

Workflow run [52283045602](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52283045602) succeeded. The audit reports:
- 11 selected candidates, 14,994 occurrence inputs, 203,895 simulated trades, 1,401 skips.
- Pattern-window extreme stop; entry at next timeframe bar's first M1 open; TP 1R-5R; fixed, break-even-at-1R and 5-M1-structure trailing modes.
- Single BID OHLC only; no ASK, spread, slippage or commission. No portfolio-level single-position conflict handling or partial exits.
- Candidate selection used DEV and VAL, so VAL is not an untouched holdout.

A mechanical re-read of the 330-row summary found 87 VAL rows with positive expectancy and PF>1, but only 35 identical candidate/mode/TP parameter combinations had positive expectancy in both DEV and VAL. These are exploratory observations only. Some VAL rows have low sample counts; no DSR/PBO/WFE, nested walk-forward or multiple-testing adjustment was performed. The highest apparent VAL results must not be selected and reported as validated edge.

### E. Classic swing-pattern / M30-M5-M1 research (existing isolated branches)

Classic swing discovery run [52327781182](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52327781182) succeeded. The M30/M5/M1 completion run [52346701709](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52346701709) also succeeded.

The persisted audit reports:
- 3,211,071 M1 rows from 108 months.
- Derived M1, M5, M15, M30, H1, H4 and D1 series.
- 1,512,584 detected pattern events across 10 classic pattern families.
- 727,841 breakout events after deduplication and 1,152,233 rows in the idealized single-BID simulation.
- Risk parameters represented in R units: 0.5% risk, max 2 trades per NY day, daily stop -2R, one open position per pattern/timeframe/parameter portfolio.

The 648-row structural summary has 324 VAL rows. A mechanical same-parameter DEV/VAL comparison found 6 VAL combinations that met the preliminary filters of >=300 VAL trades, expectancy >0.05R, PF>1.1 and positive reported 95% lower confidence bound. All six are CUP_AND_HANDLE on M1 (different TP/management settings). However, their DEV expectancy values are only about 0.0034R-0.0097R, so the apparent improvement is concentrated in VAL. These results are highly exposed to selection bias across 10 pattern families, multiple timeframes, stop/TP settings and management modes; confidence intervals are not multiple-testing corrected. They are not validated candidates.

The simulation audit explicitly states BID-only execution, no ASK/spread/slippage/commission, no lockbox, no nested walk-forward, no day/block bootstrap, no multiple-testing correction, and no M30-to-M5-to-M1 confluence. Long entry at BID open is optimistic. Do not treat the reported VAL results as broker-realistic.

### F. Static implementation audit — additional gate found

The source code for the 11-candidate simulator `scripts/path_b/backtest_structural_sl_tp.py` was re-read after the summary calculations. It simulates every accepted occurrence independently. It does **not** enforce the user's account-level constraints of one global open position, at most two trades per NY day, a -2R daily stop, or forced exit at 16:00 New York time. Its drawdown is therefore a sequence statistic for each candidate/parameter group, not account-level portfolio drawdown. This is a material mismatch with the approved execution contract; its 203,895 simulated trades and candidate summary cannot be treated as an account-realistic backtest.

The separate M30/M5/M1 simulator `scripts/path_b/simulate_litefinance_structural_sl_tp.py` does include a 16:00 ET time exit, a two-trade NY-day cap and a -2R daily stop, but its position lock is maintained separately inside each pattern/timeframe/parameter call. It does not impose one account-wide position across all candidates/timeframes. Its audit also labels the run single-BID and excludes ASK/spread/slippage/commission. This is still not the complete account-level confluence simulation.

The classic-pattern detector's causal controls are present in code: pivots are usable at right-bar confirmation, past pivots are tested against future perturbations, and breakout must occur strictly after confirmation. Intraday resampling checks exact contiguous M1 coverage. These are positive implementation controls, but they do not cure the portfolio/execution limitations above.

## Integrated conclusion

1. Shape-first has completed its exploratory motif scan; it has not produced a proven directional trading rule.
2. The 801-signature full-occurrence expansion and 11-candidate structural test are useful exploratory filters, but no shape candidate is validated.
3. Classic swing research has a small preliminary CUP_AND_HANDLE/M1 VAL cluster, but DEV performance is weak and the candidate family/parameter search makes the VAL cluster selection-sensitive.
4. The completed M30/M5/M1 study is not yet a true M30 -> M5 -> M1 confluence system: its own audit says timeframes were tested independently.
5. All completed trade simulations use a single-BID proxy, not verified paired BID/ASK execution. Even if the broker is configured with zero spread, this does not establish slippage, commissions, fill timing or execution parity.
6. No profitability claim is justified. No strategy is ready for an EA or live trading.

## Progress update — 2026-12-29: account engine, tested confluence and event-artifact replay

### Account-level simulator and regression suite

Two reusable components are maintained on this isolated branch:

- `scripts/path_b/portfolio_simulator.py`: a single account-wide event simulator. All supplied pattern/timeframe signals compete for one position lock and share the same NY-day trade cap and realized -2R stop. It includes a 16:00 New York entry cutoff/forced exit, gap-aware stop fills, data-gap exits, and stop-first resolution when stop and target are both touched in one M1 bar.
- `scripts/path_b/causal_confluence.py`: a timestamp-causal M30 → M5 → M1 matcher. Each event becomes knowable only at the close of its own timeframe candle. The matcher now requires M30 context to be no older than 30 minutes at the M5 breakout-candle open, and M5 confirmation to be no older than 5 minutes at the M1 breakout-candle open. It preserves all three pattern families and the M1 pivot/ATR inputs needed by the account simulator, filters events without a confirmed breakout, and isolates direction and DEV/VAL split.

The earlier **16 tests** were deliberately narrow synthetic unit tests, not 16 historical samples, strategies, or full-system tests: 9 account-simulator cases plus 7 confluence cases. I expanded the suite with four more regression cases for stale M30 context, stale M5 confirmation, false breakout filtering, and preservation of the pattern/risk inputs. The current suite is **20/20 passing**.

Validation evidence: workflow run [52563141426](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52563141426), conclusion SUCCESS, Python 3.11, 20 unit tests passed in 0.170 seconds. The run compiled the simulator and test file and imported/executed the confluence matcher through the tests. The CI trigger now also watches `causal_confluence.py`.

### Large event artifact downloaded and integrity checked

With the user's explicit approval, I downloaded artifact `litefinance-classic-swing-patterns-20261228`, ID `18063278630`:
- ZIP size: 201,351,975 bytes (about 192 MiB).
- ZIP SHA-256: `4d67506715446780445cc2b4ccd66eefb5320dbf99096485886be835b63fc603`.
- ZIP CRC check: passed (`testzip() = None`).
- `classic_pattern_events.csv`: 719,756,763 uncompressed bytes; SHA-256 `9a2bcb373257978db101424d48a350081f370f669d30925262e658aa163961b5`.
- The archive contains 1,529,491 event rows across 10 pattern families and 108 months; DEV 2016–2022 and VAL 2023–2024. The audit explicitly excludes 2025+ lockbox.
- 907,161 confirmed directional breakout events exist across M1/M5/M30 (DEV 703,277; VAL 203,884). The artifact has event rows, not the underlying M1 OHLC time series.

### First timestamp-causal confluence replay

I replayed the full event stream using the strict one-bar freshness rule:
- M30 event must have closed no more than 30 minutes before the M5 breakout candle starts.
- M5 event must have closed no more than 5 minutes before the M1 breakout candle starts.
- Matching requires the same direction and same DEV/VAL split; event time is the breakout candle's OPEN timestamp, and the signal becomes actionable only at its close.
- Both no-look-ahead inequalities and both freshness limits were asserted for every emitted chain.

Result: **767 causal M30→M5→M1 signal chains**: 596 DEV and 171 VAL; 416 LONG and 351 SHORT. They reference 296 distinct M30 events, 308 distinct M5 events and 767 M1 triggers. The signal-entry timestamps span 2016-01-11 through 2024-12-23 UTC. No 2025+ data was used.

These 767 rows are **signal chains, not 767 independent trades and not a PnL result**. They can overlap and must compete in the account-wide position simulator. The DEV/VAL split counts are reported for coverage only; VAL counts have not been used to optimize a rule or claim an edge. The freshness contract must be frozen from DEV before any one-time VAL outcome evaluation.

### Remaining data dependency

The event artifact does not contain M1 OHLC bars, so the historical account-level simulator cannot yet calculate actual stop/target paths, account equity or drawdown. The official LiteFinance source release is present on GitHub and its metadata confirms 79,310,569 bytes with expected SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; I have **not** downloaded it in this continuation. It is a separate 79 MB download from the artifact the user just authorized.

No ASK series, spread, slippage or commission is present in the event artifact. Any replay from the source release must therefore remain explicitly a single-BID/zero-spread proxy unless paired quotes and execution costs are independently available. No profitable setup is established.

## Remaining research sequence

1. Correct the 11-candidate simulator's missing account-level constraints and the M30/M5/M1 simulator's per-portfolio rather than global position lock. Enforce one account-wide open position, max 2 trades per NY day, daily -2R stop and 16:00 ET exit; compute drawdown from the combined chronological account equity curve. Add synthetic regression tests for overlaps, daily limits, time exit, gap fills and same-bar SL-first behavior. Preserve the current reports as exploratory baselines.
2. Build a causal, timestamp-based confluence dataset from existing DEV/VAL evidence: higher-timeframe M30 context must be known before M5 confirmation, and M5 confirmation before M1 trigger. Do not infer confluence from aggregated summary tables.
3. Freeze candidate definitions using DEV only; re-evaluate VAL only once after definitions are frozen. Keep 2025+ untouched as lockbox.
4. Add day/block bootstrap and family-wise/multiple-testing correction (including DSR/PBO/WFE and lower confidence bounds) before candidate promotion.
5. Only after a candidate contract survives those gates, perform the final execution model. Reuse existing verified source assets where possible; do not download another large archive without explicit authorization. Do not invent ASK data or synthetic quotes. If the single-price source remains the only available data, label the execution study as a zero-spread/single-quote proxy and keep it separate from a true BID/ASK validation.
6. Keep all work on isolated research branches. Do not merge to `main` without explicit authorization.

## Integrity and limitations of this synthesis

This report was built by re-reading existing GitHub branch files, workflow run metadata, and compact CSV/JSON summaries. It did not download the 175 MB, 201 MB or 79 MB artifacts again. The raw occurrence and classic event artifacts were not re-downloaded in this synthesis. The summary-level calculations above are reproducible from the committed CSVs but do not replace independent replay of every trade row.


## Progress update — 2026-12-29: strict confluence account replay completed

The strict M30→M5→M1 chain was replayed against the verified LiteFinance XAUUSD_l BID M1 source through the new account-wide simulator. The source archive passed exact byte-size and SHA-256 verification; 108 monthly files for 2016–2024 produced 3,211,071 unique M1 bars after auditing and removing 11 exact OHLC-identical month-boundary duplicates (zero conflicting duplicates). The matcher produced 767 causal chains (596 DEV / 171 VAL). Three separate account scenarios were run for TP 1R/2R/3R with a 0.25 ATR structural buffer and a 0.5–2.0 ATR stop-distance eligibility gate.

Only seven unique DEV trades and one VAL trade survived the stop-distance, NY cutoff, and account-position filters. DEV summary: TP1 +5R (7 trades), TP2 +2R (7), TP3 +5R (7). VAL: one -1R trade for each TP scenario. The TP scenarios reuse the same entries; the results are not independent samples. This is far below the required 300 OOS trades and does not establish a validated edge. BID-only execution, no Ask/spread/slippage/commission/swap, and no nested walk-forward/multiple-testing correction remain limitations.

The run passed 22/22 unit tests and uploaded the reproducible six-file artifact. Full metrics, duplicate audit, skip reasons, and limitations are recorded in [the strict confluence portfolio replay report](plan_b_strict_confluence_portfolio_20261229.md). Workflow run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52575867967. No main merge occurred.


## Progress update — 2026-12-29: stop-timeframe eligibility diagnostic

Reused the frozen pattern-event and 767-chain replay artifacts without re-downloading the LiteFinance raw archive. Validated 1,371 referenced event rows against timeframe/split/direction/pattern/breakout timestamp; all pivot indices preceded confirmation and all confirmations preceded breakout (zero ordering violations).

The latest protective swing anchor increased the 0.5–2.0 local-timeframe-ATR eligible chain counts to DEV/VAL: M1 41/11, M5 56/12, M30 44/17. Median risk remained above 2 ATR for every split/timeframe. When M5/M30 stops are normalized to M1 ATR, zero of 767 chains fit the 0.5–2.0 M1-ATR band (latest-swing median M5: 7.54 DEV / 6.83 VAL; M30: 14.43 DEV / 12.88 VAL). This is an eligibility-only diagnostic using M1 event `entry_close` as a proxy; it did not load raw M1 OHLC or simulate exits/PnL. It does not validate any alternative stop.

Details and aggregate data: [stop-timeframe diagnostic report](plan_b_stop_timeframe_diagnostics_20261229.md), [summary CSV](stop_timeframe_summary_20261229.csv), and reproducible script at `scripts/path_b/diagnose_stop_timeframes.py`. Candidate-level output is in the diagnostic bundle (SHA-256 `bc2da37df62aee9070159301c12e504881c0fbb8b78b2badac199db3e6dbd849`). No raw source data changed and no main merge occurred.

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

## Progress update — 2026-12-29: account engine and causal confluence helpers

Two reusable research components have now been added on this isolated branch:

- `scripts/path_b/portfolio_simulator.py`: a single account-wide event simulator. All supplied pattern/timeframe signals compete for one position lock and share the same NY-day trade cap and realized -2R stop. It includes a 16:00 New York entry cutoff/forced exit, gap-aware stop fills, data-gap exits, and stop-first resolution when stop and target are both touched in one M1 bar.
- `scripts/path_b/causal_confluence.py`: a timestamp-based M30 → M5 → M1 matcher. Each event becomes knowable only at the close of its own timeframe candle; M30 context must be known by the M5 candle open, and M5 confirmation by the M1 trigger candle open. Matching is isolated by direction and DEV/VAL split. Repeated candidate signatures receive occurrence-unique event identifiers.

Synthetic regression coverage is now **16/16 passing** in GitHub Actions:
- account-wide overlap lock;
- maximum two trades per NY day;
- daily -2R stop;
- no new entry at/after 16:00 NY and forced 16:00 exit;
- stop gap fill at the opening price;
- M1 data-gap exit;
- same-bar SL-first;
- duplicate timestamp rejection;
- causal M30/M5/M1 ordering, latest prior context, direction/split isolation, and unique occurrence IDs.

Validation evidence: workflow run [52560431643](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52560431643), conclusion SUCCESS, Python 3.11, 16 unit tests passed. The run compiled the new simulator and executed the synthetic tests. Earlier failed test attempts exposed and corrected a pandas datetime-resolution issue in gap detection; those failures were not hidden.

### Event-artifact availability audit

I inspected the small prior M30/M5/M1 artifact rather than assuming the README inventory was complete:
- Artifact `litefinance-m30-m5-m1-causal-summary`, ID `18073959620`, size **60,920 bytes**; downloaded ZIP SHA-256 `9f8a2d9a4b48dce80d73b132930468c859836abe08c0a01c379a1c754ab8c632`.
- Its internal `SHA256SUMS` passed for all six listed payload files. The ZIP contains README, audit, detection coverage, pattern performance, structural SL/TP summary, trade audit and SHA manifest.
- The README refers to `classic_pattern_events.csv`, but that file is **absent** from the ZIP. Thus this artifact cannot supply the timestamped event rows required by the new confluence matcher.
- The classic-swing workflow has a separate artifact `litefinance-classic-swing-patterns-20261228`, ID `18063278630`, size **201,351,975 bytes**. Its contents have not been inspected. Downloading it is a substantial transfer and was not done without approval.

**Important boundary:** these are independently tested components, not yet an integrated historical backtest. The existing LiteFinance event-level inputs are not present as compact committed files on this branch; current tracked outputs include summaries and trade tables, not the complete timestamped event stream needed to rebuild the causal confluence. Replaying the historical study requires the immutable source archive or the prior large workflow artifacts. No large archive or artifact was downloaded in this continuation, and no fabricated event data was used. Therefore there are still no new historical PnL results and no profitability claim.

## Remaining research sequence

1. Correct the 11-candidate simulator's missing account-level constraints and the M30/M5/M1 simulator's per-portfolio rather than global position lock. Enforce one account-wide open position, max 2 trades per NY day, daily -2R stop and 16:00 ET exit; compute drawdown from the combined chronological account equity curve. Add synthetic regression tests for overlaps, daily limits, time exit, gap fills and same-bar SL-first behavior. Preserve the current reports as exploratory baselines.
2. Build a causal, timestamp-based confluence dataset from existing DEV/VAL evidence: higher-timeframe M30 context must be known before M5 confirmation, and M5 confirmation before M1 trigger. Do not infer confluence from aggregated summary tables.
3. Freeze candidate definitions using DEV only; re-evaluate VAL only once after definitions are frozen. Keep 2025+ untouched as lockbox.
4. Add day/block bootstrap and family-wise/multiple-testing correction (including DSR/PBO/WFE and lower confidence bounds) before candidate promotion.
5. Only after a candidate contract survives those gates, perform the final execution model. Reuse existing verified source assets where possible; do not download another large archive without explicit authorization. Do not invent ASK data or synthetic quotes. If the single-price source remains the only available data, label the execution study as a zero-spread/single-quote proxy and keep it separate from a true BID/ASK validation.
6. Keep all work on isolated research branches. Do not merge to `main` without explicit authorization.

## Integrity and limitations of this synthesis

This report was built by re-reading existing GitHub branch files, workflow run metadata, and compact CSV/JSON summaries. It did not download the 175 MB, 201 MB or 79 MB artifacts again. The raw occurrence and classic event artifacts were not re-downloaded in this synthesis. The summary-level calculations above are reproducible from the committed CSVs but do not replace independent replay of every trade row.

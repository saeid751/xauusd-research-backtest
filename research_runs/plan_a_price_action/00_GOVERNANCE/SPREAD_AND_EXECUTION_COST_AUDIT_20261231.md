# Plan A — LiteFinance historical spread audit and execution-cost blocker

Date: 2026-12-31
Repository: saeid751/xauusd-research-backtest
Branch: research/plan-a-independent-hypothesis-tests-20261230

## Evidence

The GitHub Actions source audit completed successfully:
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52851497073
- Artifact: 18282297127 (plan-a-litefinance-source-spread-audit-20261231)
- Artifact size: 109,635 bytes
- Pinned archive SHA-256: adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5
- Audited files: 188/188 monthly M1 CSVs
- Rows: 5,517,635
- Numeric spread values: 5,517,635/5,517,635
- Spread zero/positive/negative rows: 127,627 / 5,390,008 / 0
- Spread points min/p50/p75/p90/p95/p99/max: 0 / 27 / 42 / 52 / 62 / 92 / 3,776,000
- Tick volume: 5,517,635 rows; 5,517,606 positive and 29 zero.
- real_volume: 2,040,164 positive values; maximum 14,599,999,999,854; excluded pending verified semantics.

## Critical interpretation

The prior Plan A portfolio experiments and the 300-hypothesis global review used BID-only / zero-spread execution proxies. This source audit proves the archived LiteFinance M1 history contains a populated historical spread-points field in every monthly file; it is not a zero-spread history.

MQL5 MqlRates.spread is an integer number of points. However, the exact MT5 SYMBOL_POINT for the suffixed instrument XAUUSD_l is not established by the CSV audit. LiteFinance's public generic XAUUSD specification lists two digits, but that does not independently prove the historical XAUUSD_l point size or that it remained constant over the entire archive.

Therefore:
1. Do not multiply spread points by 0.01 (or any other point size) until XAUUSD_l SYMBOL_POINT is independently verified from the actual MT5 symbol specification/export.
2. Do not label prior BID-only / zero-spread results as broker-net or execution-ready.
3. Once point size is verified, replay each method's frozen signal/trade list using time-aligned historical spread points, correct Bid/Ask entry and exit sides, and adverse execution assumptions. Keep each method's result separate and preserve prior artifacts unchanged.
4. Add commission, swap, slippage and latency only from verified account/instrument terms; stress-test when exact historical values are unavailable and label assumptions.
5. Re-run the full multiple-testing correction over the expanded complete hypothesis universe after cost-aware per-method results are frozen. Keep 2025+ lockbox untouched.

## Current verdict

The source audit itself PASSED. The historical-spread-to-price conversion remains BLOCKED pending exact XAUUSD_l SYMBOL_POINT evidence. All existing method results remain provisional research evidence, not proof of profitability. No existing archive, raw data, prior artifact, or lockbox was modified.

## User clarification — carrying cost versus spread (2026-12-31)

## Point-size inference and historical-field limitation (2026-12-31)

A user-supplied LiteFinance XAUUSD_l symbol-page snapshot from 2026-12-20 showed Sell 3657.36, Buy 3657.62, spread 26 points, contract size 100 Oz, and point value 1.00 USD. The displayed quote difference is $0.26; $0.26 / 26 = **$0.01 per displayed point**. The 100 Oz contract and $1.00 point value are consistent with that inference. Therefore `SYMBOL_POINT=0.01` is a strong **snapshot-derived working inference**, not a value explicitly displayed as `SYMBOL_POINT` by MT5. The exact terminal property should still be read from the symbol exporter before final historical replay, and historical constancy is not established by one snapshot.

Important: the official MQL5 Book explains that the spread stored in quote/bar history can be the **minimum spread value** for the bar; exact average/maximum spread requires real-tick analysis. The CSV's M1 `spread` column is therefore not automatically the spread at the exact entry/exit tick. Use it only as a labelled proxy/sensitivity input. A true execution-cost replay needs LiteFinance Bid/Ask ticks or an equivalent verified tick-level source. Do not call M1-spread-adjusted results exact broker-net results.


The user explicitly clarified that **swap is 0, but spread is not zero**. The earlier interpretation that treated a zero-swap setting as a zero-spread setting was incorrect and is superseded. Plan A must use swap=0 and variable historical spread.

The latest row-level source audit (workflow [52871311255](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52871311255), artifact `18290831857`) exported all 4,033 rows above 1,000 spread points with previous/next M1 bar context. Outliers cluster in 2016–2018 and are not all isolated. Their validity remains unclassified; preserve the original rows.

A 46-test Plan A regression suite passed after correcting the fixture count in the new neighbor-context test (workflow [52871311327](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52871311327)). The historical spread replay remains blocked until exact `XAUUSD_l` `SYMBOL_POINT` is read from the actual MT5 symbol metadata and the outlier policy is validated. Do not apply a guessed 0.01/0.001 conversion.

## Fixed-spread snapshot sensitivity — 300 LiteFinance hypotheses

Workflow [52872116924](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52872116924) completed successfully; artifact `18291811739`.

- The 300 LiteFinance-only hypotheses comprise 294 method family/target tests plus 6 benchmark-control tests. The 21 external M09 Dukascopy 70-tick tests are excluded from this spread assumption because they already use a different Bid/Ask feed.
- 26-point scenario (user symbol-page snapshot): 15 DEV variants net-positive, all under 300 trades; **0/300 DEV net simple flags and 0/300 net Holm-significant**. 38 VAL variants net-positive descriptively; only 16 had at least 30 VAL trades. Median modeled spread cost 0.308R/DEV trade and 0.210R/VAL trade.
- 62-point scenario (p95 of the archived M1 spread field, not true tick p95): 8 DEV variants net-positive, all under 300 trades; **0/300 DEV net simple flags and 0/300 net Holm-significant**. 15 VAL variants net-positive descriptively; only 2 had at least 30 VAL trades. Median modeled spread cost 0.735R/DEV trade and 0.501R/VAL trade.
- No method passed the cost-adjusted DEV minimum-sample and net-PF gates under either fixed-spread scenario. These are one-spread-per-round-trip sensitivity tests, not timestamp-aligned historical execution; they exclude commission, slippage and latency and do not substitute for same-broker tick Bid/Ask history.

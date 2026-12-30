# PA-M14-M16-EXP0001 — Joe Ross, Naked Forex and James16

# M14–M16 EXP0001 — Corrected independent results

- Strategy workflow: [52840099156](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52840099156), artifact `18277698083`.
- Corrected inference workflow: [52840946065](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52841866845), artifact `18279355239`, ZIP SHA-256 `24946bdf61f882c048de3fa0de51ee959bfa05364ff6b8bb8fa44800fe53d953`.
- Source archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- 108 M1 months, 3,211,071 unique rows after 11 identical cross-month duplicate copies removed; zero conflicting duplicate groups.
- H1 signal / M1 execution, LiteFinance XAUUSD_l BID-only zero-spread proxy; DEV 2016–2022, VAL 2023–2024; 2025+ lockbox untouched.
- Trade QA: 3,793 executions across separate family/target/split portfolios; zero execution violations. Counts summed across target portfolios, so they are not unique market events.
- Statistical correction: 36 family/target hypotheses; minimum 300 DEV trades for inferential p-values; 2 simple DEV screen flags, 0 Holm-significant, 0 Romano–Wolf survivors. DSR trial count 36.
- CSCV PBO 0.0000 across 252 combinations, but this is a limited fixed-candidate diagnostic and does not override low sample sizes or failed DEV/VAL consistency.
- Five rolling-origin folds selected a candidate in only 2/5; next-year gross and +0.05R stress remained positive in 1/2 selected folds.
- No candidate is approved. BID-only zero-spread proxy, no Ask verification, calibrated commission/slippage/latency or news exclusions; no full parameter-level nested walk-forward, full equity-curve WFE or lockbox.


## Decision by method
- **M14 Joe Ross:** 1-2-3 breakout has small positive DEV means but misses expectancy/PF gates; Ross Hook DEV is negative and sample is small.
- **M15 Naked Forex:** two families produce no trades; active patterns are under-sampled or fail VAL consistency.
- **M16 James16:** no DEV screen candidate; positive VAL rows are small-sample only.

The methods remain separate in the registry. The 36 variants are added to the global 153-hypothesis multiple-testing universe. No positive holdout row is promoted, and no strategy is approved for deployment.

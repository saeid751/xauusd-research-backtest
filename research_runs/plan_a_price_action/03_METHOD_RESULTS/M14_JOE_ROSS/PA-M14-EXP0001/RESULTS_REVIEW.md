# M14 — Joe Ross / Law of Charts results

# M14–M16 EXP0001 — Corrected independent results

- Strategy workflow: [52840099156](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52840099156), artifact `18277698083`.
- Corrected inference workflow: [52840946065](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52840946065), artifact `18278143276`, ZIP SHA-256 `d7c0341bed36381b89da80428106e97e0ed7d127c555bd88d9edfcd218723240`.
- Source archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- 108 M1 months, 3,211,071 unique rows after 11 identical cross-month duplicate copies removed; zero conflicting duplicate groups.
- H1 signal / M1 execution, LiteFinance XAUUSD_l BID-only zero-spread proxy; DEV 2016–2022, VAL 2023–2024; 2025+ lockbox untouched.
- Trade QA: 3,793 executions across separate family/target/split portfolios; zero execution violations. Counts summed across target portfolios, so they are not unique market events.
- Statistical correction: 36 family/target hypotheses; minimum 300 DEV trades for inferential p-values; 2 simple DEV screen flags, 0 Holm-significant, 0 Romano–Wolf survivors. DSR trial count 36.
- CSCV PBO 0.0000 across 252 combinations, but this is a limited fixed-candidate diagnostic and does not override low sample sizes or failed DEV/VAL consistency.
- Five rolling-origin folds selected a candidate in only 2/5; next-year gross and +0.05R stress remained positive in 1/2 selected folds.
- No candidate is approved. BID-only zero-spread proxy, no Ask verification, calibrated commission/slippage/latency or news exclusions; no full parameter-level nested walk-forward, full equity-curve WFE or lockbox.


## Method-specific result
- Two families: 1-2-3 breakout and Ross Hook.
- Portfolio executions summed across target variants: 1,620 (DEV 1,266; VAL 354).
- 1-2-3 breakout 3R: DEV n=378, mean +0.048R, PF 1.086; 2R: DEV n=378, +0.024R, PF 1.045. Both are below the pre-agreed expectancy >0.05R and PF>1.10 gates; neither is Holm significant.
- Ross Hook: DEV n=40 per target and negative mean for all targets. VAL positives (n=16) are too small to validate.
- No Joe Ross setup passes all criteria. Traders Trick Entry and Ledge were tested separately in EXP0002; see `PA-M14-EXP0002/RESULTS_REVIEW.md`. TTE was negative; Ledge showed small positive DEV means but only 75 DEV and 14 VAL trades per target, so neither is approved.

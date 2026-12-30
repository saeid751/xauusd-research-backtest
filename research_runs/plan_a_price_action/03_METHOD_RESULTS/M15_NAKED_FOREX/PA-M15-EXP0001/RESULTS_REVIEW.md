# M15 — Naked Forex results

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


## Method-specific result
- Six families: Wammies/Moolahs, Kangaroo Tail, Big Shadow, Last Kiss, Trendy Kangaroo and Bend Trade.
- Portfolio executions summed across target variants: 1,126 (DEV 900; VAL 226).
- Wammies/Moolahs and Bend Trade produced zero eligible signals/trades under the frozen proxy; these two patterns remain untested, not failed profitability tests.
- Kangaroo Tail 1R: DEV n=124, mean +0.022R, PF 1.045; VAL n=29, mean -0.290R, PF 0.543. It fails sample and holdout consistency.
- Trendy Kangaroo 2R: DEV n=147, mean -0.136R, PF 0.807; VAL n=38, mean +0.133R, PF 1.221. Positive VAL is a small holdout-only result.
- Big Shadow has only five DEV trades and no VAL trades; inferentially ineligible. Last Kiss has only 26 DEV trades and deteriorates in VAL.
- No Naked Forex setup is approved.


## Additional Naked Forex experiments
- H1 Big Belt EXP0002: 2 signals, 0 fills; not a negative profitability test. Review: `PA-M15-EXP0002/RESULTS_REVIEW.md`.
- M5 EXP0003: 6 patterns / 18 family-target hypotheses; 4 simple DEV flags but 0 Holm and 0 Romano–Wolf survivors; PBO 0.5119 >0.25; max DSR 0.1920. No method is approved. Review: `PA-M15-EXP0003/RESULTS_REVIEW.md`.
- Wammies/Moolahs and Bend Trade had zero H1 fills in EXP0001, but Wammies/Moolahs did trade in the separate M5 experiment; results must remain timeframe-specific.

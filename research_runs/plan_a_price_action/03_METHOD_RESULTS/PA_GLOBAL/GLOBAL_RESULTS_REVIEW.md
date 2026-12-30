# Plan A — Global Cross-Method Validation

## Run identity
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52796523844 — success.
- Artifact ID: 18260441303; SHA-256: 8aed8c74490ea82e9ba003a9c625d10e44a9bba07b97d0e93eec5f2ff43cdceb.
- The run downloaded the completed 19-family portfolio artifact and corrected Brooks EXP0002 artifact; no raw source archive was downloaded again.

## Global DEV multiple-testing review
- 78 family/target hypotheses across 19-family batch and seven Brooks families.
- 33/78 passed the simple screen (at least 300 DEV trades, positive mean R and PF>1).
- Only two survived one-sided 5-business-day moving-block bootstrap and Holm correction across all 78: YTC trend-pullback proxy 2R and 3R.

| Candidate | DEV n | DEV mean R | DEV PF | DEV 95% block CI | Holm p | VAL n | VAL mean R | VAL PF | VAL net after 0.05R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| YTC trend-pullback proxy 2R | 3,219 | +0.093 | 1.147 | [0.044, 0.141] | 0.0390 | 927 | +0.016 | 1.024 | -0.034 |
| YTC trend-pullback proxy 3R | 3,186 | +0.136 | 1.190 | [0.073, 0.199] | 0.0390 | 916 | +0.035 | 1.047 | -0.015 |

Brooks H1/H2 3R had an unadjusted one-sided bootstrap p-value of 0.021, but its Holm-adjusted p-value was 1.0 across the 78-hypothesis universe. Mack second-entry 3R also did not survive global correction.

Both YTC variants have weak VAL gross expectancy and turn negative under even the 0.05R-per-trade cost stress. This prevents a profitability claim despite DEV statistical significance.

## DEV-only rolling-origin family selection
- Five expanding-window folds: train 2016–2017/test 2018; then expand training through each year and test the next year through 2022.
- Selection rule: among candidates with at least 200 training trades, positive training mean R and PF>1, select the highest training mean; tie-break by PF and trade count.
- This is family/target selection on precomputed causal trades, not parameter tuning or a full bar-level nested optimizer. VAL and 2025+ lockbox were excluded.

| Train through | Test year | Selected family | TP | Train mean R | Test n | Test mean R | Test PF | Test net 0.05R |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 2017 | 2018 | Wyckoff spring/upthrust proxy | 3R | +0.161 | 117 | +0.128 | 1.179 | +0.078 |
| 2018 | 2019 | Wyckoff spring/upthrust proxy | 3R | +0.151 | 135 | +0.215 | 1.309 | +0.165 |
| 2019 | 2020 | Double top/bottom | 3R | +0.193 | 50 | +0.280 | 1.412 | +0.230 |
| 2020 | 2021 | Double top/bottom | 3R | +0.208 | 58 | -0.137 | 0.824 | -0.187 |
| 2021 | 2022 | Double top/bottom | 3R | +0.151 | 56 | -0.143 | 0.818 | -0.193 |

- A candidate was selected in all five folds; the selected candidate was positive in only 3/5 next-year tests, both gross and after 0.05R stress.
- The selection switched from Wyckoff to double top/bottom; the latter failed in 2021 and 2022. This is evidence of instability, not a robust edge.
- The WFE value in the raw output is a mean-R test/train ratio proxy, not a full equity-curve walk-forward efficiency measure.

## Broker execution-cost caveat
- LiteFinance's public ECN account page currently lists a $5-per-lot commission for precious metals; its Classic account page describes a floating spread and no commission. The public contract-specification page lists XAUUSD, but the exact mapping of the user's MT5 alias XAUUSD_l and the user's account type has not been independently verified.
- LiteFinance's FAQ states that buys open at Ask and close at Bid, while sells open at Bid and close at Ask. The current study is BID-only, so it cannot be treated as a complete executable fill simulation.
- Official references: https://www.litefinance.org/trading/account-types/ecn/ ; https://www.litefinance.org/trading/account-types/classic/ ; https://my.litefinance.org/education/faq?openPm=2 .
- Therefore the 0.05R/0.10R/0.20R deductions are stress tests, not calibrated broker costs. The user's stated zero-spread setting does not resolve commission, side-of-market fills or the XAUUSD_l symbol mapping.
- The user previously supplied an XAUUSD_l symbol-page snapshot showing spread 26 points, point value 1.00 USD per point per lot and 1 lot = 100 oz; a later backtest instruction specified zero spread. These are kept as separate scenarios, not silently reconciled. A 26-point spread snapshot implies per-trade cost in R = 26 / (100 × stop distance in price units), before any commission or slippage.

## Final research verdict
NO PRICE-ACTION SETUP IS APPROVED AS PROFITABLE YET. YTC 2R/3R are the only candidates surviving the first-pass global DEV multiple-testing correction, but their VAL results are too small and fail a modest cost stress. Rolling-origin selection is unstable. Bob Volman M1 proxies are under-sampled; exact 70-tick Volman behavior remains untested. VPA and Market Profile are adjacent volume frameworks, not core pure price-action schools, and remain outside this OHLC-only batch.

Outstanding before any profitability claim: calibrated execution costs, independent Ask verification, sourced NFP/CPI/FOMC exclusions, Romano–Wolf stepdown, fully nested parameter walk-forward, DSR/PBO/WFE on portfolio equity and an untouched lockbox evaluation.

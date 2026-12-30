# M14 — Joe Ross TTE and Ledge (EXP0002)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52843325018
- Artifact: `18277599094`; ZIP SHA-256 `c0e48bcc7cade65c43e1d3ac2abe86bcc71226009242cd97ab1dbe0cb4de6fac`.
- Source: LiteFinance XAUUSD_l M1, SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed.
- H1 signal / M1 BID execution; H1-close causal QA passed; 456 trades summed across family/target/split portfolios; zero QA violations.
- 6 family/target hypotheses; 0 simple DEV flags with n>=300; 0 Holm and 0 Romano–Wolf survivors. DSR is ineligible for every variant; CSCV has zero valid combinations because all candidates have too few trades.

## Results
- **Traders Trick Entry:** DEV n=46 per target, mean -0.246R/-0.299R/-0.288R for 1R/2R/3R; VAL n=17 and all means negative (-0.354R/-0.334R/-0.412R). Reject this frozen proxy.
- **Ledge:** DEV n=75 per target. Means +0.058R/+0.097R/+0.078R and PF 1.125/1.160/1.113. VAL n=14 per target: 1R +0.329R/PF2.045; 2R -0.078R/PF0.870; 3R +0.136R/PF1.227. The apparent positives are under-sampled (75 DEV, 14 VAL) and cannot be inferentially accepted.
- No Joe Ross TTE/Ledge setup is approved.
- Limitations: H1 proxy for discretionary TTE/Ledge; Ledge 0.03 USD touch tolerance assumes 0.01 USD tick; BID-only zero-spread; no Ask, calibrated costs or news exclusion; lockbox untouched.

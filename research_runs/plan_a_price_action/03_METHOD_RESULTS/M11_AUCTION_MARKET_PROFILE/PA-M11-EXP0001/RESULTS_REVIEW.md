# M11 TPO Market Profile — PA-M11-EXP0001 Results Review

## Verdict

**COMPLETED_PROVISIONAL — NOT_APPROVED.** Four independent TPO hypotheses were tested. None passed the simple DEV trade-count screen (n>=300), and none survived Holm correction across 12 DEV family/target tests. No Market Profile setup is approved.

## Immutable evidence

- GitHub Actions: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52836926114
- Conclusion: success.
- Code/run revision: 63688dd44dcb83043fd30b7cd27a9a0e241faa60.
- Artifact ID: 18276358862.
- Artifact SHA-256: 93e3118253fe7930504d97118dba0c665cd9bb6e68a5ef5578115412468ff7df.
- Source archive SHA-256 verified: adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- 108 DEV/VAL M1 months plus 2015-12 warm-up; 3,211,071 unique 2016–2024 rows after 11 identical cross-month duplicates removed.
- 105,661 complete 30-minute brackets and 2,344 TPO session profiles.
- Four families, 12 family/target DEV hypotheses, 2,851 trades; zero execution QA violations.
- 2025+ lockbox not used.

## Results

| Family | Target | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Initial-balance breakout | 1R | 114 | -0.088 | 0.839 | 33 | +0.091 | 1.200 |
| Initial-balance breakout | 2R | 114 | +0.079 | 1.123 | 33 | -0.091 | 0.870 |
| Initial-balance breakout | 3R | 114 | +0.123 | 1.171 | 33 | -0.152 | 0.808 |
| POC rejection | 1R | 229 | +0.004 | 1.009 | 72 | +0.167 | 1.400 |
| POC rejection | 2R | 228 | +0.079 | 1.123 | 72 | +0.208 | 1.349 |
| POC rejection | 3R | 228 | +0.123 | 1.171 | 72 | +0.333 | 1.500 |
| Prior value-area rejection | 1R | 208 | -0.029 | 0.944 | 53 | -0.208 | 0.656 |
| Prior value-area rejection | 2R | 208 | -0.048 | 0.930 | 53 | -0.094 | 0.865 |
| Prior value-area rejection | 3R | 208 | -0.019 | 0.975 | 53 | -0.094 | 0.878 |
| Value-area acceptance breakout | 1R | 196 | +0.061 | 1.130 | 46 | +0.130 | 1.300 |
| Value-area acceptance breakout | 2R | 196 | +0.209 | 1.350 | 46 | +0.304 | 1.538 |
| Value-area acceptance breakout | 3R | 196 | +0.265 | 1.388 | 46 | +0.478 | 1.759 |

## Statistical interpretation

- DEV simple-screen flags (n>=300, positive mean R, PF>1): 0/12.
- DEV one-sided moving-block bootstrap + Holm significant: 0/12.
- The most interesting descriptive row is value-area acceptance breakout 3R: DEV n=196, mean +0.265R, PF 1.388, 95% block CI [+0.0045R, +0.5417R], raw one-sided p=0.0305, Holm-adjusted p=0.3353. It fails the corrected significance threshold and is under the 300-trade screen.
- Its VAL result is 46 trades, mean +0.478R, PF 1.759; net mean under 0.05R cost stress is +0.428R. This is a small descriptive holdout sample, not confirmation.
- POC rejection 3R VAL is 72 trades, mean +0.333R/PF 1.50, but DEV evidence is weak and Holm-adjusted p=1.0.
- Prior value-area rejection is negative in both splits.
- No candidate selected; no parameter tuning performed on VAL.

## Construction and execution limits

- TPO: 30-minute brackets, 0.10 USD price bins, 00:00–24:00 America/New_York session, 70% value area. Only complete 30-row M1 brackets were used.
- Each TPO is inferred from the bracket's M1 low-high range, not observed tick-by-tick price path. This can overstate price levels actually visited within a bracket.
- This is TPO/time-at-price, not volume-at-price and not a pure price-action school.
- BID-only zero-spread proxy; no Ask verification, calibrated costs or scheduled-news exclusion.
- No global Romano–Wolf stepdown, nested parameter walk-forward, DSR/PBO/WFE or lockbox.
- Results remain provisional and do not establish profitability.

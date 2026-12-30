# DEV-only rolling-origin method-selection review

- Five annual folds; training window expands from 2016 through the year before each test year.
- Candidate eligibility: at least 200 training trades, positive training mean R and PF>1.
- Selection: highest training mean R, tie-break by PF then trade count.
- DEV years only. VAL 2023–2024 and 2025+ lockbox were excluded.
- Selected in 5/5 folds; next-year gross mean positive in 3/5; next-year mean after 0.05R penalty positive in 3/5.

| Train through | Test year | Selected family | TP | Train n | Train mean R | Train PF | Test n | Test mean R | Test PF | Test net 0.05R | Mean-R WFE proxy |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2017 | 2018 | wyckoff_spring_upthrust_proxy | 3R | 255 | +0.161 | 1.227 | 117 | +0.128 | 1.179 | +0.078 | 0.797 |
| 2018 | 2019 | wyckoff_spring_upthrust_proxy | 3R | 372 | +0.151 | 1.211 | 135 | +0.215 | 1.309 | +0.165 | 1.427 |
| 2019 | 2020 | double_top_bottom | 3R | 243 | +0.193 | 1.276 | 50 | +0.280 | 1.412 | +0.230 | 1.451 |
| 2020 | 2021 | double_top_bottom | 3R | 293 | +0.208 | 1.298 | 58 | -0.137 | 0.824 | -0.187 | -0.658 |
| 2021 | 2022 | double_top_bottom | 3R | 351 | +0.151 | 1.213 | 56 | -0.143 | 0.818 | -0.193 | -0.947 |

## Selection frequency
- Wyckoff spring/upthrust proxy: 2 folds.
- Double-top/bottom: 3 folds.

The WFE field is a mean-R ratio (test-year mean R divided by training mean R), not full equity-curve WFE. This is a family/target selection stability check; it does not tune signal parameters or replace fully nested bar-level walk-forward. Double-top/bottom failed in the final two test years. No strategy approval is implied.

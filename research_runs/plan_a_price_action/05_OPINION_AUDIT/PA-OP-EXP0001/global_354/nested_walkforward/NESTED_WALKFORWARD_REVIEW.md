# Plan A — DEV-only Rolling-Origin Method Selection

- Five rolling-origin folds; each test year is strictly later than its training window.
- Minimum training trades per candidate: 200.
- Selection rule: among candidates with positive training mean R and PF>1, choose the highest training mean R; tie-break by PF and trade count.
- DEV only. VAL 2023–2024 and 2025+ lockbox are not used.
- This tests family/target selection stability; it does not tune signal parameters or replace a fully nested bar-level walk-forward.

- Folds with a selected candidate: 5/5.
- Selected candidate had positive next-year gross mean in 3/5 folds.
- Selected candidate remained positive after 0.05R stress in 2/5 folds.

| Train through | Test year | Selected family | TP | Train n | Train mean R | Train PF | Test n | Test mean R | Test PF | Test net 0.05R | Mean-R WFE proxy |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2017 | 2018 | op_mtf_structure_continuation | 3 | 212 | 0.170 | 1.240 | 84 | 0.143 | 1.200 | 0.093 | 0.841 |
| 2018 | 2019 | dibs_hourly_inside_bar | 3 | 249 | 0.195 | 1.301 | 74 | 0.001 | 1.002 | -0.049 | 0.006 |
| 2019 | 2020 | double_top_bottom | 3 | 243 | 0.193 | 1.276 | 50 | 0.280 | 1.412 | 0.230 | 1.451 |
| 2020 | 2021 | double_top_bottom | 3 | 293 | 0.208 | 1.298 | 58 | -0.137 | 0.824 | -0.187 | -0.658 |
| 2021 | 2022 | double_top_bottom | 3 | 351 | 0.151 | 1.213 | 56 | -0.143 | 0.818 | -0.193 | -0.947 |

## Selection frequency

- double_top_bottom: selected in 3 fold(s)
- dibs_hourly_inside_bar: selected in 1 fold(s)
- op_mtf_structure_continuation: selected in 1 fold(s)

The Mean-R WFE proxy is the test-year mean R divided by training mean R; it is not a full equity-curve walk-forward efficiency measure. No strategy approval is implied. Five annual folds are a limited stability check; cross-family selection, residual dependence, cost calibration and lockbox validation remain material.

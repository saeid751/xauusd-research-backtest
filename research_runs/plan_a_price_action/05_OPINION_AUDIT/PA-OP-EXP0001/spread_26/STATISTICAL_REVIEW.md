# Price Action Batch — Statistical Review

- Candidate family/target tests: 333
- DEV-only simple screen flags (n>=300, mean R>0, PF>1): 70
- DEV-only Holm-adjusted p<0.05 among n>=300 eligible hypotheses: 0
- Under-300-trade hypotheses are exploratory only and assigned p=1 before Holm adjustment.
- Bootstrap: 2000 moving-block resamples, 5 business-day block length; seed 20261230.
- P-values are one-sided tests of positive mean R; hypotheses with fewer than 300 DEV trades are ineligible and assigned p=1.0; Holm correction is applied across all 333 DEV family/target tests.
- VAL is descriptive holdout only and was not used for candidate selection.
- Costs are stress scenarios in R per trade (0.05R, 0.10R, 0.20R), not broker-calibrated fees.

## DEV-only screen candidates

| Family | TP | DEV n | DEV mean R | DEV PF | Holm p (one-sided) | DEV 95% block CI |
|---|---:|---:|---:|---:|---:|---:|
| ytc_trend_pullback | 3R | 3186 | 0.136 | 1.190 | 0.1664 | [0.078, 0.196] |
| op_mtf_structure_continuation | 3R | 748 | 0.135 | 1.189 | 1.0000 | [0.006, 0.265] |
| m10_effort_result_continuation | 3R | 654 | 0.125 | 1.174 | 1.0000 | [-0.011, 0.266] |
| brooks_h1_h2 | 3R | 819 | 0.122 | 1.170 | 1.0000 | [0.011, 0.243] |
| m23_london_60m_orb_breakout | 3R | 985 | 0.113 | 1.158 | 1.0000 | [0.004, 0.227] |
| op_mtf_structure_continuation | 2R | 751 | 0.111 | 1.175 | 1.0000 | [0.004, 0.220] |
| double_top_bottom | 3R | 407 | 0.110 | 1.153 | 1.0000 | [-0.060, 0.271] |
| double_top_bottom | 2R | 413 | 0.104 | 1.165 | 1.0000 | [-0.029, 0.236] |
| dibs_hourly_inside_bar | 3R | 558 | 0.098 | 1.142 | 1.0000 | [-0.041, 0.238] |
| m23_ny_am_60m_orb_breakout | 3R | 576 | 0.095 | 1.138 | 1.0000 | [-0.033, 0.228] |
| ytc_trend_pullback | 2R | 3219 | 0.093 | 1.147 | 0.1664 | [0.045, 0.142] |
| mack_second_entry_proxy | 3R | 3488 | 0.092 | 1.126 | 0.4963 | [0.035, 0.148] |
| m10_effort_result_continuation | 2R | 658 | 0.090 | 1.141 | 1.0000 | [-0.022, 0.198] |
| dibs_hourly_inside_bar | 2R | 562 | 0.087 | 1.141 | 1.0000 | [-0.031, 0.201] |
| brooks_h1_h2 | 2R | 834 | 0.073 | 1.115 | 1.0000 | [-0.022, 0.170] |
| m23_ny_am_60m_orb_breakout | 2R | 576 | 0.071 | 1.113 | 1.0000 | [-0.048, 0.186] |
| brooks_l1_l2 | 3R | 736 | 0.071 | 1.096 | 1.0000 | [-0.053, 0.195] |
| double_top_bottom | 1R | 416 | 0.062 | 1.133 | 1.0000 | [-0.026, 0.152] |
| naked_m5_wammies_moolahs | 2R | 557 | 0.061 | 1.094 | 1.0000 | [-0.059, 0.177] |
| mack_second_entry_proxy | 2R | 3513 | 0.061 | 1.094 | 1.0000 | [0.017, 0.107] |
| ict_displacement_fvg | 3R | 2033 | 0.060 | 1.082 | 1.0000 | [-0.012, 0.138] |
| m24_trendline_break_retest | 2R | 1438 | 0.060 | 1.092 | 1.0000 | [-0.013, 0.135] |
| trend_pullback | 3R | 3463 | 0.059 | 1.081 | 1.0000 | [0.003, 0.114] |
| m24_trendline_break_retest | 3R | 1427 | 0.058 | 1.079 | 1.0000 | [-0.034, 0.155] |
| op_three_line_break_proxy | 3R | 3231 | 0.052 | 1.071 | 1.0000 | [-0.005, 0.111] |
| strat_122_revstrat | 3R | 1836 | 0.051 | 1.070 | 1.0000 | [-0.028, 0.128] |
| m10_effort_result_continuation | 1R | 670 | 0.051 | 1.107 | 1.0000 | [-0.029, 0.125] |
| joe_ross_123_breakout | 3R | 378 | 0.048 | 1.086 | 1.0000 | [-0.091, 0.190] |
| nial_fuller_fakey | 3R | 975 | 0.047 | 1.064 | 1.0000 | [-0.064, 0.158] |
| wedge_three_push | 3R | 1688 | 0.045 | 1.061 | 1.0000 | [-0.037, 0.126] |
| trading_range_edge_reversal | 1R | 513 | 0.045 | 1.094 | 1.0000 | [-0.036, 0.132] |
| ytc_trend_pullback | 1R | 3284 | 0.044 | 1.093 | 1.0000 | [0.012, 0.078] |
| strat_122_revstrat | 2R | 1852 | 0.044 | 1.067 | 1.0000 | [-0.022, 0.109] |
| m23_london_15m_orb_breakout | 3R | 1316 | 0.038 | 1.051 | 1.0000 | [-0.058, 0.133] |
| m23_ny_am_60m_orb_breakout | 1R | 576 | 0.038 | 1.078 | 1.0000 | [-0.043, 0.117] |
| m23_london_60m_orb_breakout | 2R | 985 | 0.037 | 1.056 | 1.0000 | [-0.050, 0.126] |
| engulfing_reversal | 2R | 3544 | 0.036 | 1.056 | 1.0000 | [-0.012, 0.086] |
| wyckoff_spring_upthrust_proxy | 3R | 971 | 0.034 | 1.046 | 1.0000 | [-0.084, 0.149] |
| dibs_hourly_inside_bar | 1R | 578 | 0.033 | 1.069 | 1.0000 | [-0.044, 0.109] |
| mack_second_entry_proxy | 1R | 3542 | 0.033 | 1.068 | 1.0000 | [-0.000, 0.062] |
| wedge_three_push | 1R | 1769 | 0.030 | 1.062 | 1.0000 | [-0.014, 0.076] |
| strat_122_revstrat | 1R | 1891 | 0.029 | 1.060 | 1.0000 | [-0.017, 0.073] |
| ict_displacement_fvg | 2R | 2053 | 0.028 | 1.043 | 1.0000 | [-0.033, 0.090] |
| strat_212_continuation | 3R | 1857 | 0.028 | 1.038 | 1.0000 | [-0.050, 0.102] |
| naked_m5_wammies_moolahs | 3R | 553 | 0.027 | 1.037 | 1.0000 | [-0.117, 0.180] |
| strat_312 | 3R | 1390 | 0.026 | 1.034 | 1.0000 | [-0.067, 0.120] |
| ict_displacement_fvg | 1R | 2109 | 0.025 | 1.052 | 1.0000 | [-0.017, 0.068] |
| wedge_three_push | 2R | 1712 | 0.025 | 1.038 | 1.0000 | [-0.037, 0.092] |
| joe_ross_123_breakout | 2R | 378 | 0.024 | 1.045 | 1.0000 | [-0.101, 0.151] |
| engulfing_reversal | 3R | 3528 | 0.024 | 1.033 | 1.0000 | [-0.035, 0.082] |
| trend_pullback | 2R | 3484 | 0.024 | 1.036 | 1.0000 | [-0.021, 0.067] |
| failed_breakout_reversal | 3R | 1099 | 0.022 | 1.030 | 1.0000 | [-0.088, 0.123] |
| m24_trendline_break_retest | 1R | 1453 | 0.021 | 1.044 | 1.0000 | [-0.031, 0.076] |
| fvg_continuation | 3R | 3456 | 0.020 | 1.027 | 1.0000 | [-0.036, 0.076] |
| naked_m5_last_kiss | 2R | 315 | 0.019 | 1.029 | 1.0000 | [-0.135, 0.177] |
| m24_trendline_bounce | 3R | 2373 | 0.017 | 1.023 | 1.0000 | [-0.055, 0.093] |
| op_three_line_break_proxy | 2R | 3267 | 0.017 | 1.025 | 1.0000 | [-0.028, 0.064] |
| m23_london_15m_orb_breakout | 2R | 1316 | 0.014 | 1.022 | 1.0000 | [-0.059, 0.094] |
| strat_212_continuation | 2R | 1869 | 0.011 | 1.017 | 1.0000 | [-0.053, 0.071] |
| op_mtf_structure_continuation | 1R | 772 | 0.010 | 1.021 | 1.0000 | [-0.062, 0.083] |
| naked_m5_last_kiss | 1R | 317 | 0.009 | 1.019 | 1.0000 | [-0.101, 0.123] |
| mean_reversion_z2 | 1R | 355 | 0.008 | 1.017 | 1.0000 | [-0.101, 0.118] |
| m25_no_demand | 3R | 371 | 0.008 | 1.010 | 1.0000 | [-0.163, 0.185] |
| m23_london_60m_orb_breakout | 1R | 985 | 0.007 | 1.014 | 1.0000 | [-0.054, 0.068] |
| brooks_l1_l2 | 2R | 748 | 0.007 | 1.010 | 1.0000 | [-0.099, 0.111] |
| op_causal_motif_knn | 1R | 1255 | 0.006 | 1.011 | 1.0000 | [-0.048, 0.062] |
| brooks_h1_h2 | 1R | 860 | 0.002 | 1.005 | 1.0000 | [-0.064, 0.064] |
| volatility_expansion | 3R | 2389 | 0.002 | 1.003 | 1.0000 | [-0.070, 0.074] |
| engulfing_reversal | 1R | 3563 | 0.001 | 1.003 | 1.0000 | [-0.031, 0.033] |
| brooks_l1_l2 | 1R | 773 | 0.001 | 1.003 | 1.0000 | [-0.067, 0.071] |

## VAL descriptive leaders

| Family | TP | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|
| volman_tipping_point_m1_proxy | 3R | 2 | 3.000 | inf |
| volman_tipping_point_m1_proxy | 2R | 2 | 2.000 | inf |
| m23_ny_am_60m_failed_breakout_reversal | 2R | 2 | 2.000 | inf |
| m25_buying_climax | 1R | 3 | 1.000 | inf |
| volman_tipping_point_m1_proxy | 1R | 2 | 1.000 | inf |

## Cost stress for DEV-Holm-significant hypotheses

| Family | TP | VAL gross mean R | VAL PF | VAL net 0.05R | VAL net 0.10R | VAL net 0.20R |
|---|---:|---:|---:|---:|---:|---:|

## Snapshot-cost adjusted DEV inference

- Scenario: 26 points; point value: 1 USD per point per lot; contract size: 100 oz per lot; swap=0.
- This is a fixed-spread snapshot sensitivity, not a timestamp-aligned historical replay. The M1 archive spread field may be a per-bar minimum; real-tick Bid/Ask history is required for exact execution costs.
- DEV net simple flags (n>=300, net mean R>0, net PF>1): 0.
- DEV net Holm-significant hypotheses: 0.

| Family | TP | DEV n | DEV net mean R | DEV net PF | Net Holm p | VAL net mean R | VAL net PF |
|---|---:|---:|---:|---:|---:|---:|---:|

## Interpretation

This is a first-pass dependent-day moving-block bootstrap and Holm correction across the 333 family/target DEV hypotheses. It does not replace Romano–Wolf stepdown, nested walk-forward, Deflated Sharpe, PBO, WFE or lockbox validation. No strategy is approved by this report.

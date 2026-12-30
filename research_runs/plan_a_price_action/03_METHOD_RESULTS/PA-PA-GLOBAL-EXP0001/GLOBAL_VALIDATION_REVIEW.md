# Global price-action validation — PA-PA-GLOBAL-EXP0001

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52796523844 — success.
- Artifact ID: `18260441303`; SHA-256: `8aed8c74490ea82e9ba003a9c625d10e44a9bba07b97d0e93eec5f2ff43cdceb`.
- Code revision: `0a253cd231cce69af493ad60c6981f8566c622dd`.
- Inputs: completed 19-family PA portfolio artifact plus corrected Brooks EXP0002 portfolio artifact; no new raw-data download.
- Statistical universe: 78 family/target candidates (57 from the 19-family batch + 21 Brooks variants).
- 33 candidates passed the simple DEV screen; only 2/78 survived one-sided 5-day moving-block bootstrap with Holm correction at 0.05.

## Global DEV survivors

| Method | Target | DEV trades | DEV mean R | DEV PF | Holm p | 95% block CI |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend-pullback proxy | 3R | 3,186 | +0.136 | 1.190 | 0.0390 | [+0.073, +0.199] |
| YTC trend-pullback proxy | 2R | 3,219 | +0.093 | 1.147 | 0.0390 | [+0.044, +0.141] |

Brooks H1/H2 3R had DEV mean +0.122R and PF 1.170, but Holm p=1.000 in the combined 78-test universe. Mack second-entry 3R also failed after correction (Holm p=0.0760).

## VAL cost stress — selected YTC candidates

| Method | Target | VAL trades | Gross mean R | PF | Net mean at 0.05R |
|---|---:|---:|---:|---:|---:|
| YTC trend pullback | 2R | 927 | +0.016 | 1.024 | -0.034 |
| YTC trend pullback | 3R | 916 | +0.035 | 1.047 | -0.015 |

Both DEV-selected variants turn negative under the 0.05R-per-trade stress. The gross VAL edge is too small to support approval.

## DEV-only rolling-origin selection

Five annual folds selected a candidate in 5/5 folds. The selected candidate was positive in the next year in 3/5 folds and positive after 0.05R stress in 3/5 folds.

| Train through | Test year | Selected family | TP | Test trades | Test mean R | Test PF | Net mean at 0.05R |
|---:|---:|---|---:|---:|---:|---:|---:|
| 2017 | 2018 | Wyckoff spring/upthrust proxy | 3R | 117 | +0.128 | 1.179 | +0.078 |
| 2018 | 2019 | Wyckoff spring/upthrust proxy | 3R | 135 | +0.215 | 1.309 | +0.165 |
| 2019 | 2020 | Double-top/bottom | 3R | 50 | +0.280 | 1.412 | +0.230 |
| 2020 | 2021 | Double-top/bottom | 3R | 58 | -0.137 | 0.824 | -0.187 |
| 2021 | 2022 | Double-top/bottom | 3R | 56 | -0.143 | 0.818 | -0.193 |

Selection switched from Wyckoff to double-top/bottom; the latter failed in both 2021 and 2022. This is a limited family/target rolling-origin check, not a fully nested bar-level walk-forward and not proof of stability. The reported WFE is only the test-year mean-R / train mean-R proxy, not full equity-curve WFE.

## Verdict

`GLOBAL_RESEARCH_ONLY — NOT_APPROVED`. No setup is approved as profitable. Both global DEV survivors fail the simple VAL cost stress; rolling-origin selections are not consistently positive. VAL was descriptive only and 2025+ lockbox was not used.

Remaining limitations: BID-only zero-spread proxy, no independent Ask verification, calibrated commission/slippage/swap/latency, scheduled-news exclusion, Romano–Wolf stepdown, full nested parameter selection, DSR/PBO/WFE and lockbox validation. Five annual folds do not establish robustness.

# Global price-action validation — PA-PA-GLOBAL-EXP0002

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52799216479 — completed successfully.
- Artifact ID: `18261232803`; SHA-256: `ecb659a68ccafa5439d5c6c242b7e71bde07ac4bef3aebf78d9566a799ed3606`.
- Code revision: `22c44d4a3a17c3b6ba2590dab7578c42e4bad2b0`.
- Inputs: 23-family PA-PA-BATCH-EXP0004 artifact + corrected Al Brooks EXP0002 artifact; no raw archive download.
- Combined universe: 90 family/target hypotheses (69 from 23-family batch + 21 Brooks variants).
- 39 passed the simple DEV screen; only 2/90 survived the first-pass one-sided 5-business-day moving-block bootstrap with Holm correction at 0.05.

## Global DEV survivors

| Method | Target | DEV trades | DEV mean R | DEV PF | Holm p | 95% block CI |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend-pullback proxy | 3R | 3,186 | +0.136 | 1.190 | 0.0450 | [+0.077, +0.196] |
| YTC trend-pullback proxy | 2R | 3,219 | +0.093 | 1.147 | 0.0450 | [+0.046, +0.139] |

Brooks H1/H2 3R (DEV n=819, mean +0.122R, PF 1.170) and double-top/bottom 3R (DEV n=407, mean +0.110R, PF 1.153) do not survive correction across the 90-test universe. Mack second-entry 3R also fails (Holm p=0.0880).

## VAL cost stress for the two global DEV survivors

| Method | Target | VAL trades | Gross mean R | PF | Net mean at 0.05R | Net mean at 0.10R | Net mean at 0.20R |
|---|---:|---:|---:|---:|---:|---:|---:|
| YTC trend pullback | 2R | 927 | +0.016 | 1.024 | -0.034 | -0.084 | -0.184 |
| YTC trend pullback | 3R | 916 | +0.035 | 1.047 | -0.015 | -0.065 | -0.165 |

Both candidates lose positive expectancy at the 0.05R stress. The baseline remains the user's zero-spread proxy; these are separate hypothetical R-based penalties, not measured broker costs.

## DEV-only rolling-origin method selection

Five annual folds selected a candidate in 5/5 folds. The selected candidate was positive in the next year in 3/5 folds and positive after 0.05R stress in 3/5 folds.

| Train through | Test year | Selected family | TP | Test trades | Test mean R | Test PF | Net mean at 0.05R |
|---:|---:|---|---:|---:|---:|---:|---:|
| 2017 | 2018 | Wyckoff spring/upthrust proxy | 3R | 117 | +0.128 | 1.179 | +0.078 |
| 2018 | 2019 | Wyckoff spring/upthrust proxy | 3R | 135 | +0.215 | 1.309 | +0.165 |
| 2019 | 2020 | Double-top/bottom | 3R | 50 | +0.280 | 1.412 | +0.230 |
| 2020 | 2021 | Double-top/bottom | 3R | 58 | -0.137 | 0.824 | -0.187 |
| 2021 | 2022 | Double-top/bottom | 3R | 56 | -0.143 | 0.818 | -0.193 |

Selection switched from Wyckoff to double-top/bottom; double-top/bottom failed in both final test years. The reported WFE is a mean-R ratio proxy, not full equity-curve WFE. This is family/target selection stability, not fully nested parameter optimization.

## Verdict

`GLOBAL_RESEARCH_ONLY — NOT_APPROVED`. No setup is approved as profitable. Both global DEV survivors fail the 0.05R VAL cost stress; rolling-origin selections are not consistently positive. VAL was descriptive only and 2025+ lockbox was not used.

Remaining limits: BID-only zero-spread proxy without independent Ask verification; no calibrated commission/slippage/swap/latency or scheduled-news exclusion; no Romano–Wolf stepdown, full nested parameter walk-forward, DSR/PBO/full equity-curve WFE or lockbox validation.

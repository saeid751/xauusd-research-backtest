# M12 The Strat — PA-M12-EXP0001 results

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52797519367 — success.
- Artifact ID: `18261635050`; SHA-256: `9c9a62334406cd931b5f0019c6a1ce08ebbe15102c86dc771f2d047f27822695`.
- Code revision: `8b1c2d788e990fbb650af6cb782edee4032b9c9b`.
- 108 months of M1 BID source; portfolio signals are M5 bar-based, executed on next-observed M1 open.
- 4 bar-sequence proxies; 12 family/target variants; all were tested in DEV and VAL.
- Full timeframe continuity, broadening formations, native breakout-at-trigger entry, native The Strat stop placement, 2-2 reversal and extended combinations were not reproduced. Shared Plan A confirmed M5 swing stops and close-confirmed signals were used instead.

## Portfolio results

| Pattern | TP | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF | VAL net mean at 0.05R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2-1-2 continuation | 1R | 1,910 | -0.0188 | 0.963 | 512 | +0.0352 | 1.073 | -0.0148 |
| 2-1-2 continuation | 2R | 1,869 | +0.0110 | 1.017 | 504 | +0.0417 | 1.064 | -0.0083 |
| 2-1-2 continuation | 3R | 1,857 | +0.0280 | 1.038 | 497 | -0.0262 | 0.965 | -0.0762 |
| 2-1-2 reversal | 1R | 3,094 | -0.0233 | 0.955 | 824 | -0.0291 | 0.943 | -0.0791 |
| 2-1-2 reversal | 2R | 3,052 | -0.0146 | 0.978 | 808 | -0.0347 | 0.949 | -0.0847 |
| 2-1-2 reversal | 3R | 3,019 | -0.0024 | 0.997 | 800 | -0.0050 | 0.993 | -0.0550 |
| 3-1-2 | 1R | 1,424 | -0.0169 | 0.967 | 381 | -0.0131 | 0.974 | -0.0631 |
| 3-1-2 | 2R | 1,403 | -0.0073 | 0.989 | 375 | +0.0800 | 1.125 | +0.0300 |
| 3-1-2 | 3R | 1,390 | +0.0256 | 1.034 | 373 | +0.1260 | 1.175 | +0.0760 |
| 1-2-2 RevStrat | 1R | 1,891 | +0.0291 | 1.060 | 524 | -0.0496 | 0.905 | -0.0996 |
| 1-2-2 RevStrat | 2R | 1,852 | +0.0436 | 1.067 | 515 | -0.0155 | 0.977 | -0.0655 |
| 1-2-2 RevStrat | 3R | 1,836 | +0.0514 | 1.070 | 510 | +0.0431 | 1.058 | -0.0069 |

## Statistical decision

- 69 total family/target candidates across the 23-family batch; 25 simple DEV flags.
- None of the 12 The Strat variants survived Holm correction (all adjusted p = 1.0).
- 3-1-2 at 3R has the strongest VAL mean (+0.126R, PF 1.175), but its DEV mean is only +0.0256R, 95% block CI [-0.0674, +0.1149], one-sided p 0.2689 and Holm p 1.0. This is a holdout-only result and cannot be selected.
- 1-2-2 RevStrat 3R is mildly positive gross in both splits, but VAL net mean is -0.0069R at 0.05R cost stress and its DEV confidence interval crosses zero.
- 2-1-2 reversal is negative in both splits.

## Verdict

`PROXY_TESTED — NOT_APPROVED`. No The Strat proxy establishes a robust edge. The strongest VAL result does not survive DEV-only inference. The test is a controlled OHLC proxy, not a faithful reproduction of native The Strat execution.

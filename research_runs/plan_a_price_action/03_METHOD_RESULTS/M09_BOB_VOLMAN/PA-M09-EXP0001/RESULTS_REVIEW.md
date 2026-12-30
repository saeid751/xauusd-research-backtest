# M09 Bob Volman — M1 Proxy Results

## Run
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52795443770
- Artifact: 18260171949; SHA-256 41737aa890a69321774105983405ae938fb0261e32ca9a2abc96b75640cf4adc.
- This is a labelled M1 OHLC proxy experiment; the original 70-tick chart method is not reproduced.

## First Break M1 proxy
| Target | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---:|---:|---:|---:|---:|---:|---:|
| 1R | 146 | +0.041 | 1.086 | 52 | +0.077 | 1.167 |
| 2R | 145 | -0.048 | 0.929 | 52 | -0.135 | 0.811 |
| 3R | 145 | +0.021 | 1.028 | 52 | 0.000 | 1.000 |

## Tipping Point M1 proxy
| Target | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---:|---:|---:|---:|---:|---:|---:|
| 1R | 13 | +0.231 | 1.600 | 2 | +1.000 | inf |
| 2R | 13 | -0.077 | 0.889 | 2 | +2.000 | inf |
| 3R | 13 | +0.231 | 1.333 | 2 | +3.000 | inf |

## Verdict
INCONCLUSIVE — sample sizes are too small, especially Tipping Point (2 VAL trades per target). Do not interpret the tiny VAL sample as a successful setup. Exact Volman tick-chart execution remains untested; this proxy does not establish Volman method performance.

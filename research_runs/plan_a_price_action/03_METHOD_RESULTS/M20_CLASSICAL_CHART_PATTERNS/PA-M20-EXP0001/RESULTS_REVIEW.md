# M20 — Classical Western Chart Patterns (EXP0001)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52847616817 — success.
- Artifact: `18281605527`; artifact digest SHA-256 `3733a3d0b59bbaeb48983768336c9cda53cffae963f88e3ba1a0cb294c287a96`.
- Source: pinned LiteFinance XAUUSD_l M1 archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed; zero conflicting duplicate groups.
- 640,570 complete M5 bars; 82,923 confirmed swing highs and 83,174 swing lows; 66,960 breakout candidates; 11,504 pattern signals; 1,493 executed trades across 12 family/target/split portfolios.
- Four families: head-and-shoulders/inverse (1,053 signals), triangle breakout (860), flag/pennant continuation (1,092), rectangle breakout (8,499).
- Trade QA: zero violations. 2025+ lockbox untouched.

## DEV and VAL results

| Family | TP | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Head-and-shoulders | 1R | 27 | +0.259 | 1.700 | 6 | -0.333 | 0.500 |
| Head-and-shoulders | 2R | 27 | +0.333 | 1.600 | 6 | -0.500 | 0.400 |
| Head-and-shoulders | 3R | 27 | +0.185 | 1.263 | 6 | -0.333 | 0.600 |
| Triangle breakout | 1R | 27 | -0.259 | 0.588 | 12 | 0.000 | 1.000 |
| Triangle breakout | 2R | 27 | -0.333 | 0.571 | 12 | 0.000 | 1.000 |
| Triangle breakout | 3R | 27 | -0.259 | 0.682 | 12 | -0.333 | 0.600 |
| Flag/pennant | 1R | 81 | +0.062 | 1.132 | 33 | -0.030 | 0.941 |
| Flag/pennant | 2R | 80 | -0.175 | 0.759 | 33 | +0.091 | 1.143 |
| Flag/pennant | 3R | 80 | -0.250 | 0.692 | 33 | +0.091 | 1.125 |
| Rectangle breakout | 1R | 245 | -0.037 | 0.929 | 69 | +0.014 | 1.029 |
| Rectangle breakout | 2R | 243 | -0.049 | 0.928 | 69 | 0.000 | 1.000 |
| Rectangle breakout | 3R | 242 | +0.034 | 1.046 | 69 | +0.043 | 1.059 |

## Statistical and stability review

- 0/12 DEV variants passed the minimum-300-trade simple screen; therefore 0/12 were eligible for Holm significance or Romano–Wolf/DSR inference.
- No candidate survived Holm or Romano–Wolf. PBO output 0.0000 is not evidence of low overfitting: the sample eligibility rules left only 252 valid combinations and the candidate pool was too sparse for meaningful selection.
- Five-fold rolling-origin selection chose a candidate in only 1/5 folds. The only selected case was rectangle 3R: train n=202, mean +0.100R, PF 1.138; next-year test n=40, mean -0.300R, PF 0.636; net after 0.05R = -0.350R.
- Best DEV descriptive H&S results are based on 27 trades and reverse in VAL. Flag/pennant 2R/3R VAL means are only +0.091R on 33 trades and are negative in DEV. Rectangle 3R DEV/VAL means are small and fail minimum sample and inference gates.
- Verdict: **NOT_APPROVED**. No candidate demonstrates a validated edge.

## Limitations
Mechanical OHLC proxies only; H&S/triangle/flag/rectangle recognition is not discretionary textbook interpretation. BID-only zero-spread proxy, no independent Ask, calibrated costs, news exclusions or lockbox. Results remain correlated with M01/M07 and require the final global multiple-testing correction.

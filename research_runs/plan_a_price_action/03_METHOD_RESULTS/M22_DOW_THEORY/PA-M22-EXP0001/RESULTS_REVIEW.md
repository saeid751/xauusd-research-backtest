# M22 — Dow Theory Single-Instrument Adaptation (EXP0001)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52848531809 — success.
- Artifact: `18279674131`; digest SHA-256 `31305b101591906f408658aecadb1d8ac5f4afa9e1fca1292979652c57d54886`.
- Source: pinned LiteFinance XAUUSD_l M1 archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months; 3,211,071 unique rows after 11 identical copies removed; zero conflicting duplicates.
- H1 bars: 51,116; confirmed swing highs 6,863; lows 7,056; 2,465 eligible signals; 885 trades.
- Trade QA: zero violations. 2025+ lockbox untouched.

## Results

| Family | TP | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary swing continuation | 1R | 71 | +0.048 | 1.105 | 25 | -0.043 | 0.910 |
| Primary swing continuation | 2R | 71 | +0.122 | 1.229 | 25 | +0.010 | 1.018 |
| Primary swing continuation | 3R | 71 | +0.107 | 1.189 | 25 | +0.093 | 1.167 |
| Secondary reaction entry | 1R | 146 | -0.010 | 0.979 | 30 | -0.088 | 0.834 |
| Secondary reaction entry | 2R | 146 | +0.024 | 1.041 | 30 | -0.233 | 0.667 |
| Secondary reaction entry | 3R | 146 | +0.081 | 1.133 | 30 | -0.185 | 0.736 |
| Confirmed swing reversal | 1R | 17 | -0.480 | 0.329 | 6 | -0.333 | 0.500 |
| Confirmed swing reversal | 2R | 17 | -0.320 | 0.552 | 6 | -0.142 | 0.788 |
| Confirmed swing reversal | 3R | 17 | -0.299 | 0.582 | 6 | +0.025 | 1.038 |

## Statistical and stability review

- 0/9 DEV variants passed the minimum-300-trade screen; 0/9 Holm-significant. No inferentially eligible variants for Romano–Wolf/DSR.
- Five rolling-origin folds selected no candidate; there is no evidence of a stable candidate under the registered training gate.
- Primary swing continuation 2R/3R has positive DEV means but only 71 trades and weak/near-flat VAL results; secondary reaction 3R turns negative in VAL. All variants remain exploratory.
- Verdict: **NOT_APPROVED**.

## Fidelity limitation
This is a Dow-inspired single-instrument swing-structure adaptation, not strict classical Dow Theory. It cannot apply the original confirmation between Industrial and Transportation averages; it also uses mechanical H1 pivots rather than a full primary/secondary/minor historical interpretation. BID-only zero-spread proxy, no independent Ask, costs, volume confirmation, scheduled-news exclusions or lockbox.

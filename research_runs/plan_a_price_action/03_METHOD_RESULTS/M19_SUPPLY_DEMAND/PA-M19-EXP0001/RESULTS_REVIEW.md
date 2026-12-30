# M19 — Classical Supply/Demand first retest (EXP0001)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52846461030
- Artifact: `18279989349`; ZIP SHA-256 `480a799a85212989c37a7bc5d15ae4c07f6afd4716c09f8beae4e45daafb9d99`.
- Source: LiteFinance XAUUSD_l M1, SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed.
- H1 bars: 51,116. Zones created: 1,934; first retests: 520; invalidated: 628; expired: 786.
- Demand signals: 287; supply signals: 233.
- 306 portfolio executions summed across family/target/split variants; zero H1 causal QA violations.
- Six hypotheses (2 families × 3 targets); 0 DEV simple flags because all variants are far below 300 DEV trades; 0 Holm/Romano–Wolf survivors; 0 valid CSCV combinations; no rolling-origin candidate.

## Results

| Family | TP | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Demand first retest | 1R | 41 | +0.063 | 1.139 | 12 | 0.000 | 1.000 |
| Demand first retest | 2R | 41 | +0.222 | 1.440 | 12 | 0.000 | 1.000 |
| Demand first retest | 3R | 41 | +0.262 | 1.495 | 12 | -0.537 | 0.356 |
| Supply first retest | 1R | 42 | -0.023 | 0.953 | 7 | -0.714 | 0.167 |
| Supply first retest | 2R | 42 | +0.021 | 1.035 | 7 | -1.000 | 0.000 |
| Supply first retest | 3R | 42 | +0.073 | 1.120 | 7 | -1.000 | 0.000 |

The attractive DEV demand 2R/3R means are based on only 41 trades each and do not persist in the 12-trade VAL sample. They are exploratory observations, not evidence of an edge. No supply or demand setup is approved.

## Limitations
The method is a deterministic base/departure/fresh-first-retest proxy, not a discretionary Sam Seiden replication. Entry is at next M1 open after completed H1 rejection, not a resting limit order at the proximal boundary. BID-only zero-spread; no Ask verification, calibrated costs or scheduled-news exclusions. Lockbox untouched.

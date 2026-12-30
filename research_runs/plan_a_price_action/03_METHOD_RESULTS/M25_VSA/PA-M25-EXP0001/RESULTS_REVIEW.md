# M25 — Tom Williams-Style VSA (EXP0001)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52850628046 — success.
- Artifact: `18280899463`; digest SHA-256 `88a6656a839cc1a2bae3cda85e05bed561b5de03c22556200b87730f65256e5a`.
- Source: pinned LiteFinance XAUUSD_l M1 archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed; zero conflicting duplicate groups.
- Six VSA-style patterns; 10,076 signals; 3,744 trades; zero execution QA violations.
- 2025+ lockbox untouched.

## DEV and VAL results

| Family | TP | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| No Demand | 1R | 373 | -0.003 | 0.995 | 86 | -0.186 | 0.686 |
| No Demand | 2R | 371 | -0.030 | 0.956 | 86 | -0.128 | 0.820 |
| No Demand | 3R | 371 | +0.008 | 1.010 | 85 | -0.247 | 0.696 |
| No Supply | 1R | 333 | -0.090 | 0.834 | 92 | +0.043 | 1.091 |
| No Supply | 2R | 332 | -0.063 | 0.909 | 92 | +0.141 | 1.228 |
| No Supply | 3R | 331 | -0.087 | 0.887 | 91 | +0.099 | 1.136 |
| Stopping Volume | 1R | 21 | +0.333 | 2.000 | 5 | +0.200 | 1.500 |
| Stopping Volume | 2R | 21 | +0.571 | 2.200 | 5 | +0.800 | 3.000 |
| Stopping Volume | 3R | 21 | -0.048 | 0.938 | 5 | +0.600 | 2.000 |
| Buying Climax | 1R | 16 | +0.125 | 1.286 | 3 | +1.000 | Inf |
| Buying Climax | 2R | 16 | -0.063 | 0.909 | 3 | +1.000 | 4.000 |
| Buying Climax | 3R | 16 | +0.250 | 1.364 | 3 | +0.333 | 1.500 |
| Upthrust | 1R | 118 | -0.102 | 0.815 | 37 | +0.081 | 1.176 |
| Upthrust | 2R | 118 | -0.059 | 0.914 | 37 | +0.054 | 1.083 |
| Upthrust | 3R | 118 | -0.153 | 0.806 | 37 | +0.081 | 1.111 |
| Spring | 1R | 133 | +0.053 | 1.111 | 34 | +0.176 | 1.429 |
| Spring | 2R | 133 | +0.083 | 1.129 | 34 | +0.412 | 1.778 |
| Spring | 3R | 133 | +0.053 | 1.071 | 34 | +0.294 | 1.435 |

## Statistical and stability review

- 1/18 DEV variants passed the simple descriptive screen (No Demand 3R, n=371, mean +0.008R, PF 1.010); 0/18 Holm-significant.
- Romano–Wolf stepdown survivors: 0.
- Highest approximate DSR: 0.0384; CSCV PBO: 0.1548.
- No rolling-origin candidate selected in any of the five folds because no candidate met the minimum training sample and positive-mean/PF gate.
- Strong-looking VAL means for Stopping Volume, Buying Climax and Spring are based on 3–34 trades and are not inferential evidence.
- Verdict: **NOT_APPROVED**. No validated edge.

## Volume semantics and fidelity
M25 uses only broker `tick_volume`, a quote/tick activity count. It is not consolidated traded volume or exchange volume. The `real_volume` field was excluded. These are deterministic VSA-inspired OHLC/tick-activity proxies, not full discretionary Tom Williams VSA. BID-only zero-spread proxy; no Ask verification, calibrated costs, news exclusions or lockbox.

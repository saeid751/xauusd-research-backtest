# M21 — Japanese Candlestick Price Action (EXP0001)

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52847949020 — success.
- Artifact: `18281257375`; digest SHA-256 `7176205f895e02eff147a98f260aa4f4a4543c98dea21f9643d879beedebdfba`.
- Source: pinned LiteFinance XAUUSD_l M1 archive SHA-256 `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`; 108 months, 3,211,071 unique rows after 11 identical copies removed; zero conflicting duplicate groups.
- Eight families; 29,854 eligible signals with confirmed swing stops; 5,425 executed trades across 24 family/target/split portfolios.
- Execution QA: zero violations. 2025+ lockbox untouched.

## DEV and VAL observations

| Family | TP | DEV n | DEV mean R | DEV PF | VAL n | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hammer | 1R | 236 | -0.008 | 0.983 | 70 | +0.086 | 1.188 |
| Hammer | 2R | 236 | -0.021 | 0.969 | 70 | +0.243 | 1.415 |
| Hammer | 3R | 235 | +0.004 | 1.006 | 70 | +0.429 | 1.667 |
| Shooting star | 1R | 256 | +0.016 | 1.032 | 58 | -0.276 | 0.568 |
| Shooting star | 2R | 256 | -0.039 | 0.943 | 58 | -0.328 | 0.578 |
| Shooting star | 3R | 256 | +0.047 | 1.063 | 58 | -0.517 | 0.412 |
| Morning star | 1R | 127 | -0.008 | 0.984 | 35 | +0.029 | 1.059 |
| Morning star | 2R | 127 | -0.102 | 0.854 | 35 | +0.200 | 1.333 |
| Morning star | 3R | 127 | -0.118 | 0.848 | 35 | +0.029 | 1.038 |
| Evening star | 1R | 126 | +0.016 | 1.032 | 44 | -0.136 | 0.760 |
| Evening star | 2R | 126 | +0.095 | 1.150 | 44 | -0.045 | 0.933 |
| Evening star | 3R | 126 | +0.079 | 1.109 | 44 | +0.091 | 1.125 |
| Bullish harami | 1R | 233 | +0.013 | 1.026 | 65 | +0.108 | 1.241 |
| Bullish harami | 2R | 232 | +0.009 | 1.013 | 65 | +0.246 | 1.421 |
| Bullish harami | 3R | 230 | +0.009 | 1.012 | 64 | +0.125 | 1.174 |
| Bearish harami | 1R | 251 | -0.044 | 0.916 | 72 | -0.139 | 0.756 |
| Bearish harami | 2R | 251 | -0.032 | 0.953 | 71 | -0.155 | 0.784 |
| Bearish harami | 3R | 251 | -0.007 | 0.991 | 71 | -0.380 | 0.550 |
| Piercing line | 1R | 92 | +0.043 | 1.091 | 33 | +0.212 | 1.538 |
| Piercing line | 2R | 92 | +0.043 | 1.067 | 33 | +0.455 | 1.882 |
| Piercing line | 3R | 92 | +0.130 | 1.182 | 33 | +0.455 | 1.714 |
| Dark-cloud cover | 1R | 86 | +0.070 | 1.150 | 27 | +0.037 | 1.077 |
| Dark-cloud cover | 2R | 86 | +0.221 | 1.373 | 27 | -0.111 | 0.842 |
| Dark-cloud cover | 3R | 86 | +0.163 | 1.230 | 27 | -0.407 | 0.522 |

## Statistical and stability review

- 0/24 DEV variants passed the minimum-300-trade screen; 0/24 Holm-significant and 0 Romano–Wolf survivors.
- CSCV PBO 0.7341; this is a warning of unstable selection among the limited candidate set, not a direct probability of future loss.
- Five rolling-origin folds selected a candidate in only 1/5 folds. The only selected case was bearish harami 3R: train n=209, mean +0.078R, PF 1.108; next-year test n=42, mean -0.429R, PF 0.500; net after 0.05R = -0.479R.
- The strongest descriptive VAL values (piercing line 2R/3R and hammer 3R) are based on only 33 and 70 trades respectively, while their DEV samples are below the inference minimum and do not pass selection.
- Verdict: **NOT_APPROVED**. No validated edge.

## Limitations
Nison-style candle rules are deterministic OHLC proxies, not discretionary chart reading. BID-only zero-spread proxy; no independent Ask, calibrated costs, scheduled-news exclusions or lockbox. Candlestick hypotheses overlap with M02/M08/M16 and must be included in the global multiple-testing universe.

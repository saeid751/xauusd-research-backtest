# M10 VPA — PA-M10-EXP0001 Results Review

## Verdict

**COMPLETED_PROVISIONAL — NOT_APPROVED.** Five tick-activity/price-response hypotheses were tested. None survived DEV-only Holm correction. No profitable VPA setup is established.

## Immutable run evidence

- GitHub Actions: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52835465342
- Run conclusion: success.
- Code/run revision: 8ba714908e788c8f13093e5c89ba870fc72bba40.
- Artifact ID: 18275527595.
- Artifact ZIP SHA-256: 9e3389ef6eaa54c9fc3ac0aedf7ad6110e38844f11322c1a590ccc7f347622fc.
- Artifact: plan-a-m10-tick-volume-vpa-exp0001-20261231.zip.
- Source archive SHA-256 verified: adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- Source: 108 M1 months (2016-01..2024-12), 3,211,071 unique rows after 11 identical cross-month duplicates removed; zero conflicting duplicate groups.
- 640,570 complete M5 bars. Tick volume was summed from the five observed M1 rows; incomplete M5 buckets were excluded.

## Five independent hypotheses

| Family | Eligible M5 signals | DEV trades | DEV mean R | DEV PF | VAL trades | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| Effort/result continuation | 27,167 | 670 / 658 / 654 (1R/2R/3R) | +0.051 / +0.090 / +0.125 | 1.107 / 1.141 / 1.174 | 179 / 174 / 173 | -0.117 / -0.138 / -0.029 | 0.790 / 0.806 / 0.962 |
| Low-volume pullback | 2,306 | 216 / 216 / 215 | -0.083 / -0.056 / +0.005 | 0.846 / 0.919 / 1.006 | 49 / 49 / 49 | +0.224 / +0.286 / +0.143 | 1.579 / 1.500 / 1.200 |
| Volume climax reversal | 5,659 | 213 / 210 / 209 | -0.080 / +0.014 / -0.005 | 0.852 / 1.022 / 0.994 | 47 / 47 / 47 | -0.106 / -0.106 / +0.191 | 0.808 / 0.848 / 1.273 |
| High-volume absorption | 59 | 0 / 0 / 0 | — | — | 0 / 0 / 0 | — | — |
| Tick-volume divergence | 2,090 | 34 / 34 / 34 | 0.000 / +0.235 / +0.412 | 1.000 / 1.400 / 1.636 | 17 / 17 / 17 | -0.059 / -0.118 / -0.294 | 0.889 / 0.833 / 0.643 |

Trade totals across all family/target/split portfolios: 4,228. The high-volume-absorption hypothesis generated 59 eligible M5 signals but no executed trades after structural-stop eligibility; it is a zero-trade result, not a successful strategy.

## Statistical review

- 15 DEV family/target hypotheses.
- 3 passed the simple DEV screen (n>=300, positive mean R, PF>1): effort/result continuation at 1R/2R/3R.
- 0/15 survived one-sided moving-block bootstrap plus Holm correction.
- Effort/result continuation 3R had DEV mean +0.125R, but its DEV 95% block CI was [-0.014R, +0.264R], Holm-adjusted p=0.6972, and VAL mean was -0.029R.
- Effort/result continuation 2R/1R Holm-adjusted p-values were 0.8676/1.0000.
- Low-volume pullback 2R VAL mean +0.286R/PF 1.50 is only 49 descriptive holdout trades and is negative in DEV (-0.056R/PF 0.919); it was not selected and cannot be promoted.
- The other positive-looking VAL rows are also unsupported by DEV inference and/or have small samples.
- 0.05R/0.10R/0.20R per-trade cost stress was applied. No candidate meets the pre-registered acceptance gate.

## Execution QA

- 4,228 trades across the five families and 1R/2R/3R targets.
- Zero violations reported by the shared trade validator.
- Confirmed M5 swing stop; 0.5–2.0 ATR eligibility; next-observed M1 entry; max two trades/day; daily loss floor -2R; allowed session windows; stop-first collision.
- DEV 2016–2022; VAL 2023–2024; 2025+ lockbox untouched.

## Volume field interpretation

The 188-file source audit found tick_volume present and numeric in all 188 months (5,517,635 rows; 5,517,606 positive, 29 zero). MQL5 defines tick_volume as tick volume and real_volume as trade volume. This experiment used only tick_volume as broker-feed quote/tick activity; it is not consolidated gold traded volume.

The real_volume field had 2,040,164 positive values and an extreme maximum of 14,599,999,999,854. Its source/unit are unverified, so it was excluded. Source audit workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52834981384; artifact ID 18276540227; artifact SHA-256 dd2cb704633ee3ec2d06486d809478aef133f1cabfb09d733e1fa9cd913366c4.

## Limitations and next work

- BID-only zero-spread proxy; no independent ASK verification or calibrated historical costs.
- Tick volume is broker-feed activity, not actual market-wide trade volume.
- M5 OHLC signal formation and M1 execution do not reproduce the original tick path.
- News exclusions, Romano–Wolf global stepdown, full nested parameter walk-forward, DSR/PBO/WFE and lockbox validation remain outstanding.
- Do not tune this experiment after seeing VAL. Any changed definition must be preregistered as EXP0002 and treated as a new hypothesis family in the multiple-testing universe.
- Bob Volman native 70-tick replication remains a separate experiment using tick quotes; Dukascopy data must be labelled external-feed robustness, not LiteFinance-native data.

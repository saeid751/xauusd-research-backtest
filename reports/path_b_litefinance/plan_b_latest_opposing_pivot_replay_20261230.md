# Plan B — latest opposing pivot replay (2026-12-30)

## Execution record

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52695828007
- Branch: `research/plan-b-multi-tf-structural-stops-20261230`
- Frozen chain universe: 767 rows; DEV 596, VAL 171.
- Frozen chain CSV SHA-256: `98df08136e3b9eb1c502a760f5bc62dc0e0ae46353b8ae72cbf48e03ca9849eb`.
- Classic-pattern event rows: 1,529,491; selected event references: 2,301 (767 × M1/M5/M30).
- Raw M1: 108 monthly files, 3,211,071 rows, 2016-01 through 2024-12.
- Duplicate audit: 11 identical cross-month duplicate groups / 11 excess rows; zero conflicting groups.
- Tests: 4 new pivot-selection tests and 22 portfolio regression tests passed.
- Artifact: `plan-b-latest-opposing-pivot-replay-20261230`, ID `18218017998`, ZIP SHA-256 `16478da78fda4f2ca93a540acac573c4654761a42cb2901277ae488248b6ae45`.

## Important validity limitation — do not treat metrics as final

The replay code mapped pivot sequences by pattern name. That is valid for fixed-sequence formations such as double tops/bottoms and head-and-shoulders, but **not valid for triangle formations**: the detector does not guarantee whether the alternating pivot sequence begins with H or L. The current implementation assumed a fixed sequence for ascending and descending triangles.

Among the 2,301 selected event references, 585 are ascending/descending triangle events. A geometry-only diagnostic (not a verified OHLC pivot classification) suggests the fixed sequence assumption disagrees with the more plausible sequence in 335 of those 585 cases. This is enough to materially alter stop anchors and portfolio outcomes.

Therefore:
- The workflow and artifact are technically complete, but the performance table below is **provisional and not decision-grade**.
- Do not use the reported expectancy, PF, eligible-stop counts, or trade counts to accept/reject Plan B.
- The next correct step is to rebuild the exact M1/M5/M30 split bar arrays and classify each stored pivot index against that bar's actual high/low. Then select the last confirmed L for LONG or H for SHORT and replay the same frozen 767-chain universe.
- That correction requires another runner access to the raw M1 archive. No further heavy download should occur without explicit user authorization.

## Provisional replay results (not validated)

| Stop TF | Split | TP | Trades | Expectancy (R) | PF | Total R | Max DD (R) |
|---|---|---:|---:|---:|---:|---:|---:|
| M1 | DEV | 1R | 54 | 0.000 | 1.000 | 0.00 | -11.00 |
| M1 | DEV | 2R | 54 | +0.056 | 1.086 | +3.00 | -11.00 |
| M1 | DEV | 3R | 54 | +0.185 | 1.263 | +10.00 | -8.00 |
| M1 | VAL | 1R | 20 | +0.100 | 1.222 | +2.00 | -3.00 |
| M1 | VAL | 2R | 20 | +0.050 | 1.077 | +1.00 | -5.00 |
| M1 | VAL | 3R | 20 | +0.400 | 1.615 | +8.00 | -5.00 |
| M5 | DEV | 1R | 36 | -0.067 | 0.863 | -2.40 | -8.23 |
| M5 | DEV | 2R | 36 | -0.071 | 0.879 | -2.55 | -9.55 |
| M5 | DEV | 3R | 36 | -0.189 | 0.705 | -6.81 | -10.86 |
| M5 | VAL | 1R | 10 | +0.200 | 1.500 | +2.00 | -3.00 |
| M5 | VAL | 2R | 10 | +0.084 | 1.140 | +0.84 | -3.00 |
| M5 | VAL | 3R | 9 | +0.538 | 1.968 | +4.84 | -3.00 |
| M30 | DEV | 1R | 26 | +0.161 | 1.449 | +4.18 | -4.00 |
| M30 | DEV | 2R | 26 | +0.095 | 1.200 | +2.46 | -7.15 |
| M30 | DEV | 3R | 26 | +0.072 | 1.140 | +1.86 | -7.15 |
| M30 | VAL | 1R | 8 | +0.355 | 2.318 | +2.84 | -2.16 |
| M30 | VAL | 2R | 8 | +0.022 | 1.056 | +0.18 | -2.16 |
| M30 | VAL | 3R | 8 | +0.007 | 1.019 | +0.06 | -2.16 |

The replay remains BID-only OHLC: ASK, spread, slippage, commissions, swap and tick path are not modeled. It does not establish profitability and does not meet the broader HSSD validation requirements (nested walk-forward, confidence intervals, DSR, PBO, WFE, or multiple-testing correction).

## Operational incident

The workflow was unintentionally triggered ten times while correcting import, archive path, filename filtering and market-closure handling. All ten runs downloaded the 79.3 MB LiteFinance source archive and the ~201.4 MB event artifact; nine runs failed before producing results. One additional direct event-artifact retrieval was also made for inspection. This was avoidable repeated transfer and is the assistant's responsibility. No further workflow run or download is planned without explicit authorization.

`main` was not modified or merged.

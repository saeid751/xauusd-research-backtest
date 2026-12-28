# Path B LiteFinance — exploratory candidate screen

Screened from the 5,618 line-chart signatures present in both DEV and VAL.

## Screen definition

A signature is retained only if all conditions hold:
- At least 10 occurrences in DEV and at least 10 in VAL.
- At least 10 sampled forward H5 observations in each split.
- Mean H5 forward return is positive in both splits.
- Positive H5 fraction is at least 55% in both splits.

Result: **87 signatures** pass this exploratory screen.

## Highest-ranked examples

| Timeframe / length / signature | DEV / VAL occurrences | DEV / VAL mean H5 return | DEV / VAL positive H5 fraction |
|---|---:|---:|---:|
| M5 / 24 / 313 | 28 / 12 | 0.000165 / 0.000808 | 57.1% / 91.7% |
| M5 / 16 / 407 | 14 / 12 | 0.000227 / 0.001045 | 57.1% / 83.3% |
| M30 / 32 / 162 | 28 / 10 | 0.000736 / 0.001093 | 57.1% / 80.0% |
| M15 / 24 / 3123 | 30 / 21 | 0.000299 / 0.001127 | 63.3% / 76.2% |
| M30 / 32 / 123 | 30 / 20 | 0.000774 / 0.001646 | 60.0% / 75.0% |

## Interpretation limits

This is a screening shortlist, not a validated strategy. It is selected from thousands of signatures without multiple-testing correction; forward H5 summaries are capped/sampled by the discovery routine; candle profiles use first/last representative windows only. No Bid/Ask pairing, executable entry/exit, SL/TP, spread/slippage/commission, nested walk-forward, DSR/PBO/WFE, or profitability test has been performed. Do not treat these rows as trade signals.

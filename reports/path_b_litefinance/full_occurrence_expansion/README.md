# Path B LiteFinance — full occurrence expansion for 87 exploratory candidates

This stage scans DEV and VAL for all sampled, non-overlapping windows whose canonical PAA signature matches one of the 87 pre-screened candidates, then verifies shape correlation at or above 0.90. It records every accepted occurrence in the deterministic scan, the best orientation to the prototype, OHLC candle metrics, and forward close returns at 1/3/5/10 bars.

The 87 candidates were pre-screened from DEV/VAL data, so this is still selection-biased exploratory research. The output is not an executable setup or validated backtest. The source is single-quote M1 OHLC; no Bid/Ask pairing, fills, SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or lockbox test is included. 2025+ remains excluded.

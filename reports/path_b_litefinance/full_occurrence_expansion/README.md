# Path B LiteFinance — full occurrence expansion for 801 exploratory candidates

This stage scans DEV and VAL for sampled windows whose canonical PAA signature matches the frozen 801-signature common DEV/VAL candidate universe, then verifies shape correlation at or above 0.90. It records accepted occurrences in deterministic CSV parts (40,000 rows maximum per file), with a SHA-256 manifest, the best orientation to the prototype, OHLC candle metrics, and forward close returns at 1/3/5/10 bars.

The 801 candidates were pre-screened from DEV/VAL data, so this is still selection-biased exploratory research. The output is not an executable setup or validated backtest. The source is single-quote M1 OHLC; no Bid/Ask pairing, fills, SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or lockbox test is included. 2025+ remains excluded.

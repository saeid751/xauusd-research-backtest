# Path B LiteFinance — full occurrence expansion for 801 exploratory candidates

This stage scans DEV and VAL for sampled windows whose canonical PAA signature matches the frozen 801-signature common DEV/VAL candidate universe, then verifies shape correlation at or above 0.90. It records accepted occurrences in the deterministic scan, the best orientation to the prototype, OHLC candle metrics, and forward close returns at 1/3/5/10 bars.

**Corrected analysis:** see [full_occurrence_assessment.md](full_occurrence_assessment.md) for the read-back-verified 801-signature results, occurrence totals, forward-return diagnostics, limitations and conclusion.

The full raw occurrence CSV is available in the successful [GitHub Actions artifact](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52317184388/artifacts/18059942811). It is intentionally not committed to Git because the uncompressed CSV exceeds GitHub's 100 MB per-file limit. The compact audit, comparison and split-summary CSVs are committed in this folder.

The 801 candidates were pre-screened from DEV/VAL data, so this is still selection-biased exploratory research. The output is not an executable setup or validated backtest. The source is single-quote M1 OHLC; no Bid/Ask pairing, fills, SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or lockbox test is included. 2025+ remains excluded.

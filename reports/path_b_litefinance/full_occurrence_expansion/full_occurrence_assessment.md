# Path B LiteFinance — full-occurrence assessment

## Execution and data scope

- GitHub Actions run: 52268332188; status: success.
- Source: LiteFinance XAUUSD_l single-quote M1 OHLC Release asset; SHA-256 verified against the transfer manifest.
- 108 monthly files, 3,211,071 M1 rows after timestamp deduplication.
- DEV: 2016-01 through 2022-12. VAL: 2023-01 through 2024-12.
- 2025+ lockbox was not loaded.
- Corrected timestamp segmentation uses timedelta seconds, not integer datetime-unit assumptions.
- The full occurrence scan was anchored to each candidate's exact stored discovery prototype timestamp; the regression test for gap segmentation and prototype lookup passed.

## Full-occurrence results

- 11 candidates were expanded.
- 14,994 accepted non-overlapping occurrences: 11,743 DEV and 3,251 VAL.
- Every accepted occurrence passed exact shape correlation >= 0.90. Minimum recorded correlation: 0.9000017; mean: 0.928996.
- H5 mean return was positive in both DEV and VAL for only 4 of 11 candidates.
- No candidate had both positive H5 mean and at least 55% positive H5 outcomes in both DEV and VAL.
- At H1, H3, and H10, no candidate met both the positive-mean and 55%-positive conditions in both splits either.
- H5 positive fractions ranged from 47.1% to 54.1% in DEV and 45.3% to 54.1% in VAL. These are near coin-flip outcomes.
- The 14,994 matches were distributed across direct, inverse, reverse, and reverse-inverse orientations; direction is not stable enough to infer a trade side from shape alone.

## Candidate detail

H5 forward returns are fractional close-to-close returns over five bars after the motif window. They are descriptive and not net of costs.

| Candidate | DEV / VAL occurrences | DEV / VAL mean H5 | DEV / VAL positive H5 |
|---|---:|---:|---:|
| M1 / 64 / 5 | 1,026 / 403 | 0.00000070 / -0.00000059 | 50.2% / 52.6% |
| M5 / 16 / 0 | 1,184 / 386 | 0.00004077 / 0.00003079 | 52.0% / 52.7% |
| M1 / 24 / 249 | 1,240 / 382 | 0.00001072 / 0.00004139 | 48.7% / 50.9% |
| M1 / 128 / 23 | 1,404 / 358 | -0.00001733 / -0.00004440 | 48.3% / 49.3% |
| M1 / 128 / 99 | 745 / 336 | 0.00002333 / 0.00000876 | 50.4% / 48.1% |
| M1 / 64 / 498 | 609 / 278 | 0.00000783 / 0.00000180 | 54.1% / 50.5% |
| M1 / 16 / 222 | 765 / 274 | -0.00001291 / -0.00002421 | 48.2% / 51.1% |
| M1 / 32 / 44 | 508 / 243 | 0.00001725 / -0.00000235 | 48.0% / 51.0% |
| M5 / 32 / 0 | 1,418 / 226 | 0.00001224 / -0.00014017 | 50.3% / 45.3% |
| M5 / 16 / 67 | 813 / 223 | -0.00009698 / 0.00000974 | 47.1% / 54.1% |
| M1 / 16 / 162 | 2,031 / 142 | -0.00000313 / -0.00000618 | 49.9% / 48.2% |

## Conclusion

**No stable positive edge emerged from this Path B candidate set.** The 11 signatures are not accepted setups and should not be promoted to trade signals. The full-occurrence results do not justify an executable strategy.

This is still not a full trading backtest: source data has one quote side only; no Bid/Ask execution, entry/exit rules, SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or lockbox test was performed. Candidate selection itself used DEV and VAL screening, so VAL statistics are selection-biased and cannot be treated as an untouched validation set.

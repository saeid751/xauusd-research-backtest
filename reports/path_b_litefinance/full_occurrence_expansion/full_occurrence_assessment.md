# Path B LiteFinance — corrected full-occurrence assessment

## Execution and data scope

- Discovery workflow run: [52269371056](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52269371056) — **success**.
- Candle-profile workflow run: [52275925842](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52275925842) — **success**.
- Full-occurrence workflow run: [52276181402](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52276181402) — **success**.
- Source: LiteFinance XAUUSD_l MT5 M1 OHLC Release asset, tag `litefinance-xauusd-l-20261228`.
- Release asset SHA-256 verified by the workflow: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Preflight identified 188 monthly files. Exactly one month, `2012-03`, was excluded; 187 files remained in the staged input inventory.
- 163 months from 2011-05 through 2024-12 were loaded for historical/DEV/VAL analysis (4,806,264 valid M1 rows). The 24 months from 2025-01 through 2026-12 were not loaded and remain the untouched lockbox.
- Timestamp field was verified as Unix epoch seconds in UTC. No timezone was guessed.
- Historical exploratory baseline: 2011-05 through 2015-12. DEV: 2016-01 through 2022-12. VAL: 2023-01 through 2024-12.
- The source is single-quote OHLC. M5 through MN1 were derived from M1; no fill-forward or synthetic bars were added.
- H4 uses a 60-hour continuity threshold and D1 uses 96 hours; other timeframes use 1.75 times the nominal bar interval. Weekend-bridging self-tests passed and no bars were synthesized. These thresholds can also bridge some shorter data outages, so they remain a residual segmentation limitation.

## Line-series motif discovery

The discovery uses normalized log-price close sequences (line-series representation), an 8-point PAA canonical signature, and exact correlation confirmation.

- Timeframes scanned: M1, M5, M15, M30, H1, H4, D1, W1, MN1.
- Window lengths: 16, 24, 32, 48, 64, 96, 128 bars.
- Minimum occurrences: 3. Exact shape-correlation threshold: 0.90.
- Total discovered motifs: **78,970**.
  - Historical exploratory: 22,888.
  - DEV: 42,588.
  - VAL: 13,494.
- Accepted motif counts by timeframe: M1 75,573; M5 3,033; M15 90; H4 174; D1 100. M30, H1, W1 and MN1 were scanned but produced no accepted signatures.
- Common DEV/VAL signatures: 801.
- Exploratory candle screen: 11 candidates passed its preliminary criteria.
- Candle-profile expansion: 3,204 representative examples; all 3,204 matched successfully, with zero unmatched examples. These are first/last representative windows per signature/split, not all occurrences.

## Full-occurrence expansion

The 11 shortlisted candidates were rescanned across DEV and VAL. The scan used the exact stored discovery prototypes, deterministic window sampling, non-overlap filtering, and exact shape-correlation confirmation.

- Accepted non-overlapping occurrences: **14,994** — 11,743 DEV and 3,251 VAL.
- Minimum exact correlation: 0.90000172; mean: 0.92899631.
- Orientation counts: direct 6,107; inverse 5,786; reverse 1,561; reverse-inverse 1,540.
- H5 means were positive in both DEV and VAL for 4 of 11 candidates.
- **No candidate** had both a positive H5 mean and at least 55% positive H5 outcomes in both DEV and VAL.
- At H1, H3 and H10, no candidate met both the positive-mean and 55%-positive conditions in both splits.
- H5 positive fractions across candidates ranged from 47.1% to 54.1% in DEV and 45.3% to 54.1% in VAL.

| Candidate | DEV / VAL occurrences | DEV / VAL mean H5 | DEV / VAL positive H5 |
|---|---:|---:|---:|
| M5 / 16 / 0 | 1,184 / 386 | 0.00004077 / 0.00003079 | 52.0% / 52.7% |
| M1 / 24 / 249 | 1,240 / 382 | 0.00001072 / 0.00004139 | 48.7% / 50.9% |
| M1 / 128 / 99 | 745 / 336 | 0.00002333 / 0.00000876 | 50.4% / 48.1% |
| M1 / 64 / 498 | 609 / 278 | 0.00000783 / 0.00000180 | 54.1% / 50.5% |
| M1 / 64 / 5 | 1,026 / 403 | 0.00000070 / -0.00000059 | 50.2% / 52.6% |
| M1 / 128 / 23 | 1,404 / 358 | -0.00001733 / -0.00004440 | 48.3% / 49.3% |
| M1 / 16 / 222 | 765 / 274 | -0.00001291 / -0.00002421 | 48.2% / 51.1% |
| M1 / 32 / 44 | 508 / 243 | 0.00001725 / -0.00000235 | 48.0% / 51.0% |
| M5 / 32 / 0 | 1,418 / 226 | 0.00001224 / -0.00014017 | 50.3% / 45.3% |
| M5 / 16 / 67 | 813 / 223 | -0.00009698 / 0.00000974 | 47.1% / 54.1% |
| M1 / 16 / 162 | 2,031 / 142 | -0.00000313 / -0.00000618 | 49.9% / 48.2% |

H5 returns are fractional close-to-close returns over five bars after the motif window. They are descriptive and not net of trading costs.

## Conclusion

**No stable positive edge emerged.** The 11 signatures are recurring shapes, not accepted trading setups. Their forward outcomes are near coin-flip and direction/orientation is not stable enough to infer a trade side. They must not be promoted to live signals or described as profitable.

This is not a complete trading backtest. The source has one quote side only; no Bid/Ask fills, entry/exit rules, SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or lockbox test was performed. Candidate screening used DEV and VAL, so VAL is selection-biased and is not an untouched validation set. The 2025-2026 lockbox remains unused.

The discovery operates on close-price line series; no rendered chart-image collection was generated. The output is a diagnostic motif and candle-path study only.

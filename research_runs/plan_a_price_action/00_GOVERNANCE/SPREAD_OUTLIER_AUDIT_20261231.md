# Plan A — Historical spread outlier audit (2026-12-31)

Source: workflow 52851497073 artifact 18282297127, `SOURCE_VOLUME_AUDIT.json`.
Archive SHA-256: adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
Rows: 5,517,635 across 188 monthly M1 files.

## Distribution anomaly counts

The spread column is numeric, nonnegative and integer-valued in all 5,517,635 rows. Its median is 27 points, p95 is 62, p99 is 92, but its maximum is 3,776,000 points.

| Threshold | Rows strictly above threshold | Share of all rows | Files affected |
|---:|---:|---:|---:|
| 100 points | 32,993 | 0.5980% | 152 |
| 200 points | 8,704 | 0.1577% | 117 |
| 500 points | 4,563 | 0.0827% | 57 |
| 1,000 points | 4,033 | 0.0731% | 41 |
| 10,000 points | 3,509 | 0.0636% | 35 |
| 100,000 points | 1,031 | 0.0187% | 34 |

Highest monthly maxima:
- M1_2018_10.csv: 3,776,000 points
- M1_2018_09.csv: 3,170,000 points
- M1_2017_04.csv: 1,299,885 points
- M1_2017_08.csv: 1,030,980 points
- M1_2018_03.csv: 872,100 points

The largest concentration of >1,000-point values occurs in late 2017–2018; for example M1_2018_01.csv has 690 such rows and M1_2017_12.csv has 374.

## Interpretation and safety gate

These values are anomalies, not yet proven corrupt records. The current audit stores per-month spread frequencies but not row-level timestamps, OHLC context or adjacent-row diagnostics for these outliers. Possible explanations include source/export defects, invalid quotes during market closure, unit/field issues, or genuine extreme values; none may be asserted without inspecting the original rows.

Therefore:
1. Do not use the raw maximum, and do not blindly clamp, winsorize, drop, or convert these spread values.
2. Do not assume the median/p95 alone validates the full historical spread series.
3. Before cost-aware replay, generate a row-level exception file for every spread >100 points with timestamp, OHLC, neighboring rows, monthly file hash, and frequency counts; inspect clusters and compare against actual symbol point metadata.
4. Preserve original source rows and keep all anomalous rows in a separate diagnostic classification; never rewrite the archive.
5. Use only an explicitly documented, validated rule for any future cost replay. If a spread value cannot be interpreted, mark the trade/cost as unknown rather than inventing a value.

## Verdict

The source spread field exists and is mostly concentrated below 100 points, but the series has a material high-end anomaly tail. The historical spread replay is now blocked by two independent requirements: exact XAUUSD_l `SYMBOL_POINT` metadata and row-level classification of spread outliers.

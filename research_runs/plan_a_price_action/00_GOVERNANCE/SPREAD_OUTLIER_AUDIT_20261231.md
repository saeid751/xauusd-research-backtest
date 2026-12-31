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

## Follow-up: neighboring-bar context (2026-12-31)

The source audit was rerun after extending the row-level outlier export to retain previous and next observed M1 bar context.

- Workflow: [52871311255](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52871311255) — SUCCESS.
- Artifact: `18290831857`, containing `SPREAD_OUTLIERS_OVER_1000_POINTS.csv` with 4,033 records and adjacent-bar fields.
- Outlier counts by year: 2018 2,603; 2017 1,069; 2016 327; 2020 22; 2012 10; 2021 2.
- 3,317 outliers have a previous observed row exactly 60 seconds earlier; 3,306 have a next observed row exactly 60 seconds later.
- Of available previous rows, 956/4,010 have spread ≤100 points; of available next rows, 973/4,017 have spread ≤100 points. Therefore many high values cluster across adjacent rows; they are not all isolated spikes.
- Example maximum: 2018-10 M1 record at 3,776,000 points, with previous-row spread 0 and next-row spread 324,000 points. This is a data anomaly requiring source/symbol metadata investigation, not proof by itself of a corrupt row.

## Revised interpretation

The earlier statement that row-level timestamp/OHLC/neighbor context was not retained is superseded by this follow-up. Neighbor context is now retained for all >1,000-point records. The records remain **unclassified**: they must not be silently accepted as genuine execution spreads or discarded as corrupt. Preserve source rows, do not clamp/drop/winsorize, and do not perform point-to-price conversion until the exact MT5 `XAUUSD_l` `SYMBOL_POINT` is verified. Swap is 0 per user clarification; spread is variable and nonzero.

## Cluster and time-of-day diagnostics

A second pass over the 4,033 exported rows found:
- 3,014/4,010 available previous-bar spreads and 3,014/4,017 available next-bar spreads are themselves >1,000 points.
- 2,573 outliers have both available adjacent spreads >1,000 points; 2,725 have a >1,000-point previous spread at exactly -60 seconds and 2,725 have a >1,000-point next spread at exactly +60 seconds.
- Grouping consecutive outlier timestamps within each month gives 1,308 runs: 517 runs contain at least 2 consecutive minutes; 3 runs contain at least 10; longest run is 480 consecutive minutes. The 5-minute run length is frequent (502 runs), which may reflect a systematic sampling/export pattern rather than isolated market events.
- UTC hour concentration: 01:00=1,837 rows; 23:00=1,434; all other hours are much smaller. Weekday counts: Tuesday 1,356; Monday 678; Wednesday 674; Thursday 669; Friday 656.
- Highest-count months: 2018-01=690; 2017-12=374; 2018-06=244; 2018-08=235; 2018-05=227; 2018-07=224.

Interpretation: the outlier population is strongly clustered by time and period, so it must not be treated as 4,033 independent random spikes. A broker rollover/session-boundary explanation is only a hypothesis; it is not verified. Keep these rows unclassified pending tick-level comparison.
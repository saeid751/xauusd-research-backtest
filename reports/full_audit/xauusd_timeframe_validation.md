# XAUUSD corrected timeframe validation

- Generated (UTC): 2026-12-13T23:30:46.254851+00:00
- Timeframes: `/workspace/chats/3b58d5f04d7d532507bcbb08/data/corrected/xauusd_timeframes`
- Months: 284 (2003-05 .. 2026-12)

## Controls

| Control | Checked | Failed | Verdict |
|---|---:|---:|---|
| ohlcv_matches_m1 | 3410 | 0 | PASS |
| row_count_matches_m1 | 3408 | 0 | PASS |
| monotonic_unique_index | 3408 | 0 | PASS |
| utc_boundary_alignment | 2842 | 0 | PASS |
| month_partition_coverage | 3976 | 0 | PASS |

## Bars per timeframe

| TF | BID bars | ASK bars | Equal |
|---|---:|---:|---|
| M5 | 2075980 | 2075980 | yes |
| M15 | 692047 | 692047 | yes |
| H1 | 173030 | 173030 | yes |
| H4 | 44066 | 44066 | yes |
| D1 | 7352 | 7352 | yes |
| W1 | 1232 | 1232 | yes |
| MN1 | 284 | 284 | yes |

## Verdict

- ohlcv_verification: **PASS**
- row_count_verification: **PASS**
- ordering: **PASS**
- boundaries: **PASS**
- coverage: **PASS**
- weekly: **PASS**
- overall: **PASS**

## Issues

- None.

# XAUUSD M1 gap classification

- Generated (UTC): 2026-12-13T23:09:50.546615+00:00
- Downloaded hours used as evidence: 124
- Checked hours of 2003-2009 with no tick after 23:58: 90
- Sampled hours that returned an empty body: 27

## Rules

- **R1**: no expected-open minute: calendar closure
- **R2**: all gap hours downloaded: ticks decide defect or no data
- **R3**: 2003-2009 gaps in hour 23: provider has no tick after 23:58 (era rule)
- **R4**: weekend/session edge: provider session starts later than the calendar
- **R5**: hour unreachable after the retry ladder

## Result per side

| Side | gap runs | calendar closure | extraction defect | no data at source | session start | unresolved | candles inserted |
|---|---:|---:|---:|---:|---:|---:|---:|
| BID | 1634 | 1016 | 0 | 390 | 228 | 0 | 0 |
| ASK | 1634 | 1016 | 0 | 390 | 228 | 0 | 0 |

## Defects found and filled

- None. No checked minute had a provider tick without a candle.

## Unresolved

- None.

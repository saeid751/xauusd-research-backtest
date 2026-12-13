# XAUUSD M1 full audit (BID and ASK)

- Generated (UTC): 2026-12-13T16:47:21.289964+00:00
- Source: `/workspace/chats/3b58d5f04d7d532507bcbb08/data/output/xauusd_all` (read-only)
- Months: 284 (2003-05 .. 2026-12)

## Totals

| Metric | BID | ASK |
|---|---:|---:|
| Rows | 10,377,230 | 10,377,230 |
| First / last UTC | 2003-05-05T00:01:00+00:00 / 2026-12-10T19:45:00+00:00 | 2003-05-05T00:01:00+00:00 / 2026-12-10T19:45:00+00:00 |
| Expected session minutes | 8,415,875 | 8,415,875 |
| Missing expected-open minutes (total) | 28,372 | 28,372 |
| Missing inside the observed range | 4,484 | 4,484 |
| Missing before first / after last candle | 2,881 / 21,007 | 2,881 / 21,007 |
| Gap runs with no closure evidence | 389 (2,127 min) | 389 (2,127 min) |
| Gap runs | 1638 | 1638 |
| Unexplained gap runs | 0 | 0 |
| Duplicate timestamps | 0 | 0 |
| OHLC geometry violations | 0 | 0 |
| Zero-volume non-flat rows | 17 | 17 |

## Gap classes

| Class | BID runs | BID minutes | ASK runs | ASK minutes |
|---|---:|---:|---:|---:|
| holiday_closure | 21 | 61,764 | 21 | 61,764 |
| intraday_break | 396 | 1,739 | 396 | 1,739 |
| session_edge | 9 | 2,465 | 9 | 2,465 |
| weekend_closure | 1212 | 1,970,787 | 1212 | 1,970,787 |

## BID/ASK parity

- Months with identical timestamp sets: 284 of 284
- BID-only timestamps: 0
- ASK-only timestamps: 0
- Rows with ask < bid: 0

## Zero-volume non-flat candles (source artefact)

- Rows: 34
- 2015-07 BID: 17 candles with volume=0 and moving price
- 2015-07 ASK: 17 candles with volume=0 and moving price

## Month-file variants

- `XAUUSD_2026-12_M1_ASK.csv` has 12,581 rows; `XAUUSD_2026-12_M1_ASK_PARTIAL.csv` has 12,586 rows; only in partial: 5; canonical: `XAUUSD_2026-12_M1_ASK_PARTIAL.csv`
- `XAUUSD_2026-12_M1_BID.csv` has 12,581 rows; `XAUUSD_2026-12_M1_BID_PARTIAL.csv` has 12,581 rows; only in partial: 0; canonical: `XAUUSD_2026-12_M1_BID_PARTIAL.csv`

## Gaps with no closure evidence

- 2003-08-04T16:13:00+00:00 -> 2003-08-05T00:00:00+00:00 (466 min)
- 2015-06-30T20:59:00+00:00 -> 2015-07-01T00:00:00+00:00 (180 min)
- 2013-12-31T21:59:00+00:00 -> 2014-01-01T00:00:00+00:00 (120 min)
- 2014-12-31T21:59:00+00:00 -> 2015-01-01T00:00:00+00:00 (120 min)
- 2019-03-10T22:59:00+00:00 -> 2019-03-11T00:00:00+00:00 (60 min)
- 2024-10-09T23:05:00+00:00 -> 2024-10-10T00:00:00+00:00 (54 min)
- 2012-01-01T23:06:00+00:00 -> 2012-01-02T00:00:00+00:00 (53 min)
- 2005-03-27T23:30:00+00:00 -> 2005-03-28T00:00:00+00:00 (29 min)
- 2004-01-25T23:34:00+00:00 -> 2004-01-26T00:00:00+00:00 (25 min)
- 2003-05-27T23:39:00+00:00 -> 2003-05-28T00:00:00+00:00 (20 min)
- 2003-05-29T23:39:00+00:00 -> 2003-05-30T00:00:00+00:00 (20 min)
- 2003-05-07T23:40:00+00:00 -> 2003-05-08T00:00:00+00:00 (19 min)
- 2003-08-06T23:43:00+00:00 -> 2003-08-07T00:00:00+00:00 (16 min)
- 2003-07-06T23:46:00+00:00 -> 2003-07-07T00:00:00+00:00 (13 min)
- 2003-07-08T23:46:00+00:00 -> 2003-07-09T00:00:00+00:00 (13 min)

## Unexplained gaps

- None. Every gap matches a weekend, holiday, intraday break or session edge.

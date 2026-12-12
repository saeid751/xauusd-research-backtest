# XAUUSD M1 flat archive - data quality audit

- Generated (UTC): 2026-12-12T02:49:01.364474+00:00
- Archive: `/workspace/chats/3b58d5f04d7d532507bcbb08/data/output/xauusd_all`
- Files audited: 566 M1 CSV (283 BID + 283 ASK)
- Overall: **PASS**

## Controls

| # | Control | Status | Detail |
|---|---------|--------|--------|
| 1 | SHA-256 matches manifest/file_hashes | PASS | 0 mismatching files |
| 2 | Row count matches manifest | PASS | 0 mismatching files |
| 3 | First/last timestamp matches manifest | PASS | 0 mismatching files |
| 4 | No duplicate timestamps | PASS | 0 files with duplicates |
| 5 | Timestamps strictly increasing | PASS | 0 unordered files |
| 6 | OHLCV geometry and positive prices | PASS | 0 files with geometry errors |
| 7 | BID/ASK timestamp sets identical | PASS | 0 months differ: [] |
| 8 | Non-negative BID/ASK spread | PASS | 0 months with negative spread |
| 9 | No duplicate timestamp across months | PASS | BID=0, ASK=0 |
| 10 | Out-of-session rows are documented closures | PASS | 2 provider prints outside the session calendar; all are documented reopen boundary prints (2014-04-20 21:59 UTC, flat OHLC, volume 0.0004); unexplained=0 |
| 11 | Every missing-minute run matches a closure or holiday | PASS | BID=0 unexplained runs, ASK=0 unexplained runs of 1632 gap runs |
| 12 | BID and ASK gap lists identical | PASS | identical timestamp sets and gap lists |
| 13 | Month coverage 2003-05..2026-11 | PASS | 283 months, 2003-05..2026-11 |

## Missing minutes

| Side | Expected session minutes | Present | Missing | Classified closure runs | Unclassified runs | Unclassified minutes |
|------|---------------------------|---------|---------|-------------------------|-------------------|----------------------|
| BID | 8391682 | 10364649 | 13910 | 1632 | 0 | 0 |
| ASK | 8391682 | 10364649 | 13910 | 1632 | 0 | 0 |

### Longest unclassified gaps

**BID**: 0 listed

**ASK**: 0 listed


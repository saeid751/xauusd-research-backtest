# Binance 12-asset monthly M1 archive preflight — 2026-12-16

## Scope
- Source: Binance Vision monthly Kline ZIP archives.
- Symbols: BTCUSDT, ETHUSDT, BNBUSDT, ADAUSDT, XRPUSDT, TRXUSDT, XLMUSDT, ZECUSDT, LINKUSDT, DOGEUSDT, SOLUSDT, HYPEUSDT.
- Markets: Spot and USD-M Futures only. COIN-M is excluded from this extraction phase.
- Interval: 1 minute; monthly ZIPs.
- Metadata-only enumeration; no archive bytes were downloaded during preflight.

## Enumerated source inventory

| Market | ZIP files | Bytes | GiB |
|---|---:|---:|---:|
| Spot | 1,101 | 1,874,665,456 | 1.7459 |
| USD-M | 916 | 1,513,816,346 | 1.4099 |
| **Combined** | **2,017** | **3,388,481,802** | **3.1558** |

The earlier estimate of approximately 8.21 GB and 1,051 symbol-months does not match this current 12-pair Spot + USD-M inventory. Current enumerated source sizes/counts supersede that estimate for this scope.

## Spot coverage

| Symbol | Months | First | Last | Bytes |
|---|---:|---|---|---:|
| BTCUSDT | 112 | 2017-08 | 2026-11 | 239,174,890 |
| ETHUSDT | 112 | 2017-08 | 2026-11 | 222,940,127 |
| BNBUSDT | 109 | 2017-11 | 2026-11 | 189,112,871 |
| ADAUSDT | 104 | 2018-04 | 2026-11 | 171,164,544 |
| XRPUSDT | 103 | 2018-05 | 2026-11 | 177,953,241 |
| TRXUSDT | 102 | 2018-06 | 2026-11 | 168,410,688 |
| XLMUSDT | 103 | 2018-05 | 2026-11 | 148,472,434 |
| ZECUSDT | 93 | 2019-03 | 2026-11 | 129,426,041 |
| LINKUSDT | 95 | 2019-01 | 2026-11 | 151,482,931 |
| DOGEUSDT | 89 | 2019-07 | 2026-11 | 140,825,336 |
| SOLUSDT | 76 | 2020-08 | 2026-11 | 132,024,072 |
| HYPEUSDT | 3 | 2026-09 | 2026-11 | 3,678,281 |

## USD-M coverage

| Symbol | Months | First | Last | Bytes |
|---|---:|---|---|---:|
| BTCUSDT | 83 | 2020-01 | 2026-11 | 155,495,139 |
| ETHUSDT | 83 | 2020-01 | 2026-11 | 155,458,882 |
| BNBUSDT | 82 | 2020-02 | 2026-11 | 134,264,725 |
| ADAUSDT | 83 | 2020-01 | 2026-11 | 128,583,462 |
| XRPUSDT | 83 | 2020-01 | 2026-11 | 138,461,863 |
| TRXUSDT | 83 | 2020-01 | 2026-11 | 125,404,199 |
| XLMUSDT | 83 | 2020-01 | 2026-11 | 128,982,422 |
| ZECUSDT | 82 | 2020-02 | 2026-11 | 126,646,257 |
| LINKUSDT | 83 | 2020-01 | 2026-11 | 137,395,238 |
| DOGEUSDT | 77 | 2020-07 | 2026-11 | 131,353,006 |
| SOLUSDT | 75 | 2020-09 | 2026-11 | 118,910,587 |
| HYPEUSDT | 19 | 2025-05 | 2026-11 | 32,860,566 |

## Extraction and QA design
- Raw ZIPs are immutable and published with no-clobber semantics.
- Every file is checked against its official CHECKSUM SHA-256 sidecar and metadata-listed byte count before parsing.
- ZIP CRC, one-CSV-member expectation, numeric/finite fields, timestamp ordering/uniqueness, OHLC, non-negative volumes/trade counts, close-time deltas, and minute alignment are checked.
- Spot timestamps are interpreted as milliseconds before 2025-01 and microseconds from 2025-01; USD-M timestamps remain milliseconds.
- Source timestamps are never rounded or rewritten. Historical off-minute timestamps and close-time anomalies are retained and explicitly flagged.
- Monthly gaps are counted but not synthesized or forward-filled.

## Pilot evidence
- Four January 2025 monthly ZIPs (BTC/ETH Spot and USD-M) were downloaded and validated: 4/4 PASS, 8,223,894 bytes, 44,640 rows per file, zero missing minutes/duplicates/invalid OHLC/negative volumes.
- Historical Spot sample: 20/20 files validated with 5 files carrying source timestamp/close-time anomaly flags; raw timestamps were preserved.
- Historical USD-M sample: 20/20 files validated, no source anomaly flags.
- Parser regression tests: 8/8 PASS.
- Full extraction is running in Deepnote; final manifest and report will supersede these pilot counts.

## Preliminary historical timestamp anomalies observed in source ZIPs
The first historical Spot sample and the currently running full extraction show that Binance's raw 2017–2018 Spot archives contain non-minute-aligned open times and occasional close-time deltas that differ from the nominal 59,999 ms. Examples:
- BTCUSDT 2017-12: 20,401 non-minute-aligned rows; 3 close-time interval violations; 20,477 exact minute-grid points absent.
- BTCUSDT 2018-02: 1,201 non-minute-aligned rows; 3 close-time interval violations; 3,260 exact minute-grid points absent.
- ETHUSDT 2017-12: 20,401 non-minute-aligned rows; 3 close-time interval violations.
- ETHUSDT 2018-01: 1 close-time interval violation.
- ETHUSDT 2018-02: 1,201 non-minute-aligned rows; 3 close-time interval violations.
These are source anomalies, not checksum failures: the affected ZIPs pass the official sidecar SHA-256, ZIP CRC, ordering, uniqueness, OHLC, and volume checks. Raw timestamps are retained unchanged; no flooring, snapping, deletion, or synthetic candles are applied. The exact-grid missing count is inflated by off-grid rows and must not be interpreted as a pure no-trade gap count.

The official Binance public-data README confirms that Spot klines are sourced from the Spot Klines API and that Spot timestamps switch to microseconds from 2025-01-01; it also documents archive checksum sidecars and historical archive updates. It does not document these specific 2017–2018 timestamp offsets. A third-party repository reports similar off-grid archive periods around the 2017-12-04 and 2018-02-09 maintenance windows; this is corroborative context only, not a substitute for our own source/API comparison.

References:
- https://github.com/binance/binance-public-data
- https://github.com/binance/binance-public-data/issues/365
- https://github.com/candlestack-tech/candlestack/blob/main/docs/data.md

Full extraction remains in progress; the final anomaly inventory must be regenerated from the complete manifest before any correction or backtest normalization decision.


## External cross-check leads — Binance public-data issue history
These are user-reported issues in Binance's own public-data repository, not a formal Binance root-cause statement:
- Issue #77 records historical kline defects, including a 2020-12-21 BTCUSDT 1h row whose close_time precedes open_time, and other missing/shortened candles: https://github.com/binance/binance-public-data/issues/77
- Open issue #475 reports that for 398 checked conflicting Spot rows, the daily archive matched the Spot REST API/uiKlines while the monthly archive differed. It identifies 2020-12-21 and 2021-09-29, across BTCUSDT, ETHUSDT, BNBUSDT, ADAUSDT, XRPUSDT, TRXUSDT, XLMUSDT, ZECUSDT, LINKUSDT, DOGEUSDT and SOLUSDT, across several intervals. The issue includes an exact BTCUSDT 1m example at 2020-12-21 13:19 UTC: https://github.com/binance/binance-public-data/issues/475
- Therefore, the monthly ZIPs are treated as immutable raw inputs, not unquestioned canonical truth. After the bulk monthly download, targeted daily ZIPs and official REST klines will be compared for the two suspect dates and every symbol in scope. Any normalized override will require daily/API agreement and will retain the original monthly row and provenance.


### Follow-up from the issue's November 2026 comment
A second user comment on Binance issue #475 (2026-11-16) says the discrepancy is still present and provides stronger reproducibility evidence:
- For BTCUSDT 1m on 2020-12-21, the monthly archive has an incomplete 13:19 candle, 50 zero-trade synthetic candles from 13:20–14:09, and a 14:09 row whose close_time precedes open_time. The daily archive and current REST/uiKlines agree on the corrected values.
- The same comment identifies 2021-04-01, 2021-04-22 and 2021-04-23 daily files in Binance's 2022-08-08 kline update bundle whose corrections were not propagated into monthly files (71 affected BTCUSDT 1m rows).
- The comment also reports a few stale monthly rows in September 2021.
- This remains community-reported evidence on an open issue, not a Binance maintainer confirmation. We will independently download only the relevant daily/update files and compare their rows against REST before making normalized overrides.

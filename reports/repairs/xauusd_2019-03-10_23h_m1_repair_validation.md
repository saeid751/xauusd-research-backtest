# XAUUSD 2019-03-10 23:00 UTC M1 Gap — Repair Evidence

**Status: TARGET HOUR REPAIRED IN DERIVED DATA; RAW ARCHIVE IMMUTABLE; MONTH/ARCHIVE NOT CERTIFIED.**

## Actual source-file verification

The original March 2019 BID/ASK files were fetched individually from the existing private Kaggle shard `kbpl751/xauusd-archive-part-31`. Both payloads matched the canonical archive manifest byte-for-byte by size and SHA-256:

- BID: 36,597 rows, 2,069,879 bytes, SHA-256 `51bbbb8f91406b4abc467cf00dfa01276b469a049cffc35ee9b036c2aeb5dc8e`.
- ASK: 36,597 rows, 2,070,549 bytes, SHA-256 `e07070b1bcbaa791ad576c9e860acd302519a7670c5cc391eddbd1c0580a7f61`.

Neither raw file contained any row in 2019-03-10 23:00–23:59 UTC. The files were downloaded to a temporary source directory only; the canonical raw archive was not overwritten.

## Tick source replay and overlay verification

The exact Dukascopy BI5 tick file was fetched again successfully from:

`https://www.dukascopy.com/datafeed/XAUUSD/2019/02/10/23h_ticks.bi5`

- HTTP 200; 6,314 compressed bytes; SHA-256 `066bbfab8d2fb15fb73f4e2d22d6004e83792f759eb5d26c76b239db106cbad3`.
- 30,100 decompressed bytes; 20-byte records; 1,505 ticks.
- First tick: 23:00:00.115 UTC; last tick: 23:59:59.645 UTC.
- The committed overlay matches all 60 BID and all 60 ASK minute OHLC values exactly, and all 1,505 tick counts per side exactly.
- Volume differences are only float32 representation noise: maximum absolute difference BID (3.79\times10^{-10}), ASK (2.59\times10^{-10}), both below (10^{-6}).

The other Dukascopy-derived M1 reference matches 59/60 minutes per side. Its only discrepancy is the 23:00 bar, which is flat at the prior close. The raw tick file contains 38 ticks during that minute and reproduces the overlay OHLC exactly; the tick-derived overlay is therefore retained rather than substituting the flat M1 reference row.

## Actual builder integration

Deepnote run `1a0fbcab-0efe-4542-a7f1-675c3fce55f9` used the exact PR-branch builder, branch calendar module, canonical raw BID/ASK payloads, and committed overlay:

- Before overlay: 126 missing expected-open side-minutes (63 per side).
- Overlay applied: 120 rows (60 per side) for the target hour.
- After overlay: 6 missing expected-open side-minutes remain (3 per side).
- Target 2019-03-10 23:00 UTC M5, M15 and H1 BID/ASK bars all passed exact source/expected minute-count checks and `is_complete=true`.
- Builder errors: zero.
- Raw archive certification: false. Effective month/archive certification: false because three other one-minute gaps remain.

Derived output hashes from the temporary verification build:

| Output | SHA-256 | Bytes |
|---|---|---:|
| M5 BID | `462b158aa276c0bbfffd5855d155194b97bda760191944c2ac2411e3e57539c7` | 170,819 |
| M15 BID | `ae60acd8a9a29c67f6a54f572933b3fd74f380b5052ae913663ebc7d48e59a88` | 65,116 |
| H1 BID | `066c912e2ee56ddd2aad5a5166cfaa44d8d5f62241c3f9058369ec464b4bb379` | 22,786 |
| M5 ASK | `aade0118cb0b9b0cb754306d0add2b32f028b12690cc8d51ab230be06ad5a6cb` | 170,663 |
| M15 ASK | `843f75ad29dd819ae0b3a1626a5b590acfa76ea087d96d605807d82a7c926511` | 65,001 |
| H1 ASK | `31e573680a72a07bc30fb37de3dc25844b63c0f805799a2fa174d0c4e2771037` | 22,788 |

The Parquet outputs were built and verified in a temporary directory; they were not copied over any canonical derived archive files.

## Remaining gaps in March 2019

The builder still reports three one-minute expected-open gaps per side:

- 2019-03-15 20:59 UTC
- 2019-03-22 20:59 UTC
- 2019-03-29 20:59 UTC

These are separate Friday session-end boundary gaps and remain unclassified. The 60-minute 2019-03-10 gap is repaired in the derived-data layer; the month and full archive are not yet certified.

## Regression and safety

- Targeted overlay regression tests: Deepnote run `84c7534f-6315-4d59-bb52-9a9b50111c5f`, **3/3 PASS**, zero failures/errors.
- Full-month integration: Deepnote run `1a0fbcab-0efe-4542-a7f1-675c3fce55f9`, **PASS** for the target-hour repair and M5/M15/H1 outputs.
- Raw M1 files remain byte-for-byte unchanged.
- No full archive re-download, paid service, main-branch merge, or backtest was performed.

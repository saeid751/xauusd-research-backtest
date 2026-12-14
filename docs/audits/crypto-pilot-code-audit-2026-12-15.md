# Crypto extraction pilot code audit — 2026-12-15

## Scope and phase boundary
Extraction, source inventory, file integrity, and data-readiness only. No strategy research or backtest. No bulk extraction.

## Confirmed pilot
- Deepnote project: `Crypto Market Data Extraction QA` (`0a4916fa-e4ba-473f-8f4a-95d978961508`).
- Binance Vision daily 1m Kline ZIPs; Spot and USD-M Futures; BTCUSDT and ETHUSDT.
- Five daily files across 2024-12-31 and 2025-01-01; 329,787 ZIP bytes in the original pilot.
- Final rerun: `PILOT_PASS`, 5/5 files, 1,440 rows each, zero missing minutes, duplicates, ordering/alignment failures, OHLC violations, negative volume, or non-integer trade counts. ZIP CRC and SHA-256 sidecars passed.
- Final rerun reused all five verified local ZIPs; `new_downloads=0`.
- Fresh-process validation ran through a separate Python subprocess.

## Reproduced defects and fixes
1. **COIN-M path mapping:** `source_path("cm_futures", ...)` previously fell through to the USD-M prefix. It now maps to `data/futures/cm/`. The current pilot explicitly blocks COIN-M parsing until its distinct field schema is implemented and tested.
2. **Kline close time:** the old code recorded `close_time - open_time` but did not enforce the interval end. It now requires exactly 59,999 ms or 59,999,999 microseconds according to source timestamp units.
3. **Non-finite numbers:** `inf` in OHLC/volume fields could pass the old checks. The validator now rejects non-finite values across all 12 numeric fields.
4. **Taker-buy bounds:** taker-buy base/quote volumes could exceed their respective totals. The validator now enforces those bounds with a small floating-point tolerance.
5. **Integer fields:** open time, close time, and trade count must be integers.

## Regression evidence
- New tests: 10.
- Result: 10 PASS, 0 FAIL.
- Runtime: Python 3.13.18, pandas 2.2.3, requests 2.34.2.
- Pilot rerun: PASS, no new download; all five files reused after SHA-256 verification.
- Test file: `tests/test_crypto_pilot_validation.py`.
- Pilot code: `scripts/crypto/pilot_binance_m1_daily.py`.

## Historical symbol inventory — caveat
A one-time paginated public S3 listing snapshot reported:
- Spot monthly Kline symbol directories: 3,788.
- USD-M monthly Kline symbol directories: 1,094.
- COIN-M monthly Kline symbol directories: 272.
- Legacy example: BCCUSDT Spot 1m monthly archive keys from 2017-11 through 2018-11.

The listing endpoint used for the inventory is not clearly documented or endorsed by Binance's public README. Treat these counts as a dated discovery snapshot, not proof that every historical symbol/month is present or that the full universe is complete. Current exchange-info endpoints alone do not provide a historical delisted-symbol universe.

## Limitations before bulk extraction
- The pilot validates daily files only. Monthly archive metadata/checksum endpoints were probed, but a full monthly ZIP parse and daily-vs-monthly overlap reconciliation have not yet been completed.
- The 1 MB file-size guard is deliberately limited to small pilot files; it must not be reused as a bulk archive limit.
- COIN-M is path-discovered but parser-blocked until its distinct schema is implemented.
- Funding rate, open interest, mark/index price, trades, and historical contract metadata are not yet extracted or coverage-certified.
- No full per-symbol first/last-month inventory, listing/delisting timeline, or full-range gap audit exists yet.
- Full destination read-back for a bulk archive has not been tested.
- Binance Vision Dataset Terms v1.0 (last updated 2026-08-26) grant free access under CC BY-NC-SA 4.0 for permitted non-commercial uses, including purely personal historical backtesting. They expressly exclude live proprietary trading execution, automated commercial order generation, compensated signal distribution, and commercial exploitation; commercial use requires a separate written enterprise license. See https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md.

## Decision
**PILOT METHOD PASS — FULL CRYPTO ARCHIVE NOT CERTIFIED.**

The checksum-verified daily M1 method is proven only for the five BTC/ETH Spot and USD-M sample files. Do not start bulk extraction or mark crypto backtest-ready. Before bulk work, define the instrument universe, decide Spot vs USD-M vs COIN-M scope, complete monthly-file parser/overlap tests, estimate total bytes and storage, and obtain explicit approval for bulk download/storage.

No raw data was uploaded to GitHub. GitHub stores scripts, tests, manifests, inventory snapshots, and QA reports only.


## GitHub Actions status
The push-triggered workflow run `49396794986` was retried once. Both matrix jobs failed in approximately two seconds with `runner_id=0`, blank runner names, and no steps started. GitHub returned 404 for job logs because no log blob was produced. This is a runner-startup/infrastructure failure, not evidence that the tests failed. The same 10 regression tests and the five-file pilot passed in a fresh Deepnote subprocess. No pull request was opened and no merge to `main` was performed.

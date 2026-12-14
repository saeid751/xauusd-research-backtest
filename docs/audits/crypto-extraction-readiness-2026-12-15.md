# Crypto extraction readiness audit — 2026-12-15

## Scope
Extraction and data-quality readiness only. No strategy research or backtesting. No bulk download was performed.

## 1. Historical symbol inventory

A one-time, sequential metadata listing of the public Binance Vision S3 bucket was run with ListBucket v1 `Marker/NextMarker`, `max-keys=1000`, one request at a time, and a 5-second pause between pages. No ZIP or checksum object bodies were downloaded during this listing.

| Market | Symbol directories | Pages | Complete |
|---|---:|---:|---|
| Spot monthly Klines | 3,788 | 4 | yes |
| USD-M Futures monthly Klines | 1,094 | 2 | yes |
| COIN-M Futures monthly Klines | 272 | 1 | yes |

The snapshot lists are stored in:
- `data/crypto_inventory/2026-12-14/spot_monthly_kline_symbols.txt`
- `data/crypto_inventory/2026-12-14/um_futures_monthly_kline_symbols.txt`
- `data/crypto_inventory/2026-12-14/cm_futures_monthly_kline_symbols.txt`
- `data/crypto_inventory/2026-12-14/binance_monthly_kline_symbol_inventory.json`

Historical/legacy example: `BCCUSDT` appears in the Spot inventory; its 1m monthly archive keys cover 2017-11 through 2018-11 (13 months, with ZIP and CHECKSUM objects). This demonstrates that archive-prefix discovery is broader than a current active-symbol list.

Caveat: the public S3 listing endpoint `https://s3-ap-northeast-1.amazonaws.com/data.binance.vision` returned HTTP 200 and complete paginated listings, but Binance's public README does not clearly document or endorse this listing endpoint. The official status of automated bucket listing remains unconfirmed. Treat this as a dated technical inventory snapshot, not an unconditional completeness guarantee. Do not run continuous or high-concurrency listing jobs.

## 2. Archive metadata probes

For BTCUSDT and ETHUSDT, monthly 1m Spot and USD-M Futures ZIPs and their sidecar CHECKSUM files returned HTTP 200. Sidecar contents parsed as a 64-hex SHA-256 followed by the matching archive filename.

Five daily archive objects were also checked by HEAD before downloading. Total expected ZIP size was 329,787 bytes:
- BTCUSDT Spot, 2024-12-31;
- BTCUSDT Spot, 2025-01-01;
- ETHUSDT Spot, 2025-01-01;
- BTCUSDT USD-M Futures, 2025-01-01;
- ETHUSDT USD-M Futures, 2025-01-01.

## 3. Five-file M1 pilot — PASS

Final report: `reports/validation/binance_m1_daily_pilot_2024-12-31_2025-01-01.json`  
Pilot script: `scripts/crypto/pilot_binance_m1_daily.py`

The five ZIP files were checksum-verified, ZIP CRC-tested, parsed, and read back in a fresh process. The final rerun used the existing stored files (`reused_verified_files=5`, `new_downloads=0`), so no duplicate download occurred.
- Final verification run ID: `411288eb-11d4-48b8-8332-0d29409decf3` (`success`). Runtime: Python 3.13.18, pandas 2.2.3, requests 2.34.2.

| Check | Result |
|---|---|
| Files validated | 5 / 5 |
| Rows per file | 1,440 |
| Missing minutes | 0 |
| Duplicate timestamps | 0 |
| Timestamp ordering | PASS |
| Minute alignment | PASS |
| OHLC invariant violations | 0 |
| Negative volume rows | 0 |
| Non-integer trade-count rows | 0 |
| ZIP CRC | PASS |
| Archive SHA-256 vs sidecar | PASS |
| Fresh-process read-back | PASS |

Timestamp-unit behavior was confirmed from actual files:
- Spot 2024-12-31: milliseconds.
- Spot from 2025-01-01: microseconds.
- USD-M Futures 2025-01-01: milliseconds.

Actual schema differences were also confirmed:
- Spot sample files were headerless with 12 positional columns.
- USD-M Futures sample files included a header and used `quote_volume`, `count`, `taker_buy_volume`, and `taker_buy_quote_volume`; the pilot maps these to the canonical column names. Do not parse Spot and Futures with one assumed header convention.

## 4. Failures caught and corrected

### Attempt 1 — filesystem hard-link unsupported
- The Deepnote filesystem returned `OSError [Errno 95] Operation not supported` when the pilot tried to publish staged ZIPs using `os.link`.
- All five staged ZIP files remained in `raw/.staging`; no canonical file was overwritten.
- The pilot was changed to exclusive-create no-clobber copy with a post-copy SHA-256 check. If interrupted, a partial destination is preserved and treated as a conflict; it is never silently overwritten.
- Evidence: `reports/validation/crypto_pilot_attempts/binance_m1_pilot_attempt1_hardlink_failure.json`.

### Attempt 2 — USD-M Futures header aliases
- Three Spot files parsed; two Futures files were downloaded and checksum-verified but failed schema mapping because the Futures header used alternate names.
- Added explicit field aliases for `quote_volume`, `count`, `taker_buy_volume`, and `taker_buy_quote_volume`.
- The next fresh-process run parsed and validated all five stored ZIPs.
- Evidence: `reports/validation/crypto_pilot_attempts/binance_m1_pilot_attempt2_futures_header_mapping.json`.

These failures are retained to prevent recurrence. No raw file was deleted or overwritten.

## 5. License and use boundary

Binance Vision Terms v1.0, last updated 2026-08-26, provide the dataset free of charge under CC BY-NC-SA 4.0 for permitted non-commercial use, including purely personal non-production historical backtesting. Live proprietary execution, compensated signal distribution, and commercial products are excluded. Any redistributed derivatives must retain attribution and the same license. Keep raw data private unless redistribution rights are explicitly reviewed.

Official references:
- https://github.com/binance/binance-public-data
- https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md

## 6. Readiness decision

**The extraction method is technically proven for the five-file BTC/ETH daily M1 pilot only.** It is not a full crypto archive certification.

Not yet verified:
- all 3,788 Spot / 1,094 USD-M / 272 COIN-M symbols have M1 data;
- all historical months exist for each symbol;
- daily/monthly archive consistency and corrections;
- listing/delisting dates for every instrument;
- funding, open interest, mark/index price coverage;
- full-range timestamp, OHLCV, duplicate, and gap audits;
- full destination read-back for a bulk archive.

No monthly bulk download or full-universe extraction was started. Bulk extraction requires a declared universe and a separate size/storage approval. GitHub stores code, symbol inventory snapshots, and QA reports; raw ZIPs remain in the private Deepnote project.

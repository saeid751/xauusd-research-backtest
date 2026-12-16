# Crypto Market Data Extraction QA

## Scope and phase boundary
This project is for **market-data inventory, extraction, integrity checks, and backtest-readiness only**. Strategy research and backtesting are out of scope until the data gate passes.

## Primary source
- Binance Public Data archive: https://data.binance.vision/
- Official archive documentation: https://github.com/binance/binance-public-data
- Official Vision Dataset Terms: https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md
- Spot paths: `data/spot/{daily|monthly}/klines/{symbol}/{interval}/...`
- USD-M futures paths: `data/futures/um/{daily|monthly}/klines/{symbol}/{interval}/...`
- COIN-M futures are a separate market and must not be mixed with USD-M.
- Archive files have adjacent `.CHECKSUM` files. Verify them before parsing.
- Official README states daily files are published the next day and monthly files on the first Monday of the month.

## Data-use restrictions
The official Vision Dataset Terms (version 1.0, last updated 2026-08-26) make the data available free of charge under **CC BY-NC-SA 4.0** for permitted non-commercial uses, including purely personal, non-production historical backtesting. They exclude commercial licensing, live proprietary execution, compensated signal distribution, and commercial trading products. Any redistribution of derivatives must retain attribution and the same license. Do not publish or redistribute raw archives or derived datasets publicly without checking the license and the intended use. This project is limited to personal, non-production research.

## Timestamp and schema hazards
- Spot Kline timestamps changed to **microseconds from 2025-01-01**.
- USD-M Futures kline timestamps use milliseconds in the documented format.
- The parser must identify timestamp units by market/source metadata and validate plausible date bounds; never infer units from a single sample row.
- COIN-M has a distinct 12-field schema: contract quantity and base-asset volume must remain separate from USD-M quote-volume fields. Use `scripts/crypto/coinm_kline_validation.py`; the generic Spot/USD-M EMA backtest must refuse COIN-M until inverse-contract accounting is complete.
- Preserve the original archive bytes and raw timestamp integers. Normalize only in a derived copy to UTC.
- Do not synthesize missing candles or forward-fill them. A no-trade interval and a missing archive interval are different states.
- Binance may retroactively update archived files after discovering issues. Store collection date, original checksum, local SHA-256, and source URL to preserve reproducibility.

## Initial universe plan
1. Discover historical symbol directories from the public archive listing, with pagination, subject to confirming the access method and applicable terms.
2. Cross-check current Spot/Futures listings through official exchange metadata.
3. Preserve delisted symbols when their historical archive files exist.
4. Keep Spot, USD-M Perpetual, and COIN-M contracts separate.
5. For each symbol record base/quote assets, contract type, listing/delisting bounds where verifiable, archive first/last dates, and source evidence.

The current exchange-info endpoint alone is not a historical universe: it describes the present exchange state. Archive discovery and dated listing/delisting evidence are required to avoid survivorship bias. The public README's helper script is described as listing currently running symbols; do not treat it as a complete delisted-symbol inventory.

## Canonical extraction unit
- Base interval: 1 minute.
- Download unit: one symbol × one market type × one month × one interval.
- First pilot candidates: BTCUSDT and ETHUSDT, Spot and USD-M Perpetual, metadata/checksum probe first; only then a small date-range download.
- Higher intervals are derived from validated M1, not independently mixed with another source.

## Verified pilot evidence (2026-12-14)
- One-time monthly archive-prefix inventory: 3,788 Spot, 1,094 USD-M Futures, 272 COIN-M Futures symbol directories. Snapshot lists and pagination log are in `inventory/`.
- Historical example: BCCUSDT has 1m monthly archive keys from 2017-11 through 2018-11.
- Five daily M1 ZIPs were downloaded and checksum-verified: BTCUSDT Spot 2024-12-31 and 2025-01-01; ETHUSDT Spot 2025-01-01; BTCUSDT and ETHUSDT USD-M Futures 2025-01-01. Total ZIP bytes: 329,787.
- A fresh-process rerun re-read all five stored ZIPs without downloading again: `PILOT_PASS`, 5/5 files, each 1,440 rows, zero missing minutes, duplicates, ordering failures, timestamp-alignment failures, OHLC violations, negative volumes, or non-integer trade counts. ZIP CRC and SHA-256 sidecar comparisons passed.
- Spot timestamps were milliseconds on 2024-12-31 and microseconds on 2025-01-01; USD-M Futures remained milliseconds. Futures CSVs include a header and use `quote_volume`, `count`, `taker_buy_volume`, and `taker_buy_quote_volume`; the parser maps these to the canonical schema.
- The Deepnote workspace does not support hard links. The pilot was changed to exclusive-create no-clobber publication with post-copy SHA-256 verification; partial destinations are never silently overwritten.
- The five pilot ZIPs remain in this private Deepnote project and are mirrored as original binary files on GitHub branch `research/crypto-data-archive` (329,787 bytes; SHA-256 verified). The separate code/QA branch is `research/crypto-backtest-engine-qa`. This is a small engineering pilot only; the full historical candle archive is not committed to GitHub.

## Required manifest fields
`exchange, market_type, symbol, interval, month, source_url, source_file_name, source_bytes, source_checksum, downloaded_sha256, row_count, first_timestamp_raw, last_timestamp_raw, timestamp_unit, first_timestamp_utc, last_timestamp_utc, duplicate_count, invalid_ohlc_count, negative_volume_count, missing_interval_count, archive_status, parser_version, extraction_utc`.

## Mandatory gates
1. Source inventory is complete for the declared scope, including archived delisted instruments.
2. Each archive file exists, is non-empty, opens successfully, and passes its published checksum.
3. Raw SHA-256, byte count, row count, first/last timestamps, and timestamp unit are recorded.
4. Timestamps are unique, strictly ordered, and aligned to the requested interval.
5. OHLC invariants hold; volumes are finite and non-negative; trade counts are non-negative integers.
6. Calendar gaps are classified as no-trade, market maintenance, listing boundary, or unresolved archive gap. No silent fill.
7. Bid/Ask is preserved where the source provides it; exchange trades/klines are not misrepresented as a broker Bid/Ask feed.
8. Read-back from the approved storage destination reproduces the same SHA-256 and manifest inventory.
9. Only a fully reconciled scope can be marked `BACKTEST_READY`.

## Storage and safety
- Raw archive is immutable; derived normalized data lives separately.
- GitHub stores code, manifests, tests and reports; only the five-file pilot is mirrored as a small proof-of-storage. Do not treat GitHub as the destination for the full historical archive without a separate capacity/design review.
- No paid storage, heavy bulk download, overwrite, or public release without explicit approval.
- Do not start a second extraction for a symbol/month already in progress.

## Current readiness update (2026-12-16)
- COIN-M parser and mocked daily extraction route are implemented; synthetic full-day tests validate the separate schema, volume bounds and ZIP integrity.
- Full crypto regression suite in the isolated engine QA project: 28/28 passed.
- Private Kaggle dataset `kbpl751/crypto-market-data-archive` (ID 14436475) currently has a verified Spot-only pilot of three files. The two USD-M ZIPs are not yet uploaded to Kaggle.
- Kaggle CLI was not present after the project machine restart. It was not reinstalled because the previous installation approval was one-time; a fresh approval is required before reinstalling the official package to add the two USD-M files as a new dataset version.
- No real COIN-M archive has been downloaded; COIN-M parser validation is synthetic only. No strategy profitability or full-history backtest result exists.

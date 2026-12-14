# Cross-market extraction and data-QA standard

## Purpose and scope
This standard applies to the three active data projects (XAUUSD, Iran equities, crypto) and the next planned instruments (US 30 / Dow Jones, US 100 Tech / Nasdaq 100, EUR/USD). This phase is restricted to source inventory, historical extraction, data integrity, and backtest-readiness. Strategy discovery and backtesting are out of scope until the data gate passes.

## Non-negotiable rules
1. Inspect existing project files, manifests, runs, source versions, and remote storage before any download. Never re-download a verified file.
2. Keep raw source bytes immutable. Never overwrite, silently repair, forward-fill, or synthesize missing raw candles.
3. Every extraction unit is idempotent and resumable: instrument × market type × timeframe × date chunk.
4. Distinguish `PASS`, `NO_DATA`, `FAIL`, `UNVERIFIED`, and `PARTIAL`. HTTP 200, a non-empty file, or a passing row-count floor is not completeness.
5. Preserve source-specific timestamp integers and units. Normalize only in a derived copy to UTC.
6. Keep instrument-specific calendars and trading sessions. Do not apply a generic 24/5 or 24/7 calendar to every asset.
7. Do not create a research-ready label until source inventory, raw integrity, calendar coverage, and independent read-back all pass for the exact date range.
8. Keep GitHub branches separate. No merge to `main` without explicit approval. GitHub stores code, tests, manifests, and reports; bulk raw data remains in an approved data store.
9. No paid upgrade, heavy download, public release, overwrite, or destructive operation without explicit approval.

## Common extraction lifecycle

### A. Preflight and inventory
- Resolve the exact instrument identifier, asset class, market/contract type, quote currency, and source.
- Query the source's earliest available date separately for each timeframe; do not assume all intervals begin together.
- Inventory active and delisted instruments. Current exchange metadata alone is not a historical universe.
- Record source documentation URL, package/API version, timestamp unit, interval semantics, session calendar, update cadence, rate limits, file format, checksum mechanism, and licensing/usage restrictions.
- Inventory local/remote files and manifests before starting. Resume only missing or invalid chunks; never duplicate an active run.

### B. Raw extraction
- Use month-sized or smaller chunks with an exclusive end date and explicit UTC semantics.
- Separate Bid and Ask when the source provides them. Do not conflate exchange trades/klines with broker Bid/Ask.
- Use retries with exponential backoff, explicit per-request/process timeout, and bounded concurrency.
- Preserve partial outputs in a quarantine area with size, hash, command, exit code, stdout/stderr tail, and reason.
- Treat empty provider responses as `NO_DATA` only when the provider explicitly confirms an empty window; silent success with no file is `FAIL`.
- Publish a validated file atomically with no-clobber semantics.

### C. Raw-file validation
For every file, record and validate:
- source URL/path, source archive filename, byte count, published checksum (when available), locally computed SHA-256;
- parser and downloader versions, runtime versions, command parameters, extraction timestamp;
- row count, first/last raw timestamps, timestamp unit, normalized UTC bounds;
- non-empty file, exact expected columns, parseability, finite numeric values;
- unique, strictly increasing timestamps aligned to the requested interval;
- OHLC invariants, non-negative volume and trade count, and any source-specific volume semantics;
- no duplicate instrument/time keys across chunks or files;
- file coverage against the instrument's expected trading calendar.

A minimum row count is only a sanity floor; it cannot replace interval-by-interval coverage reconciliation.

### D. Gap and calendar classification
Every gap must be assigned one of:
- scheduled market closure/maintenance;
- exchange/provider holiday or early close supported by dated evidence;
- instrument not yet listed or already delisted;
- no-trade interval where the source's candle semantics omit empty intervals;
- documented provider outage or archive gap;
- unresolved/unverified.

Do not fill unresolved gaps. The expected calendar is asset- and source-specific:
- XAUUSD OTC: provider schedule, daily maintenance, weekend, DST, dated holiday notices, and historical session-regime boundaries.
- US indices: cash-index/CFD schedule versus futures schedule; regular session, extended hours, holidays, early closes, DST, and contract/source identity must be explicit.
- EUR/USD: FX 24/5 calendar, weekend reopen/close, holidays, provider-specific maintenance and DST.
- Iran equities: Iranian exchange sessions and holidays, trading halts, symbol changes, delistings, price-adjustment regime, and the correct local trading calendar.
- Crypto: 24/7 exchange operation does not guarantee a candle for every minute. Distinguish no trades from missing archive objects, exchange outages, symbol listing/delisting, and maintenance.

### E. Derived timeframes
- Use the validated base interval as the single source of truth.
- Build higher timeframes only after raw-source gates pass for the selected window.
- A derived bar is complete only when all expected source intervals for that instrument/session are present.
- Never aggregate across a closure or unresolved gap as if it were a continuous bar.
- Record source-file hashes, output hashes, row counts, expected source counts, completeness flags, and calendar version in a derived manifest.
- Read every output back in a fresh process and reconcile it to the manifest.

### F. Independent certification
A range is `BACKTEST_READY` only if:
1. the declared universe and date range are fully inventoried;
2. all expected files exist and no duplicate/orphan files remain;
3. published checksums and local SHA-256 values reconcile;
4. no invalid timestamp, duplicate, ordering, OHLC, or volume violations remain;
5. all expected-open gaps are resolved or supported by exact dated evidence;
6. Bid/Ask alignment passes where applicable;
7. volume-dependent features have valid volume semantics;
8. the derived timeframe build passes and is read-back verified;
9. an independent process reproduces the same manifest and hashes.

A `PASS` for one period does not certify other periods or another instrument.

## Market-specific extraction plans

### 1. XAUUSD
- Source: Dukascopy via pinned `dukascopy-node@1.52.0`.
- Instrument: `xauusd` (Gold vs US Dollar), not XAUUSDT.
- Base: M1, Bid and Ask separately, UTC; preserve epoch-millisecond source timestamps.
- `-fl` includes flat candles but does not guarantee a row for every expected-open minute.
- Modern documented product-session model starts at 2011-04-10 22:00 UTC. Pre-launch 2003–2011 session/provenance remains unverified.
- Dukascopy is an OTC feed and is not guaranteed to match a broker's execution feed.
- The V18 audit blocks Dev/Validation because of 196 expected-open missing M1 minutes per side across 2016–2024 and blocks the full archive due pre-launch uncertainty and three 2012 closure conflicts. Lockbox 2025–2026 passed the V18 calendar gate.

### 2. US 30 / Dow Jones, US 100 Tech / Nasdaq, EUR/USD
The official Dukascopy instrument pages list these candidates:
- USA 30 Index: `usa30idxusd`; M1 earliest 2013-09-30 13:34 UTC. It is a provider index/CFD candidate for Dow Jones exposure; confirm the exact underlying benchmark mapping before treating it as the DJIA.
- USA 100 Technical Index: `usatechidxusd`; M1 earliest 2011-09-19 13:30 UTC (H1 begins 2011-09-18 21:00 UTC; D1 begins 1990-11-07). It is a provider US-tech index/CFD candidate; the official page does not explicitly identify it as the Nasdaq-100, so confirm the benchmark mapping before using that label.
- EUR/USD: `eurusd`; M1 earliest 2003-05-04 21:00 UTC; D1 begins 1973-03-01.

The USA 30 and USA 100 instruments are index/CFD products, not CME YM/NQ futures. If actual Dow/Nasdaq futures are intended, select a futures source and contract-roll policy separately. Before any large extraction, run a small Bid/Ask M1 pilot for each selected instrument, validate first/last timestamps, timestamp units, sessions, DST, holidays, and no-data windows. Official instrument references:
- https://www.dukascopy-node.app/instrument/usa30idxusd
- https://www.dukascopy-node.app/instrument/usatechidxusd
- https://www.dukascopy-node.app/instrument/eurusd
- https://www.dukascopy-node.app/config/cli

### 3. Crypto
Primary candidate: Binance Public Data archive.
- Spot monthly/daily Klines and USD-M Futures Klines are separate paths and separate markets.
- Archive files have adjacent `.CHECKSUM` files.
- Official Vision Dataset Terms v1.0 (2026-08-26) state that data are free of charge under CC BY-NC-SA 4.0 for permitted non-commercial uses, including purely personal non-production historical backtesting. Live proprietary execution, compensated signal distribution, and commercial products are excluded; derivatives redistributed must retain attribution and the same license. Keep raw data private unless redistribution rights are explicitly reviewed.
- Binance may retroactively update archive files; record collection date, original sidecar checksum, local SHA-256, and source URL.
- The current Spot/Futures helper script is documented for currently running symbols, not as a complete delisted-symbol inventory. A proposed public S3 listing host appears in community material, but official support is unconfirmed; do not make a completeness claim until the listing method and terms are confirmed.
- Spot Kline timestamps are microseconds from 2025-01-01; USD-M Futures timestamps are milliseconds in the documented format.
- Daily archives are published the next day; monthly archives on the first Monday of the month.
- Do not use current `exchangeInfo` alone to define the historical universe. Discover archived symbol directories and reconcile listing/delisting evidence.
- Keep Spot, USD-M Perpetual, and COIN-M Futures separate. Funding, Open Interest, Mark Price, and Index Price are separate datasets with their own coverage.
- A one-time, sequential public S3 prefix listing (ListBucket v1 Marker/NextMarker, 5-second pauses, no archive object downloads) returned 3,788 Spot, 1,094 USD-M, and 272 COIN-M monthly-kline symbol directories. The snapshot is stored under `data/crypto_inventory/2026-12-14/`. BCCUSDT appears in the historical Spot list and its 1m monthly archive keys span 2017-11 through 2018-11. This is a technical public-bucket listing; Binance's official documentation does not clearly endorse this listing endpoint, so its support status remains a caveat even though the request returned HTTP 200.
- Metadata-only HEAD/checksum probes for BTCUSDT and ETHUSDT monthly Spot and USD-M files returned HTTP 200; checksum sidecars contained valid 64-hex SHA-256 values and matching filenames.
- The five-file daily BTC/ETH Spot + USD-M M1 pilot (2024-12-31 and 2025-01-01) passed: 5/5 files, 1,440 rows each, zero missing minutes/duplicates/OHLC errors/negative volumes, ZIP CRC and SHA-256 sidecars PASS, fresh-process read-back PASS. It confirmed Spot ms→µs at 2025-01-01 and Futures ms, plus different Futures header aliases. Report: `reports/validation/binance_m1_daily_pilot_2024-12-31_2025-01-01.json`; details: `docs/audits/crypto-extraction-readiness-2026-12-15.md`. Final verification runtime: Python 3.13.18, pandas 2.2.3, requests 2.34.2.
- Two pilot failures were retained and corrected: Deepnote does not support hard links, so the script now uses exclusive-create no-clobber copy with post-copy SHA-256; Futures header aliases are explicitly normalized. No raw file was overwritten.
- No monthly bulk download or full-universe extraction was started. The pilot proves only the tested five daily files, not all symbols/months. A declared scope and storage approval are required before bulk extraction.
- Official source and terms: https://github.com/binance/binance-public-data and https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md

### 4. Iran equities
- Source discovery and bulk extraction use TSETMC market endpoints; daily session calendar is Saturday–Thursday with Friday excluded, subject to official closures and instrument-specific halts.
- Preserve instrument IDs and history for delisted symbols; symbol strings alone are not stable identifiers.
- Manifest terminal statuses must distinguish `PASS` from explicit `NO_DATA`; reconcile candidate trading dates, duplicates, orphan files, and missing dates.
- Preserve original prices and adjustment metadata; do not mix adjusted and unadjusted series without an explicit field/version.
- Do not start a duplicate run while the existing Deepnote extraction run is active.

## Current project coordination

Machine-readable status, run IDs, code blob hashes, runtime versions, test counts, and readiness gates are recorded in `reports/validation/market_extraction_status_2026-12-15.json`.
- XAUUSD: archive inventory is present; calendar readiness is still blocked for Dev/Validation and full history. On the audit branch, the M1 minute-alignment check and 900-second CLI timeout/quarantine were added; 130 primary + 66 auxiliary tests passed in Deepnote (196 total). See `docs/audits/xauusd-extraction-readiness-2026-12-15.md` and `reports/validation/xauusd_calendar_evidence_v18_summary.json`.
- Iran: existing Deepnote run `0bcfb29a-996e-42e8-8f8b-efe9ad9fa0f9` remains `running`; latest logged checkpoint is 825/1,000 dates (through 2009-06-16). A critical old-code defect was found: every successful 1,000-date chunk could overwrite the two-session instrument master before the full 7,498-date calendar was terminal. The old master was copied to safety project `474e210c-4695-4444-8a58-5d8d64a6c37d`; the next-run code now verifies all candidate dates and refuses master overwrite. Five regression tests pass. The active run still has the old code loaded and may create a partial master at chunk end; inspect it after completion and do not treat it as authoritative. See `docs/audits/iran-extraction-readiness-2026-12-15.md`.
- Crypto: a separate Deepnote QA project has been created. Metadata-only archive probes for BTCUSDT/ETHUSDT Spot and USD-M Futures returned HTTP 200 for archive objects and checksum sidecars. No ZIP files have been downloaded. Historical symbol-prefix enumeration is still unresolved and must be fixed before claiming a complete universe.

## Failure-prevention lessons recorded from XAUUSD
- A file can pass structural validation while containing second-offset timestamps; require exact interval alignment at the first gate.
- Download success and `--strict` are not archive certification; run an independent calendar/gap audit.
- Use bounded timeouts and preserve partial staging on timeout.
- Do not assume modern session hours for historical periods.
- Keep dated closures separate from generic holiday rules; never generalize one year's holiday schedule to another.
- A successful representative-month resample is not a full-archive derived-data certification.
- Do not report a run as complete until file-level hashes, manifest reconciliation, and fresh-process read-back are complete.

# Multi-market Cloud Runner storage architecture

Date: 2026-12-15
Branch: `infra/multi-market-cloud-runner-2026-12-15`
Code: `scripts/multi_market_infra.py`

This document defines the shared storage, safety and validation contract for XAUUSD, crypto, EURUSD, Dow Jones and Nasdaq. It is an architecture/planning record and is not permission to download or buy anything.

## 1. Separated layers (one root per market archive)

Every market archive root uses these layers. Directories are created by `ensure_layout()`.

| Layer | Path | Content | Rule |
|---|---|---|---|
| Incoming raw | `raw/incoming/` | downloaded ZIP/CSV before validation | temporary; interrupted downloads preserved for diagnosis |
| Immutable raw | `raw/immutable/` | provider bytes + checksums | never rewritten or deleted |
| Validated raw | `raw/validated/` | raw bytes that passed integrity checks | same bytes as immutable, referenced by manifest |
| Processed | `processed/` | derived M1..MN1 Parquet | derived only from validated M1 |
| Quality control | `quality_control/` | JSON QC and read-back reports | one per batch/file |
| Manifests | `manifests/` | file list, sizes, SHA-256, provenance | required before any archive claim |
| Checkpoints | `checkpoints/` | resume state per batch | atomic write after each batch |
| Backtest inputs | `backtest_inputs/` | validated research inputs only | never from unvalidated data |
| Backtest results | `backtest_results/` | outputs + data manifest reference | must reference validated data |
| Temporary | `tmp/` | scratch only | never persistent, never a source of truth |

A market must not share its processed tree with another market. The legacy flat XAUUSD directory `data/output/xauusd_all/` stays unchanged.

## 2. Safety rules

1. **No overwrite.** `publish_exclusive(src, dest)` opens the destination with `O_CREAT|O_EXCL`. If the destination exists with the same SHA-256 and size it returns `skipped_existing_verified`; if it differs it raises `ConflictError` and leaves the file untouched.
2. **Interrupted copies are kept.** A partial exclusive copy is not deleted; it remains a conflict until inspected.
3. **Atomic metadata.** Manifests and checkpoints use temp file + `os.replace`.
4. **Verified before reuse.** A file is healthy only when size and SHA-256 match the manifest (`is_healthy`, `plan_resume`).
5. **Checkpoint per batch.** `save_checkpoint` after each completed batch; `load_checkpoint` at start.
6. **Disk preflight.** `disk_preflight(path, required_bytes, headroom_ratio=0.30)` must return `ok=true` before a download starts. It fails when free space is less than payload + 30% headroom.
7. **No fabrication.** Do not forward-fill missing prices or invent candles. Gaps are recorded, not filled.
8. **No HTTP-200 completeness claim.** Completion needs full coverage, manifest, SHA-256, QC and independent read-back.

## 3. Mandatory validation sequence (before any backtesting)

1. Source discovery.
2. Historical coverage inventory.
3. Storage preflight (`disk_preflight`).
4. Controlled extraction.
5. Independent integrity verification (`verify_manifest`).
6. Timestamp and UTC validation (`validate_timeframe_frame`).
7. Duplicate detection.
8. Missing-data and gap analysis.
9. OHLC and volume validation.
10. Timeframe boundary validation (M5, M15, M30, H1, H4, D1, W1 Monday UTC, MN1 calendar month UTC).
11. Independent read-back in a fresh process.
12. Immutable archival of verified data.
13. Backtesting and statistical research.

No strategy backtest may use a dataset that has not passed steps 1–12.

## 4. Provider adapters

- **XAUUSD / EURUSD / index CFD proxies:** pinned `dukascopy-node@1.52.0`, month-sized `[from, to)` UTC windows, M1, flat candles retained, Bid and Ask stored separately.
- **Crypto:** Binance Vision archive. Spot, USD-M Futures and COIN-M Futures are separate parsers and separate instrument identities. `parse_binance_kline_csv(raw, market)` detects milliseconds vs microseconds from the file (Spot moved from ms to µs on 2025-01-01; USD-M sample stayed ms on 2025-01-01). COIN-M is explicitly rejected until its distinct schema is implemented.
- **Equity indices:** instrument identity must be fixed before extraction: cash index vs futures vs CFD proxy. `MARKETS` records the candidates; no index download is authorized.

## 5. Destinations

- **GitHub:** code, tests, docs, manifests, inventory snapshots, QA reports. Raw candle archives are not committed to ordinary Git history.
- **Kaggle:** verified datasets/archives, private unless explicitly authorized. XAUUSD keeps the verified 47-part private strategy; do not retry the failed large single-dataset upload.
- **Every upload:** verify remote file count, sizes, SHA-256 and read-back; record destination and result.

## 6. Crypto history scope (12 core Spot symbols)

Earliest Binance Vision month probed: BTCUSDT/ETHUSDT 2017-09, BNBUSDT 2018-01, ADAUSDT 2018-05, XRPUSDT/TRXUSDT/XLMUSDT 2019-01, ZECUSDT/LINKUSDT 2019-07, DOGEUSDT 2020-01, SOLUSDT 2021-01, HYPEUSDT 2026-10. Total to 2026-11: 1,051 symbol-months. Full extraction is blocked by disk; Nov 2026 remains the only verified month.

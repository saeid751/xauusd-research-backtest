# Crypto backtest engine QA report — 2026-12-16

## Scope and reproducibility
- Deepnote project: Crypto Backtest Engine QA
- Project ID: cab28c95-1beb-4065-801f-2fc61699d856
- Notebook ID: 6db74427456c4eb09cfabea06602ac35
- Accepted detached run: b0600419-96df-4e80-a758-48cb49b2740b
- Accepted run status: success; completed 2026-12-16T01:45:51.804Z
- Storage mode: read-only; no network calls, downloads, remote writes, or raw-data changes.
- Git branch: research/crypto-backtest-engine-qa

## Unit tests — PASS 6/6 (Spot/USD-M engine)
The accepted engine suite completed successfully in 0.023 seconds; process exit code 0.
1. OHLCV resampling semantics.
2. Close-confirmed signal with next-bar-open execution.
3. Explicit anti-lookahead assertion: the first close-confirmed EMA signal enters at the next bar open.
4. Costs cannot improve net trade return.
5. Spot long-only vs USD-M long/short switch.
6. Invalid parameter rejection.

A later exploratory run (3bf2209b-d943-42e0-bd21-9af3bb015458) passed a temporary generic COIN-M fixture, but that approach was rejected and reverted: COIN-M contract/base-asset volume fields must not be interpreted as USD-M quote-volume fields. That run is not accepted as COIN-M validation.

## Local archive validation
Five pre-existing daily ZIPs were copied from the extraction QA project into the isolated backtest project. Each passed ZIP CRC, schema normalization, UTC timestamp, exact 1,440-row daily coverage, ordering, uniqueness, OHLC, volume, and close-time interval checks.

| Market | Symbol | UTC day | M1 rows | SHA-256 |
|---|---|---|---:|---|
| Spot | BTCUSDT | 2024-12-31 | 1,440 | 756551b6eb4f0a0173af3333762e6c95d08c7503bb3b7b79807e10a02575a4af |
| Spot | BTCUSDT | 2025-01-01 | 1,440 | 10a12909f1b0e3fcc6b7f502e5ea9be5d1ba3455dd8ab16cc61c8650640ba7c0 |
| Spot | ETHUSDT | 2025-01-01 | 1,440 | 26cc71cf7a2bd0232cf0e8aaaf529fc6674ba20059028023eb346232ee4dbf91 |
| USD-M | BTCUSDT | 2025-01-01 | 1,440 | 0904f4a99249d72991ff1c5aad335508bcaeeb8bc5500131d2489363b9c242fc |
| USD-M | ETHUSDT | 2025-01-01 | 1,440 | dff6b1db386f5b7f47521d47e66b9ce067887830f41bce3498aa40a3a53c475c |

Total: 7,200 M1 rows, resampled into 1,440 five-minute bars across four market/symbol groups.

## EMA baseline smoke test
Parameters: EMA 9/21, signal computed from completed close, execution at next bar open, fee 4 bps per side, slippage 2 bps per side; Spot long-only, USD-M long/short.

| Market | Symbol | M5 bars | Trades | Win rate | Net return | Profit factor | Max DD |
|---|---|---:|---:|---:|---:|---:|---:|
| Spot | BTCUSDT | 576 | 11 | 27.2727% | +1.254620% | 1.5403 | -1.753644% |
| Spot | ETHUSDT | 288 | 8 | 12.5000% | -2.578964% | 0.0502 | -2.713067% |
| USD-M | BTCUSDT | 288 | 14 | 21.4286% | -2.047395% | 0.3132 | -2.601850% |
| USD-M | ETHUSDT | 288 | 16 | 6.2500% | -5.046577% | 0.0234 | -5.046577% |

**These returns are not evidence of a tradable edge.** Coverage is only one to two days per symbol. The run verifies parser, resampling, signal timing, execution path, and cost plumbing—not strategy profitability.

## COIN-M: separate parser and current test status
- A dedicated validator already exists at `scripts/crypto/coinm_kline_validation.py`; it preserves COIN-M contract-volume and base-asset-volume semantics and includes an inverse-PnL primitive requiring an explicit contract multiplier.
- Its dedicated tests are at `tests/test_coinm_kline_validation.py` (10 tests).
- Both files were copied into the isolated Deepnote QA project, and the notebook test discovery was broadened to `test_*.py`.
- The combined rerun was not completed: Deepnote returned `Rate limit exceeded` from `create_run`. No run ID was returned, so no result is claimed.
- No real COIN-M ZIP has been downloaded or validated.

## Explicit limitations before research-grade backtesting
- No full historical data coverage or broad point-in-time symbol universe.
- No delisted-symbol survivorship control.
- No funding rates, borrow costs, liquidation, leverage, contract multipliers, tick/lot constraints, partial fills, market impact, or exchange outages in the generic EMA engine.
- No independent OOS/validation/lockbox periods or statistical confidence/overfitting controls.
- COIN-M parser tests still need an executed run in the current QA project, followed by validation against a real COIN-M archive when its pilot is approved.

## GitHub files
- `crypto_backtest_engine.py`
- `tests/test_crypto_backtest_engine.py`
- `scripts/crypto/coinm_kline_validation.py`
- `tests/test_coinm_kline_validation.py`
- `docs/crypto-backtest-engine-qa.md`
- `reports/validation/crypto_backtest_engine_smoke_2026-12-16.md`
- Branch: `research/crypto-backtest-engine-qa`

No merge to main was performed.

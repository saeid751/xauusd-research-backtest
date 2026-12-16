# Crypto backtest engine QA report — 2026-12-16

## Scope and reproducibility
- Deepnote project: Crypto Backtest Engine QA
- Project ID: cab28c95-1beb-4065-801f-2fc61699d856
- Notebook ID: 6db74427456c4eb09cfabea06602ac35
- Accepted full regression run: dbcab078-312e-47d4-a565-51cf875cba63
- Run status: success; completed 2026-12-16T02:02:23.090Z
- Storage mode: read-only; no network calls, downloads, remote writes, or raw-data changes.
- Git branch: research/crypto-backtest-engine-qa

## Full regression suite — PASS 28/28
The notebook ran `python -m unittest discover -s tests -p 'test_*.py' -v`; process exit code 0; 28 tests completed in 0.379 seconds.

Breakdown:
- 7 generic engine tests: OHLCV resampling, next-bar execution, anti-lookahead timing, costs, Spot/Futures switch, invalid parameters, and a synthetic COIN-M schema/volume-semantics fixture.
- 10 dedicated COIN-M validator tests: complete-day coverage, missing-minute rejection, both volume invariants, non-finite rejection, headered/headerless ZIP parsing and CRC, inverse P&L examples for long and short, and multiplier validation.
- 1 mocked COIN-M download integration test: verifies `download_one` routes COIN-M through its dedicated parser. Network responses are faked; no download was performed.
- 10 existing Spot/USD-M pilot parser tests: timestamp, close-time, volume, finite-value, market-prefix and schema separation checks.

## Local archive validation
Five pre-existing daily ZIPs were read locally. Each passed ZIP CRC, schema normalization, UTC timestamp, exact 1,440-row daily coverage, ordering, uniqueness, OHLC, volume, and close-time interval checks.

| Market | Symbol | UTC day | M1 rows | SHA-256 |
|---|---|---|---:|---|
| Spot | BTCUSDT | 2024-12-31 | 1,440 | 756551b6eb4f0a0173af3333762e6c95d08c7503bb3b7b79807e10a02575a4af |
| Spot | BTCUSDT | 2025-01-01 | 1,440 | 10a12909f1b0e3fcc6b7f502e5ea9be5d1ba3455dd8ab16cc61c8650640ba7c0 |
| Spot | ETHUSDT | 2025-01-01 | 1,440 | 26cc71cf7a2bd0232cf0e8aaaf529fc6674ba20059028023eb346232ee4dbf91 |
| USD-M | BTCUSDT | 2025-01-01 | 1,440 | 0904f4a99249d72991ff1c5aad335508bcaeeb8bc5500131d2489363b9c242fc |
| USD-M | ETHUSDT | 2025-01-01 | 1,440 | dff6b1db386f5b7f47521d47e66b9ce067887830f41bce3498aa40a3a53c475c |

Total: 7,200 M1 rows, resampled into 1,440 five-minute bars across four market/symbol groups.

## GitHub raw-data mirror
All five original binary ZIPs are also stored on the separate private-repository branch `research/crypto-data-archive` (commit `6403e919c4e0e54f59235241c9d40ef96f7467e2`). Its manifest records the same five local SHA-256 values and original byte sizes; the branch tree confirms all five binary blobs and a total of 329,787 bytes. The code branch contains `.zip.b64` transfer-bridge files, while the data branch contains original `.zip` binaries. The two branches are separate and neither is merged to `main`.

## EMA baseline smoke test
Parameters: EMA 9/21, signal computed from completed close, execution at next bar open, fee 4 bps per side, slippage 2 bps per side; Spot long-only, USD-M long/short.

| Market | Symbol | M5 bars | Trades | Win rate | Net return | Profit factor | Max DD |
|---|---|---:|---:|---:|---:|---:|---:|
| Spot | BTCUSDT | 576 | 11 | 27.2727% | +1.254620% | 1.5403 | -1.753644% |
| Spot | ETHUSDT | 288 | 8 | 12.5000% | -2.578964% | 0.0502 | -2.713067% |
| USD-M | BTCUSDT | 288 | 14 | 21.4286% | -2.047395% | 0.3132 | -2.601850% |
| USD-M | ETHUSDT | 288 | 16 | 6.2500% | -5.046577% | 0.0234 | -5.046577% |

**These returns are not evidence of a tradable edge.** Coverage is only one to two days per symbol. The run verifies parser, resampling, signal timing, execution path, and cost plumbing—not strategy profitability.

## COIN-M scope and limits
- Dedicated parser: `scripts/crypto/coinm_kline_validation.py`; it preserves contract-volume and base-asset-volume semantics and includes an inverse-PnL primitive requiring an explicit contract multiplier.
- The 10 dedicated COIN-M unit tests and 1 mocked downloader integration test passed.
- No real COIN-M archive has been downloaded or validated. The mocked test verifies routing and validation only.
- Funding, borrow, liquidation, leverage, partial fills, market impact, maker/taker schedules, symbol tick/lot sizes and exchange outages are not modeled in the generic EMA engine.
- No full historical data coverage, point-in-time symbol universe, delisted-symbol survivorship control, independent OOS/validation/lockbox periods, or statistical confidence/overfitting controls.

## GitHub Actions status
A push triggered both the crypto test workflow and the repository's extraction regression workflow. Both reported failure, but their job records had `runner_id=0`, empty step lists, and no downloadable logs. Thus no GitHub-hosted test step is shown as having started; this is not evidence that the Python tests failed. The authoritative executed regression result in this report is the successful Deepnote run above. GitHub Actions runner/service issue remains unresolved.

## GitHub files
- `crypto_backtest_engine.py`
- `tests/test_crypto_backtest_engine.py`
- `scripts/crypto/coinm_kline_validation.py`
- `tests/test_coinm_kline_validation.py`
- `tests/test_coinm_download_integration.py`
- `scripts/crypto/pilot_binance_m1_daily.py`
- `tests/test_crypto_pilot_validation.py`
- `docs/crypto-backtest-engine-qa.md`
- `reports/validation/crypto_backtest_engine_smoke_2026-12-16.md`
- Branch: `research/crypto-backtest-engine-qa`

No merge to main was performed.

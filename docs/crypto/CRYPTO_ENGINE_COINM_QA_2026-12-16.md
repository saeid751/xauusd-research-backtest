# Crypto engine and COIN-M parser QA — 2026-12-16

## Verified

- Existing engine notebook smoke test passed: 6 unit tests.
- Existing five local Binance pilot ZIPs passed archive QA: 5/5 files, 1,440 rows each; Spot BTC spans two days, Spot ETH one day, USD-M BTC/ETH one day each.
- EMA crossover smoke-test pipeline executed on 5-minute bars with close-confirmed / next-open execution and explicit fee/slippage assumptions. This is execution QA only, not a profitability claim.
- Dedicated COIN-M parser added at `scripts/crypto/coinm_kline_validation.py`.
- COIN-M extraction path routes through the dedicated parser; its 12-field schema preserves contract quantity, base-asset volume, taker-buy contracts and taker-buy base volume without relabeling them as USD-M quote-volume fields.
- COIN-M daily archive parser checks ZIP CRC, schema, finite numeric values, OHLC invariants, timestamp order/alignment, 1,440-minute coverage, 1m close-time interval and taker-volume bounds.
- Separate `resample_coinm_ohlcv` preserves COIN-M contract/base-volume semantics.
- Generic Spot/USD-M EMA backtest deliberately rejects COIN-M input. COIN-M inverse PnL primitive requires an explicit contract multiplier and returns gross PnL in base asset; fees/funding and full margin/liquidation simulation are not included.
- Full regression suite passed: **28 tests** (engine, Spot/USD-M validation, COIN-M parser, inverse PnL formula, and mocked COIN-M extraction integration).

## COIN-M validation boundary

- Tests use deterministic synthetic full-day COIN-M fixtures; no real COIN-M archive was downloaded.
- Binance's published COIN-M Kline schema uses contract volume and base-asset volume fields, not USD-M quote-asset volume fields.
- Binance's published inverse PnL formula is implemented as:
  `direction * contracts * contract_multiplier_usd * (1 / entry_price - 1 / exit_price)`.
- The contract multiplier is never inferred; it must be supplied from the relevant symbol's contract specifications.
- No COIN-M profitability result is claimed.

## Storage status

- Private Kaggle Spot pilot: verified at `kbpl751/crypto-market-data-archive`, dataset ID `14436475`, `isPrivate=true`.
- Three Spot files were downloaded back from Kaggle and their extracted CSV contents matched local ZIP members byte-for-byte by SHA-256.
- Two USD-M Futures pilot ZIPs remain local in the Crypto Deepnote project and are not yet in the Kaggle pilot.
- Five raw pilot ZIPs have not yet been verified in this GitHub branch. This branch stores code, tests and reports, not the raw pilot ZIPs.
- Full historical archive extraction and long-horizon OOS backtest remain outstanding.

## Evidence

- Engine QA project: `Crypto Backtest Engine QA`
- COIN-M QA notebook: `COIN-M Parser QA`
- Latest full regression run: `11ebb0cc-7803-4b34-92ed-2f63a3d5fcaf`
- Latest full regression result: 28/28 passed.
- Kaggle read-back run: `51e41783-fccd-457f-8b6a-3c963c8b6bb3`
- GitHub branch: `research/crypto-backtest-engine-qa`

No main-branch merge was performed.

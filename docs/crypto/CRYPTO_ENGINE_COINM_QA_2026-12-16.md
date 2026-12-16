# Crypto engine and COIN-M parser QA — 2026-12-16

## Verified

- Full regression suite in the current engine QA notebook passed: **28/28 tests**, run `dbcab078-312e-47d4-a565-51cf875cba63`.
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
- Two USD-M Futures pilot ZIPs are now stored in the GitHub data archive branch, but are not yet uploaded to Kaggle.
- All five original raw pilot ZIPs (329,787 bytes total) are now stored and independently verified on the separate GitHub branch `research/crypto-data-archive`; each downloaded base64 representation matched the source ZIP payload exactly, and the Git blob SHA matches the created binary blob. The code branch retains a base64 transfer bridge; the dedicated data branch contains the original binary ZIPs.
- Full historical archive extraction and long-horizon OOS backtest remain outstanding.

## Evidence

- Engine QA project: `Crypto Backtest Engine QA`
- COIN-M QA notebook: `COIN-M Parser QA`
- Latest full regression run: `dbcab078-312e-47d4-a565-51cf875cba63` (current engine QA project). Earlier COIN-M QA notebook run `11ebb0cc-7803-4b34-92ed-2f63a3d5fcaf` is retained as historical evidence.
- Latest full regression result: 28/28 passed.
- Kaggle read-back run: `51e41783-fccd-457f-8b6a-3c963c8b6bb3`
- GitHub code/QA branch: `research/crypto-backtest-engine-qa`
- GitHub raw-data branch: `research/crypto-data-archive` (commit `6403e919c4e0e54f59235241c9d40ef96f7467e2`)
- The temporary GitHub Actions materialization workflow failed before producing binary files and was removed; the dedicated data branch was populated directly with binary Git objects.

No main-branch merge was performed.

## Current external-operation blocker

- After the Crypto QA project's machine restart, the Kaggle CLI package is no longer installed in that environment. The previous installation approval was one-time; no reinstallation was attempted without fresh approval.
- The two existing USD-M ZIPs are staged locally and now stored in GitHub. To add them to the existing private Kaggle dataset as a new version (preserving prior versions), fresh approval is required to reinstall the official Kaggle CLI package in the Crypto QA project.

## GitHub CI status

- Deepnote full regression suite: 28/28 passed.
- The latest push triggered both `Crypto engine and parser tests` and `Extraction regression tests`; both failed immediately with `runner_id=0`, no runner name, no steps and no downloadable logs. The remote CI runner issue remains unresolved. Do not treat GitHub CI as green. Deepnote's 28/28 result is the verified execution evidence.
- The temporary binary-materialization workflow also failed before creating raw ZIPs and was removed. The raw archives were then stored directly as binary Git objects on `research/crypto-data-archive` and independently verified against the source base64 payloads.

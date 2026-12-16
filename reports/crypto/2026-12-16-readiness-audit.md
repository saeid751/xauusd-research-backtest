# Crypto readiness audit — 2026-12-16

## Scope and evidence

This report records the verified state after correcting the Binance Vision COIN-M CSV header aliases.

### Completed and verified

- Updated `scripts/crypto/coinm_kline_validation.py` to normalize the observed COIN-M header names `quote_volume` and `taker_buy_quote_volume` to the canonical COIN-M base-asset volume fields. This mapping is confined to the COIN-M parser; Spot and USD-M parsing is unchanged.
- Added regression test `test_headered_zip_accepts_binance_vision_coinm_volume_aliases`.
- Deepnote full regression suite: **29/29 PASS** (run `b36a1d39-225f-4ee1-84e8-2ac79b887875`).
- Deepnote local archive/backtest smoke test: **PASS** (run `459546b3-6410-464f-8c8e-7a42fc382a97`). Five pre-existing Spot/USD-M ZIPs were read, each with 1,440 rows; the EMA 9/21 execution/cost pipeline ran on 5-minute bars. This is engineering smoke coverage only, not an edge result.
- COIN-M live one-day pilot: **PASS** (run `17a60487-fa13-4d35-9951-265d95b7752d`). The existing local ZIP was reused after checksum verification; no second ZIP download occurred. It contains 1,440 ordered UTC minutes, zero missing minutes, zero duplicates, ZIP CRC PASS, 100% row coverage, and matching source/download SHA-256 `400750770d6e314ac6988dee5e189cfcfb13b46a066f958a78364e9ee4020c24`.
- Updated the smoke-test notebook to exclude the separate COIN-M pilot ZIP from the five-file Spot/USD-M inventory assertion.

### Existing raw archive

The separate branch `research/crypto-data-archive` contains five immutable Binance Vision daily M1 pilot ZIPs, total **329,787 bytes**:
- Spot: 3 ZIPs, 207,106 bytes.
- USD-M: 2 ZIPs, 122,681 bytes.

The manifest is `data/crypto/binance/MANIFEST_2026-12-16.json` and records per-file byte counts and SHA-256 hashes. The COIN-M pilot ZIP is currently in the Deepnote Crypto Backtest Engine QA project, not in that five-file GitHub archive branch.

## Still blocked / not complete

1. **Historical archive:** only the five daily Spot/USD-M pilot ZIPs are in the GitHub archive branch. The full historical archive has not been extracted or independently verified. Do not describe the crypto archive as complete or ready for full historical OOS backtesting.
2. **Kaggle destination:** no private Crypto dataset has been created and no files have been uploaded. The dedicated Kaggle token was previously verified active for owner `kbpl751`, but destination metadata lookup is permission-denied/inconclusive. The live Kaggle MCP tool list does not expose a dataset-creation operation.
3. **Kaggle CLI:** the installation block exists in the Deepnote notebook but has not been executed. Installing it requires explicit user approval.
4. **Bulk historical download:** the previous estimate was approximately 8.21 GB archive data plus working headroom. No bulk download was performed. It requires explicit user approval.
5. **GitHub Actions:** the Crypto workflow failed immediately before any job steps on two attempts; no job logs or step details were available. This is an unresolved CI execution/access issue, not evidence that the Deepnote tests failed. Deepnote regression and smoke tests passed independently.

## Current conclusion

The **backtest engine and pilot data path are smoke-tested**, including the corrected COIN-M parser. The project is **not ready for full historical strategy backtesting** until the historical dataset is acquired, stored in the approved private destination, and independently read back with complete manifests and hashes.

No main-branch merge, raw-data deletion, paid service, or bulk download was performed.

# Crypto storage status — 2026-12-16

## Verified Kaggle Spot pilot

- Dataset: https://www.kaggle.com/datasets/kbpl751/crypto-market-data-archive
- Dataset ID: 14436475
- Owner/slug: kbpl751/crypto-market-data-archive
- Privacy: `isPrivate=true` (confirmed from authenticated metadata read-back)
- License: `CC-BY-NC-SA-4.0`
- Pilot scope: Binance Spot only; 3 daily 1m files; 207,106 source ZIP bytes.
- Remote download completed successfully (Kaggle CLI exit code 0).
- Independent content read-back: all 3 extracted CSV members matched the corresponding local source ZIP members byte-for-byte by SHA-256:
  - BTCUSDT 2024-12-31 — 215,734 bytes — `a213238fa1b0d7b4aab40d165433760aff584fca83df782aadca786fcae8575c`
  - BTCUSDT 2025-01-01 — 222,493 bytes — `c85bf92e1dc232e8bdedb05fd3a111174c73c5acf2094a1a3233c99a061c9d48`
  - ETHUSDT 2025-01-01 — 219,592 bytes — `4cec4210cb8ae4415eb9d95183237ede6116e82f8a3b293b89248eaec8e4bdd0`
- This verifies the remote candle-file contents. It does not claim that the original ZIP container bytes were independently compared after upload.

## Still outstanding

- Two existing USD-M Futures pilot ZIPs are present in the Crypto Deepnote QA project but were not included in this Spot-only Kaggle pilot.
- No complete historical archive has been extracted.
- A dedicated COIN-M validator and inverse-contract P&L primitive are implemented and integrated into the daily extraction route. The separate schema preserves contract/base-asset volumes. Synthetic parser and extraction integration tests pass; no real COIN-M archive has yet been downloaded or validated.
- All five original raw pilot ZIPs are stored on the separate GitHub branch `research/crypto-data-archive` as binary ZIPs (329,787 bytes total); the code branch stores `.zip.b64` transfer bridges. The data branch manifest matches the five validated local byte counts and SHA-256 values.
- The research/backtest engine is an engineering smoke-test baseline only; no profitability or out-of-sample claim is supported.
- The Spot/USD-M engine smoke test passed 6/6 tests. The complete combined regression suite, including COIN-M parser, inverse PnL and mocked extraction integration, passed 28/28 tests.

## Evidence locations

- Deepnote project: `Crypto Market Data Extraction QA`
- Read-back files: `kaggle_remote_readback/`
- Authenticated metadata: `kaggle_remote_readback/metadata/dataset-metadata.json`
- Read-back execution: run `51e41783-fccd-457f-8b6a-3c963c8b6bb3`, block `c49e6abf19e745b082fbb3f356ae2dbc`
- Engine QA project: `Crypto Backtest Engine QA`
- Research branch: `research/crypto-backtest-engine-qa`

No main-branch merge was performed.

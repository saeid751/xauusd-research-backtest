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
- COIN-M parsing and inverse-contract P&L semantics are not implemented/validated.
- The five pilot ZIPs have not yet been confirmed as present in this GitHub branch.
- The research/backtest engine is an engineering smoke-test baseline only; no profitability or out-of-sample claim is supported.
- Deepnote run creation for a new engine smoke test was blocked by the workspace limit of five parallel running projects; no existing project was stopped to avoid disrupting other work.

## Evidence locations

- Deepnote project: `Crypto Market Data Extraction QA`
- Read-back files: `kaggle_remote_readback/`
- Authenticated metadata: `kaggle_remote_readback/metadata/dataset-metadata.json`
- Read-back execution: run `51e41783-fccd-457f-8b6a-3c963c8b6bb3`, block `c49e6abf19e745b082fbb3f356ae2dbc`
- Engine QA project: `Crypto Backtest Engine QA`
- Research branch: `research/crypto-backtest-engine-qa`

No main-branch merge was performed.

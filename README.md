# Crypto raw pilot archive

This branch is a dedicated binary-data snapshot for the Crypto research project.

## Contents
- 5 original Binance Vision daily 1-minute ZIP archives.
- 3 Spot files: BTCUSDT (2024-12-31, 2025-01-01) and ETHUSDT (2025-01-01).
- 2 USD-M Futures files: BTCUSDT and ETHUSDT (2025-01-01).
- Total raw bytes: 329,787.
- Each file is verified against the SHA-256 recorded in `data/crypto/binance/MANIFEST_2026-12-16.json`.

## Scope limit
This is only the five-file engineering pilot. It is not a complete historical archive and is not sufficient for a profitability backtest.

## Related implementation
Parser, QA tests and engine code are stored on branch `research/crypto-backtest-engine-qa`.
No merge to `main` was performed.

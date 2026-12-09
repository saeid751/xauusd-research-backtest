# XAUUSD 2026-05 research session-only dataset QC

**Disposition:** `QC_PASSED` — derived research dataset is eligible; original raw archive remains unchanged.

- Expected tradable M1 minutes: 28,740
- Bid/Ask common timestamps: 28,740 (100% exact alignment)
- Negative in-session spreads: 0
- Published derived archive: [xauusd-research-session-2026-05-v1](https://github.com/saeid751/xauusd-research-backtest/releases/tag/xauusd-research-session-2026-05-v1)
- Published asset: `xauusd-2026-05-session-research.tar.gz`
- Published asset SHA-256 (GitHub Release API): `f6b7e8b7d694944a44ab009e2319ab2d91ee6a541a6ccf879bfbe3bd8bac4a80`

| Side | Raw rows | Excluded outside session | Flat zero-volume excluded | Non-flat/positive-volume exceptions excluded | Research rows |
|---|---:|---:|---:|---:|---:|
| BID | 36,540 | 7,800 | 7,711 | 89 | 28,740 |
| ASK | 36,540 | 7,800 | 7,711 | 89 | 28,740 |

All out-of-session rows are excluded from the derived research files, including non-flat/positive-volume exceptions. No source rows are edited, overwritten, filled, or synthesized.

The original raw Bid/Ask files remain byte-for-byte preserved in the separate monthly raw Release. The derived Release was downloaded in GitHub Actions and independently verified against the exact raw source checksums and session calendar. This QC result certifies only the derived session-only dataset.

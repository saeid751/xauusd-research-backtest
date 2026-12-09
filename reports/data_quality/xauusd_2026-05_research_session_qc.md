# XAUUSD 2026-05 research session-only dataset QC

**Disposition:** `QC_PASSED` — derived research dataset is eligible; original raw archive remains unchanged.

- Expected tradable M1 minutes: 28,740
- Bid/Ask common timestamps: 28,740 (100% exact alignment)
- Negative in-session spreads: 0
- Derived archive SHA-256: `a9bdcca885241e8be378d9cbc8bb8c2d1e5721bd8c859c3afd634f62ce537b14`

| Side | Raw rows | Excluded outside session | Flat zero-volume excluded | Non-flat/positive-volume exceptions excluded | Research rows |
|---|---:|---:|---:|---:|---:|
| BID | 36,540 | 7,800 | 7,711 | 89 | 28,740 |
| ASK | 36,540 | 7,800 | 7,711 | 89 | 28,740 |

All out-of-session rows are excluded from the derived research files, including non-flat/positive-volume exceptions. No source rows are edited, overwritten, filled, or synthesized.

The original raw Bid/Ask files remain byte-for-byte preserved in the separate monthly raw Release. This QC result certifies only the derived session-only dataset.

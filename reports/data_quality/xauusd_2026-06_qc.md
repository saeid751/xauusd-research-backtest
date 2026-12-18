# XAUUSD June 2026 raw archive and QC disposition

**Month:** 2026-06 (UTC: `[2026-06-01, 2026-07-01)`)  
**Source:** Dukascopy XAU/USD M1 Bid and Ask  
**Release:** [xauusd-data-2026-06-2026-06-01-2026-07-01-v1](https://github.com/saeid751/xauusd-research-backtest/releases/tag/xauusd-data-2026-06-2026-06-01-2026-07-01-v1)  
**Disposition:** `QC_PASSED` — raw archive verified and eligible for strategy research, subject to normal downstream validation.

## 1. Session rule and source

The session calendar uses Dukascopy's published XAU/USD hours:
- regular summer daily break: 21:00–22:00 GMT;
- on US national holidays, XAU/USD is not tradable from 17:00–21:00 GMT during summer time.

Official references:
- [Dukascopy Bank — Trading Hours](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/?mob=1)
- [Dukascopy Wiki — Trading Sessions](https://wiki.dukascopy.com/en/manuals/jforex4-desktop/trading-sessions/)

## 2. Source-file integrity

| Field | Bid | Ask |
|---|---:|---:|
| Rows | 36,479 | 36,479 |
| Bytes | 2,073,719 | 2,073,660 |
| First UTC | 2026-06-01 00:00 | 2026-06-01 00:00 |
| Last UTC | 2026-06-30 23:59 | 2026-06-30 23:59 |
| SHA-256 | `4b0221ed79424227e3206e1a3a33470b652dcc2c6db355a8debcdf6db9e856e8` | `0d039c918867519fc461ace3523db717b58b3951d2be0e01264897e741e8f406` |

Structural checks: timestamps ordered; zero duplicates; zero invalid OHLC geometry. Bid/Ask timestamps match exactly (36,479 common; zero side-only timestamps); zero negative close spreads.

Expected open-session M1 slots: 30,120. Missing expected slots: **1**. Session coverage: **99.99668%**. The one missing expected minute is **2026-06-19 16:59Z (12:59 New York)** on both Bid and Ask, immediately before the documented Juneteenth holiday closure begins at 13:00 New York. The longest missing expected-session run is one minute, within the project gate. Four detected gaps were classified as expected closures; zero unexpected gaps over the review threshold.

## 3. Out-of-session rows

Each side contains 6,360 out-of-session rows. All 6,360 are zero-volume flat candles. There are **zero** non-flat or positive-volume out-of-session rows. Therefore no session exception blocks research eligibility.

## 4. Bid/Ask spread observations

Manifest close-spread statistics across all common timestamps:
- minimum: 0.10
- median: 0.67
- mean: 0.91261
- maximum: 5.60
- negative values: 0

These descriptive statistics include out-of-session timestamps and should not be treated as a clean in-session spread estimate.

## 5. Archive verification

The Release asset `xauusd-2026-06.tar.gz`:
- size: 1,011,337 bytes
- SHA-256: `c213e7d2019d18d57beaa0854f74f70a864c58ba2b2cce8e3a4214e8f8e71643`
- manifest status: `QC_PASSED`
- `research_eligible`: `true`

The bundle was verified before publication, published as a GitHub Release, then downloaded again from that Release and verified successfully. The locally downloaded artifact SHA-256 matched the Release asset digest.

## 6. Final disposition

- Raw Bid/Ask source bytes are preserved in the Release.
- Session coverage and all out-of-session controls pass.
- The one-minute missing slot is explicitly recorded; it does not exceed the project's coverage or gap limits.
- June 2026 is eligible for strategy research under the current QC policy.
- No changes were merged into `main`.

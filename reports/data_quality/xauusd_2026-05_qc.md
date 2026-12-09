# XAUUSD May 2026 raw archive and QC disposition

**Month:** 2026-05 (UTC: `[2026-05-01, 2026-06-01)`)  
**Source:** Dukascopy XAU/USD M1 Bid and Ask  
**Release:** [xauusd-data-2026-05-2026-05-01-2026-06-01-v1](https://github.com/saeid751/xauusd-research-backtest/releases/tag/xauusd-data-2026-05-2026-05-01-2026-06-01-v1)  
**Disposition:** `RAW_ARCHIVED_REVIEW_REQUIRED` — preserved, but not certified for strategy research.

## 1. Source and session rule

Dukascopy's published XAU/USD trading-hours page states:
- the normal summer daily break is 21:00–22:00 GMT;
- on US national holidays, XAU/USD is not tradable from 17:00–21:00 GMT during summer time.

Official references:
- [Dukascopy Bank — Trading Hours](https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/?mob=1)
- [Dukascopy Wiki — Trading Sessions](https://wiki.dukascopy.com/en/manuals/jforex4-desktop/trading-sessions/)

Memorial Day, 2026-05-25, occurred during New York daylight time. The documented holiday closure (17:00–21:00 GMT) plus the regular XAU/USD break (21:00–22:00 GMT) corresponds to 13:00–18:00 New York time. The project calendar was not extended to accept the disputed rows.

## 2. Source-file integrity

| Field | Bid | Ask |
|---|---:|---:|
| Rows | 36,540 | 36,540 |
| Bytes | 2,068,697 | 2,068,667 |
| First UTC | 2026-05-01 00:00 | 2026-05-01 00:00 |
| Last UTC | 2026-05-31 23:59 | 2026-05-31 23:59 |
| SHA-256 | `3e99864f7578d25c94ca2b25ea02baf9d1610c135b15e56827a2153434ec492a` | `692a98a00652feaaa1b76114d56b7ab8b411bdca33890f1106465fd10d5a61f2` |

Structural checks: timestamps ordered and unique; zero duplicates; zero invalid OHLC geometry. Bid/Ask timestamps match exactly (36,540 common; zero side-only timestamps); zero negative close spreads.

Expected open-session M1 slots: 28,740. Missing expected slots: 0. Session coverage: 100%. Longest missing expected-session run: 0 minutes. Five detected gaps were all classified as expected closures; zero unexpected gaps.

## 3. Session exceptions

Each side contains 7,800 out-of-session rows:
- 7,711 zero-volume flat candles;
- **89 non-flat and/or positive-volume rows requiring review.**

The 89 disputed rows on each side occur on 2026-05-25 from 17:00Z through 18:28Z (13:00–14:28 New York). The row-level diagnostic confirms positive volume and changing OHLC values. These rows were not deleted, flattened, or reclassified as tradable. Their presence is why the manifest sets `research_eligible=false`.

## 4. Bid/Ask spread observations

Manifest close-spread statistics across all common timestamps:
- minimum: 0.10
- median: 0.67
- mean: 0.98309
- maximum: 12.027
- negative values: 0

The maximum was observed at 2026-05-26 22:11Z (Bid close 4500.758; Ask close 4512.785). This is recorded as a high-spread observation for later review, not silently removed. The manifest statistics include out-of-session timestamps and therefore must not be interpreted as a clean in-session spread estimate.

## 5. Archive verification

The Release asset `xauusd-2026-05.tar.gz`:
- size: 971,026 bytes
- SHA-256: `1d4bad4067eba992b029bca8ecc229ce3ee5d670e5b73d44269253d0d6406fdb`
- manifest status: `RAW_ARCHIVED_REVIEW_REQUIRED`
- `research_eligible`: `false`

The archive was verified before publication, published as a GitHub Release, then downloaded again from that Release and verified successfully. The locally downloaded artifact SHA-256 matched the Release asset digest.

## 6. Final disposition

- Raw Bid/Ask source bytes are preserved in the Release.
- The holiday session calendar and QC thresholds were not weakened.
- May 2026 is archived but remains blocked from strategy research until the 89 session exceptions are resolved with provider evidence.
- The high spread observation is retained for later spread-model review.
- No changes were merged into `main`.

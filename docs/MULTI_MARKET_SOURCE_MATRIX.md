# Multi-market candle-source matrix (reconciled)

Date: 2026-12-15
Branch: `infra/multi-market-cloud-runner-2026-12-15`

This reconciles the source matrix that exists on GitHub branch `fix/crypto-kline-validation-2026-12-15` and adds Nasdaq. It records source choices and limits. It is not authorization to download.

## Instrument and source record

| Market | Preferred source / instrument | Published coverage evidence | Key limitation | Status |
|---|---|---|---|---|
| XAUUSD | Dukascopy `xauusd`, Bid + Ask | Existing canonical archive 2003-05..2026-11 (283 complete months, 47 private Kaggle parts) | OTC broker feed; NEEDS_REVIEW / gaps remain | Preserve; do not re-extract |
| Crypto Spot (12 core) | Binance Vision Spot archive | Nov 2026 verified in `crypto/` (108 parquet, 108/108 QC PASS); earliest month probed 2017-09..2026-10 | CC BY-NC-SA 4.0 non-commercial; raw stays private; Spot/UM/CM are separate | Nov 2026 verified; full history blocked by disk |
| Crypto USD-M / COIN-M | Binance Vision futures archives | USD-M daily M1 pilot PASS (2025-01-01, ms); COIN-M schema not implemented | Separate parser/schema per market | Not extracted |
| EURUSD | Dukascopy `eurusd`, Bid + Ask | M1 from 2003-05-04 (provider page) | OTC prices, provider tick-volume semantics, provider terms restrict redistribution | Source identified; no extraction |
| Dow Jones | Dukascopy `usa30idxusd` CFD proxy (2013-09-30 M1, unverified) OR licensed official / paid futures (FirstRate YM from 2008, CME DataMine, S&P DJI) | Official DJIA M1 is licensed, not free | CFD is not DJIA cash index or YM futures | User decision required |
| Nasdaq | Dukascopy `usatechidxusd` CFD proxy (third-party M1 from 2011, unverified) OR FirstRate NQ (paid, M1 from 2008) / CME DataMine / Nasdaq official (paid) | Official NDX/IXIC M1 is licensed/paid | Distinguish NDX vs IXIC vs NQ futures vs CFD | User decision required |

## Crypto specifics (verified facts)

- Spot archive schema: headerless, 12 positional columns.
- Spot timestamp unit: milliseconds before 2025-01-01; microseconds from 2025-01-01.
- USD-M Futures sample: header row with aliases `quote_volume`, `count`, `taker_buy_volume`, `taker_buy_quote_volume`; milliseconds on 2025-01-01.
- COIN-M: path `data/futures/cm/`, distinct schema — parser blocked until implemented.
- License: Binance Vision Terms v1.0 (2026-08-26), CC BY-NC-SA 4.0, non-commercial; commercial use needs a separate written license. Keep raw private. See https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md
- Timestamp unit is detected from data in `scripts/multi_market_infra.py`; the previous `unit="us"` assumption in `crypto/scripts/extract_core_month.py` was fixed.

## EURUSD / index licensing notes

- Dukascopy: free download; website terms restrict ordinary use to personal, non-commercial; redistribution/database construction needs permission.
- HistData: free M1, bid-only, EST year-round (not UTC); redistribution license not verified.
- FirstRate Data: paid; YM/NQ M1 from 2008; commercial use allowed for derived outputs but raw redistribution not allowed.
- CME DataMine: paid/entitlement; exact M1 product must be confirmed in the catalogue.
- Nasdaq official index data: premium/paid; redistributable only under license.
- S&P Dow Jones Indices: DJIA licensed; free full-history M1 not established.
- Stooq: 5-minute maximum, not M1; personal use only.

## Provider implementation rules

- Dukascopy: pin `dukascopy-node@1.52.0`; month `[from,to)` windows; UTC; M1; volumes enabled; flat candles retained; Bid/Ask separate; record `instrument_type=CFD` and `proxy_for=DJIA` for `usa30idxusd` and `proxy_for=NDX` for `usatechidxusd`.
- Binance: prefer archive + sidecar checksum files; preserve base volume, quote volume, trade count and taker-buy fields separately; never collapse them; do not parse Spot header conventions for Futures.
- Every manifest row must record: market, provider, provider_instrument_id, display_symbol, venue_or_contract, timeframe, bar_open_utc, price_side_or_basis, quote_currency, volume_type, session_calendar_id, timezone, adjustment_mode, source_file, source_sha256, row count, UTC bounds, duplicates, gaps, OHLC checks, software versions.

## Decisions still needed from the user

1. Dow Jones: accept CFD proxy (`USA30.IDX/USD`, 2013-09-30) or require official DJIA / paid futures.
2. Nasdaq: accept CFD proxy (`USATECH.IDX/USD`, 2011 per third-party) or require official / paid futures (NQ).
3. EURUSD: accept Dukascopy personal non-commercial terms for local research.
4. Crypto: confirm Spot-only or Spot + USD-M + COIN-M, and whether a larger persistent archive destination is approved.
5. Storage: approve free destination strategy (GitHub Releases / Kaggle private) or a paid persistent volume upgrade.

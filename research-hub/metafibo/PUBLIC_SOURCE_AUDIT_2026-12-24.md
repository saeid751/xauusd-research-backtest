# MetaFibo public-source audit — 2026-12-24

## Scope and reproducibility

Inspected the public app page and its publicly served JavaScript on 2026-12-24:
- https://metafibo.com/app/
- https://metafibo.com/app/ma-squeeze.js
- https://metafibo.com/app/engulf.js
- https://metafibo.com/app/mf-hub.js

The page is an app shell. Its public text currently labels XAUUSD as **coming soon**. The app shell visibly lists analysis/style families including ICT, Smart Money, RTM, Volume Profile, Auction Market, Wyckoff, Al Brooks, Order Flow, Quantitative Analysis and Elliott. The public source inspection does not establish that every named style is fully exposed or usable for XAUUSD.

## Exact public indicator logic found

### MF Squeeze — source: ma-squeeze.js

- EMA periods: 5, 9, 13, 21, 34.
- EMA seed: first close; recursive EMA alpha = 2/(period+1).
- ATR: simple mean of the last 14 true ranges.
- Compression: max(EMA set) - min(EMA set) <= 0.6 × ATR(14).
- Bull trigger: close > max(EMA set) + 0.5 × ATR and EMA5 > EMA9.
- Bear trigger: close < min(EMA set) - 0.5 × ATR and EMA5 < EMA9.
- Trigger is accepted if a compression state occurred in the current/previous six bars and the same directional trigger was not already true on the previous bar.
- A separate squeeze alert is emitted when compression becomes true after being false.
- The alert scanner requests 1h, 4h and 1d candles, uses Binance spot BASEUSDT endpoints and filters to closed candles. This is not a native XAUUSD feed.

### MF Engulfing — source: engulf.js

- Alert timeframes: 1h, 4h, 1d.
- Previous and current candles must have opposite body directions.
- Current high/low must engulf the previous high/low.
- Previous body must exceed 15% of previous candle range.
- Current body must exceed 1.1 × previous body.
- Bullish: previous candle down, current up, current open <= previous close + 0.02% of previous close, and current close >= previous open.
- Bearish: inverse inequalities, with the same 0.02% tolerance.
- This is a pattern detector/alert, not a complete trade specification: the public code does not define a universal executable entry, stop, target, expiry, or portfolio rule for this pattern.
- Alert scanning uses Binance spot BASEUSDT, not XAUUSD.

### MetaFibo indicator hub

The public mf-hub.js exposes only two MetaFibo-specific indicator entries: MF Engulfing and MF Squeeze. It does not expose a public list of additional proprietary indicator formulas through this hub file.

## Public inline analysis logic observed

The app's public inline JavaScript contains named routines for:
- ICT (ictAnalyze / runICT): swing/BOS/CHoCH logic with delayed pivot confirmation, premium/discount and OTE levels, FVG, order block, liquidity pools/equal highs-lows, recent sweep, and confluence-based scenario construction.
- SMC (smcAnalyze): similar structure/zone/liquidity analysis with a different swing strength and POI selection.
- RTM (rtmAnalyze / runRTM): Quasimodo (QM), QML/FTR zones, base formations (RBR/DBR/RBD/DBD), and scenario construction.
- Quantitative analysis (quantRun): rolling z-score, linear regression, R/S Hurst estimate, lag-1 autocorrelation, rolling volatility percentile, and retrospective ten-bar conditional returns.

These are chart-analysis/scenario routines. They are not, by themselves, an independently validated backtest engine. To test them historically, each routine must be evaluated on a growing prefix only, and all event/zone/feature states must be reconstructed using information available at each timestamp. Their visual/scenario entry, stop and target levels must be frozen as rules before performance evaluation.

## Named styles without a verified complete public executable rule

The app shell exposes or mentions Volume Profile, Auction Market, Wyckoff, Al Brooks, Order Flow, Elliott and MetaFibo analysis. The source also contains user-facing warnings that Volume Profile, Auction Market, Wyckoff and Order Flow require volume; Auction Market requests at least two days or two candle blocks. In the inspected public assets, a complete deterministic and executable rule contract for each of these named styles was not established. They remain UNSPECIFIED / NEEDS RULE EXTRACTION, not failed or profitable strategies.

## XAUUSD data compatibility

- The app currently marks XAUUSD as coming soon. The inspected indicator alert scripts use Binance crypto spot symbols suffixed with USDT.
- Project XAUUSD M1 Bid/Ask is suitable for price-path and executable quote testing, subject to the project's data QA gates.
- Dukascopy OTC quote-volume/tick activity is not consolidated traded volume, aggressor-side volume, DOM or footprint. Therefore true Order Flow delta/CVD/absorption cannot be reconstructed from the current quote data.
- Volume Profile/Auction Market/Wyckoff can only be evaluated as explicitly labeled quote-activity proxies unless a suitable volume source is supplied and validated.

## Research decision

1. Reproduce the two public MF indicator formulas as source-faithful signal detectors.
2. Keep public ICT/SMC/RTM/Quant source routines as separate candidate families; independently audit causality and convert each into a frozen event/entry/exit contract before testing.
3. Do not attribute proxy logic to MetaFibo where the proprietary rule is not public.
4. Do not use any current chart/scenario output as a profitability result.
5. No XAUUSD historical backtest was run in this audit.

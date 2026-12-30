# M09 — Bob Volman Micro Price Action Contract v0.2

Status: M1 PROXY INCLUDED in the next 19-family batch; full tick-chart method remains unreplicated.

## Source and fidelity boundary
Bob Volman's Forex Price Action Scalping is built around short-term microstructure and 70-tick chart examples, with named setups including First Break, Second Break, False Break and Tipping Point. The available XAUUSD source is M1 OHLC, not tick-by-tick data. It cannot reconstruct the original 70-tick bars or their sequencing. Therefore the tests below are explicitly M1 proxies, not a reproduction or performance claim for Volman's full method.

Concept references:
- https://raw.githubusercontent.com/criticalinsight/moecapital.com/master/fx/%5BBob_Volman%5D_Forex_Price_Action_Scalping%28rasabourse.com%29.pdf
- https://itsca-brokers.net/wp-content/uploads/2022/02/Bob-Volman-itsca-brokers-Forex-Price-Action-Scalping-an-in-depth-look-into-the-field-of-professional-scalping-2011.pdf

## Frozen M1 proxy families

### 1. First Break after impulse and pullback
- Trend context: EMA20 above EMA50 for long; inverse for short.
- Impulse: close displacement across the earlier three-bar leg at least 1.2 times ATR known before that leg.
- Pullback: two consecutive countertrend closes.
- Trigger: current close breaks the immediately prior bar high/low in trend direction and closes in that direction.
- Family ID: volman_first_break_m1_proxy.

### 2. Tipping Point compression
- Use the prior six bars only.
- Long: prior six-bar high cluster width <=0.25 ATR, floor rising, then current close breaks prior 20-bar high with bullish candle.
- Short: prior six-bar low cluster width <=0.25 ATR, ceiling falling, then current close breaks prior 20-bar low with bearish candle.
- Family ID: volman_tipping_point_m1_proxy.

## Causality and execution
Signals are known at current M1/M5 bar close in the screen; portfolio execution uses M5 signals and next-observed M1 entry. Confirmed M5 swing stop, 0.5–2.0 ATR eligibility, 1R/2R/3R targets and common Plan A daily/session controls apply.

## Limitations
These are intentionally simplified OHLC proxies. The original tick-chart setup, microstructure, discretionary pattern selection and management are not reproduced. Results must remain under M09 proxy labels and must not be described as Volman strategy performance.


## Timeframe precision for batch execution
The archive is M1 OHLC, but the common portfolio runner aggregates it into complete M5 bars before calling the signal builder. Therefore the M09 portfolio metrics in PA-PA-BATCH-EXP0003 refer to M5-bar implementations derived from the M1 source, with next-observed M1 execution; they are not native M1 signal results and are not 70-tick results. The multi-timeframe event screen separately evaluates the same OHLC proxies on its declared M1/M5/M15/H1 series. Keep these distinctions explicit in every result report.

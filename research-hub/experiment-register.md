# Strategy and Experiment Register

## Purpose

Record every strategy hypothesis and experiment so results can be reproduced and failed variants are not unknowingly repeated.

## Required experiment record

Each experiment must have:
- experiment ID and date;
- market/instrument/feed and dataset version;
- strategy family and exact rules;
- timeframe(s), session and market-regime filters;
- entry, stop, exit, expiry, position sizing;
- spread, commission, slippage, funding/swap and contract assumptions;
- parameters and search range;
- development/validation/test date ranges;
- number of trades and exclusions;
- win rate, expectancy (R), profit factor, maximum drawdown, return distribution, exposure and duration;
- benchmark comparison;
- walk-forward and out-of-sample results;
- robustness and sensitivity tests;
- code commit, run ID, report path, reviewer and status.

## Strategy families to catalogue

1. ICT / liquidity / market structure: BOS, CHoCH, MSS, displacement, FVG/iFVG, order/breaker/mitigation/rejection blocks, equal highs/lows, BSL/SSL, internal/external liquidity, sweep/stop hunt, Turtle Soup, Judas Swing, AMD/Power of Three, OTE, premium/discount, equilibrium, SMT divergence, Unicorn, liquidity void.
2. Sessions and time: Asian/London/New York highs and lows, kill zones, opens, London breakout/fakeout, New York reversal, Silver Bullet, midnight open, PDH/PDL, PWH/PWL, PMH/PML, day-of-week and news windows.
3. Price action: pin bar, engulfing, inside/outside bar, doji, stars, hammer/shooting star, tweezer, fakey, support/resistance, trendline/channel, break/retest, false breakout, ranges, head-and-shoulders, double top/bottom, triangles, flags, pennants, wedges, cup-and-handle.
4. Indicators: EMA/SMA, RSI/divergence, MACD, Bollinger, ATR, Stochastic, ADX/DMI, CCI, Williams %R, VWAP/anchored VWAP, Parabolic SAR, Ichimoku, Fibonacci, pivots, Donchian, Keltner.
5. Volume/order flow: tick volume, volume profile, fixed/session profile, POC, value area, delta/CVD, footprint, absorption, climax, divergence. Only use when source semantics and reliability are documented; OTC spot volume is not centralized global volume.
6. Macro/fundamental: DXY, Treasury yields, Fed rates/speeches, CPI/PCE, NFP/employment, geopolitical events, central-bank gold purchases, ETF flows, physical demand. Every feature must use point-in-time publication/availability timestamps.
7. Quantitative/systematic: trend following, momentum, mean reversion, breakout, volatility expansion/contraction, regime detection, statistical models, clustering and carefully controlled optimization.

## Combination research

Test simple components first, then pre-specified combinations. Examples:
- sweep + MSS + FVG;
- HTF bias + LTF entry;
- PDH/PDL + Turtle Soup;
- Asian range + London sweep;
- OB + BOS + retest;
- trend filter + pullback + candle confirmation;
- VWAP + volume confirmation + breakout.

Do not brute-force every possible combination. Pre-register hypotheses and limit parameter searches to reduce selection bias.

## Acceptance gates

A strategy is not `VALIDATED` merely because its in-sample net profit is positive. Require:
- audited data and reproducible execution;
- adequate trade count and confidence intervals;
- positive expectancy after realistic costs;
- drawdown and risk within predeclared limits;
- out-of-sample performance;
- walk-forward stability;
- robustness to reasonable parameter changes;
- performance across different market regimes;
- multiple-testing / selection-bias assessment;
- paper-trading or forward validation before any live deployment.

## Initial status

No strategy is currently marked `VALIDATED`. XAUUSD data completion and audit remain the gate for profitability backtests.

## 2027-01-01 — XAUUSD CHoCH + OTE + H1/H4 support-resistance

- **Experiment ID:** XAUUSD-CHOCH-OTE-H1-H4-20270101
- **Status:** EXPLORATORY / NOT VALIDATED. Do not promote to live trading or EA.
- **Research branch:** `research/choch-ote-h1-h4-20270101` (no merge to main).
- **Source:** LiteFinance MT5 `XAUUSD_l`, M1 BID OHLC + spread points; 108 months, 2016-01 through 2024-12; 3,211,071 source rows. Source artifact run `52969719728`, artifact `18331657444`; CSV SHA-256 `734626eb454dda71fe18263730142dc95fbddff8fc40e8fe655e0302a2547e59`. The 142-month BID/ASK archive is Dukascopy and was not mixed into this experiment. 2025+ excluded.
- **Pre-registered logic:** causal 3-left/3-right pivots for H1/H4 S/R; H1 lookback 45 days, H4 180 days, maximum 0.65 ATR distance; H1, H4, H1+H4 and no-S/R control. Both directions: HH/HL then break of last confirmed swing low for SELL; LH/LL then break of last confirmed swing high for BUY. M5/M15/M30 execution; OTE 0.618–0.786; FVG-only, OB-only, overlap and either; M1 rejection close then next M1 open; structural stop behind rejection extreme; TP 1R/2R/3R.
- **Coverage:** 18,868 CHoCH events; 23,668 unique entry instances; 71,004 trade rows across three targets; 774 summary combinations. DEV=2016–2022, VAL=2023–2024.
- **Validation:** best VAL row with n≥30 was M5 SELL / H1 / FVG-OB overlap / 3R: n=35, +0.513R, PF=1.85, CI95=[−0.059,+1.171]. Best VAL row with n≥100 was M5 SELL / H1+H4 / EITHER-OB / 3R: n=111, +0.172R, PF=1.25, CI95=[−0.144,+0.545]. No VAL group had a cluster-robust 95% CI lower bound above zero.
- **Multiple testing:** one-sided cluster-robust test by CHoCH event, followed by Holm correction. Zero rejections: DEV 0/291 eligible groups (minimum adjusted p=0.1465); VAL 0/216 (minimum adjusted p=1.00).
- **Costs and constraints:** actual spread conversion/Ask path unavailable. Fixed cost sensitivity is only a proxy: the n=111 VAL candidate falls from +0.172R gross to −0.028R at 0.20R assumed cost (PF=0.966). No portfolio overlap, risk sizing, daily cap, session or news filter in this version. It is not net-profit evidence.
- **Artifacts:** report `reports/choch_ote_h1_h4/20270101/README_FA.md`; source/audit/holm/cost files in the same folder; engine `scripts/backtest_choch_ote_sr.py`; final compressed script `scripts/backtest_choch_ote_sr_final.py.xz`; tests `tests/test_choch_ote_sr.py`.
- **Execution record:** `reports/choch_ote_h1_h4/20270101/code_and_execution_manifest.json` records local execution and passing unit tests; local result bundle SHA-256 `6dc1e73dda17f607978a2f7436fbb78dafc6b1627651831fbe4d31b18265d975` (2,782,754 bytes). The full bundle was not found among retained GitHub Actions artifacts. Historical Actions attempts for the removed `choch-ote-h1-h4.yml` workflow failed with zero jobs; do not describe them as a successful CI run.
- **Decision:** retain as a documented research lead only. No strategy passes validation gates; no EA/live deployment. Next work requires two-sided execution data, verified point size and costs, portfolio/session/risk controls, then a fresh pre-registered validation.

- **CI verification follow-up (2027-01-01):** isolated workflow `.github/workflows/choch-ote-h1-h4-tests.yml` completed successfully in run `53082599895`. It restored the compressed final script, verified the recorded SHA-256 values for the restored script/compressed source/tests, compiled the script, and passed all 7 CHoCH unit tests. The earlier failures belong to the removed `choch-ote-h1-h4.yml` workflow and are superseded for code/test verification by this successful run; they did not execute the backtest.

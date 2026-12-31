# Iran Equities Research Methodology (User Proposal)

**Date:** 2026-12-31
**Source:** User research notes (saved verbatim).

## Core idea

In Iran's stock market (TSE/Farabourse) we are not only timing entry/exit of one asset (like gold); we can also pick the right stock among hundreds and the right industry among dozens. This gives more research opportunities.

Proposed combined setup:

> Favorable overall market conditions + leading industry + stock relative strength + fundamental earnings growth + increasing real demand + low-risk entry point.

Not just real money inflow, not just suspicious volume, not just technical analysis, not just low P/E.

## 1. Are there profitable setups in Iran's market?

Scientific evidence does not confirm a definitive "no". Studies on TSE momentum (2008), momentum+volume (2008-2012), momentum+fundamentals (2023), 52-week high (2000-2012), Carhart 4-factor (2015-2024), liquidity/costs (2009-2017) show mid-term momentum evidence. A 52-week high momentum study (Mar 2000-Mar 2012) reported positive statistically significant returns at 3/6/9/12 month horizons (7.39%, 9.95%, 13.24%, 14.12%) but not at 1-2 months.

Hypothesis to test first: stocks near their annual/historical high may have more continuation potential than stocks stuck at lows.

## 2. Public data observations

Cheshm Bourse top-return table (5 Dey 1405): 725 symbols with 3-month return, 720 positive. Top movers: Fazar, Pakerman, Niroo, Frood, etc. ~99.3% positive in that window. In a market where almost everything rises, profitability alone does not prove a setup's edge; must compare to random buying, equal-weight index, fixed-income, USD, gold, inflation.

## 3. Screening sites

Cheshm Bourse (free combined screener), Vitamin Bourse (tape reading), Asan Bourse (filter design + historical filter output). Use these as hypothesis banks, not proof of profitability.

## 4. Ten stock-selection families

Momentum, fundamental growth, sector rotation, tape reading, price action, valuation, earnings quality, macro, mean reversion, machine learning.

## 5. Global methods to localize

CAN SLIM, Minervini SEPA, VCP, Weinstein, Darvas, Wyckoff, Livermore, Turtle, Graham, Buffett, Lynch, Greenblatt, Piotroski F-Score, O'Shaughnessy, Fama-French, momentum, sector rotation, PEAD, stat arb. Start with CAN SLIM + momentum + relative strength + VCP + earnings quality.

## 6. Three independent engines

1. Overall market condition engine
2. Leading industry engine
3. Best stock selection engine
Then entry point, then portfolio/exit management.

## 7. Growth event discovery (G01-G12)

Extract all 20/30/50/100/200/300% growth events with max days 5/10/15/20/30/40/60/120/180/240. Record MFE, MAE, time to target, drawdown, market/industry adjusted return, realizability. Include non-growing control stocks to compute Lift.

## 8. 100+ features in 6 groups

Price/momentum, tape reading/money flow, volume/liquidity, fundamentals/CODAL, market condition, Iran macro (FX, rates, inflation, commodities, energy, regulations).

## 9. Fifteen setups S01-S15 (see iran-equities-setups.md)

## 10. Smart Money Research Model

7 factors: money flow intensity, flow vs float, abnormal buyer power, RVOL, price reaction to money, persistence of inflow, price position. States: high money+low rise (accumulation?), high money+high rise (momentum/excitement), etc. Do not accept interpretations without data.

## 11. Iranian Market Regime Index (0-100)

11 components (equal-weight index position, breadth, money flow, new highs, etc.) -> 5 regimes: strong bear/bear/sideways/bull/strong bull. Test each setup in each regime separately. Report excess returns.

## 12. Filter statistical edge

P(Growth|Signal), Lift vs matched control (same date/industry/market cap/liquidity), IC, Rank IC. Lift alone insufficient; consider losses, costs, executability.

## 13. Multi-factor ranking model (0-100)

8 factors with weights: RS 20, sector 15, growth 15, quality 10, value 10, flow 10, liquidity 10, technical 10. Percentile ranks. Form quintile portfolios (Q1-Q5) and top-5/10/15/20/30 portfolios. Rebalance weekly/biweekly/monthly/quarterly.

## 14. Common backtest errors to avoid

Survivorship bias, future fundamental data, wrong price adjustment, assuming buy in buy queue, assuming sell at stop loss, ignoring historical rule changes (price limits, commission, tax, hours, halts), fixed monetary thresholds, reporting nominal returns without economic comparison (TEDPIX, equal-weight, industry, random, fixed-income, USD, gold, inflation).

## 15. ML

Three models: probability of growth, probability of risk, relative return ranking. Algorithms: logistic regression, RF, XGBoost, LightGBM, CatBoost, learning-to-rank, HMM for regime. Walk-forward OOS.

## 16. Acceptance gates

10-15 years data, >1000 signals, enough independent dates across regimes, positive net return, positive excess vs market/industry, PF>1.3, annual Sharpe>1, Sortino>1.5, max DD within limits, 1.5x and 2x cost stress positive, OOS mandatory, random-entry test mandatory, parameter sensitivity, real executability, record failures. Account for correlated signals (200 simultaneous signals may share one market factor).

## 17. Time splits

2011-2017 discovery, 2018-2020 validation, 2021-2023 OOS, 2024-2025 final, 2026 (to 10 Dey 1405) if untouched. If all seen, use walk-forward + forward test.

## 18. Data requirements

See iran-equities-data-requirements.md (raw/adjusted prices, first/last trade, close, high/low, volume, value, count, real buy/sell volumes and counts, institutional, market cap, free float, price limits, queue status, order book, trades, minute data, halts, indices, CODAL monthly/financials with publication dates, capital changes, dividends).

## 19. Ready-to-use instructions for dev team

Phases 1-11: data audit, growth event discovery, feature engineering, filter research, market regime, setup implementation, realistic execution, portfolio ranking, benchmarks, validation, ML. Final outputs: data quality report, growth event DB, feature importance, filter performance, regime heatmap, setup performance, portfolio backtest, daily ranking, OOS report, forward test dashboard. Report negative results without manipulation.

## 20. Software architecture

TSETMC/CODAL/Macro -> Historical DB -> validation -> feature engineering -> (technical, fundamental, money flow) -> market regime engine -> sector ranking -> stock ranking -> statistical edge engine -> portfolio backtest -> risk/execution -> daily dashboard.

## 21. Priority if resources limited

Test 7 hypotheses first: (1) near annual high vs near annual low future returns, (2) leading stocks in leading industries, (3) persistent money inflow without price rise, (4) volume/narrowing contraction before breakout, (5) earnings growth before price, (6) buyer power/volume after controlling for market, (7) avoiding buys in bear market improves all systems.

Resource split: market regime 20%, RS/momentum 20%, fundamentals 20%, sector rotation 15%, money flow 10%, price action 10%, ML 5%.

## 22. Questions for the data team

Data start year, real buy/sell data, queue/order history, CODAL + publication dates, storage (SQL/CSV/Parquet), language, number of filters tested, whether "unprofitable" means nominal loss or underperformance vs index/fixed-income.

## Final conclusion

First project: build a database of all 20/30/50/100/200% growth events and compare pre-growth conditions with similar non-growing stocks. Then answer: how many days before growth did volume change, when did money enter, was buyer power really higher, was stock at low or near annual high, did industry grow first, did CODAL improve, did volatility/volume contract, was buying actually executable, did same features appear in losers?

Best initial hypothesis: 3-6 month relative strength + near annual high + leading industry + real earnings growth + low-volume pullback + renewed demand in favorable market. Until backtested on full history with costs, queues, and OOS, treat as promising hypothesis, not proven strategy.
"
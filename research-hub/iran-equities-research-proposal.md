# Iran Equities Research Proposal

**Date:** 2026-12-31  
**Author:** User (research team lead)  
**Status:** PLANNED — awaiting historical data  
**Market:** Tehran Stock Exchange (TSE) and Farabourse (Iran OTC)  
**Priority:** After XAUUSD reference implementation

---

## Summary

Iranian equities offer a different research path than gold (XAUUSD). In gold we mainly seek the right entry/exit timing for one asset. In Iran equities we can also choose the right stock from hundreds of companies and the right industry from dozens of industries. This creates more research opportunities.

The user reviewed scientific literature on Tehran Stock Exchange, some stock screening systems, tape-reading filters, and publicly accessible market data.

## Initial Research Findings

If the user were responsible for managing the algorithmic research team, the first choice for research in Iran equities would be this combination:

> **Favorable market conditions + leading industry + relative strength of stock + fundamental earnings growth + real demand increase + low-risk entry point**

Not just real money inflow, not just suspicious volume, not just technical analysis, and not just low P/E.

The user is not yet connected to the historical database and has not run an independent backtest on the full history of Iran equities. Therefore, the document separates published research results, public data observations, and the user's own hypotheses for backtesting.

---

## 1. Is There Really No Profitable Setup in Iran Equities?

Existing scientific evidence does not confirm such a definitive conclusion.

### Research on Iran Equities

| Research Topic | Period | Result |
|---|---|---|
| Momentum and reversal strategy in Tehran Stock Exchange | Published 2008 | Stronger evidence for mid-term momentum than short-term prediction |
| Momentum and trading volume | 2008-2012 | Continued better performance of winning stocks in many periods |
| Momentum and fundamental factors | Published 2023 | Effect of fundamental information on return difference between winner and loser portfolios |
| Proximity to 52-week high | 2000-2012 | Positive and significant abnormal returns in some mid-term horizons |
| Carhart four-factor model | 2015-2024 | Complementary role of momentum, dependent on portfolio composition and market conditions |
| Liquidity risk and transaction costs | 2009-2017 | Significant importance of liquidity and transaction costs in Iran equities |

### A Very Interesting Research for This Project

In an article titled "52-Week High Momentum Strategy: Evidence from Iranian Stock Markets", researchers examined Iran equities data from March 2000 to March 2012.

They studied stocks that had grown in the past six months and were near their 52-week price high, using a momentum strategy.

Reported results:

| Holding Period | Reported Strategy Period Return | Statistical Significance |
|---|---:|---|
| 1 month | -0.13% | No |
| 2 months | 1.75% | No |
| 3 months | 7.39% | Yes |
| 6 months | 9.95% | Yes |
| 9 months | 13.24% | Yes |
| 12 months | 14.12% | Yes |

These numbers relate to the portfolio structure and calculation method of that article, not guaranteed net profit of a simple buy portfolio in current Iran market conditions. The study is old and its sample has limitations in company selection.

### Important Note

Many traders look for stocks that have fallen 60-70% from their high, thinking they must be cheap. But one serious hypothesis for research is:

**A stock near its historical or annual high may have more potential for continued growth than a stock that has been at a price floor for a long time.**

The user will definitely prioritize testing this hypothesis first.

---

## 2. Review of Real Public Data from Iran Equities

In public screening data from Cheshm Bourse (Eye of Stock Exchange), in a version of the return table related to 5 Dey 1405 (December 26, 2026), 725 symbols had reviewable three-month returns, of which 720 had positive returns.

Some high-return stocks visible in that table:

| Symbol | 3-Month Return | 1-Month Return | 30-Day Avg Daily Trading Value |
|---|---:|---:|---:|
| Fazar | 279.82% | 48.49% | 71.2 billion Toman |
| Pakerman | 236.69% | 58.71% | 112 billion Toman |
| Niroo | 226.05% | 69.48% | 4.8 billion Toman |
| Forood | 222.88% | 59.13% | 22.1 billion Toman |
| Ghazanjan | 215.43% | 59.98% | 32.8 billion Toman |
| Sherngi | 213% | 56.83% | 4.3 billion Toman |
| Teknar | 205.75% | 67.90% | 4.1 billion Toman |
| Safar | 200.27% | 68.19% | 7.8 billion Toman |
| Shesakht | 200.24% | 20.67% | 9.8 billion Toman |
| Tajalli | 195.29% | 57.64% | 64.3 billion Toman |

These numbers are extracted from the adjusted return table and have not been independently matched with raw trading data. This table is not a stock recommendation for purchase.

### What Do We Learn from This Data?

Three important research points:

1. In this specific period, about 99.3% of sample symbols had positive three-month returns.
2. Among high-return stocks, both heavily traded companies and companies with lower trading values are observed.
3. Market growth in this period was not limited to one industry.

In public data related to 9 Dey 1405 (December 30, 2026), 237 symbols were in buy queue and 287 had real money inflow.

These observations alone do not prove what signal existed before the growth, because stocks were observed after growth. But they show an important point:

**In a market where almost all stocks grow, profitability of a setup alone is not a sign of intelligence. It must be determined whether it performed better than random stock selection, equal-weight index, and other investment options.**

A system might return 50% profit, but the market grew 80% in the same period. Such a system was not successful in stock selection.

---

## 3. Review of Iran Stock Screening Sites and Filters

Not all systems and their internal features are accessible without registration or subscription. Therefore, it cannot be claimed that all filters of all Iranian sites have been tested. But the main accessible sources have been reviewed and categorized.

### Systems Suitable for Research

| Site | Main Use | Access Status |
|---|---|---|
| TSETMC | Trading data and market watch | Direct access not established in this review |
| CODAL | Financial statements and company activity reports | Direct access not established in this review |
| Cheshm Bourse | Combined screening, tape reading, technical | Free screener confirmed |
| Vitamin Bourse | Tape reading, ready filters, market watch | Free and subscription |
| Asan Bourse | Filter design and historical review | Free features available per system description |
| Rahavard 365 | Chart and market information review | Free access details not confirmed |
| BourseView | Company information and analysis | Free access details not confirmed |
| Sahamyab | Market information and trader views | Free registration; full screening not confirmed |

### First Choice for Free Initial Screening: Cheshm Bourse

This system allows combining trading, technical, return, and volatility filters without writing code.

Filters include: real money inflow, heavy real money inflow, smart money inflow, suspicious volume, real buyer power, heavy institutional buying, near 60-day low, near 52-week high, highest 3-month return, most correction from high, RSI below 30, MACD cross, Ichimoku cross, Bollinger bands, strong ADX trend, candlestick patterns, suspicious volume and smart money inflow, buyer power and suspicious volume.

Note: According to the system's own description, fundamental data such as EPS and P/E are not yet covered in its screener.

### Second Choice: Vitamin Bourse

Suitable for extracting tape-reading ideas: per-capita buy/sell, buyer power, major shareholder behavior, suspicious volume, money flow, real/historical behavior review, ready filter combinations, industry group status review. This system has free and subscription parts.

### Third Choice: Asan Bourse

Research advantage: ability to design filters and view historical filter output, per system's published description. Current status of all free features could not be independently confirmed.

### Opinion on All Screening Sites

Use these sites as banks of hypotheses and trading ideas, not as proof of profitability. If you have a historical database of Iran equities, it is better to build a custom screener that, in addition to introducing stocks, also calculates historical success probability of each filter, excess return, risk, and execution feasibility.

---

## 4. Ten Main Families of Stock Selection Methods

| Family | Methods to Review | Research Priority |
|---|---|---|
| Momentum | Relative strength, 3 and 6 month growth, annual high | Very high |
| Fundamental growth | Sales growth, profit, profit margin | Very high |
| Industry rotation | Leading industry and group liquidity inflow | Very high |
| Tape reading | Buyer power, volume, money flow | Very high |
| Price behavior | Resistance breakout, pullback, consolidation | Very high |
| Valuation | P/E, P/S, P/B, replacement value | High |
| Earnings quality | Cash flow, return on capital, debt | High |
| Macro economy | Currency, interest rate, inflation, commodities | High |
| Mean reversion | Sharp decline, oversold, failed breakout | Medium |
| Machine learning | Ranking and relative return prediction | After initial statistical research |

This table is the user's suggested research priority, not a proven profitability ranking.

---

## 5. Global Stock Selection Schools to Localize for Iran Equities

| Method | Basis of Stock Selection |
|---|---|
| CAN SLIM | Earnings growth, sales growth, relative strength, market status |
| Mark Minervini SEPA | Uptrend, relative strength, volatility contraction |
| VCP | Gradual decrease in volatility and volume before breakout |
| Stan Weinstein | Accumulation, growth, distribution, decline phases |
| Darvas Box | Price range breakout |
| Wyckoff | Accumulation and distribution |
| Jesse Livermore | Leading stocks and key point breakout |
| Nicolas Darvas | Selecting powerful stocks and following trend |
| Turtle Trading | Periodic high breakout |
| Benjamin Graham | Buying below intrinsic value |
| Warren Buffett | Business quality and economic value |
| Peter Lynch | Growth at reasonable price |
| Joel Greenblatt | Return on capital and cheapness |
| Piotroski F-Score | Financial condition quality |
| O'Shaughnessy | Multi-factor stock selection |
| Fama-French | Size, value, profitability, investment |
| Momentum Investing | Continuation of relative performance |
| Sector Rotation | Industry liquidity rotation |
| Post Earnings Announcement Drift | Price reaction continuation after earnings |
| Statistical Arbitrage | Statistical relationships and relative returns |

For Iran equities, the user will first examine a localized version of the combination CAN SLIM, momentum, relative strength, VCP, and earnings quality.

---

## 6. Difference Between Iran Equities Project and Gold Project

In Iran equities, the user designs three independent engines:

```
              Engine 1
        Overall Market Condition Detection
                   |
                   ↓
              Engine 2
         Leading Industry Identification
                   |
                   ↓
              Engine 3
          Best Stock Selection
                   |
                   ↓
          Appropriate Entry Point
                   |
                   ↓
         Portfolio Management and Exit Point
```

You might find the best technical setup on a stock whose industry is losing liquidity. Or select the best fundamental stock, but the overall market is in decline. Therefore, these components must first be evaluated separately and then combined.

---

## 7. Most Important Research Project: Examining Stock Conditions Before Big Rises

Instead of first building a setup and then seeing if it profits, first examine what characteristics stocks that had big rises in the past had before the rise began.

### Growth Event Definition

From the history of all TSE and Farabourse stocks, preferably from the beginning of 1390 (2011) to 10 Dey 1405 (December 31, 2026), extract the following events, subject to valid data availability:

| Code | Future Growth | Max Time |
|---|---:|---:|
| G01 | 10% | 5 trading days |
| G02 | 15% | 10 trading days |
| G03 | 20% | 15 trading days |
| G04 | 20% | 20 trading days |
| G05 | 30% | 20 trading days |
| G06 | 40% | 30 trading days |
| G07 | 50% | 40 trading days |
| G08 | 70% | 60 trading days |
| G09 | 100% | 60 trading days |
| G10 | 100% | 120 trading days |
| G11 | 200% | 180 trading days |
| G12 | 300% | 240 trading days |

For each event, determine: Did growth occur only in price path or was it maintained to end of period? Was buying before growth possible? How much did price drop before reaching target? Stock return relative to equal-weight index? Stock return relative to its industry? Was growth due to capital increase or adjustment error?

### Very Important Note

Do not examine only grown stocks. Simultaneously examine stocks that had the same initial conditions but did not grow or declined.

For example, if 80% of grown stocks had suspicious volume, but 85% of non-grown stocks also had suspicious volume, suspicious volume is not necessarily a useful signal. The criterion is the difference in growth probability between the two groups.

---

## 8. What Information to Extract Before Stock Growth

The user proposes at least 100 features in the first phase of research.

Group 1 (P01-P20): Price behavior and momentum — 1/3/5/10/20/60/120/240-day returns, distance from 20/60/120-day high, annual high, historical high, 60-day low, annual low, consecutive positive/negative days, correction amount/duration, failed resistance breakouts.

Group 2 (T01-T20): Tape reading and real money — real buyer/seller per capita, buyer power, buyer power change, 1/3/5/10/20-day money inflow, money flow relative to market cap/free float, institutional buy/sell %, buyer/seller counts, last trade/close ratio, buy/sell queue value/duration, sell queue absorption count.

Group 3: Volume and liquidity — volume vs 5/20/60-day average, volume relative to free float, trading value relative to market cap, 5/20-day turnover, positive/negative day volume, volume ratio, volume decrease in correction, volume increase in growth, days without trades, suspension days, trade count, avg value per trade.

Group 4: Fundamental and CODAL — monthly sales growth, YoY sales growth, 3-month sales growth, production/sales quantity growth, sales rate growth, operating profit growth, net profit growth, EPS growth, gross/operating margin change, operating cash flow, debt ratio, ROE, ROA, P/E TTM, P/S, P/B, dividend yield, non-operating earnings quality. Separate fundamental models for banks, insurance, investment companies, holdings, manufacturing.

Group 5: Overall market — TEDPIX, equal-weight index, industry index return/slope, % positive stocks, % above 20/50/200-day MA, new annual highs/lows, retail trading value, total market money inflow, total buy/sell queue value, industry trading value ratio, fixed-income fund flow.

Group 6: Iran macro — free exchange rate, effective exchange rate, rate differential, interbank rate, government bond yield, inflation, liquidity growth, oil price, global copper/steel/zinc, petrochemical prices, feed/energy rates, electricity/gas restrictions, pricing regulation changes, political risks, market closures.

All information must be recorded with the actual date it became available.

---

## 9. Fifteen Proposed Setups for Iran Equities

All numbers in this section are initial research parameters, not discovered profitable parameters.

### Setup 1 — Leading Stock Near Annual High (Relative Strength + 52 Week High)

**First research priority.**

Entry: (1) Adjusted price <= 10% below 240-day high. (2) Top 20% of market by 60-day return. (3) 120-day return positive. (4) Price above 50-day MA. (5) 50-day MA above 150-day MA. (6) Liquidity in upper half of market.

Extended: Industry in top 30%. Price breaks 20-day high. Volume >= 1.5x 20-day avg.

Exits: 20-day hold, 40-day hold, 60-day hold, 20-day MA break, 10-day low break.

### Setup 2 — Volatility Contraction Before Growth (VCP)

Hypothesis: After initial growth, stock enters corrections with smaller range and volume, then breaks resistance.

Conditions: 20%+ growth in 60 days, price above 50-day MA, recent correction range < previous, 10-day ATR < 70% of 30-day ATR, 5-day avg volume < 20-day avg volume, breakout above 15-day high, breakout day volume > 1.5x previous avg.

Stop: Below last consolidation low. Exit: 10-day low break or 40-day hold.

### Setup 3 — Persistent Real Money Inflow Without Strong Price Growth

Conditions: >= 4 of last 5 days with real money inflow, 5-day return between -5% and +5%, 5-day cumulative real buyer power > 1.5, 5-day money flow relative to free float in top 20% of market, volume above previous avg, stock not locked in buy queue.

### Setup 4 — Abnormal Volume at Support

Conditions: Price within 10% above 60-day low, volume > 3x 20-day median volume, real buyer power > 2, positive real money inflow, last trade above closing price, price closes in upper quarter of daily range, next day price breaks signal candle high.

### Setup 5 — Abnormal Buyer Power

Buyer Power = (Real buy volume / Real buyer count) / (Real sell volume / Real seller count). Thresholds: <0.5 to >5. Initial: buyer power > 2, volume ratio > 1.5, positive real money inflow, valid buyer/seller counts, trading value above 20-day median, stock not locked in queue.

### Setup 6 — Fundamental Acceleration Before Price Growth

For manufacturing: 3-month sales growth > 30% YoY, company sales growth > industry median, no significant sales quantity decline, operating profit growth > 25% YoY, no operating margin decline, positive 12-month operating cash flow, positive P/E below industry median, 3-month stock return < industry return.

### Setup 7 — Post Earnings Announcement Drift (PEAD)

Conditions: New financial report, operating profit growth YoY, earnings growth above model prediction, margin improvement, price reaction from publication to end of 2 sessions < 10%, adequate liquidity. Entry: first tradable position after 2 full sessions post-publication. Holding: 10/20/40/60 days.

### Setup 8 — Sector Rotation + Relative Strength

Industry: 20-day industry return in top 20%, 60-day industry return above equal-weight index, industry share of total market trading value increasing, >= 60% of industry stocks above 20-day MA. Stock: stock return > industry return, relative strength in top 30% of industry, volume above average, price near 60-day high.

### Setup 9 — Industry Lagging Stock

Conditions: Industry grew > 15% in 20 days, stock grew < 5%, positive operating profit, valuation not more expensive than industry median, 3-day real money inflow positive, price breaks 10-day high.

### Setup 10 — Sell Queue Absorption

Requires intraday order data. Conditions: Stock in sell queue for >= 2 consecutive sessions, sell queue fully absorbed next session, volume > 2x 20-day avg, last trade >= 2% above daily low, buyer power > 1.5, no new sell queue by end of session. Exits: 3/5/10/20 days.

### Setup 11 — First Pullback After Resistance Breakout

Conditions: Stock broke 60-day high, grew >= 10% after breakout, pullback 3-10%, pullback volume < 70% of growth volume, broken level held, first positive candle closing above previous day high.

### Setup 12 — Float Turnover Breakout

Conditions: Price breaks 40-day high, float turnover in top 10% of stock's history, buyer power > 1.5, positive real money inflow, price closes near daily high.

FloatTurnover = DailyVolume / FreeFloatShares

### Setup 13 — Value + Momentum

Conditions: Positive P/E in bottom 30% of industry, positive operating profit, positive operating cash flow, debt ratio below industry median, earnings growth YoY, price above 50-day MA, 20-day resistance breakout, increasing relative strength.

### Setup 14 — Selling Pressure Exhaustion

Conditions: 60-day uptrend, 5-15 day correction, volume gradually decreasing, real money outflow intensity decreasing, real seller per capita decreasing, no significant new low, first positive candle with volume increase.

### Setup 15 — Long Base Breakout

Conditions: Stock in price range for >= 60 days, total range < 25%, 20-day volatility < 60-day volatility, price breaks range high, volume > 2x previous avg, industry not in decline, no sharp earnings decline in recent reports.

---

## 10. Smart Money Research Model

Seven factors: money flow ratio, float money ratio, abnormal buyer power (relative to 60-day distribution), RVOL (relative volume), price reaction to money, money flow persistence (1/3/5/10/20 days), price position (near annual low/mid/near annual high/historical breakout).

Eight states to examine: high money + low growth (possible accumulation or heavy supply), high money + high growth (momentum start or buying frenzy), money outflow + price growth (buyer composition change or possible distribution), money outflow + small decline (possible supply absorption), high volume + flat price (temporary equilibrium or ownership transfer), high buyer power + low volume (signal with uncertain reliability), persistent money inflow + volatility decrease (possible pre-move consolidation), high money inflow near high (trend continuation or peak frenzy).

None of these interpretations should be accepted as conclusions without data verification.

---

## 11. Iranian Market Regime Index

A custom index from 0 to 100 for overall market condition.

Components (initial weights): Equal-weight index above 50-day MA (15), above 200-day MA (10), positive 50-day MA slope (10), >60% stocks above 20-day MA (10), >50% stocks above 50-day MA (10), increasing retail trading value (10), positive 5-day real money inflow (10), increasing new highs count (10), decreasing sell queues (5), adequate industry relative strength (10). Total: 100.

Regimes: 0-20 strong bear, 20-40 bear, 40-60 sideways, 60-80 bull, 80-100 strong bull.

All 15 setups must be backtested separately in each of the 5 market regimes.

---

## 12. How to Determine if a Filter Has Real Predictive Power

Build a statistical filter analysis engine. For each filter calculate P(Growth | Signal), then compare with P(Growth | MatchedControl). Lift = P(Growth | Signal) / P(Growth | MatchedControl). Control group must be selected from same date, industry, market cap range, and liquidity. High Lift alone is not sufficient; failed trade loss size, transaction costs, and execution feasibility must also be examined.

---

## 13. Multi-Factor Ranking Model (IRAN STOCK MULTI-FACTOR RANKING)

Score all stocks daily from 0 to 100:

| Criterion | Initial Weight |
|---|---:|
| Relative strength | 20 |
| Industry strength | 15 |
| Sales and earnings growth | 15 |
| Earnings quality and cash flow | 10 |
| Valuation vs industry | 10 |
| Real money behavior | 10 |
| Volume and liquidity | 10 |
| Technical structure | 10 |
| Total | 100 |

Formula: Score = 0.20*RS + 0.15*Sector + 0.15*Growth + 0.10*Quality + 0.10*Value + 0.10*Flow + 0.10*Liquidity + 0.10*Technical

All sub-scores between 0 and 100. Convert each variable to percentile rank for comparability across companies.

Form 5 portfolios: Q1 (bottom 20%), Q2 (20-40%), Q3 (40-60%), Q4 (60-80%), Q5 (top 20%). If model has real stock selection power, higher-scored groups should have better future returns on average in independent periods.

Portfolio variants: top 5, 10, 15, 20, 30 stocks. Rebalance: weekly, biweekly, monthly, bimonthly, quarterly. Compare only in research environment with all costs included.

---

## 14. Why the Team May Not Have Found Profitable Setups

Eight common errors that can change research results in Iran equities:

1. Survivorship bias: Using only currently listed stocks for past backtests. Delisted, suspended, and renamed companies must be included per their historical status.
2. Future fundamental data: Using 1402 fiscal year earnings in 1402 instead of when actually published. Actual CODAL publication date and amendments required.
3. Incorrect price adjustment: Capital increases, dividends, rights offerings, share splits, reopening, capital changes must be handled correctly. Adjusted price for return calculation, raw price for order simulation.
4. Assuming buy in buy queue: If stock is locked in buy queue, observing price does not mean buying is possible.
5. Assuming certain sell at stop loss: Stock may hit stop loss but selling may not be possible.
6. Ignoring historical regulation changes: Price limits, volume base, commission, sales tax, trading hours, suspension status, base market restrictions, reopening without normal limits, abnormal market closures must use period-appropriate parameters.
7. Using fixed monetary thresholds: E.g., trading value above 10 billion Toman for all years 1390-1405 can skew results. Use percentile rank of daily trading value, trading value relative to market cap, inflation-adjusted trading value, or trading value relative to stock's own history.
8. Reporting rial returns without economic comparison: Must compare against TEDPIX, equal-weight index, industry index, matched random portfolio, fixed-income fund, USD, gold, inflation.

---

## 15. Using AI to Find Growth-Prone Stocks

Three separate problems instead of predicting tomorrow's price:

Model 1: Growth probability (20% in 20 days, 30% in 40 days, 50% in 60 days, 100% in 120 days).  
Model 2: Risk probability (5% decline, 10% decline, 20% decline, sell queue formation, inability to exit, long-term suspension).  
Model 3: Relative return ranking (which stock will have better return than industry and market in 20 days).

Models: Logistic Regression, Random Forest, XGBoost, LightGBM, CatBoost, Learning to Rank, Hidden Markov Model for market regime. Train on old data, test on newer untouched periods. If simple model performs equally to complex model, prefer simpler model.

---

## 16. Acceptance Standard for a Profitable Setup

| Criterion | Suggested Research Target |
|---|---|
| Data history | Preferably 10-15 years |
| Signal count | Preferably over 1,000 |
| Independent dates | Enough across different market regimes |
| Net return | Positive |
| Excess return vs market | Positive and stable |
| Excess return vs industry | Positive |
| Profit Factor | Preferably above 1.3 |
| Annual Sharpe Ratio | Preferably above 1 |
| Annual Sortino Ratio | Preferably above 1.5 |
| Max drawdown | Proportional to portfolio risk, less than comparison benchmark |
| 1.5x cost test | Acceptable performance |
| 2x cost test | Preferably positive |
| Out-of-sample test | Mandatory |
| Random buy test | Mandatory |
| Parameter sensitivity test | Mandatory |
| Real buy/sell feasibility | Mandatory |
| Failed experiment logging | Mandatory |

These thresholds are initial suggested criteria, not proof of future profitability. In Iran equities, if 200 stocks signal simultaneously, do not assume all 200 trades are fully independent, as they may all stem from a common market factor.

---

## 17. Historical Period Division to Prevent Overfitting

| Period | Use |
|---|---|
| 1390-1396 | Feature discovery and initial design |
| 1397-1399 | Review of growth conditions and severe market change |
| 1400-1402 | Validation in different conditions |
| 1403-1404 | Out-of-sample test |
| Early 1405 to 10 Dey 1405 | Final test, if untouched |

If the team has already seen all these periods during system selection and optimization, they can no longer be considered fully untouched. In that case, use walk-forward analysis and then forward test on new data.

---

## 18. Data Needed from the User

If you have an Iran equities database, check this table and say which items exist.

| Data | Importance |
|---|---|
| Daily raw prices all symbols | Mandatory |
| Adjusted prices | Mandatory |
| First trade price | Mandatory |
| Last trade price | Mandatory |
| Closing price | Mandatory |
| High and low prices | Mandatory |
| Trading volume | Mandatory |
| Trading value | Mandatory |
| Number of trades | Mandatory |
| Real buy volume | Very important |
| Real sell volume | Very important |
| Number of real buyers | Very important |
| Number of real sellers | Very important |
| Institutional buy/sell | Very important |
| Historical market cap | Very important |
| Historical share count | Very important |
| Historical free float percentage | Very important |
| Min/max allowed price | Very important |
| Buy/sell queue status | Very important |
| 5-row order book | Valuable |
| Tick data | Valuable |
| Intraday data | Valuable |
| Suspension and reopening history | Very important |
| TEDPIX and equal-weight index | Mandatory |
| Industry indices | Mandatory |
| CODAL monthly sales reports | Very important |
| CODAL financial statements | Very important |
| Report publication dates | Mandatory for fundamental analysis |
| Capital increase history | Mandatory |
| Dividend history | Mandatory |

If CODAL or historical order data is unavailable, phase 1 can still start with price, volume, trading value, and real/institutional information.

---

## 19. Ready Work Order for Programming Team

```
PROJECT NAME:
IRAN STOCK MARKET ALPHA DISCOVERY ENGINE

OBJECTIVE:
Discover reproducible statistical edge in selecting TSE and Farabourse
stocks, accounting for transaction costs, liquidity, buy/sell queues,
and historical market conditions.

PHASE 1 — DATA AUDIT
1. Collect data for all historical symbols.
2. Retain delisted and suspended symbols.
3. Verify capital increase and dividend adjustments.
4. Verify real/institutional data accuracy.
5. Verify CODAL publication times.
6. Verify price limit changes.
7. Extract market cap and free float history.
8. Remove block trades from normal data if possible.
9. Control Rial/Toman units.
10. Report quality, coverage, and missing data.

PHASE 2 — GROWTH EVENT DISCOVERY
Calculate for all symbols and all trading days:
Forward Return: 1, 3, 5, 10, 20, 40, 60, 120, 240 Days
Growth Targets: 5%, 10%, 15%, 20%, 30%, 50%, 70%, 100%, 200%
Drawdown Targets: 3%, 5%, 10%, 15%, 20%, 30%
Calculate: MFE, MAE, Time To Target, Time To Drawdown,
First Target Hit, Maximum Drawdown, Market Adjusted Return,
Industry Adjusted Return, Realizable Net Return.
Log successful and unsuccessful events.
Prevent counting overlapping growths as independent events.

PHASE 3 — FEATURE ENGINEERING
Price Momentum, Relative Strength, 52 Week High Distance,
Historical High Distance, Moving Average Position, Trend Strength,
Volatility Compression, Breakout Strength, Pullback Depth,
Volume Ratio, Float Turnover, Money Flow, Real Buyer Power,
Real Seller Power, Institutional Flow, Liquidity, Market Capitalization,
Free Float, Sector Momentum, Market Breadth, Market Regime,
Fundamental Growth, Earnings Quality, Valuation, Macroeconomic Factors.
All variables calculated only based on information available at signal time.

PHASE 4 — FILTER RESEARCH
Convert all public filters to mathematical formulas and evaluate
independently. F01-F25 as listed in proposal.
Calculate for each: Sample Size, Independent Dates, Win Rate,
Average Return, Median Return, Net Return, Excess Return,
Probability of Growth, Probability of Loss, Lift,
Information Coefficient, Rank IC, Confidence Interval.

PHASE 5 — MARKET REGIME
Strong Bull, Bull, Sideways, Bear, Strong Bear.
Also: High/Low Liquidity, High Inflation, Currency Shock,
High Interest Rate, Political Shock.

PHASE 6 — SETUP IMPLEMENTATION
S01-S15 as defined in Section 9.

PHASE 7 — REALISTIC EXECUTION
No Look Ahead Bias, No Survivorship Bias, No Future Fundamental Data,
No Same Close Execution, Historical Commission, Historical Tax,
Historical Price Limits, Trading Halt Simulation, Buy Queue Simulation,
Sell Queue Simulation, Partial Fill Simulation, Liquidity Constraints,
Corporate Action Adjustment.
If insufficient data for order execution, report optimistic and
conservative results separately.

PHASE 8 — PORTFOLIO RANKING
Equal Weight, Liquidity Weighted, Risk Weighted, Multi Factor.
Top 5/10/15/20/30 Stocks.
Rebalance: Weekly, Biweekly, Monthly, Quarterly.

PHASE 9 — BENCHMARKS
TEDPIX, Equal Weight Index, Industry Index, Matched Random Portfolio,
Fixed Income Benchmark, USD, Gold, Inflation.

PHASE 10 — VALIDATION
Walk Forward Analysis, Out Of Sample Test, Monte Carlo Simulation,
Block Bootstrap, Parameter Sensitivity, Multiple Testing Correction,
Deflated Sharpe Ratio, Transaction Cost Stress Test,
Execution Stress Test, Capacity Analysis.
Log all successful and unsuccessful results.

PHASE 11 — MACHINE LEARNING
Growth Classification, Risk Classification, Expected Excess Return,
Learning To Rank, Market Regime Detection, Probability Calibration.

FINAL OUTPUT:
1. Data Quality Report
2. Growth Event Database
3. Feature Importance Report
4. Filter Performance Report
5. Market Regime Heatmap
6. Setup Performance Report
7. Portfolio Backtest Report
8. Daily Stock Ranking
9. Out Of Sample Report
10. Forward Test Dashboard

No real trading in research phase.
If no reliable statistical edge exists, report negative result without manipulation.
```

---

## 20. Software Architecture

```
     TSETMC        CODAL       Macro Data
         \           |            /
          \          |           /
           Historical Database
                    |
             Data Validation
                    |
            Feature Engineering
                    |
        ---------------------------
        |            |            |
    Technical    Fundamental   Money Flow
        |            |            |
        ---------------------------
                    |
           Market Regime Engine
                    |
           Sector Ranking Engine
                    |
           Stock Ranking Engine
                    |
          Statistical Edge Engine
                    |
            Portfolio Backtest
                    |
           Risk & Execution Engine
                    |
             Daily Dashboard
```

Target daily output after market close: market status, market score, top industry, selected stock, stock rank in market/industry, fundamental score, tape reading score, technical score, 20% growth probability, 10% decline probability, expected net return, buy execution probability, similar historical samples, model decision.

All values in the sample table are dashboard design samples only.

---

## 21. If Budget and Time Are Limited, Where to Start

If prioritizing the project, first test only these seven hypotheses:

1. Do stocks near annual high have higher future returns than stocks near annual low?
2. Do leading stocks in leading industries outperform other stocks?
3. Does persistent money inflow without price growth increase future growth probability?
4. Does volatility and volume decrease before resistance breakout have statistical edge?
5. Is earnings and sales growth before price growth identifiable?
6. Do buyer power and suspicious volume add value after controlling for market conditions?
7. Does avoiding buys in bear markets improve performance of all systems?

Suggested research resource allocation: Market regime 20%, Relative strength/momentum 20%, Fundamental/CODAL 20%, Industry rotation 15%, Tape reading/money flow 10%, Price action/technical 10%, Machine learning 5%.

---

## 22. Eight Questions for the Data Team

1. From what year does your equities historical data start?
2. Do you have real and institutional buy/sell data?
3. Do you have buy/sell queue and order history?
4. Do you have CODAL information and report publication dates?
5. Is data stored in SQL or CSV/Parquet?
6. Is the team's programming in Python or another language?
7. How many filters and strategies have been backtested so far?
8. Does "not profitable" mean rial loss or underperformance vs index and fixed-income fund?

---

## Final Summary

If the user had capital and research team, they would not first build hundreds of new filters or buy subscriptions to various sites. The first project to execute would be building a database of all 20%, 30%, 50%, 100%, and 200% growth events in Iran equities and comparing pre-growth conditions with similar stocks that did not grow.

Then determine: How many days before growth did volume change? How many days before growth did real money enter? Was buyer power actually higher? Was the stock at a low or near annual high before growth? Did the industry grow first or the stock itself? Did CODAL reports improve before growth? Did volatility and volume decrease before growth? Was real buying actually possible before growth? Were these same characteristics observed in unsuccessful stocks?

**The user's best initial hypothesis for Iran equities: the combination of 3-6 month relative strength, proximity to annual high, leading industry, real operating earnings growth, low-volume correction, and renewed demand in favorable overall market conditions.**

But until this combination is tested on the user's historical data, accounting for costs, queues, and out-of-sample testing, it is considered a promising hypothesis, not a proven profitable strategy.

---

*Saved from user research proposal. Status: PLANNED. Data required before backtesting.*

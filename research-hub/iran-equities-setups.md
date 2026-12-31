# Iran Equities Setup Specifications

**Status:** SPECIFICATION — not yet implemented or tested  
**Date:** 2026-12-31  
**Data required:** Yes (see proposal Section 18)  
**Market:** TSE + Farabourse

---

## Common Rules (All Setups)

- **No look-ahead bias:** All features calculated using only data available at signal time.
- **No survivorship bias:** Include delisted, suspended, renamed symbols per historical status.
- **Execution realism:** Model buy queue (cannot buy if locked), sell queue (cannot sell if locked), price limits, commission, tax.
- **Adjusted vs raw prices:** Adjusted prices for return calculation; raw prices for order simulation.
- **Benchmark comparison:** Compare against TEDPIX, equal-weight index, industry index, matched random portfolio, fixed-income fund.
- **Regime analysis:** Test each setup in all 5 market regimes (strong bear, bear, sideways, bull, strong bull).
- **Minimum trade count:** 1,000+ signals for statistical validity.
- **Out-of-sample:** Mandatory before any profitability claim.

## Common Exit Rules (Tested Independently)

| Exit Code | Description |
|---|---|
| E01 | Time-based: 20 trading days |
| E02 | Time-based: 40 trading days |
| E03 | Time-based: 60 trading days |
| E04 | Trailing: 20-day MA break |
| E05 | Trailing: 10-day low break |
| E06 | Fixed target: 10% profit |
| E07 | Fixed target: 15% profit |
| E08 | Fixed target: 20% profit |
| E09 | Fixed target: 30% profit |

## Cost Assumptions (Iran Equities)

| Cost | Value |
|---|---|
| Commission (buy) | 0.5% of trade value |
| Commission (sell) | 0.5% of trade value |
| Sales tax | 0.5% of sell value |
| Slippage | 0.5% (conservative) |
| Total round-trip cost | ~2.0% |

---

## S01: Relative Strength + 52 Week High

**Priority:** 1 (First research priority)  
**Family:** Momentum  
**Hypothesis:** Stocks near annual high with strong relative strength continue growing.

### Entry Conditions
1. Adjusted price <= 10% below 240-day trading high
2. Stock in top 20% of market by 60-day return
3. 120-day stock return > 0
4. Price > 50-day MA
5. 50-day MA > 150-day MA
6. Liquidity in upper half of market

### Extended Conditions (Test Separately)
- Industry in top 30% of industries
- Price breaks 20-day high
- Volume >= 1.5x 20-day average

### Feature Requirements
- Adjusted daily close price
- 240-day rolling high of adjusted close
- 60-day return (percentile rank in market)
- 120-day return
- 50-day and 150-day moving averages
- Daily trading value (for liquidity ranking)

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Distance from 240-day high | 10% | 5%, 10%, 15%, 20% |
| Relative strength percentile | Top 20% | Top 10%, 20%, 30% |
| MA periods | 50/150 | 20/50, 50/150, 50/200 |
| Liquidity threshold | Upper half | Top 25%, 50%, 75% |

### Expected Output Metrics
- Signal count, independent dates
- Win rate, average/median return
- Net return (after costs)
- Excess return vs market, industry, random
- Profit factor, Sharpe, Sortino, max drawdown
- Lift vs matched control group

---

## S02: Volatility Contraction Pattern (VCP)

**Priority:** 2  
**Family:** Price action / Volatility  
**Hypothesis:** After initial growth, stock consolidates with decreasing volatility and volume, then breaks out.

### Entry Conditions
1. Growth >= 20% in last 60 days
2. Price > 50-day MA
3. Recent correction range < previous correction range
4. 10-day ATR < 70% of 30-day ATR
5. 5-day avg volume < 20-day avg volume
6. Price breaks 15-day high
7. Breakout day volume > 1.5x previous average

### Feature Requirements
- Adjusted price (high, low, close)
- ATR (10-day, 30-day)
- Volume (5-day avg, 20-day avg)
- 60-day return
- 15-day high

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Min growth | 20% | 15%, 20%, 30%, 50% |
| ATR ratio | 70% | 60%, 70%, 80% |
| Volume ratio | 1.5x | 1.2x, 1.5x, 2.0x |
| Breakout period | 15 days | 10, 15, 20 days |

### Stop Loss
- Below last consolidation low

### Exits
- 10-day low break or 40-day hold

---

## S03: Persistent Real Money Inflow Without Strong Price Growth

**Priority:** 3  
**Family:** Tape reading / Money flow  
**Hypothesis:** Continuous real money inflow without significant price growth predicts future growth.

### Entry Conditions
1. >= 4 of last 5 days with real money inflow
2. 5-day return between -5% and +5%
3. 5-day cumulative real buyer power > 1.5
4. 5-day money flow relative to free float in top 20% of market
5. Volume above previous average
6. Stock not locked in buy queue

### Feature Requirements
- Real buy/sell volume (daily)
- Real buyer/seller count (daily)
- Free float shares (historical)
- Adjusted price (5-day return)
- Buy queue status

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Money inflow days | 4 of 5 | 3 of 5, 4 of 5, 5 of 5 |
| Return range | -5% to +5% | -3% to +3%, -5% to +5%, -10% to +10% |
| Buyer power threshold | 1.5 | 1.2, 1.5, 2.0 |
| Money flow percentile | Top 20% | Top 10%, 20%, 30% |

---

## S04: Abnormal Volume at Support

**Priority:** 4  
**Family:** Volume / Price action  
**Hypothesis:** Abnormal volume near support with strong buyer power predicts bounce/growth.

### Entry Conditions
1. Price within 10% above 60-day low
2. Volume > 3x 20-day median volume
3. Real buyer power > 2
4. Positive real money inflow
5. Last trade price > closing price
6. Price closes in upper quarter of daily range
7. Next day price breaks signal candle high

### Feature Requirements
- Adjusted price (high, low, close, last trade)
- 60-day low
- Volume (20-day median)
- Real buyer power
- Real money inflow
- Buy queue status

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Distance from 60-day low | 10% | 5%, 10%, 15% |
| Volume multiplier | 3x | 2x, 3x, 5x |
| Buyer power threshold | 2 | 1.5, 2, 3 |
| Close position | Upper quarter | Upper third, upper quarter |

### Stop Loss
- Below low of signal day (with execution feasibility check)

### Exits
- 10%, 15%, 20% profit targets or 20-day time exit

---

## S05: Abnormal Buyer Power

**Priority:** 5  
**Family:** Tape reading  
**Hypothesis:** Unusually high buyer power predicts future growth, but relationship may be non-linear.

### Entry Conditions
1. Buyer power > 2
2. Volume ratio > 1.5
3. Positive real money inflow
4. Valid buyer/seller counts (minimum threshold)
5. Trading value above 20-day median
6. Stock not locked in queue

### Buyer Power Formula
BP = (Real buy volume / Real buyer count) / (Real sell volume / Real seller count)

### Threshold Groups for Analysis
| Group | Buyer Power Range |
|---|---|
| 1 | < 0.5 (strong sellers) |
| 2 | 0.5 - 1.0 (relative sell dominance) |
| 3 | 1.0 - 1.5 (mild buy dominance) |
| 4 | 1.5 - 2.0 (higher buy power) |
| 5 | 2.0 - 3.0 (high buy power) |
| 6 | 3.0 - 5.0 (very high buy power) |
| 7 | > 5.0 (abnormal) |

### Feature Requirements
- Real buy/sell volume
- Real buyer/seller count
- Trading value
- Volume ratio
- Buy queue status

### Key Research Question
Is buyer power > 5 actually better than buyer power 2-3? Test non-linear relationship.

---

## S06: Fundamental Acceleration Before Price Growth

**Priority:** 6  
**Family:** Fundamental  
**Hypothesis:** Accelerating fundamentals (sales, profit) before price reaction creates opportunity.

### Entry Conditions (Manufacturing Companies)
1. 3-month sales growth > 30% YoY
2. Company sales growth > industry median
3. No significant sales quantity decline
4. Operating profit growth > 25% YoY
5. No operating margin decline
6. Positive 12-month operating cash flow
7. Positive P/E below industry median
8. 3-month stock return < industry return

### Feature Requirements
- CODAL monthly sales reports
- CODAL financial statements
- Report publication dates (point-in-time)
- Industry classification
- Adjusted price (3-month return)

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Sales growth threshold | 30% | 20%, 30%, 50% |
| Profit growth threshold | 25% | 15%, 25%, 40% |
| P/E condition | Below industry median | Bottom 30%, 50% of industry |
| Return lag | 3 months | 1, 3, 6 months |

### Notes
- Separate fundamental models needed for banks, insurance, investment companies, holdings.
- In Iran's inflationary economy, nominal sales growth alone is insufficient; volume growth, margin improvement, and growth above industry must be examined separately.

### Exits
- 60-day hold, 120-day hold, or after weak earnings report

---

## S07: Post Earnings Announcement Drift (PEAD)

**Priority:** 7  
**Family:** Fundamental / Event-driven  
**Hypothesis:** Market underreacts to positive earnings surprises; price drifts up post-announcement.

### Entry Conditions
1. New financial report published
2. Operating profit growth YoY
3. Earnings growth above model prediction (based on previous reports)
4. Margin improvement
5. Price reaction from publication to end of 2 sessions < 10%
6. Adequate liquidity

### Entry Timing
- First tradable position after 2 full sessions post-publication

### Feature Requirements
- CODAL report publication dates
- Historical earnings data (for prediction model)
- Adjusted price (publication date to +2 sessions)
- Trading value/liquidity

### Holding Periods
- 10, 20, 40, 60 days

### Key Research Question
Does Iran market immediately reflect positive fundamental information in price, or with delay?

---

## S08: Sector Rotation + Relative Strength

**Priority:** 8  
**Family:** Industry / Momentum  
**Hypothesis:** Leading stocks in leading industries with relative strength continue outperforming.

### Industry Conditions
1. 20-day industry return in top 20% of industries
2. 60-day industry return > equal-weight index
3. Industry share of total market trading value increasing
4. >= 60% of industry stocks above 20-day MA

### Stock Conditions
1. Stock return > industry return
2. Relative strength in top 30% of industry
3. Volume above average
4. Price near 60-day high

### Feature Requirements
- Industry index (daily)
- Industry classification for all stocks
- Adjusted price (stock and industry)
- Trading value by industry
- 20-day MA

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Industry return period | 20 days | 10, 20, 60 days |
| Industry percentile | Top 20% | Top 10%, 20%, 30% |
| Stock RS percentile | Top 30% | Top 20%, 30%, 40% |
| Price proximity | Near 60-day high | Near 20-day, 60-day, 120-day high |

---

## S09: Industry Lagging Stock

**Priority:** 9  
**Family:** Industry / Value  
**Hypothesis:** In a growing industry, lagging stocks with good fundamentals catch up.

### Entry Conditions
1. Industry grew > 15% in last 20 days
2. Stock grew < 5% in last 20 days
3. Positive operating profit
4. Valuation not more expensive than industry median
5. 3-day real money inflow positive
6. Price breaks 10-day high

### Feature Requirements
- Industry index (20-day return)
- Stock adjusted price (20-day return)
- Operating profit (latest)
- P/E or P/S (vs industry median)
- Real money inflow (3-day)
- 10-day high

### Key Research Question
Compare buying industry leader vs lagging stock: which performs better at different cycle stages?

---

## S10: Sell Queue Absorption

**Priority:** 10  
**Family:** Order flow / Microstructure  
**Hypothesis:** Complete absorption of persistent sell queue with high volume signals reversal.

### Entry Conditions
1. Stock in sell queue for >= 2 consecutive sessions
2. Sell queue fully absorbed next session
3. Volume > 2x 20-day average
4. Last trade price >= 2% above daily low
5. Buyer power > 1.5
6. No new sell queue by end of session

### Feature Requirements
- Buy/sell queue status (daily, or intraday if available)
- Volume (20-day average)
- Last trade price, daily low
- Buyer power
- Session-level queue data

### Data Dependency
- Requires intraday order data for accurate queue timing
- Without intraday data, approximate with daily queue status

### Exits
- 3, 5, 10, 20 days

---

## S11: First Pullback After Resistance Breakout

**Priority:** 11  
**Family:** Price action  
**Hypothesis:** First pullback after breakout offers lower-risk entry than breakout day.

### Entry Conditions
1. Stock broke 60-day high
2. Grew >= 10% after breakout
3. Pullback between 3% and 10%
4. Pullback volume < 70% of growth volume
5. Broken level held (support)
6. First positive candle closing above previous day high

### Feature Requirements
- Adjusted price (high, low, close, volume)
- 60-day high
- Volume during growth vs pullback periods
- Daily candle data

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Min growth after breakout | 10% | 5%, 10%, 15% |
| Pullback range | 3-10% | 3-5%, 5-10%, 3-10% |
| Volume ratio | 70% | 50%, 60%, 70%, 80% |

---

## S12: Float Turnover Breakout

**Priority:** 12  
**Family:** Volume / Liquidity  
**Hypothesis:** High float turnover breakout indicates strong demand relative to available supply.

### Entry Conditions
1. Price breaks 40-day high
2. Float turnover in top 10% of stock's history
3. Buyer power > 1.5
4. Positive real money inflow
5. Price closes near daily high

### Formula
FloatTurnover = DailyVolume / FreeFloatShares

### Feature Requirements
- Daily volume
- Free float shares (historical)
- Adjusted price (40-day high, daily high/close)
- Buyer power
- Real money inflow

### Key Design
- Volume compared relative to free float, not raw share count
- Allows fair comparison between small and large companies

---

## S13: Value + Momentum

**Priority:** 13  
**Family:** Fundamental / Momentum  
**Hypothesis:** Cheap stocks with improving fundamentals and price momentum avoid value traps.

### Entry Conditions
- P/E positive and in bottom 30% of industry
- Positive operating profit
- Positive operating cash flow
- Debt ratio below industry median
- Earnings growth YoY
- Price > 50-day MA
- 20-day resistance breakout
- Increasing relative strength

### Feature Requirements
- P/E, operating profit, operating cash flow, debt ratio
- Industry classification and industry median
- Adjusted price (50-day MA, 20-day high)
- Relative strength trend

### Key Research Question
Does combining value + momentum prevent selecting stocks that are cheap due to fundamental problems?

---

## S14: Selling Pressure Exhaustion

**Priority:** 14  
**Family:** Tape reading / Price action  
**Hypothesis:** Decreasing selling pressure during correction signals potential reversal.

### Entry Conditions
1. 60-day uptrend
2. 5-15 day correction
3. Volume gradually decreasing
4. Real money outflow intensity decreasing
5. Real seller per capita decreasing
6. No significant new low
7. First positive candle with volume increase

### Feature Requirements
- Adjusted price (60-day trend, daily candles)
- Volume trend (decreasing during correction)
- Real money flow (outflow intensity)
- Real seller per capita
- Daily candle data

### Key Design
- Focuses on selling pressure decrease, not just buying power increase.

---

## S15: Long Base Breakout

**Priority:** 15  
**Family:** Price action / Volatility  
**Hypothesis:** Long consolidation with volatility contraction followed by breakout with volume.

### Entry Conditions
1. Stock in price range for >= 60 days
2. Total range < 25%
3. 20-day volatility < 60-day volatility
4. Price breaks range high
5. Volume > 2x previous average
6. Industry not in decline
7. No sharp earnings decline in recent reports

### Feature Requirements
- Adjusted price (60-day range, daily volatility)
- Volume (previous average)
- Industry index (trend)
- Recent earnings (CODAL)

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Consolidation period | 60 days | 40, 60, 90, 120 days |
| Max range | 25% | 15%, 20%, 25%, 30% |
| Volatility ratio | 20-day < 60-day | Various |
| Volume multiplier | 2x | 1.5x, 2x, 3x |

---

## S16: Options-Insured Equity (OIE)

**Priority:** 16  
**Family:** Derivatives / Risk management  
**Version:** v0.1 (2026-12-31)  
**Status:** RESEARCH CANDIDATE — NOT VALIDATED

### Hypothesis
Buying a stock that already qualifies as a buy, and insuring the downside with a put (issuer warrant or exchange-traded protective put), improves the return distribution (lower max drawdown / CVaR) enough to justify the insurance cost, while preserving most of the upside.

### Three Arms (test separately, same stock and date)
| Arm | Rule |
|---|---|
| OIE-A | Buy stock, no insurance (baseline) |
| OIE-B | Buy stock + issuer put warrant (تبعى) |
| OIE-C | Buy stock + exchange-traded protective put |

### Entry Conditions
1. Base stock must pass an existing buy setup (S00, S02, S05, S15, etc.) on the signal date.
2. Insurance is available for that stock: active put contract or valid warrant.
3. Insurance cost ratio = P / S0 must be below a pre-registered cap (test 2%, 3%, 5%, 8%).
4. Contract is liquid: bid/ask depth and spread acceptable; for puts, ask price is executable.
5. Warrant is valid for the buyer: buyer group, per-code cap, holding requirement, exercise window.
6. Contract expiry >= planned holding period.

### Formulas
- Terminal value per share: max(ST, K) + D - S0 - P - C
- Effective floor: K + D - S0 - P - C
- Breakeven: ST = S0 + P + C - D
- Max loss (K < S0): S0 - K + P + C - D
- ROI on total capital committed: (value - S0 - P - C) / (S0 + P + C)

### Parameters to Test
| Parameter | Base | Range |
|---|---|---|
| Strike distance below spot | 10% | 5%, 10%, 15% |
| Tenor | nearest | 1, 2, 3, 6 months |
| Cost ratio cap | 3% | 2%, 3%, 5%, 8% |
| Underlying setup | S00 | S00, S02, S05, S15 |

### Metrics
Net return, expectancy, PF, win rate, max drawdown, CVaR, insurance cost ratio, effective floor, downside capture, upside sacrificed, hedge effectiveness, fill rate, days to exit.

### Data Requirement (blocker)
- Historical option chain: bid/ask, volume, open interest, strike, expiry, contract size, exercise style, settlement.
- Historical warrant notices: offer price, validity terms, buyer group, caps, exercise dates.
- None of this is in the current TSETMC snapshot. Backtest status: **NOT_RUN**.

---

## Implementation Plan

### Phase 1: Data Audit
- Verify data availability (see proposal Section 18 checklist)
- Report quality, coverage, missing data

### Phase 2: Growth Event Discovery
- Extract all 12 growth event types (G01-G12)
- Calculate MFE, MAE, time to target, etc.
- Separate successful and unsuccessful events

### Phase 3: Feature Engineering
- Build all 100+ features from 6 groups
- Ensure point-in-time data only

### Phase 4: Filter Research
- Convert all public filters to math formulas
- Calculate P(Growth|Signal), Lift, IC for each

### Phase 5: Market Regime
- Build Iranian Market Regime Index (0-100)
- Classify all dates into 5 regimes

### Phase 6: Setup Implementation
- Code each setup (S01-S15) with exact rules
- Run backtests in all 5 regimes

### Phase 7: Realistic Execution
- Model queues, price limits, costs, slippage
- Report optimistic and conservative results

### Phase 8: Portfolio Ranking
- Build multi-factor ranking model
- Test top 5/10/15/20/30 portfolios

### Phase 9: Benchmarks
- Compare against all benchmarks

### Phase 10: Validation
- Walk-forward, OOS, Monte Carlo, sensitivity

### Phase 11: Machine Learning
- Growth/risk classification, ranking, regime detection

---

## Status Tracking

| Setup | Spec | Code | Backtest | OOS | Status |
|---|---|---|---|---|---|
| S01 | Done | Not started | Not started | Not started | PLANNED |
| S02 | Done | Not started | Not started | Not started | PLANNED |
| S03 | Done | Not started | Not started | Not started | PLANNED |
| S04 | Done | Not started | Not started | Not started | PLANNED |
| S05 | Done | Not started | Not started | Not started | PLANNED |
| S06 | Done | Not started | Not started | Not started | PLANNED |
| S07 | Done | Not started | Not started | Not started | PLANNED |
| S08 | Done | Not started | Not started | Not started | PLANNED |
| S09 | Done | Not started | Not started | Not started | PLANNED |
| S10 | Done | Not started | Not started | Not started | PLANNED |
| S11 | Done | Not started | Not started | Not started | PLANNED |
| S12 | Done | Not started | Not started | Not started | PLANNED |
| S13 | Done | Done | Not started | Not started | PLANNED |
| S14 | Done | Not started | Not started | Not started | PLANNED |
| S15 | Done | Not started | Not started | Not started | PLANNED |
| S16 (OIE) | Done | Not started | Not started | Not started | NOT_RUN (no options/warrant data) |

---

*This document is a specification only. No backtest results exist yet. Data is required before implementation.*

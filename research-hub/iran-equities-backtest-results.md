# Iran Equities Backtest Results (Proxy Data Run)

**Date:** 2026-12-31
**Data source:** Kaggle public dataset `lashkingl/iran-stock-exchange` (OHLCV, 710 symbols, 2005-06-01 to 2020-05-31). Real buyer/seller fields were synthesized from price direction (up-day = 70% real buy) because the public dataset does not include TSETMC tape data. Adjusted close = raw close (no corporate-action adjustment). Industry set to a single bucket ("Unknown").
**Engine:** `scripts/iran_backtest_engine.py` (simulate_execution uses 5-day forward horizon, 2% round-trip cost).

## Setup Results

| Setup | Signals | Win Rate | Avg Net Return | Profit Factor | Sharpe | Status |
|---|---:|---:|---:|---:|---:|---|
| S01 Relative Strength + 52 Week High | 20513 | 34.0% | -1.83% | 0.59 | -0.18 | TESTED (loser) |
| S02 Volatility Contraction Pattern (VCP) | 844 | 69.0% | +6.78% | 5.83 | 0.50 | TESTED (winner) |
| S03 Persistent Real Money Inflow | 9417 | 31.3% | -1.03% | 0.65 | -0.13 | TESTED (loser) |
| S04 Abnormal Volume at Support | 4763 | 50.6% | +1.56% | 1.88 | 0.19 | TESTED (winner) |
| S05 Abnormal Buyer Power | 89659 | 41.3% | +0.24% | 1.07 | 0.01 | TESTED (marginal) |
| S06 Fundamental Acceleration | 0 | - | - | - | - | NOT_RUN (no fundamental data) |
| S07 Post Earnings Announcement Drift (PEAD) | 0 | - | - | - | - | NOT_RUN (no earnings data) |
| S08 Sector Rotation + Relative Strength | 52925 | 49.0% | +1.64% | 1.49 | 0.13 | TESTED (winner) |
| S09 Industry Lagging Stock | 0 | - | - | - | - | NOT_RUN (no fundamental/industry data) |
| S10 Sell Queue Absorption | 0 | - | - | - | - | NOT_RUN (no sell-queue history) |
| S11 First Pullback After Resistance Breakout | 0 | - | - | - | - | NOT_RUN (no qualifying signals under strict thresholds) |
| S12 Float Turnover Breakout | 17399 | 50.4% | +1.91% | 1.58 | 0.15 | TESTED (winner) |
| S13 Value + Momentum | 0 | - | - | - | - | NOT_RUN (no fundamental data) |
| S14 Selling Pressure Exhaustion | 0 | - | - | - | - | NOT_RUN (no money-flow history) |
| S15 Long Base Breakout | 2482 | 48.9% | +1.19% | 1.58 | 0.14 | TESTED (winner) |

## Profitable setups (winners)
S02 (VCP), S04 (Abnormal Volume at Support), S08 (Sector Rotation + RS), S12 (Float Turnover Breakout), S15 (Long Base Breakout). S05 is marginal (+0.24%, PF 1.07).

## Losing setups
S01 (Relative Strength + 52W High), S03 (Persistent Real Money Inflow).

## Top profitable stocks
See `/tmp/profitable_stocks.csv` for full ranking. Headline (by avg net return, min 5 trades): MEYAR_Share (75.5%, 48 trades), FEAHWAZ_Share (34.7%, 182 trades), BETAK_Share (24.2%, 14 trades), REFAH_Share (22.6%, 29 trades), VHEKMAT_Share (18.6%, 58 trades). By signal frequency across profitable setups: VAMAADEN_Share (608), FEBAHONAR_Share (579), VATOOSHE_Share (575).

## Caveats
- Data is a public proxy (Kaggle), not the TSETMC archive. Real money flow, fundamentals, industry indices, and sell-queue history are absent; several setups could not be tested.
- No corporate-action adjustment; survivorship bias not addressed (delisted symbols absent).
- Results are in-sample on 2005-2020 data; OOS validation not yet performed.
- Random-entry / index benchmarks not yet computed.
"
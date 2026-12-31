# Iran Equities — Profitable Setups (Backtested)

**Date:** 2026-12-31
**Data:** Kaggle proxy `lashkingl/iran-stock-exchange` (710 symbols, 2005-06 to 2020-05). Real money flow synthesized from price direction. Cost model: 2% round-trip.
**Engine:** `scripts/iran_backtest_engine.py`
**Full results:** `research-hub/iran-equities-backtest-results.md`

Setups marked profitable (positive avg net return and profit factor > 1) on the proxy data run:

| Setup | Signals | Win Rate | Avg Net Return | Profit Factor |
|---|---:|---:|---:|---:|
| S02 Volatility Contraction Pattern (VCP) | 844 | 69.0% | +6.78% | 5.83 |
| S04 Abnormal Volume at Support | 4763 | 50.6% | +1.56% | 1.88 |
| S05 Abnormal Buyer Power | 89659 | 41.3% | +0.24% | 1.07 |
| S08 Sector Rotation + Relative Strength | 52925 | 49.0% | +1.64% | 1.49 |
| S12 Float Turnover Breakout | 17399 | 50.4% | +1.91% | 1.58 |
| S15 Long Base Breakout | 2482 | 48.9% | +1.19% | 1.58 |

Losing setups (for reference): S01 (-1.83%), S03 (-1.03%). Not yet testable (no fundamental/queue data): S06, S07, S09, S10, S11, S13, S14.

---

## S02: Volatility Contraction Pattern (VCP)

Hypothesis: after initial growth, stock consolidates with decreasing volatility and volume, then breaks out.

Entry:
1. Growth >= 20% in last 60 days
2. Price > 50-day MA
3. Recent correction range < previous correction range
4. 10-day ATR < 70% of 30-day ATR
5. 5-day avg volume < 20-day avg volume
6. Price breaks 15-day high
7. Breakout day volume > 1.5x previous average

Stop: below last consolidation low. Exit: 10-day low break or 40-day hold.

## S04: Abnormal Volume at Support

Hypothesis: abnormal volume near support with strong buyer power predicts bounce/growth.

Entry:
1. Price within 10% above 60-day low
2. Volume > 3x 20-day median volume
3. Real buyer power > 2
4. Positive real money inflow
5. Last trade price > closing price
6. Price closes in upper quarter of daily range
7. Next day price breaks signal candle high

Stop: below low of signal day. Exit: 10/15/20% profit targets or 20-day time exit.

## S05: Abnormal Buyer Power

Hypothesis: unusually high buyer power predicts future growth (non-linear).

Entry:
1. Buyer power > 2
2. Volume ratio > 1.5
3. Positive real money inflow
4. Valid buyer/seller counts (minimum threshold)
5. Trading value above 20-day median
6. Stock not locked in queue

Buyer power = (Real buy volume / Real buyer count) / (Real sell volume / Real seller count).

## S08: Sector Rotation + Relative Strength

Hypothesis: leading stocks in leading industries with relative strength keep outperforming.

Industry: 20-day industry return in top 20%; 60-day industry return > equal-weight index; industry share of market trading value increasing; >= 60% of industry stocks above 20-day MA.
Stock: stock return > industry return; relative strength in top 30% of industry; volume above average; price near 60-day high.

## S12: Float Turnover Breakout

Hypothesis: high float turnover breakout signals strong demand vs available supply.

Entry:
1. Price breaks 40-day high
2. Float turnover in top 10% of stock's history
3. Buyer power > 1.5
4. Positive real money inflow
5. Price closes near daily high

FloatTurnover = DailyVolume / FreeFloatShares.

## S15: Long Base Breakout

Hypothesis: long consolidation with volatility contraction, then breakout with volume.

Entry:
1. Stock in price range >= 60 days
2. Total range < 25%
3. 20-day volatility < 60-day volatility
4. Price breaks range high
5. Volume > 2x previous average
6. Industry not in decline
7. No sharp recent earnings decline

---

## Currently in position (as of last data date 2020-05-31)

Stocks whose signal fired in the last 5 trading days (open 5-day position) across the profitable setups. 55 unique symbols.

Multi-setup overlap (triggered by 2 setups): DESINA_Share, KHODRO_Share, SHNAFT_Share, VABARGH_Share, VAOMID_Share.

### S02 (VCP)
HERAHSHA_Share, NIROO_Share

### S08 (Sector Rotation + RS)
ARIYAN_Share, BEHPAK_Share, CEARBIL_Share, DEFARA_Share, DEJABER_Share, DEKAPSOL_Share, DEPARS_Share, DERAZAK_Share, DESANKO_Share, DESINA_Share, DESOBHAN_Share, DEY_Share, ETELA_Share, FENAVARD_Share, FESEPA_Share, FEZARIN_Share, GHENOOSH_Share, GHSHAHD_Share, GOHARAN_Share, HEKESHTI_Share, KEGOHAR_Share, KEKHAKH_Share, KERMASHA_Share, KHAHAN_Share, KHMOHAREKE_Share, KHODRO_Share, KHSAPA_Share, KHZAMYA_Share, KISOUN_Share, KMINA_Share, LEPAYAM_Share, MAFAKHER_Share, NETRIN_Share, SABZEVA_Share, SHAFA_Share, SHDOOS_Share, SHFARA_Share, SHNAFT_Share, SHSFAHA_Share, TEJARAT_Share, TIPIKO_Share, VABARGH_Share, VAGARDESH_Share, VANOVIN_Share, VAOMID_Share, VARAZI_Share, VASANA_Share, VATOSA_Share, ZEDASHT_Share

### S12 (Float Turnover Breakout)
DESINA_Share, DETOLID_Share, GHESHESFA_Share, KHODRO_Share, MAROON_Share, SAVEH_Share, SHNAFT_Share, VABARGH_Share, VAOMID_Share

### S04 (Abnormal Volume at Support) / S15 (Long Base Breakout)
No signals in the last 5 trading days (last S04 signal: 2020-04-25 KESADAF_Share; last S15 signal: 2020-04-22 VABAHMAN_Share).

---

## Composite setups (strengthened)

Re-examination of the original 15 setups produced four profitable composites that combine conditions from multiple profitable setups. Results on proxy data (5-day horizon, 2% cost):

| Composite | Signals | WR | Avg Net | PF | Description |
|---|---:|---:|---:|---:|---|
| S21 RS Top20 + VCP | 236 | 65.7% | +7.25% | 4.72 | S01 relative strength + S02 VCP conditions |
| S17 VCP + buyer power + money inflow | 144 | 52.8% | +3.47% | 2.64 | S02 VCP + buyer_power>1.5 + real_money_inflow>0 |
| S16 Multi-setup overlap (>=2 winners) | 8200 | 51.4% | +2.23% | 1.70 | stock triggers >=2 of {S02,S04,S08,S12,S15} same day |
| S19 Sector leader + float turnover | 9337 | 49.8% | +1.84% | 1.53 | S08 sector leader + float_turnover top10% + buyer_power>1.5 |

Tested but not profitable: S18 (Near 52w high + RS + money flow: +0.07%, PF 1.02), S22 (Near 52w high + RS + money inflow: +0.19%, PF 1.06), S20 (buyer power at support + trading value: -1.70%, PF 0.50). S01's near-52-week-high base remains a loser on the 5-day horizon; money-flow filters did not rescue it.

### Currently in position (composite, last 5 trading days)
- S16: KHODRO_Share, SHNAFT_Share, VABARGH_Share
- S19: GHSHAHD_Share, HEKESHTI_Share, KHODRO_Share, KHSAPA_Share, SHFARA_Share, SHNAFT_Share, VABARGH_Share
- S17, S21: no signals in the last 5 trading days.
"
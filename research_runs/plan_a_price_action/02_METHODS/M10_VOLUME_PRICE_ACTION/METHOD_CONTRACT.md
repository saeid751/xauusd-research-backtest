# M10 — Volume Price Analysis (VPA) using broker tick activity

Status: independent M10 tick-volume proxy experiment preregistered; not a true traded-volume or consolidated gold-volume method.

## Data semantics and boundary
The LiteFinance MT5 M1 archive contains tick_volume in all 188 monthly files. Per MQL5 MqlRates, tick_volume is tick volume and real_volume is trade volume. Tick volume is treated only as a broker-feed quote/tick-activity count. It is not contracts, lots, centralized exchange volume, or total XAUUSD market volume.

The archive's real_volume field has extreme and unexplained values (global max 14,599,999,999,854) and is excluded pending broker-source/unit verification. No inference of traded volume is permitted.

## Frozen source and splits
- Symbol: LiteFinance XAUUSD_l.
- Source: M1 BID OHLC + tick_volume, pinned archive SHA-256 adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- DEV: 2016-01-01 through 2022-12-31.
- VAL: 2023-01-01 through 2024-12-31; descriptive holdout only.
- 2025+ lockbox excluded.
- Signals: complete M5 buckets only; M5 tick_volume is the sum of its five observed M1 tick counts. Incomplete M5 buckets are dropped; no fill-forward or synthetic bars.
- Execution: existing Plan A next-observed M1 entry, confirmed M5 swing stop, 0.5–2.0 ATR eligibility, 1R/2R/3R, one position per candidate, max two trades/day, daily stop -2R, allowed sessions and 16:00 ET exit.

## Frozen hypotheses
All signals are known only after the current M5 close. Baselines use the previous 20 completed M5 bars, excluding current bar; the current bar's activity and price are observed at signal close.

1. m10_effort_result_continuation: relative tick activity >=1.8x prior 20-bar median, range >=1.2 ATR, directional close in outer 25% of bar.
2. m10_low_volume_pullback: two-bar countertrend pullback, each prior bar tick activity <=0.65x its own prior 20-bar median; trend EMA20/EMA50 alignment; current bar closes through prior bar in trend direction.
3. m10_volume_climax_reversal: new 20-bar extreme rejected back inside prior extreme, relative activity >=1.8, range >=1.2 ATR, close in outer 35% toward reversal.
4. m10_high_volume_absorption: prior 20-bar extreme tested, relative activity >=1.8, range <=0.65 ATR, rejection wick >=1.5 body, close in outer 35% toward reversal.
5. m10_tick_volume_divergence: new 20-bar extreme with relative tick activity <=0.65 and close back inside prior extreme in reversal direction.

## Controls
- No parameter search or threshold tuning in this experiment.
- Every family/target/split gets a separate trade portfolio and result row.
- DEV is used for discovery; VAL is not used to select or tune.
- Stop-first intrabar collision; existing portfolio QA must pass with zero violations.
- No combination with other methods in this experiment.

## Limitations
- Tick volume is provider-specific quote activity, not traded volume.
- BID-only and zero-spread proxy; no independent ASK verification or calibrated commission/slippage/swap/latency.
- M5 aggregation and M1 execution do not recreate true tick path.
- No scheduled-news exclusions, multiple-testing correction, nested parameter walk-forward, DSR/PBO/WFE or lockbox.
- Results are provisional and cannot establish profitability.

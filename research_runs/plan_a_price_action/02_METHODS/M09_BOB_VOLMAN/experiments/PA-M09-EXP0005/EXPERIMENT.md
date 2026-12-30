# PA-M09-EXP0005 — Bob Volman seven 70-tick setup proxies

Status: preregistered for external-feed exploratory portfolio test; NOT a LiteFinance-native result.

## Data and construction
- Instrument feed: Dukascopy XAUUSD Bid/Ask quote ticks, package dukascopy-node 1.52.0.
- Period: 2016-01-01 through 2024-12-31; 108 calendar months.
- Build exactly 70 sequential quote updates per bar. Preserve Bid and Ask OHLC.
- Process one month at a time; carry fewer than 70 ticks across month boundaries only when the intertick gap is <=15 minutes.
- On gaps >15 minutes, discard the incomplete tail and start a fresh 70-tick bar. Record every gap and discarded tick; no fill-forward or synthetic quotes/bars.
- Exclude any source month missing, empty, non-monotonic, crossed or hash-unverified.
- Signal features use mid OHLC; execution uses Ask for long entry and Bid for short entry, Bid exits for longs and Ask exits for shorts.

## Seven independent entry hypotheses
1. DD: two adjacent doji bars (body <=20% of range) with highs/lows within 0.15 ATR; next close-confirmed breakout in EMA20 direction.
2. FB: 10-bar impulse >1.5 ATR, three-bar countertrend pullback, close-confirmed resumption break; EMA20 slope and efficiency filters.
3. SB: first trend-side break fails back through its signal level; second close-confirmed break resumes the trend.
4. BB: prior five-bar compact block (mean range <=0.75 ATR and total range <=2.5 ATR); close-confirmed break in EMA20 direction.
5. RB: prior ten-bar low-efficiency range (efficiency <0.20, range <=4 ATR); breakout bar range >0.8 ATR and close outside range.
6. IRB: prior three-bar micro-range <=0.8 ATR inside a wider ten-bar range; efficiency <0.25; breakout close at least 0.10 ATR beyond micro-range with bar range >=0.6 ATR and decisive close, while still inside parent range.
7. ARB: ten-bar range breakout, boundary retest and secondary close-confirmed break.

These are frozen deterministic research proxies for the seven named setups, not a claim to encode all discretionary Volman decisions. Tipping Point is a management/exit technique and is not counted as an eighth entry setup.

## Portfolio controls
- DEV 2016–2022; VAL 2023–2024 descriptive; 2025+ lockbox untouched.
- 0.5% risk; one open position per family/target portfolio; max two trades per New York day; daily stop -2R.
- Stop is the setup's structural extreme; reject risk distance outside 0.5–2.0 ATR(14) on 70-tick bars.
- TP 1R/2R/3R; stop-first on same-bar ambiguity.
- Sessions London 02:00–05:00 ET and NY AM 07:00–10:00 ET; time exit at the last completed 70-tick bar ending no later than 16:00 ET.
- Spread is included through Bid/Ask execution. No commission, slippage or latency calibration; no scheduled-news exclusion.

## Acceptance and reporting
- Seven setup families are reported separately, with all negative/zero-trade results retained.
- First-pass DEV block bootstrap/Holm, Romano–Wolf, DSR, CSCV PBO and five rolling-origin folds are diagnostic only.
- No setup is accepted without OOS cost stress, full parameter-level nested walk-forward and lockbox validation.
- External Dukascopy results are a data-feed robustness study only; they cannot establish LiteFinance XAUUSD_l profitability or broker equivalence.

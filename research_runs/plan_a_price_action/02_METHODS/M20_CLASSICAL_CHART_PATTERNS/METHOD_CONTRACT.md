# M20 — Classical Western Chart Patterns (OHLC price action)

## Scope
Test four separately reported chartist pattern families that are not yet isolated as their own portfolio hypotheses: head-and-shoulders/inverse, triangles, flags/pennants, and rectangles. Double tops/bottoms and wedges remain in M01 and are not duplicated here. Candlestick-only setups remain in M02/M08/M16.

## Frozen operational proxies
- Instrument/source: LiteFinance MT5 XAUUSD_l M1 BID; M5 signals; next-observed M1 execution.
- DEV 2016-01-01 through 2022-12-31; VAL 2023-01-01 through 2024-12-31; 2025+ lockbox untouched.
- H&S: three confirmed swing highs/lows; head must exceed the shoulders; shoulders within 0.6 ATR; neckline interpolated through the two intervening confirmed pivots; entry signal only on close-confirmed neckline break after right shoulder confirmation.
- Triangles: prior 20-bar upper/lower regression slopes normalized by ATR; symmetric triangle has descending highs/rising lows; ascending/descending variants require one near-horizontal boundary; width must contract to <75% of initial width; entry on close beyond the prior formation boundary.
- Flags/pennants: preceding 12-bar impulse >=1.5 ATR; following 8-bar pause <=1.8 ATR with countertrend boundary slope; entry on close beyond the pause in impulse direction.
- Rectangle: prior 20 bars; at least two upper and two lower boundary touches within 0.20 ATR; total width <=3.5 ATR; entry on close beyond the prior range.
- All indicators and pivots are causal; swing pivots are available only after their right-confirmation bars.
- Stop: last confirmed M5 swing; reject risk outside 0.5–2.0 ATR. Targets 1R/2R/3R; risk 0.5%; one position per candidate; max 2 trades per NY day; daily stop -2R; London 02–05 ET / NY AM 07–10 ET; flatten by 16:00 ET; stop-first.

## Limitations
These are mechanical chart-pattern proxies, not discretionary textbook recognition. H&S/triangle/flag/rectangle are distinct hypotheses but remain correlated with existing Brooks, support/resistance and breakout families. BID-only zero-spread proxy; no independent Ask, calibrated execution costs, scheduled-news exclusions or lockbox evaluation. Method-specific inference does not replace global multiple-testing correction.

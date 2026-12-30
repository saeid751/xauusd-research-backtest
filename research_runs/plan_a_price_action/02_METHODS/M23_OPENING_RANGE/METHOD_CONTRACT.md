# M23 — Opening Range Breakout / Failed Breakout (London and NY)

## Scope
A session-based price-action strategy family, not a separate named PA school. Tests first-close breakout from a frozen opening range and the corresponding failed-break reversal. It is separate from M07/M20 generic breakouts because the session anchor and range-formation window are part of the contract.

## Frozen operational rules
- Instrument/source: LiteFinance XAUUSD_l M1 BID; M1 close-confirmed signal and next-observed M1 execution.
- DEV 2016–2022; VAL 2023–2024; 2025+ lockbox untouched.
- Session anchors: London research window 02:00 ET to 05:00 ET; NY AM research window 07:00 ET to 10:00 ET. These are chosen research anchors, not centralized exchange opens or a claim that spot gold has one official open.
- Opening windows: 15, 30 and 60 observed M1 bars after each anchor. Require every M1 bar in the range; incomplete windows are excluded, never filled.
- ORH/ORL: max high/min low during the complete opening window; frozen after window end.
- ORB breakout: first M1 close above ORH (long) or below ORL (short) during the defined session.
- Failed breakout: after first breakout, within the next five observed M1 bars, a close returns inside the frozen range; trade opposite the failed break, stop beyond the excursion extreme.
- Stop: opposite OR boundary for continuation; breakout excursion extreme for failed-break reversal. Require 0.5–2.0 completed M5 ATR at signal time. Targets 1R/2R/3R; risk 0.5%; one trade per family/session/day; max 2 trades/day; daily stop -2R; stop-first; flatten 16:00 ET.
- The latest completed M5 ATR is used; no incomplete M5 bar or future information.

## Limitations
- XAUUSD spot/CFD is a near-24-hour market; London/NY anchors are fixed conventions based on the user's research sessions, not exchange opens.
- No independent Ask, calibrated spread/commission/slippage/swap/latency, news exclusion or lockbox.
- Twelve family variants are correlated and must be included in global multiple-testing correction.

## Sources
- LiteFinance's 2026 guide explicitly discusses London and New York opening ranges for gold/forex, 15/30/60-minute windows and false breakouts: https://www.litefinance.org/blog/for-beginners/trading-strategies/opening-range-breakout-strategy/
- FBS describes ORB as the high/low of the first minutes (often 15) with a close beyond the range and timezone-specific session anchoring: https://fbs.com/fbs-academy/traders-blog/opening-range-breakout-trading-strategy
- Academic ORB study describes the strategy as an event-driven intraday breakout beyond the opening-range high/low: https://www.sciencedirect.com/science/article/pii/S0950705121000320

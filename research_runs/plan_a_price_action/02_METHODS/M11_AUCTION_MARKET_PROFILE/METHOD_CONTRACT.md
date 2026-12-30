# M11 — Market Profile / Auction Market Theory (TPO profile)

Status: independent TPO OHLC-range proxy experiment preregistered. This is adjacent auction-market methodology, not a pure price-action school and not a volume profile.

## Method distinction
Auction Market Theory (AMT) is the framework; Market Profile is one visualization. This experiment uses Time Price Opportunity (TPO) counts, not real traded volume. Standard TPO profiles commonly use 30-minute brackets and derive POC plus a 70% value area from TPO counts. References:
- https://academy.ftmo.com/en/courses/technical-analysis-of-financial-markets/market-profile-and-volume-analysis/market-profile
- https://help.cqg.com/cqgic/25/Documents/marketprofilevalueareasmpva.htm
- https://help.cqg.com/cqgic/25/Documents/marketprofilemp.htm

## Frozen data and construction
- Symbol: LiteFinance XAUUSD_l, M1 BID OHLC.
- Source archive SHA-256: adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5.
- DEV 2016–2022; VAL 2023–2024; 2025+ lockbox excluded. December 2015 is warm-up only.
- Session: 00:00–24:00 America/New_York calendar day.
- TPO bracket: 30 minutes. Only complete 30-row M1 brackets are included.
- Price row size: fixed $0.10.
- One TPO is counted for every $0.10 price bin inside each bracket's M1 low-high range. This is an OHLC range approximation; it does not observe the intrabracket tick path.
- POC: price bin with highest TPO count; ties resolve to the bin nearest session range midpoint, then lower price.
- Value area: start at POC and expand one row at a time toward the adjacent row with greater TPO count until >=70% of all TPO counts are included; lower side wins ties.
- Profiles require at least 20 complete brackets. Prior completed available session profile only; current-session POC/VA are never used as signals.

## Frozen independent hypotheses
1. m11_prior_value_area_rejection: test above prior VAH and close back below it (short), or below prior VAL and close back above it (long), with directional close; one signal per side/session.
2. m11_value_area_acceptance_breakout: two consecutive complete 30-minute closes outside prior value area; continuation in breakout direction; one signal per side/session.
3. m11_poc_rejection: test prior POC and close back away from it with directional candle; one signal per side/session.
4. m11_initial_balance_breakout: after the first two complete brackets, close outside the initial-balance range and beyond prior VAH/VAL.

## Execution and controls
- Signal only after a completed 30-minute bracket.
- Entry at the first observed M1 open at or after bracket close.
- Stop: last confirmed M5 swing; reject if distance outside 0.5–2.0 causal M5 ATR.
- Targets 1R/2R/3R, 0.5% equity risk, max two trades per New York day, daily stop -2R, allowed London/NY AM sessions, 16:00 ET exit, stop-first collision.
- Each family/target/split is simulated independently. No combinations and no tuning on VAL.

## Limitations
- M1 high-low range can overstate prices visited inside a 30-minute bracket; native tick path is unavailable in this LiteFinance archive.
- $0.10 row size and midnight-New-York session are frozen research proxies, not exchange-specific contract settings.
- BID-only zero-spread proxy; no ASK verification or calibrated costs/news.
- First-pass family-level bootstrap/Holm, global Romano–Wolf, DSR/PBO/WFE, nested walk-forward and lockbox validation remain separate required gates.
- No result is a profitability claim.

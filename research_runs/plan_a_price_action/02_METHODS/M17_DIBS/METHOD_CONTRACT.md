# M17 — DIBS (Daily Inside Bar Strategy)

DIBS is a named inside-hourly-bar breakout method associated with Peter Crowns. The original discussion specifies upside breaks of hourly inside bars only when the breakout price is above the day's open, and downside breaks only when the breakout price is below the day's open. It also discusses the 06:00 GMT reference and active first-nine-hours window.

## Frozen operational proxy
- Source: LiteFinance XAUUSD_l M1 BID archive.
- Signal: completed H1 inside bar within 06:00–15:00 UTC.
- Reference: 06:00 UTC session open.
- Long: inside-bar low is at/above the reference and high is above it; buy stop at inside-bar high.
- Short: inside-bar high is at/below the reference and low is below it; sell stop at inside-bar low.
- If the inside bar straddles the open, skip it because M1 OHLC cannot determine which of two resting orders triggered first.
- Stop: opposite side of the inside bar.
- M1 execution, stop-first, Plan A risk/session/daily limits; 1R/2R/3R full exits replace the source's partial-at-1R/runner management for standardized comparison.
- DEV 2016–2022, VAL 2023–2024; lockbox 2025+ untouched.

This is a deterministic implementation proxy, not a complete discretionary reproduction. Source discussion: https://www.forexfactory.com/thread/86766-the-dibs-method-no-free-lunch-continues and https://www.forexfactory.com/thread/post/2003442.

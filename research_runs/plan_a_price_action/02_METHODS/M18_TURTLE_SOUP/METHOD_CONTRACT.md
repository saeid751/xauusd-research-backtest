# M18 — Turtle Soup and Turtle Soup Plus One

Named false-breakout reversal setups described in *Street Smarts* by Laurence Connors and Linda Bradford Raschke. These are pattern systems, not a separate broad school.

## Frozen operational proxy
- Source: LiteFinance XAUUSD_l M1 BID archive; M1 -> H1 -> New York 17:00 ET session-day bars.
- Standard Turtle Soup: current session day makes a new 20-session high/low; the prior 20-session extreme is at least four sessions old. A stop-entry is placed five XAUUSD ticks beyond the old extreme, valid only for the current session day. Protective stop is one tick beyond the current session-day extreme as known at signal time.
- Turtle Soup Plus One: day one makes a new 20-session extreme and closes at/beyond the old extreme; order is active on day two at the old 20-session level only. Protective stop is one tick beyond the more extreme of day-one and day-two extremes, using only the day-two path observed up to fill.
- M1 execution, stop-first, Plan A risk/session/daily limits; 1R/2R/3R full exits replace the source's discretionary scaling/trailing for standardized comparison.
- DEV 2016–2022, VAL 2023–2024; lockbox 2025+ untouched.

The daily-session construction and fixed-R exits are explicit research adaptations. Sources: *Street Smarts*, Chapter 4 and Chapter 5: https://nnty.fun/downloads/books/cdn.preterhuman.net/texts/unsorted2/Stock%20books%20045/Street%20Smarts%20%28Laurence%20Connors%29.pdf and https://ru.djvu.online/file/mRdyd29nGPERu.

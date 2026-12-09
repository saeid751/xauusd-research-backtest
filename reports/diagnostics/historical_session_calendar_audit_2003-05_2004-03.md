# XAUUSD historical session-calendar audit — 2003-05 and 2004-03

**Status:** Diagnostic evidence captured; neither month certified; no monthly Release published.

## Scope and execution

Only these two approved UTC windows were downloaded, both M1 Bid and Ask:

| Month | Requested interval (UTC, end-exclusive) | Sides |
|---|---|---|
| 2003-05 | 2003-05-05 00:00 through 2003-06-01 00:00 | Bid, Ask |
| 2004-03 | 2004-03-01 00:00 through 2004-04-01 00:00 | Bid, Ask |

- Workflow run: [#48193697337](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48193697337)
- Code head: `54fa923bd0548ef8ba7680a810a2e52531619dff`
- Diagnostic artifacts (JSON only; 7-day retention):
  - [May 2003 artifact](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48193697337/artifacts/16231339252)
  - [March 2004 artifact](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48193697337/artifacts/16232403555)
- Regression tests ran before data access: 59 tests passed on Python 3.11 and 3.12 in the subsequent PR CI run [#48193589067](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48193589067).
- Downloader: Dukascopy XAUUSD M1, Bid/Ask, UTC, flats included. Each CSV passed the downloader's structural validation. This does **not** certify the modeled session calendar.

## Results — May 2003

Both sides had 27,757 rows. Bid and Ask row counts match, but timestamp-by-timestamp alignment was not certified by the diagnostic.

| Metric | Bid | Ask |
|---|---:|---:|
| Source bytes | 1,373,911 | 1,373,516 |
| SHA-256 | `21e04de50b8f63ca6bb4005839ef9f0ead339a33d3641f955993d0ab673f3de3` | `23333125f882c043fd874f6ba28139ba586023ed7fbc53ac10ca4f4d0337af06` |
| Rows | 27,757 | 27,757 |
| Expected open minutes under current model | 27,240 | 27,240 |
| Observed expected-open minutes | 26,557 | 26,557 |
| Missing expected-open minutes | 683 | 683 |
| Missing runs | 21 | 21 |
| Out-of-session rows | 1,200 | 1,200 |
| Flat, zero-volume out-of-session rows | 1,111 | 1,111 |
| Active out-of-session rows | 89 | 89 |

**Modeled-session coverage:** 97.4927% on both sides. The strict archive builder rejected the month because coverage is below its 99.5% threshold. No Release was created.

Largest missing expected-open intervals (same for Bid and Ask):

| UTC interval | Missing minutes |
|---|---:|
| 2003-05-11 22:00 → 2003-05-12 00:00 | 120 |
| 2003-05-18 22:00 → 2003-05-19 00:00 | 120 |
| 2003-05-25 22:00 → 2003-05-26 00:00 | 120 |
| 2003-05-23 19:36 → 21:00 | 84 |
| 2003-05-09 19:53 → 21:00 | 67 |
| 2003-05-16 20:00 → 21:00 | 60 |
| 2003-05-27 23:40 → 2003-05-28 00:00 | 20 |
| 2003-05-29 23:40 → 2003-05-30 00:00 | 20 |
| 2003-05-07 23:41 → 2003-05-08 00:00 | 19 |

Of the 89 active rows outside the modeled session, 79 occurred during 17:00–17:59 New York time and 10 during 14:00–14:59 New York time on May 26. The latter date was within the current model's Memorial Day closure window. These are observed data facts, not proof of the actual historical exchange schedule.

## Results — March 2004

Both sides had 38,372 rows. Bid and Ask row counts match, but timestamp-by-timestamp alignment was not certified by the diagnostic.

| Metric | Bid | Ask |
|---|---:|---:|
| Source bytes | 1,945,396 | 1,945,439 |
| SHA-256 | `8573fd6aabcf590c83d25b1d94bb066e4b257120c403e37d7a67551ffd652181` | `1344b254606ef28ddf7d8a941c6fcc2375be36fa157eefaff7a6c1da8ff39acc` |
| Rows | 38,372 | 38,372 |
| Expected open minutes under current model | 31,740 | 31,740 |
| Observed expected-open minutes | 31,712 | 31,712 |
| Missing expected-open minutes | 28 | 28 |
| Missing runs | 4 | 4 |
| Out-of-session rows | 6,660 | 6,660 |
| Flat, zero-volume out-of-session rows | 6,584 | 6,584 |
| Active out-of-session rows | 76 | 76 |

**Modeled-session coverage:** 99.9118% on both sides. The strict archive builder rejected the month because the longest missing expected-session run is 16 minutes, exceeding its 10-minute limit. No Release was created.

All four missing expected-open intervals (same for Bid and Ask):

| UTC interval | Missing minutes |
|---|---:|
| 2004-03-26 21:44 → 22:00 | 16 |
| 2004-03-05 21:52 → 22:00 | 8 |
| 2004-03-12 21:58 → 22:00 | 2 |
| 2004-03-19 21:58 → 22:00 | 2 |

All 76 active out-of-session rows occurred during 17:00–17:59 New York time. The 16-minute missing run occurred immediately before 17:00 New York time on March 26.

## Interpretation and constraints

1. The current modeled 17:00–18:00 New York daily break conflicts with active, non-flat, positive-volume bars observed in that hour in **both** historical samples: 79 rows in May 2003 and 76 in March 2004. This is evidence that the present calendar may not describe these historical periods accurately; it is not sufficient by itself to define a replacement calendar.
2. May 2003 also contains 10 active rows during the model's May 26 holiday closure, and three Sunday-open gaps of 120 minutes each. These require separate historical-calendar investigation.
3. March 2004 has only 28 missing expected-open minutes, but one contiguous 16-minute gap exceeds the current strict limit.
4. The diagnostic only confirms equal Bid/Ask row counts. It does **not** prove timestamp alignment. The package validator stopped at the per-side session checks before reaching its Bid/Ask alignment check.
5. The raw CSVs existed only on the ephemeral GitHub Actions runners and were not uploaded as artifacts or Releases. The retained artifacts contain diagnostic JSON only. No raw archive was published because neither month passed strict QC.
6. No raw data, QC thresholds, session-calendar rules, or `main` branch files were changed by this audit.

**Next safe step:** validate the historical trading schedule independently (including the daily break, Sunday open, Friday close, and US-holiday treatment) before changing `market_sessions.py` or relaxing any QC gate. After that decision is supported and tested, the two approved source windows may need one controlled re-extraction for durable, checksum-verified Release publication.


## Independent source check (historical applicability remains unresolved)

The discrepancy was checked against published Dukascopy and downloader documentation:

- Dukascopy's company-news archive states that Gold (XAU/USD) was launched for **Live trading accounts on 2011-04-08**. The same notice lists summer hours as Sunday 22:00 GMT to Friday 21:00 GMT, with a daily settlement interruption from 21:00 to 22:00 GMT. This is a post-sample statement; it does not establish the 2003 or 2004 schedule. See [Dukascopy company news, 2011-04-08](https://www.dukascopy.com/swiss/english/about/ournews/news-194921).
- Dukascopy's current JForex manual lists XAU trading hours as 18:00–17:00 in `America/New_York`, which implies the daily 17:00–18:00 New York break used by the current model. The page also carries a general disclaimer that information may be incomplete or outdated. See [Dukascopy Trading Sessions](https://wiki.dukascopy.com/en/manuals/jforex4-desktop/trading-sessions/).
- The Dukascopy historical-data export page warns clients about changes in regular trading hours and directs them to its Trading Breaks Calendar. This confirms schedules can change, but does not provide a dated 2003/2004 XAU schedule. See [Dukascopy Historical Data Export](https://www.dukascopy.com/swiss/english/marketwatch/historical/).
- The `dukascopy-node` CLI reference says `-utc` shifts the requested range while output timestamps remain UTC; its output-format documentation defines candle timestamps as Unix epoch milliseconds in UTC. Therefore the observed 17:00–18:00 New York bars are not explained by the CLI intentionally formatting timestamps in New York time. See [CLI reference](https://www.dukascopy-node.app/config/cli) and [output formats](https://www.dukascopy-node.app/output-formats).

**Conclusion:** the official material available in this check supports the *later/current* 17:00–18:00 New York settlement break, but does not establish that it applied to the 2003–2004 archive. The 2011 live-trading launch notice also means the historical archive's pre-2011 provenance and market-session definition need clarification. Do not treat either the current calendar or a shifted calendar as historically proven. Request a dated 2003/2004 schedule or a provider explanation before changing session rules.


A further source strengthens the provenance question: a Dukascopy-hosted January 2011 e-FOREX article titled **“Dukascopy offers Spot Gold”** says Dukascopy announced gold trading starting January 2011, as a new instrument complementing its 32 currency pairs. This is a magazine article hosted on Dukascopy's site rather than a dated 2003/2004 product specification, so it still does not prove what the pre-2011 archive represents. It does make it unsafe to assume the 2003–2004 M1 series was contemporaneous Dukascopy live XAU/USD trading. See [e-FOREX, January 2011, page 151](https://www.dukascopy.com/media-storage/10000000211/o/#page=2).

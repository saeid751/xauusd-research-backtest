# Ten-year XAUUSD extraction — first-run audit findings

Date: 2026-12-09
Working range: 2016-12-01 inclusive to 2026-12-01 exclusive (120 calendar months)
Reference run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/48330891834
Corrected-calendar run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/48331696042

## Evidence-backed findings

| Month | Finding | Decision |
|---|---|---|
| 2016-12 | Bid and Ask each lack 60 expected minutes at 2016-12-25 23:00–23:59 UTC (Sunday opening hour). | FAIL; retain as a real source gap unless an official instrument-specific notice proves otherwise. |
| 2017-01 | Bid and Ask each lack 60 expected minutes at 2017-01-01 23:00–23:59 UTC (Sunday opening hour). | FAIL; do not silently relabel as a holiday closure. |
| 2017-02 | Monthly source QC passed in the first audit; Release publication failed with HTTP 403. | Reuse downloaded data only if it was durably stored; otherwise re-extract only after write permission is fixed. |
| 2017-03 | Monthly source QC passed in the first audit; Release publication failed with HTTP 403. | Same as 2017-02. |
| 2017-04 | 1,380 expected-session minutes were absent from 2017-04-13 22:00 UTC through 2017-04-14 20:59 UTC; this is the Good Friday bullion closure. Two additional minute timestamps were also in that closed interval. | Calendar fix added: Good Friday closes from Thursday 18:00 New York through Sunday 18:00 New York. Regression tests added. |
| 2017-06 | One missing expected minute at 2017-06-23 20:59 UTC; no invalid out-of-session rows. | Within the monthly QC tolerance (one missing minute); still requires successful Release publication. |
| 2017-07 | One non-flat, positive-volume out-of-session bar at 2017-07-04 17:00 UTC / 13:00 New York; one missing expected minute at 2017-07-07 20:59 UTC. | FAIL pending exact session-boundary interpretation; do not suppress the bar or weaken QC. |

## Calendar source and corrections

The official Dukascopy Trading Breaks API was retrieved using the key embedded in its official calendar page. The XAU/USD instrument ID is `2482`. The repository now stores 87 instrument-specific break intervals covering 2018-07-04 through 2026-11-30 in `data/calendar/dukascopy_xauusd_breaks_2016-12_2026-11.json`. This coverage supersedes the generic US-holiday proxy for dates inside the provider coverage; it does not claim coverage for 2016-2017 or 2018 H1.

The Gregorian Easter computus was corrected and regression-tested for 2017, 2018 and 2019. A manual 2017 Thanksgiving early-close interval was added from Dukascopy's official notice. Columbus Day and Veterans Day were removed from the generic XAUUSD holiday proxy because the instrument-specific schedule/data show regular Gold trading on those dates.

Dukascopy's 2017 Easter notice explicitly lists Gold & Silver as closed on Friday 14 April 2017:
https://www.dukascopy.com/europe/english/about/ournews/easter-weekend-market-closures-dbl200763

The 2017 US Independence Day notice says Gold & Silver trading stops at 17:00 GMT on 4 July:
https://www.dukascopy.com/swiss/english/about/ournews/holiday-on-4-july-in-the-us/

Dukascopy's candle documentation says historical candle timestamps mark candle start times:
https://www.dukascopy-node.app/quick-start

The 2017-07 bar stamped exactly 17:00 UTC therefore remains an unresolved boundary conflict between the notice and the returned OHLCV record. It is not accepted as a valid in-session bar until that conflict is resolved from the raw feed/session semantics.

## Release write permission

The first run produced `HTTP 403: Resource not accessible by integration` while creating Releases, even though the workflow requested `contents: write`. The corrected run explicitly sets job-level `contents: write` and uses `secrets.GITHUB_TOKEN`. If it still fails, the repository's Actions workflow-token policy must be changed to Read and write permissions, or Freebuff must publish using its authorized GitHub app. No Release or existing raw file is overwritten.

## Certification rule

Only a month with exact Bid/Ask coverage, accepted session calendar, OHLC validity, nonnegative spread, and a published/re-downloaded checksum-verified immutable Release is marked complete. A failed month remains visible and blocks certification of the full ten-year set. No blanket gap tolerance or synthetic candles are permitted.

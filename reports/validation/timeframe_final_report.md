# Timeframe Validation Final Report

- Task: Build and validate M5/M15/H1/H4/D1/W1 for BID and ASK from M1 for all 283 complete months (2003-05 through 2026-11).
- Source: data/output/xauusd_all/ (flat M1 archive, immutable).
- Output: data/processed/xauusd_timeframes/ (3396 files).
- Validation status: PASS.
- Passed: 3396 / 3396; Failed: 0.
- M1 checks: 566 files; SHA mismatches: 0; row mismatches: 0; invalid: 0; duplicates: 0; non-monotonic: 0.

## Conventions

### Derived timeframe bar construction (M5/M15/H1/H4/D1)
- Timestamp: floor of M1 timestamp to step (e.g., for M5: ts - (ts % 300000)).
- Open: first M1 tick open in the bucket.
- High: max M1 high in the bucket.
- Low: min M1 low in the bucket.
- Close: last M1 tick close in the bucket.
- Volume: sum of M1 volumes in the bucket EXCLUDING the first tick volume.
- input_rows: number of M1 ticks in the bucket EXCLUDING the first tick (i.e., N-1).
- ts_first: timestamp of first M1 tick in the bucket.
- ts_last: timestamp of last M1 tick in the bucket.

### Weekly bar construction (W1)
- Week start: UTC Monday 00:00:00 of the week containing the timestamp (Monday-start weeks).
- Open/High/Low/Close: aggregated over all M1 ticks in the week (first tick open; max high; min low; last tick close).
- Volume: sum of all M1 volumes in the week (includes first tick).
- input_rows: total number of M1 ticks in the week (includes first tick).
- ts_first: timestamp of first M1 tick in the week.
- ts_last: timestamp of last M1 tick in the week.

### Incomplete bars
- A bar is partial (incomplete) when it contains exactly one M1 tick (input_rows=0 for M5/M15/H1/H4/D1, or input_rows=1 for W1).
- These occur at gaps in the M1 stream (e.g., market closures, data gaps) and are preserved; they are flagged but not treated as errors.
- Counts per month/side/timeframe: 32 months have incomplete bars; total incomplete bars = 148.

## Session / DST / Holiday handling
- Not applied in this pass: derived timeframes are resampled from raw UTC M1 only.
- DST/London/New York timezone and holiday/no-artificial-price rules are explicitly out of scope for the current UTC-resampled outputs; they would require a separate session-aware layer that does not alter raw M1.

## Per-month summary

| Month | Side | M5 | M15 | H1 | H4 | D1 | W1 | Notes |
|-------|------|----|-----|----|----|----|----|-------|
| 2003-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 6 partial |
| 2003-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 6 partial |
| 2003-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2003-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2003-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 7 partial |
| 2003-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 7 partial |
| 2003-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2003-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2004-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 4 partial; M15: 1 partial |
| 2004-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 4 partial; M15: 1 partial |
| 2004-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2004-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2004-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2004-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2004-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial |
| 2004-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial |
| 2004-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 2 partial; M15: 1 partial |
| 2004-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 2 partial; M15: 1 partial |
| 2004-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2004-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2004-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2004-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2004-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2004-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2004-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2004-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2004-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2004-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2004-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2004-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2004-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2004-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2005-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2005-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 3 partial |
| 2005-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 4 partial |
| 2005-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 4 partial |
| 2005-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 5 partial; M15: 1 partial |
| 2005-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 5 partial; M15: 1 partial |
| 2005-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2005-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2005-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2005-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2005-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2005-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2005-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2006-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2006-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2006-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2006-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2006-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2006-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2007-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2007-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2007-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2007-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2007-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2008-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2009-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2010-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2011-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2012-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2013-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial; H1: 1 partial |
| 2014-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial; H1: 1 partial |
| 2014-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2014-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial; H1: 1 partial |
| 2015-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial; H1: 1 partial |
| 2015-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2015-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial |
| 2015-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial |
| 2015-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial |
| 2015-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial; M15: 1 partial |
| 2016-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2016-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2017-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2018-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2019-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2019-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2019-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2020-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2021-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2022-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2023-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2024-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS | M5: 1 partial |
| 2024-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2024-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-12 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2025-12 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-01 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-01 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-02 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-02 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-03 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-03 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-04 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-04 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-05 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-05 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-06 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-06 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-07 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-07 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-08 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-08 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-09 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-09 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-10 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-10 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-11 | BID | PASS | PASS | PASS | PASS | PASS | PASS |  |
| 2026-11 | ASK | PASS | PASS | PASS | PASS | PASS | PASS |  |

## Failures

No failures. All timeframe files pass validation.

## SHA256 list (timeframe outputs)

- data/processed/xauusd_timeframes/BID_2003-05_M5.csv  3be0d5db08c83ede103d15df3451f67e3557081bd7404801b94f9191066420fe  rows=5559  pass=True
- data/processed/xauusd_timeframes/BID_2003-05_M15.csv  cb901a9fc7348daf98fb3b93deeaf117635f9fe8761bf94af0913e392cba73ac  rows=1856  pass=True
- data/processed/xauusd_timeframes/BID_2003-05_H1.csv  a643c2d0d7396e6f4fc3644ee489aacbe8dd99b7e1104e9556c2fa9872332c03  rows=465  pass=True
- data/processed/xauusd_timeframes/BID_2003-05_H4.csv  9a782aa04dd2d1b3153a818e0c28442620ea932b0850de9ce9abc591d82fe7a4  rows=117  pass=True
- data/processed/xauusd_timeframes/BID_2003-05_D1.csv  ad9734a0c25565495401f29b5f3333705c298bcefac985ecd28b607d191f6f4c  rows=20  pass=True
- data/processed/xauusd_timeframes/BID_2003-05_W1.csv  21cba4780a70f36725422abd5febcfd9d07fe2ea5ea398401183c1681bc81b97  rows=4  pass=True
- data/processed/xauusd_timeframes/ASK_2003-05_M5.csv  d6cb125e54ae67d2d995a33db46f9c09979266ea97479957039d1667d4fdcf13  rows=5559  pass=True
- data/processed/xauusd_timeframes/ASK_2003-05_M15.csv  6fc2f611ee9f3ec7f045e6a572f27c406fcde9e474dbc8956ff6aecd35a07d02  rows=1856  pass=True
- data/processed/xauusd_timeframes/ASK_2003-05_H1.csv  64b740a7dfa2a5486ea5b389ee55b39b04cfa4e81e73d3b6caa457ced565d794  rows=465  pass=True
- data/processed/xauusd_timeframes/ASK_2003-05_H4.csv  378b58686d7c918837d274ff783efd03ac80f05207e753b5f9a6b5e63bf7fde7  rows=117  pass=True
- data/processed/xauusd_timeframes/ASK_2003-05_D1.csv  9fe08bb0972a5c14790dd050e2f4165b8d5fe8893d3ae6ca0cc6d9998b34fb54  rows=20  pass=True
- data/processed/xauusd_timeframes/ASK_2003-05_W1.csv  b281294808e3bdea2939f37a1a07e796c03b67a65e1fe6b59950ead86252b33f  rows=4  pass=True
- data/processed/xauusd_timeframes/BID_2003-06_M5.csv  02a98776dfdee78b8288efc54e3c0a0150b9ca8c8bdad04ba84e5288f05deb27  rows=6157  pass=True
- data/processed/xauusd_timeframes/BID_2003-06_M15.csv  2b1852c0a512efef6a959147fd9b39e353abde8cc0389bb4d476287550084884  rows=2056  pass=True
- data/processed/xauusd_timeframes/BID_2003-06_H1.csv  45be9429cc1c5f5833ba1d0613a3813f5720ec0c3593421527c18dcff34b9e1b  rows=514  pass=True
- data/processed/xauusd_timeframes/BID_2003-06_H4.csv  e811fa67b01374102e3a60ebc5ef330d2aa95a420f909e60c3ce94339913095c  rows=130  pass=True
- data/processed/xauusd_timeframes/BID_2003-06_D1.csv  3c0df26a8c28be74039c2a92b8c9ec7e1470fbc738daae1494195df97133b1b1  rows=22  pass=True
- data/processed/xauusd_timeframes/BID_2003-06_W1.csv  9b3c95e2e8709ede7d750ab184b12ad2f9d8a3b73c5044678420fdf3f3edd712  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2003-06_M5.csv  2893a341cd31778c27375342653b2f4ca719d70484b3961a5ea46895972babaa  rows=6157  pass=True
- data/processed/xauusd_timeframes/ASK_2003-06_M15.csv  3b43768ac24d2ce5106e436d60b35979ea85d0eb4f371ae43f928d31e7dfd5fa  rows=2056  pass=True
- data/processed/xauusd_timeframes/ASK_2003-06_H1.csv  eeac8802c6d017f39a3e96791cb1ab2182cfe2758dd458a9207febcd817afc03  rows=514  pass=True
- data/processed/xauusd_timeframes/ASK_2003-06_H4.csv  8318350c51ed84871e5e186ab47b49ba4aac5159375063cec1492a1f001d85fb  rows=130  pass=True
- data/processed/xauusd_timeframes/ASK_2003-06_D1.csv  fc1410107dca609a7d5b4db8b10aca1b1830b5cd04dc51c8db0fd0c258e8da03  rows=22  pass=True
- data/processed/xauusd_timeframes/ASK_2003-06_W1.csv  518b6089fc881b1f34731dfe5a1b5daffbe03098c07f32d820ca751d0f97dffe  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2003-07_M5.csv  266631b369d41a8b743999364a5e104403c9345a2194f0244b780bded4708ccb  rows=6983  pass=True
- data/processed/xauusd_timeframes/BID_2003-07_M15.csv  fe46cb52bc7edd80259780665f68e08a072c2042190d0d0289011ab685892fea  rows=2334  pass=True
- data/processed/xauusd_timeframes/BID_2003-07_H1.csv  9c81890909c92a3a93e98c8b7435c9cfd567d6089446b718c9a970bd6c0f68cd  rows=584  pass=True
- data/processed/xauusd_timeframes/BID_2003-07_H4.csv  f1bd67991ff6c79619db75bbe00285a49a0a8e83d2ecea330d510ae54ea52df5  rows=146  pass=True
- data/processed/xauusd_timeframes/BID_2003-07_D1.csv  cf57183dc1c50b5775646467ddea735646ecdff8abbf8d0e27430b3c05893081  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2003-07_W1.csv  8f01f4a15d10db01c699b81ab8f93b7bd8c852a54fcb80fd346f49e8d25db0f5  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2003-07_M5.csv  e9ec65bedcc5b386b4775d545a7bfe821f2c721048c26e84a6e00831d9ae5ac8  rows=6983  pass=True
- data/processed/xauusd_timeframes/ASK_2003-07_M15.csv  24d46d702432332d2d7c511b8a15c140a8c0156d698aa36835ba551e878b64c0  rows=2334  pass=True
- data/processed/xauusd_timeframes/ASK_2003-07_H1.csv  903d73769cd5bb390c9570fb351b11a026ce10d5b5c007db178070cab3be079c  rows=584  pass=True
- data/processed/xauusd_timeframes/ASK_2003-07_H4.csv  ddf3bb007233e0ea691c7b488e7996d6428edb74418d35da3ccc9768dfcbcb71  rows=146  pass=True
- data/processed/xauusd_timeframes/ASK_2003-07_D1.csv  fccf6a5ad9fcda178069473b244eb62e5e132bc84712329f270f83febc034cfb  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2003-07_W1.csv  9e6b865c26eaf119304cbd6bc2be4698fb7c27618c78950c5ec497b241042e0e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2003-08_M5.csv  2ffcd78fdddfcd47aab75ca77016d88de861902786c4e2ae7788789ac4d13e8a  rows=7188  pass=True
- data/processed/xauusd_timeframes/BID_2003-08_M15.csv  acf5f31dd4e662ce4cff1374751b23bf51fe6b534a2bf9d2af7b14d1d4f6cca1  rows=2397  pass=True
- data/processed/xauusd_timeframes/BID_2003-08_H1.csv  c7afcc2c98336d21352c85722e3ee75420b03bc5c16ad2089256f959d2c5075c  rows=601  pass=True
- data/processed/xauusd_timeframes/BID_2003-08_H4.csv  7b16f064de81f50814e2602dcd79dca95a95dd8faa221289dc0a4796eac954e3  rows=154  pass=True
- data/processed/xauusd_timeframes/BID_2003-08_D1.csv  9d637b897f5c83b123d68461e93dff930c6de069b94616bbe4e1747c4d392cb9  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2003-08_W1.csv  3dfbd5eaf37c6dc5eb3d2386b8b9b7b3e5fd54f969fe2fa927516d3c7d2e93d2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2003-08_M5.csv  d60ecd6bc72941149795c5a7772047bfd4ef90a505188ed5aa9e581d697821e2  rows=7188  pass=True
- data/processed/xauusd_timeframes/ASK_2003-08_M15.csv  6b9d20cac47bf774933e604c0c9443efb883ae4e66918ac6b92f986754438b87  rows=2397  pass=True
- data/processed/xauusd_timeframes/ASK_2003-08_H1.csv  6f08e3ef58d1b87b98c8d2d7cdf84de53af032dfd9fed86e57ac1c0a628e8436  rows=601  pass=True
- data/processed/xauusd_timeframes/ASK_2003-08_H4.csv  98304fbded7df923f263391d7ddd40cd84290a75391549afceeb3a219f557764  rows=154  pass=True
- data/processed/xauusd_timeframes/ASK_2003-08_D1.csv  f3138c946eec15eae8886295a842ec992f904d7650095d76a75af2f9c0897e89  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2003-08_W1.csv  d9be5a63edda372a5ed5e88ff2a4f00c40da4fde57cd32acc50fd02738f21d9c  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2003-09_M5.csv  f2f1371f54be45396ed6f0298424f15e65eede39127e5232e68cabee0839aa5c  rows=7340  pass=True
- data/processed/xauusd_timeframes/BID_2003-09_M15.csv  ee0e6910b0fe8368c1338b198280f4cfc086292cf35bb6376d8457c4084002b0  rows=2447  pass=True
- data/processed/xauusd_timeframes/BID_2003-09_H1.csv  14034c0caa83e059835e1411f87c55a65fbfb70b2eae6ccc165c4f4adeee8c66  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2003-09_H4.csv  74fb8ee0b6d2702d8078241abfec96717d2782f818090c6a45980940c98db318  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2003-09_D1.csv  0ceac31fd8fd5ad138556cfeb396e307c4041b93457f46ad2342676435b6ad15  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2003-09_W1.csv  626c47c4024e15fcf4a66aa401159254c6ad69fa241ec17af5c2d10aaa5ce92e  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2003-09_M5.csv  4224589e3a1ffda87d70c809f30a320154e00d362406cd6d5d93ac781772ee94  rows=7340  pass=True
- data/processed/xauusd_timeframes/ASK_2003-09_M15.csv  32a50111cf74ce4bd895a46695adbbdb6e57b459e7617315031bac9104119efc  rows=2447  pass=True
- data/processed/xauusd_timeframes/ASK_2003-09_H1.csv  7e17c0ff7ce0e936ee3a4b1625bef2f4c9ad1c3c392e0de04ae4e2195f898c43  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2003-09_H4.csv  d8d58f230d74e8617e5fc65cf2d0513b261a4c5aa55fd9ac96967c46640981f2  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2003-09_D1.csv  b21dc803b34470e9f84741d2683f1211335de35ba77049fa5afac82964eb32c4  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2003-09_W1.csv  6e117f1f5d1ce062a17545b00094c569fbd73cd3442a2145c96bb6564f8c7c74  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2003-10_M5.csv  5e7a482846fdccfb023763dfbbc02981330bf4bc53beede3d16bc02db2669bf0  rows=7597  pass=True
- data/processed/xauusd_timeframes/BID_2003-10_M15.csv  d5a16d93ab3138379db206de5993164240abf68bd256ed1cf48d61ef835e74b8  rows=2533  pass=True
- data/processed/xauusd_timeframes/BID_2003-10_H1.csv  829ba0b9b97a5e4de8050bf65b1df0f85e813ae3fc37b50247e1b6314631c0bb  rows=634  pass=True
- data/processed/xauusd_timeframes/BID_2003-10_H4.csv  1196219801a0e99ca15b16811b798d20dbd3f0a0feb21d6ff1712c736146f95c  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2003-10_D1.csv  fe19d46eb686407fbb4641b9be397c64d5cd08ca71b739bf998aa03ecf1dde58  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2003-10_W1.csv  e4005c26cf8826ac5c43240ddcdac83908d03cde138c12a4de5e7740c61d9ecc  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2003-10_M5.csv  e725e46ebbef7912b4530ede2a44f08f901dd474f0bfe9f52283949ec6420002  rows=7597  pass=True
- data/processed/xauusd_timeframes/ASK_2003-10_M15.csv  6c07c688f4af14df0067549c98e11385405f32c72ddd2bc542f7f0e50394c6ae  rows=2533  pass=True
- data/processed/xauusd_timeframes/ASK_2003-10_H1.csv  fbd8cd5252f8d8029837ffbdb637425c0ca9fcfa6403b8d36e1373c49fd26fa9  rows=634  pass=True
- data/processed/xauusd_timeframes/ASK_2003-10_H4.csv  f65e72de8038c743279ac1286654c0465781c58805a77b30474a720a8cd70202  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2003-10_D1.csv  3f36e88887fd12125540fc69c8433743c5ce586412e0ec49a9827ac0ef3b9a87  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2003-10_W1.csv  f951987fa2f2fe9aeb3b2f76dadd0bf378acc5cccc21ae97d75ded22dce8a459  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2003-11_M5.csv  fe7ea5f56501fe7bfaeb60f6a9943099b438748102c593888ec9c2dfa008b27d  rows=7099  pass=True
- data/processed/xauusd_timeframes/BID_2003-11_M15.csv  a624f85a5a669b6de968b3d38416175e1f69c5a3fafc579131ce513c40db2a6c  rows=2367  pass=True
- data/processed/xauusd_timeframes/BID_2003-11_H1.csv  8a89c55292923ea4514b00013edbed3221b85100cc112b53977b857ef61e75a4  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2003-11_H4.csv  d4fc00dee704c69f237051c8a73aa1ef949a4e1632ccae4d30803222f70474d4  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2003-11_D1.csv  8f789446146e22dab6541c87df444ff513f5ad6e04894d32eafbc57d8fcb6783  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2003-11_W1.csv  0154f1aa033be78ffb604f8ae49a53df3634ad0930c1262a97113187efced874  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2003-11_M5.csv  2b50f838e756d76468ce2773771e6b95174937e409cd798c2cfbe0c196be6bd9  rows=7099  pass=True
- data/processed/xauusd_timeframes/ASK_2003-11_M15.csv  20c67f17def3f0d18fee49b57a82b737537c55e8b6f7af108fd30c9395f64b87  rows=2367  pass=True
- data/processed/xauusd_timeframes/ASK_2003-11_H1.csv  0e897ec9618de25b7e12a3445ac26091f6bb1877b070fcf68a6f3b3de2765475  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2003-11_H4.csv  4fe227ce9ae8696b494a74deb2277c32f8045cdf572116a6b290c08e7d5069cd  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2003-11_D1.csv  3502c73990cbf404452e0fe61f129ad6390d23e970d791708ecac9afdf09c3db  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2003-11_W1.csv  1f4eee854cbc503eb72ed93f1c39fb0a4383d093a5f604486d7a3ace6f477e11  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2003-12_M5.csv  068963fbcc4ce01dbf04774774fae25977d1b5e65c65bc5161e667d248c1f45a  rows=7663  pass=True
- data/processed/xauusd_timeframes/BID_2003-12_M15.csv  6e477569607e7b03018610e2a7d02cfada5ea98d5525ba0c4f05e7fcdefa99d2  rows=2558  pass=True
- data/processed/xauusd_timeframes/BID_2003-12_H1.csv  406cd08a13222cbd1c6c96d11535116ff1bc3de5a0e17daadd0b9df3000dda69  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2003-12_H4.csv  9adcea4409af229a4ffd1657c6e9d1f90a81f77cee0149ff356de35a48bd63c3  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2003-12_D1.csv  415aebc307a9dd887e1675ee43d6c632f9c397fa68e04961d8e496e52b595e65  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2003-12_W1.csv  2a63ea10ae40622502d9a16918f02d08b92fbbf04a57d72520a59dce66dacdb0  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2003-12_M5.csv  fbbc719fcd68d1c0177b23d7a4083081c7f528e668f11fa8af108dff68834490  rows=7663  pass=True
- data/processed/xauusd_timeframes/ASK_2003-12_M15.csv  8fd1ae9b7870d2d0075f3ca3891ceb3720387955cd3f84537527faee64345d61  rows=2558  pass=True
- data/processed/xauusd_timeframes/ASK_2003-12_H1.csv  34f1a44a6d61bf324f63d002d01898bbf16c0d285789faa4cf222447d87d9dc3  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2003-12_H4.csv  bb7e2768710b69e6af6efdb13782d344e54f76a9de0a5a708046fdc29c0373ab  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2003-12_D1.csv  59f114d399ab32e905644ed5bebcc66b8686a71cf1c17cbbe602972d6700cdf5  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2003-12_W1.csv  e7fd6b8c5f23b73d83144ab08cae543a9c5cd32669327f7e418b653df84a7c03  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-01_M5.csv  6cdcb6268d9df3188e001e9ff09a7494477cf859e66d1814483663eb0714e4e6  rows=7356  pass=True
- data/processed/xauusd_timeframes/BID_2004-01_M15.csv  11122a6b06fe50e86b7b14b59ac49064518175b93369941f236955d57b74c445  rows=2455  pass=True
- data/processed/xauusd_timeframes/BID_2004-01_H1.csv  68efc93118a44386d389e6321dc68c2609fe3bdb634d90f0d11d43798776806b  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2004-01_H4.csv  ad92a3297a2cd07af2e0bf3924df4b70bc77a579731c41a3bac560a057cd160a  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2004-01_D1.csv  1943791eb6e750f3a6f5595720aa843de598cfdfef05b9fd858229e01b3408a3  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-01_W1.csv  0e50c1fb0da238566cc0b2566b5493ca39bce594558903ac7955f0854cc4ee5f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-01_M5.csv  135ce04aa70405292c2dfa80f22414ffc19f947a0a90a4c0373c19f7f003132d  rows=7356  pass=True
- data/processed/xauusd_timeframes/ASK_2004-01_M15.csv  34d9d2675a459ba8024cba548e465d043f802772494f24924da72a7c6627ee23  rows=2455  pass=True
- data/processed/xauusd_timeframes/ASK_2004-01_H1.csv  9173e11468a22227c0dd9e6fc0ef398377cb9c6bb4da45938fa54ee620fa7d2f  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2004-01_H4.csv  09e15b023f40e6de71226927851e1e207abefa166de8343e3eb504418638d6f3  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2004-01_D1.csv  b63f060bc43a006964b9fd21adc712bcd2f7d76426a4e23130b0efbe4851658a  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-01_W1.csv  a2e652374f66781ade3150b139ec5ea4ca8a5add6c0b3176dcf7915258dc195f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-02_M5.csv  0edc9d2f6ca12d7027e4382dea3917cc92294c2688ce40ed2ca9023d3c5157d4  rows=7095  pass=True
- data/processed/xauusd_timeframes/BID_2004-02_M15.csv  82a64860a61d86ced859fd4a3773a36e824d1e4a395fdb149c78ac03647c2d74  rows=2366  pass=True
- data/processed/xauusd_timeframes/BID_2004-02_H1.csv  65f65000ce89c35fa5b57de4b9864997efc06a0c67f516926d49bc95db7700a9  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2004-02_H4.csv  b645454e25ad9d63e88c6cbaaeb454ee1238bcab83e376b61ed469aed8264f10  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2004-02_D1.csv  e55b968f632506f027a86160473725cc9ba9f827c339ea3ef38812184646eba6  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2004-02_W1.csv  dba9078be54ad29adf11b2b73c0e73e0fa737475bf0ce75df85b378711417aa7  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-02_M5.csv  9e0c8d51873d2d0658c6a078d7720060cc021e2f744c27271a13b1602c403dbc  rows=7095  pass=True
- data/processed/xauusd_timeframes/ASK_2004-02_M15.csv  1d7b1c9aa34473139e0f2192d36ecc473c31a1bbbeb9184129b0636247dbe033  rows=2366  pass=True
- data/processed/xauusd_timeframes/ASK_2004-02_H1.csv  4c94fe66abde2281e6c3cfc44588be83a8c222f02da9dbf50fcdc4f6b5bb0d35  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2004-02_H4.csv  0f97cf48ed1ea7c1b082c5f66be5de96825b2a823234cf31da04d2bf136eaba6  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2004-02_D1.csv  0e750380f29fbc4f1bfd730da7eaeba31e2ad1e42293dfb007eb9ba64f8764f1  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2004-02_W1.csv  40638f9918edbde61b2f379e7373dbd05adf9efaabf8651eec7e6b697746247d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-03_M5.csv  b5490ab2a02a3c72f1a0e446cb2316bbbe3819294bccafce1bb4e18e4eeb33ea  rows=7676  pass=True
- data/processed/xauusd_timeframes/BID_2004-03_M15.csv  d52ea4125a15b10a3d17831be635f638e12529cd1a2744aada381bcc6535391d  rows=2559  pass=True
- data/processed/xauusd_timeframes/BID_2004-03_H1.csv  bab6d8f66e2cea319811fdd8a654e1128dbaa762680aec2b0b352b12cece505d  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2004-03_H4.csv  a1898c8feccafbcf7044f0060308c00041d619e1fb6729433af7778a0773c057  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2004-03_D1.csv  c645578e5976fb290ef6eb9c15cccbc8d93373c42aa945212d8da6e630d1611d  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2004-03_W1.csv  76bfbc6dd75ad8d836821b6f084f4cba8dd985b07f443b02de26f6215464c1e2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-03_M5.csv  8686644bb291d834cd4f9aaa6842acef6c03941247618127854bc67e4c4b184f  rows=7676  pass=True
- data/processed/xauusd_timeframes/ASK_2004-03_M15.csv  da97d9d015b6fe20c227f2e4a41dd8b4e99263df9ea77bbecc5be6aec6136ca1  rows=2559  pass=True
- data/processed/xauusd_timeframes/ASK_2004-03_H1.csv  181ff7f106e89d518abbf237bb30810d55c88579bc67c832685551b974c814b0  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2004-03_H4.csv  d66bb2dd8d3eb5d9329904deb4fa02eab70945479d4a114b6d374dc5e252c452  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2004-03_D1.csv  e3d7ce403c01a60d98cbbe321eef1d92f89acc8b7f477206a75a9a4077caf36b  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2004-03_W1.csv  04a0bef1575a7c92c6780363d8fe4badf1797a3d986d3ce1d7e7bd4155cffa65  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-04_M5.csv  31ab7d69699b9b49c41118cb70afcd430288ee9a634277ef840873c19a7aa189  rows=7309  pass=True
- data/processed/xauusd_timeframes/BID_2004-04_M15.csv  0a4cc5c03f695715c63218405676cd44b4fbce739e8efc1066acadd79ea4c918  rows=2439  pass=True
- data/processed/xauusd_timeframes/BID_2004-04_H1.csv  15333ddd70b463a97a59b9dbdcfd96a1291dd98fe4c2289a61fed3cc5189c3b0  rows=610  pass=True
- data/processed/xauusd_timeframes/BID_2004-04_H4.csv  3be5135bd2273e76d507ccc0a5ebb052d97f7ddf2eb48406ebf6d764d12fa8b9  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2004-04_D1.csv  7709e8379648c7f1a7ed33f115e83d89b8bcc0cbee1f1d0d06e4eff44534bdaf  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-04_W1.csv  e50dac1e5e9eeb3e9d6b97fc6739bf4d55dfc648c0aca4a3d3eaec4f882c59b1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-04_M5.csv  45e271c18b52d0aec4614f5cd228fbd614377e58a1c915fcee5887aca82dc925  rows=7309  pass=True
- data/processed/xauusd_timeframes/ASK_2004-04_M15.csv  6245d5eb461feba6ed8d46202906d852662ca1bd623b73820848fee6f43ce4ca  rows=2439  pass=True
- data/processed/xauusd_timeframes/ASK_2004-04_H1.csv  9ff3927153a06c9c9e71dc802e025074d4f92f6ef63d9b1a126bd42211b18439  rows=610  pass=True
- data/processed/xauusd_timeframes/ASK_2004-04_H4.csv  4d77830980498fda129f6b32b4ac2cf7e11ce6f9be06a688bf01b6bd06440937  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2004-04_D1.csv  a7f35aeef52b452def0146484e28614ebb6e654af51c2db9317e86cb98e09598  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-04_W1.csv  ff7cb6c0eb2bec7655ff5ea0d3186be806b33299fd09f1e686aacd520dfb2cf0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-05_M5.csv  ca0bfeb9abbd74e47a2c9044e128e389923ee8923595c0bd4ad90314efaf2465  rows=7336  pass=True
- data/processed/xauusd_timeframes/BID_2004-05_M15.csv  6120068b549ce1e0c35b007fe9145f7fcf2136d688d7ed562f089d1aae60c831  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2004-05_H1.csv  b4ee2abc780e8094fcead24bd16ea50d01f1811cc657bf73bb19d27415cff77e  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2004-05_H4.csv  253b00cc7c0c4e0390779f024a9ab0215fb21b6133c205458a2747d5213f1165  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2004-05_D1.csv  a5b236ce949acfed5420ffb7411c4fea5cb1e4dc8378711b97ed06833fcdee28  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-05_W1.csv  db5583f989556989eecc136ebbb41d5b5bf1c7d6d7a1e8c6ca6194a5c0e3b5c3  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2004-05_M5.csv  af44ff0b61588e48e399bd6cf4480561d85386b9273652dc3f8252fe6fb29c41  rows=7336  pass=True
- data/processed/xauusd_timeframes/ASK_2004-05_M15.csv  d104dee66ac78dc5e99f2de25f1e5cceb90187d059d79da4a959b5547dac7b52  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2004-05_H1.csv  f20493ed049bfc477afbd4b579c55d59ffc645542597f698dbf37e721d4840b2  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2004-05_H4.csv  a6b185beb4a5c839f8bde81580589311c38b7e4953ecd4e68d0bdaba2e998dc0  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2004-05_D1.csv  42c8d76f86bb6ce0beffd5a1a83bc988da51b3dc2b09efba171882cd3ae2b349  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-05_W1.csv  e41c5d0f0748879d7ca98772a5457d1be10c2e2b32a5278b07e65b9a61d46374  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2004-06_M5.csv  c2307d8b7fe7502348df9fe6bb3704e6e8607be9555ca3f2aeca93a62e60b16d  rows=7317  pass=True
- data/processed/xauusd_timeframes/BID_2004-06_M15.csv  3a15a6d74e395ca63fcc5829b2cb1e6418aa860cee5f689972a99e56f4c2ae0e  rows=2441  pass=True
- data/processed/xauusd_timeframes/BID_2004-06_H1.csv  812b8345ff7e748fff7c52172048512b972f1ddb8ce81a49a393a832c7d4f4c2  rows=611  pass=True
- data/processed/xauusd_timeframes/BID_2004-06_H4.csv  29d33c3fb3c68f244ba8396af16549f6e074ec1d5d8bd273d962725d99458b17  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2004-06_D1.csv  3052d49c59978ff910e91014dbbc3412f2f963560a1c1a6ffb91364201a49bdc  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-06_W1.csv  311dc1a8af3f367037833fa8f04fcd3115b33e067f73db9de558460362fd726d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-06_M5.csv  024820dcb14a75f91af6e149ef2cc8c3ec8e8b08315713b648005b1a24a8b6aa  rows=7317  pass=True
- data/processed/xauusd_timeframes/ASK_2004-06_M15.csv  282bdd29f2782fd7a13185870ab5cc5850b9bcf026f49a13e6314ab0a93aa68f  rows=2441  pass=True
- data/processed/xauusd_timeframes/ASK_2004-06_H1.csv  03d5cbc843d20e8a17e3b3e8abf2da29dd2c1e57c537a90978d6bd9685e411da  rows=611  pass=True
- data/processed/xauusd_timeframes/ASK_2004-06_H4.csv  56a9f1005a8b33f2d0e62a48ff974b9eff971cad69aeef9c55e27909546db4bf  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2004-06_D1.csv  197e3225d681276d3f9a74d3538bfe8ddf67293db86ea73b9399a12e8d9cb431  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-06_W1.csv  8819537a20b596ab03e9e17213eac61e1b98cb3a5a96989aec90dcc93fc7bc10  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-07_M5.csv  296aba7c0edaf11bee2b9edb6379e8c78c7a05e97e813b023f21e884d6ef3bb5  rows=7307  pass=True
- data/processed/xauusd_timeframes/BID_2004-07_M15.csv  8d7697e1389fa8101cb52a6c182c63bdb41f499b9fb02c85c0d006b5e430614f  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2004-07_H1.csv  f4b31c7fdaf52064dd605db5ed68d08c784becb243a2d3819996eb338263fad6  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2004-07_H4.csv  9df59724cb359d06690402c66dddc1eed8d2a1a4ee70384b4be5b38344b4f285  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2004-07_D1.csv  5c0f7a5b050792d213f9043b178ae5f0e95168808c02cebdd642a37ad939452d  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-07_W1.csv  a12d24b9cf384c74c7af7090d6a091484837e4ae3ccedfea5fdec097b1edaa35  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-07_M5.csv  5d6c0a67e1cd4c13a3e3ca304a8673283475da99c5cda1671da3b2931565e5d9  rows=7307  pass=True
- data/processed/xauusd_timeframes/ASK_2004-07_M15.csv  70447b1fe42af73f5ff6b67370450076228db9dca9397f6fccc4fcc511a64322  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2004-07_H1.csv  9084f7e388a7f13817efad0eec343be1f82a23aef0b2bfbb3fa587a92c8ec604  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2004-07_H4.csv  4c81ef7efa02b650e3c44b0043b745b237ad83cfb5e932e4909fac01c1f82444  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2004-07_D1.csv  498cf6aad27d0d0fe5ef07076dbee1a91b8e2765fda0887008bf99f193636735  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-07_W1.csv  f8bde8ff40fe9cdc4ceb3e548c47aaf09b70c2f42df19b423940dd0e3407533e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-08_M5.csv  f16ef29bd7dd413dbddcdcc295d0ee75ad96c85084a831e3122a8968840cfa65  rows=7631  pass=True
- data/processed/xauusd_timeframes/BID_2004-08_M15.csv  33a830ac23e144959e8995b5b4ec3b68aace8ab7bba1d9e4a48566b9609650a3  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2004-08_H1.csv  5ec114b15923039954c288e10901a41aaebe088c6ecdad2a48c5ee52befc8b25  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2004-08_H4.csv  74149a9d577160357679bd926f726655f6a2c9f6db63a00e2d4a7af6f71548b9  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2004-08_D1.csv  715964a4a2a4e24b7a41eaed6e26c09ef5162a52f890fcb6052ed162b5d34a36  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2004-08_W1.csv  1555ed53767a48c18876d836d46c62d3f14868771e77859f779c4b59ab1af808  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2004-08_M5.csv  ea257b78e78f8dc4825a0d3a71fdaf4c3414c88f03cd10c984517bb79e6b8540  rows=7631  pass=True
- data/processed/xauusd_timeframes/ASK_2004-08_M15.csv  948e9379b5c5d5b5c91d6736f031f18b0cebc3c4355b0b6ff2f6ad09b222f63a  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2004-08_H1.csv  021c587e0bc1b5597c2ccd52bc2d47c38b350dc66566aa4b1408b1115f5d5bba  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2004-08_H4.csv  a04f22274ced0c8d8c987b9bf64e2ad3eb1fa21e7bc0fa75966b27419ca25499  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2004-08_D1.csv  7d1a08842f1d0bec78e1c8ba54b99d992c33d5f9cf6cc8534df30d96313fea5f  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2004-08_W1.csv  d65fa0bbf0947a5b6596d1ca24cf64eafdff9b6aa48e072436490ad3676fbc9c  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2004-09_M5.csv  0f929fbe8bc7b57d956d3ee1784b7b3ad92e3700a82d32376faf408accc1f48c  rows=7342  pass=True
- data/processed/xauusd_timeframes/BID_2004-09_M15.csv  f61a819e6c1eed374e0d6daec51af87abb295d2b0d9adf30314147165330f6b3  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2004-09_H1.csv  c71b7c57d83b154ff1d7086d68459eab6c6d861ae79b78da0a0c87c29ce322a4  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2004-09_H4.csv  807cdcc7298d66eba59d7bf469f66a5e634663bd34541a6abffa8c8a861d61f0  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2004-09_D1.csv  c313b6405818443ebd5c41f100ddb98946894813f6d2bbc144d59945b7d94861  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-09_W1.csv  c4c7fd359f556e3375a6c3be8b58654e30aa757e8f53ea1875843d4ac97a3365  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-09_M5.csv  ecdc4751639c61a51a9792a71fdb43fc0ccb8e5e7f08636b94b34c551580a882  rows=7342  pass=True
- data/processed/xauusd_timeframes/ASK_2004-09_M15.csv  1f646f2f8ef0f8e6a6ac17ee7a96dc4369eb6e1e30093b7847b18a6356adba72  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2004-09_H1.csv  1bfc7ae06fb8df42feb7e3fc3ea389ecd14d5ccbd3ed4ece5f950b9e815d6708  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2004-09_H4.csv  600ef674bd33eed96924ebb71da5dfe75f984adbc63ed4ecc218300f4aabfdd3  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2004-09_D1.csv  362deb2fd015edd7f5ff537499a4fe9d69aeda80220b408401a921d68b346bc1  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-09_W1.csv  982327aa2acbd3008a3df9098f3cbc6968df6f22e5aa4b0a51c2ab7f0290c587  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-10_M5.csv  dbf021a974d6b1c6763ef5d3da8bbc068724b1b2830ba6a1001f8fcab855632a  rows=7290  pass=True
- data/processed/xauusd_timeframes/BID_2004-10_M15.csv  1ff0f34b51fc436bb70576bf135be375e234b63b8cf5002231b276aa61558e93  rows=2432  pass=True
- data/processed/xauusd_timeframes/BID_2004-10_H1.csv  cd2eeca17632a000bc40ad289419f82e9c00187436643a94fbef31be80c5f9ec  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2004-10_H4.csv  d75a434b3fbeb2beb41b93a232a2d5b239ec87c5ce7653b73f449f122dfcb2b2  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2004-10_D1.csv  b0f420fd8d0fa17aa6cf1647a9865c25cbda80885995e9fd64b63b5f7a716177  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-10_W1.csv  b721f03ed9db8b9873a486bb35d53b1f5f34fecbaf7dd6f316f0f0ab07610dc9  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-10_M5.csv  14fa833b4c8c2dd695fcb51c7238be8f370b0731ac0a7a9ee8c9b61aaf710642  rows=7290  pass=True
- data/processed/xauusd_timeframes/ASK_2004-10_M15.csv  ea0139e70e8b058729177e97cb756128b99631ca76e4fd422fcb6b02a23288db  rows=2432  pass=True
- data/processed/xauusd_timeframes/ASK_2004-10_H1.csv  e1445259a47fb520840f0f312f891032ee80f8659c9e5fe5f196aaa541d06800  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2004-10_H4.csv  1ecd9cb64c5a70ba34e13c2aa28a9a2060e39733c33f40e41ad262e8ec7527d0  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2004-10_D1.csv  77317b348a7ea9ede6acc8d6bbe218593cac35f7bdd2bdff06edead2e38dfcbb  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-10_W1.csv  0dce16de08c2f2fe28ca84264d634d47fc030079c47ed1f8936f2ba40cc8f316  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-11_M5.csv  b88ed051d0558e8fe452d478451512c8e430bdedd0c0ede928f4d58ee28587fe  rows=7392  pass=True
- data/processed/xauusd_timeframes/BID_2004-11_M15.csv  7f412fa8439db4451da74d3b80bdd5258ac119fc21d2f0817e48c22ed20415b9  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2004-11_H1.csv  c8a55cb82324e44d2ed2a89e2d7b00a6e980b4325afab899d35dce68d422c309  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2004-11_H4.csv  7305b6429d9902d9d85530a8e12de4ab1c4d94c999343c26cb12a8df1b7529af  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2004-11_D1.csv  de5a64239893fa2563db5e31e9844765d25ad0a12914896ba54ef11438306e29  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2004-11_W1.csv  8f04c128801fe6c498b3fb261ee1d34ddebcd6931fa23098b3dbb7ec89cf4d61  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-11_M5.csv  1a4f84c6258e8398478d4e867ae762c02c27dc1a5f13c083d315816d596d20f3  rows=7392  pass=True
- data/processed/xauusd_timeframes/ASK_2004-11_M15.csv  c25ad8be1022b763a5b4063c7afa7724a7a00612a6e225ab7474c84847780690  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2004-11_H1.csv  efd0dfa3d98679062de933574a6bfa3550e47d0c561a3cda9d267a34af41b6ed  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2004-11_H4.csv  9a0ddab3ac7a7b3c45ce58fef4128c304b1524eceab53b3479c1e6c30922ff40  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2004-11_D1.csv  3ca5da7fa7df1e6a167b6af8f91008bd3ab8af3951629031b08d3c72472ce16d  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2004-11_W1.csv  43c3e60b71ff8f11153ad3344b5d553e588bd3901595957a06fb3461ebd9de6d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2004-12_M5.csv  ef6c650bdc6c28ccb703b503a75d9b15fa692079d313b4cf37829afc8c1e20fe  rows=7646  pass=True
- data/processed/xauusd_timeframes/BID_2004-12_M15.csv  c0cb29b95a7fa48434de5806838d75895c17a47253ec0c429068218a8d7032c0  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2004-12_H1.csv  8db169e76cffb8186c23810d334f2a8a23c2b7a45362cf22b14a49f41f4b2b2e  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2004-12_H4.csv  e4af3aae34257bdbea618fb0f18be67c7869112a2ea043af25de2fe3774a517b  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2004-12_D1.csv  990aa9ea447420977aed9eb410199c8d3a8d7a89409363041d7d3956f00e1d3b  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2004-12_W1.csv  8d256c75f0e85a97adb4fd8eb19d7cebee390302f3199c475b899d21295fdd06  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2004-12_M5.csv  ec9e3b1f04a60319be4e12f45af8c54b0814161267aec196443ffdf42e585e0e  rows=7646  pass=True
- data/processed/xauusd_timeframes/ASK_2004-12_M15.csv  213cdb58c36fb8c3c2b2160bf4b00ca966dadafa2c7a3bdf5419e01eb5d894c8  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2004-12_H1.csv  23464269757459d49e742d003d1dcb592ee6e82ce1fd28a3d5980770296e7f08  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2004-12_H4.csv  45db5884124e1f2dc50462f14fb95d5f2c018bc5c1950cfcea6dd51082f926d8  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2004-12_D1.csv  1123971b1af90acd107da3cdc7edd0882975dfef5d1e3eeb6548c413d98686e2  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2004-12_W1.csv  32efe652a1c8417a4b91ead27c1d5c913cdc3f687380aa732d48475224e185cb  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-01_M5.csv  27c84cd26a9da4f8e39f396fbbc01ac0b8f80927dacec454cacbce4703065644  rows=7389  pass=True
- data/processed/xauusd_timeframes/BID_2005-01_M15.csv  ac7b33f1234dc9ce3ce6ab80fa2109c6d71804992823710bf935a21192cd7a8a  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2005-01_H1.csv  e8a909392ba247948ac7fb791c1ea7d50b038a2909eea143c121cecf7b96d34e  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2005-01_H4.csv  4c213809ad458914dddebfa522bc1f357453bcf3c4b910c3a5741165a9211a1d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2005-01_D1.csv  71f2637cc0ee4ada1a4abdd233c9e2e8b37b77c7beb9835f50b10e532112aa91  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2005-01_W1.csv  e3a852d8b593f24c497f3cc41d40f802bf2aee4ebbf37a349a7797d8b77a1399  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2005-01_M5.csv  52441631dc276cfdd04ff308a954bd24d43c14bd353dab4c619f736c52a39879  rows=7389  pass=True
- data/processed/xauusd_timeframes/ASK_2005-01_M15.csv  e5b6d9f610a0163c18b12bfd8f4b5066e9325e625bf48f5c03b47bf4aac96413  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2005-01_H1.csv  b741c8a7e25cba640aa8c47427b3442955f666aa46be9ff7dd7dc3098e74535d  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2005-01_H4.csv  cc52d18ced85aa099e22905fbe013fe30b53eb2c69572f3e01406a0bd23a753e  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2005-01_D1.csv  38e5c3f17994aa0065de6c11c97d3be8f4af15e75ccf0f7ed78bbbbd3a596e0b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2005-01_W1.csv  239e05f9b8d60c9e8587b170f6aa017acab29fceb0f111e352314e7f2b3546ae  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2005-02_M5.csv  8836ab89b297b56a19a241a46a025954cfc4a213c767ef9c73024645f5217589  rows=6808  pass=True
- data/processed/xauusd_timeframes/BID_2005-02_M15.csv  2de934ee0cbc19b9968040b7ab5603a485b678e419026085dc57fce3e1dd9081  rows=2271  pass=True
- data/processed/xauusd_timeframes/BID_2005-02_H1.csv  f715831c9ae0f6099015e2443204b61264674bb9cf5d032fb5c0a1bd2c141b0c  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2005-02_H4.csv  112f90870e7fa59aaed8821904bff5be2865e44979fdfaf560bdfe5bdf18a7d8  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2005-02_D1.csv  4daa60d1eaecd4fadb8b6f2adc5815e8e4297e02657074cdbcc5f0c3b4d12ec2  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2005-02_W1.csv  60b02c684d9f7ce3f10f3d67b2b1d00b1608147a2eb4c21d4715c6fb214c1c82  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-02_M5.csv  9aea890a1e94eb98c2abe5bde6a2d8aae80e30f2dc5f657bfc3449bed7acb955  rows=6808  pass=True
- data/processed/xauusd_timeframes/ASK_2005-02_M15.csv  94d97805e2bcc2b4847cc8c66a93a1188e2056c3e8b1d3e3d19581cc0c018090  rows=2271  pass=True
- data/processed/xauusd_timeframes/ASK_2005-02_H1.csv  16c9db5d8119d6212b39bb3a6290c43970033a253ca4a8f33906febfb4e0f00a  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2005-02_H4.csv  6e2d4ae6370d212a5ac01ed365c87b5f229098649b35580642b25bbe4b5231a9  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2005-02_D1.csv  17ddfaa0b5b8502633ac54b21824272f9225112a3f902fb23c3c81348afc6f57  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2005-02_W1.csv  ed1e13db07154470406bd39f42cc21744503da63fb85489b85d1442158e7d9dd  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-03_M5.csv  0496ecfaa53ffd4fb653d65cf6a305557e4883852a00179d2e96d582b5113484  rows=7664  pass=True
- data/processed/xauusd_timeframes/BID_2005-03_M15.csv  6162820b3f9fa9113682f8eab9f34867c1c2fc90dd241228004c0a1879de4073  rows=2558  pass=True
- data/processed/xauusd_timeframes/BID_2005-03_H1.csv  e00a6ad58db1cba2b5be0666eff067a561c987f1a28450ad37cf7382165feedd  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2005-03_H4.csv  4aabf49e8875c2c39af9f07ff944f222b52faf38f1bc11f148194841d10b63c6  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2005-03_D1.csv  8126f80df1fd8ffe4d3fc580a53d8d0673c3c1e5d668d5d144e36b04d4bfe60d  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2005-03_W1.csv  6b82feed97a015b3d2c7db57eadbb00e90aedbd709a58edc67950836ef93d303  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-03_M5.csv  d05533d12c25afa9ef983c38533e29a81982a3fa3f943b5754d39c690a969234  rows=7664  pass=True
- data/processed/xauusd_timeframes/ASK_2005-03_M15.csv  4b8a84e2fc48975e569a4f37d592728b2c7a16852c18baa188d3cf2d952df8ad  rows=2558  pass=True
- data/processed/xauusd_timeframes/ASK_2005-03_H1.csv  5c196d568d992fcfc6f17aa48cdedc85443793d422247bb81e8eec90b91b0b7d  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2005-03_H4.csv  8465bdab8c2edf8be3fb8db5791207f52fdf481b08404a18543a635fc9e593de  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2005-03_D1.csv  50761fb1a709f76e3d2012fd2ad02768efe55919e3575ede2bb0ea9876163358  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2005-03_W1.csv  0fa8cbd283e6fcb716f392eaa39d5c3492b2442371b17e4b513868e1df7f78b0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-04_M5.csv  03ecadaf3c215ae9bcd5251057609ae6c5414dbf86a72f73cb83c77c348dd226  rows=7025  pass=True
- data/processed/xauusd_timeframes/BID_2005-04_M15.csv  03bf378656c87936358a120bb36dbc34a6d6d1fa1ffed62cf3ef3422fe2c75f5  rows=2344  pass=True
- data/processed/xauusd_timeframes/BID_2005-04_H1.csv  d9f058b8658b618917db52de4d2fedc121f4f12f1df43a9a93559113b208f888  rows=586  pass=True
- data/processed/xauusd_timeframes/BID_2005-04_H4.csv  a98e9d2c395a528e664d8d65727604bd3d9f6978f570bd834807f869e544e0ee  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2005-04_D1.csv  22778fdb7ec76ff738a2bc960d87c1ef28a7714f8afb225e5984ca12e8b69112  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2005-04_W1.csv  532bdcff59737132c996bbc48bbba4b8c6fe9ac284e93d02d56092a960b2a9f6  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-04_M5.csv  0456f16e7bbcdcb55985a12f97e611bce6e9ea5d13d8ede6ab809aa9aed8edf0  rows=7025  pass=True
- data/processed/xauusd_timeframes/ASK_2005-04_M15.csv  bb180a2d3d6c69e59c2a5213bdacc51ba3e9a282ece8266ee706324f209a7cc0  rows=2344  pass=True
- data/processed/xauusd_timeframes/ASK_2005-04_H1.csv  854baafe8720e4fa24168a4c38e48d97b704332181d161dad41a53f9a14a53b9  rows=586  pass=True
- data/processed/xauusd_timeframes/ASK_2005-04_H4.csv  343307651af144b0969a3d0ab5603aefdb5168a09f4bb46283bda87c4b316b42  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2005-04_D1.csv  35939030ba486fd62e1eeee7f6321aa6a1786df5f900ed5b4f8af564115272a2  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2005-04_W1.csv  fc36d981f754df14edbe9b1a292c388d3d83bbfac9d59179315c2753984a7866  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-05_M5.csv  b0498b2715f527596c39e64b91de8c1f6fa99fdc39c45e67c9ececd344a8b00c  rows=7628  pass=True
- data/processed/xauusd_timeframes/BID_2005-05_M15.csv  2319c438f28ee565fe38eb9d457344d5c1aab3cf68ee7d3ef9f41de668cde4c5  rows=2543  pass=True
- data/processed/xauusd_timeframes/BID_2005-05_H1.csv  3d9866b073cb08be681ca9fb2249b1b8a10407cbc6ff610def929205c875338d  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2005-05_H4.csv  43fc782d54d50f4375907ab8e3b5dbf9e2e02ba864bda9da36602c0bd7169a3f  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2005-05_D1.csv  8710adf325a6ed29053d4b85fc79b38f7484a3ccbec67c8b772627b0a5ea0638  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2005-05_W1.csv  5275ad249adb8875fd6970434e6e3fadc48953d011d838c038e885756a2e0bbb  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2005-05_M5.csv  3ac5d90aa6b219287ad24de419e35845895eab3de8e80c9fc2caa5f95127036c  rows=7628  pass=True
- data/processed/xauusd_timeframes/ASK_2005-05_M15.csv  1cad60dc363f3f8d10a81ed82dcc1d3e714950a683799c462a695393bbd622b2  rows=2543  pass=True
- data/processed/xauusd_timeframes/ASK_2005-05_H1.csv  46ab27ec003be924912d65383722b094eb011714802a96edf63db31813e42fc0  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2005-05_H4.csv  8a9e54ffb8cde994314d8388f82cf9eb206077c40d29a4ff875cddb92fb33c88  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2005-05_D1.csv  20708450eb6e5d2ddc3a7883212140b665633266aabe52f891b700dc56b49560  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2005-05_W1.csv  2840e778e5129d4a866e3553f047d55c726a301503a12adf01788d603b9fd590  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2005-06_M5.csv  024af3b4709c2359aa4a4466611a69dccad4d20a22cbdaef56a7738660d76685  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2005-06_M15.csv  dc65bcc504f8a4b6625be002080c3e724ce13f1517ffd9e5b0b584edeb573759  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2005-06_H1.csv  432141989b3827faae27e809dcca838f1b595f4ac107b7c2d2c6097d3684026c  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2005-06_H4.csv  c9fe6396874f95134f67233487632ce409f372e0224812391c80dcda61e46963  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2005-06_D1.csv  7dc25f87d02f4a127230641a68e3abcdae7d60c058da6b62b1b237c59f9eff9f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2005-06_W1.csv  19ae76850760b00f35aafac7a777baed66765a5f686d3d3a7ebb1d00dc744b87  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-06_M5.csv  f8e56a00fe450f7ed46352664bae8322ea7078b07aecf0c06040c601c433f2ad  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2005-06_M15.csv  dfbbc3c09827efd63e46746e4ae5d743ef70baae94ec7e91af6482d80120d478  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2005-06_H1.csv  a2178dbc9c1ba6c2b3175118d82c347bc5b367412e6b6a7e07f20a60906cfbc3  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2005-06_H4.csv  98e5b647ef976b5527906ee6e5cb4ecbc3a76313ce9a4fc1bb9cb0f9b50c5fc4  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2005-06_D1.csv  22bb2a7a3fe72766ed64f50a96fab84e7c76f75ce15f672f405b35bece7df06f  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2005-06_W1.csv  b52628adb056c2f2d9bd4e8b6fa833c31ab61ade7e40baeeab2b31f53b25a999  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-07_M5.csv  f787bb0bb97cc0cbc4ff5494139762100dc75dcd6f6046800f589cce80e7642e  rows=7307  pass=True
- data/processed/xauusd_timeframes/BID_2005-07_M15.csv  97cdbaf134f3359637a6269f44c0364a10f906af62b70a7f9ab65ab4ed7e75a8  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2005-07_H1.csv  47fc5204d290f56bf1f001c66ae54056ac38262d5c79194967c4b26538f59bbf  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2005-07_H4.csv  e9e0196eebdd49830d7ae6224c79150307e7ccbb6cf202d85b342c43763edcc7  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2005-07_D1.csv  6a9fff975d92a2787a9aac6414c73a9d7ac2fb8d6803050d8a3416e4a466a4a6  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2005-07_W1.csv  4ac69e94927a65ad2b340ca722326e4ba5d46412b13b932cdfc9c3bd916239aa  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-07_M5.csv  9f1cfb4919af35fcf3be4414d7fe6dd32b382664a172580484f3bd35c4878ebe  rows=7307  pass=True
- data/processed/xauusd_timeframes/ASK_2005-07_M15.csv  abd1745f8d1482d62c167c06d55ad5c973d48d5b69713b528870032da5cb49ca  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2005-07_H1.csv  50aefa8bc575a3e3b2baaa735cbee2c6bfc2eabe0350362d103ffef8388aa61b  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2005-07_H4.csv  411ec440cd035d6b7682a8bab6fe85e069c137d3a182809351ca569d63cab77d  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2005-07_D1.csv  b2b78c54ed7673412676b24625d69ba116abc5aeb343d2b4f91f9541d0322cb8  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2005-07_W1.csv  d9fbfcc3ee507086d02a888a592cdc80ffb7083b055cd7ca55e24253567fea43  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-08_M5.csv  90ec89f702f1a5537f6e578b2bdf76b1d73d9c4cd3790ca6664dcf9cf43d7a2a  rows=7631  pass=True
- data/processed/xauusd_timeframes/BID_2005-08_M15.csv  d6c88a5d1802a5ada6a9338d6296154498d0102c95d5011caa71de459c2f97dc  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2005-08_H1.csv  6330ebc6f5c1d55a30b49e40780c3d9db371c149af3c8de66da801d5e6c5cc21  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2005-08_H4.csv  ad1085f53228cf59b03a7b50d4486f8d6cd8f948558266eb73bba34d8b360a6b  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2005-08_D1.csv  66996631fc9aaa92755d02c71c2c43a3514f5f21f7c6df817bd248f74c975f78  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2005-08_W1.csv  aedbb0a135c9132cb3ad11d73a7070eaef7086d954e85f7e0795dd9d280c2103  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-08_M5.csv  93b1071ba67fd58afa769b7bdd0ba271f318280769d03f646c5a424867788fd5  rows=7631  pass=True
- data/processed/xauusd_timeframes/ASK_2005-08_M15.csv  8b004718c5cd866b84a3165db2cef9a67c4cb16bf15064cdf9111e5a46b91aa0  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2005-08_H1.csv  db8e655ccfa2d5a07b544cc718e5729f4632e20d2d0d91d26b4d4c3c4ae75bd9  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2005-08_H4.csv  aa5f9dacf93e38de0b927b0c51d21e7536a4231a2df0dc20dad378c250a71f78  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2005-08_D1.csv  bc8613ec517e9e99c6eccb0713a5cd33a7ce628dd62d6d705049869c22343061  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2005-08_W1.csv  e0496ca1a11c7ae36fa55219122d49ee4178c76f8957b718f91af3f189421ac8  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-09_M5.csv  879952b326be19f2a0f8cf8a6c09bd4025d8d095d4080966d56fc999c17726e7  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2005-09_M15.csv  5c61ec11ca8481c8d2af05e283526e383b327f837abf19e5f5c8a2562001218e  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2005-09_H1.csv  7f80f2231bd0c255c3131206ae5035b2e491689ad4a4986838a7001257af1081  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2005-09_H4.csv  c2f8e55726855c3aab183923669d6276108d6226dc093e502152d6db6d77aa6f  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2005-09_D1.csv  7ad8d3274a90974ab969a1cc2c4660d4e6617bac9f7bec46f1ef59d768ff8a74  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2005-09_W1.csv  1bc89fe41e3b7542aa4a2a1308d0daa39c9716be27a86df3ffc4c6226c8bb03d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-09_M5.csv  38b20224086fff9e9cd7dad47fd90719ed23a0a2ac58d976d056669c0daf7aef  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2005-09_M15.csv  6bf689de3f7b5af6474680ab7d0809f3089c1dcb121ce857dc3177095a361b1d  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2005-09_H1.csv  d7faa1ee7d4fab0a44aa2020b827c23ff5d03e0c2d6b3740f28e800d705fa0c3  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2005-09_H4.csv  08755fbe0d68791a37e71fa4c21a46c6f23269ba96139f919fcae8778f728050  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2005-09_D1.csv  87bacb86e233fb3c68d5248ed094294878f97504f13fe08041a4f9a8b3dd304e  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2005-09_W1.csv  50724995457cc0026f25116622d5a707633eef4545513ec7ed74cc7d99ab8215  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-10_M5.csv  b5b9669a61b66e584422c56e63783fef25b597a4ff864e50e177421d047fcd9b  rows=7343  pass=True
- data/processed/xauusd_timeframes/BID_2005-10_M15.csv  d7ebb6206379fb7be5cedc9a0671632258434640effb762d097dad3b70b77c5d  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2005-10_H1.csv  f9c1659e8646e9941acbc6142b192708b8ba2137bca41a983f6e465f563ce10a  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2005-10_H4.csv  b1bb2ecb2432149966988a1c96c43ddcf1e35220d1f71ba778ed76a0247eb00e  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2005-10_D1.csv  25ec49be9964e12da8d177c941b7b5f7c5c71480336ef47e79156e849d0dae1e  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2005-10_W1.csv  18c3abe432c8a7dd0b39d49b639a2a7a21981c28e3440e142eeb3def8514013e  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2005-10_M5.csv  9b1de3b5ddc353c1deb52c897c97f5f66c233cf20bf407470e68154154828364  rows=7343  pass=True
- data/processed/xauusd_timeframes/ASK_2005-10_M15.csv  8ee69a251adc5c1f76a76941ac16b49a9f52971b52cbd54958bbd19130a6b848  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2005-10_H1.csv  1dd85fd25612037da27d7059fcc74b814e05b07157b30bb544943844c7c1d943  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2005-10_H4.csv  0e63516bfc119f0b51101cca60800331560e8211a935cf7180399ec91e3e9ef0  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2005-10_D1.csv  06efede953dcab0632a05fe09476f2a8dc45c26eaa83adc0a4bffcdcde5a30eb  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2005-10_W1.csv  581acba473dcbcfc422d461242de4acc446567be06ef99fc70b49cfb1cda003c  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2005-11_M5.csv  5a7d7eabbbcd2fb66119964785a00573cfb083137a4b3d3e02494927ec32d75c  rows=7391  pass=True
- data/processed/xauusd_timeframes/BID_2005-11_M15.csv  a729837fad391352f7a4feacc1f0be9cbe4ae4da24f3f7d004cdf83a970b5be5  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2005-11_H1.csv  26cf89886cf46a89574315749debeb677aa1b71b6b06aa7af2da5322e8b60785  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2005-11_H4.csv  e8b90f2dccddb723f1e2c82de3ab82520162fcbaa015f441bc985266099e7de2  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2005-11_D1.csv  82997c03bc46c0aef463d6123e6fa8e77d8f7488e584dbd21e93e58f51e12856  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2005-11_W1.csv  6ea0f0515aed6b04cc16c7fe4d7679dfbcb9b3c99bcd3427b562c135ac2eeb60  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-11_M5.csv  d5f79e2d3d78cb5890cf355d4f68885de07276cdc8a5719ba8a9b924f13483e3  rows=7391  pass=True
- data/processed/xauusd_timeframes/ASK_2005-11_M15.csv  a4c55eb9b24c6cbd76e2bef11557b9cff856fcf55b5ac99eeb7fefcf4390d81a  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2005-11_H1.csv  11c86c454f1b3a0510e05f0c52d67dcf080496ab114554ae681062ba72dc6d70  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2005-11_H4.csv  b3e39524a49204fea2c437f41d3a06ef865ea19f41a30722728072054e6e7e8c  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2005-11_D1.csv  c440b73f21dd3d6bd8025d4f702079f3de12a6ab4d554cf17678198931ee33f1  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2005-11_W1.csv  f9ff394c89217b0c5bbaddd6b0057fed1b01b3bdd6ed98e25ee5030f77219d29  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2005-12_M5.csv  ab04359c6c523a037d6d5995134e060c422cac8284521fba104d1b8a8cc52941  rows=7368  pass=True
- data/processed/xauusd_timeframes/BID_2005-12_M15.csv  cd4753ca77bcb67a084b0ad7404eb7d6e141e1876f6ab9cb78580789da10b1f7  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2005-12_H1.csv  676cb4cde3bbaf82a21d09d485f1ccde53e789d8ccbc305961efb308d37502b4  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2005-12_H4.csv  63bb7d7b22cb11deb0809a028ad70808de8a83581c7a6f5a25fff4b188aa9cae  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2005-12_D1.csv  fd4819eb558cbd716c52f1b78accf1b81c5b5a8d83d801183b2853a99db4f1a3  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2005-12_W1.csv  02b1bd790194d226643a6f8fe92cd50602e16b1c67452dda7191638c86713dea  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2005-12_M5.csv  1dfba8ba6a70a5154f438746af245f417fb1ecbc284e0b6371ca650a74fd3052  rows=7368  pass=True
- data/processed/xauusd_timeframes/ASK_2005-12_M15.csv  36de3c9329868bc815362bc6ae56aa89b8b771a263674574fa22a74f43a64046  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2005-12_H1.csv  260a86003c18ce2d3bf2590f968a6bba9957de28a5b5db4bb54fead838efb875  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2005-12_H4.csv  92cbacac2bbb7c0bd0b67c87098d718ee9862af18995a11e9426127680162ca0  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2005-12_D1.csv  459850eea4deebc94f4c9c150ba6e16e6c6a9facf6463897fd114a2bd9b52eb4  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2005-12_W1.csv  93d7bdd678de9399bbd4de925b2cc5420d8c34e16b558fb2a8e6dc57107ecd2e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-01_M5.csv  6fcc8f24aa5d4c84cc5d46ad136b2be22a950e67ba39a18ea4ec28a8cc474382  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2006-01_M15.csv  529aab3dc4cdacb68d66cf7ce73a9455241dd4bc494170a90663952f6997efeb  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2006-01_H1.csv  ff8bb47bd5aec986eb691197cdf6608413f38a7d169cfb3e1f49a8fd074a3673  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2006-01_H4.csv  1e93e95ed63eaa883c5bd32b694b2445b65038b0245755727316eaa4b4972101  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2006-01_D1.csv  f6bf403d1c7ac7528cfc552c0883dbacf63ceab1d2b828532b2faf3b54493c91  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2006-01_W1.csv  155992646de9a4b59160f3cc08fe06879c5c28b8760d462a045ab6f6af1dd6d4  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2006-01_M5.csv  ed166903dae9a3f2db2c2059f31fe9cd5fb5356f217c6e2d2e73d35299983011  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2006-01_M15.csv  a9f341632007c80cd7be4effcec5ccee40286dbcd78a62cbaad8ef8647fd19e1  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2006-01_H1.csv  6f77b85962db82e023bbce4108c0e6b2edf8a80758d10ebaea95d4a339554dc4  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2006-01_H4.csv  a25f356cd240efcba51fb77ee40c95ca137ad210b3a85a480c4e506aa1860b5e  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2006-01_D1.csv  ac8ae9576135e19039fc3fd5b645d726b8ce6d6d975b6cbb3331e0b1e1d170a2  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2006-01_W1.csv  9342999c2c6473590d4cfd7a81292904d03f61481e717d3265fa24d006c6c810  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2006-02_M5.csv  d7b49e51f503ec5c0c195eec025a371a4b8f3d9715a1a89d892a1b16f4954d36  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2006-02_M15.csv  3830caf3342788b5c292be390744c4b5ed250faa208ba2ab9fb6e52461642281  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2006-02_H1.csv  b84969445e59bd85b5859500192403e7f3e7c00b1ac9bcd633b2c3d8be6ae3a7  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2006-02_H4.csv  9f138c3205d9fdd2e8c094e5917379cd5c681ef0c95d7a28f3f66cc6d5711e72  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2006-02_D1.csv  6dab79f1bf762ddf51eff9f182cf2d200291f0d0881d91df0f3edab1680a9a2f  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2006-02_W1.csv  4c0c2d55aba4e3d4758e4b21fc721c6e306b7da7a4f646f0e9aae404d8e91c7b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-02_M5.csv  377a78386de9f503eccb3b7ad43ae848250454593a9958081087bfdb688702be  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2006-02_M15.csv  9a2995ec446d8ab657bd3aee195f4e239ff147186e3f0b070fe13a4064365e2b  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2006-02_H1.csv  948eee0d5fbbe57e1837b3831cfdd31c5d30e586632a7773b3dfea9876a27cf8  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2006-02_H4.csv  ff86d1f34ad78da9cb6f07c40c12f183a7ed5d5039fc2719b20fec1d89ea7c70  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2006-02_D1.csv  d0e1854eb6a1a5bb3826f6d3222ecc2f798b8cc753a4c821b19fefb4e0c9a5da  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2006-02_W1.csv  db0c0b122d0f1fe7a818f4ef902bd6e4ce714289d1c241dfbd8f42936b5210f7  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-03_M5.csv  152575060a272b43517459c3fb156b2beeb50160779880342950767d8fe2e26d  rows=7655  pass=True
- data/processed/xauusd_timeframes/BID_2006-03_M15.csv  df56c2f3bcbe9e91b338f1c4f24210b80c133bc23b8ee91b44f280ed4e5469ff  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2006-03_H1.csv  10944c26c021068a1a072719b390787def16fca87c68b01b6d42497e39e86fa4  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2006-03_H4.csv  bead3758e28bc254540ae62ee13e8722de3cd2c9d4e940877820376ba5dbc58a  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2006-03_D1.csv  eaa7b97b9d5681af213ad0eb6258b1ec004fa60261751540634f4a01729049e6  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2006-03_W1.csv  8ff3fc04a48e212df3196c27968c0ce1b982864d31a6f5fdadf39e2a0c9313c4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-03_M5.csv  e22a7c4bf0b71486331585406cab0a81c8690341dbfa51a086b66d2038971d46  rows=7655  pass=True
- data/processed/xauusd_timeframes/ASK_2006-03_M15.csv  b008aa71d873a25f973afdd9b1a1a9127de68057f36e3c49352be964ada93a67  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2006-03_H1.csv  e4abad8d74b83c5ebbb52e7f4e5a1bc1bfc4638e9f63a13b20b49aae6109eadc  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2006-03_H4.csv  16e060e1d7ca2956a339b5d36c510ee2a30238dccc5fd11b7ed1f9bc0b3fa3c6  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2006-03_D1.csv  763bef6a8272d5e04782703f8e3ad90752617c44b53a7c0c5d40918440bbe7bb  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2006-03_W1.csv  8a4c4372edf1da47f0703d522c0b212715b5956f33164604d354b9a58c47a771  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-04_M5.csv  5b2883692d161bb77069cfa744f66c2f80c2968135508e10c85037d0e735a9db  rows=7055  pass=True
- data/processed/xauusd_timeframes/BID_2006-04_M15.csv  397b0655d29f5befed82a005d41e4a6e1e5cbd52962cfc824452750e587ba018  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2006-04_H1.csv  18791f47733add42777d676969c44007c381a1b05815bc89d1d8594da9c30a95  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2006-04_H4.csv  23c09c5c41229b828a1f1cf5b4a7d2292a5d19ef151d755cb080502a20993d79  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2006-04_D1.csv  8877416fe0eeb3994598d945f7744100d7273ddcf8c7da78b9897f241c454906  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2006-04_W1.csv  5111ff51bea5fc164d76f18e58a71549c7b81146b26ea3dba7563223afdf7f0e  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-04_M5.csv  166f2409a4dc4853e1662eb11d7114941beb89b0814fd9bbc347f6c59c20c828  rows=7055  pass=True
- data/processed/xauusd_timeframes/ASK_2006-04_M15.csv  2b31ae9e47133d14aed91ee8404431f05308f00a03371a830214aa287822bd18  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2006-04_H1.csv  f9ef9fa6462c9f759242cb587790257922a137ac71a747a2286e0f7cb81b8cce  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2006-04_H4.csv  7696feba0dc63b12fd1f21d0b24d0f393f9619244007e0fea4de76d7af6d0727  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2006-04_D1.csv  a055d19f79b7b6cc38580bbb8f6275ac9f74fd8dabab1a497d8a30f6aef1b396  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2006-04_W1.csv  d92d793f73bd49dc5a09d649e424db0a2713ed93e9408135f5df5ef1db8b7f7c  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-05_M5.csv  df4750f972b13239946c449a223e45155bcbc631bb2441ab6f3c5c9969b31a90  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2006-05_M15.csv  ed83d7855e8485a9dcba3f23248207d3ab8edfd74460cdda515f24857f1a4979  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2006-05_H1.csv  088226fecb62fa1aa43890b15a9634fa566a9cc2566bf0a8539ad6a0d0ea4914  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2006-05_H4.csv  28b479ca6183d71ac761840f451c8a15f6dff54ea5d4a0c382348e0fff6969a8  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2006-05_D1.csv  481f91717db8c0c83c371b1a851ffd224d8903f638a8f65a757f567c5aa36eba  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2006-05_W1.csv  3accdf26c40713cead9b5d5ba6bab578d5c6bb37c85c6e5a36403bac42d6ffd1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-05_M5.csv  ebdf32016653add88053f9cea15800a8cb4ce6418813d53e4e356363db9deb04  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2006-05_M15.csv  96cefac324e93eea080be3af3e2b4ff285abf99dd76c92fd085f6a72d30e159a  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2006-05_H1.csv  e776f84462b6d6dd1337aae7c29f5947d40a5257c198f1afbf16df3e699a975c  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2006-05_H4.csv  0598821c5a0ae0324f3d6f7cf7ada570205a4d3e03980fb02ad0020c3c19b23d  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2006-05_D1.csv  2a2338d269a9fe18eee3866f04b69a3846205880d1e1da8a579ee8c0bacd064d  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2006-05_W1.csv  8441fac5c48135792766b109e569174c78373288ea39d9ddbc4507f44882f103  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-06_M5.csv  5e88390cda2f26f6950911b0df727e4be4c115a2eb04c02a05bae723f11b0612  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2006-06_M15.csv  356b6e43990c5cda2e383207a35cd3e8d6fa8a606fe5eb1e443d6351bbc8e8f1  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2006-06_H1.csv  a9d2c78a867b9f0ece926e3af989b631983e8dd15a0243e6b3ffd92f6823cc99  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2006-06_H4.csv  49f1714bfc851becd039a2825714c9a4e7e0c79dcea360d266fecbd1ef09991b  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2006-06_D1.csv  6068ac8dac9fc7f26c2ee81b0d9d77952e99f98ff0bc89608e01c8355c1ed391  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2006-06_W1.csv  bcb8913d49d106bf1ce862c28c3e7b15cdef9715fb7db45c8733ed47eea023e3  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-06_M5.csv  0f86dea176df89a23135162779f24fbc5b6a94ccece47d97f48e9d95227c320b  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2006-06_M15.csv  70ba89e88712813ded23095816161919f632fe601466c9185ed54b36bb1dd773  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2006-06_H1.csv  5b4cae7a3854e8d9a6b56419f11abd1bfdc10a2ff3f357d9d7a912bc659592db  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2006-06_H4.csv  53fba1fac0edce56a49c262c4496b201e18cff41f4fd0395c65cc9537e23e7fb  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2006-06_D1.csv  01d3f145b39c79d140f8a60262ceb721559432f9811cdd6008d418ad8b1ff35f  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2006-06_W1.csv  5c4590f0346e038734dce2317732404e3a2be7f13c7c37747f27a7978886185a  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-07_M5.csv  3532cfffab2bb0663c96f8b864d2f97a76b98ce6abce44d6b6a7b589ee21b92b  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2006-07_M15.csv  f0c615f9240b08f7e95dab8717ccd418579bb1c9bd31c732bdbe47087860f1a4  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2006-07_H1.csv  923a58ad679b41f74be6d6caf60f7472975ae87b598847d014e3860120e83961  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2006-07_H4.csv  9f8f871241d33d8ed03df1a1eff4c100dc12107a2c2fc210144ef6fd62b9fb53  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2006-07_D1.csv  51e05bb90d1e6bbe2b0f0178d43b0a92fc720f2adb83af13473a196f1acae842  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2006-07_W1.csv  17977631cca1d2a349a6cf22411b7dbda21978efdaa499ac7245e34ef423253e  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2006-07_M5.csv  e6df3386bbbf49b1e633463076d63a59a8078d9957ca67510ab5cc79aad744bf  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2006-07_M15.csv  557ad046538a7a2de542adcb1e60bc4e5b616fc5238648eadc3896e3239f1602  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2006-07_H1.csv  475942c2636df27a980d01da71d29bc8e20352f0da802d2c02b5d284b496974e  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2006-07_H4.csv  3c1988fd01fd3ab5848f1e48f16be0d4c7262689ca2746321efdb009f9ef3950  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2006-07_D1.csv  d00c730cd2cc4b3cf10ef89e0494b3b4dea14394e6d54da90f0cb6f54679b2bb  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2006-07_W1.csv  1c97ce9811b221d1bf0d3500c29669c4b7673dfd971d0323407e9e6375f7e51d  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2006-08_M5.csv  51d07718147934053e426d0353acbaf50db74f766dd78a53cd126e8e1870af29  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2006-08_M15.csv  3c5b77cc56cc81c8d4fae5c2ea606ef269e1d365605a35127f8079ae11483b91  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2006-08_H1.csv  5f1721b8ee733f77d6d1de25ae2f0cbff5b5dbe8f9e2a0f63ce38461dae89046  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2006-08_H4.csv  97f0a13cf072cdb5cef5681ee8907bf6324ef31ccd2ec1a7a67fc15689d38471  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2006-08_D1.csv  8f7f6b85f994b202b9b3ebb27ba929c2886c3ab69712e344a29579cd749de43e  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2006-08_W1.csv  197ea50fc0f6ccb5e1adf8b8ad475fef37523b517fedeb165f79f6cdf06b05d7  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-08_M5.csv  54fab6d7fcb61090faa157bac06c532dc3f1c80f1a150d6758c100c333527815  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2006-08_M15.csv  c5c1eeca21e11642eb96f3fd7609ec3182572c14ad26977a43102d612e168808  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2006-08_H1.csv  03e02c6dabd80d18cfa036b21cf9ce2fdcdd133b2445e16dd759f57b76d95c58  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2006-08_H4.csv  7d57ea1b9ab37022b52aa1b0f85726e6a4dc01915862abebc1421d3d471f2eac  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2006-08_D1.csv  76863e4746db3fe212483a00fb62bbeaf77ba4e4ed90ef78e9a174aae48a3b3c  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2006-08_W1.csv  57b5585001d429a28a21c5892b8a4ba758b847ecfc8400bd64f8836742efcb60  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-09_M5.csv  08232b8e344a2292022341d8134f76925600bf3f905af142f9b53d31ba6bb880  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2006-09_M15.csv  33094c0c0cde666290b022ac068ddd088543b1df46e9a46a7b30435d98afeae5  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2006-09_H1.csv  7bc444dd6dd958b7cc01bfd45a1cd0a1ca70d7496f846aa5648733ef26b5bc62  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2006-09_H4.csv  1715c4d2e95a95b1e09d070cb398d46b4973875335c68d8df3f849adf2919c96  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2006-09_D1.csv  384fb38aa02eea8ae856b4ee104cf2569e9601d35797ed21f180352b50d867ae  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2006-09_W1.csv  12252b5b0b391dd713d7e994b9ac427966b2c876607eb1f38ee02e5168a2293d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-09_M5.csv  94ace5433f07e819d23c3a67f4d3dcaf4982daafa874bdf19df6ef845ba6f2ca  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2006-09_M15.csv  59a53685f73be1c626c38577c576d3dc51d39a09d26c63aeaeab6da6deba7021  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2006-09_H1.csv  b3f4fbcc6f8f889a31fba43eac8bcd43a1dc385ddf30c0ef381d551ecf0c4efe  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2006-09_H4.csv  3e2cec792e9bb0ed168aba36b20ac5ea37354a63b1bc4812c2f0493b2a2afdcd  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2006-09_D1.csv  a1213288d59cf1ff354169dd1cbb5d5b58621b27c68e3c4717ae3f9dc2e1becb  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2006-09_W1.csv  74cb75948ebf4fb79aa1b55b1ed0bbbf1550e99c15cc7cb3d34f1f6adff8f2fd  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-10_M5.csv  567f4f273094bb8fb4f9e59ec8ef7c03f9657f80a35e4337d8b7f7d2a0253241  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2006-10_M15.csv  6710e6c395c4d01365376c9d70d5fdf5efd44d0d21c0a8b9f758e29fdbb44b5f  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2006-10_H1.csv  429500528176fd590521c0aa74f84c78db1632ccbb3fe8f832d38ebb86ca5601  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2006-10_H4.csv  f90450c7710882d2d41984dd0c9ad8116315fe2b341c81d92763148b94e4d5ee  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2006-10_D1.csv  d05c8808f66215c514582f73593ab02d5315908d4a8338c4d9aa4cc94aa0c582  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2006-10_W1.csv  4ea017a73ace065ee6dd8ea2085591648591364e7f210874ee532e6dded13f28  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2006-10_M5.csv  b46a55950cbe8416128d509ad6344448e4d1fdca005b797e48c5461889d0c178  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2006-10_M15.csv  f538d06729a85995e502ae25e9f0627976f84e4a7c6be0f28d57b9fcc07cd6c9  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2006-10_H1.csv  cff0195442ff23ae862745380666d188c02c846989cc5c5d9a6ec455b8304732  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2006-10_H4.csv  542a10302c77fbd83361163b459468f98c086fba349dd0d7d28611090555eb22  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2006-10_D1.csv  b60a3dee8a17f4e8c4ad883d6d376176887e35ff0e78aea7da1d673204e6c51a  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2006-10_W1.csv  ffa8fd01fb9d783445b7cfd138452f07acd8ec192d1fdacbdfaed3aa721cd2bb  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2006-11_M5.csv  d51d99868dd37a0def3c5c195e6c361c5a0e1faf0f89903a42feb447d4aae6d3  rows=7392  pass=True
- data/processed/xauusd_timeframes/BID_2006-11_M15.csv  ee1d8bccc293e910b5140684e421ccfb17767c40bde370577ef1d5b273d09763  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2006-11_H1.csv  03e561932916df1d476ffe24dda1e7fe6982ce79b0967851efd90757018fbd93  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2006-11_H4.csv  b1762ad33c7852f5e3eead3f5467fcd78a45d3f328c4b286907e166d1d402d7c  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2006-11_D1.csv  ed8a40a94f72a958a5ced2df0e047ee5ad0df317b0b5b84fb8e14a522a578a08  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2006-11_W1.csv  c8c818bab9363085796e9326f76520bf807036505f57d30a75acb6d894f504c8  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-11_M5.csv  f72f4733f04e527f1f22038c5cf541d5923a8c6cbd9cb1e6e6d184d9369a0577  rows=7392  pass=True
- data/processed/xauusd_timeframes/ASK_2006-11_M15.csv  4212357c6bfc64b463c8cc47e10246e61a89a2cb9ea3eb15e44fb8ed80509a58  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2006-11_H1.csv  d6d15de99e220577d15bf2c8e5dcaf7786bdec46c3d3e1a4b1d546f0af2717d3  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2006-11_H4.csv  cb1a5c3f7bc0caebbf408347cbad99a311a3b70f4783ff0fd5405abf05cf18ca  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2006-11_D1.csv  d5ff57dde310a330b6cb94cd12b39d34d0c9a49aa3e395f82a3326213523406b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2006-11_W1.csv  2ba1b2b2640d876239f23efb257829fb82d2113764d94adbee67da66643be311  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2006-12_M5.csv  fd55c2d6e50ca9fd9226f94346fccc98e2a42af4cdfb665e6950231b7fa0c53b  rows=7367  pass=True
- data/processed/xauusd_timeframes/BID_2006-12_M15.csv  cf17a50fb718f178b82f1bb6c4d6e1fe43e074ca1799f17e579b306409749c8c  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2006-12_H1.csv  b857eeffa0a32c2a360a37c0c24827cb5e3029e1534f66e74392315745c8db8e  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2006-12_H4.csv  3ce49ba9813d828dfba9e764321441b8ac8afa8bfccbb03de28419a9514a3e25  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2006-12_D1.csv  ca3c1dfd41db4d28bc3ebe1ce5b87546a5c111e5db7332f815b1d6641b624ba2  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2006-12_W1.csv  5d856b497fbccea734139b0ddce788b3f12c896da613dbb9d44ecc3352362fc1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2006-12_M5.csv  94858679241c7e0c3fd8e02f7652af79ddff21657720f138c5a4c081dc7ea5df  rows=7367  pass=True
- data/processed/xauusd_timeframes/ASK_2006-12_M15.csv  fd88594f29353f0b936ff19fb3ae1724f42be5c984c45e072291e91d92f03358  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2006-12_H1.csv  e7b3ecee3c535c09e013ee4137ae3061d3d5c50f9471c9a5093364418490219c  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2006-12_H4.csv  780c28bfcf2c20c9b614b4b381bc684d20cb665770ade16dcc504febd2cbb1ac  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2006-12_D1.csv  c54651b6ada6ea1b1d4a9ba6c32a1b5b521b50742a5c39d4369b1b026c3b7fb5  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2006-12_W1.csv  72f396a5b6569b2a258b87cff5e5424bca8a30441ada858c13a8e7efa28d123b  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-01_M5.csv  3570f43f7cc1482d932b0fa1b45dd2ae70a1963fb4300b8683f20a6614c2006a  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2007-01_M15.csv  a1ba6ae07af752a7b12a4a0a8f2b0e29fd8a166af25b8e6bf58b0fe056f1cf32  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2007-01_H1.csv  c9d7f2ab24927dcb04cd93b6e68da4e84f551496a9dc612c03718a3c5ed134c9  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2007-01_H4.csv  d5648a26ca2526ff440a21580e9f6a89ad8f60bd3c8327fdf1f45f5ddb438644  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2007-01_D1.csv  42c60df3d074b7e97c4af0a693885874790dbc177b6c4e578c4e8073466534ca  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2007-01_W1.csv  aff55a1deac43a02d104d75d9b7f3764ab28d7967373e59d6e3ec9db90b5b4d1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-01_M5.csv  5ff528ace76073e2632d19e9ea4de5e4b2478560860a58e9e859010748c0ff5e  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2007-01_M15.csv  7a00476c2784e66a1931fbc3be68c89b8e9943e0610f2f8efb6f221a3f65e227  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2007-01_H1.csv  ffaa7bade3c8b55dc686837a8d25e579ddd57c29911ae3907b7a7616b4592a0f  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2007-01_H4.csv  f1aae92ce0344a94ebcb741ebcbb30f78df9c008711a96df6d2c4736368ba57f  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2007-01_D1.csv  bdbd1a0024f25361648b388cca63210d52d5b7f4567cdf0aee6d62f8f48d36df  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2007-01_W1.csv  e2cfafad4a8fec2f90d73aa3f3e54651de6896932435c938aabde11c0f32bb3c  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-02_M5.csv  25f06a617c5fc53cc3eaae0f27ea5bba4ab9373d65fab44b0fccf1e05e3e8a4e  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2007-02_M15.csv  938cf7cf00daa6d6fb006966f172b1201c0da18c7a340f654e9c2a9e094d1f84  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2007-02_H1.csv  b0af6b6e7a4160784f4926b7965df2dca339b8d23bc102c2dfd0cbe2ec754e79  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2007-02_H4.csv  855b3e3df968bd8396082039fa72e82d54a33646aac9bf743653658d1f58a37a  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2007-02_D1.csv  9ee581bf0af35ce838209dd0cfef2de2ec77233e9c7ae9bad25ffb63ca632d7a  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2007-02_W1.csv  39f1d01558e003525d84a4a29e4f00548b887797dfa9674acf8cb42948c2c2a5  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-02_M5.csv  580f44a4dd75feae47705bf613b6f348ab23ef3884c71fdcbf4fa1bbb4333c86  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2007-02_M15.csv  279fe06e20ee8e613985ea0b70eafb8fbf78c3f0291d96fe413943c364a0aa16  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2007-02_H1.csv  405d4ada0feb7fa20b6b0d5da87134e0bd30fb5cdae7231ba16944157398efe6  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2007-02_H4.csv  f75b885f17593e8acd6ca3a915a973bf27ba55e206b1521c10acb0f0b56a873a  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2007-02_D1.csv  2d7db41f1ef03f8f59eb4947cf56b0b0b687dab1c2ed153f6048121fc4c1f2a8  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2007-02_W1.csv  7cf2f781884648ed54eca5d7a00ccabadbdaf43ddd25ca47f80ecbf6a653fa0e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-03_M5.csv  0113af6984e6c43f3797049827e8dd19798e206879299c4662a163bf7107806f  rows=7332  pass=True
- data/processed/xauusd_timeframes/BID_2007-03_M15.csv  2b56b98c15f91af9cba692cca3e86b0f2db4a09d278fc60da730367a70f7862b  rows=2444  pass=True
- data/processed/xauusd_timeframes/BID_2007-03_H1.csv  cac64283eb47a8069c9acab633d269a725de7c7df4843f915700873fbff89c62  rows=611  pass=True
- data/processed/xauusd_timeframes/BID_2007-03_H4.csv  429d924ffc0121697a20d439e69faeb44b3415668bc3cf609402d5b9284f600f  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2007-03_D1.csv  36a2c530c0bf77a83e0496f387ee5e3b18e4232ef40f0ec53d556d0dd543ba3f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2007-03_W1.csv  fdeeddc21138d0e8710fa09436fdcbd905fc85f0e0744d58cbf01d31b80e4580  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-03_M5.csv  9198d119ac375a20ea0cfca5b66ad4d6951af649e6a819ae09c53adf4a30b724  rows=7332  pass=True
- data/processed/xauusd_timeframes/ASK_2007-03_M15.csv  d72d65d621d3e3600bf593f1292a259b15276ff92753ee21b532ec2b9e5527fc  rows=2444  pass=True
- data/processed/xauusd_timeframes/ASK_2007-03_H1.csv  b9720f1da02ef897e7b1036a3a48c99756f9b5f84dd4cd59a658f9c4c445530a  rows=611  pass=True
- data/processed/xauusd_timeframes/ASK_2007-03_H4.csv  ae216d9198182d2fd7d2db8d3cf8a2b0727dd66e9dfb4be686dfc46eb23292a2  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2007-03_D1.csv  90ade328e531e024c8a3b00e942237f372e8d9a8b8bd7a1e4f0025090e3daee1  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2007-03_W1.csv  f65f749a167158c97a7fdb8b725367cdd104b116d05f7269280b398d8b930f52  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-04_M5.csv  3d74d7a2de05475c36b25a1d738ee0de6a6eefe6551e4299e5d0b7810af568ad  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2007-04_M15.csv  73dce33d463a845bca7fe257e0ef1cec6ca43bb4161e680882403d1811e7185e  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2007-04_H1.csv  65f440444eab7986399edfe189587c0fa9752273220fdebe27e14a1c9cfc220d  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2007-04_H4.csv  b2239030a84d0e71fdf86520782c9c9bec4727480a035b3be82ebebf4169e2cb  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2007-04_D1.csv  cb746d59f326946ec72dc8f7795790bfd78276ff411f4f1250a4c7b6a07e43d2  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2007-04_W1.csv  e9796b2aa8903d0af785a5b3846305bd2aaba044cd5dc3033d8bfea4058e7e3d  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2007-04_M5.csv  fd59ca5086ad52030edcccc7729c207bef4a053e1893ecc04c9e00eabbeb3522  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2007-04_M15.csv  eeff5944966b00194dc850e5b42451e6c26064d79a8fb109ca4c6443a9d7a88f  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2007-04_H1.csv  169a5662f39cb7ee24005b290fe886c5e06c1063578cce798c67af4a19d36285  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2007-04_H4.csv  577daa09d480ceb7310ad06ba308453b9ce2a335d8f46c5014cb0a96bca01cc3  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2007-04_D1.csv  dabf4ea82067f5f606adee21513383033cea80b52aedecc61720eeaaedabad99  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2007-04_W1.csv  73b8f1435e091d153852223b1827bed193a956ea7b10326cf1690896fa6db4be  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2007-05_M5.csv  b506f3e647709b6dea4ea7f3ff36ce7af1312f03a21a8c99124b5135247eb2cd  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2007-05_M15.csv  354320223239eec43d2e8a27d504e557f1c294daa1d026ceff16b03b1ea41c0a  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2007-05_H1.csv  fd12a4c17b89e7ea8c0538a96c044270804cbdf11e6bbcd5677e84060bbb8af4  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2007-05_H4.csv  2cb662ff78d2e49e2e2866d5b0940ada8f27f229ca5a12e86694704cbd9e8008  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2007-05_D1.csv  bf49aae7f4d9a37bfff7740da223f60c98d11eee75cf61cc06907e603bc7ec5b  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2007-05_W1.csv  0f795ffdcfa410efcf9a397a54681a80634d4c9bfcf8774f6faa107b76f3062f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-05_M5.csv  b9493b05001104150cf990b38fb8443775888239dd795127b0f8616a89ceba89  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2007-05_M15.csv  52b8e98b9c3a4df2e9bac79f42bd6ae83a9b8ee4fc380ac29f98b5baca6b5e11  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2007-05_H1.csv  34abc0908c3c29809659cac79c7bca6e9dc7f69bcdc92f661192ff028d06cabd  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2007-05_H4.csv  2266b2e2b8a63d77627155dd96f09c6ea1feafc9184cb2765cdee64fc3072705  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2007-05_D1.csv  83b5ce3376386db626248c5f18a681e32e503514f5fcb9c81b2e582266f55a60  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2007-05_W1.csv  843eb07f8d4b2231c8bdf8d0c1617bd4bebb95a4c82ea74f60e2479db0524216  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-06_M5.csv  2fcafb0dd38121342364ccfc558d5a7e4bcd64379176a9f7eebbde0078e9f33e  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2007-06_M15.csv  a5b5d7a95df54598adceca589e46a0f4881ee9cda985fef95810e53eba16a679  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2007-06_H1.csv  5d162da5449e5c58a71cae62b8bc09934ef0c5f8163a6a61dd467870a041c324  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2007-06_H4.csv  7677fe93483c741c846c2d1fe317166ba12e89fe42759dca052adf84fd53c9a8  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2007-06_D1.csv  7bfad75d40542f7f869aa8e2fdb152e58119c95bd355edb3536f0ad8bf532ef5  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2007-06_W1.csv  214b275a12ada40647465385cf6d8eb068fad087f751529fa5d5ad45a8f7bd72  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-06_M5.csv  359af1b542d0d4572db95f71ba274659338c8677ef8f8d0021c27a8aa013a5ed  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2007-06_M15.csv  f35d27ba0a324b7c17ae68bd90f7531b3ad16f95dd05cbfbc26fa48fc72dad18  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2007-06_H1.csv  bbc257edfbe5995a456c6d18644f47616f3f97a6c412a920c452eef4052cf028  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2007-06_H4.csv  770d02ad234fc4b06a5648f49f5f0658d29c59017c90926ab6fc8a4a8b1ab807  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2007-06_D1.csv  3c11414f6e39936c61d3c9bf18f0a4b0338834b64da3251a2cdd439a124feb89  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2007-06_W1.csv  7f7474884ada5bfeafe389535f4a5f79230fd4e23a3b04a41476712f92015036  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-07_M5.csv  63d6e72ec8d3db7f02ceed9764d24e48dd25184eff55fba053f80495759ea079  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2007-07_M15.csv  886415d5cc7520ba5e8ed79e7c03316e4ebbf9e873bcf72f0f0d24d559c1a0bc  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2007-07_H1.csv  3a1af62be2aa3c457dce9e498f3b5dce239dbf2ad8ef1bc116840845a674d001  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2007-07_H4.csv  c8bfc43ce1080133789d477daec3a03e251b70b765d7e7ee5ad3b58823c39235  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2007-07_D1.csv  a164893ef2514d46ffb6802a93d67e51003372a7a613f207ff8dce2d7a5e7061  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2007-07_W1.csv  db166cc18a56ef0ff6c071128d96a651cae051a792678f598fa441e58b328a7d  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2007-07_M5.csv  1cae080896a4a76d99fa98394e7c0f5926c25ff2b92a57a048ff07e1bbb5cb6e  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2007-07_M15.csv  28fa2897f143116d23d67538826b4f60e609e67b712ff972b94236b4d8f7e5a9  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2007-07_H1.csv  b6cba26b6a9ad183accc18e4106dbf86bfbbd7f26142b1a0c3a3e6f8f39f4ea2  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2007-07_H4.csv  d6d9d61e4b5eba205d474f8aab545d4303a30e41cbc72fef268e3a5305e4c8a4  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2007-07_D1.csv  e1e28854ac854800527be337a325ddd569fd940d73c60dec294835a6a7f6d463  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2007-07_W1.csv  bed42ce13f4c62adf179908b48471083c6e2b5029e561724960830be324aa379  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2007-08_M5.csv  8ab9fb8b97157187173eae1cfdad19834377fa21fc8d6c966753890a10ec8ab8  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2007-08_M15.csv  b1da881a2830a05a3d5ed559f6e39ce1ca1c58be0fdaa2c58c0e24a99950088c  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2007-08_H1.csv  e9f4e032f87c5075417a25c021f0467cc95dfb923da9fa3be8530c28ba9bff92  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2007-08_H4.csv  88327d5b203f01c00b0ec48850b5c827ba3e01091670bbbd02d47840eef96db4  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2007-08_D1.csv  b5f41b36e665606e1a2e8d034f0dbb1fa03253feb80f4cb89b6abdf7c1ebbdb4  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2007-08_W1.csv  f99429269e303f2909f97430340c52f2423d8807df82a409d108bbd13880baba  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-08_M5.csv  5635eff55547a5b34d3e3acf3e3f46bcdd0b5f6bede9e1acb266fccf54bdba6c  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2007-08_M15.csv  1a21e1ded17026d8b0a94445c99e6d32da39d1ef9002a9e44b32d6685947926b  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2007-08_H1.csv  dae410eb9e23cca7919ca262bf29349b3ae22e3cf2c4ba884fb4ab3d5c57823b  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2007-08_H4.csv  76282f5e8204c0a6d2e097ad19fbec2c7b45538cccf5e12559f8cf307b1638d9  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2007-08_D1.csv  54282592ab6b3aea0ed12de0cbc476a2d01d011afaa8d027e484ee1a72871681  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2007-08_W1.csv  ecc73d1fdf0306cf4b9d9998f0ccbd133029e5980630f57c21d628969abf011b  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-09_M5.csv  2aa7b4a0b721426148fc3f1c97539e51abfa8ceb4e1c6a086c306ee137ee828c  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2007-09_M15.csv  52aebb15aedaa22c15d3ec540ee1a1850a98ab2d72fea0b78efacc7471e81a41  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2007-09_H1.csv  0f497911b8fc29f782e1b8d9a4ba3cf5bd3043fb98de98ef87a71fb9fcaf8079  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2007-09_H4.csv  de0a7f98b73b3b643d38df517636b0af78cdfed6d2c9131061d11879f5cbc180  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2007-09_D1.csv  bda7672810b206088861645db5b299466b1427483c35db1caea3a3b26f9c4072  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2007-09_W1.csv  f50b5e0df61b95d30b26105869bdef17af1686acc176a02f634f8c6cdf675165  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-09_M5.csv  471ae28ae051ef9051291c5e7516bd9cff382125db1a556f91b94466ba4b3d9e  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2007-09_M15.csv  3ed1bf2e7d0e02a2657dc6189792b47c153afc746ff9218f09c06534e4e51ea8  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2007-09_H1.csv  c7de473727bd3ee455579ad8f9cd7f4d1b223d86615253a1f2a6accb46d19c6a  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2007-09_H4.csv  581cdd8149defc80fa09547af79b134329b72b315eec32b5b956c62b52849240  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2007-09_D1.csv  45d95bd9f583daf013d6d94bc5c3d6e3f5042b1a9ce00baa4ca7bea184b11c14  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2007-09_W1.csv  b0a9c1e093f52ff507226afb288e2e4066ae720a2b63b5ae7f92820c40dc9726  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-10_M5.csv  2955970c1993d629d4532f7ad258b1fca63a16b60c0a40dc27a6771b6da52b0a  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2007-10_M15.csv  ec2aa7d6da7cf1084144fcbae5cdd72b62f292ce82456929ca1b7ea52d80235e  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2007-10_H1.csv  9034c022c22406d86da20e4dffb4800e7243284e13fa555144dc768273bfe639  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2007-10_H4.csv  9ed3011f33ab4275c3530ae7fcc56c6034cd4d1c3814e45504d10d570e4794b3  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2007-10_D1.csv  e04d743559c2194ba2ef1d6017bf17f2d810b422b638c22aad0f24e6b6d44aa0  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2007-10_W1.csv  5d516ad01486b63a026d1f15e2eba149648a486454a660ba95889a3375d2c992  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-10_M5.csv  c78cc7b66a11f0f17e3e3354b2a8bf0fac80d3a8f45b69a0059a68dc55113170  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2007-10_M15.csv  ab7bfd187ddd93d8b11f98c2323a52d20b28372f3540c3a88da0e7a50903f150  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2007-10_H1.csv  98984450e3529c234eaf65a12f020242b9d64d0018da081acbffe11fd8cef838  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2007-10_H4.csv  00e573b87e1c985b77eac5771dadb2c50f22d36433d09effdcdca17aaff47b5b  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2007-10_D1.csv  1aa5b8092054b6c66cf5271d06c599037d370248d86be4a0b676153f2abacbd4  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2007-10_W1.csv  5cc94ecb5ab986c4d1b207e5759742653f5ff98c72c8cc399974a37ac4043c2d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-11_M5.csv  fb7126050092105d279d525750e2dec94e9b28cc82a10388dbed8edd6747074a  rows=7356  pass=True
- data/processed/xauusd_timeframes/BID_2007-11_M15.csv  2db3b90c082b738d2d3351412a4f12e6992ec078e6a5d024ca7a9c4c28f35b73  rows=2452  pass=True
- data/processed/xauusd_timeframes/BID_2007-11_H1.csv  0f789c027e82cf657d4eac514e7382288c6382d15ae00778e8c0af5e050272ba  rows=613  pass=True
- data/processed/xauusd_timeframes/BID_2007-11_H4.csv  4166d87a8c85d896771e07f1e53824562cd293b7c4716abc0b96c99a0c2addb0  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2007-11_D1.csv  87402a4402bad859cacbc816e40912157acb0ce31ed93fa1aa1473b5653444e0  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2007-11_W1.csv  a0e6d8a5dddd9a5871e3bf5f03c6b0ae98068d670396a4a48aadbab56a4765d9  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2007-11_M5.csv  b056b21357bc55051fd7287b603f7949762bb908e6c7d10818555c89ea9765bf  rows=7356  pass=True
- data/processed/xauusd_timeframes/ASK_2007-11_M15.csv  324a2d5a4f964a8940f2b0fe9b710797c9d88f4f2c1eed4f7f3ffbd48b22aaf9  rows=2452  pass=True
- data/processed/xauusd_timeframes/ASK_2007-11_H1.csv  fa1810860a75aa4c79bb7aed703a5f9c7311d2d7fce07d42864f1f01e6dc9074  rows=613  pass=True
- data/processed/xauusd_timeframes/ASK_2007-11_H4.csv  4604928a71c630f1f897df2b8062c536abdb744eb04f472163205f17eca0c72c  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2007-11_D1.csv  328788eb7d6feccdd8ac160134d8a40a9474c974756aeb6e293a693dbf050fd9  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2007-11_W1.csv  c86d963bb430fbf0d294cedf890de8ec3d89112741c0117844f6496eb990a9a6  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2007-12_M5.csv  fd5d94039bca0489e4c09740888d74d28ad6c87ea724fd561470c9078b80a85b  rows=7392  pass=True
- data/processed/xauusd_timeframes/BID_2007-12_M15.csv  3171183656d4eefd4effb231e89b33045152554ee5a6559f4efec059ec6a313d  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2007-12_H1.csv  704cd4ab9b25b051a17a8800f5cb1a5a6829ca19d2a59709dfba86af1556525e  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2007-12_H4.csv  3e92ad39de3d30a73737ce1392a38c10b41ca80de9aab147a92ef64c6ccebb35  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2007-12_D1.csv  2faf210573c31332c737782a7247faef484ec56c62cdbdd0fbff317ff899f784  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2007-12_W1.csv  292fac697298ebc54d5b659b78505bcb842759dde3280c60c110b2a72676d8a4  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2007-12_M5.csv  e18d526a3d73b2aae08993e9c628873f6761112e20ea15959856346f22316305  rows=7392  pass=True
- data/processed/xauusd_timeframes/ASK_2007-12_M15.csv  458b1487e1565ead09337278e5b8f437bd915b16430f0ddab2f65a838f68bc6b  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2007-12_H1.csv  ffbddd62c0800feac48fc8b16cc3fa99ec350a5bb149dcd8da557890b980b500  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2007-12_H4.csv  65d58168dc859aebf22ea3ef1e92f5e276e670ebff46002468b8afd762224eb7  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2007-12_D1.csv  6a4abe2a32f314830d7f69a9bc0b831ccf8a7a731a48812db4929040b177b0cc  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2007-12_W1.csv  7cc2e90f68c98f5efc77f88b2d010fa64847e1dd5adf60e112f6ca0d707d1d0e  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2008-01_M5.csv  e7a4dfb540d87b50af6e93bab9034cd58a43834f9f2669e1cff108db10f0087d  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2008-01_M15.csv  4e6f96763fdfc22f3a03243455ec90d4857396065ae1f0fface8f59b0bcdff06  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2008-01_H1.csv  87ee81c7628b2391685c0f2f43d6912b16f6e5e9c338df10ca91d4c77d65702b  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2008-01_H4.csv  6a2c28f530b653a51a291a4b05e7db7fecb6fa2c5fd52ff02b439426205348ee  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2008-01_D1.csv  0d83657411905c0d148b8f84b85bb553e28fdd2610f925663388e79af9db6153  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2008-01_W1.csv  28895634903ed69c1a3425bb7de39a2003df82a7a958332706af1da97a519f94  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-01_M5.csv  d5cc1b188fbf230b24dd6b113a309f06245ed2f0260bc42e29a97e22dd4a6a74  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2008-01_M15.csv  c0fdba55f92d641919801c78e986903d6cf7fb3b9e72db3758a719c197bda886  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2008-01_H1.csv  6fb289065a934d16f7b8ad86537a43f32c19adaff745a72a591b8b151a7b271b  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2008-01_H4.csv  549eeeb42e26cf892e70a0bd0831f3590aefce0e3194e7a89ad5fea64aa98740  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2008-01_D1.csv  56564f58a859b196a52bde4643f37ef2d6ef2358ee587d9d8bfec7b28bd7d50c  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2008-01_W1.csv  29aaaff507a0ea43de3ebe43d5dbe01d6d215877f5d7b17744b93399d44af52c  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-02_M5.csv  123979f6180f177a940d6e4f1c4cd695921c4b231cb1626b7dbf2e177c451591  rows=7080  pass=True
- data/processed/xauusd_timeframes/BID_2008-02_M15.csv  e753249df72abf7fe45af2a68e60c9fed1b77750c559026f70b106c50256467c  rows=2360  pass=True
- data/processed/xauusd_timeframes/BID_2008-02_H1.csv  de776cb090569c7df0a1d959d3c79e68ad035b6fdb9c04d2a23e8525b6164cb9  rows=590  pass=True
- data/processed/xauusd_timeframes/BID_2008-02_H4.csv  d7f95d04fd1af23243d9985b1cb425960cc0dd3c8c4059ab4b432d54712e433b  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2008-02_D1.csv  5f26279b5ac5068099f9c5fd39ec401ca3593070b6148b6c8539d5ee5e8c0823  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2008-02_W1.csv  bcfdec9ca95be67c35e9522b9048ac391abff69e89aaa0cff81b617f5af997d5  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-02_M5.csv  9279732493abd193c658961eb3e213b21948b2fad241d2866fbe913c372b27fc  rows=7080  pass=True
- data/processed/xauusd_timeframes/ASK_2008-02_M15.csv  56c9fe9ec268f7eb7a8eaf0ea2de859bc90033e9ba29aec7ba89e7e5b3c9b536  rows=2360  pass=True
- data/processed/xauusd_timeframes/ASK_2008-02_H1.csv  df44ae0531eb3005a1f61e5f7738ab00e7994ff5ecd38c6de5849d73c118fbff  rows=590  pass=True
- data/processed/xauusd_timeframes/ASK_2008-02_H4.csv  8d1cfb113cd8e5a0ede60bda6d2ecaae5b96d2bd358b4c40fba6c759bfa1ad63  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2008-02_D1.csv  d249d617b5dcf6e7ade8a9cce4885c0e3485147bac6194df8a6e7017d7522ea1  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2008-02_W1.csv  11d529a722d1e5065b84f9d40b78e2753d7edf7be210c9eda7920badbb97631f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-03_M5.csv  addcc2d6cf22b8d61e787c27d4f7b79ca569f51a36c41aedbbf711ea240d01c0  rows=7356  pass=True
- data/processed/xauusd_timeframes/BID_2008-03_M15.csv  6448ca83e2ed11526ec882823ba1eee9f68dd613fada3302f722e148fd267d0d  rows=2452  pass=True
- data/processed/xauusd_timeframes/BID_2008-03_H1.csv  5d36b02afdc693c2bc61c168a7f6eedead9c24edae1a1c37672f0718bfc61161  rows=613  pass=True
- data/processed/xauusd_timeframes/BID_2008-03_H4.csv  ece173e4870c31ee1880b23616cddc41ba34a410f1024d943b4e07a321925ea4  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2008-03_D1.csv  a071c99a012460b6ab643268176a95502a206cde3589ea5b06522046c119a56f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2008-03_W1.csv  bd7f0b696da00ef6fd1d321caf3e390ab0b3f45371a0a1d183cf761016c56188  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2008-03_M5.csv  955ad3fdf0556c0123dbaefa2020ea03e9787a2dd4a7ac48389a26cafe833359  rows=7356  pass=True
- data/processed/xauusd_timeframes/ASK_2008-03_M15.csv  375ec3a7756ff23aadf4999c9030cdb0ce21569ff1291353d7324a20a4ca516b  rows=2452  pass=True
- data/processed/xauusd_timeframes/ASK_2008-03_H1.csv  c98abcf6ac6bdfd7857043d0e3e343accd84d800dfd57c347fdcf46ad056f525  rows=613  pass=True
- data/processed/xauusd_timeframes/ASK_2008-03_H4.csv  5e0b7cf320eb04c932e25ff6c17d580747ad411d637fbd318dc9e6172055b4f4  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2008-03_D1.csv  dfb3f56724a583cc5f4f323d7e7b8ee09bcaba0dc61220780add64d0f4356aa1  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2008-03_W1.csv  a5083a1187aac78205adcbbe4d093549550e92caac7dbc03a8da1fd7977a368b  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2008-04_M5.csv  d49eb9271d2a743db15eaebb54de4be403e6c558902fe6810538220aa5b2303d  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2008-04_M15.csv  25f3ab1a763d19a909a3b63aa980d66f8d3bbef9b346d5789937007fa8b8d3ab  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2008-04_H1.csv  c547989e6535dfa701108bef4055ebb056bf6b91eabd9868e712f1eabca0994e  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2008-04_H4.csv  aea092775681f38734fd4b33c1397bb914cc07a434c6ae8601343ca2ee2fd2e8  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2008-04_D1.csv  892e0290ad004ad1c7ecc86833545f7c248b9d87b710b082ac3e55c3671caf99  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2008-04_W1.csv  17b130d745c8e37e40ea2911e9681abdab46f0eac28ff45bf7aec6b94f84b84d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-04_M5.csv  0f9dcd660fc4daa4f2bb12d04d63c22f42a45f6a1cf0503ca9bde71bc848976b  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2008-04_M15.csv  cf7c3edb9ce39a78d47875770c87efbaa616d6a615b93b5068363b09b23cf1d0  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2008-04_H1.csv  ec6847787c4f97cbcb0a342256f2d08871eb804ac6fc89a977435651baa02c0c  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2008-04_H4.csv  13d51ac461de13bde22b79dabfd604c68760ec0c035a57a0154bce05c601ddcd  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2008-04_D1.csv  eae5d8d34ca40ed0c94c92d9be51baf428f510dc3f8611023c7d8e085561587c  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2008-04_W1.csv  2049a66b083ef01c1393741ebacc338e60b8abc8ba52aa52c66ccfa64d6b5227  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-05_M5.csv  632c4bfce722d8e3a40fe8578d06f3a2fdd33d7ac69c7e70765007d3eded416d  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2008-05_M15.csv  0453e7f8c04223d6c68e7b200c35bc339a857510479c0296420db707ef0c9a49  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2008-05_H1.csv  27183ced4d6903be9f864eea8f05601e27740acc91647320a30afcc9ebe5cd85  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2008-05_H4.csv  777107276436ff173841040ad8cc48613faf60d790415ae195b1828cdef4bda4  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2008-05_D1.csv  63fdb1bcefbe63ce90ba0da2da26e78fc0189ba06ace883a9b8230f7fa4af896  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2008-05_W1.csv  0087bf856beec6304e823f8c4b18d433df1e0b79eebfebd5c80d787ecf96ff83  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-05_M5.csv  83378e0ba3fe7a24cfe3c4053feec9d9fdc3a52396b60cef448cb957951bfc77  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2008-05_M15.csv  610d7482d21102d6ea3a6dd1359f72d603df9e2c8a30f58dad3fc48dc529083a  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2008-05_H1.csv  0a5ba0b3edbe609560d9b2130edcd17d7a87d5978a5025d37ebbb726074ccb79  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2008-05_H4.csv  4012b328d84badeffdf7ab9e8bcafc756b3d3ee2e9df789c4f27dbc61a401558  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2008-05_D1.csv  d1bdbf2616ad6e3d055098852b12a80c41f3d01f62dcf594171d7726d7224a99  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2008-05_W1.csv  7dba88bbe183ff069f4b8b36de9f545cf5d9ad3d8203a2801b72bcb6c8d79edb  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-06_M5.csv  9fddedc815c2f33a1d65c72bd57fe31e217b16cf57658a21f97b07496218ad6e  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2008-06_M15.csv  2efa543ea80bf198de8d03a40bcde84243560e70057440620a23852a2aee3519  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2008-06_H1.csv  04da2c6ab6b1c6607c9b48da416f3ef75af3aa2856254826ee17df101fbce7fa  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2008-06_H4.csv  18cf55410aea75c7e8fbcfcbdceeabbc0983a1d0a3763777d0625da5beedd6ee  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2008-06_D1.csv  f7629acebbeaddbedae71fcb62d0618394061f8559d9f412098bcd98ef4d9234  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2008-06_W1.csv  4239e044c5714ef70b1f24a2422b81e211b155ea7672325c531d49ae762765ba  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2008-06_M5.csv  9649da8b1e8d5a346f2274104b84d9c1c81e1a521f804af19780f61f909e4db1  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2008-06_M15.csv  51f61e4b3c631861d81ecdc68f012946c4465cba0877eefb16d4ee88dcda5e80  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2008-06_H1.csv  f4b56b2217edbefe972bba912a77c19dc2eae2ab4560da32c90d9c55c52f65cf  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2008-06_H4.csv  d6bbe0c2e8a4ca59c68807749650fb65498ea636707ca4a0101fd1386e106bd8  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2008-06_D1.csv  f0b6d11ae8a3ce8f42ab10feb97cc7ac3b1fb1a326803b11af6a14f5cee7171f  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2008-06_W1.csv  54e0fd91107e558457f74870a6e1caf74707de341bea0c663e92274c98c54527  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2008-07_M5.csv  dfd4bc50d3fb5f7aeb9e68f31134cb3d1f499db5af0f211079abdb2ef338c6ab  rows=7631  pass=True
- data/processed/xauusd_timeframes/BID_2008-07_M15.csv  6c9d756848d36b0915e2164ececbe63e859dd1067481da996504b2071c5d39ff  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2008-07_H1.csv  981e6f1ad1e38bc0269f87f2619e0593df33571cc2d9f93ebe42d019e918a461  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2008-07_H4.csv  1943061d4599f846159fc0f637d938dc7ce02c50480aaa8de5ce71e64ca6a86c  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2008-07_D1.csv  cfa2599064ab351db49a30a5154c044a7ec7f51a2d2eab3cee1da28696c54d7e  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2008-07_W1.csv  6cf08d15d0f7e36e91bc3355077e0535051b9e5f75c0eff4fe7784842770a328  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-07_M5.csv  99272d17d3f46d52f8ea1f35ab9f55e6692a9423e60b75ba439ccc6541c318cb  rows=7631  pass=True
- data/processed/xauusd_timeframes/ASK_2008-07_M15.csv  bbaaa885a2ae5dfa7f3a36934ca5c96034f6a95dfdd32b746af6c687c62eeec2  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2008-07_H1.csv  f0803d986746015565de794d310572ae8ea59d22971b9eb9b1b5caa69966bca1  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2008-07_H4.csv  3a1f049d5f451dd6b06a66693ca8823eaeb99ed5eb057b4171cfac1e345c8bb1  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2008-07_D1.csv  f3d34decca9fd145a962724c5b7177475b191f8eb15fc2be9e1bdb2570a7612c  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2008-07_W1.csv  30fbd9e1bf3dff9f6a55de7f9f7cd3336f583c55d09ba31da059eb688bcc89b7  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-08_M5.csv  76e275442c32b1a15bd5408e907e02947ce2ea363a409976f9c31787d279b3b7  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2008-08_M15.csv  7eb8603d74fcd0705b9f7c566ceb10d9390f54e9ac9aadeeffb88440bf646e90  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2008-08_H1.csv  bd6bd111f7956f3aceaa0c843b423ef8fb481d9a16e835d139f8e4c4916fe992  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2008-08_H4.csv  2241c139086a900ce2c8f65ff48134e6d7010f3d4012427ad9a05201e9cf4246  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2008-08_D1.csv  1342120efebdea87e889ec2321b7d026d4dc710c99d1456a21069417d6ae3821  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2008-08_W1.csv  cfda69a1b2a9a4b88477fb66c12ca3bf87d31f8e28e756341a4afb45e5a82f84  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-08_M5.csv  e3924fafe12d4b424040becd3b956db7cb08b35ec5344ab24fc49c89555303ca  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2008-08_M15.csv  fdbd872eea33fc0acbeda75050e2390c31c8c37ff662bba28cf77bbb2bbd1cde  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2008-08_H1.csv  0138752b7d7841305fc9a4225e66632e01098524bf7ad39c592ecf410eb07709  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2008-08_H4.csv  febb860743d0bb280c193882084b8332d634089e9a6dfff34ce84484ed281f48  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2008-08_D1.csv  c0448575f10ad307a7ee60cb155fbab3d3f1ea4d0e4c8e285ae92e7aaf6948e7  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2008-08_W1.csv  ccc84f560543c4e01c7f23decdf7388198dfc87795fcf403a1276118b0986090  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-09_M5.csv  e2a1f6b0d79318c3949b14de591de153bc9abbde85359fe1039f062a4352432f  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2008-09_M15.csv  c7788f0293b8f7fb2c569312c130fc0d59508cbe7360e730b62e9bcae196c34c  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2008-09_H1.csv  842d0c6d0feed9b8d73ab9baea2889e1563350555ee4b66f5fc3eaf36cf0ef4e  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2008-09_H4.csv  e43e477931210d128e2f21ea0db4d85c9484a0fa92440926eb049bbf0e2b152b  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2008-09_D1.csv  9d74a69bfb2c266b0caf195a8b2999e1d03fa00c63d8e50ae76c124a92057a3c  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2008-09_W1.csv  5c93a8b35d416aec312b4bf793af7b85f0c45881b00085bf0abba50556f48d33  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-09_M5.csv  0861077b6cb45f14f3d759faa60174ac5d0b8e6cb838e3f86e986d17b6b73ccf  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2008-09_M15.csv  09add2f0ea29fcb4465a7c364adc5dc178a610859f7ac7333f2687f48f2f15db  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2008-09_H1.csv  041caccab080c246a03136e729f57293a161603406ef95f8b1ed18c60905b71b  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2008-09_H4.csv  db12f77aa6cc42d50cffd96c5a188cf11e82e4c3a9e646b69ace3d3579add19e  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2008-09_D1.csv  ada3a5410e333205ad61851cb5d450a9df8247104f1f799a002ee6705b7aee0c  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2008-09_W1.csv  02615ad235af6ea86ba86829aa631ffb6aff28bc4be086e8872629097222bb2d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-10_M5.csv  d17f44046d56cd65ce8cfde51e2ab1c2ab33526aa138d611bea13e723fb297ba  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2008-10_M15.csv  53da14b0359d8346e37043b9ec19ee9fdede94d61853cb5255399a39c7e6dd4a  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2008-10_H1.csv  2e8a2079be82907bebc6109e2c6a7d539d60c25088decd8d06de0e6a5c1c22a8  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2008-10_H4.csv  9ff67d36745384c72d9fd78238fff8310b4f33a346b8a32a0672100601d76767  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2008-10_D1.csv  c2c6c914f6de68a620b7cfabc453a6d605a09897c3491f0a0cc5716d68dfe05a  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2008-10_W1.csv  66e456073c963a8d679072b5a95b9d484732cfaaa09262984b05762fb2346218  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-10_M5.csv  50bbfb7080b45904f5e5a910434880a50f05625d1bdf628193f8c9c7bbc06afb  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2008-10_M15.csv  29173ac4f8c91ce5e09e85f92c247230ab804cf53b48d8b22ae65479ab159ebf  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2008-10_H1.csv  e1a679091043b4c9640dc20230a2aae8126e295e1ecba0630343e200ee05a941  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2008-10_H4.csv  73092e6ad6ee0cb9eb830e3aff5e3ef0b449a7d3fceb49b332ff11b8587c76ac  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2008-10_D1.csv  268a4c3decd4808957e59c1d4a38f94cfd87a74001608e8c690812682d903130  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2008-10_W1.csv  87da90ea70775e80118770bb134fccfd61e38ad19c0df4f326904335dfb5bb17  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-11_M5.csv  bc9b2079490d8e1ed2b92e0a62d28e151c7c003dd7cdfb06aba9b4347143c17d  rows=7104  pass=True
- data/processed/xauusd_timeframes/BID_2008-11_M15.csv  f35cfe17007df351d93e1a343834756bf4af87e3f9911308c0e87e40e664247a  rows=2368  pass=True
- data/processed/xauusd_timeframes/BID_2008-11_H1.csv  2c16953a95baad3ed0278136e871f617c05444a9cf439be12af13a8adaa78173  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2008-11_H4.csv  ba09d9ec982d6c7f0ec32ec296be600a777190886c599ccf3123321eb612e0f1  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2008-11_D1.csv  1e5c97a27b70b31d16006731d16869a18e3bc900eefa0aee07334914085c10c9  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2008-11_W1.csv  06cee0744edaf7361ab97c734c5ee64e081a535d5edc14af808179ec8209a6eb  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-11_M5.csv  a1330a81d9941975caf11c620508563df8717689a654d7ceb33a46ad56a12884  rows=7104  pass=True
- data/processed/xauusd_timeframes/ASK_2008-11_M15.csv  32cb02e677a0ebf796c37fde51c49d4168ccd518b1809e8cf1be50582e66b068  rows=2368  pass=True
- data/processed/xauusd_timeframes/ASK_2008-11_H1.csv  cf5b0251337b2025cf4605c9fc271406254cc52dec3ca54861fb27a16f7d6f4f  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2008-11_H4.csv  e11899015d16f32361ad776a72224ee311fadb17be47a25888fe63dd706efe1d  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2008-11_D1.csv  fc15a57552c9dc521bc0a478f6e867aa3a20268f2d545326b65241aa2b7d0550  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2008-11_W1.csv  4102fd40c7f49e977773f6223e0f256c8810cd48b0551758a36e8c8774949303  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2008-12_M5.csv  d43c42a727a32af4e781629e4fecb68b296a38334ccd38ffaf3770518f54d103  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2008-12_M15.csv  065037c4c6d7f50e66d714386871e5eec8bae00a6617a12584a6af678d2a0ab2  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2008-12_H1.csv  4e2bfd8a90b77a4018afbc10c1b4210e6bb56e1bb38ff51b5de1b9e891353195  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2008-12_H4.csv  2a2f48c7bc8fbff657074937c9b86e33146d342f01d8082e3e1e26f7e3861dae  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2008-12_D1.csv  1539a77bbb43644143d2af035dc1dc2937a4215e3bb6387cbc501b895bb305a1  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2008-12_W1.csv  baf2f360e10f6c95c021ae2fec7822a531538f06923a61131670e90c6b778edd  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2008-12_M5.csv  cb9f52d7332145db300ae29d60ce6a8b9c66b50799cea561e1fc65ddebf5ca22  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2008-12_M15.csv  e61da4082c7330112b40a68bcfe5bfb89621269c953d02dffb8e8663bcdd8003  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2008-12_H1.csv  16c490df61ad9b2308f29873da0649137bff8e07b109152f208cd67faea1c0b6  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2008-12_H4.csv  98d895448db3d3b3bb9dfbc0df916c234318801500a85ddbda2c48fae6090b37  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2008-12_D1.csv  dd0d2c7ff3f8a607763a8807d49ba5dea5a622d893f01b47cd4266dce56c5a2f  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2008-12_W1.csv  5a3f0eb27b8ba84dea8ec1b2a6c407a0bd0fdb07828a2364dc5c84c341f3de05  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-01_M5.csv  c6c209331ba2e95bce5b3932429de8543abc0245b272903733cca3a26beade4c  rows=7368  pass=True
- data/processed/xauusd_timeframes/BID_2009-01_M15.csv  28a4909c7a2a52b60c9d8d5bdd867154ea76a1787c864aeef179e59ea0fff3a5  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2009-01_H1.csv  16e7f08f624654cb0fc824a6879378ce175ac8278ff805809d826e8a8677d67c  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2009-01_H4.csv  e082a50b2d2406babe3b31d61814c8f2c40bc5c2b3876e161dfd9df0e43daa23  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-01_D1.csv  e95fa6051d39eb90ede2782c38c8516dc267fad43498fe9064a4baca347a3205  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-01_W1.csv  a504cc59c3e16c29db62a63149e13cdd4d4661c1005a9629413472ee486a2eb5  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-01_M5.csv  cfe27aea08bd145d6196a480449c2b801d42e55fc3f6696cc2382107248950ac  rows=7368  pass=True
- data/processed/xauusd_timeframes/ASK_2009-01_M15.csv  65b58eb301c7b49d24a9dee2b66f438e5819af8c546b35e1311d69017b954d3e  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2009-01_H1.csv  83671218167c98ce637b1ef4fc041a66b96faf907f53f0bc6239e8f8c39cfa38  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2009-01_H4.csv  778acce0697011edbe655b59e16af4da84af3dae0113a264bdc934c23d67d5eb  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-01_D1.csv  110926894c29063eecf681f6a23021c456a181c0b83836a1575d1046fc322e70  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-01_W1.csv  8b865e83b9818dcd51a6c5c1f41bc23274117d3d46853878b6b6ecf5b823084f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-02_M5.csv  a65e7aa4fa374c797d10cba8ba8843172f7dc5f9e0363dec771021caab034919  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2009-02_M15.csv  326e81e76e4633e5dc3de56fe945bdbd04d51d212b106e8be6584c0529c365f8  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2009-02_H1.csv  f7d7714d1460e49ba699fcd7938414110a3854a4ab6b8c01270a8d7c6b93f6fb  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2009-02_H4.csv  76052e0d0100df4010e9ab6f91504bf19c6eb99da1dc121ff598eca09f5eda38  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2009-02_D1.csv  357b2c1e14e3c261b3148ad1a1e116c61502c1841bcb32e3a148cf18dee03bc3  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2009-02_W1.csv  5a1fed11789a384a82d1e741a456f8ed01e4a5350667cee4fbaf779562f81cbf  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-02_M5.csv  4f1613fad9b16cbac3061e541e2fffacf1359fd124903e1abbd32bc3a21de0f4  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2009-02_M15.csv  30fd44ac0bfd359b590b7ed8dca5bd0d4b28b56e6a4c9b2dd0feb0f86e729d41  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2009-02_H1.csv  311dcdb9af31432f954169f00e0f77d6a9a65ab68d2f7a4de123237305c91510  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2009-02_H4.csv  980d0edf3ccb61642cd346d1f9bb1bea22a4d324b724b92528d02b14fa734a76  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2009-02_D1.csv  3d7ea9569afb56957265229263c07e19eccef8043b81f68deef366e2d50e7818  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2009-02_W1.csv  982f3ece96dc2d7f3c87f181e21b2f876b85a643a6dbca556797876bd84e581a  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-03_M5.csv  1af49bddf8f91230f1ac0996f10b47fe2d4af5fe64351c561d4d28654cdf9c2b  rows=7644  pass=True
- data/processed/xauusd_timeframes/BID_2009-03_M15.csv  2cce8cf4f87d298c567a2f67ee8a997bfc31d2f7f4780b9c52ae9ef246c42471  rows=2548  pass=True
- data/processed/xauusd_timeframes/BID_2009-03_H1.csv  ac3d6793ced3564125a0cd1074a017617a2b33f394f6448450fe77fe279555e1  rows=637  pass=True
- data/processed/xauusd_timeframes/BID_2009-03_H4.csv  c0f154e662cbb432541aca0992829d04bbb6dd15256a74139e6db64119717d13  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2009-03_D1.csv  b3f9835a94a5a0075c5729602d9afefaa682edaac38a61a17600f9740a998223  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2009-03_W1.csv  9ca02ad21f556f1e1cf1e082cf1665396bcd3a9ffa712bf528b0e13ed02bbb82  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2009-03_M5.csv  05a5f173b5b6cef2e4324f2127badcf62a55f738d6bac813a6ae670aee240b35  rows=7644  pass=True
- data/processed/xauusd_timeframes/ASK_2009-03_M15.csv  072f073cea5e7f5608284857b9c82c2af287bf10d705fc45b0d2adf499573ae0  rows=2548  pass=True
- data/processed/xauusd_timeframes/ASK_2009-03_H1.csv  1254c0a558acc647e0318d55f6623b5cafb87af7db1b9196dbe555c3230a94bc  rows=637  pass=True
- data/processed/xauusd_timeframes/ASK_2009-03_H4.csv  bc7a08aad7182184a8f5adbd35fb23da6cebf9c02fadad7db231f3dac5ccb96f  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2009-03_D1.csv  e81eb7992aa376493f0cc5e85fb3155a46ffa720231f1d6219c18e9a610a5639  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2009-03_W1.csv  d445c2a8e4f0ec7afde1fc80d697f11df80375dcd7eea859dce20f1add379b7c  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2009-04_M5.csv  884c47e4bdd5d468f363b2aa075378c77a1a6c7964b65d524c10dd35fa43ef90  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2009-04_M15.csv  53ea17c40a5dd075bbb44d56e8cdfa7c15155f3984a32c8cc0c3bcd471d69c55  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2009-04_H1.csv  661d9f01ff93c392318ee6fbd050de70e75ddd8be3650da82e2d1a57943ed20b  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2009-04_H4.csv  9c2de531b113cfe0d1df44d3d6011af4d51778eb32837a2953ade6f0d4bf190e  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-04_D1.csv  864c18d80bc166bbd3f806a34cb12f1f3d6cbb9b20df30e41931ee12bc0db534  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-04_W1.csv  85d3074c333fef161a1c82957ec9768a13399f80af571deffef36f7f21032e28  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-04_M5.csv  2519752561da703347870b5ea6d740d9b47f9642421ac1c81f5bdf9fe35ca99e  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2009-04_M15.csv  cf6706f8a8684da442450ff4a2562a307add41a2e6e0808620c8d474d36faffa  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2009-04_H1.csv  9b298d81bb965ab929511f07fd4e628d38ac096d42499fadc36dd137762cc48b  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2009-04_H4.csv  b235b86d2011522c340c982db2113059a07ad2d6cf17dac8bcce6b51e65a662e  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-04_D1.csv  a3d918ce5052f53b7841d8d2a1b172211533c262ec14557379dd23ffc8b4629b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-04_W1.csv  f217b098bbdd05f0c11543b963aeafd597e5e838e2b561ff1655c1bff532a2b8  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-05_M5.csv  5198a9ff35a7caa9d7e3e10162231a1ddd12fd308790ba79c9946ef26f8e6f96  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2009-05_M15.csv  f92540b2c13460d3f9cae430952d43aba05999d9d1a02012c2c09ae679175f11  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2009-05_H1.csv  ce977ebbe64192816873f7390a223e5d9564e5362dfef5ed985d5a6f2b88388b  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2009-05_H4.csv  4f3ca90b8df1b19dd389aca0a63854912c29beedaed7dd6a08ec90b09be103ff  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-05_D1.csv  3d28f731b9456e6e547da8308121822dc4a7611b4efe737881ccf1d2f546233f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-05_W1.csv  fbd0517c9d8fb49a1fb790c9d0cd948a4830871c174283dde73bc32de5c4e4f7  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-05_M5.csv  908e95f293aa9038254dc58271c56a2fa644825fabb429e981b4169590c85625  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2009-05_M15.csv  bc664c7d94edb63b8f18e1990137904ebc4d369263e826bc6a9a8a98eb0f646c  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2009-05_H1.csv  bc6d9f73010ca1502e94dee04d3684f58814a6b124f50fd5c3fbdc1a7bdad333  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2009-05_H4.csv  c007f632f8099581505e6a66d62030c9f29b1453e2d85635435faf684c6bfe68  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-05_D1.csv  342bb3fc026466d0c5cc0a633dbd697f2e8b1e9a6bfa1d23269c5c3b0800efe1  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-05_W1.csv  5a18d3a64d2984b49acc65f1cd3305766212cd10b71d3f4fcc44e8347e70b2eb  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-06_M5.csv  7988e1deba2be42612c73bb964c74c5021a64295b0782b374fde8bb72a226c5a  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2009-06_M15.csv  b3d67ee26d78d675d39196adb40101b5fc3faef3a6beb4d1af051cb20c26adcf  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2009-06_H1.csv  3254b9cc9af2d265c2eeefc5d18106b7eafabdd3c62359a33ac3c7e146d158a6  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2009-06_H4.csv  ad21c7656bf39e85b9d845f09cb2e9450661f80ec26eebea2f627826b2fa7f01  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-06_D1.csv  1564b0b635cf4626bc9dbafade307d1a844eaab3385cf00d0a2049a3548e38da  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-06_W1.csv  02b8557ea331c8934787c331d79363b50acb137e71aa6b5fd98882102569ffab  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-06_M5.csv  815b706e12010cf73ec047b7ba555e2b40a2df09ca61781ea05b1d57d47c99d2  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2009-06_M15.csv  9c01c29d843cc03822d8116ec12f7859a864334412af947e5a80411a8bcc6d5d  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2009-06_H1.csv  06b42032091d1724f89db18dfc5b568c865483367596befd49c61e1bfd2cc7e6  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2009-06_H4.csv  e15a57966e6ec871e14b85afc2357673177631aeff97eb8c0288c3d4d7b60450  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-06_D1.csv  e73620b879dcb3153f0d97cf4b90bb45d58073941cc79df8dba13af07ac60d15  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-06_W1.csv  d48d1928fb0481b4e700d3e8eeea9f4bd7322bcf27e8a0f6b72a4373e341080f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-07_M5.csv  17cf20b7f85b00f930a20df0cb97a918732a586228c8a1aa895b51f2ad052305  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2009-07_M15.csv  5cb8b2a78954b96cad897bba5eeac1d8821650589263e5d240fea5268153aaa2  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2009-07_H1.csv  e1d022a2d9f73b2b8557b24d020088d12472b0ac82ae1eeaaac04fa3022236e2  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2009-07_H4.csv  8e33ea3701f04f872351162af9fe64ade0f8ad0b1b48ab322e478daf6a74bda9  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2009-07_D1.csv  6aa4d4465a52bcd9236a87cf6306bcfc7665d2a49c76b6a3755db7918310eb5c  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2009-07_W1.csv  b15cbafae732f59b8811fa6e846fb9d53e519440dd3f20e43c26705b1cd41a63  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-07_M5.csv  d9112649d4a8faab2230887af0588bb520f69fd0cd348a1be52365df9a1adb7f  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2009-07_M15.csv  e26dd530e3a3b8646f2034cd83d6ded7926cfd1d062b48e2ab463a83d49a8488  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2009-07_H1.csv  50271db1e564491c0968f302a6cc64d68a38145971708229f9ee60860b4d5950  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2009-07_H4.csv  aafb99c713608eb7b1c6d6d5e70bde2bc9e60c3ea778fe88d1db38858e5906f6  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2009-07_D1.csv  d22e189a826fb342efe95580632ab5cf26f85bd72bdd1dfd6f7b6ff684626000  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2009-07_W1.csv  0ed83b5de77e6568fe406632be35a3ad8a8f0d9770eb7c95546da75a43a93e46  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-08_M5.csv  9b38487a5b99ea423c5b0e10fbc87075c20e66314397f3121a778d5e763cbb6f  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2009-08_M15.csv  8fc778649a3f243d2f86555b416ee474f54c83bd0ddd498ca5be8c5b772fd5de  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2009-08_H1.csv  cb9463d39967e0f43b25d0f884983037a12ea9a9f746115a671e95f8d2a20dfe  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2009-08_H4.csv  0545c862f2fea4348dbefdc191e5c7fda442ca7d3850fb7962361383599f9c8d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-08_D1.csv  f7b207bb7f10c1a6bd319482cead03e59c6610533d5d2d001e724dec724770ce  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-08_W1.csv  bc6ad85d00443f86c053736d04ca90be52e8f6b4d2848e2188900c15531daffd  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2009-08_M5.csv  eadf6547d2886b5833870b1227e3e58698d868a33e6d5fb2173773ddb8a20cb6  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2009-08_M15.csv  d6444adf549fc7ac8491350e396dae313d7c7b721472b01e81ffa3fa1c4a0e24  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2009-08_H1.csv  840adfc84b78dd046493f2e8003145a95e10ea35069f09c56ddca5b800b76f10  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2009-08_H4.csv  407eb9e8c7aae2b38a25212d3fad3dac51d0565a1872013e1bb5624206519f8d  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-08_D1.csv  5cea5ce1753ebed45f578ff25bb52855bc56e0c6f689a6bae0329a02618e4c9e  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-08_W1.csv  5086a5f97e11115727638383d37e9fafb881c95bb1b9b8917c09a394bd8e29fe  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2009-09_M5.csv  22350a4fd8bb54a7d8248ab44ff240f85ab217e499095d35558423a93a059f2a  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2009-09_M15.csv  3b6af18328667caa2863d6a24a74a7777c11c03238e1e494e6704c40850e33e0  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2009-09_H1.csv  e5c3ca22f5fffb4c6cc2a84b7dd8bd10a9fbfcb184f13f0b1da7189b75776075  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2009-09_H4.csv  6d99c072e3b3fca1da62e6e68e1ea935b0b8a3129e50d548f0b4290b04242971  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-09_D1.csv  85da16ffb3ae7fe1de2905ba4253e5300d144646588e2870389b90e21132eb87  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-09_W1.csv  00499b2fb4635359a76d5b38b64d7157848c061989695adaada55e551895950b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-09_M5.csv  32e8b7778add61561efb751fdf4a5e852fd0b53e21d7a7d4b32ef14ff238aee4  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2009-09_M15.csv  df178c4e452616370b91add455db5926579cc9d3a56dc86e780e4ebb8704b317  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2009-09_H1.csv  ea342400df00c467d0eca2ffe19ab30d029d514e2c2b7c414babaf7934d72264  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2009-09_H4.csv  1b210cec9cf9349c7344f6613ff1b222e6bb6865c5afa86f49299ade3dd2d676  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-09_D1.csv  888724f0fa7e029eeda14ab17a560f7706abe59cfab600ea6a533bb2b91080c7  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-09_W1.csv  6422cc6797ae186a3d62354d01878851edc4e21dbdbf1c37ea601ce0c4448bf6  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-10_M5.csv  9cc23e0dd7a8d15ca6ea0f4904de0650fc4613f1781581698a12e3bfdf47261f  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2009-10_M15.csv  7a39194fbb8c42c4579d92ab2677260814d32a2eca5821b48bff013b08bf7052  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2009-10_H1.csv  61f887a90ea7c982bff42b9901c62628fc0f6870737f04192b09b7b7c1ce2c1f  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2009-10_H4.csv  cece490ae7d607e8dfbb5d221f83e55f834f7865ce19494db4bea86cc2b40038  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-10_D1.csv  a12035a5a91c13b4cb67ed00cb37ed4e94861a668c785cd30289b0e6e56eee3c  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-10_W1.csv  2a17a77a9a44120d0583f9d5215d5111927162d30d15eb306aec0d845b957992  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-10_M5.csv  20a7a4526880ed30d85558e9121b41c131df8845ad661df24176fee64a2acae1  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2009-10_M15.csv  5ac2d0ba5050f12b3d6ad179e8a996422f99a3f5f156ce9ec8678429d3944828  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2009-10_H1.csv  17ce157a6e19ac72e47b8e314138872c5071dfd6d779c8742932c94d1316cfd5  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2009-10_H4.csv  eb31ae322d96dea9fe93e7a179edc53d7a2a490e9300dea27b2978439843738b  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-10_D1.csv  adb5b5e902824b4a3564454ef9cf5ef9fc6f4672d4d444ab4aca29522917eaea  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-10_W1.csv  1af6aa26190eb6cc553e4c408af5cb91c4e397cfa20db2f270329260f6f34a2f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2009-11_M5.csv  4196935ffe9a4693d783a73db163116ea842372db0b51a01281c65e62669a7fe  rows=7391  pass=True
- data/processed/xauusd_timeframes/BID_2009-11_M15.csv  59cdf7ab9fb0c76a91a1a8098b8c81ed6b6621359f8fb1d842ca8a1582cbbbe3  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2009-11_H1.csv  9eee657e1456c980d9136c2ffc464ce21ddebaea0d8a0d6c1617c65314143295  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2009-11_H4.csv  851a987f737639e04ad8ff747d280fb2ec22806750bce930abc6cdc0f6c06ca6  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2009-11_D1.csv  8eecfeceee80dd2ef59a13dbe4744a037bc75be59eb848ff73c5d22a13a92096  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2009-11_W1.csv  626756feca1a999e2cb54305e5a9274834135194e5a09e0490fde4a744bbb96f  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2009-11_M5.csv  5f938fa6c8bd7c36df897f49cd6a0e9cddd45d870cb56653f19b79f73be1c1dc  rows=7391  pass=True
- data/processed/xauusd_timeframes/ASK_2009-11_M15.csv  3f79753bab62580caff07a4c75b2deb4f39196fb3ed0f28222e87fab4f9a7b5d  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2009-11_H1.csv  c70fa19021a02b427596b32fbe7b8c7df4ba3e8b2b2281ff41a41e37c29e7c04  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2009-11_H4.csv  800d6e92a0669155022dbd6160c66816d8b9014aad53d4ee10dc0abe3f5ba2b4  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2009-11_D1.csv  70098aee27450735f6302cf47ad04c2125ca98e60c73a519d398610b01e827f3  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2009-11_W1.csv  80122f96456a609531f707de1688e22a7a835d788f1bd40453fb5694b104753e  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2009-12_M5.csv  0a24cf8d2bb928c77eef5e1dd35e71bf3d1fd296cfa9f95674da2b3689b921c3  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2009-12_M15.csv  94df62febbb44f6b8eac3e432a666bec4b7a1b56584818b1ec47201f01d182c4  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2009-12_H1.csv  347f977095d588ffc1cd11bb395e28fbfd552c491875e6554f0b24c4f7278ca8  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2009-12_H4.csv  2083355ebd59659e13eac0723f7032b1ca01337adb13c1edf7d6569ad4089ffe  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2009-12_D1.csv  f3d956b56d7480d24a24a068ba7a5644428ad2a6e49c748efebb34416def52b1  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2009-12_W1.csv  aa9a763de0250804fdd1df4bed4f5cf7dbd267fba34af77e4d3ce3fcb86fc892  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2009-12_M5.csv  388ae989fb261520962f4c217ffcdb8e645b409d994dd0f8dd380d9d4889bde8  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2009-12_M15.csv  3dfdcd1ca937042381e220a09bd93935593f82f5acfc3076d42577e7383899e7  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2009-12_H1.csv  2c2e2540f8faec572ea1679e93b5afec2e965ab98c6e63bb4f081a5efa79c160  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2009-12_H4.csv  a05087e2052608fe12d0877094e83816ad23d0cd460ec34c1fcb073a13d43ac6  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2009-12_D1.csv  dffe9bcfd2c94455081dc8e5fa20c224610741c69768f3487f1a4e1c0f55ba04  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2009-12_W1.csv  4da07a390df8b3bdbf070bd5608e59a006aa72beedb20c27246383af2ae1b3fb  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-01_M5.csv  a22eb2704b28471caa64543241a165a2cd9bb091f3950f0c1c3a840681f3ca17  rows=7368  pass=True
- data/processed/xauusd_timeframes/BID_2010-01_M15.csv  0972886afe8a9a491af233f3b5603e3c186854a55b15bd43edeb18af538243f2  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2010-01_H1.csv  e059bb3c44b31eaeeeaeb066409ba40e944464a0873eddebd9a0f4f34f6b416c  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2010-01_H4.csv  2243ca161ca398148382388aaf0f584c564610e7a934ee4de2185d72f9d8aef0  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-01_D1.csv  e648d1cf07e7e78a772aa7b6e3e3909f2bd4f80c213d12eabd16a05354bbf55c  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-01_W1.csv  90a01cfb79f26745c9c4f31e35549cc347fa36ab293ae896ccd0c49f6b24f827  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-01_M5.csv  2ca59e355f6db45dcd923a3ea6333b8b000c3cecde0b15cccdd22b3e1151e59a  rows=7368  pass=True
- data/processed/xauusd_timeframes/ASK_2010-01_M15.csv  250ab8a9de210d7d98dcf18eda05dbd8df37648a97059cb7c81f9de06c30e599  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2010-01_H1.csv  24e9a2d98a4f0dd44df1e565f17d62f95dcb0ebb7210951f20a60cd710993c0a  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2010-01_H4.csv  64b8a413ee02d645813e9709302af66a51fc5af755f3f91835c2d95b6cdafb06  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-01_D1.csv  929d443ec34bdf6a4bbf5e166a65a16b7e67ce8e59c249bebb27cc72098e0d21  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-01_W1.csv  80bcd858957cf8764a1d2d0d02303f2a145a2c0fb656714bd6006e3d94e80a5f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-02_M5.csv  e82c309f47c802580d3254e306b945f08aaaa1c9e39d92b5d70b016c62aa1a13  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2010-02_M15.csv  cdfe69c3dae690fca7cfe83a35ff95ed523a900ef5de44660a22c80419fff002  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2010-02_H1.csv  fbbaea4226e0e493c521ef3bbbc9d575d1f1fa4d24ac5c994f5c48c5c6043b20  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2010-02_H4.csv  afa23841f7d613a420045ab527a17649f5d52453fb561da8275b06a52427ffdd  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2010-02_D1.csv  977b10a1565f5ab417cfaab2dfca0f532b9c9510d610a846d283ec94e4586649  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2010-02_W1.csv  d1efb23658fd553915779f199ea4f33d8d442cc2440295dd189e5c60c72f0e7b  rows=4  pass=True
- data/processed/xauusd_timeframes/ASK_2010-02_M5.csv  88764f91a80302ce2091798146e94e1d6aa0adf759940133046afc29fc6eff28  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2010-02_M15.csv  41bd3660a5dc683128e44d6a458f9633ad3a7e32c0ac09f8f52cf6cb6063efb9  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2010-02_H1.csv  7dcabf1bca992d0885bd6097acc7b172f50c2e4281ce6999743c436e82d251df  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2010-02_H4.csv  fb6515e8190017248764a90a253a290ead7c57b687e584113e3f10a44f8d10a8  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2010-02_D1.csv  555717dbaa7872ffb912f9d803698a3574a1ca4c2284e2892a9bb1b0e0fa6687  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2010-02_W1.csv  473a983dcf0dd13b8b64362e7646c5e0201ae7d85b2bd5d846543969a7e1102d  rows=4  pass=True
- data/processed/xauusd_timeframes/BID_2010-03_M5.csv  dd095c987fa6415fcdd0844142c7f18d91b00c26720366e0e10c41f1b0cc12a5  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2010-03_M15.csv  044250969854d4b2e3d3dcd78c2c6025185ce49d45df4f91453a4b90b961180b  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2010-03_H1.csv  1966e4c392d30e352a1fe37ad815cacc640f55e8fd67ae7c4ee71d75c7d47486  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2010-03_H4.csv  ec8c334f3c6c0fd8aa7f275eceb5a114d1933e16bb8b3dc5b699cbc472c22060  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2010-03_D1.csv  c51da29c6fb66553309b20cc9cdfd027bec1bddbb0ff75d215939d34e961c780  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2010-03_W1.csv  e112685fa810c31170f8c1bd066025700538190f4ee5ea1e28e168c311976d7f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-03_M5.csv  af2ad3dcac61ddc6943931907cac58b9921c867d7e8300dd2e0c1ed36ef4ac03  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2010-03_M15.csv  4dab9c4286c4d9c7858fe45176d9c6591154cdbcc4eca9c38d06c2cfc4dcb9ed  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2010-03_H1.csv  0e9e681afd50b42aec00c46459195938493f2b056c58a33cf48a30dc673a5c4c  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2010-03_H4.csv  898e032e519222ae18caaf83a319d5d2dbae8545c72d51720654c79c43720fa0  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2010-03_D1.csv  efa79dfc7607401cc1cfb7b1217dc38b5aa95053ce83139053da37daae107372  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2010-03_W1.csv  07dd6f9cc69331f6122ab50c9fd8db8473167e58dc6f35c47c83b7f209d2648d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-04_M5.csv  8a4c181a0d2996c4e5accaecffb024c0e765e468360fcb2769324d475b9c437f  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2010-04_M15.csv  d0890c7025043d72c48100cbea092f0886b0a0fd7aea44fe5cf37bd548f91a85  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2010-04_H1.csv  6bd1521d7033efcf2a9c45ce96fcdf08d6bd6e2b394e069962c4a171fd79311a  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2010-04_H4.csv  e55be9b0d78265d3423a9a9e8b8f7f4368f6fc54e675292edef829195d858972  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-04_D1.csv  311cf2a7b68ac1ef860be8dca2d0aee09b17ee98c16e4f42b7546bf2afb4b46b  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-04_W1.csv  11efc0d1fd29bf649f26505cec7569333fcfb3181151748533ff460510bc6e95  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-04_M5.csv  441a9b4cca4b6a6ebf749bb51f4da742df50269ac1d29cb1bcee09d46fd7ce61  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2010-04_M15.csv  887457d6b7e14d8f91aa2ae0759ee2c60cf9e50bc0a34c21048f1a45d1ea627b  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2010-04_H1.csv  88c046dc6acd173849a45a3e5b14d131d3b9f06e243d0b02527ab25ab5841c25  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2010-04_H4.csv  8878e7fbbb015a013ffda6e1cf7dbf58df369ff4348ceac9b177a05fd438810b  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-04_D1.csv  4a79cc9d07fc1d4aa86ba1befdbc8986b22bcf714f0da2b8e86be8c45cf5485b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-04_W1.csv  7d5a61948cfe186b181d401613488075a5dcf76ab0ab99c39d3b9f5151e7ad2d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-05_M5.csv  1d4de8659c78cb680be70b36821d055871d658d1932fb6599b1a6e045917f096  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2010-05_M15.csv  3bb2d31666372aac890e2ac3e8d3db5279776256d2b9842130fec0e769531bc0  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2010-05_H1.csv  160b3be31f8399663a4280a3a862865545d7f37d5fb2dc3c46e5fb4ebe74539f  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2010-05_H4.csv  f8611c99a4578bdefccb421c00b9ca6da65a0196d558b2748af332659f71ff75  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-05_D1.csv  907dcb49c3e0b9215bef00ed8681283e78377437c0c483da4821715b68b7b22e  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-05_W1.csv  a7c0c6c0f074547da00a0565d3443b15304861e2ad3f73b22eee9fb337d8ead1  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2010-05_M5.csv  05fbe3a83277a711b16ee19d71a308d92f230ab1341cd9167a074cc3f2044764  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2010-05_M15.csv  6798b98eb8f914fff50c98d4308b875d8add301253e4ae7d9d7b5039e421d525  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2010-05_H1.csv  4a0747fc9d0379182291ce7553600d8d83796cf867c5f9e300245da22fc901e3  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2010-05_H4.csv  150540e74af4e02ddf9c4b3e69b9e8aa20df06cacec78a527cf436caf346eb3a  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-05_D1.csv  1ba3dbd729b1eab7ac10b287386ee2d390e612e6eff09753640181311dbc39cd  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-05_W1.csv  1f9b0ab102dceeadd842b58a661bfab67e78d5a5da3aa4ef6ff193deee8d626c  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2010-06_M5.csv  07e0e39ea34da502e841bcf20f175fa28422a9940acff470a6258233ab41ee93  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2010-06_M15.csv  22067b0f38a975c42fe8fae6284c90f3b210538a954d392fe1fbf2eec76beb18  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2010-06_H1.csv  e1d96db4090ca5c360328fd0152639284585238126558199a792f7f47da0a0f2  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2010-06_H4.csv  5cc5e5e243b2f3c44f274820b4d5ef319840a397f88b7f08a7877b7bb71fde45  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-06_D1.csv  11d9441c00b540d43f86ae69ef7e70f432b890da2820633419005abfac719dca  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-06_W1.csv  a1a304237d5f550b89be4dad673b28891e9e4c53caee1b39e4d8cf841a251709  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-06_M5.csv  8cd67ecc10361159d1636d26bd5b2af7588f2d909f59d4ef0c06443f87680ed3  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2010-06_M15.csv  637e1823b57021404187556e23b4ddc1ae07026ee6dd8340a7f2cc599710ca97  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2010-06_H1.csv  f092a270a0c093b96c16a29ad118e2e7e6681f857bc8bcfb28290c5b5a83a836  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2010-06_H4.csv  87d1803a89ae765a67f0ba0d5662af72756d649e3f1c764919ac394a376dfd22  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-06_D1.csv  8b40a3f5d3f292bd157113615380da3c9650a160bc75b76d1c54bb478f2c2f74  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-06_W1.csv  a7038759b9433f46fad169843a6df6c7641202c13536ca3f1e29238d8f560316  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-07_M5.csv  aacd06050159fb7b932ffe8f825a3a0a1d3fa937d8380f429f69b312cd6a674a  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2010-07_M15.csv  5c411fcb03bd2b7a325e52548cb28dd636b028493b21a083322b0f12e569f414  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2010-07_H1.csv  5b451db1b8cf0264b4918acf114ced98f5f954e6414ebf58efe2a2ac58040668  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2010-07_H4.csv  d7ed5eda0522d7f30aaa6dcf020c98476572c87eb27d958825545447acace298  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-07_D1.csv  0c12d9ab8c726e475a8f24aac47900f3419f326bd9f65957c721d44469db5bea  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-07_W1.csv  b275ffd0574f04bee0de81aa21308792b7406e69962c5650b43d38b8686f9d75  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-07_M5.csv  dc3108e83732b632ab624008fa63585dc6c905b2312bb64f7d9262a8a9ffc943  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2010-07_M15.csv  9212c334c03cc075d8a4272288d2a29e89ac055151d99f9bf8ec18e78f030d58  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2010-07_H1.csv  b107c13212434cd1088b8371c24c0f2f8c2d5de59beb73f288d280e39fdbb14a  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2010-07_H4.csv  76984ee3cb220fcce6ac7c1943b23be7311397bf4c13f1e9be56734978f9e24b  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-07_D1.csv  21c6b901ef5ed96191e52aa0c44ea832d5bc3930abe067fa64345a1c00a960b0  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-07_W1.csv  5fbb8b194c89a1fedf3cde0d5aa66c41c03ca210981968c7e97177e993498bed  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-08_M5.csv  c675e3ccc3ae73d24462f6b0484bccd1dcb2b8adf8e9a5f4aa7bc8873df0896d  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2010-08_M15.csv  6628f3f311f9e5de74692a45e20b00436c2cdbaf16b0bba512424c06dabc4107  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2010-08_H1.csv  10f19067dc67b188116540f1508c20bed616aac515c7960430f7487df1af9936  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2010-08_H4.csv  aa2383b0a3d156d9967c9c83012b8915200181ce6e9b57f0f897128c9a83b51d  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2010-08_D1.csv  3c7bed1b013b1e58172400cda9488227d4c52f455dda84578ff8ba6761bb4fac  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2010-08_W1.csv  5a7789d9e5ac213a1f76b6849c57f817711a90a7320ead25ab51a9fcc21ec62d  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2010-08_M5.csv  754ebb4fc852a32b7555f50781cdf131b3da23f36eb85f1ae261198c649202d6  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2010-08_M15.csv  00b94113a6e1dec77beea457d74e69b3917d319a05c550d0015efccad0cd5864  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2010-08_H1.csv  9833055f356787b73860d2b9f79c1202db94970a79a927cb97445880c6714345  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2010-08_H4.csv  4493be2a03455c104af8cb12d8672c9d2743448ec0e531226f4b2fa86c9c3d54  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2010-08_D1.csv  b0b6a08ab063cc06532fcde7b69bb2b24fd2b4e42abe698db88689cd088e3968  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2010-08_W1.csv  d0ca54ff5cc60a146f79cf8d6dc105868c3d5eac5bffbb9355e0f7dbbe353361  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2010-09_M5.csv  5fd0202bd6b6145864319873d29d60ccef6d12fab6a3069cbb0481e4d493286a  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2010-09_M15.csv  b30baa46b2d1f0d6c250925b612903ee25dd731a960201f1c27ce24fbc2b811a  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2010-09_H1.csv  8e7eefa76492b4d775e93b88933ea3c297b5444989646b91ad0ba8b95c3171d2  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2010-09_H4.csv  660f0fec88d362d1e4cb17c39f74d642b36058e39d718f43884987b95a357963  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-09_D1.csv  5fe923ed657e50e0d5159abe81a110ee01102f9d57f11328571a4c54b3185bf7  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-09_W1.csv  a782e316de883e16c223b331ab82755bacd577cdd2bb59044a8dee0a2ef6fe14  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-09_M5.csv  fe26422d556fefb630847b212e96a9eb81ce567f08c6075658b73403cdd9b334  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2010-09_M15.csv  ecf674ed1dc8615251c9cd2b689f8247ba53d7a98ed6ac59f4cf96074711b6e4  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2010-09_H1.csv  682bd8c4a9886a611d44aea698324022d28191859f76bfb03d2c99e0f76f060d  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2010-09_H4.csv  7d36d34410be531b79ea2f73879da7c4424efc9508ebd90f78ccafeba4be65f5  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-09_D1.csv  153fc629302dbed23b9595b13e6f95f92a6845ddf0e80b63687ccc7dd6376790  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-09_W1.csv  9c4d45e6bbc3248a2dc89361710b660333b1ed1e6fcab00462affd587bb38dcc  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-10_M5.csv  bf1c17b91bce563e5799f958a60da7176d60318877f230bbe667d677e558f2e3  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2010-10_M15.csv  03b657943b16b9f9b75c26bf714d0c55f4cb9141345ccda5de78a084fa4e990f  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2010-10_H1.csv  f453ab4b413447f213189792861b7819497255c1ec59fffcb0bb96182248c0b5  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2010-10_H4.csv  fe5453f6dd382ad859eeddd979f90a02b5a617906a4ddaccb33db7e9a13bbcbd  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-10_D1.csv  42f84d67d8a1edc9143cb6dd6add0f000f88d957c9fe91b2230e6e7cc6b2a52b  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-10_W1.csv  c0fb0f37aeace14c94d21238f8d429b802ad97f5e3b2abb7737d75cc988bafba  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-10_M5.csv  dda687d4153eb27a072bf1079662e238cdfdf91dc0ceb0ce0e6ed25b8c9c262a  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2010-10_M15.csv  375801dd408c5f7104fb0d6160d85e89d1e4a4a6957de80f09c672160634214f  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2010-10_H1.csv  8f9c60717c5c9550cd348e0b8b84dc6033dd791cc0c4af2265a72acfc968e24a  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2010-10_H4.csv  1beb06d1bec77bb6f620d8d291fb31ab30e6ca20bd478de22891cf7e6711fbea  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-10_D1.csv  da6c482e4afd0f208331a4a2e3ca24c8efebd539252e3cde9b7b3f493d32d308  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-10_W1.csv  7e8bcf387f2a4bb82fbec5d1dbc85d9d32a5f705ccec98fcd76dbc9d8f209ee3  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-11_M5.csv  6d969c4097449b147eb56fee9d4a110bc73fb0ac24781153946068be8988bdb1  rows=7380  pass=True
- data/processed/xauusd_timeframes/BID_2010-11_M15.csv  8d1b689b8add2df8c00e72af5b22e084bdf702abb47e58cf8e68d2272222e80e  rows=2460  pass=True
- data/processed/xauusd_timeframes/BID_2010-11_H1.csv  4dec637865737d0633213c6d62e124be92a2539b0b54aa5e12f20e762e6fe6f7  rows=615  pass=True
- data/processed/xauusd_timeframes/BID_2010-11_H4.csv  64c7f7488bbc8b22d5505c57e9386f10e0c27c43710c197d1b99624ab5ed854e  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2010-11_D1.csv  1641acd056dda26fa61ceb705b8508452bbe6300821b40a0518563a3565c4515  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2010-11_W1.csv  15793c603762a920bf1f39c0fb7192aa3b07692b0a56bd90ef915cc0e5b0ce0d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-11_M5.csv  5f17304afef31a1a3c3c832cde400e448044b10c0609d6ca83e45e319eb6b9f0  rows=7380  pass=True
- data/processed/xauusd_timeframes/ASK_2010-11_M15.csv  f317c5e230a3fa29d09584f863e3d47bc5eb88eee09e042982c75a47abb0e873  rows=2460  pass=True
- data/processed/xauusd_timeframes/ASK_2010-11_H1.csv  0799fdbdfca42a471f219af9d945f9e09487de3689727d45db67a8ce2f6d4616  rows=615  pass=True
- data/processed/xauusd_timeframes/ASK_2010-11_H4.csv  8927a29823d602f9765418421835bc93b2a068410120df7476b4acc8ceb6bf60  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2010-11_D1.csv  4886c1140bbdf8e49c273e2de743b879b9731413512fcb63624517c9c644aedd  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2010-11_W1.csv  1076a4e848cfdb725ba3e31f3761e17aa22703465922d8456a352c0b6996dbae  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2010-12_M5.csv  4628af858f6cdf7683b6c685b0a223c585b1e34708ef74d2b084720a259c39e9  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2010-12_M15.csv  fe9e66c22224769c90828d35598f6ce7d848ac1d095ccc7bf4534000d8dbf84b  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2010-12_H1.csv  73f1d631382e7e22b2c69f040d18ac5cd6878e85172a49eaa898a6650aaa4b6e  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2010-12_H4.csv  5cbc3e7d5176ce641682d7eccaab1faa22607c94342ccede3bcd8a9c1df3bb4c  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2010-12_D1.csv  ae67dab599bb312067018e7cc5dfcdc7e51a0a8d556e3eb074f9216f3a9ee1aa  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2010-12_W1.csv  f03b0cf3564ca0d4de8c539696b2f72c135e8b4c84e5c2c44dddfc38b299c7b4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2010-12_M5.csv  0421c02e3e96cd40c84ee117895952d3722ba7f9620c67da1dc0c530436dfca8  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2010-12_M15.csv  c3443501836cfffaf54ded38028ae31f9b838d86cd1aece80a069067fa8b2a8b  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2010-12_H1.csv  ee6955561d126a30750c38fbd511ff4359c3056054bc3dc751ceceefc9f8ed09  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2010-12_H4.csv  fd56239e1b35be2f1e2d384f1f8e40d668c1271d10ac5862e27e89b91dbcd6ce  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2010-12_D1.csv  75d196b0606ee836909455af8e89a599e24315d7751fcdf16876a189404742aa  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2010-12_W1.csv  bca796f0ddba8bec0bf290a9e07e115c74feb2cd9ae78cf2d456606d3d1f9f4e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-01_M5.csv  4357cadb8a1281f416914b4aea8165ad1916aaccccb83af8b640f57cd893deb9  rows=7392  pass=True
- data/processed/xauusd_timeframes/BID_2011-01_M15.csv  233d1e4329e13c868f372fcba66edb339a69717c9fe5b8000cd344bd65df68cf  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2011-01_H1.csv  23ae8f61e091b37ce9bb623908d6522ddf88b172ebfc1bf76a5ec9131f25a13a  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2011-01_H4.csv  f124cf161c2e4871b8ce0ea77d83dc093a161e0b06ce308e1784e846bdd12788  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2011-01_D1.csv  664848c18e2aae8b23d3af356210bdf3b66e40ed43107a05f3ea2bf574dfb835  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2011-01_W1.csv  12dad240a31c72463144b32d271287b9f1ccbae76ea53a8202e50b2fc4ff8318  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2011-01_M5.csv  dd31e3dfe0d7ce35b44c2d4f24ace133e2c0507a1e87bba491868f87b70cd46d  rows=7392  pass=True
- data/processed/xauusd_timeframes/ASK_2011-01_M15.csv  ff007f44766b080e615b6d5cf3925ef6e28d9a382712491fc86b5fc41781edd2  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2011-01_H1.csv  f1362f46c4d9b1be84fba13dde6cc9e186a082d0d8fb237747321a27f6d970a6  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2011-01_H4.csv  f5d9d3d4e659eb303da95a3e8cfb628421c958a0a39e3d2b01789e23e8e3181d  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2011-01_D1.csv  027991b1cd773ecccdeb8c86671250b130bdc7e8c7aeddee1075e616d069ed25  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2011-01_W1.csv  c581f3550a9393ed6a5540c19e714bbbb3cdb94935ffd09fc1795d128a4672e4  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2011-02_M5.csv  c01eb9b9bb87bca2968edc3afffafbc0cb00bc38153b9c9e5f8ef11e3a0f2497  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2011-02_M15.csv  4ee6f09faf8236f3cb87135eaa72ec2a9a73f74badced9cbe9330d61c5ca6bc8  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2011-02_H1.csv  dcf7260e124427341764938ed59ca081516b3bc27c0e857a54195519497dd35f  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2011-02_H4.csv  896b61c4bbf7316f03ed7874d047e54816a988f51b29d13738f239402bf7a395  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2011-02_D1.csv  6390b6e6a63f15f37e91b3d4b7b21c7d2b15cfaa31b6942527c0f0478a2f339d  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2011-02_W1.csv  1e790f6eb387637b0d9dc0a465350eee7a367b72a07120836e88a3ee732a3844  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-02_M5.csv  3c05b3adc3d1dce2d919870b25bfd5c9bd2b2f86100f3df864ac34641358f42a  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2011-02_M15.csv  3de20b343b9a055d6552bdb92879470dffc6502e41066d1178e2d6909ba5c59a  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2011-02_H1.csv  2a5a9a2d2eb9662ab583ec21a8ca6b5260f51609e341303d884359d95ba41845  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2011-02_H4.csv  0dfa8acd4d99cff377b43cabed5d883e81f80e3d3a7cae69a0bc888b98566fa4  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2011-02_D1.csv  d84f8a633c210682946ed4e18315690b1755ad25cd28d931434072f90921197e  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2011-02_W1.csv  1e1e735a28ad79669b3e161b7ae5d4625bad2bbd1fb280339a4dbdd04ec36d25  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-03_M5.csv  ee0ec601586bdd886f65a573f630fa09bcbd27ee7afd5ec37f5ff500ee1f9c29  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2011-03_M15.csv  e5d96b790951e94e01343e1bf8ea9bc29c66a817df81e45f95673fed4a81a3b1  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2011-03_H1.csv  803396898e8d2ef2466acfa866d67de61de396f95b1ab309dda0ec98912f4f6b  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2011-03_H4.csv  e5c04ab9f9588289c469dcacd6f2e04bcda655a3f113723604c0a21791ef6070  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2011-03_D1.csv  5bede033e58f48493e8108d23477c7a1ef03ab581a19d585d851339b5f13ec79  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2011-03_W1.csv  b1f1b7f11584c5acef5b9fd128f13b413d003d9a28ef9f1d5db91117197e1322  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-03_M5.csv  d661fb0056e27536495133a6d468786840bc6165e5eb472aa408a12083f59444  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2011-03_M15.csv  3b02af8d8a098637afb9eb256c0ee27e3a1d86e577d4b0fdee46782d6754c8b9  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2011-03_H1.csv  4a844cc21f0eea07d20d06c0d1696578990cc72f7d8a139d9039a16918d85b9f  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2011-03_H4.csv  33115c46398cd319517bf0be867b2baf1513e13100e13fed47ab6f6ba39ad77a  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2011-03_D1.csv  a09e19cd59431f856db9160bb3d34fe7cd52bef2de329e19da37548ca3bf4db2  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2011-03_W1.csv  38bf63b3f0c40f3aa50f505495e723b7ce12f446b3c1169aa7f0ed52a941cb18  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-04_M5.csv  0e717b50a81150b41465f95a6d2bfb76ad53c7a63e2f27f7e5e770f0192097b8  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2011-04_M15.csv  41c1829981f5a40ae1775343d9c129ed8acae9d108b6abba74d8e4e72df1b07d  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2011-04_H1.csv  df614342ba354f15408328cc4d9246c69773f6cee90055138c0c34209cb0a31e  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2011-04_H4.csv  46da03e45835ff5f79bd239d8b8c94249b4e727508ac893745bf66aaa0384a5f  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2011-04_D1.csv  7e3959573b6998ba4d2b0f4a87ae3cb9a7bd13b3f9299236a4c30f69e13b680e  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2011-04_W1.csv  6c2516b1ce238abfd2129d9a673d41b0739b3e64e14507b145e6c64ae53f8bb1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-04_M5.csv  3bbda805b7c9262e901811754316e23d451f65a88ad58e46518ad26ed4c16f24  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2011-04_M15.csv  81fe40f895c218e8e6e41d0fc797ff59e0a957d91c3f18fccba81255fcf67c8c  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2011-04_H1.csv  be4bf5ee2a4ac4167b180202a70e09fc87984403255e5924a81f82a35264ec7a  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2011-04_H4.csv  65ac48ddd8d10476e19a2ae14e9a67f4f0a9d1488b8793c1697364202c7d58f8  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2011-04_D1.csv  18a01c0986c60079f4e3fa59ba663a2609bbf643864107b86eac0f08c50c02a4  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2011-04_W1.csv  a3eb31b350cea3d3e3f5a5f276944668fe62249dcc7792f21cbf1e5505c8f735  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-05_M5.csv  e7c928ea8ea365d8d446ea08c585ffe0b949bd8293498d714e58d349900529ba  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2011-05_M15.csv  ff7c4482d8abe516f02abba859d461498125c00364435ace9e77617804b45d5c  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2011-05_H1.csv  12ade9ec473b1ff043dddd1b04645a44702ddd5eaf71a5b1a87667d8cf48e78b  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2011-05_H4.csv  38cec90c35170d4d26685037db423148a791734fcfbc263c4d6b6524eeb88402  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2011-05_D1.csv  4e9dcd711ce3a9987bd54bdb84ff2102ca3b2e1ccded3ac6581d0afef42bba51  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2011-05_W1.csv  aa6c03e4e6724ba334e518c89aa49522d6f8ecf2f093e658f3db50dfd7a72f78  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2011-05_M5.csv  0f3ceb8dced55551a104c9718b066ccd779ed355a8e64f549b6e440b60c53aee  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2011-05_M15.csv  c9b28181e08e40f0ea1d71c2489da4c85abc1507b32bafbddce3081fd2d0240f  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2011-05_H1.csv  5ef1eb8b2cbd123644e0aff35c541ebcdbf8fa6ef9c2fd4c51cd00da19667936  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2011-05_H4.csv  8ed07a2492288832a21ecb7fea0ca2f23df2f7df851dfaa0edee1899679914b8  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2011-05_D1.csv  110b7417692260e5fd332db9233735437dabe70eec4ab3b9203ccc4dc2a02a14  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2011-05_W1.csv  3c5d3762adff0b681ee11e80bea9108b717239bb3b97f3ed5825a4854c6e247c  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2011-06_M5.csv  d1321c8264a7dbb08d7009197ba9869dbcc0e0a66ad5d14e930b010974f21f71  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2011-06_M15.csv  23ec6272d76f0d386bdf34341bb806919182ee353e522cb9123286ba60092a7f  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2011-06_H1.csv  61d2c57d486e62f7973cc6e6c7e0c6255cbdf4e01b245b423fcc18bfaaf55743  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2011-06_H4.csv  739016702f839f8ac62294e44973ce70d88924193e212368ea1d0ff74b5f1153  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2011-06_D1.csv  ec3e1d403805ea469a077946057b75ac178b4306e2397678d40fc6f7d5a00d41  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2011-06_W1.csv  254d6c59df266bfc22c89903d2479588bf18522788b1b33a957961de25646941  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-06_M5.csv  075cfaabc1ede3173762be76ca90431acd5b6682ba645a2d442960d82e4ab714  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2011-06_M15.csv  95fd248308ed5735305617da1d31ca9e06e5f621cb8e060427c971db56586172  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2011-06_H1.csv  3a95004b025ebb886142355e32552ebb71d1c7854602d65ed1cdbd41fe56556c  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2011-06_H4.csv  7f54ccf5a93d7e96534df5654f75c4260ed5d43b3efdf414e0a56589ddfbdc47  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2011-06_D1.csv  0e3ea4298fa8da19eaf3b322ac9bf67154d642a783cf9dd1dd3ae46e9754430a  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2011-06_W1.csv  dcbe5141357e4d0e530553aa5a62256ad5addd555c3e102990656be3ac026f9d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-07_M5.csv  53cfa8aaa1d402f53817a22d51f8cc9bb9fe20355bd22bff9b850de04b76771e  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2011-07_M15.csv  b4aed55504a3047aea52f0d68e2b886cfbf91a9abed81dfc74516f95dc652b6b  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2011-07_H1.csv  da3a369071fb1b4ce122b35a37d3a4ec347b6c05bf7af2b2322d6064eb0317fc  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2011-07_H4.csv  c0486621e18136ab8fa67fa5a299d4a38db0b28f07d5620977d4a094d90b24ac  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2011-07_D1.csv  e1eac7c00b418dc6033a3d5672fead89365f349066a2cf5b5881b21e840f83bf  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2011-07_W1.csv  31c99ec181f87e44a0fd19514ec904d3a6985632b1665e2c17cc6c9ecaf4e06e  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-07_M5.csv  beb53b358de1bbdcb56b9caed08fb95283fe438448ed834481a3b8991bd2e4e1  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2011-07_M15.csv  7e0e35d365e2a357043182eb86e2d88fdec5c5d4151f0889b62ec0cf9914cbd2  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2011-07_H1.csv  a3e31b3fb2a73d1da24edc049e672c9a2a647f0acc5d1b8e17d9c76bc75b6cd0  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2011-07_H4.csv  612c10f72ef06a58ab99d87f6e3c40f390be4205cc13902aeefd2a0c13a7b382  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2011-07_D1.csv  6d0daf47ae2c0cc338a01776958b55e8e4dc716b80075c6163a55fc877e6743b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2011-07_W1.csv  aad927fa9bdb8c4a1e826e2a707d8cbe07e5902544169a5e6cd657ac401fec44  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-08_M5.csv  cd93cf77f135b3fba7a755116c59a0a114605a41003bc79141b70b3aa2a09a65  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2011-08_M15.csv  ba799d2dde4ebee9e9c5182b506d33e943b705b7fce3dc1484162664ba934e21  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2011-08_H1.csv  df08f13c7ec45a04a128f824cee1d203afc6f5fd63f33d17eafb76b1ca8cf681  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2011-08_H4.csv  b1cf3e3b3a1ad4a7c66b1d3439ec52ec07b5b092877506f95e8fe92524c35b6e  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2011-08_D1.csv  a4452aa37dcfc04596c3fbeb4f247fa2cd4ae8df1a5813cf1eb187dd023a88d8  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2011-08_W1.csv  5478dc8df24eeb0f420563e3f0fc91cebccc31b3fb31925ebf884a772091e8b9  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-08_M5.csv  908d8ba5b23dd1275df8bb324e3a2cd76facb3efa57c87ef27f9f94f911cc375  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2011-08_M15.csv  769e1a18e01a8d7dfd2fc5dc18c8961ec108f9315fb9318e812a00eabf7b09f5  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2011-08_H1.csv  8eb4334d041568e85de57ebd318559686958f8d800aae8aa874cc1da5565736e  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2011-08_H4.csv  5efdbdbe0b78855e30449da31a80f497aa23ac55ef92a729ad2861c53d29ce32  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2011-08_D1.csv  186e99bbca5ce37bbdbda486d2b69e395181d60bc556c464585bcc5455e6e1ea  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2011-08_W1.csv  3402aa0a2ed480983b26c1bdb0695d9881eb75c3c28cacd7cdedd314f04599d2  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-09_M5.csv  94d3fd04a15b59e9cd6d200d028b367349ea2c333b9e81a7d7fc831200b8fcc4  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2011-09_M15.csv  6d61fc4a201d7ae73b2465b82b28a222c76f13c7ff085e3c93b3780fb1c1fc14  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2011-09_H1.csv  eceb182c2d42086e76b3a3ec9e665e3c90920ce03f64417c420168b2355331d8  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2011-09_H4.csv  b6669882a71bdb28a2cc091b0281e6340e97576bf30b5fd977ff48eb9461d83d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2011-09_D1.csv  d5f8c651523830231914bbd7998aabf5c2f8a04a397a10ee09b29e936ff86d1d  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2011-09_W1.csv  f3fde3b55e082301a2138a1167dcb3ed61d511cb87dd55d42ed3e074b112a982  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-09_M5.csv  4e9305553ca7d7e557b4d592062767b5c5a01a939a1a2c5742d118dca211fef8  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2011-09_M15.csv  22ca6a94020b75c94b91068af0fff96f9741fce7598062012ee3dabd5b85c290  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2011-09_H1.csv  6a62ee23a77d6a14ac791c94ecfd4e7a64e8fcb1caac5bd11bdad2764bcee3af  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2011-09_H4.csv  fc82e5f4f607d7dc7454bf55b1316c5c82b2a059a294e44246c70d535104e11a  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2011-09_D1.csv  e3fdd43f1321a60a2493da5c4acfea34b4caec6162f72cb9df19f43bfdfd3ffc  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2011-09_W1.csv  dea5cac17b8fc44573f16a18f441ea58e8a93421b0a6af901b8ff83f325ccf6b  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-10_M5.csv  bb9bf08884fae786276dbafaaeeecce0c16fe8be3733449c6070eff9d709cfc9  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2011-10_M15.csv  6b23f290c043b144e55250b886867491e541782aa146a9050cfa402914a59e81  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2011-10_H1.csv  22503a668c49781d1afce5ce27e3d6d9511d796f5f7dd0bede3f1cfa70c521d5  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2011-10_H4.csv  9761e5c1459d511af64000072cdb55b51382aa5b4176a20a90b326c493b0dc39  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2011-10_D1.csv  87ea093083c3db4e1121dc17ce72f1fcee0fc21052709428ff7c31058d179ae2  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2011-10_W1.csv  5138900a8aeb216be76308e19a65b7c9db70c16a208b9dc6c36cd3742a592bea  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2011-10_M5.csv  7bf3e8dacb4b29d408e0d8ddf81484df9605c865ee2bc439f63c4d1eecae9bf3  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2011-10_M15.csv  5c3227571a2843a2053c725af843f0cbd136f198dc8dfb4dd1c1cf4db15687f9  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2011-10_H1.csv  f27599a7abc79485b745242222fb35a325702f5d500e3719beda0c25db813596  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2011-10_H4.csv  16ddb00ff01d2f9b891f5a3f96c12d59aff6efde044ba8c8d3003fbc0933d93f  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2011-10_D1.csv  b5e334b64e5e4d554e6506a09780ac24f0be3f87b6cc833821eaec90f3d6c65e  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2011-10_W1.csv  be50b8c911cb74d05a05eedd129181fadf238a41165aecceb8885e4a6d679caf  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2011-11_M5.csv  468765128a44e788e690aac54069823e734dcd4ee967ccf87116a4f7ac0f6042  rows=7380  pass=True
- data/processed/xauusd_timeframes/BID_2011-11_M15.csv  b4b019534599e8bcea7e04c78ad619092c65a7d28649acb7a93562fc8e987616  rows=2460  pass=True
- data/processed/xauusd_timeframes/BID_2011-11_H1.csv  8a76d39479e86f38e14cdeff20e3a50bba356e7922bca516e16a7cf4675c8aed  rows=615  pass=True
- data/processed/xauusd_timeframes/BID_2011-11_H4.csv  5db9399787d89501ff95fee69b05c9067300480c47c30278eeaf4d92037829f2  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2011-11_D1.csv  af458de496af26d632b2b71d8bcf219ec75e8ff6f15818208c4e586c8a1fdf5c  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2011-11_W1.csv  4b51625581947c15f6aad6ddfda5fbdb5226e591ac1e0bb0a52836dd6bec91f5  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-11_M5.csv  9b32d71397cfa083eeb0c3ab3900412625ba38b102a096014b40f266d50e6d4d  rows=7380  pass=True
- data/processed/xauusd_timeframes/ASK_2011-11_M15.csv  c641724f77ef5d5615483a851b24b99a366abfcf4599bd64d0c062906df1b355  rows=2460  pass=True
- data/processed/xauusd_timeframes/ASK_2011-11_H1.csv  a5a58581fafe3b7889ea6158f8430c94053dfebebc227aba504e96fb6214808f  rows=615  pass=True
- data/processed/xauusd_timeframes/ASK_2011-11_H4.csv  944aa22359c9cf86a118e4dbfb30bad564028d49b5b413b90e3a69c44b39a89d  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2011-11_D1.csv  0b6fb19eaa85464b2b30b849b5b095fee842e534cd307e8f0f57ecd41fb03d42  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2011-11_W1.csv  0f8b94474e4e1d6e8203f24f869fdc17907113aac1ea136b4553d369bd5cbcb1  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2011-12_M5.csv  8d679488612ff3eda25f1b8220411de1be470b574d3e9eca4f9ef55dfb14a354  rows=7080  pass=True
- data/processed/xauusd_timeframes/BID_2011-12_M15.csv  bf88d6dfeb49a4976417f0982aaa802d05b2c7d3083fe847c330e3a667892edd  rows=2360  pass=True
- data/processed/xauusd_timeframes/BID_2011-12_H1.csv  e47addfe2257fc3357d398edc4271252522a233348751c72521725bdb6d947b6  rows=590  pass=True
- data/processed/xauusd_timeframes/BID_2011-12_H4.csv  1522a03e91b049915131951502060d39f27d31f4925baf75fe8a59e487d8197d  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2011-12_D1.csv  6e93723e779d4d92dd8b1dd2994301af20427fcc1bf4cc56524acff0831357ae  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2011-12_W1.csv  a0cfba906a9764396181857eba3e083f84ae1d560ca69917458e8a300556bee1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2011-12_M5.csv  8348ba9ae87161e73d9c2bdd9706c18f23fa5a7e3af2ae1d795257286c52ed6b  rows=7080  pass=True
- data/processed/xauusd_timeframes/ASK_2011-12_M15.csv  1a8c55473bf9be2495fa412b2b460d855838046f089ee688120f8d26385e74dc  rows=2360  pass=True
- data/processed/xauusd_timeframes/ASK_2011-12_H1.csv  f136e1f3ff0550974ac84339a122c2964ad9a17c1353f37bf3b11522b7bffba6  rows=590  pass=True
- data/processed/xauusd_timeframes/ASK_2011-12_H4.csv  85af9bcad9212a291babdc83412d3032d55a0404694e6d675c1df7f014b9056a  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2011-12_D1.csv  cee1e22095b113d0f7785f42d4061480861706c1e3b6241681c0c33ded03d87b  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2011-12_W1.csv  f2f9d8282b8ed4a45bfb9cbadf554ce6765e6c105c5e72396e08d90472edeb42  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-01_M5.csv  a9dadb318ea00413cf55e8ddea5362e549c05bcc64f33dc45ba7156d797e8f91  rows=7670  pass=True
- data/processed/xauusd_timeframes/BID_2012-01_M15.csv  a57525cd840a847aba466546f5feb3736e839eb42129f32de3f9414faf86dd51  rows=2557  pass=True
- data/processed/xauusd_timeframes/BID_2012-01_H1.csv  9a80c6fd8fa96566ddd48ac811529d8b737384794e9ed860097ce94fb9e680f4  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2012-01_H4.csv  daa334686d0fae480a79dbdd4ef594c1502a08e396a882686496e200ce812498  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2012-01_D1.csv  0052769dcedf83178bf5d79bff5ccd9b6a48795cdc0404d55455061051175a8c  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2012-01_W1.csv  f75c2ee59159725c357b9650c733796e119189961754adca0f1cae0c8fde7c10  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2012-01_M5.csv  4c87bbddd7d5f591d5ca421a470b7bee246b3cb0bf8cb5e0abef4802eea9a7f4  rows=7670  pass=True
- data/processed/xauusd_timeframes/ASK_2012-01_M15.csv  8089f63cf81e4f4f9e87d7eb9d7219fec3ace8c1b644cc4abb7e186d259e33a5  rows=2557  pass=True
- data/processed/xauusd_timeframes/ASK_2012-01_H1.csv  82d0ea9ac801a6b93235c9a80b6fc921afcd098a3d3e77efcc539e9a55a02713  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2012-01_H4.csv  dccb3742291f596eda43adbb62d41cf7015a2311b3b2d98f28f6346e0f60ef94  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2012-01_D1.csv  b424175a0f9eb9a624e92777b27624154c6e48c55ce30ed9ee73124966207de0  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2012-01_W1.csv  9eb892969a83bf5386d04f23cd11add51d2c8ac49b26e7ae350ed1d76429db45  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2012-02_M5.csv  fca1362d5a810ee95aba97389d2ecf74fb47f56ced35783add37c0c6883d3b83  rows=7104  pass=True
- data/processed/xauusd_timeframes/BID_2012-02_M15.csv  54ba6f6db0f8a887d5ed61c808293a08e20e087d9d6b21b4ddf9d1fe114cd4aa  rows=2368  pass=True
- data/processed/xauusd_timeframes/BID_2012-02_H1.csv  d67883d24deb3d9aee485f6a2978401f28f1b473dd7e179acfa7737f39ca96e7  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2012-02_H4.csv  66ec9736cf34ab5158b10add871cc723457f98eda298d34887871484a374ec99  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2012-02_D1.csv  94092e706cb8b553232f36e3a879bbdbeb5f07c989964b82578f1a4b7bffd466  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2012-02_W1.csv  7bdb3e2093be5baf651e3f28c0b1eaffe3697e8cc0327718a367658cd75dc87d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-02_M5.csv  f627973de9941b15605bcabf84281817102f1907611a8aef9437464230ed9172  rows=7104  pass=True
- data/processed/xauusd_timeframes/ASK_2012-02_M15.csv  70d925a774c73ced3401d261c6869572401584be5457fa16a33d70a83e93371e  rows=2368  pass=True
- data/processed/xauusd_timeframes/ASK_2012-02_H1.csv  6e25502fc104fcbc95280b50c6ab112754b99e1cd236d3982985b82e925d078e  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2012-02_H4.csv  c86f78c84eaf22001bc7a450a96158166f606e7c89b68d5bc8e9ebaaa0f5f2e8  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2012-02_D1.csv  bcde17f0a78f4db18e3f41c52a793e1c814f07d64b91a0695ea0012ef87b0e05  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2012-02_W1.csv  a7aa8f3f4c6006bf0e93998cbb44b57d2f4a0004b884fdbf5a4260bfbd821318  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-03_M5.csv  cd44cf5e864a89b0e43e0ecff93c9a6f2a9632554fa751bdb3914d1d0bfcc140  rows=7332  pass=True
- data/processed/xauusd_timeframes/BID_2012-03_M15.csv  a99a1617042d567ca0a7f503cde8643277b485cfc9da72dee9c1859cbf5e967e  rows=2444  pass=True
- data/processed/xauusd_timeframes/BID_2012-03_H1.csv  273958140c369165f048fa93015f2dde966932e1fb9766358a2c2ae72bab0f0a  rows=611  pass=True
- data/processed/xauusd_timeframes/BID_2012-03_H4.csv  558a8c4a57b8c6f6fba386e4f99e0eb1969d365db3c1b4bb711bbe40536260dc  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2012-03_D1.csv  9f7f9cd74fe35241ddaec06faa47e48724aec16144b5cbe2d3a41ee7c0acc723  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2012-03_W1.csv  f6d52cb61f35ff0b18ef6b290b27bcdc39a282b9f2ba84433d1d7a5b97812b7a  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-03_M5.csv  ea5dbe1f09df1112b15b633b433cc66be902e241fc3bef9d5bb33b67d0e0fea1  rows=7332  pass=True
- data/processed/xauusd_timeframes/ASK_2012-03_M15.csv  1c17a07892a81ba3be22c4033a0e47ed58d9e5a9583f5ba0740760736b581bc5  rows=2444  pass=True
- data/processed/xauusd_timeframes/ASK_2012-03_H1.csv  d64da0e8b331e34e18fb52cedbfff46b5b80198cbadf49caf3c5653bb401b159  rows=611  pass=True
- data/processed/xauusd_timeframes/ASK_2012-03_H4.csv  12e99d7b5d80dfa124d0abc7605e6412846e902ae6b30eaa0c14a6204f763ed3  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2012-03_D1.csv  44df9b4c179bb0aed127b1b6c743b599131026640856bd3f4eb8f2615e66127a  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2012-03_W1.csv  2d3617ab534949167a4bdd0e23e4e9befa30408c4174df3345091a37245bbae3  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-04_M5.csv  9a226820a1ef2f880f6d1a8072915928d4b2e826667da99875889cb58f8e75ad  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2012-04_M15.csv  b0fb2f74488e144f1145d52a594dc92f3e2ee9a6df9beaa1a8a3e8f8c401b8bb  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2012-04_H1.csv  b8d5663d6a2820c9e0903cfc368dffca37d4467e1df34b8e2e63b0a1f056f510  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2012-04_H4.csv  f7fab5dff1b26dbd89b512c1e466c6d780b27385db7c294353efd7148366b92f  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2012-04_D1.csv  ee0cc6eb97882e2a8648666fbfd556958ec7f077f376d2eb4704d95ba86c1981  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2012-04_W1.csv  833fa16a56bad23870c63ff88e703b116819ba8c0b3983ce839a07e089122874  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2012-04_M5.csv  2d5fa6590006e385253beb8d1b95f9edb3cb04a45fd36e6648c3993ac8dec27e  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2012-04_M15.csv  5a126596d1d080585e6ac8c099abb5f235cbf88f1dbe73846acaa339b3a576ee  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2012-04_H1.csv  707fa4efe96b5c212bb14808aabce9bb85d96cfbbaf40e4f4fae112eaaaa0a92  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2012-04_H4.csv  0ae9cab074a14f7b2275e166f12966e1bd46bdb51ac9edc625bbbd8af60e484e  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2012-04_D1.csv  aa57e9207a5c59c7693dbee61ba15cd24cbdde22b665ef046a6c7b377f38bf13  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2012-04_W1.csv  87ca27dbfd5aee933fbd31d3242f4e7401c5bc7137186e4e77c13f54cdd1051b  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2012-05_M5.csv  5f12c00d404a853f2972086f606c8c0ef19d0573fddd12a90f8ebdf2b2472773  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2012-05_M15.csv  b3cb7cba66a98aa68fcf4e2905ceaa316c26709ee00cb3fe4415c84f034bca2b  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2012-05_H1.csv  ea0fba60c75969d1466148736b69c205cafa1e6b19dbd6a54b8ec86804e2a490  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2012-05_H4.csv  fc1622463950d4de8942f1935e932368963553fcfcef88671ed6f2b1414593a9  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2012-05_D1.csv  049ea4543c3bdcc4cf2c201aa435d91adeddde0a95d01fc52d11ad3774f79335  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2012-05_W1.csv  444027306cf26b2ed41c89bee5b4733ce510616e65f5a497fcb3879cdbacc1d2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-05_M5.csv  d74a91b4ceb4b87519b22c5a85b256438de64ed63bf6d5235ef6ffd87287e4d8  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2012-05_M15.csv  2fd211df06c2394f9f1c4869181f91f56e711b1ccf10b10b8a80d6a23321d41b  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2012-05_H1.csv  fee28821f32efb746d15d422ecc34444d18a7cbd470e58a507c86d4f4ce09966  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2012-05_H4.csv  91f8ec47d9ecb6bc0b0127d319287e3ce801ac9290298bba60856c35635086de  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2012-05_D1.csv  1cdee660cc7ca6ea071e2384c31f86f8dd15ea4038b69fb15039999281bab004  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2012-05_W1.csv  1acb2ac5b308e1c50b683f288fec91f9606ba7f8cca2c91fe3d4a713a3506c0a  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-06_M5.csv  5d1112445e930a0068748b464ba6e73ebab0b41e629dd5ef4a486a12498853ad  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2012-06_M15.csv  48890844263659308def9aa583b70f660b15650f29d05ea9565621db833ae2f8  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2012-06_H1.csv  181bb04d6e6151b17105460035456719b8757a44adeb8cd38eda58669643b7ea  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2012-06_H4.csv  f0a29653d76bb2d3e2015e94c9ac173839644143c6269e03a5d048d71ee04b07  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2012-06_D1.csv  e0b32352e350742855725a54f4905c81bdd9675fb0acb0ad163df673acc27053  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2012-06_W1.csv  323dcfa5cf8cb658534ecb355b46a271a4ad4f734930bb682af84ff2bb867ffd  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-06_M5.csv  cb68646c21e556bab3bd888cccf115d815870d3e748d58841ac3786508221a42  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2012-06_M15.csv  a04ab07da94fcd430db2f5c6182ae531108d1aba0fb16c02d6bc18c46b362cef  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2012-06_H1.csv  cc76b3de90bcdede449852e36eaf9575d6e90a42065dcda0cbbd5407d152bda6  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2012-06_H4.csv  9a480e4b39011f7d635c429e5bc118398d830bafe835b14e2927017bfed1da26  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2012-06_D1.csv  c4d5c7dd6e0812adc70e49c3ceb6ceab35257d0473c28e14ad9dcbaefc86c86a  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2012-06_W1.csv  6b2947fa340b05a47030ca0328695b1ed80d105041ee297841338f1ff62368a0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-07_M5.csv  d7d5918727dc645aa71ca857ed72a78608c0458587f266ab6d5f55bab94aa58c  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2012-07_M15.csv  a53da53afd9dc366b741cae1c2d033072c0c1092e5e783c26aeb74cc8de97119  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2012-07_H1.csv  8eed78df12ef9c95c341fd0e2bb09cda2c4bf8a874102738cfb27ffc57d2ec27  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2012-07_H4.csv  06ed7572275d3ca2174e9c9796c8892a9b39b697051669e25befeac9f5dbabd6  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2012-07_D1.csv  e27b3f01132ba0b09784bed5e568b516ebcdf6d59c1a5889be625c4b885f39af  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2012-07_W1.csv  2838a66d9d25e49fb77e5536beced3292f6b95c482d5a81accddf3c2241e58ff  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2012-07_M5.csv  ef0ba5390cf7058460b935d3a9fe2a913d181e8d0881b3591965935d6c6f3a44  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2012-07_M15.csv  96258b5396af0fb284e45b156fe6caf5ebcbf0d5097bf42350bdf44d45493294  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2012-07_H1.csv  2260e725611602f649c7625acb9ad1c67e2c4099f0132099907d3e9165b2b560  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2012-07_H4.csv  e8b0d44027673838a811ccfd1350a460f77b74439cbd9f64e899e7a7306eecd5  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2012-07_D1.csv  4ebdd7696455903c46101257250f71f22b9533ac1105213c915abba9e9bfc814  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2012-07_W1.csv  6ddd3a69795200f4cd8731500fdd7492fdaedf2e1ddacec220b249cd698ccee2  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2012-08_M5.csv  6e4f373cc9177fe4e5049f36ac3b7014e0790ab51478e1b399fd40b9db08222f  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2012-08_M15.csv  830f8b92c4628234d93af7d224a9f0196c7066f2bfc0e1c674f98967433b8b26  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2012-08_H1.csv  a6f019915d1f496d35d1a68ec4751786ecc35afe13253aca6cffd1fe841d3aa0  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2012-08_H4.csv  50ec65ccfef62d21a4801906d86a9bfaa6b82b9265027ca56d022c64e2b398f5  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2012-08_D1.csv  82cebb9a71626a1a7a62243a4e47b4f02ea8fe1db4a50169ac8d5d449d00fd82  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2012-08_W1.csv  bab73cf5a542c5202bee7d6fcd6378f7ff21ab2a7a17f5709d51289c1b073de4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-08_M5.csv  ebf673c91e2e7967180453812b0fc9cd9b508775c56e0de32b05521ff29f6cff  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2012-08_M15.csv  d7a57c29959a07db4266d460da536a033bedc30ce24afb5ed6e230ffd6977323  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2012-08_H1.csv  7cc418bec4775beee02dd72d30ffb7d985ef02ecadae73e4ee698069513dca7f  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2012-08_H4.csv  eb7d2a1483f7c02643d7455bc393a374301165b8a5a6b84bff2384a46453c552  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2012-08_D1.csv  28b0fea055bf373f71a5d618dec2ded08917382238b144ca2aa66cb8567b5107  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2012-08_W1.csv  0033a52fc52fc75f6b9050480e211348ec17706224bdcc8f06dc72fa6d0b1fb1  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-09_M5.csv  c8252f05e5e9fa1daabb97f4468509fa1ed29f409c57573aff12d9f2af7e2f05  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2012-09_M15.csv  da157ab80fcec7a3565ac6ddd2ab17fba706f925fcf87b08fe870d3c6423f179  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2012-09_H1.csv  8f7c1f0e4ffc90fd4d410180dba3863f14ba7a45a886235e428bedd868ca2ed6  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2012-09_H4.csv  8bab9b0a7a8cdddbee7ccc01f36668fba0ec36a1b85a18cd040d86116a747664  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2012-09_D1.csv  c708c987811a39fffea33158a05100a1f9db584f20e30ebe3f0740f2dbd38edf  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2012-09_W1.csv  2b361d0eb45a1639dba334aef40da5f867222a9dce82b5a37f6dac4474bc920a  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-09_M5.csv  7bfe980467903353d7f64c5e99f49871a1cf0332c4fa01464cdef67b61556752  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2012-09_M15.csv  dbb38856d2aa7f98c05564774aa1151ad02cc6785a0d5a8725b42fb2d7401316  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2012-09_H1.csv  37377e5f6d317a92ccc93b4e4645bf34a576d6433cb1d1522db25d92b8102a53  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2012-09_H4.csv  2bd49117c6fce100e15dd98cf902e205569ce335ba3f05fce6f97f1509c382c3  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2012-09_D1.csv  efe5457c25826ad579b510dfde61e209d7c5afd1f56fc424d30c9709b2ce2096  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2012-09_W1.csv  a4350521063593ecd2720d03654d192981b69ba135b817514cd63dbf3400d2aa  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-10_M5.csv  dda681f51adb8616401693f15a6d287e727aa23bc7827617e9ff79b493593f2d  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2012-10_M15.csv  7c8bc71b39fa7d5dc5c7ebc9a1a33c5a21e7ad480e1bd024036de2077df256c0  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2012-10_H1.csv  ee797dfc3db1966f054f01a4be61e55b71f1eae1a83f576e3db9dd7fae2b5719  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2012-10_H4.csv  8e7294b66aee19f2ce4f807a878c2bb3525eb0ed78cb2f60d5f792079b631778  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2012-10_D1.csv  60af2950cfa6c89dc32e3576cc62956963a6cac2527b80ee4853b8c353986100  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2012-10_W1.csv  4cd96d1255f0ad19ea4257afad5d857beff3b4df4c66cdb622b83e0d92e3a97f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-10_M5.csv  e04ab97471308e27e9c9a3a964d68cab9fe09d96b6de91d21602f98f1114d167  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2012-10_M15.csv  a647143c8672d86b7439ee317c13415df3e3d716baf37e89d1e06fa319239360  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2012-10_H1.csv  958bf02e3fc3aba0878b471238783947e8ea526866af0f8b64827d0c73a8ad5f  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2012-10_H4.csv  ededb6701cb7ccf642a2f6d2d33a4f5586731df84ac2d8b6a85609d01b99985b  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2012-10_D1.csv  dba520cd54470d06a2c2c74e31e1dab35095305ab3338a25f37b587d013e0b4e  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2012-10_W1.csv  9290e198bd958cfe23f3e21fa47b627dbfd1c6734490ace3eebf655d4cda9745  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-11_M5.csv  ac0ef266913944a6a7f96071d786dd43c6aad6e482baff0329fc5844cfd2102b  rows=7356  pass=True
- data/processed/xauusd_timeframes/BID_2012-11_M15.csv  f24d8ab2de195c87cf1206b5eca52cf2499445ae37d97e9926625d6b17deb943  rows=2452  pass=True
- data/processed/xauusd_timeframes/BID_2012-11_H1.csv  0bd01bad8d5b55ce3e468aab180949ff3e2aa568a042aec25bf1d70d0701ff7d  rows=613  pass=True
- data/processed/xauusd_timeframes/BID_2012-11_H4.csv  3421a4390e55ac514f9d3a038ee808e91e9117c9aee3f6c4f4fdb7b029d1b4d8  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2012-11_D1.csv  8ebed571375df2542b7db27a01e7f14eff1054a4397dca68414ee8d5d7af2f8d  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2012-11_W1.csv  8b4dd2479276d5697faf0134f16ee30a5f1168a357583b05f3b267784147ea50  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2012-11_M5.csv  afa147f33d3ddc14c30ea12f334e63adf9f4b46fa812b1dd88608d7453ab0c00  rows=7356  pass=True
- data/processed/xauusd_timeframes/ASK_2012-11_M15.csv  d1750d4d944a69532dc9e97bb8f9dae1d3c79c1792c63091fc99fd1c0a6d09b4  rows=2452  pass=True
- data/processed/xauusd_timeframes/ASK_2012-11_H1.csv  79c08c50cad5c959509203314a6e1589293b166063386dd00faf0ff5a3c4695b  rows=613  pass=True
- data/processed/xauusd_timeframes/ASK_2012-11_H4.csv  6b0589b8019da280987cabf04b244115d1d593bafa1ecfcd8300fc810f38eafc  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2012-11_D1.csv  1ba841110f5c03f1d32dbb3e8412b8e25fb7d2bf3871a92d95ac39640a661d7d  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2012-11_W1.csv  760ec97cff1a6a82ed39603c87161cbd0a2474419704168fe1548c78944cbd99  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2012-12_M5.csv  77b4e5e09f1059f1638ed4c551229d1be2ba719ae51709c83275c75093e70e55  rows=7044  pass=True
- data/processed/xauusd_timeframes/BID_2012-12_M15.csv  5105ca6bfb034639efffa7389056cd36dc7f4cc84e2dc26a7d67ea59c6895f2e  rows=2348  pass=True
- data/processed/xauusd_timeframes/BID_2012-12_H1.csv  b273c66cf185d3ef2e41727894bc5c7ba96aadaad32d55d72f368f07b9df504d  rows=587  pass=True
- data/processed/xauusd_timeframes/BID_2012-12_H4.csv  44e6522d2aa6d5047b5ebf5125b61259ab33c7dbf658506896d9c5827d36a91c  rows=149  pass=True
- data/processed/xauusd_timeframes/BID_2012-12_D1.csv  afadbe860d357b61e5ddae580968d33a18231404d4611b2de4d3527813cd44e1  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2012-12_W1.csv  c1feedadd0d837167447db3c80e25d7d4c996f429c010d04b071d50bd965d05f  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2012-12_M5.csv  37997e8466c4a2ca84330b342a0d794c3664fd5415fcf1ab1bacd5f704a53cc0  rows=7044  pass=True
- data/processed/xauusd_timeframes/ASK_2012-12_M15.csv  d13d94f2722b68ff73b44372df8be4a5a8b28f96b608b92f9a509e8d7703578f  rows=2348  pass=True
- data/processed/xauusd_timeframes/ASK_2012-12_H1.csv  196f3f77e5ba6a4a337cb4dc86bf0ba97f8664211dee32e8e3f2654a9f3c9edd  rows=587  pass=True
- data/processed/xauusd_timeframes/ASK_2012-12_H4.csv  bf058f2964fd6b5372658bc43ee9580be6966111b39b7daf8cb5c96b189bae9b  rows=149  pass=True
- data/processed/xauusd_timeframes/ASK_2012-12_D1.csv  361b4d24cc8e4d3d4087b0fc70e68d340d5fe9a2b993b3d12b7b08cdd8c1348f  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2012-12_W1.csv  83c9210b1f34c9f1049f3c03d96e5a7a185ec45320651546c31ef4ccdb3a4b38  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2013-01_M5.csv  eba8d306dd07bd4a2575a52c7d75e4d5c5ec423811cfc34f9f69bd3dae8dfae1  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2013-01_M15.csv  8a9398e78892a4ea872955dbd56d4f412cfe7daf2ae33ee7dd1735b6e22b800b  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2013-01_H1.csv  b4bf4cf4df1186a37d1812cab4ef1667c2409164d38f14777efdbfc388a371e7  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2013-01_H4.csv  fc90bc51f943fdd6577c12b4bc72a2527499467f6b59c46bbb5ebfe4379b5098  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2013-01_D1.csv  6461a59046c49b23072b641263c9ea78dc74db7deb8c000ae71a20d1258c53f7  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2013-01_W1.csv  baacc475636a05ee5ca8f209cb3fa332e041d55215104d8e4ca9e59ba5895097  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-01_M5.csv  97028bf0580afb31faa0061bd3838a5a23da61c778d3504ebf779b446444912b  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2013-01_M15.csv  5e8f331c75e97a30559fba5720b2b6b343a3834589d042d5d69eb085a8ed04e3  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2013-01_H1.csv  10528c9ed3e9347ec78405f05e4af853613f0f8fe846ea210a342ee5fd0f3845  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2013-01_H4.csv  e03d94fb8ac64ffd99f122d609ae90d349f2b70195a23715e07c0e9ac5e5d985  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2013-01_D1.csv  83edd56bd13fbb220e2da1738c66ed6a49731356a6d16199af79e08d89f317d9  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2013-01_W1.csv  0f69b72be24530bb7a5f2a3a24a5873873e61f1121cd3f64aa950c90a849e2ff  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-02_M5.csv  c69cd828aedbcb907ea9a1322c4b7b8693b7cfcce65b4d6905479fdb58481044  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2013-02_M15.csv  7c811358f33e23a6598da28ee4c460fd862da99a131e32e473531d2c29800ce8  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2013-02_H1.csv  c64188d7a7dac34d722a7db4c841af7bff61958d7264d94db80f36a0f870b0e8  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2013-02_H4.csv  3bccef47825f809cefa06d8309eed1a052661598d48a8a0f0fe96f5791a39cbb  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2013-02_D1.csv  d3abf499c0106e28ef7d8599a3b7442a42a3a7c971f221e2e1a08e44e6be524c  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2013-02_W1.csv  b0bbdad335dc3f89364706209e705ec1c25c489f7c59af5a5e494957133d2c06  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-02_M5.csv  e4e7b58a883c8ffa2c6d25c6b1d28655c6bc083ddd9916822de53a19debf48c3  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2013-02_M15.csv  a508d4e2c39b19aad36c9eeb3ceb7cd558f32b887a79544bbb8486d9dd531686  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2013-02_H1.csv  224e4cdc954e86d6c01219f9ce30f41dcc8b39d0df5cbcda0c3482461623c93a  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2013-02_H4.csv  fbb3b2ccbbeaae49cee4abde1afbcd470cd8544e42d40301db8d1c52dd9b375f  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2013-02_D1.csv  a6f182758d747e1023cde5427daf9f4f7b47f910ff109c8b9cc4ab408fd688ed  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2013-02_W1.csv  eedaa99e4c4bec7305d3b2551c0a75503a9eb10e74286181978bb02088cb2bc6  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-03_M5.csv  9d398a944a72189672f0b18ad0ce7281a9e9af9001632651d5c111e7d51bc1b6  rows=7044  pass=True
- data/processed/xauusd_timeframes/BID_2013-03_M15.csv  9178f17666cdd04b0aefb3f421a4ba4877b2c511ae2b36916669bc11d5f3893d  rows=2348  pass=True
- data/processed/xauusd_timeframes/BID_2013-03_H1.csv  c1172cfdca43fc0ef346f56c9df7ca79f0edea0eb9433cb4c62088850e28135a  rows=587  pass=True
- data/processed/xauusd_timeframes/BID_2013-03_H4.csv  9616096739178729a56098025cf391a0d46ec33083f51040d4c1668346bcc4a1  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2013-03_D1.csv  384c83338c8095d170b67df2c260a0d687eb860fecee6fcb609b06d51da5c41a  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2013-03_W1.csv  61811f22635bca4a5b032c593ef098449c4cde41ce43f70ae5edd5bb146a76ad  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-03_M5.csv  83bd8fe7a563789dedb9882bbbbb7ab8e44adfe1d5745378af669aae90f87048  rows=7044  pass=True
- data/processed/xauusd_timeframes/ASK_2013-03_M15.csv  8f4300568a85084290ac64cbb2b7babccc6cb23396d76d93ccdb8749a087d3b0  rows=2348  pass=True
- data/processed/xauusd_timeframes/ASK_2013-03_H1.csv  e6fdb8080ed7c54f946237efe6ea5629d34d30cafeb47904208ba2268ed2f016  rows=587  pass=True
- data/processed/xauusd_timeframes/ASK_2013-03_H4.csv  5540922474fdd89c003086caa9a406f94f17fa087090d574fe3f4f1bc6d7204d  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2013-03_D1.csv  0534b46843b04e0891ddf190e99cb7e530ed8583d3a2cc9565749026d6b4dad5  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2013-03_W1.csv  10dcf63d56025017d0f38c6fbaebdcff2e47b78d17c30d2fe95620a31e6c4ff8  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-04_M5.csv  e51ba6b1bbc46d3213f5d84c689048c40e3856581ef708d7f5b1f96313eacc08  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2013-04_M15.csv  868731389a2f84eb572308d027f56bee15b75892ca3c9fb23048fd7decb9be5e  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2013-04_H1.csv  4bbf6e3b1adf5880c8cb619e7505e46988e493de28ce88f9039727a2fd043ce1  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2013-04_H4.csv  1825b8d821c4cb4577e47779ef46ab719dfa28e250e400e22c9cc068df1be548  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2013-04_D1.csv  38fb8cd2aa20327752307e8f6f7187a5998035bea9db38e69a23ed775c4aaa2a  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2013-04_W1.csv  c95b2f25ab07497123fefe16038c92c2396205e94b254f0f8abdfe5a10d120e4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-04_M5.csv  2b6db406ecd1d60bf361e43a61ae756adaf810bdf0aa50c73dc7a35d8f9392e1  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2013-04_M15.csv  00ec644dc2634566fbc2f3ed151486aa98f34da471bf6ff398258eb2bcbc90af  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2013-04_H1.csv  f9bd30f621e24c483c720e3314ed5cfeb1cc76d1bc35b103fcb440688ed83cc2  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2013-04_H4.csv  e9a165ad2f565d16a1a3a5d2b1216dcea0c71907e4ee195a3f7b4d128f36b3d1  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2013-04_D1.csv  ee9070ae1e3c0367d28cb5a6f9f7be1245f6250daa0fdccb49f04c341a99fa1c  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2013-04_W1.csv  b3c01d8c8293879cb44f224d596ff5d8505b4aaad4c4ab97772f826819aaed28  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-05_M5.csv  8abe7b6ec7dcfa4d44ecc775a47ad1411d775c1de6da878b710462a8a0d9aff3  rows=7592  pass=True
- data/processed/xauusd_timeframes/BID_2013-05_M15.csv  5f23785a6f234d0393bbbe8d7477dd9cd7a85b63862097a649d3d22a51c7a62a  rows=2531  pass=True
- data/processed/xauusd_timeframes/BID_2013-05_H1.csv  e57c665281c5d37475d5c0a523d4c091746fcb9b5c0674cf8078d1566950e8a3  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2013-05_H4.csv  54e82ec0dea92dd4c8981d89f99f2a7e8df508e07d779e94479782876e370ba0  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2013-05_D1.csv  66e7649617e47336af87015e2af9e6176deb4d08079dcaf012c7dfd907647f44  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2013-05_W1.csv  d7a3fb4a6f844768cf70affab05086d03421d7fb8e769540d2ddcb070714c4ea  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-05_M5.csv  16071f372a45943298b8b8f6f154be9faf9dc4a651563cd2cc8a68448462b079  rows=7592  pass=True
- data/processed/xauusd_timeframes/ASK_2013-05_M15.csv  24a056ab6c83d51d49b6d81e979551e3b0c7da96cdb7b4311d2d737dd2a5f861  rows=2531  pass=True
- data/processed/xauusd_timeframes/ASK_2013-05_H1.csv  44ea2d5b70f9a74cdeb45054c354af1d74d5d674f4cf0d033ede2f8eb8f79e40  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2013-05_H4.csv  4f8cbc6fda38a95456e1b01d0b508e440a18aee4f28743c42bf53fb77e05519f  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2013-05_D1.csv  778fc53fb42237e929d393278ed4749f21407842af666e40bf14afc8ec61a606  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2013-05_W1.csv  4489dddec7d1d83ce1e7f1ca4074557ef8cb2c917222d06da354ea9b1c9cbb35  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-06_M5.csv  b72808c13c151e77209f3ccda6f6981bd9308037082f4f32537603734feebf18  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2013-06_M15.csv  a48b7ab6888efa25fe0e5ab867f74c3964d9946f3cd9ec25f2b3665a8c3467ee  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2013-06_H1.csv  4ac5d6e2e3f8f9f4b3bc76ebfbfc0f577a0d497bf91c7e5f2c0bf8780228d525  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2013-06_H4.csv  1f283e8e0016b5e30e679b284c56d8ca4cb52d74752f4881e7c39cde990d0019  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2013-06_D1.csv  2bead4a7d56e29b545031fa119b6f90d7416ffbe2781910a68cf87300f13a489  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2013-06_W1.csv  9412bfe2ef13e867dea61bea479906f59dcf361b1fc3c410c0fcf3747b404bda  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-06_M5.csv  b016b84a0fdee63b5f90e3629c7199ee1b738fcf2e25cf3ab73647189e049308  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2013-06_M15.csv  5bd75cde67eee86d9ed8683bfcfe77a50145ff157de0700e98a5b5487b9b0c95  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2013-06_H1.csv  609929008c0352e7eb8f18de775321d16669b959c464e9b7667f78d98fb8ba78  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2013-06_H4.csv  8f33bbb450b18dd6be1b69313b2564c95052df8d30e26fb72474f7af2a4252c3  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2013-06_D1.csv  bcc0cbcedc44a9062f9ce22436ccd896fb8e07fb2b3ed30c27a874bd7bd5b6e8  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2013-06_W1.csv  a9c5cf8ae8ea26ab2a14256c1a8a4827f956e67a087cc224ef8e868059de96b1  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-07_M5.csv  b983ad93a8a2683499d0185e488c41a21d8e4f54b5316917bf28c152f57ccfe9  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2013-07_M15.csv  82910b392218b153b700d031a7ff71767f8c37c88c9c3f3d22d7d384e3eadfa8  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2013-07_H1.csv  698bd6633390833520dcc049cedfa76516ae060fbca48a7d5a4e2163a9683d22  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2013-07_H4.csv  29526dc90358da33f6208579d0746fb056388c4607267de2c76b22fb614f98ae  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2013-07_D1.csv  8c6e8fcb3f32842a43f807da992c0dcbbda2285f950887b354eb73b4b5835aac  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2013-07_W1.csv  8ca83f4f2f6cc6ee30a807ff53452a18703fc7266e7e8e8ea32056502d2e8f13  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-07_M5.csv  61ca8c420442ba949fd2f43fbf7d120f97d836861abe637604234fcc78e98516  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2013-07_M15.csv  7607140e5b993740388852c99add073720d1e8ff89c1324917a7468befbdaadd  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2013-07_H1.csv  a0dd4d61d7b2f06a62d21fe03d4b1f53ac959791c4195226e8b68df4c04855cb  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2013-07_H4.csv  e5233dd25b44070fa57ad3a72b61e916394de4fc3d0300020c2d1ddb4b276c64  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2013-07_D1.csv  9fa42f8b427aa93918081938b0a3f9eb58488c7782a5876567b6941753a011a0  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2013-07_W1.csv  81544778356465722d43decbf05b7a62118c1e251ccd8cf0b54f5acd4d0d9f46  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-08_M5.csv  74813b9530c153ddf9c67eba70876061103ce26e5df54dda69eb657aedf2032d  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2013-08_M15.csv  45bdabd5edf6c830e3226262539a0e2ae422d0c5abab1689ac5bfc42ae6e047d  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2013-08_H1.csv  abdd003bbebc86241de5a7f7941aa816ea876da8d32702c474988cfb08e08ac7  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2013-08_H4.csv  86dd5bf719f159444060f8eec707f6ace8ec7ae8283d30dcb47105ab0bf7b96f  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2013-08_D1.csv  bf8f7ae018194799872bedc4e4f5a29775db29b430fec01ca6e7357e535389d7  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2013-08_W1.csv  5c80ae3e8a6ffe751b040bbca33e073221ca7a7eb9bc5a15c9c1e5b69cbdbe42  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-08_M5.csv  ef11dc2652b53947c9a62b4aaded8ca2a304b3943e5b19298d6fc1bfe3dbba17  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2013-08_M15.csv  8e6f0861d18142dd20ca5107008f9ef4031cf81d7c36dec6b00d933bcbab07dd  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2013-08_H1.csv  64d61b5a3e06b8bd5dcd108c8dc1e8a0caa1bd4839024dfcc82c21239e09e08c  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2013-08_H4.csv  3293fef639fa5cfb6d1c244c5b8d8c24f145616b2e339dcf3a76a7b59fa8d08c  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2013-08_D1.csv  457c05bdade69d8f3a23140cda93baa37f2e56624bff15b609005c026c0129b5  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2013-08_W1.csv  c0f0e378a455f013a87294f5a164b8a7fe95885bedd39ed1f9d9099275b70402  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-09_M5.csv  54345a27cbb39d0e263ce1e9563f68e9793ec843ed60b3334986cb4a99d2b3de  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2013-09_M15.csv  f24869538974a9b5912ef65d77875e6608967a65b61435a94b469ed3d8055d79  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2013-09_H1.csv  e3ffb35dd5b0f9a087168b3dfdaff86162115450d145cdb84d75dae551524613  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2013-09_H4.csv  136ec7cf28a80507b910477408c2d45c46f4ced08904c12eab0e4ed293ac896d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2013-09_D1.csv  a53ad75db992c3a8175eb141269a8a3d153aa76008826a8c04f09188d3ca9301  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2013-09_W1.csv  251b513c6e38b5daf536eecd73b8e5883cb27d507b58e1af83cca0427fa411d6  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2013-09_M5.csv  b8f206bb0ba33c4b955b53271bf85295d29893e1fe675804b49a2cd2b3a5ddea  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2013-09_M15.csv  365846787792392f5f3a6daa6279aa1d9adcd3ea764d58c615fe397a2e452793  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2013-09_H1.csv  2060927c992bb6eb719d68ceae481433b82e87ec441125a5bb26fd1f8e763ad9  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2013-09_H4.csv  0a0f222e26d37e4d2580de1c70ffbbcf9715ffd376b9629ec453e4b046266273  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2013-09_D1.csv  3a498867f08edc315947ba6ee35a993de32c9ed1ea683a5760662055ffb00d2b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2013-09_W1.csv  56b68cac9a897d412230ccefc1c278b6881e8daca9f2420cce3e677c8c6a2a8f  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2013-10_M5.csv  f3b23dfda55a86e7ba50684cd89598ff78846c1370752665dc489b71522c62cb  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2013-10_M15.csv  9dc037f68bdf27b8ae8431d7f6203740fbc7369afd9e24ed3ca66e7bae6398f1  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2013-10_H1.csv  795ae6373bd2bf3ff62aef0f3207fc2c9f0f7fdcdbb476e574f1ba1a9144c33c  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2013-10_H4.csv  3eaff9dd891cc1c01c9b96bdd1ed85ffc8335ce48315e986995b8cf15f9a3277  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2013-10_D1.csv  0fc86efdd0e136e5e6cdc88130609d9dac5a1fff7c50943c9c5adfeecce045ee  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2013-10_W1.csv  456b747ce2191113504ff49a29847fec0ae0e81d3f8ec65b605e84d24facc96b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-10_M5.csv  c5b17dad6130e6c7049de9723d2a5c1463f48b023b9e3a5805db046d73d76810  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2013-10_M15.csv  958d4b15f80ef762eb92bab499ad8f4c0254b7e92ddddec5a5849f194e255d1d  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2013-10_H1.csv  df7345f089c1a1d9ad74e38df122bb3bf51d13537f9b9bade5e075365791f393  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2013-10_H4.csv  3ef06a91e9d9cf22cfb18137f300489baee4ae84388bad2e64c3ebd6644e0b56  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2013-10_D1.csv  a0ebe03f6dd12ac7de9aa58de98356e60d13484924f2fcd900c046cdb9a2a053  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2013-10_W1.csv  7998201437a5f83aacd408fc928a51587b4bd9103ffa45b0024685895c5bef26  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-11_M5.csv  00ef4d57b160b019ddf54129a0439dc311e967e1516055d7941bcaa003bdbe48  rows=7029  pass=True
- data/processed/xauusd_timeframes/BID_2013-11_M15.csv  db3bc3875747c05c0815e8b868f10ed2e5dece476add8f1a0878bc1f3e68cde3  rows=2343  pass=True
- data/processed/xauusd_timeframes/BID_2013-11_H1.csv  7bdfde2df62ab9c333a697384ef44f59a3070712f61039b8da6ae180f806c85a  rows=586  pass=True
- data/processed/xauusd_timeframes/BID_2013-11_H4.csv  50d34d13a617eff5b411e07c57d69f2de01952280e76d835648fa92770be6861  rows=149  pass=True
- data/processed/xauusd_timeframes/BID_2013-11_D1.csv  9eb0024c887f42ed3abd131283d6fed8d5487c28838b319dc75ce221f112ff03  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2013-11_W1.csv  762200220b1b25c407a6dbc3abc0a2c782e0e744b95c046100c44dbd7e813be9  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2013-11_M5.csv  6ba0e23f7d87cb138e0830ab24adf67289f7444a8400c95854b855a6e71230d3  rows=7029  pass=True
- data/processed/xauusd_timeframes/ASK_2013-11_M15.csv  81fa590cf8ba1f9bc688cf8b8352d6cbb9c480d872950880b132fe243844e38c  rows=2343  pass=True
- data/processed/xauusd_timeframes/ASK_2013-11_H1.csv  323ce1faf9be7b4711af9f9ad3e51d184785535c2273eb452c8e5b6be7d53fcd  rows=586  pass=True
- data/processed/xauusd_timeframes/ASK_2013-11_H4.csv  a11dee9cc6e301984282d7d1218d200d45ff0fee5153711dc412e71fdea11a62  rows=149  pass=True
- data/processed/xauusd_timeframes/ASK_2013-11_D1.csv  737516c8924a693c624d7c4f8fca21ad5c1695509677dd1fa3b33ddeef2a5c40  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2013-11_W1.csv  2c696ae73179ee7400428328b49792cdff50afec0b06437b12d22655dfa4ac3b  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2013-12_M5.csv  bed57fd4773445e2f49393e69ffa91b1b5ec649c4a01625df930c71ec445099f  rows=7302  pass=True
- data/processed/xauusd_timeframes/BID_2013-12_M15.csv  c41200d9d9168f43993d207b8d399bff855b0b998663a61fdf68c031e9e473e0  rows=2434  pass=True
- data/processed/xauusd_timeframes/BID_2013-12_H1.csv  a5ec92f52046c6f74288bc811fd22ee7a3b7103ee0fec219d65366cf9e144720  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2013-12_H4.csv  5f1fff1efd8e1b99fa2e10598af6af495802ae2d7f0f2ae67af988d7f40c62b3  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2013-12_D1.csv  1acaa67defdd6ad16f59c4f33d0a3e83acfae7b35c044370d61cf3919a4bf72d  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2013-12_W1.csv  ac978beeb4c4654cf9c6781a3c3a64a780c9058cd5e46c3b8afe6304d2609a30  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2013-12_M5.csv  f35c67f9d901b15252fe7ec294cf305d24380517588a326fdbf7d10496392978  rows=7302  pass=True
- data/processed/xauusd_timeframes/ASK_2013-12_M15.csv  da03e0069af69d1e9f76010b231895f331bc22b33dbfd7a70c472187fe158f6e  rows=2434  pass=True
- data/processed/xauusd_timeframes/ASK_2013-12_H1.csv  4d7462c20023131c402fd9a86863e40043da5b9e3068fefe2a9b48591c8d313c  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2013-12_H4.csv  7f0e957bd0b2c5bf5a80011e3329860182840f99b04c8ba6eb1904feff1f9d90  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2013-12_D1.csv  99cdecb14fdd1cfa22edbbe5719b17e8408f15650c41fcc14eee561f374dc5b5  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2013-12_W1.csv  c3f14108d57d479aa6bbfeb5f44fc1e213b263cba03bb06080af428f78f7a0f9  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2014-01_M5.csv  a99913b50f4fb747916dbec670096dc85d496ad7c9cb103465e5b5434ae0df75  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2014-01_M15.csv  b8e8fa93ffc03015b709ce87994bececdc9170c072f6e1c75c1f8fcf64ee674f  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2014-01_H1.csv  e8cdc96117560c05cc3968eff9e720518c466f91c0b8c1177232d5440095c4b5  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2014-01_H4.csv  4c6bf70c1abd64464098b46dd586621d953eb0c306d71b95e7ccbace92dfba34  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2014-01_D1.csv  863e701ea9f63ea8d9bbafd12ba867c691e6a2d0a6fe87c4689564141359b98f  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2014-01_W1.csv  4a7918b1223303d9d88b36dda0e5a670d666f7be6c324bd0f0b055de028cf1a2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-01_M5.csv  c0abba20c74ddeba9663504d343b248293b76b50bb1e8d181e56e6d5523d9493  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2014-01_M15.csv  7f4878cba446719ce9032a08b2c9d132e5d2cb5238226afbac53ab3393e928cb  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2014-01_H1.csv  cedfe0646b8919aba6b9bbed16c26dda4616770cd020f4bf7d0f49c3f0afdbbe  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2014-01_H4.csv  c53da2e388380782dcc567830405dbc694ecdeba981b76cc34e018e1dc2ba7d3  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2014-01_D1.csv  c0139ba380972e2c5ca5513ef13e039e85aa9d0a4b28d12dc29413e6efa59778  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2014-01_W1.csv  fca880ffeed2844711626e32d349eeccec96389ff5cb55ac399f019ab5882bde  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-02_M5.csv  65814aa60d22e04e01d64d5b47ec495b2e2c21ad778436a88921b721c2a76d05  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2014-02_M15.csv  b7a45a29bc48268d6e249a552ab3ed6b9dd89ccf26851536b5a9931a01ce33db  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2014-02_H1.csv  46b296b1850979cdc1df97a9284d0df38aa56f1cd0f50b6526fc26b38c5207ca  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2014-02_H4.csv  cdb5fad2a6db18ada2667ca06cf2ecabf57a2fe526debb81ee918e70b59633af  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2014-02_D1.csv  d2716b2c5d7453e339ee9dc4f52ce973d1dfa2d226907b14d9ffb0ec44fc41c9  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2014-02_W1.csv  0b2e0d7f00c827d182c19e260a705eb5fca1afd199cc3adc0a0466c0b9eb89db  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-02_M5.csv  e2e003ba3e4acf1bf2beea86deb865ad711ffed0624cf4c3afa7f6fe8ca340ed  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2014-02_M15.csv  d5487a62e948ead49bfaadaf1a441ebcc297ed2bd3de0d7aa3d06d190227c8dc  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2014-02_H1.csv  d7436efbf62dee600d03737b28378bc6fc2319cebf70cb98cf6482c814487884  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2014-02_H4.csv  69cdc5c5497b642384e0ee4eaf1c3b103a74964c2694a0d16e8c19aa94c72011  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2014-02_D1.csv  c21200c095a400de713f8775b45a00da4f07517cbb88d42bfe226fd365c191c5  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2014-02_W1.csv  62bfaca6a5fb7c498e81a1b5aea5f00f1c993ce21fe6c004abcc8716b08dfa50  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-03_M5.csv  d05c8f8700d2d7765bf9bf1639347e9e22795a50dbf20a0f410f8b914f9a5147  rows=7356  pass=True
- data/processed/xauusd_timeframes/BID_2014-03_M15.csv  b7fa6a17bfc5f0229ca0e261ad8cfe08e8d4217ab855cbb308e2d97936d1411f  rows=2452  pass=True
- data/processed/xauusd_timeframes/BID_2014-03_H1.csv  6e8d812bf4ee2b4d648da5d6dfd58fd8b632e9687fc2c4cc59d5f7bafe6b8aca  rows=613  pass=True
- data/processed/xauusd_timeframes/BID_2014-03_H4.csv  85d1afd7981d832f9f89b8d9801a0dd326f1ad1d952e542ee7bc2a7da9cca1af  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2014-03_D1.csv  b64118a738f98af6275a7b41da3edcb0939d3441d97ed85fa70370bab8844189  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2014-03_W1.csv  fc4c5b47c1f61f3e4dfbb7349fd8fbfae41665251e3575eb8265858e2594b308  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2014-03_M5.csv  1011f3a3e69b6704f72d6d0a300233d93435c96df0f8a69f311f32fa47e0e0c7  rows=7356  pass=True
- data/processed/xauusd_timeframes/ASK_2014-03_M15.csv  721c0bf5b5dcba24ff3b4873eb0811d8bdf8eae490649930cb57ac0319596a7d  rows=2452  pass=True
- data/processed/xauusd_timeframes/ASK_2014-03_H1.csv  ca5ee8e8f47654190138645ad0440fbfd62100dda02ec1999195bdd754091ac4  rows=613  pass=True
- data/processed/xauusd_timeframes/ASK_2014-03_H4.csv  4231345c20a13e99ac03fdaab2fac72a0bc22772f4fd5297b72d7b589dd01470  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2014-03_D1.csv  4a296ae266d2369ca4bdd68abda4930855dc188ae384ee8e055eee7561393c59  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2014-03_W1.csv  bae9812dc6200aa143c23373109dea59648c809edad733695d8f8028f400e31e  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2014-04_M5.csv  c4e9c31b195ba4d205d9464764fcdd52ec3f77573f39aad2e109b8e42d4699af  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2014-04_M15.csv  0912cebfa978b1eaaaaea7e9207c54ebf0b5df02fed01beafa7561a30fae3587  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2014-04_H1.csv  10a916056faa635cf29908e0aa5d02f0977b06d71671ebb6c83bc29a5325e09e  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2014-04_H4.csv  618d594d520d83bb15314cb9fdf818e0b39e5d56d38d6e4dba07c13e49b35d5f  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2014-04_D1.csv  9e5389a47689966f0c2113492369d5523931fa65893d48298c4ffaf2bc234e2d  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2014-04_W1.csv  9e35c0775e8b571989d567740324c363c28bb63dc0a31375e7a17e18997d4e35  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-04_M5.csv  5424eb24974a9f30a3afb16665fef2c79f5f14d9cbb5b08d3f421fa0249cb49d  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2014-04_M15.csv  4a9d101b2a3f023b67dc5e8e9f9ae8020de76148ad0e07415cbf9191aa91436f  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2014-04_H1.csv  f003c1d05005c963761bee54aa6456c3da71f9222ed555587a8664c1ab3f945c  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2014-04_H4.csv  ffb1a3d645d7614aeed556653130e94d18a7e0b33b33573fc47b3939a7acadd6  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2014-04_D1.csv  166e7bb476c34676fd95c952382f462c66db771a3fcc954757e540ff62d0f7f1  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2014-04_W1.csv  a64f8fe186cb9e1345b46bf6310ddfceeba3dcaba2612a82d39fe2395e669e10  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-05_M5.csv  fdb89af5b473eea00eeca9ad5c045767a5a777ac7023b35f77dfe19dadcd3b27  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2014-05_M15.csv  a4a9b7678c60c8fd2ca73038cf666da9789fb8f4398851dd07215f98e72c0dcf  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2014-05_H1.csv  b5cda614a7c69ebf62650de5e4715dfd4c6c037277aea72d3998d65c8f04883d  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2014-05_H4.csv  dc31f1ef6f25d3ed0e710c6d479300a2dc208e0f019c1b089956acf88b45de6e  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2014-05_D1.csv  054e6f7e0fe510bf3f064708c0952b92d7895211be286a3d23f304d0a9587593  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2014-05_W1.csv  b96e98079a13aa516ff2cd420c19e3a42d495f931cf651ae1d357ce65a62b600  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-05_M5.csv  4abd80c8936094b982b377ffe2ccee1031236a19472fb513f306f459a9197c7f  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2014-05_M15.csv  6a645a13ef5d1893c2ce9a0936751a290d76c0dbb7aee5d12d972fdb124a718f  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2014-05_H1.csv  115c0a569f1766a884461f713f16981153cb04b031689ea520209de1e6514fef  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2014-05_H4.csv  9dd684f293a6ed3f7b5593b10aa688c1dbdbcb76ee5311a5554a6caef0b19cbf  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2014-05_D1.csv  85b6d3883b22d0a5853d7acc33e401d7a32b467520d99bfeb8763d155c35228e  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2014-05_W1.csv  b8573e3171453392f96745b669c403eba17ea8d385fe33e9b1b730107f3b75c7  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-06_M5.csv  28197fabadab2b94df2b9c5491545ef8c0183eb11c499c7f0c539e42394a43b5  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2014-06_M15.csv  302cfff877aaec1531ccdb34fbc7dcc902beb8cf176209fe265673c724f51237  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2014-06_H1.csv  0d57afcd8580bdf894f7384d7ddbad2b4b5e489a5415b1429fd7c8cbb4c05521  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2014-06_H4.csv  137603b0cd9a8ccaceb21bb5725c4ae2794e87dc593df66b1e39de15c55492cb  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2014-06_D1.csv  9a995bc462ad5e1e8240f2dde2b40bbc0a8ba48d2c49cd933ab7f4daf5c4ff30  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2014-06_W1.csv  352dda2eb02b8f98f5568bedee1e9e230a25843edcd8d4920016433b07eb4871  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2014-06_M5.csv  f37ef789bb1ae521195106141a34a3d739c6c3119d4ac5bdde1b666ada5f335c  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2014-06_M15.csv  f8dd9de819195b81bc8ecf446de1da9d25323465d2679ddac0374df04922ae9f  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2014-06_H1.csv  abc4a41288af839b1bb028984280d5d2263d88984127def94fdc830c51711f99  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2014-06_H4.csv  4e83edb7905c8481f0de4fed989daf971e411ee19f24168a0b4b1bc70444fb2b  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2014-06_D1.csv  01406e1ccf7040782d432f0fcc78a9c23359dd9de5a26d79107bcf1dbde1f5b4  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2014-06_W1.csv  59a63273bca0a35d0e7d0c6577f9f24def6a1b90fdf239f65f99d02994300882  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2014-07_M5.csv  0ea183ff5c50f6ae47b895c7068e7a58f7c715a8e48b3f11c9d110a31151a2a6  rows=7585  pass=True
- data/processed/xauusd_timeframes/BID_2014-07_M15.csv  886ee8d9e6e6bfc339ed0f0ae288522940ec49580a5025786234915390e45f9a  rows=2529  pass=True
- data/processed/xauusd_timeframes/BID_2014-07_H1.csv  b05ef04d64a03ea6c6bdba26a5bfcc42148b737c25ef44ad31e0503cbd917f96  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2014-07_H4.csv  63cc524b0e106429c5582043b19712dd1296ccde119bed8fbbf4f7ce0e23462c  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2014-07_D1.csv  667d68b3fb8b8f7e73cdd363b073b82a779999e3124184f658f9ff0774dd2e7b  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2014-07_W1.csv  f0aa6a554652f151c6a4f8661cd8bff46ba272abfbfe1756aa78c7e400948d31  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-07_M5.csv  fdcc6554d7a478a6ba4477374bed04cb21e57567969b597163c2d5c8421c0c05  rows=7585  pass=True
- data/processed/xauusd_timeframes/ASK_2014-07_M15.csv  144fabffca2573ee510439c53f2fe742a15a0c8708e203b183b6186b51ac9ffb  rows=2529  pass=True
- data/processed/xauusd_timeframes/ASK_2014-07_H1.csv  01f8d5ce74cba1322f1a783b03579f894bb00fb64723743fb0409f848eb81c12  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2014-07_H4.csv  fb3ab5d541f046e07a568a8330ddecf97ea1bc3b80ec54c1b828774c95c115ed  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2014-07_D1.csv  24979aa40b74ea2042f3119b97ef492eea7dd20dedb01284babbb0a20c575856  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2014-07_W1.csv  ead1a4258711491db99a702acac6a26066e6db7aaabcbdd831a04b9b5801e53f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-08_M5.csv  ea4204a18a5a654aaa02c8920b567234d7e8896889b991a157a8f6e1cd550133  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2014-08_M15.csv  8c57dfbbeaa5fe2a2a99bd000ceb57cb1d23c0299753d5f75ab3758894332fa3  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2014-08_H1.csv  613d36b36bf869fa18efa153e90315f7797f3ef598f9454b74f856ce0d8aab90  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2014-08_H4.csv  5138e63b8c7709b70f938eaee8adb4e13440f4039fef25d57e143659b9283013  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2014-08_D1.csv  984d25dfc48e3ced176a6a142620508c8d34a91023f2cd703aed002bf271be73  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2014-08_W1.csv  98a5b16840873d88b6d70a7ffa4bd219e1223fde0325ab0bb649ce8e38dd6ffc  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-08_M5.csv  cffe844ae1a953a2d28ade59cc37bf1d34934beaaf8411766538f800dd30b1fc  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2014-08_M15.csv  8752f37fb167b45a3878bdddd2993e6940c26cf29acba03f1785312d71e0d05b  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2014-08_H1.csv  ab34867880f0040fb91870160de8ca727d34d08056a5def9d75c1404240ee0aa  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2014-08_H4.csv  45e3a5eca4df49fef8677c98bdbc37c9f6f787a95e3fff46f01beb48c30a8b03  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2014-08_D1.csv  b5aecf7cbcf75b9c81776289e0507fe1579e7fe358da43a3e1161ce82cbbaa31  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2014-08_W1.csv  097a068bcf4e82609977363122352e5bb4ecabb1d1466f5b209468fa7737f8bd  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-09_M5.csv  cf7ccd60397ac8a244ce146b3e708c7c501f865f254ad7963d6f68f2ac0f49e4  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2014-09_M15.csv  a9364d83737b52ce1ebd359f31eecd7bedef5ecc8dc227d0d6edc583930f20f8  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2014-09_H1.csv  bc7aae549a3e86de1dbcc67547a0761e57bf2cb8bdfbc08a5805159611a0b95e  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2014-09_H4.csv  bc9dbfda62dc880677f9bf92bc8fd733f4d6b70daa39eafebd2db9105684bda7  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2014-09_D1.csv  8572724bde8e8fe4ac9ded2b9f08e3a13ba8ff4b668da33dd6ce3d410d3f03a4  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2014-09_W1.csv  ee1efaf72ac308f8226a70955227458d2a567fc5fc1e31150afff28ccf203d25  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-09_M5.csv  c967a9d15e34e32d2b15446570277737d267015ebecad682380b6984e1a15eef  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2014-09_M15.csv  9487d647e4677eb5cdf6b36f0c869776d4c914031f7a3d18625980ae96ed9479  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2014-09_H1.csv  fb467592014be90136b8494577810a8d425065a061581ae73a16f957ddfca91a  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2014-09_H4.csv  4ec524d5ef51f300e4531ba302d2de4bd4302a749147efd8eef7d761dec9db0f  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2014-09_D1.csv  ae62b28d4c3b805222a13bba9271c90e36253f5911f1466e6af37d9dace4b914  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2014-09_W1.csv  cad11ec71ac29f0091dce2882dd30bbb6e097f96a1097076d0c3f8398879d68d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-10_M5.csv  eb68fdb1e6a9c70fa0e53e5695da5e481584807c7b3521156ec2545363351c3a  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2014-10_M15.csv  59ca46f5b5611e92dd1afb5afbe9eb7ccd96f80fed6e32bfe0757b459964d1d9  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2014-10_H1.csv  4968e6b77cfed5e91af21bf072521bc6bfacfeb3c625be6030fa2e79ec4660d1  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2014-10_H4.csv  03ebb545267b4084b746772ce284ca4b5dbc57c4d4c275afbb05a0cc7b69e369  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2014-10_D1.csv  f58f097c6827102c3bb2e9d6b858826f3b59ce65da16ace61ea01e4ecffb065f  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2014-10_W1.csv  e607af6952d5d3b98372ad4f1ebf7a27573bc6fa414f275e397cf9a4c869f5ff  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-10_M5.csv  18d2f20407fb83d16f406463df7a47e56fc5e728d6e0ef9e22ff48ba57492cf6  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2014-10_M15.csv  2f9b59b6def9f4586c314842eeeea4704694f250df85a084b8455d83cf8f939a  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2014-10_H1.csv  d30de58044657c768a88d5ebc0f40fbb740ee1429bce518194fcee778b75034e  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2014-10_H4.csv  689195cff01d38c9d9a427bfd2391666f552f9612ab202e304bf4052ec28e890  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2014-10_D1.csv  5f779368bd6c8b114df7fc5e2d4a5c7116f5a883650479f5eeb009e21eb73482  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2014-10_W1.csv  3a4b1fe79fc03ee250b06f765f92b309bd48ecf60fac1e95a6b9bf692baffa14  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-11_M5.csv  ec3862e4e51d5813331e2a913cbaf7cc8faeaa566bad3c8ac40becfe121e99a8  rows=7065  pass=True
- data/processed/xauusd_timeframes/BID_2014-11_M15.csv  cb0518e048e39f9457d4f319ee6ffc30a60a11d6390b2e59ce794ef910161aef  rows=2355  pass=True
- data/processed/xauusd_timeframes/BID_2014-11_H1.csv  2c059efa7688ab0a540c63e78849decca473badd1110e6b4e9b1c6f0b93a289c  rows=589  pass=True
- data/processed/xauusd_timeframes/BID_2014-11_H4.csv  d32f69cdca3561e3c35a94d30c9b6fecb538134f859a5e99ef34a70fc3e4b703  rows=149  pass=True
- data/processed/xauusd_timeframes/BID_2014-11_D1.csv  c747708af5fa1c95828d2b2bd5681a8b7ecf8668c4420c689cc57dc5bec18da3  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2014-11_W1.csv  36a48110d5202e93a57d00a916fff8b09b8ef6c9545ff14f86051b1f322db288  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-11_M5.csv  3d3f7ad1fd97855d728ca2170e84abdf4f22326717bb7cf53018554e96e7134f  rows=7065  pass=True
- data/processed/xauusd_timeframes/ASK_2014-11_M15.csv  adc525cec953c3ab05e9a8008afa5b948a1a85eadcba5054d75594a0bc0afd30  rows=2355  pass=True
- data/processed/xauusd_timeframes/ASK_2014-11_H1.csv  d21b085790a1f1f1f255d12935697ef0b21b2b0c4312b8c9cd5f9627d486005c  rows=589  pass=True
- data/processed/xauusd_timeframes/ASK_2014-11_H4.csv  328950da4a446ce6ad8fbeb0a3a73662634eca61c4dcf260ca7a75a09532299e  rows=149  pass=True
- data/processed/xauusd_timeframes/ASK_2014-11_D1.csv  f33369b2a1cd07109cbb6bde4057742032d2c7543d96323989f972f642f15565  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2014-11_W1.csv  0daf976ae9d5863897bc91501a65ecae04cb54ce7b93e30ec15deff57c7c732e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2014-12_M5.csv  18174ce5d4cf7b1ee30203dc3817cd951f513339efeb13ecc3248b25e4f48111  rows=7593  pass=True
- data/processed/xauusd_timeframes/BID_2014-12_M15.csv  132b7c70f7419c00b560dec537a2933a771ed1c18dcc55103c72b901d6d96870  rows=2531  pass=True
- data/processed/xauusd_timeframes/BID_2014-12_H1.csv  a5f902edf45b19328b92b094095fa027f9469f8e0929a74c9ffb5aea0f3699f5  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2014-12_H4.csv  3e2c3186037b2bf00cb415cf9146254e9488f608318056f5c38f2dca76c4b765  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2014-12_D1.csv  e91fd611c7902011295020ab6f656d2ef5c02a7ebc1406ff1d0d39823945cc8c  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2014-12_W1.csv  44508e96d09d4b77f393dddd24cfed356a5ef990421faa96ef3c7e741ae85c6f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2014-12_M5.csv  ad5f3312e79e50f4b590bc1a6f434dd5e324bb5f783288399160ffe75a255775  rows=7593  pass=True
- data/processed/xauusd_timeframes/ASK_2014-12_M15.csv  80b25f5b0651fcf78ef9cfdb9665ed3e4815177b4a041ba434e7d49e3051d2e7  rows=2531  pass=True
- data/processed/xauusd_timeframes/ASK_2014-12_H1.csv  16bb8348bbdf0f6fea1b787ee6cfa7b4a6dda6d3c3ef3b21b85879886a7bab8e  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2014-12_H4.csv  e772e75319541ae09140428f25999ceee64973be4a2af572724d7a19c1c8a246  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2014-12_D1.csv  8fee203a0a503578ec4d801380433c822be3b5621da4f2b035f124f199ac026b  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2014-12_W1.csv  87caf0795559721e3885a8cd310f3f5e5898069679f80e69f18dd249f621646f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-01_M5.csv  9839d20691451acb92f4a78eba2357f27f872440a1ec020aef338f680e8dc103  rows=7368  pass=True
- data/processed/xauusd_timeframes/BID_2015-01_M15.csv  4fcfa6bfb8622a6cf545df11693a31f6802892079dad778c715667ae4f4a477a  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2015-01_H1.csv  3bc21abeb7524c2df4fd776350fd3a597ec789038d7665c3e3f770457abac99d  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2015-01_H4.csv  7242cd6b942459202c72cf2a287a0c8933484df25ab55bb3ea8939682d15a6e7  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2015-01_D1.csv  3cfcc1dfdcd9ebcb9c1c92c618873b6ba6c1a978137018539b5fbe12dcf7c6b4  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-01_W1.csv  3dbd5d008925dd0c30ee34432663b1d23e857d6f8836b464fc36dedb663bbebb  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-01_M5.csv  5e031680116becfe32c3f397e5cda00c98906f06843e4d45794bfea01b9c1fcd  rows=7368  pass=True
- data/processed/xauusd_timeframes/ASK_2015-01_M15.csv  332bf4861b1cad2ba04caf438980a56488da564fc812a2841fdc2cef7d01739a  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2015-01_H1.csv  536afcab23992ee0d648fc01aff7e10e0862058ef9604ac9a2f1cfaed2d0732b  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2015-01_H4.csv  5711450ea6a1652d6fa034566aabf3a9ea36b42abe795f8683dda449aa80aa6a  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2015-01_D1.csv  8d482c93a10b50cb67db0dc0bfab58cc4ca18c60a7a42b2fad629fd5da567eb5  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-01_W1.csv  c698cb0d7f45e1ea26b6d4bea5eb6df36c36c5a01d180d53414ca937fc4c24b2  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-02_M5.csv  a4041ca4c01b07c00cdb7ea8a37159e02bdbbd2f0529832d768a404e50dc3799  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2015-02_M15.csv  bde026fdd0474380657c1dfe5e7ca8200ad19da0a9fdab19fcd3090ba66d788c  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2015-02_H1.csv  ec04bdc40e24a0db6e4da89394c5d9bb2c0141beb7a3aa7efdce3810a7b2d425  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2015-02_H4.csv  637a0f5a96879104ad6471b8a8f9b15963539494855c56ef04b6222f6b4275f9  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2015-02_D1.csv  258722837e68564b6a1ef70782843ae43388961c47b4681c02378780193f24b2  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2015-02_W1.csv  21ca0dfe737814efa4fcbe3a54d2b438f9e181266c0f0e90383a5e7e64cb8d38  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-02_M5.csv  c1f91681c05918e8bcdf6dbcb6f9478210a32ab92a7580a6d24c2e4536f46957  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2015-02_M15.csv  bb166000da1cf1415008891a6e5dde24ab35f3e0bd6ca954d72714d3ebb8f9e2  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2015-02_H1.csv  6b76d9ce27c9e8dce6af6ffe9870e518fbbf1a071214f81fb5c1406bbb9b12f2  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2015-02_H4.csv  8026c5f5a0ae370c2140733afb3048ea823c3c667adf723d4dfe1c7fff93440b  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2015-02_D1.csv  b2b326db9b96a892cc018df26fa0628e95c759b6aa735db220b21cae77082921  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2015-02_W1.csv  1015351daf6330cd4fec0580e30643fb69ab0dbbe4f7dc910e2fa8f08aab06f8  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-03_M5.csv  be0175a0a13afd446da799810148a64b36bb6678eb96c45e14a3a21c0a986eff  rows=7644  pass=True
- data/processed/xauusd_timeframes/BID_2015-03_M15.csv  ef2a3da159c464e71c6fdfd9f3bb915abc5af5d5cbb18c39e60f320ac074b0d8  rows=2548  pass=True
- data/processed/xauusd_timeframes/BID_2015-03_H1.csv  90a80a2af13594b59d3c3948e1f6471c79205c9fbeca291c13ccec677a6944fa  rows=637  pass=True
- data/processed/xauusd_timeframes/BID_2015-03_H4.csv  7d42df66d06e44f1cc3aaf97e89609c22dbf0fa0ac0a444d509527841b2bc3f8  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2015-03_D1.csv  318f003e6be0dfc7b2db184ce6bf90291ef8c1eaeefc71447771114a5ba46512  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2015-03_W1.csv  1d3503a2ea43f451efe7ffa221bde1b55a23ed0397963c9157cb085f46d5e3b8  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2015-03_M5.csv  b0bab68b0f30371a63af0668c6dd1482afc9e268673579985bce45c33ed103f2  rows=7644  pass=True
- data/processed/xauusd_timeframes/ASK_2015-03_M15.csv  2992e8a81f2095d5d6457156ede17cad528e0b32f7fcda498ef457cc82eab673  rows=2548  pass=True
- data/processed/xauusd_timeframes/ASK_2015-03_H1.csv  da30cc4ba3b64088c3317cf321bfadf1d58b1f901d64a5bed7acce769800e178  rows=637  pass=True
- data/processed/xauusd_timeframes/ASK_2015-03_H4.csv  aabfbb7fb3c73d07e10a45df9c0f2a567a252ed712d89dd8f4d1405c2bb8d1c8  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2015-03_D1.csv  4d03aaafca9492a636fd2b584ebfb3a405b5beaf75e4eb5ab5935e51f29a182f  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2015-03_W1.csv  fbfe0cf6b3cde6c93513ab71d33764ebd35a9c6bad8fd80b808eb8cbb8058b37  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2015-04_M5.csv  df764d67568285cf2581a34e66caee7e263e3ae27273c8ad45a18b3831c7a2b9  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2015-04_M15.csv  fc11a438f640749a836918e2653b2dfceeea8ecace6b54c8c49ea80cb0cdb040  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2015-04_H1.csv  49032378f1e6ed5c5523e3cbcb4b4421068b47699251e05bcff999a81b203d71  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2015-04_H4.csv  f79cecfd8dfdfe3af5695fa624a61140450e55f90a674472adff25fc48b57ab9  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2015-04_D1.csv  8d15fe144bc6cf92fed3a8681cde317328fcb7a7f01ea31a3f3f90a540b1641e  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2015-04_W1.csv  bc5ccf05421026573c94c88e02b408d5a5927b0e54e70380dd6371fe17c1b7bf  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-04_M5.csv  dddc0c2b8f78fd4701cc10693a7460ffb9477256514ed2c16d8b4106e576cfb7  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2015-04_M15.csv  a165c524eddf521a0d3cdd12b1731858f5f10b610e9a06d1246f9c49d3707151  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2015-04_H1.csv  c7470eb6609807feaf3c212816bf411db8904b13fd1beac09516f690848058b1  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2015-04_H4.csv  ad04fd38e80820fc2fa585d20399862154a06064f329c8ee593481effbc1c29e  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2015-04_D1.csv  4fa3b198f7fa3d46afb49407f4fb542039e288dcbb1fcc093f975b2b1d52acc4  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2015-04_W1.csv  6d91811fe6e6193fedb38cd0d7db65c57afcb52b5c56dd3ebecf7d5eb2014ceb  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-05_M5.csv  5895a24c77a91f8b3c9b854b4789273ac7dfbca24eac97211acdb08647fee669  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2015-05_M15.csv  870f2691ed8a3af74db45e6b5a28fed7ddc32a25f84e08ae35a23244529e124f  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2015-05_H1.csv  e9732f12e5b33502168a18a109e4a65f14f969876e0c3dabc0d01acb4739e030  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2015-05_H4.csv  f4bcc87914c5a20b20e488bda1b3549c9932d72cc1ceac4b8c9058b22951682c  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2015-05_D1.csv  5a171ecad6f010b52ccdd9c1683e7746d589f0431c530accbbdb1986edbde178  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-05_W1.csv  0ce5d393ce9df3e6472417df2d667e9ba7c04a7c2adf6334116c8f575a38b0ba  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-05_M5.csv  385c7f8eb1f7d68d45341c5e88dbf3b32cf5a8bf2865ce8871e1a03c9de43b63  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2015-05_M15.csv  74e69fc7d7c586038515d6488a13bf588bfeb18987a09633e5d03e0a7ae19365  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2015-05_H1.csv  2404088d9a00406beb79440d504dbd3f5cae3748d4d3dca370cda67c2ebfcb43  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2015-05_H4.csv  66cef316c752630d21e81f13112a77c656edc84e90b6e8813174d2e8695d07c6  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2015-05_D1.csv  693ee11836d5dff9299573f36f65e6fe65451ee68689415b30c272eeb61e1117  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-05_W1.csv  4cb624b0c4642c333809bf378e4ca46eff9ec3a0cfc9b38806f6d543770fdb79  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-06_M5.csv  5203144cb55005d2ba37aea66f82e5991d5d84a6f6c3087cde7f74b8dbd11765  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2015-06_M15.csv  88c797641710438d5276a97c58a51543b30706d68a2bfdd972c6465b0ccbacd2  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2015-06_H1.csv  3e20688703b99a384423aa9788ba4f322e4d3357b7be2d573823c629e8ea1678  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2015-06_H4.csv  31db7ff7b618120a1c4ccbc7995097ea23bd94a80fd0551c95ea3c4283a05e02  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2015-06_D1.csv  6b95b668d5fae5ef2f2ffb9c846937db0e03deb873819ed048240f08a35335f1  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-06_W1.csv  adf300daab8ec90c25dd6d09d8fe13043f51450ad8867882b5c58c0e9e983c5f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-06_M5.csv  765a09084f05dc16dd4a62d1ce7a59f71451a74597708522baecdb560a40ffd2  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2015-06_M15.csv  1b071845d5b22d8b323fabd499384ede522f2eb516355bd95521027e8282c454  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2015-06_H1.csv  aab156c2de0c8b44acea3655080c5d3cdfb044c11f7a31029fdcfffaeccd2cd2  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2015-06_H4.csv  26c9747682c2fa6c2d861b2118e8df8c012a7cfea33d761894f99cb32241d5c2  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2015-06_D1.csv  270f1ab8a344b0bd4588619516a7ad82a492d75bbd1f6ffb1cc5a305af2b9fac  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-06_W1.csv  d08f9d087670d3e6fd29bc1893a9952ec2bcd3b37b57bed3c33af5760669c770  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-07_M5.csv  9d6169af9ce22781415a8a2fc143d92da4dc20354c5bcaa7ceaff3719823ceb5  rows=7549  pass=True
- data/processed/xauusd_timeframes/BID_2015-07_M15.csv  eabae7f6b94c209c7fc120b2337ffc0bcb3cde02612f857e3a1182eaa6af941e  rows=2517  pass=True
- data/processed/xauusd_timeframes/BID_2015-07_H1.csv  c15214f04931e2d4681a6fd544e929e92a70020f8a5341b75766043880c32c38  rows=630  pass=True
- data/processed/xauusd_timeframes/BID_2015-07_H4.csv  e1f732053ceba6305b190375779308cf617ec24266492000259e28171f8c3dab  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2015-07_D1.csv  d38709e963a8a9fe794b9584f42ba7c97976906a17ac0f050b21e7a8f9fd6ae3  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2015-07_W1.csv  59acb0376929921e7edfe1984d3f4c09258054e49d8d1ac22f8b92d76b0e5388  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-07_M5.csv  785baca86a8649677bc808e8e1f477b0e7dfc4391c94bb1559b2dfe6fd4233be  rows=7549  pass=True
- data/processed/xauusd_timeframes/ASK_2015-07_M15.csv  74482048b609bec2ee51dba9042ebc8718b3ffa931e7abd4a7123814afd4b407  rows=2517  pass=True
- data/processed/xauusd_timeframes/ASK_2015-07_H1.csv  eda15391b70ad8386c1861cd8c760998d76728ca959ad2f764eeb6f235604ec1  rows=630  pass=True
- data/processed/xauusd_timeframes/ASK_2015-07_H4.csv  5196692bd3276ed89c5baea65cb519709cb15b1d67035a1544030d9547cfd762  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2015-07_D1.csv  42ff0f2c0135145626aa5643e0bd8923ede970557bf1f676af489551ead4ed40  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2015-07_W1.csv  af2b1bac842fadfe8c7ddadceadc305c0be3557aa3fddd179f6a032ddb7a3b69  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-08_M5.csv  052a9a84b318666cc7947847b8dc325f53f052f4361666556067f71c62b8be1e  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2015-08_M15.csv  9428ee9606f5544c520d3f65e2f3e0d6ed8450b313e34065beea26b658c34751  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2015-08_H1.csv  686b78617ae6c0c73dce3d2c122b970ba3939ca830efdf4dbc903e874db243ce  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2015-08_H4.csv  cffe8d95f297b1f1eb966a772305d280fc063e72eda9a7d8653468aeded2e9f7  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2015-08_D1.csv  8db54a045d9ff7667c0865e00fd48067091307019a411694e6685557f106f61a  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-08_W1.csv  0e5b1e25a662a2aeb05853bf6d1f22159bcb9c1195621055902531187998c633  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2015-08_M5.csv  c7171d339eef9b4ad87c400175051de6f1e5b61345b512e1cc74039ecebad1e4  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2015-08_M15.csv  d828378fd8c9cc4fa25b207e5365e2d4591a038f6dae1ffcb6b39f754246e005  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2015-08_H1.csv  978c78d76e38ad23e56f24c566d0a86eea061338165c3b6abc20d4f4b98b1ee6  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2015-08_H4.csv  24911cb32e1f5926c76e13273067baa4ca733f1f845f7cedc7e163ed109400a8  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2015-08_D1.csv  faf28569f8e550268d2876f763aa80ddb9aec16c3ec9212a8100eebe6c1e75ae  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-08_W1.csv  39126e4c26202ac2501d01d1e484593f0b72e7ff7354048ee3ad3fdfc484aaed  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2015-09_M5.csv  ea86c37a9ca070d1717abbcded12566d2a153c1a128c6d2a32afffd44d874bb5  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2015-09_M15.csv  245d07b2b6378c5201082b3ad2dcfbecb7ce25cc3a44ef1b4f990aabb494ed1f  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2015-09_H1.csv  535f11c2f029cd841ed265cb6b119178c141159ffef0b0c9119a6d06b679222f  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2015-09_H4.csv  53afb1eaf1e2a4671bcaf6844b7938c8742239aa39634a328320ab6bcd2e44ac  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2015-09_D1.csv  9eccbc557c9995315acfaea41cab354f9813942c7551b60ca1fd899f245ab367  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-09_W1.csv  db807119defda63fd71d2bb3bd9b4fb6befdb65f8874920679986abfdf0b54fa  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-09_M5.csv  ce6effb336e5a266bafa10553932ea477254567b49edda56d6a1656fbd1b8966  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2015-09_M15.csv  15bab3356a56dae8f06cbf6cb9e0ed0bd7972ca1209c1b88e9750333e2010db8  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2015-09_H1.csv  c499007f46d356c51ce07eda7657ebc6a665e131c760a32e8c8e4d35d55f93aa  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2015-09_H4.csv  ce5c7a1712f2e0639af0d0e277547f9dc4ed507cdfc4aaf295055dffc7cb34f6  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2015-09_D1.csv  eb0f6ca5ed5a889ea142c4b24f3c3a1c08338bc0dcdcd98e01e890dea0203582  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-09_W1.csv  dc06bb61a38b5987e879c1c907cbdbe25c9f9c7e49082678f72e5577889ad6dc  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-10_M5.csv  e909a3f5a1380e3691d468fd7b588bb54c31af4633a7e62be5356b6ae1db79b2  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2015-10_M15.csv  245befd60337348f5167cb877b4ad71b4b84df85b60843c382aa80e7d0adea1c  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2015-10_H1.csv  c4c24980883298db5af9e981c95ab13fab2096a2ed6c2efebc12c06589944054  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2015-10_H4.csv  c7b42eff3f57a19ec9d7a0d74674b732ecf2e572953aabd81f532cd412b31f3a  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2015-10_D1.csv  5439fc2610bd2fe14d2168c35362fcd300cd1201269585f0059c1da561d68383  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-10_W1.csv  758dfe732e8f6033417844e500da79ca67bdbf6030629a70bbccee4ea4fd4c0c  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-10_M5.csv  e0c3c37ee51cdf40eef79836796354a15e5b8a7f1ee273db879bedff7d0fad86  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2015-10_M15.csv  e3f6291d6cf823fb28ad7346efa65c9d3adf497e8f87aca0f77d3afcf58e5bb1  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2015-10_H1.csv  dd89ac188270570c789a689bb28f491396a19e2ad73ff9ed6b3bad1b32940031  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2015-10_H4.csv  2d9e1c0e5608a4cb8c0a2659c5d16b71a3324231a0b6720624778ef28c60e438  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2015-10_D1.csv  cea33affc2161fecbbf52517ccd460bcc8e9fab5e6bd7caf3ba0e26e81f151cc  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-10_W1.csv  be68b89bdabefd8d30496dbc1b119f8a89060d49b1856305c45c78e6627846e5  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2015-11_M5.csv  cf7fdc698ff483c131766643a711eeb8bea6b034ce352fe7cbff2f890ade2175  rows=7354  pass=True
- data/processed/xauusd_timeframes/BID_2015-11_M15.csv  3379c8c54545b61a4f69065087835f4dc2444bd439571a9d47ae213fa01cbdb3  rows=2452  pass=True
- data/processed/xauusd_timeframes/BID_2015-11_H1.csv  3fd1fbc640bb6b100b46a08fdefc388f9bf18467183802ed246887b9ad4488fc  rows=613  pass=True
- data/processed/xauusd_timeframes/BID_2015-11_H4.csv  05d87e0ecf04e8c78cb7c69e6dce4c46b60a842caa2f8e2fb59c6fb4fb8bfaeb  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2015-11_D1.csv  27fd0ff3c269f651626440a067783b4f35fc230b6850a557d03c88703e2490f4  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-11_W1.csv  5408f5e395863fdbcb82fa60287850dcb7b8fec23610dba13484667bd6d84ac0  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2015-11_M5.csv  d2b261a58f372ab93f9d9c76741b3ad7f7cf8e9e39b71ca2e8c4f199e2697a7c  rows=7354  pass=True
- data/processed/xauusd_timeframes/ASK_2015-11_M15.csv  72c3a307388fc626d8b8c03bde85d8bef5fb5441e8cef3c5d34b64833244db1c  rows=2452  pass=True
- data/processed/xauusd_timeframes/ASK_2015-11_H1.csv  91ecd6d7872829e16cb400101ec91def9fd2e93cfc2f692c20ca29436ac93de4  rows=613  pass=True
- data/processed/xauusd_timeframes/ASK_2015-11_H4.csv  2b3db181ab88a8e9cbfe77aa121168060936dbe5929fffb68546b16a5c42ca13  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2015-11_D1.csv  b567990637648304b600689813db70423004c9ef44d4d932238dcda6cece6740  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-11_W1.csv  bd5218c84b73d43fb6277d322c6d0ef8713eab72ca846ce03f99a16311e168c3  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2015-12_M5.csv  173acfe2ba5086ac9ff555c8caf05453164e79485594d0d391df2d8c70e70e72  rows=7327  pass=True
- data/processed/xauusd_timeframes/BID_2015-12_M15.csv  24105d67dc4337ec9606917692dd8b7ef12c8ee5baa522183bdc333e1b145f63  rows=2443  pass=True
- data/processed/xauusd_timeframes/BID_2015-12_H1.csv  332dda815bc8d82c7951ff589eddefb1ac11df5ffbcadf585b2b06d18c9b3d1c  rows=611  pass=True
- data/processed/xauusd_timeframes/BID_2015-12_H4.csv  47eb4c30537b5b6527e7fe22f61906a0bf0627a824b0b04a204d6c892d1a7e0a  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2015-12_D1.csv  e60b35a8d2c3781141147a1fc06234ba1c1bdd9563caba03b4ca2aa46fc9e690  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2015-12_W1.csv  7948ae967df3e18859440a80e95552698e1e700cf880cb3f1b760da29912c6ca  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2015-12_M5.csv  a9eea43d97588abf6c549ec579bddbcb80b2420aac6c7b51507469841b8ccf19  rows=7327  pass=True
- data/processed/xauusd_timeframes/ASK_2015-12_M15.csv  f7f108b0be9cd7aef6bf725f9b3e4d3037453b78d0f8a0bc7af8d872d6a85245  rows=2443  pass=True
- data/processed/xauusd_timeframes/ASK_2015-12_H1.csv  41152fa945ae783f8e37bc3a9841917c9a4aa9e759c66769a59d60ded0180090  rows=611  pass=True
- data/processed/xauusd_timeframes/ASK_2015-12_H4.csv  7bf9f1ce3b968613ae447c68f5d67d6448ebdcb118482f2291ea4454d8cf8cbf  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2015-12_D1.csv  26bd8f5705a587c22c9b21d91b84bc3eaf04e53064d3af264c9ed29d5abdfa11  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2015-12_W1.csv  c5cbde279d876edeef684acfc14e5d38855ebbc1867b8055ebf8a4f70f7e715d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-01_M5.csv  d3be837a47c9f63e9031e39ffa0b30d2b8e21f79261f906cbdf04e341d206e01  rows=7104  pass=True
- data/processed/xauusd_timeframes/BID_2016-01_M15.csv  4707c46b78b5dc8a2af5eafcb98f1d3b6ec48b92872ec5978c0560a2a3812928  rows=2368  pass=True
- data/processed/xauusd_timeframes/BID_2016-01_H1.csv  a7948ca706abbd3d97e5d0d8e328239313cfac85a4b81f4b2f1e36fca3ac2613  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2016-01_H4.csv  15fbc6c507efcaf1a4eafbdf83aeedc3185964850596b9f52c240a4cd6d3f8ac  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2016-01_D1.csv  6abb8426f3ea45387fd71aab9120644e72d9235ba9659c02d06cc0c644a45b4c  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2016-01_W1.csv  34c74256ca56c049c9130ae7114a3f7789537de0251adee0fbcf28e8d1409502  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-01_M5.csv  8ab66d771b7e2ed7febcc4b983fe6f466d11e8f527fd65a9f92b382902446eca  rows=7104  pass=True
- data/processed/xauusd_timeframes/ASK_2016-01_M15.csv  dbb6d2ab2cf2928adb5836e97db9e803b31a3995d0ff02efd995ae175e51faba  rows=2368  pass=True
- data/processed/xauusd_timeframes/ASK_2016-01_H1.csv  311c7d8486769fb17b5229ea623a2cb31e27e764d4592d6ac2ac55ac855c73b4  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2016-01_H4.csv  0fa124a5781a91202b66418ddcc062c6245af2140fe26bc8a0a00507ee7ab8ac  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2016-01_D1.csv  d49b0dfae35ea5f8c04ada492cbfcc947b88405f3eecd9e64c1a9efb3ca7fc03  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2016-01_W1.csv  962aef2c3b98b6aded6db47c099c1f4071c6219ba812a37dff9200c90c1e94ba  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-02_M5.csv  c8b787f776c098c47efe9bbce6acbaa326ee5ad2f2e970bb039701ba357fe659  rows=7104  pass=True
- data/processed/xauusd_timeframes/BID_2016-02_M15.csv  0481a06da7f253ee2ab645969cc753525b7e0820c85e52cd01ede086d98c0d5e  rows=2368  pass=True
- data/processed/xauusd_timeframes/BID_2016-02_H1.csv  e946fd2f04a3dc54e1ca3a1eba30e33b738a08350298a184e7e7a26e47bedeb4  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2016-02_H4.csv  95bd30d26dbe4a7d6e793e99cbfc26cf55f1aca5266b843d96d0982ff3039d76  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2016-02_D1.csv  33d79571d0ae182b239e210df177967bc0483135bce05ce50b6d9292e7ada232  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2016-02_W1.csv  f9b533f24102f2a84099a0664a3111186f10423c886b406572e340d67da173be  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-02_M5.csv  25f0be6c93a7b3c4744ead2fa8d984b3f2adcecd3b195fe2d7d989be1b0d4c01  rows=7104  pass=True
- data/processed/xauusd_timeframes/ASK_2016-02_M15.csv  d852f481f4826c31fc193e5c89313b1bcc4981ba473a9b813d9f6fe63ecf0a2e  rows=2368  pass=True
- data/processed/xauusd_timeframes/ASK_2016-02_H1.csv  851ccf220a218f559f18722f82afac3ae34bec490ccf6cd635350b874a1560dc  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2016-02_H4.csv  da2fd043a9d5d46de2d856b4a8cdac2857190da925b2fb98c03c7481df7aca6c  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2016-02_D1.csv  5e262ef716ce4f5fd836f4851a2a60e516f56aea83d61fb25262df945ca60a6f  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2016-02_W1.csv  d3bf9cc080d068deb29660aef0de1984dc06c92cb41c792157e3619960ce18cc  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-03_M5.csv  4db80e330b0cc6f427ffcbe55bb7665b2ed4be5b5393559405b832e4996af6a1  rows=7368  pass=True
- data/processed/xauusd_timeframes/BID_2016-03_M15.csv  f5037d1a10440b37debde147b9651a121bbb847f65cc03028ec8642610572989  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2016-03_H1.csv  2ee5681d82e0aa8e7feb5e15d0a5001e80fae658985917a311512dc6daf65ce2  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2016-03_H4.csv  87dea32b6de4534469dc6fb71b7c1c1008b46f99020768e12ee0706dd79a88df  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2016-03_D1.csv  3d18434feb94e67f03e049d9d92fea4c1f73c022f67d234c52c264a10a3f09bd  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2016-03_W1.csv  d1286a2732841e4f9c3b2e380ee969a219e3830d96d6d25c1f394cd06c6c3d31  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-03_M5.csv  cc925322a560120f0b8e54d632fae3c7cd4889cb2b062144253f93ac8fdb5a31  rows=7368  pass=True
- data/processed/xauusd_timeframes/ASK_2016-03_M15.csv  1051ba3cab384ee9d00c5e26dc762057fb891d40682e2864597b1a0e71afab21  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2016-03_H1.csv  2db7c82540aeaf66604cf8441cb51a833a57b37001731bd09eb89d3818471c9b  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2016-03_H4.csv  c396af5b696b11c8bd5320a5b4c4f7ecc4125b00323fd0b23926a87788ac9d9b  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2016-03_D1.csv  be0ada23db5467cd87f5e81afc7f4a0f2d1007d377d223913a96f892eb383817  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2016-03_W1.csv  91adf3ed38aad0108b33b531d8e8b50b191963dd6146cee4758e263a72a36e04  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-04_M5.csv  b22d673259c68a649929fccd1eef4240a0ac9bb8d49e0242a139d648aa3aabbf  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2016-04_M15.csv  d6732f604eb4c39402ee0b0628ae69eb8164ee841769930a55a991e4c465712a  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2016-04_H1.csv  12d4adfe3fc0e25fddad6f0262185df5951f1f99907be23d3833609212d522a7  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2016-04_H4.csv  1249e3a28dabbaa473bfa8f443dc0a6f4606310a7707e189205ce0962b3efbfa  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2016-04_D1.csv  a33db1db8e10a5db5bc38611c49f394faa4af8951f6a4a31435c3d5441b898a8  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2016-04_W1.csv  49af4188c46c1acdf7d97e486f738007d609e3405916b9d7bed91bb2d35976df  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-04_M5.csv  99a41532ccb59ba2bd4d4e5cca38440316cc73ea53c406539e2dd99da6efa82d  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2016-04_M15.csv  47a7212cdc8ba5274c366de61c978c094cf4b8258b41a12c4c59382f946aa93c  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2016-04_H1.csv  c299accab56488927f4a01bbf2371de7f3d95987f28aa7e4df573f36429c9644  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2016-04_H4.csv  0a39bba6df8e0120eb2c0a5c4d393210861ed3bdcedf57844c9eb4595b01c69c  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2016-04_D1.csv  6d3c8592af7367c98c97b6b3708e09f5132a6aca8d23d7cbca8cc9fa3dcf0467  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2016-04_W1.csv  45a767cf8330614e3824673995669b8d167eb2d5e3187749b49c4b809a595b30  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-05_M5.csv  94417cb480b1143b049ae7414e53eabb32a37601b2c497940a809ca2ed1713a4  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2016-05_M15.csv  fe31e708b5360c4f19de664a84a9a31c6ef90a2f7e9eb8c75c28f8e34f43c40f  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2016-05_H1.csv  093cd18f34415be89558218b93c64e1c2874719c353f6fa54e584efba2696842  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2016-05_H4.csv  76cc3d137c48fd60bdb3956c437ec7ef0a4b395f6aa566bd2a0f2cc23dbb3653  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2016-05_D1.csv  d40d4ab1cd119f8c7b8d3053011cf9b336f4006a845bdd0435f533a42dbf2ede  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2016-05_W1.csv  a80f9d01b7f1753e21c74383560edb28db13b20195b021f89e0d68962a1e179e  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2016-05_M5.csv  972ad1e1ff43048323481f3be1f61193d8e26aa651a1134393d1029eacc7b3c1  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2016-05_M15.csv  7b0fcd9f122ee3339bd18021447f6a912844cc66058094b6150b0d7cf8c3f3aa  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2016-05_H1.csv  178515698928bbe1199fc1f8bd9b2634cb73e5282bb1934ca25a18fcbe2a7666  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2016-05_H4.csv  461977129c58cf0d6c1f3188b0470d897c9b0994c8f052cf0f55973382c13520  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2016-05_D1.csv  1555a6865cc3173c7b93770379d5af744f4a87721f71f7bdef15420d5bf10b37  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2016-05_W1.csv  a572845de55281446c7b0f407a827a3c249c92ac3236961fc8cd272d02ded668  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2016-06_M5.csv  81b7d8173d4220813809a019b3a589414662cdfe83bf1acf31f68aa092c1ea01  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2016-06_M15.csv  03b0d345c77c3aae0f07a1ffc0926fdeee199a15fc97e50649be1b77101d200c  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2016-06_H1.csv  07319d908754bbb0c0d135de114b4b2140ceff3b6f5f518dbc4012440c93dc98  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2016-06_H4.csv  2f3dddb3225985c921e33c6a07b1a56cd669e84208c854cfee00e57ea3a541f2  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2016-06_D1.csv  691dc76c8f8c5454e4ac18c7dfcd5cc46400701d00040a8e942dee5e9ce10191  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2016-06_W1.csv  da06268139eb2ed228beb96916e0952b906f06f4ea2f09477433f11cfe3a5fa6  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-06_M5.csv  6dbd1739933405a657ac6dff101c19b3d18f051b2c80f699a29f448e8ee5eeed  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2016-06_M15.csv  a92d7770ab3f05c19e3328715267bd44c17a69af5865021cb4723dc7b975f080  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2016-06_H1.csv  8822fc4ab09ea9aa95f2b7250ec8d462a31c910fe4189fdb59d5cb539f8b7b85  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2016-06_H4.csv  6aa89e0c3cd8ef83d8e8ee833f65bdc454b3d1080cdf5440675a0cc591368398  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2016-06_D1.csv  490af6bf4726430062cfc026aa2fd1ead27897ebc10f8c8b27a24c1d009525f6  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2016-06_W1.csv  5ac824f86a0f44f6d478777b709988264660e09e228e28972d972f30669f8041  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-07_M5.csv  b19c8cc33487f423c14903837aae51b68548d15a35cc1b0b5127e589cbc6e3e5  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2016-07_M15.csv  01573f79e6879d9ca1ce0780ffe1dbc6a256c008bb620ab20db4bc689279357c  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2016-07_H1.csv  5739baf54ccbffcdc7ae7be477a91fcac4b02935d922d48d9799d6d47a589d4c  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2016-07_H4.csv  54b093edc4c11cee83517a678bec029a795b2ded3340fba4be3b02d245241b8c  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2016-07_D1.csv  ec580101eaf713698b7355870cb49dc36c4bffe6f67e361a0e09bfdaccdd8097  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2016-07_W1.csv  4f446549aeefb0b0ce63f5e9cbe1b2d2b09d403f6660575cbb6bbd6f1b05b557  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-07_M5.csv  006e9267e256af03c4c9465bd622080c1ad74a04f0724c1da6853e5b44b4dc26  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2016-07_M15.csv  4be8630958bc44f49d8edaec92ad4fa486d420f3e09b4756133ff41df96ddf97  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2016-07_H1.csv  4027943046d831705b9a47a4dba543abf8104b055324e70782c03c6ee3f90709  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2016-07_H4.csv  cec37af931f19faa37e6d83ce297d617ff0aabf6c7aaad63932cc538ca517775  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2016-07_D1.csv  12b107ea35e475b6b402bd0f4fcdc2a2ace7bb500089f9a9474134a95e2a6c52  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2016-07_W1.csv  759a514445080c5c08dd98732bf999a7a6fb1560376caf19035cd4e7c33fd96f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-08_M5.csv  bc7caddd95fcab3cf0175eb0cc2a4d1b29302c21d94d857b090a7d7025af6440  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2016-08_M15.csv  000693411f28f6bbb7bd8d2cc932da1d431a709ce3c3f69328c9f535526b1080  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2016-08_H1.csv  49ac4a113f670c390ea60aeed006896f6498963c182f266b5f78e836cf5b540e  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2016-08_H4.csv  9b44fcdd1cb9be7d16ace602c57d6999d973294873523479ca9c30a7211cdf2c  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2016-08_D1.csv  27ba22880bd27849d1e2754c08f0f41b02255304846cdf47351dbfa90ba04abd  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2016-08_W1.csv  ccc7c97e110af688ae7bb03617836cdba1625b92022cb9755177126343f1d1a9  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-08_M5.csv  b389003792818faa0070e3c88c9b4e0af19dcd418890b632ca66690436ee50e1  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2016-08_M15.csv  5fcebf4b5a61b1d2ee96b49178fd609d92962ffdc74162c83645f356f73c4704  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2016-08_H1.csv  461cf32f5e5de0590411bf20902b9e6f2c12593b467954e7ddf6fa4f9a95f838  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2016-08_H4.csv  3e61bc2623baceda4d301885a84687577a82752927ee3d07b2860d0f02e05493  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2016-08_D1.csv  f4585e55ccb2db3db6cc3f263884b8e65bee1ba3ac4ed190fd2baa4e6a2d4b41  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2016-08_W1.csv  fce5ee903fe64a77f576514892a2ad768454aa3eecda05fd12e683757298a3b5  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-09_M5.csv  b957041d84ff20c3c59fa869080c2d7bd6c136c65b76b9092c7d067e2da9a18a  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2016-09_M15.csv  c5d83b901c3f8cc38620d6f6eeeda93ffa49efa81e6c473bf4fafa038a5ff01f  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2016-09_H1.csv  cda5b7215d15e1c73ee67af8ecdb4d138dde808c2bfec521996fe8dc93fe8488  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2016-09_H4.csv  8bc00d219dd7b16f2455e86411c2829d54c15be56c32b461044b910e51606767  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2016-09_D1.csv  065c2ad9971599675dbabda420c19c42908ccd954d0eaf6c0b24c64809974ba1  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2016-09_W1.csv  0064259245ae035727c83aecddd74e2a63f3de0867c2a9d52492d213befe3707  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-09_M5.csv  aad7ccd29506d6d93bf8a1d2642eedcdeba751ecbe4ddb283aefc2e093451c27  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2016-09_M15.csv  441d710f374161b5addd687056ce39f4ba4426dee2507c1bcf0ff96a77213311  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2016-09_H1.csv  3eca3fbef0d163f294cc0aa4281693630d600679819bb292543edffd69965b6f  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2016-09_H4.csv  55762640735d2ac4f62e1c838312e76b896441bccba7f92789477bab591cf683  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2016-09_D1.csv  eaf138c32d839972d873c56b42f5f8da20a3186647495623c4e884067750a2c5  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2016-09_W1.csv  0a6499d2f592bd9b03ac4077dc7caec05ab018aa2255d77d592cddd94d894de4  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-10_M5.csv  b8c78299d7238f8c76fc7ea1a1c143434fc35519b5620f585b798adfae766b92  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2016-10_M15.csv  24b18aa60a7e87f6f8d5c35b34c5e5e2ddff424ebae3f5d0e6f77cb83ca45653  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2016-10_H1.csv  d77b781c7efd410721813921b54560d41b895cb115f0bfe433e23dcd7d49d35e  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2016-10_H4.csv  a612cf837801493c671320a3ac8299024d3ed24654d9b4f260ee971cedbc73aa  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2016-10_D1.csv  33d709988fb9b4da119c3a5087fe74af7aeb42b263fc652433a8c2caaab0713e  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2016-10_W1.csv  45d95456e85c578c34d567b58c09bd76ffd6ed430d534e1fb08ac588246bd5f2  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2016-10_M5.csv  ac2f43f921d920d6ffc527625937b09e39feeee4a0240e6cbcc654bcf4c55226  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2016-10_M15.csv  225e91dc93b37d4ebbc9d2de36d9f5dbe730912e54a2e52aee7aabff152621fe  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2016-10_H1.csv  aad5e0bbcf6129c22f0d23fb44cfd24e41aaef05f01fb5fa4bef2e8906f493d6  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2016-10_H4.csv  9a0edd32fd07c723fed00071390973dfa02682dc826e7d92d5568b49faed5aa7  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2016-10_D1.csv  136491918e2705ecf6135cc6634639cf95812ccc55fa5db1a7763b9b39d52776  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2016-10_W1.csv  63ac2fadcfaf72a4b7ec5c2cb79acd2f29f3f47f6153f4d3f6c8aaf9d2690ed6  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2016-11_M5.csv  68c93775026cc501240a98aa6115254238b0def511c286d5ce249f6e9e0411a5  rows=7341  pass=True
- data/processed/xauusd_timeframes/BID_2016-11_M15.csv  da2620ba8dbd05b9a77b101fee9651e59f187d59cbe59f272355c7aba88afdcf  rows=2447  pass=True
- data/processed/xauusd_timeframes/BID_2016-11_H1.csv  a01747ec2c215fd3e6333c9dffb2ebde874697fc90740dcbbbcc9dd94a603d47  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2016-11_H4.csv  95205f212a98f075de89cc5da0e1cf8882931ff3801d40aef27a4e85f8bd0c71  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2016-11_D1.csv  3925f88b8a41693024405bb4d984f82f5e8006a39ee630be95f56ce8e76b8c1e  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2016-11_W1.csv  b658f51592cc5a647be805dfa4cf16d24eb2dce812f35facf21548838b2261cf  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-11_M5.csv  42430cb0c05fe54a1456018d77227a2c8103e2cc9a83f6d1cc5032bfeda1df0d  rows=7341  pass=True
- data/processed/xauusd_timeframes/ASK_2016-11_M15.csv  9f82bafe15f02445e539a5b2173f95a4502af653171b3b8a3dd2cbd0a43127bf  rows=2447  pass=True
- data/processed/xauusd_timeframes/ASK_2016-11_H1.csv  11c5eb6b697ebf9a7fb9246a8fd897d9697ed7ee291e5f638ccdbff23c2d0a2f  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2016-11_H4.csv  2a3c363cd34557f71d32479f57a0d1c1746fc79f457d9803c9c51b7811d69467  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2016-11_D1.csv  23f741cc4601ce7b120773a82dc6dba4bf05e21ca30d94fd46abbaf595d39325  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2016-11_W1.csv  f12d3a09675813c6049001ee671f8997811b3b99734af389af714a73764c9366  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2016-12_M5.csv  843b2667665a065193a06f0fd4f9f44d04843f73eba7c102da013de88e2754a8  rows=7080  pass=True
- data/processed/xauusd_timeframes/BID_2016-12_M15.csv  6c3969732cec9732015f8544589e71d0235c4c4037beaf6f2481ee3181c48b10  rows=2360  pass=True
- data/processed/xauusd_timeframes/BID_2016-12_H1.csv  3ede3165ee4edfba402b3184ea85c7b10fccdff053938d209e78fab2f12fd52f  rows=590  pass=True
- data/processed/xauusd_timeframes/BID_2016-12_H4.csv  f77c5a8321e42209c44bd6aea9fb999911caeee12685a3378cea83fbb74b494b  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2016-12_D1.csv  bb9abe8229b799c612796d40159bcac3678ca142ef0dd68433ca27695a375f8b  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2016-12_W1.csv  f20b01e55b14858c660e4be10621e95734107aa66b4a5bf326c18b822024ab44  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2016-12_M5.csv  a96b7a0c39b876a92819ab8517183f6bfd48b9da3a8043e4a5266227f690f7c0  rows=7080  pass=True
- data/processed/xauusd_timeframes/ASK_2016-12_M15.csv  f5a92f1af31a9a8eb594208e945231a3dc8e045c614aac14c1b97f3e8c3b6dab  rows=2360  pass=True
- data/processed/xauusd_timeframes/ASK_2016-12_H1.csv  d5c94b807315ff771c9a0123546459b21518e6596738f4d7643492ae46cdd0c4  rows=590  pass=True
- data/processed/xauusd_timeframes/ASK_2016-12_H4.csv  b455376bc1fcc29a403ca22c79090f51042d4447581471ffbd5095956127060f  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2016-12_D1.csv  fc20f62eee7b47ac316ba10f62c8acb6179c26bfb66669e7b7c66594e3898238  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2016-12_W1.csv  eb969ca147727bae4df83241b9790a8fd3352bb2e3517a090dd91de5bf1c9d8e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-01_M5.csv  3da689df61a17c5bd7f6d53dcedbb5433be141d82af9397346f1fa885d600762  rows=7392  pass=True
- data/processed/xauusd_timeframes/BID_2017-01_M15.csv  9394f410a40f6936c17d1e56870cd6f4092cd75795d364e02f6ae8a0bb89dd2f  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2017-01_H1.csv  2ef8e87110d7cb0974699a1acfe5c607de368b9a9f1afcda9c54b030faad0a7a  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2017-01_H4.csv  1355a997bc6f72a331dceac9031dfe18763033a16752a26ca0247e2d4fc51d12  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2017-01_D1.csv  8ee25a1066c54e95a450c7ab276c784f1281a1b4de41a9cc8a32f0a0ac7cfd9b  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2017-01_W1.csv  8ef664d118f09edfd59a9c0ee8becac5d0df8319c9fdb37c12747b61dd553210  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-01_M5.csv  4322308b44251e34083704d257fadd01f419a3e663c467f89183c8106af60884  rows=7392  pass=True
- data/processed/xauusd_timeframes/ASK_2017-01_M15.csv  c61900a169e458d8eae965c728deeb0cd3a070369dd7ea0b310f4df45292546a  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2017-01_H1.csv  fe73b7c6108c92498960dcf8715be008a7748522e9dceac89b220022495aa844  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2017-01_H4.csv  28d580c85f3d0e5db77267d3aee47a1672bf1d604901b31d7d4bf8860e6f9217  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2017-01_D1.csv  92dedfe1c32b596f3453f9e8ff70d35d5e86db887aa459017cdcdd82fcbd6afb  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2017-01_W1.csv  f3ae1bae4c2d3e961f0ee11c7171cd59075ef89b9199f4da820ee05560976dd0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-02_M5.csv  784164f739b66140e2982cfdf6815e5234e143bfce2ae5810d294bf400cc34db  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2017-02_M15.csv  2a49919aadca58b2563c5aeebc082021b1ba699672359d09745189805c0c10df  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2017-02_H1.csv  5faa3c74ef70cbcebe762054bfece7c4c78230b607c522a1ece5262304c099b6  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2017-02_H4.csv  12f86e3528343b4010b3d73dd8b94777baafc29da218d94111025f88f89e520a  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2017-02_D1.csv  813d967b9ccadc69ba2b38e01706acc3c18807829d676164e0adc7be032ab680  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2017-02_W1.csv  f6052c2ad23f0fb471f5d9b8ae13b3bff906fa15d0832d49da76eee41a939db7  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-02_M5.csv  c837eeb8c647ab9acdc71f9f60753b6ff723120458fe6ba2b19ea78460a171d3  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2017-02_M15.csv  5cb895eb17ad0410ad786e94fad3b75486eb53467cab7022ff421e0752f88467  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2017-02_H1.csv  64860df04cbddb4232a0fbfd6fdec21bcebdd1f645899e482c7dc10d767a8f97  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2017-02_H4.csv  8b851c3a1246ed795e0e615df0c094073c7461bc6be8bb138315eb8f5515e24e  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2017-02_D1.csv  b48316f2e2f40b13b4075fad08331698b7310e8d7c343d7f124f7fc5c520a09b  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2017-02_W1.csv  55b2d14497cf9849c36fae06da546b1ffac36e83444cfa183ab5bc5c146404b6  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-03_M5.csv  c8b05e4695f837c860a839e36d990371861504e79bc90dce61d4c9aeb7fea9af  rows=7620  pass=True
- data/processed/xauusd_timeframes/BID_2017-03_M15.csv  5cf507865fd01e8dc08a67af0fe53db329941afa4408fe0a0bfc009124ebac60  rows=2540  pass=True
- data/processed/xauusd_timeframes/BID_2017-03_H1.csv  f8f6a04da42904643cde6093e7cd5310b51c767f87ab98d9b482328d6a467469  rows=635  pass=True
- data/processed/xauusd_timeframes/BID_2017-03_H4.csv  1dea14c871544305f042aa91c19097e0dadca5e2140e339fe08428ba208199e8  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2017-03_D1.csv  ab01e5376d4b723698bf76c832e79d751166cf5fbd9dabbe52aa899c258eb52b  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2017-03_W1.csv  5552e073817e9b68149ce97a0b3a61601da58eddbc3e83b1a09455b33f0f18c2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-03_M5.csv  d3c1d21b803a4dd350b1f7ac3fcff87a83e14964cab5d5d5124ead70b6228783  rows=7620  pass=True
- data/processed/xauusd_timeframes/ASK_2017-03_M15.csv  0c43f8a955a245e8d94a41dd6a0a3ee84eab06ca41c4f0077f39487248d2f20f  rows=2540  pass=True
- data/processed/xauusd_timeframes/ASK_2017-03_H1.csv  b028499640d7072e840826086bd00f74b0b26d722c2c6a448749d60a45b464a3  rows=635  pass=True
- data/processed/xauusd_timeframes/ASK_2017-03_H4.csv  58166f2f5ea86abd2d5106262691e93159446baa50c2e3875757b87eaa96212e  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2017-03_D1.csv  c86c7d764dbe3db66360afd7131309d2c9ee56459b828919d0834d248ed55d89  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2017-03_W1.csv  7c40320b2d7a7f0c6752a03f23bbdcc3f7cac1135930d2dbd73fbbb9afbb2739  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-04_M5.csv  f9e4701b9c0f7a7eb3038788ee8cda89884f1d6976ed08640157e7a1cd2c4c0d  rows=6768  pass=True
- data/processed/xauusd_timeframes/BID_2017-04_M15.csv  c4763780a427a18512b8290bb31d921ee4abe58c4d87f1c82d4f8eeea45037c2  rows=2256  pass=True
- data/processed/xauusd_timeframes/BID_2017-04_H1.csv  f0fda0e36e86fc34a0721e63142da8cb842c757f24dbe782dd99d9e79a13b415  rows=564  pass=True
- data/processed/xauusd_timeframes/BID_2017-04_H4.csv  aa43d915b56cd36d70ff66bb1ae444ac47579dc53f839f7210e509bf10b6827d  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2017-04_D1.csv  f6ee24690e27d04d4325cb247b36df09055f358858d362799f26526e249cb609  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2017-04_W1.csv  e6885049233c6bc9eaa553e24759bd7c6b8f079c30fe64c855251419d8d3fa50  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-04_M5.csv  dbc0b62693d913ffe6c5a92b1008dacecaeaeed28db1b829ac194d1d8770d0fb  rows=6768  pass=True
- data/processed/xauusd_timeframes/ASK_2017-04_M15.csv  703f143d5a885aac199988927f8b3268243c08fbfa48f0cdc98e0cd1a1d2ea2b  rows=2256  pass=True
- data/processed/xauusd_timeframes/ASK_2017-04_H1.csv  9976ec3e07be49da0c632dd4ff83dd7e05591661635355cbdbcde00c5b83cd9c  rows=564  pass=True
- data/processed/xauusd_timeframes/ASK_2017-04_H4.csv  5e9c245928d88a7061c3ba58ad8550c9317cdd412db69e7561246c9b1b01cdd2  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2017-04_D1.csv  2125682e59fd82f047d1712bb46520ddb7ecfce036616a972322c2203a85d021  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2017-04_W1.csv  8fe5cb5d41936a83a1a459eed346b30054e934eed4b377d08d5ca1980837cb76  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-05_M5.csv  4190c6b14516691541d60e8e83d2f84d0841436a9ec9b60196b60cc2c2a58e4c  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2017-05_M15.csv  7368558427c0b0786481a8aa48c469109f52c54a2a34c676348ce6d78280ce52  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2017-05_H1.csv  2ff156ad7cfc3134e67342bc32abb29c6f441b766a048c34edf3b7603bb06490  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2017-05_H4.csv  7db621ee1eebcd15fb0e236c0b4e1aa59b6acb31f041cf63b716351e08a0e510  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2017-05_D1.csv  66dc28d62bd9415fc5c2c25a24b8360cc7c456ef3c76f5b34a4760390cd7a361  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2017-05_W1.csv  f7b13ec7eb31a15ccc39ae5057b62da51495a899d5e1fc414acf7b9ca1c62190  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-05_M5.csv  1ecb8bb901643000a184baf642952333922c88bf6511ef1ddbf4d5d2f925a596  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2017-05_M15.csv  e70c6383eec7956e34889875e552f0318cf975f10f5b6898ed63783182ba2dba  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2017-05_H1.csv  2b5c0a287a3748fb7b8fa1659e463cea5eb47f6850d56e6c2746f9debb50ab41  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2017-05_H4.csv  5ef9a5766b43a0be1efddd5c915df4ae2cb806da69f5ea8a9010642d132edc2e  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2017-05_D1.csv  5369276256b8919c6bfc4ebcc43240b7c1f1e9f66b95333fbcad967000797a6a  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2017-05_W1.csv  e6d14312a2378a083d9e6d1bc3dea4bfbc36a8bd0fc3db1ed8346d7a49f3f91e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-06_M5.csv  1d7e652f282c0a6e9a509cef19bc27602941879d3cf2385b6cdd6bf9f7a3d301  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2017-06_M15.csv  048ab2798619f86e4d58906340bcd1db71774452de0d29a5ef7d026de8df6c8c  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2017-06_H1.csv  cbf7a94b6ab5b2503612430261e6867d716d2ce532e46bf586c860382f835905  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2017-06_H4.csv  7f742b46807ee48fbf357be2e88173eafff113f726c01a70a900c8d655674a06  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2017-06_D1.csv  2e164871707cb472e4c0cd2403ca16ed6ff79e9fcf62ec316d26a6c9a08109ac  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2017-06_W1.csv  b4bf8035c86e76647671b0621e5567261905bbd66be87f13494016daa69848af  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-06_M5.csv  914a12889fffd6cdd6c607c780c5b7b13873f2db7a5faf40e9f70ec906594a5a  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2017-06_M15.csv  e6a5324d92a4ef0e1e5e04ea2a9e906d7b66163eb3e66b5a681f65c035518d0f  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2017-06_H1.csv  d0ef076551bc72c6a9ff23bd6f4ef3fc49a917649503c03e3a1ddeaf77004cd3  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2017-06_H4.csv  36e8aad61b3a97db9f831813dc9eaadd625465f44fd9a683fac93f6ad720f435  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2017-06_D1.csv  d803dc40a8987c09a6772e8fd059946420d750c0cd85c79be5e9677cea167ef5  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2017-06_W1.csv  dbb3b4a2fc992ab92874ce02df63b7b321fb87da64b2e9358c8d96f38982d316  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-07_M5.csv  c69cdf5fc072a83f4a42e4cf5c99852c102f086650d3f2f5b4047ce0bf3d2c14  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2017-07_M15.csv  b4b937764067438e28fac994a0dd17ff928690f8d05a4780818326656016e1f7  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2017-07_H1.csv  5705cc769400d82e8ea43e1131710e09adfa596ce4b3e15f86a48fdc6fa2290a  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2017-07_H4.csv  21d1d177645223c4dc52d36e6d8d34c17a537c989aab9b680b81e815cbb2e2be  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2017-07_D1.csv  0f7580f5b12e6bb2989c509fad0995dcf9d03e5318c4a7e0872b2ae62bd2db1d  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2017-07_W1.csv  2bcc8d1519646178ffe090eaa9365d15b33304997b0dcda8502a66352db07502  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2017-07_M5.csv  5d3d5fcc47aa42742947a0b34d6adaff210655273ca0d010e5fa0a39fd9fde7b  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2017-07_M15.csv  3620ac0e3c2c44252fff49ee9a54a883dd17933423f51c70aa15e2145edf33bb  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2017-07_H1.csv  a79ff1ee39717b74dfca5732f1c2805f05c75e46953b0f2d397abdbb1857db70  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2017-07_H4.csv  861252759fa2ac8cdfc30cd07d41f87a31c45a5c8c070d4439698f5aa9ea23d9  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2017-07_D1.csv  b87e31185d4d12013e5c234c08587a5b3bb72a0b8bf820e87f86045b16e9622b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2017-07_W1.csv  fbdbfbe751a8c1398b7dcbc39cedfec620808ffe693a5741729d1164a2a96873  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2017-08_M5.csv  68c4ca8718a780037f151463a3d73d8166bf1ee1274645ce819e80c8701a063a  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2017-08_M15.csv  518edeec28bb99955b24f7b2bfaa39ce41982277d45b073bb970c6a8afaa8f54  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2017-08_H1.csv  5eacfecf21a3c826f2e185989fc65e301a88a46feedc2a05873a761323960123  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2017-08_H4.csv  642b7052d150f89b9f9379ea879a1d6d49c28d8141fa660bed155a63a4dd1862  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2017-08_D1.csv  9552cd11feddd555c7fac064f2bec5d8f8bc2112ca1d99cd2c8afb670e9faf1d  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2017-08_W1.csv  f146e6d359dfc059c4fd67bfa6fe3af63963a8b375153ee3d846fd4f9dc35847  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-08_M5.csv  15d7b3ff1fba43a8c347afd0641b38ed7e521b01a855e25697a4a4dc937ce40a  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2017-08_M15.csv  c8ee7395d204f6e8dbad34284ffce0f135389a8ad2cac6ee1d4c9d641d7594f1  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2017-08_H1.csv  faf63fc26fdd82cac6e3ccae90b85c252b3fb1659e1c6d2c21327e45dfb26601  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2017-08_H4.csv  e50f61215af7e50b24804a871d1b26167e82b4fe73a283629a2f0d9f8ca4e824  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2017-08_D1.csv  33f51f6bc011a51a7c05e44271f390f734b5846e9f017d9ec46e93eedd61c581  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2017-08_W1.csv  d969f893803fa587d16762eb72f5f7543b1cac6d784507fdc0cced75a89064de  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-09_M5.csv  6b67d452e50fab18db8b405f0abe42bb65f859a04dd13ff0db5b7be0f084a179  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2017-09_M15.csv  6b181b8ecd4070d3b76b40246cd5269fa1b0fff7562599c4030e202b3f38e363  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2017-09_H1.csv  b06e2abef0259ade37d08f9e6fbafdffcac37f988337b1d8835db79253a3ae34  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2017-09_H4.csv  1f687a3581639bf747185980c05397b022b81626cf31f2879e4001c07466496e  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2017-09_D1.csv  71a15923b1a29aadf67bc5e2483ab661669ba9bceed7e7571d73b180d99e719f  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2017-09_W1.csv  78746445c0c9b8f8d1714fae8dc597990caf6bd5ae89da43d40a45d5fbc3554c  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-09_M5.csv  ab8a342ff1e63d8955d58cf894bef9e7dd21cde87a2f79785952968536d133a2  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2017-09_M15.csv  bc71ec3ef74bd58f9783e699ffc9ad8aec5195e6376238cfbbf51d2754f56399  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2017-09_H1.csv  4d68e86946a57383ee31fb8c4b60a426a86da9bc632e8bb846658a71522c36f3  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2017-09_H4.csv  8ec56ee942b594762e7085e6f6a766572e16065976f8fe1f9e156ef6d6213d90  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2017-09_D1.csv  258e844fee8f26da6c8dec4b3e58e466d3ccdce58929eee52506a522518702fc  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2017-09_W1.csv  fec5dba7ecf9f81d752b875f129c9f92d6367467efd4314b77e6f4e9abb3cb1a  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-10_M5.csv  0345a3757d7f367ec4c4497b05a0ca87ca156e23dd1825e783669fab26c5916c  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2017-10_M15.csv  9e87797d7d994bedefccc93bf0da868dae5fc8bee402be56cb223888159621bd  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2017-10_H1.csv  5eb82e0408b7982db31a6c47f77b96da4c9f4cb1f8ffe894da840bf3a4807fcf  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2017-10_H4.csv  29a877eea544b323818145812be8513ec3ad53b989361c135002ca10250d1530  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2017-10_D1.csv  28b30b66288325da3f250aeabfad081ab84253474259410d3945ecaf404e6a3b  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2017-10_W1.csv  b592726c9527a51589bae3752c05d72ec4e9702973641983d69d32dab84bb267  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2017-10_M5.csv  8157c4c5977d647a0a820bb3b268841b31f1db28099e83202f6a3a7509646fc3  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2017-10_M15.csv  25f6c84286d0ae9f1470070caab2db708cb5eb830ea680c59d5db1cefe68197d  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2017-10_H1.csv  d816d4ce118493ff99ef9375205c8644b57ccb080d7873faee2e0bc713f3512e  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2017-10_H4.csv  e4009a7a70744d8600176ee81ae5a029917099243ca450509b34373e12914a64  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2017-10_D1.csv  272e29878983ac6d970b9248ebe57a85b429b53c52721c42c1e9536d18e51191  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2017-10_W1.csv  189698f27314bbeee17a26a2314605e16c913a30e79af117a5d41ce369c3b524  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2017-11_M5.csv  006616d6aa2bea10942a6faeaf6c9ca7e3df04163a047e228e5b6891577c9fd3  rows=7341  pass=True
- data/processed/xauusd_timeframes/BID_2017-11_M15.csv  18f955d2356c0e74ce79a00d1f688fcf735e0dd0ca24be1f296d196087e935fc  rows=2447  pass=True
- data/processed/xauusd_timeframes/BID_2017-11_H1.csv  0fbb9e88c5a255e2dd41e4ae3caf65e7347c051dd651e46d49fde8fecd74b211  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2017-11_H4.csv  4d728cc26588e9f461c802932892fdc29a6ad8d9331045c7a94a7cefd215e9af  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2017-11_D1.csv  ee73a3caf32b6bd8dfea10d7cb2db908f55928a50f6d6d86535ee137e87bc61f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2017-11_W1.csv  35ba6c42e01d17b123dd448a38e3fb513d43a17878381790aab857c471a981f1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-11_M5.csv  96b432709105946a82848982af51f1af89e2700854701dbd4a147d955473bf0e  rows=7341  pass=True
- data/processed/xauusd_timeframes/ASK_2017-11_M15.csv  8b67cdcee437b9851bf55c3a76fb62dd9330d65a517ad4a430c2f96be8b77eec  rows=2447  pass=True
- data/processed/xauusd_timeframes/ASK_2017-11_H1.csv  df36ca62a79eba116cf2787a3b3d47808b7b23ee91c08e2cae5584c5269bd212  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2017-11_H4.csv  95e6131bcccf7126dcbfc61b9beee23c9abcd057715206739951ec20509098b5  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2017-11_D1.csv  f04c2eec9856b8b96e2af44e81580f468c9db90fab399439b565adb9ea2b5ace  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2017-11_W1.csv  ec606be6ea9544b10e4b253b6ba05bd886312b18f049aac21df1af38c8bf6dbe  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2017-12_M5.csv  0f329823f6a973cb2a2a048bf19818e1b63cf27b0f8b026654882f145297b0f2  rows=6792  pass=True
- data/processed/xauusd_timeframes/BID_2017-12_M15.csv  a8cfab9f66d2dedfb5e5b6e88e6332ddc84fd17b9be275c60455484602dcef6a  rows=2264  pass=True
- data/processed/xauusd_timeframes/BID_2017-12_H1.csv  2543032220a466fe069c6954f99e14031a1d58aabd26723f7a37207b25884e63  rows=566  pass=True
- data/processed/xauusd_timeframes/BID_2017-12_H4.csv  d82ccf0a849a31390bf8639a05e9e275c43ef437492bca007df559a731955916  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2017-12_D1.csv  74a6ac9b8b1fdb0ea2d5d42bd3c79c426bebf041be06a85b7fb6d5d8771dea97  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2017-12_W1.csv  6d19bed447f0880121580f9bd663e4a3138d1fa94c0a528d92cdecf54f7d61ca  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2017-12_M5.csv  a5353a6534861529e9de0c8a3cc9466ec6982b17003a4327df67318d82ae23d3  rows=6792  pass=True
- data/processed/xauusd_timeframes/ASK_2017-12_M15.csv  0f6bfa42a733e00654664380dad58c62b55f81e139458a37bf301a4670fc13dc  rows=2264  pass=True
- data/processed/xauusd_timeframes/ASK_2017-12_H1.csv  e859a1bbecbe83918d5137bba742296da44cf3111b9db8ddc678170d07649a79  rows=566  pass=True
- data/processed/xauusd_timeframes/ASK_2017-12_H4.csv  0cfaee3a7e47f833c46868675d1b17acb3ff7f9e7632379db369cf3ff388b546  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2017-12_D1.csv  960d7942ba3711e4e01b2a95b7d2fd35db15145bdba5522d998ad5c5f20ca99f  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2017-12_W1.csv  09b9ef91916a6416eace3fd0004bbc9b787527b2bb3e1060518db1769ee4744a  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-01_M5.csv  48441ba85ed2715ca817257487054d7dfa5889d253fd9e3f868a31abafc86cad  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2018-01_M15.csv  aa850386e999257dcee8a67810c6e1a0297cc307e05001cea9cfdab25a0c9a37  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2018-01_H1.csv  4ba93dfebcfb3418bfa3ed42f2a9abca731f4f97a918ebc1a34bac02d7e32bb5  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2018-01_H4.csv  b490e51967d040628686837b8c339120e6635575bd17e1bf321f8a51279a7808  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2018-01_D1.csv  bd682e913e0b0afef8682d034f4b750c81f2dcffc72d9078b2520186af8d714b  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2018-01_W1.csv  41d1b8634ecbc0641fbcdd72b8feb8529120d09f4a265d088dcb6ccb11f96a63  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-01_M5.csv  2fbc04c708cc0a71d91c05b01bf73a25888c270fa714208176818da4f61250ec  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2018-01_M15.csv  a4468e38e28ff7fc8121c7dd277dcf25ed1a71191311fd1bee2d6cd5e5e36fcd  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2018-01_H1.csv  e823803cb1199d98054bb6311c78835542127d894a790a461399d58d6dd90d40  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2018-01_H4.csv  060e8605b0e22809b6668ecb7a2ddce2b892ba89c2d0da9304588be9a5aa63c2  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2018-01_D1.csv  3e1bf737cef301bd8955a54cd3ce83ccac07e6baf711f38be83f9cef2dc0f178  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2018-01_W1.csv  5f777cbf9b057aa63f048abbd37d51a32a96d26e5f722dcd9bc84ead6ceead6b  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-02_M5.csv  7d175f9b3343979b19b2353e1512c6bbadc0d261dc93deb2dc69c22403222d9f  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2018-02_M15.csv  cad3be6237fd4d3b4291dbc0883e2a2524ad1c016ed127d4b8ca5d01527d9720  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2018-02_H1.csv  c7afb24b8b14db6b498a962fb02d2de5c1d22fc7cf4e14820209809a87e51839  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2018-02_H4.csv  258796b20ead12bf276107b71df26eb42d8a402a4c5468bd0f96846ffa5fb4f8  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2018-02_D1.csv  3170a73be1416dae91daf2c94a26232debf622f7f94c7ccdb7e471f036079ae4  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2018-02_W1.csv  1953658325e02d187ed165da5a42bd28e4f54aba520e442a70255e5ff061df20  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-02_M5.csv  233f4bf80e4f12b5dfeac6ae8179ceb758853adcd8357bf6bfe9e40bfcb7f8bc  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2018-02_M15.csv  a2b08b8933d667ef169fb9fe22dd9de212a09e3aa1a4255d4a00c7ee2df2b9ff  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2018-02_H1.csv  50871384e27d7c48747a1b9db67c00708ec4b4247d1cee48e683156f048f9721  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2018-02_H4.csv  396ac88100162d79d07e8cc8ca9086650de16b185ae9aaadd27a434e6f403dbc  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2018-02_D1.csv  0f19b4057042cec686c440657ddafc6906b8d95da10c894ee4dbbf094c59b05e  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2018-02_W1.csv  6513dd728417e1cd9800b1bda3fc8d442c55118baa755e51e0eb63e16be4bd73  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-03_M5.csv  607617f9ad3a38c85570c4a090fb23f1340255cb08c331a1239a9dedbc45c4c7  rows=7044  pass=True
- data/processed/xauusd_timeframes/BID_2018-03_M15.csv  d45aebbb56dfcfab0e8971bf04589c4a70b8e87a5746154285c12821197a969d  rows=2348  pass=True
- data/processed/xauusd_timeframes/BID_2018-03_H1.csv  b0e69098595f5b748f691c65dab0c230abb5571a28fbd5fafbbad064c708e2c3  rows=587  pass=True
- data/processed/xauusd_timeframes/BID_2018-03_H4.csv  250e4a09c682d03c0555c068dad072e8e8d2aeabfc7f90f7866b8beec6243d0d  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2018-03_D1.csv  328b4a212dab5b4bfdc383031031682ae5a011b3fe1ed36257395d287e534cc6  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2018-03_W1.csv  3c86f67969371ebed997af2f52bdd0ef99d4eb507dbe691fdb4c4d052f2b0a33  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-03_M5.csv  14d901659f08f98c8e6fbc3e4f721f0b9c90f4c60df686042fedce14bae52708  rows=7044  pass=True
- data/processed/xauusd_timeframes/ASK_2018-03_M15.csv  c6df0936ed1891b40f9bf5a138c54ae8a5dd8fd8f3126e9662094a60ce14423f  rows=2348  pass=True
- data/processed/xauusd_timeframes/ASK_2018-03_H1.csv  d24e66b3a2c333a9ff68eeca17d2abe0b7b0e8038883139dab8451d01ee97b34  rows=587  pass=True
- data/processed/xauusd_timeframes/ASK_2018-03_H4.csv  4b00fa1b5e724443b1d87ecf99f07bdb87214a6e8a6c233dbe9c67fcfb61c733  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2018-03_D1.csv  18392f6203f288bfc62e23883ded0d25b4543b4a20990be2afba370f5535de31  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2018-03_W1.csv  0a4b3add62deeb97d35ce6ae879190d9a6b830020e9282d252c734f36c9db76c  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-04_M5.csv  5963adb3361650d9ea3f932378163321347d9a61c2984f4911ba0cee638d047c  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2018-04_M15.csv  f6181ea24923a3cdac718e7144cf04fb7694e3dd136fad0a8c768ec8f996c7b1  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2018-04_H1.csv  c2d5479fb8a01ef7f9110ac72d42d2550efc066cc003b4ce0658d28ea9f456d3  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2018-04_H4.csv  1ead4eb5880a1ea011b3acac3a9e528091ce87c5769f89c16ca6f12f3df5eced  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2018-04_D1.csv  37e62f1f082a9f6ec320d5f8eac826d1f77b9bf142389eea839c020882e7c055  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2018-04_W1.csv  d0baf667610bc078961f83f9e5cc2fb6b3787582ce00329d98f6a45f0c2408ca  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2018-04_M5.csv  33b85ba4c4d10fcb54840fce3c0ded92733e166635a9e88dff9f2b20437bdbc8  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2018-04_M15.csv  38284a2c946ae6d8573e2b3107a93aa139f7d05bb49e7fee132d3f1cea1779c6  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2018-04_H1.csv  570f184b091ded8cec40263cd001f63ad528c5e5ce1f91eda2d0ebdca72dcb60  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2018-04_H4.csv  37cd6d77b915584a45b0d29f5af85dc86215741bd08c343b8e5a20fe7f907432  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2018-04_D1.csv  8568839bea1f329c7b2269fe772ca162f3c7219839a0dd05c7d47905b6e30af3  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2018-04_W1.csv  ab751804cfe32875f301c16a0b15d0756c44da24d6643c8ccb4a6a53cc964f3d  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2018-05_M5.csv  5312f0be53e6dda1abf2f4a2e340601f5d860bf846de643303aa10f8d0c95ad3  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2018-05_M15.csv  45df75023bd83a8779333f8028192618a55ee4ba05acea6eacc2db9ea9a8365c  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2018-05_H1.csv  fa9ef578d780d5e056b3919e51805ff5670c0c7c00141379af625d62a0cce9f6  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2018-05_H4.csv  62b885e417712ef1e435d7516cf9caf11a025d0f49045696ad09e99fcc77a4f0  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2018-05_D1.csv  fbd6dc8db035790e1956934eb48df28f782a193391ba49da7e81b2c583cb2f70  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2018-05_W1.csv  46e1a85ecef5daa401e5da414135515630a4c9f66fa5dd4f421f635887cfb614  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-05_M5.csv  069b2f927770d372a7ee9bf83a23b825dd3efa1b0137eed2cba36ef4051ae5ce  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2018-05_M15.csv  6ec869253903681c2bbb43f4a017ee2b4b07e0999088851a8573449ac544434c  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2018-05_H1.csv  3c992b00fcc55277c8c067f8ac31555b80a3c54cdc8de7f4532418466af7ec01  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2018-05_H4.csv  71fb4b7890054a494f4bb51fe0ae06b907d1b64a84d08fb6f09fa4d37c35759f  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2018-05_D1.csv  fef4d5a407770dda93df0788f571c10ce612d7e13a77a29dd5d328b7347ca7fa  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2018-05_W1.csv  93403b041ea732ebf5f0f8d30f7a05459ea5d81ae5156946e017290363ab7a73  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-06_M5.csv  c47ad3317da9be8059b9869363f1be3f41b69a5a2e1f09cba4814dcb568ad4ad  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2018-06_M15.csv  eb12e5059245cf35249a2923590a04f811cd255db71c7409d297aebeb6b34fde  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2018-06_H1.csv  5ffcb433a5d5b9f9e61a7f0ffa301cc2c7a26b3f0b9483677daf82ceb9690858  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2018-06_H4.csv  687246b9e013f7839589a83b770a146fb31e152696f9872f7ff3d26e3a7cbbf6  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2018-06_D1.csv  edad61b31b907059865f7bea2400e7a4cffc3ea104a331d0ed5d68ea9752c217  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2018-06_W1.csv  c0f1c41cc228b9babe1b07c20af9f830b494308f07dcee4571cb2ff92b9d4391  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-06_M5.csv  7805bab431ae718543f5725a892af777bfb8e997af8fe19f792b142c7f7a00de  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2018-06_M15.csv  0157b474843398eae0dd769b4bdfc3a859e0acd8814227e4f835beba9363f2dc  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2018-06_H1.csv  6320a09c0ea2343befc913d3a991c7b05c853912e13777af16944ffee06a845e  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2018-06_H4.csv  be4c7d5e41c66ce72c88c8e3e918cde0ab44a79fed6fadc6e8388201c256b8dd  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2018-06_D1.csv  624eea93ed6b8329c8f79fcae3b00ba8ffe7e7f8b077c48cbb3995d0f5c14b5f  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2018-06_W1.csv  c69e9c6531e9e4a6e66e38a294b05ed1310e26c22725bc3ae3db87aad9303144  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-07_M5.csv  546ea2b7ac7c68976512ced615a38256c14164dfbce53ffb0dd13f40dbd9403c  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2018-07_M15.csv  d206fa5708224afbd61643b3c0e755a0b129f3da151f23af3c09b05eff10ca45  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2018-07_H1.csv  15305f79c30faf3bf16fec098b0a3b88fc9e44ed97f385dce2beca4e4b475819  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2018-07_H4.csv  efd1cc56c0278405766866dc298d64147104d651b4e3ffea7a496f2c99b7b277  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2018-07_D1.csv  ab352bbb6ded0d575a9f66751d2ec2bb17c7fa634d463f2f06c1ce3e47be49e6  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2018-07_W1.csv  cbab0814c720c029ff2e3147484c294d3db38c1c8fb905bc750d4fa105d3a6cd  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2018-07_M5.csv  c1ad1e1e1ec3e3a0ad022fdf492e66c58e15600f9e0f318fbbf9169b274baa16  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2018-07_M15.csv  5a9af776742f8fe520804aec6564d443c9bfa1a3739f9c1de0a2972ed44cfba3  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2018-07_H1.csv  9f9664585656ae985e8c97eda86c3d64f03a828af3d35bd59887ab47fc52a371  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2018-07_H4.csv  ff36ac249d2b3665f8169337f93201b67e01a435a9c8860f1f3d0a5744dd3f50  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2018-07_D1.csv  db704b36a72525179bddd48e5fc4fb09f547c31b595832207545afd2a09a83a7  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2018-07_W1.csv  be2ae7a686a1e8d549cb30f203055ab0fc93b38285d1ad8f8d34ba66c302d5c9  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2018-08_M5.csv  90d2f726f19982c77b2f00aa4258780bb0737b7c84077bd94db0118c0a587164  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2018-08_M15.csv  8186e97424bf951c3096199b1c26d45320a6c9260c58b3b56af398ca7a3f0ec8  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2018-08_H1.csv  478817812d8244c45b9287a3ad2219563152e7e935a07d75d8a750143b409731  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2018-08_H4.csv  821f2db9917177acf009f50cda4620ca2a529ad94007b0de0a34d22d3751cebe  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2018-08_D1.csv  1a267a76b2291773af1ed1d79543b47101794d50729acf8bcef849addeb82744  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2018-08_W1.csv  4f33351933bc69fb1b041d5810fa4d265f8bf6722896ca64c4d6f931042b71d2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-08_M5.csv  90a97ffc29b8b7ab78c83f326a92cae27ef9450b5d07240da92b905d5ed3214a  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2018-08_M15.csv  79c5aa35a401f13f4e6dfed4fca9083b73ef81998aac0ad32864c73034882d93  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2018-08_H1.csv  681d81fc7a9821ff6b1d637471b12905c176e8187b42b73b80b556147e903596  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2018-08_H4.csv  1335cdf7de0cd0960558a1519e78871ecfe9831eacbb7338f851225e6794821d  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2018-08_D1.csv  576cd73b5083188fc89d4dd3f48b2af4f61d8d7b0655a16a7ce280d1d7b89cc7  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2018-08_W1.csv  b02cefb9a9ff7fd9b1011f09733b7cd56b2f6c68e2ce893aaf5f06e3c23af70e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-09_M5.csv  461aad9452109b7228792f74e796f701338c7fafd600079306962d937ee1eb96  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2018-09_M15.csv  7b22258a904a409480000f8ec6e34055c75093be877bf35c9011ca2b119777fc  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2018-09_H1.csv  dbd636bacc95d907d668211964e968c0547501cc686e73fcfb37a46f556f394d  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2018-09_H4.csv  b5ff234f29da3671ccb43a0de2cd9882d75ac9f9286f53d07695c7e1c5f246f7  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2018-09_D1.csv  8292de84c8f1b8caa9ff974381129d1e35689f311c433e182de55f8778ca416f  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2018-09_W1.csv  da329055792221d01c56c4c11833e7f89b5a2cd31d01de2ae1d66aec4eef3cd7  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-09_M5.csv  9bd743a2bddbfe28df82bc1b150a3b4ac85a9571f1f0ff2a10aefc3bf3fb5c04  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2018-09_M15.csv  0fa35ea9bd413d23674cbd2c35bf5ed92518594fe3e29c75cfb2632780864e08  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2018-09_H1.csv  a419d3e998a092e30e1ef23710c9e7b39b6e5b47efef1997365c00fa4d405611  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2018-09_H4.csv  9e09e62b30c273d6ef57c80fc6528025657d91211d516186c913838f5be661ec  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2018-09_D1.csv  c05c94abb4705d41cd63c28f2cb000998b4dcacc50ec7e8c9b939bb458b3628a  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2018-09_W1.csv  71e3715c1d222c5230735a5dac16fb17e32a295b31db33e0de920e2f907aa67e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-10_M5.csv  7a30b78037d214f5ed635e120c0d3b9d370aa17f60d8c4d98a5577bde10d6587  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2018-10_M15.csv  a0a59c2a5bb5527475abc142632e6cfda2684eea0bb6ba165f1d014ef9e181f6  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2018-10_H1.csv  ae14a9d97ed73d36b5811da8b1e871563c3969541042040aa6d910872cc48a5f  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2018-10_H4.csv  3a57aec48b4bdcef359682bda0b66a49eef79d68034aa558da89dce856308c1e  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2018-10_D1.csv  2982bc8aeba4e00946441c916e0cc1242b92988055c1ca30752f3761c66a6478  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2018-10_W1.csv  3f87b594f6f7c453fb8968f55969bef05d7c60b2ad55e90ab9133212a958937c  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-10_M5.csv  a7241be2b6c679f194761e28d573d7adbfe7c202b4e2b00936540a740695ebed  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2018-10_M15.csv  9477761001ecbf340d515d06dd9e30a3840bab76246e3f8e1cca22803c8c8940  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2018-10_H1.csv  f38d4ad99bd6931705386f3690d6e1f51ae73a161a2850433eca4a8aaed79c67  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2018-10_H4.csv  908517d9c2599c1e9581fa960a9b51ce616024a2f7d6750621493049aec0b084  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2018-10_D1.csv  39796c8f0edfcb9b72aa72e66a9684f24d5dcf76df06b4f50ef2eda77a9532b6  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2018-10_W1.csv  5fea94b51fece05854b0db1a1d7b4678bc0bfba77a0e8ca9bfa9eea27d4eea1b  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-11_M5.csv  e331d6acdf1f026e0e3897e1af17c04c3a6b20bf2f24628f86086d2c4e9249fa  rows=7317  pass=True
- data/processed/xauusd_timeframes/BID_2018-11_M15.csv  560f3f350cfdee28766240cd9932ff1644f6e4ae0db5b152a20b845c4c803ea6  rows=2439  pass=True
- data/processed/xauusd_timeframes/BID_2018-11_H1.csv  46189c0950ea2fdba184163f7b59bad03b51f6d4f0e39709a4d9385d626fefba  rows=610  pass=True
- data/processed/xauusd_timeframes/BID_2018-11_H4.csv  6ba264315d5395c3d9293213d285cbc498d019d6c445b2a88acb96fa7630b285  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2018-11_D1.csv  b31189e1a9486839419a43d64ace721673dbe8f3cfd44e49cbe828518848b8fd  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2018-11_W1.csv  61a8c58b86bfc8782f2866bd749d08796d912adbab9474e9582539de2924f9a6  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2018-11_M5.csv  20dc798995af894d96664137c7e4d8b8ba6d9c860dcb147f7af097e4419278f5  rows=7317  pass=True
- data/processed/xauusd_timeframes/ASK_2018-11_M15.csv  c722a478aa849e1ffe31768594c7d672a3e51a21564881968f95e0ece54fcefd  rows=2439  pass=True
- data/processed/xauusd_timeframes/ASK_2018-11_H1.csv  a35255d37b3e98b154bb52ba75b39b9f59d5d0de41242218c833c9abf546a8a6  rows=610  pass=True
- data/processed/xauusd_timeframes/ASK_2018-11_H4.csv  600487802b2dc95b4c50b1dc13a8901bbe1fc7ac15fd546e8c07537dde8b9aa4  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2018-11_D1.csv  4315f37b04aac4f6043f86f666c8f6904874e3cdd31d5750495978d09939f2f2  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2018-11_W1.csv  e0428347bddcd2e6c28f55b235f41ea29c658e2638174065df06724412957277  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2018-12_M5.csv  66ccba8cbf57344b1aac66097726aa2e8f26e024af9edda967ca1b5a00db134c  rows=7305  pass=True
- data/processed/xauusd_timeframes/BID_2018-12_M15.csv  91bd36b25acbfc3969bc07a496f9f8bc9345505aafdecf9c29896bb4f675962f  rows=2435  pass=True
- data/processed/xauusd_timeframes/BID_2018-12_H1.csv  1b0159a0d26e25f16941562f97a9c39ad94e65bafbbaed3486287831ab1b1257  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2018-12_H4.csv  1c17b3e65bbe6bb8d892df6d2db3dd07244141f6a8024f1c27ab16be45091e7e  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2018-12_D1.csv  a46de3afbb350f92471ff1c291747c5f6d03599b3c7e492c3297073dff6834e9  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2018-12_W1.csv  4ed8458770e6aa5bf66ac1768aea06353dd08347995752d1ced60b2667d440d3  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2018-12_M5.csv  8ebb3542df1d5a76db2adca911d983c621d660a0fc31405a478565e5439fa185  rows=7305  pass=True
- data/processed/xauusd_timeframes/ASK_2018-12_M15.csv  5d16a08f72dc508364e0a2af02b0bca4f3c37c22ad4b9bb243394a9f39f8d782  rows=2435  pass=True
- data/processed/xauusd_timeframes/ASK_2018-12_H1.csv  44b5503f1fad7098a38bd317faca8de72d5a49f56fdb970810c751cb95a76d3e  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2018-12_H4.csv  da356394239c2b119442aa9a62ceb64c56d0ae461a2d4edcc119ef9524741617  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2018-12_D1.csv  177dafbd93b2fc9d110754014cd9ddb6acdaaedee4fbd104230cbba46ac93bc1  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2018-12_W1.csv  f84cf93c30e28b0e57277e817beab7f14d724a0e15fbb2e6571602fe805fdc46  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2019-01_M5.csv  48cddaa860795febcc6c4eafd0199bb25a019962933c4ab1d4583d6d3b6cfa3a  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2019-01_M15.csv  9327ed79bed01a7178e489f0f5602b84592f18d382eb8c310a95c161ff122c35  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2019-01_H1.csv  7e5e79849adabf8985ea2a64d5ce30566358710b8d3dbac8a768695749a843ee  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2019-01_H4.csv  a1c0c1352054b3423ab5f7afe8858e477e8cc3c43e74bb5a656a92264cafb599  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2019-01_D1.csv  b44916839fadec743527e8e4747c78f7e071574765969ab5108f92dabd94d3d3  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2019-01_W1.csv  38c4211838b64fbe010e28f8425235b1b77517a91d473af7ada7228e17069bc8  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-01_M5.csv  f0922e7625b80472472027f27af18cbfca4d74d67001a02a2c52f09ab1f2168a  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2019-01_M15.csv  55be97674a5a201743ebbc38789c3ed3c948ef7e995ed7863c121e53acc78fc6  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2019-01_H1.csv  722ccc5097229575dd293a4f08d69c7a093339d8e524d1a6ef7af903dd4da09a  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2019-01_H4.csv  2631cda5418c7b210c208a5e12af8c6c98577af15ed2acf2382fe566b4c2f93e  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2019-01_D1.csv  623d36c9f8828421c04d2daab6bc5f028472ebb2e2511f5801dc3f8c949b2cae  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2019-01_W1.csv  2a0f92ec60043906038c76f35300659b73ca5d2a129b500693d9caf21420e0a7  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-02_M5.csv  997ddd35920a7624519cbe228135ed1c8517c57d1739570f7d022b734f1e3f8f  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2019-02_M15.csv  727848a9e2ff92e9058b7ea4f7701e009999aa1a43d1c7da061692673d83e224  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2019-02_H1.csv  e02701497d6182e9ed46e764266b24c16ddf394cb52014f4398011767f9f0aa0  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2019-02_H4.csv  1fd72df53a5ff9e656aff9207d994384e617dec01c5e6f72d73d4fa22ed92e08  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2019-02_D1.csv  5c4e3a275fe0d00b893e35e266e174d941fe9eb6f18f4f9f067360fb72ab51a7  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2019-02_W1.csv  d16ebf856225823bc2d52cb820a300ff7767aa1ad1abf41e0bd72ef34c8d2eb6  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-02_M5.csv  ab8ff4960a66009f0bb18efa86fadfa73f0e8d8e41479a1af36131aa043a7b87  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2019-02_M15.csv  d16701ff8593726db33170b9bd6b987260d366027f4996b31f2b32d9acdffc18  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2019-02_H1.csv  f83358ba49addb3f260cddc2cbb18415541a5207c670725bb08f68598a7a733a  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2019-02_H4.csv  9514c063383ae995954462bcc282f830986b22823ded40d4bc415796054c7fe6  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2019-02_D1.csv  ace9c89f64dd7d691c75241a3fbcb603ba2ebd91770e83f0afe31ce9169fccf4  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2019-02_W1.csv  3bf5810149916d6d984107368b54216756d4aedc86d9ef26af033ab657d70c1a  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-03_M5.csv  f44045f8e6b35fce753cc9c7aa18c1a6dbe87a0d5ff2ef6dffbba1d9a9959780  rows=7320  pass=True
- data/processed/xauusd_timeframes/BID_2019-03_M15.csv  a672c01bc96bce032715529514dae76c7a4a15ef1135a5724d33840f3bee5172  rows=2440  pass=True
- data/processed/xauusd_timeframes/BID_2019-03_H1.csv  fc93900cc001a94f81dee3295051a77f8cbf1e514c1c947407878306f69fbde8  rows=610  pass=True
- data/processed/xauusd_timeframes/BID_2019-03_H4.csv  9e8f59cba0106be5f5be92d7498f03cdcbdd15dd2ecb3c071bfb816960485e28  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2019-03_D1.csv  6c9113b12832095fe60af0bdc4d32263a166c8af5be63e308d74bcf86beb5b05  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2019-03_W1.csv  65ef7651bf2e7ebe24433acc9ad5a4913d9eec785afd11100e7a8eca5037b52d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-03_M5.csv  a24cbc4fb40a1cdc01608d51dce89de8855f20c024db87556a3bb20bfbe7e4fc  rows=7320  pass=True
- data/processed/xauusd_timeframes/ASK_2019-03_M15.csv  96c71e9ae6de5a00058546928361a949d7a906c718b182334a547ca65ececb38  rows=2440  pass=True
- data/processed/xauusd_timeframes/ASK_2019-03_H1.csv  401025f5fb19aae3706980866d0ba69aeef687dd09a257822d7016068cff7410  rows=610  pass=True
- data/processed/xauusd_timeframes/ASK_2019-03_H4.csv  c0d935ecb3ae5cc0485f28976ee00dbcd36b3ab3ed49f85f9efe084e2a05d052  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2019-03_D1.csv  efd278f2544bbd8eb087ff84645d6a74793fd097e8e571a2a3c921d0af8407c0  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2019-03_W1.csv  7c24caada31687f3f98240131028e04b9066dc100d7b2737fb84cae33f4f5b59  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-04_M5.csv  066526942e5d565fef545abb8add0ad043aeaa3551a442040dc1bc81bbf92eb5  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2019-04_M15.csv  3467d5616f95320a7772ab0dc17524e90913f8e9b16a8e3f28dddf234222d401  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2019-04_H1.csv  36645e7ef33251e2b06a884fbc4a1582d346f26bc478698f2ce74807ca245ed8  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2019-04_H4.csv  1b1d52ddb0943ad8c83b0b7d3f9de3bb85590df989fe88671cf4e12647cc6af2  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2019-04_D1.csv  36d05bb4fb1fed0f1f705a04a5a023f9bb055574e78a24976c363075bd52eed4  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2019-04_W1.csv  0a7aee6df68d5aac2c9d7dc7dcee4b5a7b9fefbe32c68357d75646029c28cdc0  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-04_M5.csv  cc818bd09180dc2c30c815a784cd4e65b6351322dbb98588d2e53e46a175889c  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2019-04_M15.csv  62464d15bd0e57a34b8143422922abdde042ed7152b0b9611df12b3a02a4af9d  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2019-04_H1.csv  bdcc4741750be10e0a0ebaddb10277a501286b01a9e0da6ed8348c341a41b963  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2019-04_H4.csv  3368fbda6404d99b61e4f7fe43fe0df53add2494004c4ad30285a6c4260ec505  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2019-04_D1.csv  a871214ed1037a69f11186d9b5086074ecde875c64a1530e1a2e133cfbb55fbb  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2019-04_W1.csv  9511e5a1799968c2751302f6b93823099d372b305bf5dedf622c19e0bf17efcb  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-05_M5.csv  3f11b2e47f41ef848f5eb0ddea94e2e9002ee49511f6d8f869d4829423c0309c  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2019-05_M15.csv  535653bdfa47e38b146f0abb8075bcb799f5c3baa2723fc02a45f07b22c67d22  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2019-05_H1.csv  4c3b9568f84643fab5d542efca9be4f349f3494592b8ab6de7ebd12d96ae940b  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2019-05_H4.csv  bb74e8030b05b4ed94ca02f1f53b13f3781b040ff579cc92c27e3eb8f077f6f0  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2019-05_D1.csv  ca22fd05a9c48220714e9097686b7367c48a2617fdd5a9b8bcde4ddfbad48a4f  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2019-05_W1.csv  99a04384f2dbd7725a03aefed35930adf146badd62c9339f83abcbf275566ca7  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-05_M5.csv  303e16b0da92e00ae5402fd616e1a9ea3b41288ee01dbbbc21d4938f312f892c  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2019-05_M15.csv  12a8194a6ad32623cd835f24b7a0aff5146efb7e782da9f21a368c9ab45d4373  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2019-05_H1.csv  f2191a2b745c5822b889b747871be7db3b2fa98e557898fd0861007abce2bbaa  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2019-05_H4.csv  189d3603c7b5c54c61d27f56c8e354ad299937576fc0733480df8412efbfdc50  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2019-05_D1.csv  d65d08cefe13938d77a7b5e51be50f7b0a22738b71ed4c2ea42ff32b9e405a6b  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2019-05_W1.csv  f00691bc143ee749b45b7b9ed81de61966e9382ff7d52d435ba24b45f765d235  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-06_M5.csv  d701c2b067ec05fa9754928f291062d454abea25ae1da181959f936dc64cfc02  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2019-06_M15.csv  afaad011c4bbc16478070a5ad46a78a171dd27ca07694a9c6830c1d29d5661da  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2019-06_H1.csv  8ba28086c44b1c32bc421dc61d506342fdfe7ce0db6894b6dbda4d38ad76b242  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2019-06_H4.csv  5b265cce7a2e1331e2676e5e7f45c46cbe44c812f437234bb2d30632ae1b9b49  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2019-06_D1.csv  ec2d41651e5dbff85052a7d556424efc23b03575a1a4ac7a63163fda7c52ea92  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2019-06_W1.csv  602fb1b6b97be9997961f2f8e63e54a282ea1040fc78d8a06581ed5c9c6846f4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-06_M5.csv  97d9355ad2ac00012578fcc092e82be8778de3210de7d866f1c505fe247a723f  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2019-06_M15.csv  96774bd6bab9aadf26443b761498e6621adb64305cbab0823ff8b589e3c8a3cc  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2019-06_H1.csv  495193fc9d5cd601c1a9cf93752b1a701e8de1129d93778b335e04e77e3f1134  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2019-06_H4.csv  056b905dbbd4e05c439aacc5afef06fceec56c3cecb85efdbd1efed0056a1f0a  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2019-06_D1.csv  c16b0d1392c64934735aaf894f0cba49e160511d559a492da889855f1862da73  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2019-06_W1.csv  58f1b6b924cc929b2a8cf89a68acb4bcb304649d43e33adcbbd3ec1c4da287a8  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-07_M5.csv  043be87fca3e52e59a2a6b5a7c8d3b76408066cd219c2f4b354f994df2e48e8e  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2019-07_M15.csv  10b888958c9194d38d29c5bebf007a84ca0e0f9d64c280ec26fbb9eee0115044  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2019-07_H1.csv  faffc1bfea0268baad1bdc01947f0ae5915ce17ad7a35441da56c929ec6e9cbd  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2019-07_H4.csv  1f30f8088d7d49499c04ba56e493dcb5eb89b6bd2a6a0a9bf3334cfe8c0aec98  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2019-07_D1.csv  b99f10887b320c5f29448f6dd93e65b6a7200b5af4042de3c502487c2d0e2129  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2019-07_W1.csv  ef14f88b358dfebfc384a9cb70db4d524b3e2dfc3e8f9991242ae1019287d97b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-07_M5.csv  cd606abf2ab2dfea554976f068c589f0bb8b3bba048a192f90d7014769573151  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2019-07_M15.csv  a038b3c28a8916da05471ba2efd12f51b62ddb7559c08a83412ab93fe7fa5489  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2019-07_H1.csv  da708910d6aa5569aee025c76512d141d967c1a862d00a37cd2e45e88ffcd4fd  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2019-07_H4.csv  69566a14691b2618e3b0cbe71823b7a248e20b4742bd46c74a3ec9395e975834  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2019-07_D1.csv  f1a94a3ff09f81d2b5d4d2b1876ca669bc4233a55821ce1205eb5cde92e5c55a  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2019-07_W1.csv  97efdc2bbef35c7d815c712a8216355b9f95ff39bb2142760880e7e3f70346eb  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-08_M5.csv  e23eea75da6e97eb6bdf32f4db1d9fea5b7b8c3e36840466ff6db22da1fd9375  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2019-08_M15.csv  7ba3191dee3231eab852ba138a0751032c17530ba7119bcf146a207ddeba0026  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2019-08_H1.csv  f790ed3f6a484fb464bf948575c77c5db559b05b057ba5d2b2827746916587f5  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2019-08_H4.csv  c1ab4c0a3aae1cd7cbce4f24c0d028ca07f31e074dfa36816578e68cff70a7b2  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2019-08_D1.csv  03b29bde235066cd7cffd6659b5bc226f7cb54109dbeac1bea2517bfa3366799  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2019-08_W1.csv  3582afbd7f9fa348873f7c3cfd9887db8bb24b40450d27f8e4bf6930ef2866b7  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-08_M5.csv  07079945ea674a5eb49e5a8da9f615a232bd6328953d70d480f20b546be76e05  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2019-08_M15.csv  53bd014e77cb8413cb2b5f8d2f9cf47bcc663c05e0d55c1cf9f1c8b2b2db1ba1  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2019-08_H1.csv  3e578c0e305d4088fe38770e7d6c00a3f4818d7c472e872691117955d7c6867c  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2019-08_H4.csv  aa6a68aea33eaa84a9edcadb3d0a5a9ef495301ea9e6c9659ad7b20607e3a0a7  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2019-08_D1.csv  69fe67cf8091d64d411b671fd58687e5f082537671e85f02473dd7133e7fde16  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2019-08_W1.csv  5b5b44e4badbfaf285fd94628139fcbf6cc0a0d479b09683090b4d0ce2d8cd76  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-09_M5.csv  f28e607b01f303f22d9ead71cbc5f5c867a1bd24383bc3e8a28de7971816f019  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2019-09_M15.csv  be8001a2bb029385a3c60f316d3dd18a361c903c94b3985da26be9fd69488804  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2019-09_H1.csv  278fc0cb45823f1f6b164f8d97a8db05fa6f87f400ab27938065ebc9983d0a8d  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2019-09_H4.csv  f9a920ad7cb9b0568473ef17d8903657152b7da30df5aeb14dcfb64624cc0e84  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2019-09_D1.csv  bfe8df547fdcb023c53aef7cdebe0c232d9a6d7fc932b35ff96079424601c5e4  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2019-09_W1.csv  0ac2f1ffd552cc4e03c22adb21483a57e8bf930838b277989dab913e83dd6f61  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2019-09_M5.csv  e7f8f3035ed70811d9ff7af2ebd33d328247428afa0e43733bd9cf8b009e8d01  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2019-09_M15.csv  3d5100c2380209adb229cd6b5cc303bf5ef777a066e1b8450ce5f4367cd3d3d3  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2019-09_H1.csv  e35b5f8f912ccbca23dde18e6c35b453685c2d6476e20f1ed7cb057e1949ec10  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2019-09_H4.csv  de7554ed7e16adf84e0203a6d656944ae7471be41fea46e993ac2eefbc089f70  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2019-09_D1.csv  032717a08536fb1123a2355ab11595439c1b2ec86a8f9ce872c386ad3add6b1a  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2019-09_W1.csv  8912392881d6055d1613831ce9629b8803059746c6ce3e4a0e3952f444454c83  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2019-10_M5.csv  8a5244f580b4b6b061059a72efcd483131109f251020716b21b85d64d4cdf3c9  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2019-10_M15.csv  75fad1400e921d795e75503418c193606d7a6e873b5e2a26e82e835fc79ffc20  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2019-10_H1.csv  0666cb4f8f9290dc7a5ff8a209c40d586e897024b97a7d51ee59da12e2d3f931  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2019-10_H4.csv  bb127f76c9e2f4ffff5a83d737118b8d485655eead1e5db2c9ed9ff743bcd75e  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2019-10_D1.csv  5d41993cee63784c859e2f59a0a477a1d4f98a09dd2e3052af3e4a92081d21ff  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2019-10_W1.csv  cc1c5cf53ed55fb8f9fcbe1c07a64c248722a8ebb66e0ed9692a991a886dfad5  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-10_M5.csv  0f0f5ec28dcbf35486b1ffd6054c01efb8ef05968bfa3958edfb38b604c76a6f  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2019-10_M15.csv  7de092e06b143c96d76877a154de2da9c9ab695a6e8659e10b7945c9c554e599  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2019-10_H1.csv  b6f90bd7c9209b1d945e1064c13703a8e2f8e05918c83a652a89ebdc61605cd4  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2019-10_H4.csv  c08a12cee4cb01f4b74e97e4b4f4778e95d07157b1b7884ee466e3f880f57bc8  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2019-10_D1.csv  1537fe3037193f405b40dba2965730b713b06997ae0ad89ae2055a5220c9fcb7  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2019-10_W1.csv  7e918f838eccff70b1b495ade71916abc859ed7d6ade846ff8a377e9cd100c73  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-11_M5.csv  b1c65b52fdaf3c0d8778f6cee5d3f602559ed9bafcedcbc4991119f1fd8f5639  rows=7034  pass=True
- data/processed/xauusd_timeframes/BID_2019-11_M15.csv  e0a825262cf591b5773fb280b91f88e9afffe33f9cfedf7e669d819bfb175598  rows=2345  pass=True
- data/processed/xauusd_timeframes/BID_2019-11_H1.csv  e3dba5053737722f582e599f51863f730891a4c1886838c03104476eaeb591bf  rows=587  pass=True
- data/processed/xauusd_timeframes/BID_2019-11_H4.csv  d3a255a482665b17f015f0fcf7a3fdb010dd409e9bb8689c4eb7425568976e4b  rows=149  pass=True
- data/processed/xauusd_timeframes/BID_2019-11_D1.csv  0c06ae0326fe51fce5821c8ca56fa5bbd739cd03309743268a1dabe16b97f260  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2019-11_W1.csv  db0fa57e1a65b6ae38fef5b6c1abc2c2f2a826c965cdc474f52d75057386d6a4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2019-11_M5.csv  f554c507e16830609c4738347df9c5c5620be1fd3d78ea56e8967ae4d5a4f23f  rows=7034  pass=True
- data/processed/xauusd_timeframes/ASK_2019-11_M15.csv  f531ec683f9b44045bef3f2b9362dd908b2b99a5f925530183a0afdb19083d77  rows=2345  pass=True
- data/processed/xauusd_timeframes/ASK_2019-11_H1.csv  39141e8a89d9e4721b3cc4d22b9fa97cade8b3e28da1f15ac856ebe88fedbf8d  rows=587  pass=True
- data/processed/xauusd_timeframes/ASK_2019-11_H4.csv  042ea5bc7c9c0fd75f76a5e831caa2e968f3d8fbe93334a8fc3371aa36dfa27b  rows=149  pass=True
- data/processed/xauusd_timeframes/ASK_2019-11_D1.csv  21e03c1f14a4dc2c60aee5691fe7f31b4a2e5ea5d837a8eef0097f813f04dbe2  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2019-11_W1.csv  527d2b9c1e7f0e805d64924864eb9b672d5dfae786d8f4c8ecfe37230a85ade6  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2019-12_M5.csv  eab50f7d2493e647e9c5ee136a878ecbfa69cb6ec5d9e901f574d7aea567d30c  rows=7593  pass=True
- data/processed/xauusd_timeframes/BID_2019-12_M15.csv  39a3d3fbb86cab34b93a3a6a0892b373112aa868a9cce87abd731543bf3332c7  rows=2531  pass=True
- data/processed/xauusd_timeframes/BID_2019-12_H1.csv  2e936ddc4e927fd41c50b98f54b8b698e2369cdde876263e4d8d2ee1863305a8  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2019-12_H4.csv  802f14840031458f2b254403d79cb56adf763234f28757b5496456226b3c3271  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2019-12_D1.csv  14e26d3941fe32287611134a126125934541e3521f3aba5e6daac2e4664cc0bb  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2019-12_W1.csv  28ebe90a4ac09eacb31305b2e03157d980ae8a081d516071216611fa759bfd71  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2019-12_M5.csv  6a80f24e417ff0ac0c302d57a945e73672bbc7c3525bf8f68ca37effa2e71f1c  rows=7593  pass=True
- data/processed/xauusd_timeframes/ASK_2019-12_M15.csv  23d913ef6a09c106ae3e372a8b5444e0d0c0693771761b1040625875e1abf005  rows=2531  pass=True
- data/processed/xauusd_timeframes/ASK_2019-12_H1.csv  29faca1d6a195ca6ef72c9d6b0835faf78519416acf376106463558e1dd36a04  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2019-12_H4.csv  828d1b70289bf10187e5f385fd05bb5ee19bef8751ce096b959d28cdf5027200  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2019-12_D1.csv  6efa58511bb3290719f063fec5a674750d977aadce3567d9af104dd89f86cca9  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2019-12_W1.csv  18e6d938e0f41956df2225dd3795503d8276aeab949e9d498a89631b47371f1f  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2020-01_M5.csv  b8450e7f10afafa19477a74042d6ff361ea6bb37e34ebbed6ed8326b74719d9a  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2020-01_M15.csv  c1752490b65b9bad272eeec3ab1f162cb40980c1d04a38b6b573471c35c03d8f  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2020-01_H1.csv  bc3fe3479b4e55437e78344f0decaa6e4ccdf8dc09e5edbe447850e6a7a1b929  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2020-01_H4.csv  71750030099d5684e4c32c743fd371e37d47a144d31ea6bac0adad75b2392f03  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2020-01_D1.csv  ea3d2f0666bb71b36842a2979b78241a2c8895d0a0e858c93fc778ed12460fcb  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2020-01_W1.csv  5d74570eff1253fff33cc972cccf2f81c6aa1c152669075c7b9422c87a52bb9d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-01_M5.csv  956b6674fc88f73271abca5d157716d960d405d9107238293bf722d5ffe2a2ac  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2020-01_M15.csv  1af75a9cb56bafbcc34ef46eeef20cf8a33076fdf3616ce3686bfbf2ec7a6b21  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2020-01_H1.csv  4dc43b11eba0e687b7a5ec33d40b2feb90e87b4164cd370a104689613096939d  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2020-01_H4.csv  12f19a915d21f412db163312aac3a0fbbcae8bc68d8a127cb0b497f83e93b19a  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2020-01_D1.csv  73fadb890928db3ef832e2daada5560028306edcbe9c18cd9701c1e1b09fb28f  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2020-01_W1.csv  69425989e4ad07d0dd36a749ed6d251b608b0c5da7aff99fcf52eecef172ded3  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-02_M5.csv  8e88ed9a556dfe5c6fc66ad46106077b364a46c60b294c9143089e71bfcb9759  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2020-02_M15.csv  5405acae62a9edb8b5b12ba3b5ba9de0dcf63fde97c11d9a057623e91074f921  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2020-02_H1.csv  9139508287dae47463471a277982cca16702663866671706f52ba46f27ada4d1  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2020-02_H4.csv  a8b465934d57778d0314f401317e86fa92f4c21e728e37281d26ab37590c4663  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2020-02_D1.csv  978c5ee1589454626945329ae7d3b7801cc3cceb2af26a9b735ae834ef690474  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2020-02_W1.csv  4d9e07263f7afd744cc8522e458fe6b3a7b8dfd84e45af6aabbb87707dd83d32  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-02_M5.csv  bd5662c079042bc9dc546c25204817b0049f2b76907861fc831a54ab0e98569e  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2020-02_M15.csv  072c239a478871f6d7ea08cce8546f6bf1a342d03122c00640cf50520ac7ce08  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2020-02_H1.csv  01a25dc86b13316507f346e6295ecad857879d07704047ff7d6c14af9a7f17bc  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2020-02_H4.csv  9a1961692fb159c0e5e08ab1fcafd6eb86272cba775d9b3ea34efff008adce7a  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2020-02_D1.csv  cbd9a2905941a324114d280b32bb514bbd3d406f1bb938a1884313a83d5f75b4  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2020-02_W1.csv  a8e6b868f28a1c314eab5e9baa79ea12268f1393675ec98abfb5262ad21133bc  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-03_M5.csv  d4774ba2b5c2c2ea0306268865e5c71514187bdde5409f5b2bf4a7e82ec54f97  rows=7644  pass=True
- data/processed/xauusd_timeframes/BID_2020-03_M15.csv  34051532a3d264ea4489c98ca79a0dc9863807d87ac6a72606fb1a0c1a0c53d0  rows=2548  pass=True
- data/processed/xauusd_timeframes/BID_2020-03_H1.csv  5e36f443f3f98b8c97a5a1f8398054d87f4fbd6cc478f2dd8e7f3f7d0b09976f  rows=637  pass=True
- data/processed/xauusd_timeframes/BID_2020-03_H4.csv  fdd881871b3513715e097fa77bf53b22ccec16ce4fff4eaa50b6d09867f33b13  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2020-03_D1.csv  bab79fde7c24a9a2e3a6a2215cc0c77b22bb79dd2ca30a58d2de8cb94bbcd8d0  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2020-03_W1.csv  94abb59b0a3b0e02e3fe703fed6bda3fcaa4bc9ea40bff2eef85f93709c691da  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2020-03_M5.csv  fc4dc5e301faa2cf242fd24278b4c0931875b485c9b954ed5d3aab8d4d34f9a1  rows=7644  pass=True
- data/processed/xauusd_timeframes/ASK_2020-03_M15.csv  0c70e4db00f5f646f80510e98d31f61f9a68fe5b5bef38082161edb0e16e7cd0  rows=2548  pass=True
- data/processed/xauusd_timeframes/ASK_2020-03_H1.csv  94c203a8e448c05ac082eff11e4ce14103615af766ba7b60797b84268174c332  rows=637  pass=True
- data/processed/xauusd_timeframes/ASK_2020-03_H4.csv  7b9261a52c1bec61bb8095c97ac578b7b6cea6f54c3808046efb18897071ecab  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2020-03_D1.csv  96e96e43b2a312344b221a7f6c76ccc418743912dce4cae1d8036bd64ee94f4b  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2020-03_W1.csv  3b8590b96c6a3eb4f72b9d5fb17098e45344ed2763b93e28cb6301b5eac3eaf6  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2020-04_M5.csv  8196642fd05747d8b147f216a7c5ab272536b58a6515dbb8f3bf8e9a29248860  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2020-04_M15.csv  1320700ffd3fbc4d5b64ea77fd6a11cab4bebb17fdc181b4e9b66cdd26139387  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2020-04_H1.csv  51e0df0c451414ba923680d1e82a4d0e15f6d767503258619b8b9828ead28c4d  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2020-04_H4.csv  6630a588581ab631e0256ebe80e2c6f190c8e1a1171885aeeb49c42f3454e765  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2020-04_D1.csv  e3606212633d2ffb6fbe41405825d7dc623f844ea5dee0660307b617d17c12b7  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2020-04_W1.csv  ef66f4aa8af6afebf2f4fae1b4d2759c06658452deb2aa15e08315313dae14fb  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-04_M5.csv  cbfc9726dd57d8230878439e94f001d9891b417d35bcd24e92b93d09ad4b19b3  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2020-04_M15.csv  91ff2a0e279f756ed41cff62d1b9263aae11947a955c7833e591fb91daead784  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2020-04_H1.csv  ce3ce37b859adcb096cc4aa7e439ac00843133a016de170f69503c55065189c3  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2020-04_H4.csv  02f106b67e58fc78c51c7ccdd5a9ae70fc9bae37fddb066b5d70e3aa66693f54  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2020-04_D1.csv  1bbb19b3f49fab86e2bc36b47e5240f6725daf5c5ceb8156868383c7f57f42e8  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2020-04_W1.csv  307088bcf521a5dba143be548b89394860fd316e9a1fd12cca51033574235431  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-05_M5.csv  4f8e5626cb77481c18ed14e4f49e629d1d66f57d3f5379394d5463b85c7d3599  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2020-05_M15.csv  1259fa568a6e072d061108971a755a019df8806d13afca83abb0fe92dac43d51  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2020-05_H1.csv  164ba1ef61351de176effcddfeb15204ffb321a2d370734531573464cb82e557  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2020-05_H4.csv  3e50964c9c93d253d304386eb704914fdfab2a9832b747cb57b41be210e47fd8  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2020-05_D1.csv  70dd5297f5d81c09e6fbd23c593e4d739789098fa9e341ddf8d9537c9eb3fa67  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2020-05_W1.csv  3a9ef879fddb33bfd9d184c2d0f9de88cc0a2bb0c7fed4358ec6ee1de88c22ed  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-05_M5.csv  569cf131f8ab42706c0df7a09bf89fac7ff4d63057393b5deea6467afbc446c3  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2020-05_M15.csv  6ba1e219a5e9339e65870242d54d542e36b259570f80cb49d121c7868e8c43c0  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2020-05_H1.csv  752c2167b9a08f22e8be4f86e62a5c1a08f83e2918a31d57a7ce5bc58cbef2d3  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2020-05_H4.csv  ea7ff24098df93715e3c9ba3617091771bd3ae40f731ddceb476ef1e80133253  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2020-05_D1.csv  8171ded9a87cd9aae2821a3a0db01f9121871c1d471d0ae7774d0438049efdc6  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2020-05_W1.csv  5969c7c60b0307f8dfdf7be0e31e0bedef264d274d1fc3a24188b98cdd05222d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-06_M5.csv  aed732a214294e609ec500da5bf6bf1dfd80cea73e2db05fb2a5c18e90eeb8a3  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2020-06_M15.csv  6ee2ea8f2fd363d4190e81edbba79e874c2377eef9799ed1eeb841a7446c2edd  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2020-06_H1.csv  c46f478622015a0f99aa8f3202e002d949d1ab8b4f096bdfe340b1765c441d43  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2020-06_H4.csv  e88bcbebd2363cb4478b77e2a50dc85f6aa907d2ecd33e8ab987893ab0f7a30e  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2020-06_D1.csv  d612aac3add2a9bc4fe6b607f62ff4b2d80e270a967276eeea121a1de63787f1  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2020-06_W1.csv  f15636e857f9e8b1061bde89e2feebdb3ae8ece311f481bc1acf322c7cef31cc  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-06_M5.csv  6cfa60b03d2eabd5242d9fca803f016b72b33403e56173ec7ffae662c0fd5e55  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2020-06_M15.csv  ebf805d4bd713c0b3c9c77e35f9abcd1e108d589b22fa683ca8df729cb83b008  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2020-06_H1.csv  dccc99968f2328fbaba277816a9d9f22357928dabc8f040250dbc99b80cad31a  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2020-06_H4.csv  fb09acfc6753001821a5edf1d605a4dff0397b3162df436e571be274431e49cc  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2020-06_D1.csv  518ad098d693f9f0cf1f0ea837dd683f7ef57d2493757618b5373dbd1f065a09  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2020-06_W1.csv  b66c2c21c66c071d1bc41d550cdc50707ed9dec4942813271c7c19c63ae8615d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-07_M5.csv  29e19826178d28109294d738615d677e7bf07e05d81e29c44e2e74d9d4ee8c3b  rows=7548  pass=True
- data/processed/xauusd_timeframes/BID_2020-07_M15.csv  ba18a035efb48e78fcf6f241708fba036dc2607a4456728589a54e1eb3eee181  rows=2516  pass=True
- data/processed/xauusd_timeframes/BID_2020-07_H1.csv  33457cc27d365ad2e1c5a7570809cdd612a881e1c6ab6b8c3e295984fa70ce01  rows=629  pass=True
- data/processed/xauusd_timeframes/BID_2020-07_H4.csv  5f5cbd72b2bc6e0cf4984e6c794a574aecce611006226a07654cab1d08b4d5e6  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2020-07_D1.csv  157670eed7d8a6ac4f47d83cdb7f561c0bc9507901e217cd72c36ca45138d662  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2020-07_W1.csv  16068b1a07cd478c3f3132540f087b060211bdc82c4fbc86e37444686bacad8a  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-07_M5.csv  5e8f93af17c7a9cb0c7e8572581d1ec880b898c33ee184d4d25de4be9564be72  rows=7548  pass=True
- data/processed/xauusd_timeframes/ASK_2020-07_M15.csv  05f730de0ede9f5cc556569d165547e3653adcdfe2ace0b0be906cef66e03dca  rows=2516  pass=True
- data/processed/xauusd_timeframes/ASK_2020-07_H1.csv  7294d434f90d8536217cc642ad03ecf0406787fb7acbe8895c70aca4eae8b1c5  rows=629  pass=True
- data/processed/xauusd_timeframes/ASK_2020-07_H4.csv  0eb3ff2f351bb363f60ec3f7322f530cfaedf0632019dfb356d34b9749d508ad  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2020-07_D1.csv  53217c59834bc37bfa2e00a10e44ffa039d2f7792db1ef7d4a451be24f2f9529  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2020-07_W1.csv  9b17549773898b645c4a01ccc11e2353648a4b38f81c7ff962f147f634238070  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-08_M5.csv  1cf4270aad04a5088afad3bc6315a05ce1aa46744ac406bddaf48b85d8fd4ff6  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2020-08_M15.csv  0c888e94eed1ea36f7b29c3581f07370f8f24f830716db61dc0b53a877949e0a  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2020-08_H1.csv  71bd5f11ef7bb92b9efbe70b7e3d4f4755fefd5e20d0093bff852fc6620ca7ba  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2020-08_H4.csv  6cb9f07891d3fb06865fba1c732826088383278de8f28cdeeef29b541c97625b  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2020-08_D1.csv  0585ef8fdb6f454b9ba53b14a2c7789e50b3d55ef6bad71a0cca7ea8a052fcec  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2020-08_W1.csv  28adaddbda55866a341d6769932ef351359793f3caa3f50c3c3129d88025c10c  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2020-08_M5.csv  249f6bfe190ae9dc27544d061bfb789eeb290fae5eca80a6093850f6dbbc919c  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2020-08_M15.csv  d5721694c739096419f9ca109f3e9ac635bc0f6b63a68d48189659aaca68b4a6  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2020-08_H1.csv  86045307fab3bcfb6fd89467c2ea6cc53ef7c722cbffc72d1befb7788ededa69  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2020-08_H4.csv  d777590f01cebb02b99fa0843eaf08b055e8caa1acb34eaeaa37137fc016df0f  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2020-08_D1.csv  3a4f8a7c1cc853e0e5a403b3ae4d07f2d258b8654fa1b665d142b476d447baaf  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2020-08_W1.csv  6734a8257d67b186bb142e09dba7d8840f66af690eba8eb5cbc44445e5038dc8  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2020-09_M5.csv  08aaafd361bb1c551af1caeed92b164944d1ce9bac58356f5432e24c602507a5  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2020-09_M15.csv  81ab0596b1d43d7fbce4901c7dff9468eca8ba83edffaa182e0d84e580bd0459  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2020-09_H1.csv  1e158c96e3a4d8cbafb15d69a05bca0a37f4d52b0f05585f49720e603f3abb4c  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2020-09_H4.csv  9b9f7d5eb09a2613f2fb0dc70e3c1528b35f8d63ccdf82b8aa7e99fb51891e44  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2020-09_D1.csv  c23889677a7ee07c356c909edc859f51837d469804b710c67f6794f1fd651bd8  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2020-09_W1.csv  5df96333d733a69a7ecf2f448a110bbf3db7b8774a7a159fc01997b3dd5814a8  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-09_M5.csv  561f04340d2f3ecdf7f0bb46fe4a298f617ead8001f11e10a9cee9801e22e86d  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2020-09_M15.csv  9319068fb15eb58f8223e5e84954393ab9295d877b164ee487bf735d58dfe883  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2020-09_H1.csv  f8d0712317281f2e026ecd4990c132b4e99c80cb3436dfc5003b411f6d191a5d  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2020-09_H4.csv  9f1ec9556bf5f9fe0b78277ffc9256aabef3e5c1eb0edf16b60c9dbec805c161  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2020-09_D1.csv  2530f011ee66505a7cdf91c7d1421ea8cc5ec4216582d6c26a108f8a2889ddb6  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2020-09_W1.csv  e0a9877894cae33c85dcf3ac0ec650e9ee5ce71f3b67898318c5fe22047e9e96  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-10_M5.csv  8a0ed428ca9800bd835be0110ac442b9d63c854c2d1ac903f398d0d308c16497  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2020-10_M15.csv  410ddc32fef85429730eeeca9f83f3ccc252abb325d669f079be19fe72e3070c  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2020-10_H1.csv  0a5a12156ec5bd222c773b2570b209ec176e8c2fca8d797495b8d70b0c70063f  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2020-10_H4.csv  349115771c1cadd2616b6fd6422a31b0528e9564ee8cf04a225db92e2eca4106  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2020-10_D1.csv  b772d895b9760fe5cd2318007568e8ce4fb337cd003e8393ad02751bff0d6e66  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2020-10_W1.csv  c2a5f2c3c93e995f5bec60518f50d3f8687ff321fd6281726791441945f4dfec  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-10_M5.csv  eaec82d37a4a0202211ff1a004a03d0c3594b03ea6a87dc629c77645b0c8a748  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2020-10_M15.csv  48aab266da93dd6831a7a339df7cd2b54b8079bb7aec0e82840f93bb28ce959f  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2020-10_H1.csv  dc99abc7975836605897ee496d8c15af4c89d9fae483f4513e4de858e5c0cfa0  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2020-10_H4.csv  dc02aea8a496ecd06c5607b502c21f1388d281ed60018124e8b78e93a8421a1d  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2020-10_D1.csv  1b0d9353816c399a0dbf576e532279fc1eb86fd6140d3c629f73f1825d1cd933  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2020-10_W1.csv  501f191eaab55fe7ca3b9c213eb066bbd807e464abf867ca8b3f067932c6e2d0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2020-11_M5.csv  465974601085436990b88206608cd0328c6bcd64aec80924a217c1b364ed4e37  rows=7353  pass=True
- data/processed/xauusd_timeframes/BID_2020-11_M15.csv  127ea2ea35c465cd848eab0886268cff3548cb71844e21746fd2bddfe9b7e65e  rows=2451  pass=True
- data/processed/xauusd_timeframes/BID_2020-11_H1.csv  662ff038265570fad8f5cc3298fe1957e6e30113e4c878a40ce9937b3543a0cf  rows=613  pass=True
- data/processed/xauusd_timeframes/BID_2020-11_H4.csv  a8e18f0214bffaf59b0f683f62f86b3b6c751b7e9f3c109dc9d5396e501fd696  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2020-11_D1.csv  07c640f3b2718aaaf5ff9a3c137cf962d9d2c4fd3cd1a072e5a03f2c812260e9  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2020-11_W1.csv  4789f78fef8220b5227b6f502fcb43bb7dac720d40ddaf78905df20ea26aef49  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2020-11_M5.csv  8f6613b573c7397ba82140f35189e790f666fe70bee5e4dc10aa0c765102e629  rows=7353  pass=True
- data/processed/xauusd_timeframes/ASK_2020-11_M15.csv  971163d76599e4fb66025d8ae6b6ecd23b104087d6de3a9922c75fe92705ea98  rows=2451  pass=True
- data/processed/xauusd_timeframes/ASK_2020-11_H1.csv  6c7494e591cc8c085a09755cabbd98746d1a3d6dc79b4b37204746cc21d3d6af  rows=613  pass=True
- data/processed/xauusd_timeframes/ASK_2020-11_H4.csv  69fabb88611be86c2cd0fb2b0a60422239d03b13b12e788682a479a707d62d7b  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2020-11_D1.csv  2d4a8892861d1f4dacb38fa66dc4e5d99cd4034f10457c08daf288811b514ae2  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2020-11_W1.csv  90589de7a2f61e6c7adeab9e09fc1edd7428ab85b40c6fe0b208955249c327fd  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2020-12_M5.csv  e8db36940fc0957d9d3a4f91bcd096b1bb846fdd615b9955464230cabedcfab4  rows=7329  pass=True
- data/processed/xauusd_timeframes/BID_2020-12_M15.csv  03ccd30dea0c6442e721e12a0df3c80708a263f5500e09fa01f6a869b7e9b0fc  rows=2443  pass=True
- data/processed/xauusd_timeframes/BID_2020-12_H1.csv  c11961e9d4127e25fdddd3b5c304d6a7c5efe0e6220dc7abad36b51764285c43  rows=611  pass=True
- data/processed/xauusd_timeframes/BID_2020-12_H4.csv  a7ced0f67040ca4a823ec0d6945ccec4db14667a082f9f2485e1384d5c0540b3  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2020-12_D1.csv  5a49e78ddd26fb18aa7df7a85574a3833bc0c7501a5ff7b7cf4a1f3fce5c7b84  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2020-12_W1.csv  dbf55028f65681f57899d24265c8d0653fbbadb7acc0906268dbd1fb341a5e5e  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2020-12_M5.csv  1f675090f6e4bba7faeaf291c532936fafc5a9e90151a0e093b3dbf4cee3d2ba  rows=7329  pass=True
- data/processed/xauusd_timeframes/ASK_2020-12_M15.csv  a0d8a6266a84579dd864d460a22f88ba91539901b423b8b4a72a2560fdbcb4d0  rows=2443  pass=True
- data/processed/xauusd_timeframes/ASK_2020-12_H1.csv  0fadec0e66903e89fda494c201949700ab2abcbf8e4eeae47ed6378e7c5cc95e  rows=611  pass=True
- data/processed/xauusd_timeframes/ASK_2020-12_H4.csv  056f7c6d9430ac4b6cd42b4139e3717dd5ff473e3feee3f11c634ba21918e107  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2020-12_D1.csv  4b198bc2e64980950f1b31750590950529cb794833371b1d4fb536522d8ffb63  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2020-12_W1.csv  8e21943af4abfed5ac28e166dc4b4c00b751236f3afa2134fce772ffdd0efea1  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-01_M5.csv  37109274f032a3eef055758749ef7101a7e07e08631f5f8d39d674cf21f98e8e  rows=7104  pass=True
- data/processed/xauusd_timeframes/BID_2021-01_M15.csv  f45f01539350f9a99e69d917b173ee8fe38e69fa99eb36a80ec333d1ed407283  rows=2368  pass=True
- data/processed/xauusd_timeframes/BID_2021-01_H1.csv  c07e12c4c9f0ae734530f35667353351ece149d54377e7dc63e321692a2d948d  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2021-01_H4.csv  4e88f0409c0cff2d01d532e89527787f8ca282c571c5d5cc7e057ecadb0d0a09  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2021-01_D1.csv  b3d39d29004539ed6442e414667849d82c66da323c4865cab93daeeaaa8bc4ba  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2021-01_W1.csv  aa7983174d64982c83b7a302097b3c952a86e645f7d04adaa8268b23a136bda1  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-01_M5.csv  364cec5e0349f106200e2e13e9e74ea812bb0097440f258449817319fe617c3c  rows=7104  pass=True
- data/processed/xauusd_timeframes/ASK_2021-01_M15.csv  79fe268b67341cf4bcec9bbc5bcb609e83a2f7678683201f23a425c834f289d1  rows=2368  pass=True
- data/processed/xauusd_timeframes/ASK_2021-01_H1.csv  8f1ab28c0744930b1b3d8fa0a766b1b05e3ec3bb38883f1ef5471a00166339b7  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2021-01_H4.csv  d1d864a42fd84a582b176a904a8142c1309b8aceb0f35fef416d7bf5a560285c  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2021-01_D1.csv  5e71147c4e156a84367a790bfbda7526c9b0e6ec332aaad3d83764d532320a6f  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2021-01_W1.csv  b6530b7a585930e2d613b0f15dfe85b47d352d8f24884c662549649ee2b1f5f0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-02_M5.csv  ba1171148e67dbe7cb463d0ee1652a8019163ea1d451d74f6025c5ef0e597dcb  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2021-02_M15.csv  40dcd0b1e7a8662f7acbbce2da3b4e66c821d072b328573b6dabf6b3b1f70121  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2021-02_H1.csv  adfccb267a26770e9adf18dfd538ad9214dc5d83e180ace596ab32bfc061d52d  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2021-02_H4.csv  8557c441aca28884225739eb8355005cf32066b550e03bfbb7fe1823000e7f78  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2021-02_D1.csv  be749e2b490baec1cca525dcfcd632a53d633039b7043f9f4ad598cc79e94b5c  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2021-02_W1.csv  e272a00525a035f6eaa00eeeeb16226611ab940590dd94efd1b53e995407202d  rows=4  pass=True
- data/processed/xauusd_timeframes/ASK_2021-02_M5.csv  38ade76dc90184174824d59ec111d98d3bd54eb587a03800b60a244adaef135c  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2021-02_M15.csv  e1f53f8d5036afdbcdd0481a04894fb9c2aabd9383e2f9b7e5b32cdd4b599837  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2021-02_H1.csv  6f55bf16d5563e9c93b8f4138007a5fa0cf3f15e69cebad9419c690b63202d71  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2021-02_H4.csv  59e9517e912fbeb7c4666a7b93fe0016529f0f200f2adce745726b39cb34232a  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2021-02_D1.csv  058f6ef36a4964b3934976ed60bb44329981685995518c25cec444583185f5ee  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2021-02_W1.csv  f72d8cd792f38144897935f8148d060871d9060a36ede05f05564640bb3b9b02  rows=4  pass=True
- data/processed/xauusd_timeframes/BID_2021-03_M5.csv  052364f44045a4f8e28f770cd792ec2dd75636da12f94732c52ae803d0568778  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2021-03_M15.csv  536dec567e32cbe1d80ad6d6c24e1c5dd157c050557715975358a5c32ea5e3a7  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2021-03_H1.csv  92c3c304df75fec0a62275ae98d6c7648bee5bfa7de31a80b1ef39da3876dfc1  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2021-03_H4.csv  e61509dff40785fdbbc229e72a555f0bb82d64c6f6c26ecfe8e3a186040a62fa  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2021-03_D1.csv  1c3a457a93a26ebbcd511e6085c85b9caf40c442ec68ca1d9e430b283508856c  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2021-03_W1.csv  54b615910cbdf3b4f8bcc026aa25fc2813e6ef8038cba15186ecc5992aeff7f3  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-03_M5.csv  07036234f2e3869f4cc802ff6aa11c588c2351f45974339bccfb4fd38e5fb1da  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2021-03_M15.csv  16c6332007a1902392cce7d6af6c3de2d64daaad171abdca8869fc39a58ec4ca  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2021-03_H1.csv  d35591212e2fc25d1e4861fc9cfabad051f1c251daaa3177a79a14e51c051dba  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2021-03_H4.csv  461ea55a79096e746f5ca8eeae0c54860762c15ec149fe1c327ec9b45d11e944  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2021-03_D1.csv  757f3a433b3bee04273304af08afb866577675d2efe5e0cc6f1f660a650ebe54  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2021-03_W1.csv  e6e82cb07e06a0fd6f48c36ce3f2fa606f37ef2b4ba2e7c6aaa900da85105e19  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-04_M5.csv  294b23070ceb3b5761d410a38d6e9d39e90ea8fad3a6565691f6cca0b39f2ad2  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2021-04_M15.csv  8b0949c8ffcee934eb9f64b75126a8f23cf0e901d6f3e573c7270a9f6ebc6985  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2021-04_H1.csv  db44effcd12fa4c5b7f5b313214ac221e46cd733f67fac5874ed980203579eb0  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2021-04_H4.csv  5b46fdcd1b1e4ec1ce3c1b71e2c3aafb6d692a7c482a9072de4b5145df4279ec  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2021-04_D1.csv  a101d395aceede2700652411ac95279f81dd183456b1f714fb290b02a2253f7d  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2021-04_W1.csv  c93590824529c839c1f8e29cc08c24e160228058bffd7f11c107f199c33eff1e  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-04_M5.csv  2c5a98c1f9dd1ec944cd4f393754d5b33d6759d7a2e961d07c4b9acce6345ac3  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2021-04_M15.csv  dda9809e58706b1d8e69fcbc4dd758b552c02a51550a7c74c086598982e71486  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2021-04_H1.csv  3a4ea232c91becf59a898775eab82b250321230e945a36860fd154df6caf7796  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2021-04_H4.csv  bdd4bd1ccf2f28f98ffd38ca852bdb9860900e9282b04730847814cad22ed265  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2021-04_D1.csv  78705fb98a3a7478d149a8fae75774b85746e3757bc7fd106696d49d3e92a7a4  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2021-04_W1.csv  e2b96fc4282002347624cb644d6f43a99f8ef3c32e2afed5ffe08b5226108fad  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-05_M5.csv  9258fef9d1ed84941a19c9b95df2005ebe68f56435b1a51d20b376b1c5c5153a  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2021-05_M15.csv  2ca284d31e005237cab3c83d0b94dc1103949f4ff0e23ff982861258689d1762  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2021-05_H1.csv  9e5ef81f56e39020874b7e514ccc1f296f582e4cc4beec610b56e150a1e611c8  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2021-05_H4.csv  89d598ec36bf64ecb4cfcfe699acd5834e3e71647b353812819259a26d152238  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2021-05_D1.csv  8d018a4c740fd65973b6b1b1ee7b3fa37839fbdc78dffd582b3fd358556c2996  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2021-05_W1.csv  31f0088a6c2f5fc9339ac8ab5a1d4da5a5ce4862a851435092773d33b7216c65  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2021-05_M5.csv  12e7141fbb2b1c9c92f635077af2d12e3f9a435220f3dfef252355e7a02f050b  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2021-05_M15.csv  a6e2494d791910e3b982869cc76614e9ebe9ea1c0ab7f039e510cf6c474a5336  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2021-05_H1.csv  0fdb2b117ebf11764453d95a327b6160bdcb8778599b1d3b8794a58cffa7b263  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2021-05_H4.csv  995ea5b216eff76814a6d8553caa5f01d9c10b49be8856244085959cf57dbc05  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2021-05_D1.csv  b6644d8ef8ce1935e0ee546567ce726c840c8dffdc38e622d6c12d86f17be37b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2021-05_W1.csv  3e6c16860f49f9700042534f0fc3b5525607a587aea9df6b48b316fe4c5e9fcb  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2021-06_M5.csv  888b12b59877f96b4899c03fa9b2027c048aadd8b08f3526c7ea2e771ee7b325  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2021-06_M15.csv  d379e131630eda513861b3ca2fc61886ff441e5da50422354815bd6348759a04  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2021-06_H1.csv  70264322e2df3e4d9899d40c228e5482b25793a0c96e354023caeacfccbef2ca  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2021-06_H4.csv  b4fe20593a33db905719571eeb57c12ebef318e2b8560983151f60e943383eb9  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2021-06_D1.csv  b99443c7c70fa6ae4d96728177a84b32d5908ea8a14ab8e9c0632c9c67e2f730  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2021-06_W1.csv  616602f5f90a6f521ba2f344a71c18e567fced1122a252f39ddf20aeb63a6fa2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-06_M5.csv  aacc83ca41e64ab1bc6f6d004e53e23d2baa81156c15e8ccd97990551651d899  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2021-06_M15.csv  22ee7fa40ff35e043b44c9497aa41b48b4d985f0c930ea920e56bc4223602669  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2021-06_H1.csv  fca775866f6a3c23ba0ada71f1d0a7b160b6e44b325061c9ffd700d27241a339  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2021-06_H4.csv  007cdb1b8faf1a6c5a557377a8f327968aaeb65923ac5fe03f09881926400a40  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2021-06_D1.csv  84d2b3d398dbe241a759b3e14f7a07ef40b2d6ef15506aa086479e2fa2dde2fc  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2021-06_W1.csv  058a09421c5e1b8d66ef7298fa255f8fbd42e4c5e9c36cef2905cc32e8d7f96f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-07_M5.csv  ea38f18d51a996d38e566fd1f490205ca5a43e8bd06fad10a1e34b07cb82bf11  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2021-07_M15.csv  f5221b5699ffc13017da874241968256c0ce37fc97cb0a1c889afc9aafad9308  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2021-07_H1.csv  68a9f03a62e5fece4c7dbb36b614e91c84537c1adcd869fd7b81e64fb2d9e966  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2021-07_H4.csv  68daf8ce2ba1537157e2973e12e48068779b8920da6a48892087603afc91cef8  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2021-07_D1.csv  64ac7a483e370e95da12a1e8b9cc5491a0aadde5c247ce3f2c970694ab493491  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2021-07_W1.csv  cd667634dd65f977e8db0f66e6d4d9ff6ed38ef312410e558d8064e402eabfc8  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-07_M5.csv  5fb8b06b37d76667f6d113e11087bbeb40d10dc823c79fc461eb4f1db1fcb345  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2021-07_M15.csv  b6b3d931af5a175ffe2be7979b255e9d74e381951bdd601254ae78e0fb1493c1  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2021-07_H1.csv  1b946503bc00cceeac98f8afef606da635ec26b04575be043d09ee6cb1e71d17  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2021-07_H4.csv  e1267164c9654a311429a15af3914162d9c0b7dc30500754ac673b298acaf2aa  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2021-07_D1.csv  912eb3a36cf9077367fc3bbd714bb7dfbd439b0ec228ad476a9982b118b169b0  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2021-07_W1.csv  f7e3191813836d55356d3910f4e2a131433682c8abcb9e2ac3a2fe35322b0786  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-08_M5.csv  9ccf0e654e72be463336c3b42de835de5f98b4fb5988848db503605659b91cb1  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2021-08_M15.csv  bb9b92930a2b12ec229f2d0cab4ec5012b2dd6006b885f644e6547d25726c0b0  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2021-08_H1.csv  1df38ba101c7d093ed3b6b1cffcdee4b714e5e532bce9e6a5980c43327aab327  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2021-08_H4.csv  d97774aa472b8f50addc5d3c328951cc40515fa33b0640e6702f104147a8e87c  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2021-08_D1.csv  96f753e59ab859d8986866ca27ea3f00b93cf985176270832512739c53664066  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2021-08_W1.csv  e5cd9d05554af4eae206a57db6fe28057690634588dee436214aca59e8f050a1  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2021-08_M5.csv  53436605a6fa22528defbfaffe751ba9da437add84788abd36b8e089e08a86d2  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2021-08_M15.csv  0290002947b90c40e96507c0e2fde33f9455fa317537b3968404df0bc23acfab  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2021-08_H1.csv  b45634039becfc55ffec5ac66eea137e38407bbaceabfce633e8ab3f14874d11  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2021-08_H4.csv  27fa8d6cc7333df69fee01eacae2dae9ca080aea49c4098136ef06e00317a4b2  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2021-08_D1.csv  7381055228cfc7f9b954582b958f245c06a5e6c60819ccd146a99d4296c8082b  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2021-08_W1.csv  fa30e7d347d4b942adf544e4af71343fc7850f276b313c43463adface229daed  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2021-09_M5.csv  142b2e97d65a8d51671ec4b4760d980027e5ea8196199694d957d2ecb73df4f0  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2021-09_M15.csv  426b562a73d53191feec35b23e81f598ea7e872e7b95f9fa6c03a17d49525021  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2021-09_H1.csv  bfd62ce72e35a32c4e48ad0ecb3d70226f4f61cdb2a756903513d714b1ac7954  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2021-09_H4.csv  4902e3d162c554c9f3b41a9c1875760c65bf71fca8fc8dc2363f207cace6201d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2021-09_D1.csv  a576a1b2068cb240ce5da737f8c96c88df448ac7ccd80cca6650b8e4d9f2ea9b  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2021-09_W1.csv  5f508e03f094dbe5b304815a1aaba874bb0e21803db32a4c3f00fe95526ddd95  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-09_M5.csv  0e4a8e7b289eae6fe05239eb0e78d416bb5e6c72d341b1040db4841436320da4  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2021-09_M15.csv  a3417be74f73b850a9a4367fe1fa577a1486af382a312a28cc829198fe354189  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2021-09_H1.csv  c04df12d57304b33cc970d573dd6eeeddae1f75d6891fe3d92df9f722724f8e4  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2021-09_H4.csv  4550bf55b197f4b78d72d4bd998584c8e1eec5324e0ed7814650bc01aa93fe19  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2021-09_D1.csv  f4a4a98c4d5631e50e80d8f3732f8b464fb5a7077a68b3a0512e5d8fdca06d06  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2021-09_W1.csv  8ce4bd29c18c760d0d800913d24d5df11368b6055cb0339aa21822881155d4ee  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-10_M5.csv  015cf62814d7eeffad1c792c0941674edcf3bc0cfa85ca785f60c502e1efbaa2  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2021-10_M15.csv  3ceda668dbfa9d2a6f731a02643d496ba5db23b5bf70fd0c970dbc03bf860ab3  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2021-10_H1.csv  888cc3e5d75e2cd73672e9634c17cfad320cb5c823b08102b4b924a1db353a8e  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2021-10_H4.csv  aff3c1c09efa02e5a462e584e60b5589751cde7da3a61f02124d3f2ce296fa9e  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2021-10_D1.csv  be30e84fa54ae7361da5a8b810295da1d4f883387337d9c697ecf877c0de6fff  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2021-10_W1.csv  2c529710210a1c27f834cc2980e0bba5ba6d998f3d95897171297b802ee44d02  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-10_M5.csv  52c8d844381c6c3c6749e26d4a385bb57cfce5977f86cbb3e9506df0047a1b31  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2021-10_M15.csv  3d1f5035ad4345ed10d1425819ae5f6e0260c237b93c4cc3f5ac98b4b8bf1742  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2021-10_H1.csv  a9c881d09bfaa42819aebdf97b7422ec94ab836be27647105b3f3c710a5f1194  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2021-10_H4.csv  45ed5af4206fb8f667fbf689b05bf201b5ce6095515271b49f066a3c4c65a609  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2021-10_D1.csv  3eb5425285e4dfcfc24251d977cdad7965e6419e9aff84312c05fe87776ac8e3  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2021-10_W1.csv  09879e696132d969b0933b4c9a811b7dfa6bb885cf216522b64019a92e5dcdae  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-11_M5.csv  a972f559144d7f5b968e9cd8c5dec0abe12ce961b48d4f85fa42fa2da0f308aa  rows=7341  pass=True
- data/processed/xauusd_timeframes/BID_2021-11_M15.csv  26bbacaf0c955528b2884ac29d7d365da0850eb193a7ecbf1e0d0ab62265fa9a  rows=2447  pass=True
- data/processed/xauusd_timeframes/BID_2021-11_H1.csv  eb6082866a03f2e5b29239e60a75a309223f31298d9596e8d8bdbcb03b1d472a  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2021-11_H4.csv  2059512e8702eff280a16c7bb22dd23e6d8e4eed710fd6a4db5a39a8ebe7df08  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2021-11_D1.csv  c213da85c063078db096cd683671f19f2c43fb1770b23a65265450ba8ad21981  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2021-11_W1.csv  7a8defa5f682a04c04d5b7e2344bb5c2e70b0487388a349ed616b77af445c6a9  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-11_M5.csv  76bb76f902387f65f80e14bc46438cfdeb9494643aa68f01fab45430b3d15f80  rows=7341  pass=True
- data/processed/xauusd_timeframes/ASK_2021-11_M15.csv  c97f2e06abfe874c03950afe5bc319dc5c45788e093e78c8a67c1f46ab5f1156  rows=2447  pass=True
- data/processed/xauusd_timeframes/ASK_2021-11_H1.csv  15781cf24f129d193bee8f2099f8ddcf14088849a8e78dd5dc715d1ef401595f  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2021-11_H4.csv  689b8dc771dd3ec97df6047c59b0d81cb75eb691302ba79f8453733959d70746  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2021-11_D1.csv  0e53254216c3f6c2d0982d8e6baf799544620a413362974af559f35189d9d510  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2021-11_W1.csv  dbb2599a487e77ab4fc38046f3e0e87361da6303f5f1a0994fb73428f58676c2  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2021-12_M5.csv  02e762ff49c6aaf21dbada47594295b49048f977b77f7ed2e0b91496fb90aab9  rows=7368  pass=True
- data/processed/xauusd_timeframes/BID_2021-12_M15.csv  9059446c0df7d5ec0dde76589ee3c512ddd97dd7040ef7363cff72bca46d20ee  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2021-12_H1.csv  b1061e5fd9517a10166034df54997ba8b020b8c57b3a09c80508635ac2b22846  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2021-12_H4.csv  69a67a62f5bf08d81538747c02d3e8c0b2c77a85d6495fcc62cbdfca499980cf  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2021-12_D1.csv  1f92b892274c2004d96d1719e4de0e26a6b8a5da2576b8be898ed47b19e2cdcb  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2021-12_W1.csv  93788e18ea54e8936c9088841a7c2d2c943d1edad1c406c1f1bd334eb8ce053d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2021-12_M5.csv  70e0f89a12de77d2a88602def8d3130871f6f56e512aa3dbc4a6825884af710c  rows=7368  pass=True
- data/processed/xauusd_timeframes/ASK_2021-12_M15.csv  095c70eb5f96a02d9c1c17cbfe55227d7f52547082fb09e6e33d86cd781a9acc  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2021-12_H1.csv  94194f948291702978f928b0ee1f0a7830e66be3b97723b5e515b8cca947520b  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2021-12_H4.csv  6fa547bf845c8e792bd51c9a69ecaa236a38cfbe38865f6c93855c67cd6a71ef  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2021-12_D1.csv  6454cf59cbcf47935fe2bbc26e7117f72a00ba006641d6167706b8514070e76b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2021-12_W1.csv  3214d40132c877a6642fe7953bbea612c157d2c747ce1f8b03e9c3d21d363356  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-01_M5.csv  895b55e9b9f2d00adcd3e6910f8efd8c9c30b15a7a2444233835d50858cf3c43  rows=7392  pass=True
- data/processed/xauusd_timeframes/BID_2022-01_M15.csv  2a2434a2b9c81c928e848ffd1e12bd474b3b6b6307fc0d97e533e9624139c73a  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2022-01_H1.csv  228fbca43a0ab04b7ca2fc807782276d52509ed6a5cefb1339f99f0c304baf85  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2022-01_H4.csv  0f2fa639460093f1a11ff0d025d7461ebeeb652720232ef4f50c1cb79aff258d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2022-01_D1.csv  cfc989a40310c04e897417d13d4572d4845825df48fb54aabf4c55bc0cbd8905  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2022-01_W1.csv  3a659cc62f8d6b61d9d2db7ae7576d2b3dcb6823ffb70458148513d4061169e7  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2022-01_M5.csv  7ede97cfc9e7deeb08f4c6f1d8bb3eabfffd61442ddcd8eed50e4ce2356e661e  rows=7392  pass=True
- data/processed/xauusd_timeframes/ASK_2022-01_M15.csv  943b43395d55c9311acb5c6498f7d9d96514021c3c981156bc1932b1310a6cd1  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2022-01_H1.csv  4974606c94c755708dd2ac7acf779b8a550f859f101d4d0ee25b8ed707bb7ac0  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2022-01_H4.csv  2f5c900349fee483faeea7d7387600914a9c9dccc5cacf625d7f02b93b24d674  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2022-01_D1.csv  c92016d6909c5c523b9866b9e2be36ba84647b8f0509f2fe292d49ab826a997e  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2022-01_W1.csv  9bbd17f3ad0b6d1af6bb4ecdbb0b51f3e96e51bc84d5b7838c6143762566553d  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2022-02_M5.csv  24b38ad4fa8db7241ecd19bfd056406e2b3cce8a69bb5a0909343407d555581a  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2022-02_M15.csv  a17b33c77bf24e32438f88ef80a4ef205a964ea6dc7fd48cce1c7edf4ff70c5b  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2022-02_H1.csv  25d20cc6d97408aa7db5fcfaaebe0d00fc897b487326550fac35e5e9611123cd  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2022-02_H4.csv  142da08df73af3772e35827c844c555ac07a5858ccdbf25026e5388842d5c527  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2022-02_D1.csv  419653f5fa5679ce5629c926ed9e4957a2e89a68eef49bbbda99ae9c02f7fded  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2022-02_W1.csv  d19dd9473c058852b87fe379034563cf0dfa4069d213ab54dce8389719cb434f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-02_M5.csv  a8e146bb1c1d8e568373f8894a6b1719c28e0d988ba70089e3d7af94d763b6b9  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2022-02_M15.csv  004f9b9ac51318c0174ab6449b4d0cc3133959dfc35f51a8faa4acd5f456ed02  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2022-02_H1.csv  340782ddface0520d95f97bf8960b5733c6b4101c87b9a4efca9b92e59fa5b0f  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2022-02_H4.csv  3f3379647f0392ad988925f65208f3846284c4bd6cea7b21b264db81cbc6d674  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2022-02_D1.csv  aba0373fb793c0b108b0a1834720ec08c079d6589b1cee56699f70f978d2f9a5  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2022-02_W1.csv  82756cd68e26c38a03e46888accc4ff33591c2011eebc61bed63943019866092  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-03_M5.csv  7b0c26a2e2fae69dfe1e3c0985a0049be7be58cada300afce0510e3bbec9aa90  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2022-03_M15.csv  ca1475224ad5c08510ff40037d6c481fcc0f5e2795ffd3c2353c230c2b531685  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2022-03_H1.csv  17b1733949fceddf99fa611730cd999146005998a9bd5c639c79216baa2e2eb2  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2022-03_H4.csv  823bbd13a076b19db050e1b3f3a8bdac57f70c8629d84bdbbca880336c002dc1  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2022-03_D1.csv  6792863fe59a47c9426014bab2091bfeb15769eaa0f2949b63a978ce2c4e967c  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2022-03_W1.csv  317356c9acbbf65972082373474b7ada6999e0dcf87751bdef4b95d2db17f7a8  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-03_M5.csv  6297b9cda8357034bfe6aee6c3ac1060c559b773fd1a8a5e9cf09740e39c60a1  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2022-03_M15.csv  c8b513bbb17d87b958c031f264ca4e741c27baa1a265f7f9087813ac0c817dcd  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2022-03_H1.csv  71a436e256d9871f66bedfcc76ea503937b4906cd27b30d6a577bf23b339a4ff  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2022-03_H4.csv  2597d388f237d70041d1d1cb995dea2d1848d2c6ee4442307f29c1f1eecfb92b  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2022-03_D1.csv  5da7dfd35437a7f656c1a7e7346353436376044c6327c4a5ef4d5c49eb8b15bd  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2022-03_W1.csv  de38a9b077a8006be50ac0b390bd3e0c444da8744cf2a4f70f8d120397f8cf39  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-04_M5.csv  2071afa5090b7152beb94c90cba0ff869cb8139fc2aac7d24d3cd18027c57b76  rows=6732  pass=True
- data/processed/xauusd_timeframes/BID_2022-04_M15.csv  97355c61d22bc3c8266ca1b433fbdd8ec719b0aa5958b49d56265828cf09bb2b  rows=2244  pass=True
- data/processed/xauusd_timeframes/BID_2022-04_H1.csv  f71be589acf0692f818355fdd779140645793cdd74ea2e533485245f0ac89b2c  rows=561  pass=True
- data/processed/xauusd_timeframes/BID_2022-04_H4.csv  089e1f17c8dc3d2cdb3037115a6320cb4ca939c5452895768c60f47d245b1d48  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2022-04_D1.csv  b6eb0fc74bd353efc9e07f9d1f1dfb378fa234bb6a71dfb69c8ef84da224023e  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2022-04_W1.csv  b82ad326578584d0759f144868d73e6b54b116c4c3dac02801ad723f09c89d5a  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-04_M5.csv  7640de7579b6f6915a307d89a62eac35271e3a90851ac55726cce1f17ec88a1b  rows=6732  pass=True
- data/processed/xauusd_timeframes/ASK_2022-04_M15.csv  8f23b2ebfcf4d7af6f3f4854ed8097b268457203b2304067cda2a428ed437521  rows=2244  pass=True
- data/processed/xauusd_timeframes/ASK_2022-04_H1.csv  17bdafe8632914e0dd0040376ffe17706f44a8a7b78c5ff22fc7be5263716662  rows=561  pass=True
- data/processed/xauusd_timeframes/ASK_2022-04_H4.csv  9104f6f33bbeef128c078b0bc5cb6a05e41da0a8214bb2137763cfbb74ea82d1  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2022-04_D1.csv  1db30a0d7e707ff28a456a68d994a407b7142983dd19a3e43569b3b70172a993  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2022-04_W1.csv  24573f29c96a26b1fba02e0db58e91f886a806ca74c1b01f71bc8ae49a2fcc70  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-05_M5.csv  2abd96822ed541077c9160234ca60d92a95ed04537cb430db9ce6cd76e322bdd  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2022-05_M15.csv  812a83255e1c5d9cdf3c3f149c271ec03ad65791fb5fdfbdd9b7faa646772174  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2022-05_H1.csv  d5f979a3951bd1c70ffc5f692a8a2910fa82ac4b00755842ee5fb6033750cce4  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2022-05_H4.csv  49a8ebd03dc291e9d64f847ec8dc41a94d7f7f4194daa23987b0491f780fa281  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2022-05_D1.csv  4a62194561d01148fd2dd6cd246236de97b762418d946cbfa0dda50f1236addc  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2022-05_W1.csv  fa6aa1b221f50f9ba767f8b7f280165ae444bf436743418fe7474fe0e1cc7dfb  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2022-05_M5.csv  24ae5938df3eeda5492f648c168824fe4fd1fee3a9bc508264fbc75ee93d79d3  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2022-05_M15.csv  827528f320e9795c198e75d38fee86c0e7c74cbe8a1b1d611e8218dd2d3f5c59  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2022-05_H1.csv  89d57b6952c91f9be83daf8563c6b239ac58a6df0b15c1ccdd0eca5a4e12ab9b  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2022-05_H4.csv  45a92b196e80872970fb8121e0c50fe6a53af3585cfce982b8a3bfb9506b1919  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2022-05_D1.csv  85ba42fae6559ff0429d195b88ce6a61c671a44f6e6d90415b2a5c34b7c6ad3e  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2022-05_W1.csv  1a3e1240d39e8e26d1f0a2604310b32bd08f92f56031b5e93fcb469cd9a8ca8b  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2022-06_M5.csv  80e2fa83f5190d2376f034fa0bc2febcde20fbd5f811548d2139775e56b0d6f9  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2022-06_M15.csv  a855ffffb7d353da5cb2260110c36f41404832a0a75701a96e4a6134359284ff  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2022-06_H1.csv  53a81a3d5d2da2db35f7fac6f8a24cf2e4a2705ee902c618695cb3fc7d7ebeb7  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2022-06_H4.csv  c264e605209a7eafcc6db8c8220b4d83c9d6d3bb55841319f5a60c70ff9c8de3  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2022-06_D1.csv  d7086dc043f6dc4e44c1e03c62db90180f90c8a6baf03d145c0294e078fa6f6f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2022-06_W1.csv  e6bc82aa30ffc5912e77fcc4e4fec53234718fb8fe884eede394a3225ec3ba46  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-06_M5.csv  8d7b363423ba8347355397606295fc77bae9aa0f26a6e62a8f63527657fa8df3  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2022-06_M15.csv  68c46d2a77086f2d68b35fc638a5b8b5cb436b99b88d2f0ea0fc6b0ac028b97f  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2022-06_H1.csv  1337997bafc1f436ddce696e6f6faf52e2d2889cdfde89a4421c45fde1009057  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2022-06_H4.csv  53395cc30aa4ed8ea4be0a0e49f6b5ffbb0e8ae613f72097fca1935786dd708f  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2022-06_D1.csv  b2d4b5f72fc731f8f991ad4dd5046c71a8afa412353731a4af222bc7479e0f08  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2022-06_W1.csv  39f3a4a21dd6f4f41c97fac46fcc45a8a625ffca9c70dcbc6b2dc608ed56395e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-07_M5.csv  18e6f4f2e66326624aa5707c00c67e037f494bc0eaf237cfd7208ab583f8e729  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2022-07_M15.csv  1b3dd91498556b289dde2b9246d3271771f67395e27d975c0d6c540af8e2c247  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2022-07_H1.csv  0c395064c48e17773ad6e5d2ee12b5f35e287ba9a2a4ced64eebeb3ce9afcfa6  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2022-07_H4.csv  192cef63a025c4aa06a7972554c47e464ba58bb3b54d4f5078b5ee55c7801b0d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2022-07_D1.csv  41f9ee2d6e234c2c7ecfc20bc07bc6903b5a8ed3856c93e923905b875e8df77f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2022-07_W1.csv  a141ca056a03d9f785e8d7b6ed0f7e03fea367504f54923e4033220be7844cd4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-07_M5.csv  5016c514c353810d797bbd9e0d7d91a7edd72f81015d4f779798f24e4c91229d  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2022-07_M15.csv  2086a24411f5d89e95cfa929bfdc7f5cb1a430c48d67655439beca45272db380  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2022-07_H1.csv  bcb4f54c73c1a11334eab2946b9a010cf11d2c584da177ba5789997c203fce8f  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2022-07_H4.csv  193ebe99a00fe82f41983f893cd569ace97e4488a905742b170484ccc7047bff  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2022-07_D1.csv  c8272b87f5ddd023993f2da6700726bd41308a94a7cb9eb508d9dc152f1e0fde  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2022-07_W1.csv  c1fdb3cfec05f5058d0c8e43f9c68ddd8c4b3acee49fa15548d7ecf7a3c220cc  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-08_M5.csv  5b79f2bb07456e50ae214bd900a935f05cf1aafaedc68897276d1e6a9963f138  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2022-08_M15.csv  895998dffe0e27aabc77cf67c0452b878a7be4c731385bdaefe219247617f021  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2022-08_H1.csv  395c1c681e3c8117e78de8a7a91943d8850b6214e097545fa756edce01e76263  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2022-08_H4.csv  22102cb6b6e827a004455a0bf873cdb8262fda9b990eba3926ab2d38373cdec5  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2022-08_D1.csv  bf12aa2dd606c028360120248553718366a8c3ebeb9069cb9fb4d8c090122df6  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2022-08_W1.csv  e1cf8814bbe33fcde43f163966492ec8e9d20e676d452d68e417b5b70a0cbc18  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-08_M5.csv  7c9ee29fdc4afb9aa5f36c29ad3924ac48be1914785020b9b3306bdae15bf47e  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2022-08_M15.csv  13da6be8e2996c9e3b66c929d81844c98922634a41bb6859e021990667a98208  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2022-08_H1.csv  79e4357086c0e8f0be2b4ece147175209f9e24572da1131056051befd356f6d1  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2022-08_H4.csv  ba642130859731345a156f5ced20497d6b0b4bb99f441e63399316b8c2b82e8e  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2022-08_D1.csv  2cf492c50124c106fc42421b3702257b2d69b99d29fff5ae5cd50e12fbe471df  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2022-08_W1.csv  657a243a3766f0ef9c61a3745b1e86f47e5d72ac516a65285f2631d6b7c6790c  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-09_M5.csv  2e5fcc0bfd39cf9d18de37cbbac835d38a7a25fea107bb67cce909cf624db89a  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2022-09_M15.csv  3953be6521ce02f220ca8b730141b7d55aa5e9b6a95cbd52014fd40853635218  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2022-09_H1.csv  63d92b24a09528d7cf71db7780ba66a09311c3bbd68ee25c91d3d57810f732d6  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2022-09_H4.csv  cc8e6e17f3b2bade405f25290fed76927b435501da971b3c9197d6f01fbd2bd7  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2022-09_D1.csv  edc0fc1638747685e31d42dbd908419f95af5e2dd980abe793e29fa690ecbbc0  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2022-09_W1.csv  6aa6ab469b2c10ba14f24ae45dd52301461152a7e8e0fb68a8011f9a72ba9747  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-09_M5.csv  d1b7d9e0fb1e3d454b28d91f67a7eb3ed017b099fb1b3857d59f03493f5c0074  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2022-09_M15.csv  9fa4c7165297520e6e237b22f7e7d130f96fe771112b71c122bc9c3982703862  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2022-09_H1.csv  3a288422d1371b4f03e9d203baffc0e56cd6ef7ad05346a1dbac0d900e67924a  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2022-09_H4.csv  c263dcabceb015f46f51bf957b8d57cdd919ff03e52f70f3b6f8c2958ed91f27  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2022-09_D1.csv  63f7b998d7ce18e117385bf69f6cacb588061fafe03482816729875f9dce33b2  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2022-09_W1.csv  1bab8956693648f9da50613b555161d30887738251a0c6eceeea9f938a0efb71  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-10_M5.csv  0e213cc3380267efd068f9b4409bd4eb92b3bac67d4347f80f1bab41cc88a68e  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2022-10_M15.csv  0fed11d03f9b6b0d5af00b2d145968048cc09330f9b6698f989be341f125ad37  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2022-10_H1.csv  c2aba1b5e9de174891db4567c35213170556b8e32f28974821573bc213d2b69c  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2022-10_H4.csv  93ecd838973b4ece821e4dea1f6c16940e60dd6ba7eb6ad1233924061940b703  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2022-10_D1.csv  072e8b5ba19ef3109aefd48773c2870e4ac8f2d5ea563cef74f267bd285636ec  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2022-10_W1.csv  d8204a559f5e955ac67a992a6c3133ea988498fa5f7b4268932bdf2d39e703f1  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2022-10_M5.csv  299438a6207b4a6d14c14b08ca8511b476ab8bbed76cc980ced7c5248e6d456d  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2022-10_M15.csv  842a2638374c4e268e2b8c7d2f0f8102587f5c8591df24d561e6c9d960d0293c  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2022-10_H1.csv  b763a521f8ff901bdd230cfee9de72782d08180cbda67c7043d7d029d7983b8e  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2022-10_H4.csv  f44629f2dca07b73066954fc07c066872d036ab72a214cf0e1fb5e9f163ff171  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2022-10_D1.csv  06831e180ad27c9f4bba936966668ec59e897bd4ca7238d47de41d549bb82d38  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2022-10_W1.csv  f5813576ab236e3894585dc867d8fd4f0b3dfa3bcd3025c80d5d75b19e8be735  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2022-11_M5.csv  44b77e79459bd1b020471bc11f29003da222b0759f327daeb89a6f4a55758ce8  rows=7341  pass=True
- data/processed/xauusd_timeframes/BID_2022-11_M15.csv  89109369c187c230d78dd3cb1be1ae899f95acceece189ab60645e8307c763a9  rows=2447  pass=True
- data/processed/xauusd_timeframes/BID_2022-11_H1.csv  693421c0ae27e604a6077a175adc9c11a4d91c480ce496a735f63c187d79e91b  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2022-11_H4.csv  ca798ed2f59e9dbb306f608391f673800fafa9c7acb614125e38b9e89b49abb3  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2022-11_D1.csv  9afe143a6e44ddc2a3bc506337c96de106f594d0b89af1a7ee81ae4c666b17de  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2022-11_W1.csv  6a2e890c8ee3538465f84fb4776b305c4579d76477d8042f9e4029036ee3ad5b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-11_M5.csv  0fcee1da32386520d6754f9522a43e47fbb02e23062bbcd2272ba46c32329560  rows=7341  pass=True
- data/processed/xauusd_timeframes/ASK_2022-11_M15.csv  a0c861ae97dcd29506b4af42f837f1927be47aa9770874b271b5dd9b46874dc1  rows=2447  pass=True
- data/processed/xauusd_timeframes/ASK_2022-11_H1.csv  65cf36b2acea052948cbe807e18ebd00cfaa491f7ca31f27df8ac1739582a1bc  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2022-11_H4.csv  e81454b04d97c588371c739d2f9de22d976b37d2bee78c769f6378a6c3eb5779  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2022-11_D1.csv  9e82071157e177729eb18b9b7c1e1f9007cd209ca83f937f3385b3500b320d6f  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2022-11_W1.csv  2c17f6d5416fff2e5cd928eea40ad1653a867ac7c50e50d0e90d183f46e68bf0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2022-12_M5.csv  49b1567cce866bd08837c40babda18a1376b5c711f51e460b8c0a152347c58cd  rows=7080  pass=True
- data/processed/xauusd_timeframes/BID_2022-12_M15.csv  0a838fc3d8580bc20272112d2f4422126c58f8879340184203c07b36bdc0427a  rows=2360  pass=True
- data/processed/xauusd_timeframes/BID_2022-12_H1.csv  d8eeab79324c8492fb1bfc1dddc030bdb15650fbc17a8d148766202f2293130c  rows=590  pass=True
- data/processed/xauusd_timeframes/BID_2022-12_H4.csv  fda392a0437937347d553b2b50a8712bdef946cd5dd957f6932f518cc0248967  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2022-12_D1.csv  c172c518e18d985774c14791c5122a944cf57908fc98f51e4ae08a8e30e785ed  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2022-12_W1.csv  84ddf07e4f06c557d70423879d883cf297449e05aac85a3e35026977c097fd11  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2022-12_M5.csv  3fc1623c200a0e5d9794020a5510b50224f437f809d5da92e17c4ffa25bab600  rows=7080  pass=True
- data/processed/xauusd_timeframes/ASK_2022-12_M15.csv  78ebcbd7277a2e103e8be5545e4279dc43e2dd06098845bd7ec07dfcd43b72d6  rows=2360  pass=True
- data/processed/xauusd_timeframes/ASK_2022-12_H1.csv  228ac2df2c90c6610d613d77322407821002779ab5c1f36a68692bd28c93b0fc  rows=590  pass=True
- data/processed/xauusd_timeframes/ASK_2022-12_H4.csv  c1a417ae3da6604a461c1a410365b831773c11dbda3f3dea1b695c7d50459c76  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2022-12_D1.csv  ae6578f9bc4df478382232d77f14177d4b942ffec4ec002025656c7b50982601  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2022-12_W1.csv  49464525c18b8e93c90c19634610804c06b1c4c2517be6eb0e3ea7d17872ddab  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-01_M5.csv  db2e4733bf7b40c1be51c584a5160929d1802796819568d97e842bcca9f2a970  rows=7392  pass=True
- data/processed/xauusd_timeframes/BID_2023-01_M15.csv  32fbf4c34660cbe107b1b20cd3842f9a101d38edcf2e5a1d036ba39c67db870f  rows=2464  pass=True
- data/processed/xauusd_timeframes/BID_2023-01_H1.csv  2166bba62115118c6dab593f61499bfda94db19d9a24f564ae0dd539f72f2e17  rows=616  pass=True
- data/processed/xauusd_timeframes/BID_2023-01_H4.csv  2f7a63df7284502128c6afcd55ef57a038f7f38ac61a9d6e3348343f0efd38c9  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2023-01_D1.csv  f1a03cc317f156dc4f04974420994c965cce6d83365450aaa5d27af6962ff1d3  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2023-01_W1.csv  d8765f177f0b7a69302d76d92cf049e6aec3abf3a661cfda139b1963f6efb690  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-01_M5.csv  9a874a295dc692a97aecae632b3802502b74fad1bd0750c3c8d410ac8ce9f552  rows=7392  pass=True
- data/processed/xauusd_timeframes/ASK_2023-01_M15.csv  8a7392f3a9f8176f8cefc7271421b3312d1cf89dd395378a6b6d71bc0f1bdf64  rows=2464  pass=True
- data/processed/xauusd_timeframes/ASK_2023-01_H1.csv  be42af76326a62d4cdc0a0b700dec337e1cafed1e15f9d1f2b37921fc560545e  rows=616  pass=True
- data/processed/xauusd_timeframes/ASK_2023-01_H4.csv  13213cee43e6ff34ba111cc5ef9b0817f6e96fc01f08aa5f958e120cc2103a43  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2023-01_D1.csv  bc3c7955abbeecaf4900b4866280405ed7f39a4d4de947ccec16687c0d674431  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2023-01_W1.csv  d0fb2efde77cfa8d5d207bc597c0b0f90edd82503c2337abb7248b9f39ef390e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-02_M5.csv  34ac9f55856e97e72f3c7de094526fcb404db3b647a36ef3176524ee18495e86  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2023-02_M15.csv  bc292d1fb0d3e6c04da64b1c43fd03841159710ae78e1506c66d4f173b965bfe  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2023-02_H1.csv  b52b5a11a828e9bc259445734086ffebc314d547b74979f76c27070933bd98a9  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2023-02_H4.csv  6780778a3b26f99ebb7e2485260dca52a1ad62d206d361d2bf3f818f0fd5d928  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2023-02_D1.csv  a3c8fc2e76fcd09b2130294b3d527f2d08dea78eb434c6fee7096c05cdb11747  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2023-02_W1.csv  23519a6c667282994b023dbe36dedbd5fcd0497cd5ef6ea56dc1475104b707fc  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-02_M5.csv  eff7ef875ee92ba948e3efe716a451326c550a9872adf4f418955a742e4d7ea1  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2023-02_M15.csv  defde933770c9c77c98c7e50812afa3f4e4831f5f341f98c64b89c9c39b50d48  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2023-02_H1.csv  3c6e8d5558f03af74b8b4ab3ee4ecd47c3a5cf0068cdc49d6b4b9de23a25c84a  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2023-02_H4.csv  cc37d34e33292111af27c0571e56e23cbf22d65dd5d168f0537121affd7fa6c9  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2023-02_D1.csv  b245b445c9810f0a39a68b989f2b6605f9b0afedb1c6d03fc4d2e74aab503ba8  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2023-02_W1.csv  5e073f2ed41b2c864c25329d9783e2a7deefc318cde4bbf06f20d57116665e5d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-03_M5.csv  11281e75777757b155c1e610c4ff56490ced09b0ac759b65e81b601a8c05d3b9  rows=7620  pass=True
- data/processed/xauusd_timeframes/BID_2023-03_M15.csv  12888f75f40cfe957a7a4c25e97a9e943aa58dd5b77d352012fe757a3a62fc60  rows=2540  pass=True
- data/processed/xauusd_timeframes/BID_2023-03_H1.csv  f705118b811a13bb5f3ba86590435420c9cd5bc73220d95041d3367e13205512  rows=635  pass=True
- data/processed/xauusd_timeframes/BID_2023-03_H4.csv  1efa6553f9b0885781a425bdc05e75d579363474760cc427e017620ebbb1e66b  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2023-03_D1.csv  16a553d92cd7ede387d9ac942c08e0b51ab0e428a12d826b2e95cfb0831357a1  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2023-03_W1.csv  d24ea50afb5d6da52cf25a158e387aa2eebca6f9e5e34528d9b53f3f5fb7cdbc  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-03_M5.csv  a271a55cb9dcd6c55b7b0ac67fd49590271ea212d01a49661bc569d8e95dfaef  rows=7620  pass=True
- data/processed/xauusd_timeframes/ASK_2023-03_M15.csv  e9a8e561a549fc7a1912f8bbc56e26526f6abe7cc073a9b6d095387321e10ae7  rows=2540  pass=True
- data/processed/xauusd_timeframes/ASK_2023-03_H1.csv  f4dc7829bb00953d6cebc8e82d1b988fa123c15db9d4efe162b6b1dd96e9183b  rows=635  pass=True
- data/processed/xauusd_timeframes/ASK_2023-03_H4.csv  3e523bc4ae21b667163b960851b98856495c41183e3f155ea460eec606d34ecd  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2023-03_D1.csv  1e385366e18e568d12d72d68621b8b2d631fcd8a37c1cffeacbdda10e3976bed  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2023-03_W1.csv  0b3cf594cec036f55a72dab46a045b1dc3deaf037f2930dd2a3b3c029dadd23f  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-04_M5.csv  a282b58e87d567ba1b10c608cbc1ffd85a849c04ddded05321f02a0208f9bb1c  rows=6768  pass=True
- data/processed/xauusd_timeframes/BID_2023-04_M15.csv  fa2d3388f1c89d843e653706667fa84b3618497034a98020983252f6e0a33af7  rows=2256  pass=True
- data/processed/xauusd_timeframes/BID_2023-04_H1.csv  037cce962e85dff4adec65d5a8c55aa293bc18fd959050ee57c82d031a297dea  rows=564  pass=True
- data/processed/xauusd_timeframes/BID_2023-04_H4.csv  50e68e8f771cb624821845a8a5ff16127f1e275d7a243bc993164f32df969737  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2023-04_D1.csv  d00317c5339a78d0deec80effdbfcf0add711a40ef9f3626bf059a3e49a82ca9  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2023-04_W1.csv  4991072cfc4bf981ae1bd6f051479759e0370b55d69507ab8a94d4ddfd790a6b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-04_M5.csv  ee1d7fc947a7e149e0cfb3a2900f83a77f9da2a4b561b55a81821fcc0624c775  rows=6768  pass=True
- data/processed/xauusd_timeframes/ASK_2023-04_M15.csv  1e175bc60de325fc512b585f07739d1389dce5579a0500626badccb98e2aefcf  rows=2256  pass=True
- data/processed/xauusd_timeframes/ASK_2023-04_H1.csv  bdef6f7d808622e3081561ecf0e33446d5fcdb559b487ac422362961459215a5  rows=564  pass=True
- data/processed/xauusd_timeframes/ASK_2023-04_H4.csv  8b60bee03db77e6d94bbffa95761bfc5712faa8ea024c7228014a0c588ac65b4  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2023-04_D1.csv  ebd9e6a0a0a546517d696e58f6ab5d5ea72255e1d6e5cbc6ab9b2e4245129953  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2023-04_W1.csv  7de4c62f524421c9f947d683c57070926e50965ca82464d1b40aeaaee2a8ac15  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-05_M5.csv  a12625be40512da60ffb8116611e4185e1cc68ff7bbe08dc0b2aa452d649708b  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2023-05_M15.csv  ae8f10f3d82b1f3a6372610ae1d2be3802d46bada5968b62173a023dec9611a4  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2023-05_H1.csv  a9633e32bb6158016e4b1f855b692ca09dafad1f1aa6d4f9d6869f2247e3f9c9  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2023-05_H4.csv  cf4779abe6254632342132c349043c67c739bdba914b945be4951e05f05c0109  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2023-05_D1.csv  5dd2c935a5696e07e3c638af86566fc9e6607f424757864587fa9ad6557c940d  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2023-05_W1.csv  9ef26f0b27c748e738ea29553f1058633a2c0ca578ea521f574cb7502df9e218  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-05_M5.csv  d7fd3bc0b2d76d718072f73f2157862145b096af48868aea16795f6b67ee653c  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2023-05_M15.csv  30f78024d9aec80096c9e9ab868476ddecca3077165496e6230715282090f4b1  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2023-05_H1.csv  6fb24dc56ec07875ee588bbcb7281990c50e60157c3d2539ab5a5199c5d1e9b7  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2023-05_H4.csv  bfbedbe65113b9a2bf31a818b87ca4a970918eace4ad7a66bacdd809f88e1320  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2023-05_D1.csv  6d7ca5fb38cc8845a8abaf4fe4f5d545c93fe2e047ff0d0413ac76d23751a7c0  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2023-05_W1.csv  61ee8239b25d7566d1e2777e0115caf6c6df923680bd9c3fe4698e358e1a9a55  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-06_M5.csv  cb909963d1177df9e8bde34a01de9f47cff09fc6a3be2d0eb04f40d6bbfae77f  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2023-06_M15.csv  17d0d43d8e874fa1edee6259571da2588fc1ce3902ada748a7ada59eeabde449  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2023-06_H1.csv  772937fd3cb55a311111d8ec76e5045094c970456b5cffd5de4e4ba0808820c1  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2023-06_H4.csv  0a982909b54f73e07018322130a50c1910d67ca27b2a322671fbbfbdfeae3817  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2023-06_D1.csv  2f9cb8d51d336efe6714935f8d6fb2f923b690619b3f31f4ff94f06df95795de  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2023-06_W1.csv  ae37d9f32aa6bff34d020180c6d580c141cfaff06071c0675f84cce69864a43f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-06_M5.csv  f3a43703535898991d1e9fea98033894b9a1913f1608f5120290c7b9752fddb3  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2023-06_M15.csv  a39822c18832a26ac819a12b5ef7abef1ed59ee93b9000d0757f5effd2287b68  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2023-06_H1.csv  f605cad6eff577fdcf1401e254b19bea0d34492e386906c29134366b53f01993  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2023-06_H4.csv  70e45c52fa9b96d9ac7af285b3061cb34c6e51980ee8514b86664d5d88f9f3eb  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2023-06_D1.csv  5bcbfca063d7624b0d969fef17b0ef629c4caecdfe1b3940c6198d3490012028  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2023-06_W1.csv  783c63f9a9d875e798311a3444d442c68536a00083d094a2d48bc0b5f34a6a00  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-07_M5.csv  b202dd9d307ed67ba5b37ad510de057346049fac5e3725fff6d8973694c73ac1  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2023-07_M15.csv  158ed72b91c4f9ea4377cdb7e39d90593470d4e3174e14cd69dd50b996dd61a8  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2023-07_H1.csv  c63eafc02c2666caab881a47ce6f150b38fc9e93354978149672ca936bbe5238  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2023-07_H4.csv  2c4bbace3eabeacf11dc4a925e8622d9f2cb6b4e18510150204f036efb275af5  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2023-07_D1.csv  8d14460af1c2a36e517dcd41a89e6569a99672d3a70b951d1abf0e0b5e023393  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2023-07_W1.csv  270eaa18240c8d0827f75b66d3de43082764a3e05052af8ad57c78861667ae57  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2023-07_M5.csv  9a3f81b46975f68aaa3b636c09d576dced31edc1795c52b6cb448893e376bee7  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2023-07_M15.csv  0eec493276443c64f9b29bdce4350d658fc9468033e06fa7f4353d0f9f6db01f  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2023-07_H1.csv  6562da54d6b1d7e9398738aff78cbaf63fc0f95554bea5ae2bc3f8d1de036e87  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2023-07_H4.csv  ad480c05c50f215da8518d98cd1739f7d01fbc6cf568d224caee6bf709680b59  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2023-07_D1.csv  3459cc282b5869d7bcabd398cb00358d1a0901d56831d1baf1a9efb5784ef4eb  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2023-07_W1.csv  ffb026a02927fcf65d417aee2e4d569c82b925bd45f83ab29f34114aacab75a5  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2023-08_M5.csv  7ea50a498dd5c462b9fef29bae71ceeff8a2a3f80e05931213441069c987c286  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2023-08_M15.csv  9a2841758c26707ea2c7d66b5588a85d02f5daeffa00e2ab81adf601bad00305  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2023-08_H1.csv  1fdff5d171d276fe25f95c4bf7cfc9eac21257ac88c6daf4a282238caa8e3e08  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2023-08_H4.csv  573ad0f3b3cbd9aa2d2a6ca477103dc67ee285e29d0fbe0e88bc66ab98c707f7  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2023-08_D1.csv  17b9759432fa6b9f157ea361d9f11f06f87d4bb524c0cd14ae34de318af03e36  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2023-08_W1.csv  b1535d498d8a688ddd7ff55481adb154c12d34e627bde92f1a8e04fd375233af  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-08_M5.csv  9f825a945fb0a6c66d7a1ec6221f11ecec1b02b3e04dc405c43f6c2cabb3ea67  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2023-08_M15.csv  bc613a9fe7d089aaabf5a07f9d55120b5437fc1af51368a03940ba9cd9a217c0  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2023-08_H1.csv  a48bd2a44c6aea9f9ad835dd2d1b0d3a4188329794d654464bffa776d1f9047c  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2023-08_H4.csv  b5744d4d2224d351ec4edd44a0e127d501c3176167820ec6f4d88869b09bcd5d  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2023-08_D1.csv  35edfdc4a39d8f83c73f7577a626e81b708a041303bd8c69d9dd39a1d57176a9  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2023-08_W1.csv  c66938cbaaa4d56f3ad265d35cb0fb7575603bb3ad1a0bbcb15328d4507dc285  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-09_M5.csv  09237fde8b1eb8545c634c48e49090917842992214fa91fba86b076c22db7436  rows=7020  pass=True
- data/processed/xauusd_timeframes/BID_2023-09_M15.csv  0714a5f4e95172eaaa80bcecfb017a4d212113cea10d7558db2205bc959730bf  rows=2340  pass=True
- data/processed/xauusd_timeframes/BID_2023-09_H1.csv  046a9a0b0b192923530be0e0d52ce4854ee03de02fe4d0f91ce47256b48b4252  rows=585  pass=True
- data/processed/xauusd_timeframes/BID_2023-09_H4.csv  c0f1a2a1fd7a809122c7a1ef75525909abff0ccf184987b5b784bc7c8cd75d14  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2023-09_D1.csv  f78fe14a4a84168d51f8c7015cc353a5c0d7b8ff8b553b917a471eb8d1d8a504  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2023-09_W1.csv  1c8bb4d5bbac265b05240849556c836aabbf09b29f41637931dafd95467c33e2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-09_M5.csv  02d5e7d160cf7a6aef4111715cf5fd8c693a8e54b745fe8ad02a8f333ead0cc3  rows=7020  pass=True
- data/processed/xauusd_timeframes/ASK_2023-09_M15.csv  6bcb3ca2a37d887c84aed9939335048ce92e4ebeaa6dc50c6e6677410e76a8c4  rows=2340  pass=True
- data/processed/xauusd_timeframes/ASK_2023-09_H1.csv  7f2da7d35bb07e7040aab03e1ab0cbf27977dd519d1a2c284d6f87cca02c4197  rows=585  pass=True
- data/processed/xauusd_timeframes/ASK_2023-09_H4.csv  8c89be898eb06f8cd9c0640fe3b904676b0286485733af647acf3060364db0c0  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2023-09_D1.csv  5d72d415a3300209f3e5475a2d4b99c42c37af1c313afe18ea0c527aeffaf0a9  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2023-09_W1.csv  91899bb7f6ef531f1f27706aefa9e6eb525bc47ee56d2a56f97697a119488952  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-10_M5.csv  c1015c39d6bd65c1aa8f147a82efa247f73b6210d9f2e9c6d77314b8459bac1a  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2023-10_M15.csv  a920d39ec316bb41a98a1c4623504a9d62a4a8541b267a8a6e3b21842190e76d  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2023-10_H1.csv  393a6ee16a0d9efe4724fcafbbfbf44619ec79176671e1218c8b3095ed3f2d01  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2023-10_H4.csv  0afc589ccc27e457ad8c93d57430b003fd0ee872e2cd6527db1765a8c632f108  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2023-10_D1.csv  cc5e2f5897618b4abe91db178daad9b03f41d67b9192536a2dc5f97e6296510f  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2023-10_W1.csv  2aecfe57a3e1fb9c524184669351c2b02c899080d8f6b319a663ecb161a6bde0  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2023-10_M5.csv  0d6a169d900a6ee2266f1fbd3d443438611baefbe65d7ad798eecd182e3cff56  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2023-10_M15.csv  2cd5aa3545ca24e99d2e9c597dd7dde9ab096d25626d5fbf3f53a8598917ef87  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2023-10_H1.csv  187015bfd733cf4a2701dd6e0e6a3c31dfd0ce3861f65c457c84f9d14bdbd27b  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2023-10_H4.csv  106ed0b36aab0557e4eba2aa45fd0205e49b1c86b888908ecae706c01a997a9a  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2023-10_D1.csv  b5a1cceed0b1b492ede4a477130bdd32b3231fe9d439a98ed0447554b91830d1  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2023-10_W1.csv  80fa7bc6594edaaf0477ad6c69ad94b87e400d84e32c5cc76dc87eb0a1ada56c  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2023-11_M5.csv  bd6b80f739b1d2511ded54ea73dc3dfdad83cc25013636d9a8fcebf125ee9875  rows=7329  pass=True
- data/processed/xauusd_timeframes/BID_2023-11_M15.csv  a84547807d5195b6c9dd09520132394f76849cd33d92a20590ee67b0022d052c  rows=2443  pass=True
- data/processed/xauusd_timeframes/BID_2023-11_H1.csv  8786de612bdb23e30fa2db923da95eea15eb498da82c0fcb651130bdb45742ae  rows=611  pass=True
- data/processed/xauusd_timeframes/BID_2023-11_H4.csv  aecadea0728e641fd3951508f8dc4239d6739337d7c83abfd16d826e3f0c2ab0  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2023-11_D1.csv  49a68130f5461f974199e5de3ce0fc2a160b8340ad5c47334bcb11a916c8ef26  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2023-11_W1.csv  ed10981d1c67dab303773ae8bebe94e5f97f3a7652dff930c2803f87587c7b56  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-11_M5.csv  c804bbc57b5018cb1dfd6089a6f2d744e021969c19cacdd28c4e1bd4df6f32ca  rows=7329  pass=True
- data/processed/xauusd_timeframes/ASK_2023-11_M15.csv  43929a36784d9642a9a7cb6a96d5c91d72798d3ca418a994a9cc6493a088c0d7  rows=2443  pass=True
- data/processed/xauusd_timeframes/ASK_2023-11_H1.csv  284353e5d55f1015aa2eb0de33957584348bb36106ba5519b38bd52a896e4f56  rows=611  pass=True
- data/processed/xauusd_timeframes/ASK_2023-11_H4.csv  08019219152cada42f5e769e5a8958690a414f8b862972b9bb65dc2978072781  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2023-11_D1.csv  6742c4ba85ac8a6421804353bc427a4ef88e711b9301409a556d13cfdf91e8de  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2023-11_W1.csv  38951057b8b94c28e7da503c69fbf7540cf558f8186563b3e74d96f2c7657cc3  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2023-12_M5.csv  761bbffa0c64484c23e2d72da4635ff47059b8d7e2a897c3e352bf8c9d4c5e00  rows=6792  pass=True
- data/processed/xauusd_timeframes/BID_2023-12_M15.csv  c35e1cd9e0a76ce542c79418f5dea1e58403c39338414c52c05b581c5c26e82e  rows=2264  pass=True
- data/processed/xauusd_timeframes/BID_2023-12_H1.csv  358b95137960e6ee8be31238150eca1923e6023b917a15176b63156a6839274a  rows=566  pass=True
- data/processed/xauusd_timeframes/BID_2023-12_H4.csv  d97e5f39bd0ebaf99b781454148a4e0071e7907835416989004483c7d263b30e  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2023-12_D1.csv  63f0600135324e2db672d6f8ad6ce0ccd8263f44d83dc6acb0a7303f4bca4157  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2023-12_W1.csv  177d83ed8fab74fac457fa403d7a1207114084998156bcbeb14f5792cb0978c3  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2023-12_M5.csv  37c4fb11a6d207255a0165bd4fdb05bedc6acb573fc646ee83a292540d235347  rows=6792  pass=True
- data/processed/xauusd_timeframes/ASK_2023-12_M15.csv  259be21e03a772042e058396c73e5270a99898508f1d6f97cb6389e3200ac1db  rows=2264  pass=True
- data/processed/xauusd_timeframes/ASK_2023-12_H1.csv  08c1f179d297dca377d397c53ccb37b360a99a7b90bdab30986fece0e51d24ff  rows=566  pass=True
- data/processed/xauusd_timeframes/ASK_2023-12_H4.csv  950efb78776a5ed7872e22f65619e4cdb04939299a6d4b592284b1fda0efeecc  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2023-12_D1.csv  f1d62fdfa100e486704d35372d7cf87ff9cb182ef682e6cf66627f18dd97b01b  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2023-12_W1.csv  d7a7653327734dd46d869f844c40ce54eba6c50c27aeb4bf2a7e683b8ad5ba2e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-01_M5.csv  6410720bd5bbf35b0e46d0f225742b5d05ff84037cae913a163cfe16f57a3681  rows=7680  pass=True
- data/processed/xauusd_timeframes/BID_2024-01_M15.csv  cecef4b9e7022b50aca4892832d5fe25dda39fa4e3d9028fa93a0f77baa670d1  rows=2560  pass=True
- data/processed/xauusd_timeframes/BID_2024-01_H1.csv  44a646a0202798bc26a49ac78425a6275eff3bc0104daacf4334bd3762343dfa  rows=640  pass=True
- data/processed/xauusd_timeframes/BID_2024-01_H4.csv  ce93d483aa11d9c5c0a7429c9805b5bc878db42c05aafdd838721e6f0d0cc85b  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2024-01_D1.csv  089fdb833520c6d044bc9984ef1cca9d4a36c613fae5a46423595ce8a64137cc  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2024-01_W1.csv  2145f9f861ce0f56fe9db53f35f9cbb965589f031f489880024e869bcf249358  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-01_M5.csv  753e6fc08bb3b8097894c30fa41189f8e3f23313d398dd53087e4aec1f387da4  rows=7680  pass=True
- data/processed/xauusd_timeframes/ASK_2024-01_M15.csv  b76f4a42ee7a17e5ada3738dc49d8637bbd3489b849bd7455d4218698228d19b  rows=2560  pass=True
- data/processed/xauusd_timeframes/ASK_2024-01_H1.csv  329ab2f2cc732920e458e9680dee926f9cea9815dfe378df1065221f0a0b52c5  rows=640  pass=True
- data/processed/xauusd_timeframes/ASK_2024-01_H4.csv  9d7323b986d88b66bf3d06a0ba239ff964e9ac9d6babb4be5a856d06a99f712f  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2024-01_D1.csv  b7540666bbbed24c4d40af55d9eef3afa6a23c17acbfa64f6a41e7e71020a985  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2024-01_W1.csv  0177e86fc1bf5325699f62995d34f926ffec3dc2b38fc726d2c74bcf18e3d9a4  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-02_M5.csv  f95cbe585a0aeda2a2ccc4014b3468923e5fd47de5c1f4c9f0649b6e051eb717  rows=7104  pass=True
- data/processed/xauusd_timeframes/BID_2024-02_M15.csv  7008c5df5fae92f76afa77dc01d16fee1c9cdeac44bc91fd3aa5544b54e36615  rows=2368  pass=True
- data/processed/xauusd_timeframes/BID_2024-02_H1.csv  6fedfe022d23b1a540d16f69bb0b2f8dd3e07f57cf7222eb3b6b0c93b480a5af  rows=592  pass=True
- data/processed/xauusd_timeframes/BID_2024-02_H4.csv  b3939ec44182b26ba560f4e3e6944813e110f8219af4b8945941830a38cb7409  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2024-02_D1.csv  3006988641cbe27aea9a4c0a7a5f78baa22f42f91b349351ad45d872cc59fd5a  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2024-02_W1.csv  f27b3c0a5b138073a5cd83510c923d4a12d1f350f3598cac9433dcae304659ae  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-02_M5.csv  b902e655e15deced5a9842b63bdb1254b62b407e7940de3ffd657e68bf17d132  rows=7104  pass=True
- data/processed/xauusd_timeframes/ASK_2024-02_M15.csv  5d17ee9eae312b231f84fa4422ae575a92466c462d07ccc811265a67d53c9d0e  rows=2368  pass=True
- data/processed/xauusd_timeframes/ASK_2024-02_H1.csv  19193b0f12f4995d9835fa8dceea69c31a49b73f68095d72d5dd71906ba51248  rows=592  pass=True
- data/processed/xauusd_timeframes/ASK_2024-02_H4.csv  44af783edb7566857a7feb76e3610cce6b750a690f13d00a51c099f24eee18d9  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2024-02_D1.csv  bf0ed80a3db4a6928b9bf03d4182fedf6dbaaaafed2f53b03d6d28a80228ba62  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2024-02_W1.csv  b59ab08ae563f046fa57bbb60d2ccb9d2c11e27b4789f851885e04006443cb6e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-03_M5.csv  ab06acc4b0d4e2ba7997c125f7197aeb8aff439b9d2e1f205a8f5a7fe613cd19  rows=7044  pass=True
- data/processed/xauusd_timeframes/BID_2024-03_M15.csv  ce546464d778476ba7d5891ecf8be18b7c1cc2516896285e364760300962fac0  rows=2348  pass=True
- data/processed/xauusd_timeframes/BID_2024-03_H1.csv  1b3cb4771b5f2d16cb96b4ba42eca1759ee376fb50276b0ce64d9c347b153d00  rows=587  pass=True
- data/processed/xauusd_timeframes/BID_2024-03_H4.csv  ea325ae9bdbec48ce9b0247a73ecff8b77d55aa7b4af7c58e18036d8cd2dfed5  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2024-03_D1.csv  5fba66b62d394dcbe08bd77193d577b96153b8eae19e16d819e2f7151c55dee6  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2024-03_W1.csv  80b73c820f3799cb23775f2da11f84dc093b8db5f57fc57d868be8ed3163f68e  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-03_M5.csv  56911e3fca465a0792efc17c36681922926e72c93b632c6a1ec687b12e2e34ac  rows=7044  pass=True
- data/processed/xauusd_timeframes/ASK_2024-03_M15.csv  9612e4fc5e8d39b4d0716fcb7faa39bf74bafcc3844eef6cc8496e82515ca510  rows=2348  pass=True
- data/processed/xauusd_timeframes/ASK_2024-03_H1.csv  85eb4cf22f792ccd5c7956bcad4a08b7de3bdbe412baa063a9e62d3f0a9a49b9  rows=587  pass=True
- data/processed/xauusd_timeframes/ASK_2024-03_H4.csv  aee62ca4cc8a16d4745d0a268f3fb45d0014334a2324b4cb43cd6952a3249e24  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2024-03_D1.csv  252c10c2018b6951d2e13b5a1d9a013ac1d3f5691e27a0318b8a3c54348bdb28  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2024-03_W1.csv  8987d5390330c5aa7876b58911187edd4e5d329233f2f603f06281cc6a3850fe  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-04_M5.csv  abf061d28de8e7dd5afe1b5f56ee8907e31b1dcbfae6d16dfca0947365eb12d0  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2024-04_M15.csv  51fad61a498730bdcb106eae0a8a72806246fe18fd76f7706a570a56dec2c042  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2024-04_H1.csv  72aa4f807c47fc3739b936f5e617441e40b9385971a08e1ea256f0504766699c  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2024-04_H4.csv  9d5f9523e8e55bcf76fa80a6e56db8feedc86a5ca1b21d39deae29816ccdb633  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2024-04_D1.csv  203f09dff58b8068797e9a046979de70608162d277f0182a8da29ce20b8646ff  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2024-04_W1.csv  fa927292af6b4eced5828d7443a85da117af29a19cc80081a00bc99ef0d66059  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-04_M5.csv  24e8e4cdd028b4c5375777c5b06781048c8423a8ba3790252601d4efcfb28e03  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2024-04_M15.csv  19316eba007e1d75c0059e8a3a5ed4c1da904f7de1bcd6d7b70150b93f0fcc62  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2024-04_H1.csv  a5021d3c9e187bcc11c16499666048a77a0300d650ec0c80119e892b7c0a71b9  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2024-04_H4.csv  245d4426e76285be9126110a40345f335e4dd1a6fd1f3379971edbfdcfd19078  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2024-04_D1.csv  d8d72a3d0aa54bd98b90cc1f70428c6960e0939f1cf1467ffadde7857ef222b1  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2024-04_W1.csv  6fb42a98c99198335bad2e6a8b86396e35d67ded8e16be66001ceba6f8275409  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-05_M5.csv  74a7857a77a8a1e4674fc2cc7beb11e082b8ad307d28abbe95dd18de147c5745  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2024-05_M15.csv  0bb6c4ab21587103521af62212e72cd96810f6aea412bc3ba1193f47d464e931  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2024-05_H1.csv  d0c6d35aaf476b9298e104f0bb1b88c9143ebdcf6087faf3a2ff90e98d5a2e5c  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2024-05_H4.csv  2a288978c1b8a326a5959e8ecf6a07b53c3c6ab57b6264a058dda9ea5e3518bb  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2024-05_D1.csv  fdc8a00980f004e94c636366ea798099d0df8644c6ca8272d193d2945a6a1270  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2024-05_W1.csv  7f8746f9b2567e61f802bfc2d609b580125006a57e4611e91f4da45b187562fd  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-05_M5.csv  2d2f64493ebc34951dce6c4056debbf13848eef0f2c790df772b841e567d21ef  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2024-05_M15.csv  73c04c9033882a199b30ab0553ac2e4740db5634e1953278a5d9e8a0e065afff  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2024-05_H1.csv  349179c3d9cb5f3ef02aa6bbfbeaceaca4baf271ec410b5f613f9fa81ad03361  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2024-05_H4.csv  dcbcd12dbd8784286a9e5c6214172f8eb5ccdd43cf99fb4141e5e80ddc555b67  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2024-05_D1.csv  3bf8bf18cb74b3e21ba3bc0dbfe7abd3e4510cfeb44cfa9b2304ee92108e40d5  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2024-05_W1.csv  d029f50ecedf8846224f32e278591b1c5f0a05949bfd33c0245f90a34ae0e053  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-06_M5.csv  a058c0a78611d644a13f427091dafdb4930987272bfff99ecc953370e7dbeb63  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2024-06_M15.csv  8efa2b3443d568133f703c7706b819f02d4a6d12075285154cc6a085bd52d169  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2024-06_H1.csv  8e22df9a0c134532744684c4ad18a47072d53a3e0294bdda2cbb35d3ba3fc889  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2024-06_H4.csv  1f038fe40d619e9a0177b00968022f7b5d96077dd84abcf744a043b56e3d76ff  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2024-06_D1.csv  38947eb1fd411b0c5a4a466b4fa351c23c52c7473e4829d3d34323bb95367a16  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2024-06_W1.csv  9ef6c09af947b91235cf323485c4acb0f0c3af1dad69f632d7182f2b255eead5  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-06_M5.csv  a504d406c27a28e04f760cc16e66b3c839d94f11536465b49213d58eb3197d85  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2024-06_M15.csv  4757b4f3e1a07c9c40532f36ef530b694d10de47c4eb60aec8abb8a0dd4b0fb4  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2024-06_H1.csv  dda6b2e6d2a4f066d86949e97bf140b5f243751906e49012bf5f03368fd7dcaf  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2024-06_H4.csv  3333cce3f903da6bc3f9040267db24b659090206d734477b17a3818ef30e4e59  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2024-06_D1.csv  0646a1e93ecf574cc6dd6f47722b25ae00af2c47f0dcaf0b4f8e2a8ff28823a7  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2024-06_W1.csv  f763dd516c1fc0d0e54d4468f6dfe29f7258437b1bd12b013abc08ec01010899  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-07_M5.csv  9b5f5f95c76116b51c256b5d74c967097087da3eddf83467fff6487d70d80dfc  rows=7632  pass=True
- data/processed/xauusd_timeframes/BID_2024-07_M15.csv  9dfff27cf52b5203df7a1c99540869ca92f17895fced8bb20dcef956a4000ae1  rows=2544  pass=True
- data/processed/xauusd_timeframes/BID_2024-07_H1.csv  d7cc82364bf7baf75052834188f90f925b9d9b4576e5167b362ea7fb786064a1  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2024-07_H4.csv  93dc3b7f9603f29226c1004012c1dbfe462b0070ed298718265d43e90a3aeb22  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2024-07_D1.csv  ac4728f8ab9d39981f28484d0a3db68d6cf340ab0089007a80afa5f2637914b6  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2024-07_W1.csv  28108ae96efa1cd0a477aaabb49d3aaad9e96bdc8978e77aa74fe5d0bec0c6b4  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-07_M5.csv  c2064c48005bb30edbf0bd64c9086cce31e6adbf5aa2e0cd6a0cfe9fb2787ea7  rows=7632  pass=True
- data/processed/xauusd_timeframes/ASK_2024-07_M15.csv  84fdf7f57bdbe073848b67db2d58ab6d5d3141a6f6e513dd1a7dfe047dcf29e3  rows=2544  pass=True
- data/processed/xauusd_timeframes/ASK_2024-07_H1.csv  60b0a60377fe023881b4c5899a3297306c1b4e7367974fa06931fc7c382cb0c8  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2024-07_H4.csv  a1876b04a1d96f726f6d6bd8e9e2f343901723ffb56b2eef7f8506637980d3ab  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2024-07_D1.csv  ce21601b7d5ed6bfb4442f95acdd28dd5123b5b3ea9e896db8dc6bb24067c4a5  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2024-07_W1.csv  cc2ad27bad8216c0e93892482b18f4617c41564be27de051b318391acaffde7c  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-08_M5.csv  8553842b7b56a7580566f693280769e105ca31d603e8665d651728d04588e494  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2024-08_M15.csv  4bff2cc6385308d239cdaceb382f033b1948be8ef57267a09803232f10702ed9  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2024-08_H1.csv  3672854538854c517cd1d24e02682d2ba2240898b64f01bcfc240448250c20d3  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2024-08_H4.csv  bdadbfada37edc9717cad4f9707b6c104e08890166b4ba199c118c99d9c5239b  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2024-08_D1.csv  540fdc3f9471625cc7c2a99885a99aa1fd02379e1a03a0f41daf862fc8093f91  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2024-08_W1.csv  02ab93811bc65974872638b42abbd1ee0f43f47b33a5cd4cd88f3760075efc6b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-08_M5.csv  ecc107b22f1346ea0a47d082d590c15e79b54b678f33e7769e89ac2a9bd362af  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2024-08_M15.csv  2a89841c82ef5eed62054293b33ae769e145658bbaa0603dadeaacba23e3ee47  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2024-08_H1.csv  5056eea0ac03d870a061cf52d875830b306db64aba73a79c38af394b041e7981  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2024-08_H4.csv  0c85131ab5cf35250d54c76b6f9b2f7ffb8d5ca5402a8c01b44bf0169c301313  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2024-08_D1.csv  9ce55e83e521250e1876fb3480d36d80fc70288b8db4a4156fdaf6c136cf05df  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2024-08_W1.csv  d732e8915229eeedbfd9321d27e29ef1fceed1e80588c1eccc35565feeed25c3  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-09_M5.csv  2414e41c86b1d9d19dc01ff3837215527752be895b0d9943ce5f26fd5e85d5c4  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2024-09_M15.csv  974d16211b88d69f20d9290d847e9075497dd894be7bb6648d326426ac9b1f6d  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2024-09_H1.csv  2891c493e677d733a11f356e2bd9601fe7ff88a15594dc55a7c28602d4b20ce1  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2024-09_H4.csv  85993944956442c3d2b83b788c5d264a63968a3a7dadbf1bf34a55b1a05f37f7  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2024-09_D1.csv  41650e9c71e57ebb31873fb2a7f5c1a73adc896736f0309db6d4397eb7c8daf1  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2024-09_W1.csv  0e8ea064138e000af5f16054f95868c1a01b5e42493ff1250464be2c15586c1b  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2024-09_M5.csv  355603f1f83e549a61fbb7565e4ea5082e7d097cbb2cb5672a015b95b42ad288  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2024-09_M15.csv  73fd0f9c6c7e114c4d84dfb7797938f9a737dc4c5f2af1efbd0a5f6f49e69256  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2024-09_H1.csv  5f51dc77809e47a6852d4b8f9e86b1ccd7883734c5f04948bb07f84a241411e1  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2024-09_H4.csv  342b1a86afb65ca6a168c142f6d54141bddba573966750b387909324f456139d  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2024-09_D1.csv  64f28eab049cf4bddc10c451f645d8ef7e29b845d578c128b75eeec9d82dc16c  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2024-09_W1.csv  2a6618aba32d5d8b0d5e29f84f50be10d753a4845311c767d1ab43d6a4b02e67  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2024-10_M5.csv  b72dcd9ad9277abbacbd3d516dbc0115b19ed44fde85327142a6b6a9994dcf6b  rows=7622  pass=True
- data/processed/xauusd_timeframes/BID_2024-10_M15.csv  0e8dc2bf66ead9003fe2bb5b51591a946774c4e473a7d005e1291dfe85acafc5  rows=2541  pass=True
- data/processed/xauusd_timeframes/BID_2024-10_H1.csv  3b33f2da0296323ad97dafa557f8eeabef706cc31f9cdf0545a5c3828063cfbc  rows=636  pass=True
- data/processed/xauusd_timeframes/BID_2024-10_H4.csv  2ae344efa9463572b796b98251047c2562e9aa2bc9f2280c897c175025f1ebe5  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2024-10_D1.csv  14101a14c067eb6a98b3c5ebd13c66715566e8b2b7f5382c95b68fd99e53b7ca  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2024-10_W1.csv  4cddd9df5c24657ca6b0e45d5031a19275d24949fc079050d071f7b60d49cd16  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-10_M5.csv  1bd1703934c4236c8755102d8d11569c97e69cc024fb27362aa2072ab27d8835  rows=7622  pass=True
- data/processed/xauusd_timeframes/ASK_2024-10_M15.csv  cbc1bbd028e211c68cb844d53538edf94b512a6b995894dfc587e8d3b752631d  rows=2541  pass=True
- data/processed/xauusd_timeframes/ASK_2024-10_H1.csv  afb46db1cdce3aa73353acb9a929529cdae986f6b71672e3aa3b92c771e263ac  rows=636  pass=True
- data/processed/xauusd_timeframes/ASK_2024-10_H4.csv  2a919a45831742ed354cbe7e6db7c41fbc0166603296997313064399c79dc5f5  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2024-10_D1.csv  a122dfdbfa56932901f1936432684282fd1ac80633a395110c0f4b0460385769  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2024-10_W1.csv  777e56423a34508940d804a3421768f05d8c47ff7c235249d780b8020e462323  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-11_M5.csv  a3ef43388e732171f73bef130f37b556ddab8a8ff0af3f73e24274b93a3de7e0  rows=7041  pass=True
- data/processed/xauusd_timeframes/BID_2024-11_M15.csv  00abace22f427a73a0273e7b13c75aa03c8c6c5c205fe108d8bca4f966c1c000  rows=2347  pass=True
- data/processed/xauusd_timeframes/BID_2024-11_H1.csv  dfa43547cb8b842ba7ef8edab2b3f709a9dc12aa5fc313858bf9ea8243f20a9f  rows=587  pass=True
- data/processed/xauusd_timeframes/BID_2024-11_H4.csv  9ee7139746f0f3fe70a475ba0a6573f01182f032423a95a47164e1adc5a99a66  rows=149  pass=True
- data/processed/xauusd_timeframes/BID_2024-11_D1.csv  5fad80e9fd6e658191ba11e78bb942e529125561bb565a5b258d1aaaac2379dc  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2024-11_W1.csv  3108a7ae80bc2b29b67c73cd51c8365ce9c7a36fe7913017178c3b1a32f3fd1d  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2024-11_M5.csv  8291beee569261e8c2c529350679cab0c671dd05319a098794dd429647516e2f  rows=7041  pass=True
- data/processed/xauusd_timeframes/ASK_2024-11_M15.csv  2df46ef5a087a12eb9ffeeba71ed7162548d68dce112ace00369bf36dc64fe44  rows=2347  pass=True
- data/processed/xauusd_timeframes/ASK_2024-11_H1.csv  166430ebada7337c557c6bbd79daa92d1540462cee8e797f6eb715aee6a8864c  rows=587  pass=True
- data/processed/xauusd_timeframes/ASK_2024-11_H4.csv  fb3b1c398346dc8f0208153152a77a82610d2560e618a41ab2afe5e25681ca51  rows=149  pass=True
- data/processed/xauusd_timeframes/ASK_2024-11_D1.csv  fabfc36a6b107b37539d955818862903ef613cfefe8105f1eeb7962885aa9402  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2024-11_W1.csv  a2f6ca8b631d793d60118ae97cc06d109f62b504be30d262806229362170af1d  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2024-12_M5.csv  1301e1fe3d5e0d610e485b5d7b143ccaf38d402fea6865500be5593a1442e365  rows=7593  pass=True
- data/processed/xauusd_timeframes/BID_2024-12_M15.csv  d7dfcdf64806ee696920d1d6a50794f3be5483f480ebf570ff87289070fb7d37  rows=2531  pass=True
- data/processed/xauusd_timeframes/BID_2024-12_H1.csv  f2b9e2116fb84c96731cba06aa7f91286e9b479ccce855a04d7a0cf35a4971ba  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2024-12_H4.csv  279f105d1669b483882ff3294b9196e372b91122f7482221dd692285eb1ab61a  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2024-12_D1.csv  221d8ab4f07f7899d86f22986bffc6ed839d97f5c367ab6bdedc7785aade50e2  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2024-12_W1.csv  3546064dfa0840396a6f66a84ac16ce3a6f9dab66b817c2e35860eddf678f6e1  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2024-12_M5.csv  b63e126f871264d25b2b0563da857ad8df3e704eac0fae6e243b72fb72bb7199  rows=7593  pass=True
- data/processed/xauusd_timeframes/ASK_2024-12_M15.csv  96473c71998b323e6cc619b51b2ac47f60c6b42087cb6db7341df01bf0845d73  rows=2531  pass=True
- data/processed/xauusd_timeframes/ASK_2024-12_H1.csv  ed3ad8ff25ffe0b74473c6a39ff6aa61e083e8bbeec95a53fb505b7e105be462  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2024-12_H4.csv  0d3a39abc9b09349175b1fefee71b9348c2dba1cc1151a1c2cad1e9c0cef9a19  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2024-12_D1.csv  a2a1da6ec4a168d8c74130860bd131514b99c9d54b7fd54e856ff7debdedd4fd  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2024-12_W1.csv  77ee782733062f7e7877da39f0ea1e851f3151e4fd6163259e462682aed271aa  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2025-01_M5.csv  86583d2c28fda37c10cf428de63112b5b0b1f08d386f45d97048704a7531cc92  rows=7656  pass=True
- data/processed/xauusd_timeframes/BID_2025-01_M15.csv  efde207edb696a9bc6b340e7c5fd4cac20b0e9e1fb6f9dd8b7894537bf2bc0a2  rows=2552  pass=True
- data/processed/xauusd_timeframes/BID_2025-01_H1.csv  da2b4527683b97b98554a2c76002cea936aea18851eaa945804c4750c74d1c2d  rows=638  pass=True
- data/processed/xauusd_timeframes/BID_2025-01_H4.csv  dce9099a89f08126c4daca06323110fefd137267f8d9e302f4f990239543fc25  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2025-01_D1.csv  7beeeaf402592a4144a77dfb20e3c4b611dcd07e2be76850b5828d818c8eda80  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2025-01_W1.csv  eed124190f91fbb16421bbba2ab1193df3b24805458381687b0d1d3f4ab61322  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-01_M5.csv  110fd655418f7e26489b1d1a962458fdc1bdccb42fe94a401bdd6e3bd997724e  rows=7656  pass=True
- data/processed/xauusd_timeframes/ASK_2025-01_M15.csv  37b4f968af1add9df1eeb4812307ba925bfbdec6689b370dfd42988415478118  rows=2552  pass=True
- data/processed/xauusd_timeframes/ASK_2025-01_H1.csv  0ba869ef7596df187cdc60c3cc0316cb88c386b4584beb2dfe913679090e18d9  rows=638  pass=True
- data/processed/xauusd_timeframes/ASK_2025-01_H4.csv  56d902e646affec035d0f11c2bffa3664b42bf30bb52993e68b9f53e4b0e555e  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2025-01_D1.csv  5085f3435a29f095331bcc6711c040695e0792814268f9764e3c794b22fbfcba  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2025-01_W1.csv  8fb4ca81bd641d8259912c9f729acc515d69400924c4470a916e42ad658c4438  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-02_M5.csv  a4ff667522d60b2b99b48a28d376b04649f6c34a8aa818f1bcc282fef92f5f2e  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2025-02_M15.csv  ac9bc7eac2c4a526bc0eddbdcb33677c2f0bdeeda56199a06b7c78a74c10ecaf  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2025-02_H1.csv  1d189f5cdb4feab91e7304741a1b6c8e771b32e7b571e234d65686c25eb58e56  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2025-02_H4.csv  ef430b5ba19dbdd9e84e86b57ff9358ab2ab63b24a2fb518a48246f290a0c97e  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2025-02_D1.csv  fa90844d4892ed5be7eaff4f85ead80da7380b2935a9f3d2e998c5f012223c8c  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2025-02_W1.csv  8859e79d320b420ac6d4d38a6e38c9c89ccdd28a48f5055748c45020ac17bf18  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-02_M5.csv  dea835f7238df80a556ced47e65d817552087a39dd01adee7d9613c38561f503  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2025-02_M15.csv  c8e10810dfd783a198e6824ca4a94e30dc0f8a7154f4806068a9c143871b7ff1  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2025-02_H1.csv  9879bb0579e0ace42cca4a77fc78e179f66b945319df274a00cf9dc5e67a574a  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2025-02_H4.csv  2fedeebc7bb50386bc3490965f9844b22f72903521736c76819b10015e0db685  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2025-02_D1.csv  b6d9d1f53e1f40ec22bfcb6ce71fa3423a2d771824a32a01baec3f6a0bf61586  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2025-02_W1.csv  281e7f4a5a8dd6f7891a74cde07d53f250dbe92af32f73234366f05924f13fdd  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-03_M5.csv  3150e6df1cead5ff392a712b57c8a05921fabb89ebbb83e8dfe602754c497221  rows=7356  pass=True
- data/processed/xauusd_timeframes/BID_2025-03_M15.csv  4126e08cb6d060ad698ea740b9678d6c0345c458043fb590567f30a4e141c04c  rows=2452  pass=True
- data/processed/xauusd_timeframes/BID_2025-03_H1.csv  e0e6e41101c7967849068a6e7b6172b394cb49e839e73c74fbe28951f696d078  rows=613  pass=True
- data/processed/xauusd_timeframes/BID_2025-03_H4.csv  426336808de8a5055ab5a2ac6bb1f731577e08bc32fb4233bcaf9b712d6019f0  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2025-03_D1.csv  c42b6191528e7c7986725351659a2c895d9d40562fe2ebd77b8831af821233ca  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2025-03_W1.csv  ef3b1ee4db23f47b01b021689eb5e9e7d45f6db06c15562a9ecc42fd757c9bf7  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2025-03_M5.csv  b157d1a3c7ce28e4d028f1dd3b0f50a39dfc9766ae96151331bd4976ba8b1620  rows=7356  pass=True
- data/processed/xauusd_timeframes/ASK_2025-03_M15.csv  57d442c4e8f3c86374bd1ee6ca4d045689f13c9b226d4f5fd515c84cfa164ffa  rows=2452  pass=True
- data/processed/xauusd_timeframes/ASK_2025-03_H1.csv  57753310a1631363643739921c5be4c89f7c4d8ad78ac0aa5546224012beca5b  rows=613  pass=True
- data/processed/xauusd_timeframes/ASK_2025-03_H4.csv  41c2fc7a9f30015f5c8d1b83131c7f11d157c048573fc9927b91c4b5fcdfdf86  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2025-03_D1.csv  0bd81a86b67d57e321d8093bad008be5a71d5259bf6f73548ab8f2f9f7288484  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2025-03_W1.csv  91705b5153661d82d1e611ede48642c5fbe10de4f5e5c5584808fda26d5f3c9d  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2025-04_M5.csv  0ef7680bc8b9a87b5938cc03ab0c70578663d88b7721505a662bdfc30c67cef2  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2025-04_M15.csv  c96f439a04c104376b1894f34004957b546faa7fb040213a0604010e1549b892  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2025-04_H1.csv  490debae6d3a573d7053af54a13ac3a88c75ff97b7f919a3a41977158316a6cd  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2025-04_H4.csv  d9500e31d19531c86e58ef5d7e7d37516cb3fa79891bf81111dedb1f3b448cb7  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2025-04_D1.csv  e6b58cd441638b665ac0d11568831b39025fe023305c9a15e43715eba406649f  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2025-04_W1.csv  63ff8dd9a0e1ad1594e18c920bc73b7bdfdfe49b7d2ddd0241ab22257a7f05cd  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-04_M5.csv  6695e4476e27d072d84b41a54dc6333158fbfe800c6ac778dd00b508ffa8146f  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2025-04_M15.csv  92584b71db8e36ab1e72bb172f82d3612d19ff7987e389f64e3867517c0b5e2d  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2025-04_H1.csv  f1db00f5fdb4863bfecc6860a7670d7b007dae46af3b8eadd603cd1080606dc0  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2025-04_H4.csv  2fde49b9990e0e537c29ed8062f97152f4426a849c0adbc4434d814140622d90  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2025-04_D1.csv  11c414a3f90baf337caa29c09601293a971f7ff9eb2de8301249feda7457612d  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2025-04_W1.csv  d3d7d7b75acfc9d25b79054addc6824f0a9e811ef0d7958c037b4de15fd01d79  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-05_M5.csv  e1cf9dd8d3a8b695657352466fd75b65ba7a9521bf3894840d71b3ad2d66f96e  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2025-05_M15.csv  8985047aca3d51043212593d564f9abc2b3662eab5382bca8de329ae79b0ca4b  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2025-05_H1.csv  6f0e2bd62b729fcd683921c2af10369fa6020b1df2517ec0fd61ed9eeb00a8f8  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2025-05_H4.csv  1d81e00fd39e5822ccc21497f200774da1618b656ebf77c1b5f04693d9b235f4  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2025-05_D1.csv  8de50459639a7291e9e705fc6b0f760d58661ecbd5e68d2afca57d8646452f6e  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2025-05_W1.csv  dd0e8f1dc6a32e56a3ec215ecc9e33970c68cea51dc430ccb9a0c344fcf786f0  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-05_M5.csv  e38173aa1c0b4b3d7aa6ee0d0790c2e84a0c664690db097de4ecffed3e4ec9e3  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2025-05_M15.csv  2a3a8371415bcb45b0daab69c6479e4978a541e87384316f9d2ff8b6b152f628  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2025-05_H1.csv  16f45432b332887e3d066690af23b1a35767eb1441239ac68085d5c7318456c1  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2025-05_H4.csv  afaf75cd75e86e647a105fce7892269df5421ad7d12c0cc33d8539581c5d87a0  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2025-05_D1.csv  67996d65fb8cf9e28080360c1d74300666e0d38cbf280c14f70c7a5f7c789332  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2025-05_W1.csv  886aab5ef61812b72a54accdcadb414e5a4c286c86a5dad3089d806675a42e31  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-06_M5.csv  e505ed9c6e18365a676e4154459c8003c96fb9e198d2d7f74173ed9215b010bd  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2025-06_M15.csv  e894b0940a897e77a11ca4f3f856319961404b5ff01716294edf61902591b12e  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2025-06_H1.csv  ac5845c45d8e001a7b007e934dc075f57b2479f49111edb091df0a0f6e191ce1  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2025-06_H4.csv  373901ff3c00f87fa4ccec4fc38130694063fd0cb71f192581eccf5760828064  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2025-06_D1.csv  a54af8083ddca7d7b697be0c6024d3c1a101d9dfaf850165dd922c676ee17eb6  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2025-06_W1.csv  e6a16506f2e63a06d8db382fd71025b4e235f6752fc74357c692b9f6cc52ef30  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2025-06_M5.csv  de1abd2396540926ae6d8b0fd8530fc963124c6fd2d2dcbebcefd9ddf860364b  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2025-06_M15.csv  fe681e71f7c542336db22ed70b9ce74a88b3d244645451569d69b510a72acf43  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2025-06_H1.csv  3febf4578f9491df2eacd781421946ae5b3563b666718eb1237eadf860e2c487  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2025-06_H4.csv  3d9fcbce703d2d16b954e82dced8ad0da201172e5dfef2faa11cda697660f6d8  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2025-06_D1.csv  314cf4f4207771377e37240b46212fe8842df2af6248c9804b1e6c49f8a3381b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2025-06_W1.csv  8ed3ff5361c3da8dcade50292eec4bcd8d9ac7cdd025640b06c1661ba20ce9d2  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2025-07_M5.csv  ff4b0919fbe3c0b1cc21fa588e668be29d567c7f4c15dc1febf7b27075b546eb  rows=7584  pass=True
- data/processed/xauusd_timeframes/BID_2025-07_M15.csv  cdb8fb3a1a5bb2591cfd58dd909af4ba749f4af83d4861db70023b96fc71878b  rows=2528  pass=True
- data/processed/xauusd_timeframes/BID_2025-07_H1.csv  8a4f9361606a9ecd1327a3e87caa72731baaa5201fd9c36968510d0d9592a9f1  rows=632  pass=True
- data/processed/xauusd_timeframes/BID_2025-07_H4.csv  bfe1b66393b9ac185bf972a111cd88e282b2b5f2ad65a19ac54498b2a382a3ad  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2025-07_D1.csv  9b0da8d26c0d2b8e37905aa3319dc9b799f6063d7a15475871e5fad1f3c0713b  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2025-07_W1.csv  93a189ac8c9bfd99d7d794b7edc62c52f7cf03e55ee8f1f9c8e381feeebf5224  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-07_M5.csv  e053d8fa5a94042711ccaa68c9d2b4df7be99fa9725e283512efb63763fd96b3  rows=7584  pass=True
- data/processed/xauusd_timeframes/ASK_2025-07_M15.csv  6d5aa69b59c811a6a31bc139ccf844a556407b8d303f8d720d1906e25ae2060b  rows=2528  pass=True
- data/processed/xauusd_timeframes/ASK_2025-07_H1.csv  987eaf1717babbd9e47cd5922eb23c9dc4e5b7acf9ca7f59595a2c0269eedd07  rows=632  pass=True
- data/processed/xauusd_timeframes/ASK_2025-07_H4.csv  876ec2f8c40c86491cd29ec11ae8a4dabde16a16f4c81e009f60ea77a6d2d85c  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2025-07_D1.csv  c4300868cca982516d0f5227826b8183fb61074bcf1420ff130013733b0d8cc1  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2025-07_W1.csv  be26374b5d0067125822a311e349f15b409e00bb30a756501aeccf22cc6cc4bc  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-08_M5.csv  d7cf3f2e997b70d739198e9380bd2b41a979d9891c44c0d75fb422b0ab0bb11a  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2025-08_M15.csv  912cdaa32d61a97401b592c9402db29a40fe0ecd00c53ec64748f6b1356193b2  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2025-08_H1.csv  77f3e1efdeeb9bb5b64e04d9edd0e5a380386180ce333a6cdc709efd991f27b9  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2025-08_H4.csv  682c16d3015535f18b729eedc8415826c597139de08be7db254bbbe1a3f611a2  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2025-08_D1.csv  4d4c226c56d4e424ceb33b6daadbde1354d00066de68974f817a3bdb55f77a9f  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2025-08_W1.csv  fd34a2c502f7af7da6b01bc521d9b1baeccf122f5c7e77e58fac1596bf03fa2a  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-08_M5.csv  fee2efecb2563e9f0692b3320d6ddff72943421b206df1c7cd909a5583bc75cc  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2025-08_M15.csv  c033dd1212032a8048bd11105ef5c9de3b7d118136b9f7bc39a90bf367718a12  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2025-08_H1.csv  b92c8b162b6ae949b4dffe90230c7e299f540d9395d283a54904e08dc7902ec9  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2025-08_H4.csv  f5a9d7214945b658e13743e3535353e22d81e98c233fd0921585d7bb8057da70  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2025-08_D1.csv  dd3dc8654068d25e27d434a98a826fb60f2a7a3fd74423e110f2d9c61cc8e995  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2025-08_W1.csv  c8df53796fb158246e6c2788174c10a2506fc7cf270d8c56ab56b5a84125f278  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-09_M5.csv  586d7cec35e389076351adef982cfbf86646bc0481a07d73f2755db7c9119b55  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2025-09_M15.csv  cb93b40743db003604b5938b5d73452c437713dc9602b7f617c83fafe285a874  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2025-09_H1.csv  5139adc06bb1cd69958e75cb3b4713909e93926d241b1179ceab39628f8456ae  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2025-09_H4.csv  d4f182c81cd47d8b4cb9d3cd92179bcf88d1661cb92b10aea86736e982c3b9f4  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2025-09_D1.csv  f7deaed572e1eb31837d8f993bc5048cd22ffd73584926405abb944bec0c582c  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2025-09_W1.csv  6cc83d31d896b937a2e59a9ecd119932945f194da47b811538317b2db4271a9f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-09_M5.csv  9b9e393f76afc7d6f3139977331d69d66b4e4fa01873a9a4aefb0531cd151796  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2025-09_M15.csv  f9afd1d55361ba45356ce5f5fa930919b083d67016a1e1db56ef92d59a81d668  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2025-09_H1.csv  4f4a509d11d48c0ac065993a3306fb6bd9c9b29d0de69c12fd4e4a047a3ed4f3  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2025-09_H4.csv  405d3b4c3164f38dbfc4d2c3fe7e158236b2950018ef22a8a7d055b3dde974f0  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2025-09_D1.csv  820c5dad96247504404b493adf1b180ff10c3a5a95b8eb1ada3c965197ae179b  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2025-09_W1.csv  c922d745fae0fc9d05f3493a369376a00424130622808dca3f5e41b8b3dd75d0  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-10_M5.csv  f43388330ec48958be74a705bdd0b1b9b5a1c22545b71491c8906815652c1256  rows=7596  pass=True
- data/processed/xauusd_timeframes/BID_2025-10_M15.csv  c6fe57b152a7daeed5c86e6cc1b110970a20a6c9ad81695ebf3cc64cd8a20d7b  rows=2532  pass=True
- data/processed/xauusd_timeframes/BID_2025-10_H1.csv  9f46fc7542d312cbddb34091825ee7ea3c6fb140eec240b378cb43baf0ea2ab0  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2025-10_H4.csv  6a63a067d77795d03c61bc01659d1d93e862962c177b26216b6c406aabbefe79  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2025-10_D1.csv  b203ab6e0a83c2aae9411d93a29e1c2da170766ffd2aa5f8dcb2f9976dc02a5e  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2025-10_W1.csv  3563ee21808b41347d02f15a05eec27e3c83363d0aa2b0d370b73af729a63c17  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-10_M5.csv  1eab61754a19b8d3b0975f6bfb25acecff544fbabb957c1c724bc8ee6c7bd569  rows=7596  pass=True
- data/processed/xauusd_timeframes/ASK_2025-10_M15.csv  b6293b32b91e64a297482695caddd953a9abad6d1dab8d3b309710705e10c6af  rows=2532  pass=True
- data/processed/xauusd_timeframes/ASK_2025-10_H1.csv  0b70877cf5c4e03d1d2b786e7198cbc80ffcb44dceee1bbaa5ee5360b084c41c  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2025-10_H4.csv  d4e9d97af3426250a68c0126552da5c796182f595b7cccd6ca2020154e0303ef  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2025-10_D1.csv  783ecc4927226ba012ca54a2dad7ee0c09f4aa427a49ed3ab9eb666f14dffdef  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2025-10_W1.csv  7de579c6ddf148c0eaa1296c7f2c2ccfdc5fb9ead74e09485148e8910936c7b3  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-11_M5.csv  3e19093fe205db53c5528f341ccad832fe84f454a9a345aa1cc323a95ba7d0fa  rows=7077  pass=True
- data/processed/xauusd_timeframes/BID_2025-11_M15.csv  227ce67e6bcd741937c2a3680aae656666192c4b4760a629bd6f9e84426c3b81  rows=2359  pass=True
- data/processed/xauusd_timeframes/BID_2025-11_H1.csv  f0c285ff35e449c6b0ea92873cf6f223f8111f20f94e159a46923f8781e633cb  rows=590  pass=True
- data/processed/xauusd_timeframes/BID_2025-11_H4.csv  b85660550c43d10f093480c2dcc244ed7cbe9d6b694ad7d9267dce25f5205660  rows=149  pass=True
- data/processed/xauusd_timeframes/BID_2025-11_D1.csv  3a0b8021c366141ec04cb3a0091d4b5afeb9ec34461d5a0e1a14f784c89e84dd  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2025-11_W1.csv  f6a0e889fe3a0de39e3de9fb64fe7ac84f2e073e16bf87fae2b21321f52655bc  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-11_M5.csv  e927fe67c214387120dfbfcd79a9d100570664af9547008c1637d16d24fd54c3  rows=7077  pass=True
- data/processed/xauusd_timeframes/ASK_2025-11_M15.csv  20521eb3e226b1ee45646ae4b7fc490a23eea0d10098c581338686c0d44e4f46  rows=2359  pass=True
- data/processed/xauusd_timeframes/ASK_2025-11_H1.csv  8746491484e2ada93d4f5227bebdd9a1584984d12eb098fe8fafc63d317cc1fe  rows=590  pass=True
- data/processed/xauusd_timeframes/ASK_2025-11_H4.csv  0d9ddfa82ccd4c2d3b78e9b80c4b4cb9464ea46faa996e7f2536137cfc09cf23  rows=149  pass=True
- data/processed/xauusd_timeframes/ASK_2025-11_D1.csv  eea645ee1b1b4f295d68ae0889ee228f4ec9fcb38c32e1a014e5d8314b452046  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2025-11_W1.csv  8c7d297ae268c209850578e43ce4aa0541a8d30182fadac6d0af02b285036b2e  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2025-12_M5.csv  424fcf18f804278c028c132686bb01e76795edcb21bf66c1d90170d30cc27edc  rows=7593  pass=True
- data/processed/xauusd_timeframes/BID_2025-12_M15.csv  eb6b4814f5ccc39de544f99055ba6dbd167cf94f4c19a0fe95882b822f41f3c4  rows=2531  pass=True
- data/processed/xauusd_timeframes/BID_2025-12_H1.csv  23153393f0ac65e6f4c37d6a70cd61d68c7c1cb40fe6a02a6816964bf1fff9ab  rows=633  pass=True
- data/processed/xauusd_timeframes/BID_2025-12_H4.csv  df59d6a07b0b22dafc20f7716be88c0b961892c77ce67d3df733b271dad03fd8  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2025-12_D1.csv  deb079d7eae7537ba88175a4426308e833396301e0968217ca19de9e6a5c6f0d  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2025-12_W1.csv  173562891c883e31b8a43c9696446dc1ea5a64caf3c98ead6e965c0a8d8720b2  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2025-12_M5.csv  846a36a2f957c8531361145335e357455b57b8f57d601379e961f1239949c9b8  rows=7593  pass=True
- data/processed/xauusd_timeframes/ASK_2025-12_M15.csv  fbfeb3d8c3c76c64b64ffaca1d2af47dd05cf7412f3777aaed2b98fc0152ee5d  rows=2531  pass=True
- data/processed/xauusd_timeframes/ASK_2025-12_H1.csv  160e9e1b4c20d6a6627a98d0d279130adb5d5a32c542561ac5efdd9fab5608b8  rows=633  pass=True
- data/processed/xauusd_timeframes/ASK_2025-12_H4.csv  a1d208980be2869fb7d4b732367c79af23d2dd7b0681623c3b8abfb70b531096  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2025-12_D1.csv  138598591c4db16aab76cb04b429dcb2e45a655e07b83fe083435bc6ba8a1f4f  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2025-12_W1.csv  3049830acbdcc8d852f6df54b9b33feca02d7078aaf1a59872c34bb336780288  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-01_M5.csv  bebdf1182dfd6dc826fb38f6304dc8f809f6ed3d7c8b3ea7ad25777ffc00eee9  rows=7368  pass=True
- data/processed/xauusd_timeframes/BID_2026-01_M15.csv  63a53389e0f9e147db714f0478dd3d88b30bf4a3b6e2e053c2f0f853f03f5849  rows=2456  pass=True
- data/processed/xauusd_timeframes/BID_2026-01_H1.csv  072e169fb47604e0a765b18b0340227a24e565bed9d3011f9efb96228efe8fa2  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2026-01_H4.csv  843ce85d3f75a0db67df4ecf81f5eb60de58b707807f0fd09163441f55239774  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2026-01_D1.csv  a7f28ca7f9e00c708962daf07c8d7678229c2fee588c08999ca3f2be451624bd  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2026-01_W1.csv  359a2660f3155a689bf3a47e7caa4dc1f73140af1af9c81026b58ee00de50692  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-01_M5.csv  0639d0f219c13c22648e27b8ad3f39978a01d5779adad5f525f072ea3ef094ca  rows=7368  pass=True
- data/processed/xauusd_timeframes/ASK_2026-01_M15.csv  1e5ad2b0ef480c12902556c4416186e572b1134471f1005f5979a6ff9904753b  rows=2456  pass=True
- data/processed/xauusd_timeframes/ASK_2026-01_H1.csv  e06439a9a6a41266d1a893649ec08d05976865c86e812bf57bd16b1eedbf8385  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2026-01_H4.csv  61825318c2ddcad3d0f3e4a248b661e11753052efc9472c5bb64d4260ba16fe5  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2026-01_D1.csv  0360bf52a78adc15fc2bf5c94c9bd9e86ac37678fd5a8f75bfbd733a65106531  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2026-01_W1.csv  e7df8a20c9b29079e16234fb0995350917d5f4f3f6d2e90adce22144eb9fdf93  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-02_M5.csv  2922b7c45d919842dc1d72fa902800490050e58d9acf08d7ddee150f1ee0fdc2  rows=6816  pass=True
- data/processed/xauusd_timeframes/BID_2026-02_M15.csv  28f56d7ed235e371fdabcd7c0cbc7f2eab6d4965fa54104c4a822cb667376e87  rows=2272  pass=True
- data/processed/xauusd_timeframes/BID_2026-02_H1.csv  8dccf4137ce85cad07418a6e4d1a8baf21ef2678d56490888e628fe7f67863d7  rows=568  pass=True
- data/processed/xauusd_timeframes/BID_2026-02_H4.csv  dc9b74c80f386a0ff51753b5359f352f65aabef40edb3d67ea86f1bcc7bcc4ad  rows=144  pass=True
- data/processed/xauusd_timeframes/BID_2026-02_D1.csv  dd7db2f937a65dcdba84117e729ede8e0bca6b8675f7cca968306920686278da  rows=24  pass=True
- data/processed/xauusd_timeframes/BID_2026-02_W1.csv  dbf2fc31d46b63d63946f9b1b3a2317dc5dbfed1dc57d8dbb76c1cf7d7112c3a  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-02_M5.csv  ad18ce44b1bf8082131d0754375bc6aab27534122433c5623aa0a9df3027dadb  rows=6816  pass=True
- data/processed/xauusd_timeframes/ASK_2026-02_M15.csv  b601f7c37d79542a65e43b0b3c2963c3489dab0f7ada30c20131ca828d8a4357  rows=2272  pass=True
- data/processed/xauusd_timeframes/ASK_2026-02_H1.csv  4004b2cf22f452898c94324edace17ca688a17ad062b2cb4e967a6bff151a482  rows=568  pass=True
- data/processed/xauusd_timeframes/ASK_2026-02_H4.csv  4cf3957af593b0401cd8817cc47f547c97f8d31c4960794add47676a8fcc3608  rows=144  pass=True
- data/processed/xauusd_timeframes/ASK_2026-02_D1.csv  9d28d3dedc919b8ce264d5a33ec3cfe05f57f1f4c2822fecea2cebdff71dd16c  rows=24  pass=True
- data/processed/xauusd_timeframes/ASK_2026-02_W1.csv  7d2dbefa8bf36c8f6f31cb544836fd1064b02d32bc324e2a5d8a8ac23b47b113  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-03_M5.csv  c06999d0d028028b7e450d1fdd413ec9ba1dc6f95a29f5866572cd881c898174  rows=7644  pass=True
- data/processed/xauusd_timeframes/BID_2026-03_M15.csv  4e87a5e28de1c37f1c4bd6b639f39702ee04eed88faf09a98f8d9219910e88d5  rows=2548  pass=True
- data/processed/xauusd_timeframes/BID_2026-03_H1.csv  db125d2554db593bc67e794bf4a496e9d0e5ba47d7d1e6cd43cb8d0b4d8cbf5c  rows=637  pass=True
- data/processed/xauusd_timeframes/BID_2026-03_H4.csv  199c0bd96c9251133fa614bc9a4e03e748bd384494a62665d575b589a211612d  rows=162  pass=True
- data/processed/xauusd_timeframes/BID_2026-03_D1.csv  ad811ecef522370894e9473e8ac8726a241d4355ad95a4659af51b68345445ab  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2026-03_W1.csv  d70ab6401a49e8e8730400be220ef4a8ceb1366d5fd13d99bf148b0a3afcce59  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2026-03_M5.csv  131ff6657e5776a99e86b5a684b91133180c5d7fe845fa8ee52ac3b09dba4815  rows=7644  pass=True
- data/processed/xauusd_timeframes/ASK_2026-03_M15.csv  1528b3efc375ff3e637a66191c2d73b47d2df6a4b089a3f99f653767165f3da5  rows=2548  pass=True
- data/processed/xauusd_timeframes/ASK_2026-03_H1.csv  fe7c5d2807d43fb6c998e083576a20409a228d992f8dff2ec19df5cf78176189  rows=637  pass=True
- data/processed/xauusd_timeframes/ASK_2026-03_H4.csv  c6c80a4950c97537ee8fade496df50d27f369bd68cb7ae8cdfd22810d53095d8  rows=162  pass=True
- data/processed/xauusd_timeframes/ASK_2026-03_D1.csv  aa8655fc90d70b831141101ad54a427af8f6bd51658dbad266d363186649711a  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2026-03_W1.csv  258170f689cf4d57326308ed22b6b33554776ea2cea803ea8b2f46fa1f8ea83f  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2026-04_M5.csv  3d9f33d82d766683d610d1a3017cf272c2196414bcfaf96827172755fef06df8  rows=7056  pass=True
- data/processed/xauusd_timeframes/BID_2026-04_M15.csv  5120da577517993cd200ad3897c5c658228f102112b03dec2de359e2fd5ea6d1  rows=2352  pass=True
- data/processed/xauusd_timeframes/BID_2026-04_H1.csv  23937775a41b8d145ea8932ec9e7e336d6fa7066c6af430ef0bdec2916c43c88  rows=588  pass=True
- data/processed/xauusd_timeframes/BID_2026-04_H4.csv  6a31c4993303cdc850955090e1952d7bbf56a2c50a8066989814414082c89ed5  rows=150  pass=True
- data/processed/xauusd_timeframes/BID_2026-04_D1.csv  2c7377ce951d0a86c762df84885bc51926cece5abb0761e24a07d8318ce34ef3  rows=25  pass=True
- data/processed/xauusd_timeframes/BID_2026-04_W1.csv  ff219d4bb4d1a1661222d928b27eed993524b1070f1b790bdc784a58ccca6d1b  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-04_M5.csv  17829a15e2fd30b652afb6ba065bac8a9462014743c8a59f8c30c3649074946d  rows=7056  pass=True
- data/processed/xauusd_timeframes/ASK_2026-04_M15.csv  c6fc0c274ada4e7f5cfae76a58ba18c4a0935b1acbaafb592a87aa83141db59d  rows=2352  pass=True
- data/processed/xauusd_timeframes/ASK_2026-04_H1.csv  ae9932574460e635ba68d83a3051aea586d3b0a095d8055a62ff52ec02432dd1  rows=588  pass=True
- data/processed/xauusd_timeframes/ASK_2026-04_H4.csv  d211e2eaa320b45ea5ec68f83c49012f485e8df1de7ee31dbdadb538fa028dcf  rows=150  pass=True
- data/processed/xauusd_timeframes/ASK_2026-04_D1.csv  a78e7037c0d5a5a914b8427fe7d80ccdab5a70a2b5bf26189a7c8a902c8d6715  rows=25  pass=True
- data/processed/xauusd_timeframes/ASK_2026-04_W1.csv  c63f54ce00b9d544a9279a0a2b69288d42bd10bf9a722096cda018610cd04d75  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-05_M5.csv  7b8efa339893cdc87552a0af121e19dbefe897b7e99596f3b54836ad3ae454cf  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2026-05_M15.csv  f9cc41e0f73ea0db4d17db485bd08e9689387ca73aefba719b0224b4a4e61e83  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2026-05_H1.csv  cfa8cb500397ff6c61591f7978936420a7471df6a76f5698195e086c24c4b691  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2026-05_H4.csv  b5f867399eda941e10c7f3f513a454700e3bbf626ca884a76ee6008ee5f0786d  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2026-05_D1.csv  9856e07d9cef90ca132a1052ea59093fdc39f00c32c169d4179abedd3688f1ab  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2026-05_W1.csv  b11fdde6bc23caa33a1f0fd682a93a18f88a7a075a65c261e8871626b0ceb17f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-05_M5.csv  729523353703f7567da4e77704a6e3d3f23a6cb3c2c657de4eff6b234ebc5783  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2026-05_M15.csv  2d0d1e320b4bbf08b7426df4837bd82c9ff47e7a2ab1b6861f2a23235715ac10  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2026-05_H1.csv  4a85ed4d40e3797112e5ce7c8c20d2ba19ea4fe324b3fea595b0c369bb96e367  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2026-05_H4.csv  99b9795060baea6b374eb6294a1ebc697190bc2cc6dd2d1cb7a514681dcbff3d  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2026-05_D1.csv  d8c1549f1e4f2b118c3575c5bbc926fae97ae468b3fdaf11252540057dd0ea88  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2026-05_W1.csv  7ba0bbba12c01a5fa49f6cf62e47acf704815a49c7b8ee4d5fb357eac0dfaab5  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-06_M5.csv  9edb8da1f771a26f141895a0aa8c0d8de00afe3ea0fda9d79603a2b8f142a7a2  rows=7296  pass=True
- data/processed/xauusd_timeframes/BID_2026-06_M15.csv  8f7a937b79f7c796505527b8ec748f1af5bb9a531e3fef669ce945f52220844f  rows=2432  pass=True
- data/processed/xauusd_timeframes/BID_2026-06_H1.csv  4c5f27e458ad18af38aea38273182d129d90f74fc1bd9f3b058ab6f652c250f7  rows=608  pass=True
- data/processed/xauusd_timeframes/BID_2026-06_H4.csv  714c50914f9b815a5878fee4fd592a48f2f25951ca07e9aa684aca98ecc7006f  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2026-06_D1.csv  500374fc4b106f30eb12c3ddfb1b2d6962343dae808d66d266ef18677f149c38  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2026-06_W1.csv  6447907003700c33e665b37929348350d1f9c97de8916eb6b4ebe70293008caa  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-06_M5.csv  4296c0fb960db95d131d0b3a97463f6bfc1b79d7c70141fa1ca5cf2e10fd6f56  rows=7296  pass=True
- data/processed/xauusd_timeframes/ASK_2026-06_M15.csv  a5ddd948a6c3e8ecb37a749c21cd974fd64c13b0881af7e27f00df4e8fb323b8  rows=2432  pass=True
- data/processed/xauusd_timeframes/ASK_2026-06_H1.csv  ce9ac0419172752105b1672006008186b9d64be2b62eec14aee849544fdcea19  rows=608  pass=True
- data/processed/xauusd_timeframes/ASK_2026-06_H4.csv  b16670dc218186259e8bd430456e1bf9658cf6f42588cfdfb89f3db9a59544f7  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2026-06_D1.csv  7b4c0523c3c4c8d84163687579460a5131f747016aca65cbef19ec440c50ad86  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2026-06_W1.csv  71bde60cf1cacdd6431aa64e7065886b81a872b2117a7456975008a1b1ccdf49  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-07_M5.csv  bdc1844ad68b1213b947f1f54f68d58a8eff8ece5231bfbadb52b2fca067f083  rows=7548  pass=True
- data/processed/xauusd_timeframes/BID_2026-07_M15.csv  d0529964cbc9c5fed23b184246a3c545a9f0029f63c9c23d607f9d6fe01ba528  rows=2516  pass=True
- data/processed/xauusd_timeframes/BID_2026-07_H1.csv  31e5d760771d2e449f44030fad471919963117487254fb5a39f1d8f2a74f38d7  rows=629  pass=True
- data/processed/xauusd_timeframes/BID_2026-07_H4.csv  6185a346ce6053296c56384d3ddf1d93d50f2c38e6a9256123263eaf6fe1b363  rows=161  pass=True
- data/processed/xauusd_timeframes/BID_2026-07_D1.csv  96e57d8d5e7da6b24eb201035f835897e22b9a1c10637f9a7535b8836c407e4f  rows=27  pass=True
- data/processed/xauusd_timeframes/BID_2026-07_W1.csv  e3b9f65faf62b79bd74505699ee453fb148f72d57d85c2d15b30922d2df2842f  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-07_M5.csv  5570a6b5263a32f071cdc0bde8e7d06ab9bbbba59215957ea7e91a1590f8b54a  rows=7548  pass=True
- data/processed/xauusd_timeframes/ASK_2026-07_M15.csv  dd24c89d456468820c1605f983495e1cc61e17d0982649b49d0054352d763e7f  rows=2516  pass=True
- data/processed/xauusd_timeframes/ASK_2026-07_H1.csv  a8bcdbbedbcc086296741388943d05e0beedce465d38c9e470a681d6949d772b  rows=629  pass=True
- data/processed/xauusd_timeframes/ASK_2026-07_H4.csv  229cad4b48c7c3201bc9d86eadc69992d703b2cf3323195a6fa2a1ab5a2ef4dd  rows=161  pass=True
- data/processed/xauusd_timeframes/ASK_2026-07_D1.csv  66f15b38fa96dd64b726e8c480ce67f8538a5c8cada1ab1651234d3133efa789  rows=27  pass=True
- data/processed/xauusd_timeframes/ASK_2026-07_W1.csv  5f0ea498303e7e87275577c18126ccd188a75d89d19831c317bae0b4c1a41fcf  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-08_M5.csv  57fba77571bf7cf1860a736c106432b3efb025db07dfa02998a4cde9ff7cd1bb  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2026-08_M15.csv  e54d832aa1bf45baaadda4c4733d4470c333fa1daf0d1fc8821ea1951884bc65  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2026-08_H1.csv  468915f7be3e9ce5d9c4b86a1bc5c3f817e03b03d705098a7b2cc6d1e9822498  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2026-08_H4.csv  610eae46c3d6e265c1ef6487743151d7b9730a117252d07f440981c4f57ce919  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2026-08_D1.csv  75cc80b360e77288bfffde0293fd6a704dc7f44865a7748a3d9a3ef0d6899ae1  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2026-08_W1.csv  43c06bc9d335eb26b368cf43583249851bd2b3f5ab33bb662b1ac6b10a8abff9  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2026-08_M5.csv  b6f9b116029919331e63ade13765e50a8c64d671a4103f6e1b95727cbfa93fe6  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2026-08_M15.csv  0099238ed65569dab9f9defdd82a7a55d25af861fdc4bf5e418d739602cd2a6f  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2026-08_H1.csv  c674d7196602ce9c701b9eee03f757dcf51e3f6769d72d314095396b811a1fa0  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2026-08_H4.csv  a384067fb61f358b4bd8de370bacc5602140dbd4acae21e0204b054f26a02c04  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2026-08_D1.csv  04fc64605f7496f1555a6c910e79b746637b08b4e3b73a335f75841ed584697f  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2026-08_W1.csv  938e4ebb814ee633a4d856fdf6f26628d455851916a2795a751670dacc4ccd41  rows=6  pass=True
- data/processed/xauusd_timeframes/BID_2026-09_M5.csv  15ea913c53fc098477fb312674877d92d02c0918d405884944d9c92468ab1ccc  rows=7344  pass=True
- data/processed/xauusd_timeframes/BID_2026-09_M15.csv  ef4f348e41b35ca4e196510d0955646ee8500712f74c30bc58b42006860144b8  rows=2448  pass=True
- data/processed/xauusd_timeframes/BID_2026-09_H1.csv  1c98fdb6312f37d475844c886a52954bc9d9acf1b7b0c594f58dd68e816709a0  rows=612  pass=True
- data/processed/xauusd_timeframes/BID_2026-09_H4.csv  ce709d685a2728e0c68f731df6d6076f44d96b0462f1707b00801b6178c4504a  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2026-09_D1.csv  bbe0884f231e0ea96aafb0fd773be3a0e1cd9e9cb567761de493e5068975516c  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2026-09_W1.csv  18a32db1a7335461b2f5a44f990071935ffc412455bdd85617580fe4afe69ae3  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-09_M5.csv  edb780a5613c9b6bd112919421fccb7a295fc6b16b59522ceb6642f125e29693  rows=7344  pass=True
- data/processed/xauusd_timeframes/ASK_2026-09_M15.csv  2c373d069200c0347b92546def9f02690084668b54e6b6bb6045ea25ea1e8946  rows=2448  pass=True
- data/processed/xauusd_timeframes/ASK_2026-09_H1.csv  8c169053d3833d61511a6b964b32f3664be73a399eb026f8bb93836aa3ed3c51  rows=612  pass=True
- data/processed/xauusd_timeframes/ASK_2026-09_H4.csv  7b5d86e894c04d54a084e9fe1887d60d840dd0891081a7a9aebe8b2b451e842c  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2026-09_D1.csv  c77ef5a73880285d706eb9b5573a131b9962e807a4668d60713a16f9487e6390  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2026-09_W1.csv  63a202a0839caee69aa8058d48e78ad07d51f05a9d56b344974a4627dbb0cafd  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-10_M5.csv  8805cc835c7dfccd8531d6cc86fd1b9d743fdb9ae2612279617b4975dc00206f  rows=7308  pass=True
- data/processed/xauusd_timeframes/BID_2026-10_M15.csv  d1df57d913ec056191a56fbff1f21342f0e488ff0519d001a65345948e286fbe  rows=2436  pass=True
- data/processed/xauusd_timeframes/BID_2026-10_H1.csv  f1f7bf5dc8c170ac6b52032a0404794799229a64b3227b89d83dc6bdf6d7b044  rows=609  pass=True
- data/processed/xauusd_timeframes/BID_2026-10_H4.csv  af8a0a68d47d7d6d4670a0c0d597242824ee72e500d18f1dc16f838ddf477693  rows=156  pass=True
- data/processed/xauusd_timeframes/BID_2026-10_D1.csv  a13ddb3aedda0babc7d46276a38e72a7f512fc0d8ba456f3745818d8503df6f7  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2026-10_W1.csv  fa13ac19947838917bd1c0666640f5325513f604c5ceb9a7693709159e2015ea  rows=5  pass=True
- data/processed/xauusd_timeframes/ASK_2026-10_M5.csv  db553a75ef37b5fb1c4569d7894fee73df2cf332c5650476cd63c76f8f858918  rows=7308  pass=True
- data/processed/xauusd_timeframes/ASK_2026-10_M15.csv  cf0c57408ae4866a1324dc62641900cceb17420f87cfee245803a6fcd108eb17  rows=2436  pass=True
- data/processed/xauusd_timeframes/ASK_2026-10_H1.csv  e3419c881846c7a4d4d3edbf25e38314e4c1ac93ed27d1e8148b6a49643428d9  rows=609  pass=True
- data/processed/xauusd_timeframes/ASK_2026-10_H4.csv  1cff045a108ec6745bc11719850bdafcd393cf8f5d440ff8e5debbf2eb28dafc  rows=156  pass=True
- data/processed/xauusd_timeframes/ASK_2026-10_D1.csv  2ca5a74610206f31a7be5c2eb722c639d8262f22a466b7ba6b140322a6325131  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2026-10_W1.csv  a78c71cb355cd6ae0d15dab0b1ffa4234baada7e8c1240107c9b9e6aff243d26  rows=5  pass=True
- data/processed/xauusd_timeframes/BID_2026-11_M5.csv  6d87a9ce604f3bd3163423b498a685ad6a10a651cea71468e205b32ab0227c69  rows=7365  pass=True
- data/processed/xauusd_timeframes/BID_2026-11_M15.csv  499ee62185b86353a937dde9694fe11a1e7e3b0e3384e50bdc552229b37fd7bb  rows=2455  pass=True
- data/processed/xauusd_timeframes/BID_2026-11_H1.csv  5f4f5afd732a6cab75aa7cc242a387ec85eefaadc10d71b5b826d0de04dea198  rows=614  pass=True
- data/processed/xauusd_timeframes/BID_2026-11_H4.csv  eaefcc5b6827175d6f56a8f1ba85704bdc28195df719b716583c99895acc96ec  rows=155  pass=True
- data/processed/xauusd_timeframes/BID_2026-11_D1.csv  fd68780690f6688e2091c814e60c37ed9b11c62743364a10b9ecdff5c6f21909  rows=26  pass=True
- data/processed/xauusd_timeframes/BID_2026-11_W1.csv  3905468e9911cd89344149cb3d0670c2bbd9952bf1e8cf7fc15541250bcfdf8b  rows=6  pass=True
- data/processed/xauusd_timeframes/ASK_2026-11_M5.csv  7d25a7ab5b01d56810be96b7b78d5f36e381f10421c491269e6f124779e912e2  rows=7365  pass=True
- data/processed/xauusd_timeframes/ASK_2026-11_M15.csv  32000a21e3fa439820bac2e5de11520ddf28b391cfb3142f543835abd773ea22  rows=2455  pass=True
- data/processed/xauusd_timeframes/ASK_2026-11_H1.csv  119d3d58bcc04faf9007adfb3a93072dbe29c0a81f744a220e2e2b41ea615f27  rows=614  pass=True
- data/processed/xauusd_timeframes/ASK_2026-11_H4.csv  2f44338073f69ea22f52d61c1f299b9abf32d5a8dfbc6994038d906be3b85de6  rows=155  pass=True
- data/processed/xauusd_timeframes/ASK_2026-11_D1.csv  8478fe52b9b3c987cee3809d94e1589399e621ffd88e8d07c62b99470c4ecc67  rows=26  pass=True
- data/processed/xauusd_timeframes/ASK_2026-11_W1.csv  e9829b9dd5242a62fa421a5dcb1662f5a8a243a4384894cb1ff6be3190eac447  rows=6  pass=True

## SHA256 list (M1 source files)

- XAUUSD_2003-05_M1_BID.csv  21e04de50b8f63ca6bb4005839ef9f0ead339a33d3641f955993d0ab673f3de3  sha_match=True  nrows=27757  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-05_M1_ASK.csv  23333125f882c043fd874f6ba28139ba586023ed7fbc53ac10ca4f4d0337af06  sha_match=True  nrows=27757  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-06_M1_BID.csv  98ba90bc4b3f46fb2c136ae0fca74046c7b0e8759eb750114f371a59917839b1  sha_match=True  nrows=30752  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-06_M1_ASK.csv  800c2f5ddf059f2743990ddd615d621d686466b52589fc08c1bc25f8ff4b48e3  sha_match=True  nrows=30752  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-07_M1_BID.csv  3be1f5d8511ff7b83f4290809eb4dfe71c2d6e7b412c84a3b152e5a79cdb0a57  sha_match=True  nrows=34856  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-07_M1_ASK.csv  0048c5a06a6e7bb8c7a946a19cbd7e605bdbc34d2a67c8557e9bef7a1fb4ee12  sha_match=True  nrows=34856  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-08_M1_BID.csv  7f07aa7a947c9fd5a586ecfb0d50ba3a735a09e90647372f98bd8c6f9ec1982a  sha_match=True  nrows=35920  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-08_M1_ASK.csv  32c57b438867470f5670dbed11e357e8dd82ad35a330027d57c11a47b260355c  sha_match=True  nrows=35920  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-09_M1_BID.csv  f587c9f05ecfb7cf4428188ee7d34b6ca3ef2d694841eb48d5d5de12db1b85dd  sha_match=True  nrows=36673  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-09_M1_ASK.csv  3614bd7249188b20dba9f7dc50f8667d5df734ca71fc0e02933ee64bb1f95c7b  sha_match=True  nrows=36673  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-10_M1_BID.csv  b04604ac678dd3cc3122b2478052c856a2831c4ccf573940cc308ebf988aef7b  sha_match=True  nrows=37969  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-10_M1_ASK.csv  a6296595d408cac93aae0c6113edbcd93f02dd9b9e5f2623db8e02afb30f66e0  sha_match=True  nrows=37969  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-11_M1_BID.csv  13099320683e9faf54a38f0c647274176e37de2942293ca40d4e4dead547e814  sha_match=True  nrows=35487  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-11_M1_ASK.csv  5c9e073caf2cb88255ac518181a411e281cddf8297d065a3b8e8919936e95f3f  sha_match=True  nrows=35487  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-12_M1_BID.csv  d8e70cf329b10d2779ce0c6b8c0ae667a31a4f3665d0aaa738ada13354fc01d0  sha_match=True  nrows=38295  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2003-12_M1_ASK.csv  1d51c6c316c6c7271a54554052df5cfb2bd50ccb34ff3834631033de99f55fd6  sha_match=True  nrows=38295  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-01_M1_BID.csv  bb87a02c21798284bd23bcf7152ce27a40145ce4e74845b56c798d7012d6c3b2  sha_match=True  nrows=36748  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-01_M1_ASK.csv  74b3714211eae1f59ca9cd4d3e1277b72d51d89efdd2b14894ec209f174492f8  sha_match=True  nrows=36748  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-02_M1_BID.csv  99fce26297a6989df282693e52afcca0b311af9bb75043ac1482cc61110c772c  sha_match=True  nrows=35463  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-02_M1_ASK.csv  6602b91af0f16a1f9c9ce4cb5eb477664126ce6266551b372df549b9825aafb9  sha_match=True  nrows=35463  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-03_M1_BID.csv  8573fd6aabcf590c83d25b1d94bb066e4b257120c403e37d7a67551ffd652181  sha_match=True  nrows=38372  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-03_M1_ASK.csv  1344b254606ef28ddf7d8a941c6fcc2375be36fa157eefaff7a6c1da8ff39acc  sha_match=True  nrows=38372  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-04_M1_BID.csv  0bb425e4f4c8c2cec96af6a0062d5baa6a75745e19db3973eddea4dfd5d1bb07  sha_match=True  nrows=36527  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-04_M1_ASK.csv  76f8a85918fd2d20432d03fda34fe8f0dccc39ab0b4247945dbdc499d6de03c2  sha_match=True  nrows=36527  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-05_M1_BID.csv  89f1c19a45afc732fdb074dd7842def5c7cb1366c60f88a2b67b86847f54e596  sha_match=True  nrows=36653  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-05_M1_ASK.csv  0cc2a17b88ade9a4e0e2df6b2f4b755b0a2ac0d447c637ca469bebb29b59a013  sha_match=True  nrows=36653  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-06_M1_BID.csv  d6699cf7c8fc6a46569dde8c06c38568c72aa3b95239f35e6aee7da362c13ad0  sha_match=True  nrows=36579  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-06_M1_ASK.csv  74a15d3c4396f3ac7559d37f6917d0ba61def54cfa885f6547ec70e512c1ba52  sha_match=True  nrows=36579  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-07_M1_BID.csv  e3170a3dc9641e225d5281be9119f8bde9f06c43b07839916b622da41afe5f75  sha_match=True  nrows=36507  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-07_M1_ASK.csv  70dbbd7abd2063870e80cee48f4d9883286ee7a5a0266256171cbc322736a182  sha_match=True  nrows=36507  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-08_M1_BID.csv  ead07e49e868e2b39d962e23a294aea2f31d6d3f6879d49d055047a7b5649e66  sha_match=True  nrows=38127  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-08_M1_ASK.csv  3ccdc63f47eaee33cd6bd409b3692a6fc9ebfd888e3700cb8091d1349cea5b73  sha_match=True  nrows=38127  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-09_M1_BID.csv  284cba0bbc9e8fd37309bf107aad048172c8d13738ce754fc35dee5a9dbd3258  sha_match=True  nrows=36693  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-09_M1_ASK.csv  610e213e55f85bb3c65bcd6c337cabaa915ba9d6a071ea6cd4e6a941b5a16d91  sha_match=True  nrows=36693  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-10_M1_BID.csv  0b887629d2aab811de4c37d74d1ae4eb82e7ca517d2bce09467f0100d5a2261a  sha_match=True  nrows=36426  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-10_M1_ASK.csv  dc6299b0fe771c5a78ae20ff6f0772ac6245c09c840419fddbfdcc9e95c7d225  sha_match=True  nrows=36426  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-11_M1_BID.csv  09ee803f0ed8b9988f25d10267441d347444d928580c32decb5dbdcb88f7d72d  sha_match=True  nrows=36934  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-11_M1_ASK.csv  276c5dfacaaa38f1891ef89bd05f977aeb86609856271bd17de92e0af3c5f1d6  sha_match=True  nrows=36934  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-12_M1_BID.csv  0f304e07e69b6dc79f97d2d9046775f347a6915167194f30d7a599706d4d4c78  sha_match=True  nrows=38203  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2004-12_M1_ASK.csv  014838807291fbecf1c9185b56abae78ffeb46c1825907fe70f5fe139e3329b0  sha_match=True  nrows=38203  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-01_M1_BID.csv  dc09b086270ecc2157edc55df9bb35644f2294bedbc715337d28ffd6186875bf  sha_match=True  nrows=36908  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-01_M1_ASK.csv  b911523384f608a337c13fe2f7e058a904bbb12a12ca5fff3c88077d6b8a1bd8  sha_match=True  nrows=36908  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-02_M1_BID.csv  ac120cd3190347b14cedce6dcd243b216176aa86a7180e3bd5a2ad9e9ac65ca7  sha_match=True  nrows=34015  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-02_M1_ASK.csv  44d36354390c9167772dd96b31eca17a57c7bb530ea1ec0a1804d2c6aa7af452  sha_match=True  nrows=34015  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-03_M1_BID.csv  b62268537a89293eb92d312276abf1678b162340493f2f80293ac97de7ea484d  sha_match=True  nrows=38287  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-03_M1_ASK.csv  44be6a79bcd10f49521466b8a99f50b6106c6c30257c6015817bcc52e5080be1  sha_match=True  nrows=38287  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-04_M1_BID.csv  1fc1d2131ba559aafcce9f06b8e9ca6765b20ee26a9a6ddec2049f7079fd4523  sha_match=True  nrows=35108  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-04_M1_ASK.csv  bf04cb15b25b08a17ed0c2dc13a89b7aa15144ebc2a6ddac19c91ff2c6e2983d  sha_match=True  nrows=35108  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-05_M1_BID.csv  0168af8782b01d30b7476cc604513e895bda2212981cbbffcee53e6d65e0bf37  sha_match=True  nrows=38119  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-05_M1_ASK.csv  b16fd03cf458afc0c18fa525dac6f1dc111f450fd1d26bed7d2b77240b2158cc  sha_match=True  nrows=38119  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-06_M1_BID.csv  b03a3f962b4978652735018dd10eb6ea19ccf4ddc49113d7b5ebed7743d3f9eb  sha_match=True  nrows=36710  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-06_M1_ASK.csv  20ea67bb32a4c177ec1416aea1fae6f74b6cb669e8d3420f7e09dbffc5db6ffa  sha_match=True  nrows=36710  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-07_M1_BID.csv  db1bfec4f0f3f3eb30f5b838d61e48f85e5170f5948fbde95d1496e44b463875  sha_match=True  nrows=36521  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-07_M1_ASK.csv  310293fa65bc5e312014659eb669aa8a3260823b2265df4a9d4ab4aa5193406c  sha_match=True  nrows=36521  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-08_M1_BID.csv  2bdd722fa5c966f0a8da926f5b159bbf22d359d271b8aabfd7a28c0f5ca0adda  sha_match=True  nrows=38142  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-08_M1_ASK.csv  5782b19099e1fce0054c78757fc12a81a16cb30a2b5119b46328bf4cf6d8a6f7  sha_match=True  nrows=38142  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-09_M1_BID.csv  e0dfeba8a318cf5445cbfcd7ff9c78946f40cf0f37f59438a84b02e93b15de7d  sha_match=True  nrows=36536  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-09_M1_ASK.csv  fb5a06b758f09878ae00d2cb7a813480bfa7e49631e577c5f9dc32e09ffce246  sha_match=True  nrows=36536  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-10_M1_BID.csv  8d6f0aa2d7b806a15ad8dfca438c199a733d3de5c445f1f5c76f480d4936d785  sha_match=True  nrows=36705  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-10_M1_ASK.csv  8626def121cdd2df57d997a2518b1256605107ca44a1c4f511329af16e5ff50d  sha_match=True  nrows=36705  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-11_M1_BID.csv  b33ea0ad890b939ae413a4c9b957637fecc8787246b88d1ada164e4ba8f56eff  sha_match=True  nrows=36948  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-11_M1_ASK.csv  c2b591857545656620bede65d244e2442e71312e5e7e23d9b0994ed0c920ed25  sha_match=True  nrows=36948  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-12_M1_BID.csv  55628b003809b25243be956cd72bcb7eb95a557f9e15f6ff8531218c91ef53d2  sha_match=True  nrows=36832  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2005-12_M1_ASK.csv  67489c41f52bc278b806e10ef8a46f586c5a2460bd415b7dbc7db10f27271c05  sha_match=True  nrows=36832  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-01_M1_BID.csv  6f375499283913c32d0a68a37799c7681ff6a9d7603d2fcc9e4eb91605c03a75  sha_match=True  nrows=38385  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-01_M1_ASK.csv  6dd0ab4be08041bbe4d87bef1b1b11567bcc5bf6bb0959b1df05c2e403d7c161  sha_match=True  nrows=38385  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-02_M1_BID.csv  81a11ada2afc726991df26ad4af85e29717372f6e6a6cf8ff3ab608142951821  sha_match=True  nrows=34076  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-02_M1_ASK.csv  cb0344ea5c006710bd3e1c39bca5374848e58713e8a092cdd6e1a4a73a447026  sha_match=True  nrows=34076  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-03_M1_BID.csv  d662333a1ed98f95ba029284ac4c010930a2e9ae859ebbfed903cf0cb91a7f7b  sha_match=True  nrows=38264  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-03_M1_ASK.csv  bdc338ea44bbc156da0cfedc7ed827fe32e6922ab90a8cd9181ea6fb09ff909d  sha_match=True  nrows=38264  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-04_M1_BID.csv  37ec336f358a051084a0fa0287f507f076878cfa60dd93b5257d517d2b00da84  sha_match=True  nrows=35269  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-04_M1_ASK.csv  85f1050d25dd283cf4b42fc8d7b230433eaca352ba71a6927d9c07d080c60526  sha_match=True  nrows=35269  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-05_M1_BID.csv  795765e16045abfab5d65be9267d2b54b7cbaaab9a69162c217015143dc9a763  sha_match=True  nrows=38145  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-05_M1_ASK.csv  f97b703d4d047412a58888686adb0e447f9c98aafb50ff5dcd97b15e551e0f03  sha_match=True  nrows=38145  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-06_M1_BID.csv  2da9e5e8a66489934ffd31bd2228105495e975a70751efdd8c68183df0efa7a6  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-06_M1_ASK.csv  b733c8413d7934723bd6d86475ee42303369ea2182e27687a26c16ed40f80410  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-07_M1_BID.csv  5d8968190f35f146cc75aac1e0be7da509c529861ebd29f123b0a0ad2160690b  sha_match=True  nrows=36712  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-07_M1_ASK.csv  b983a6753a5d89ece14b782fe7962232254036098f586f14350d11c6541a5cdf  sha_match=True  nrows=36712  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-08_M1_BID.csv  1b4a9f307e75db8d7260a6a9b54bc7debc1ec86d6f4f04edb959ae71c5646728  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-08_M1_ASK.csv  3ce9995267723037ccc9e739d5402cb769bed78328835466e5036db588d2862d  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-09_M1_BID.csv  6bbdb4536f4392074cfe2ceb3bf4b761607c8cd63e2a4ded8c44132510582f7c  sha_match=True  nrows=35097  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-09_M1_ASK.csv  e47c816b623e5c307a85c1f8d16f29e85f9f13b1e3f6b7afc69f4869fb0012fa  sha_match=True  nrows=35097  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-10_M1_BID.csv  296375863e6dc86cabd6edd9e340a28240ce57f745acc5604690a577be16ed6d  sha_match=True  nrows=38151  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-10_M1_ASK.csv  ae1d6e73d532346a1d929f15a92d0a4c874757cf0b6790a9ca5a8261166d4727  sha_match=True  nrows=38151  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-11_M1_BID.csv  9581b289e2a36581e27e8a8dbcc23ebca39722dd110e53f39be099aa875318cb  sha_match=True  nrows=36950  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-11_M1_ASK.csv  bf51d49d2667e02820f63438eb120a31bda1f5f973bf1883593d2dd7dd1ad8d0  sha_match=True  nrows=36950  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-12_M1_BID.csv  7bf594957cb105e14931c131c2c0aa78771e5868c5db55eae1f461a73b679068  sha_match=True  nrows=36823  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2006-12_M1_ASK.csv  15fdf883869c9e5435d8cb80d5bc4066ae47df845c4a9b36af991b0e6f53f4ca  sha_match=True  nrows=36823  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-01_M1_BID.csv  f9a107776a9b45388d7ca6e2d766cf71bebbcf3ebc4b6fd80c4c6e6a7425c373  sha_match=True  nrows=38396  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-01_M1_ASK.csv  6653e153227874050986e750adbca526ebb49aaf27316ef340b20d3a53247383  sha_match=True  nrows=38396  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-02_M1_BID.csv  68d6bb0dfee824417aac011e9f1727b1aa4d6df0b54f290cc9b8e796ee14992c  sha_match=True  nrows=34076  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-02_M1_ASK.csv  1782fb3ddfb062aa350f4b2094d49322ed41c6062329e1db6b1223f0cb95d305  sha_match=True  nrows=34076  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-03_M1_BID.csv  306661daac8ef8134387d55d0e6aa0b5120d3a33529a392f250e3119542424d3  sha_match=True  nrows=36660  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-03_M1_ASK.csv  ede95c711f0dee01e9a55b1e39cf19340a3aa437c4b02258463389db90fa3ac3  sha_match=True  nrows=36660  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-04_M1_BID.csv  858a5dbac6e591c978df03f4b9e88dc3065b4cad54bd1215b2cf9b36a27a5ed7  sha_match=True  nrows=36712  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-04_M1_ASK.csv  a8a3ea7687958ae294ebed189c52a331d03e13e8c4476cc490553b34b82aca4a  sha_match=True  nrows=36712  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-05_M1_BID.csv  f7023cac95dc1791a4803c40de81c52f0664f9a9d78768a95a4676e78d2daf95  sha_match=True  nrows=38153  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-05_M1_ASK.csv  ed4a3876c66e8e63dac486b8662f37252233ee64d940fc9e56e9fc4baf2f7f80  sha_match=True  nrows=38153  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-06_M1_BID.csv  343415ac6302cb8521c60303a58e33fb51718c715c55d94a064d975bda133ddc  sha_match=True  nrows=35085  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-06_M1_ASK.csv  4248dd1cbf997e8715915a6c29e6fe2b00e84ce978b9f55cfbd939b1a125c722  sha_match=True  nrows=35085  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-07_M1_BID.csv  740a8808675eb46e373180512623bdfbdc35e59eaedfc2f019c09706e881b6b7  sha_match=True  nrows=38155  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-07_M1_ASK.csv  e932b210123395d484d1d4ac3e4e6e27ac8c00be7bf622db700563f5e6eede0c  sha_match=True  nrows=38155  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-08_M1_BID.csv  16bce6c8855d2e679190e568c27867f87abe0b18261f19f8b79b8a023ef8faa9  sha_match=True  nrows=37971  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-08_M1_ASK.csv  0f095ff01778f1d86feb35a242c8434d513c6a131380535840e9595cf224abff  sha_match=True  nrows=37971  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-09_M1_BID.csv  e3b66d7993c6747eaa05cea82262ee6800551d9479ad1c92eeddfa936a6ef716  sha_match=True  nrows=35277  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-09_M1_ASK.csv  cd884274ee4af4d51ed2dbc6a9bc31574380963af4a84d59f180693f94c4c708  sha_match=True  nrows=35277  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-10_M1_BID.csv  10f16816b92bb6fe2c19b0f0beda5401d1ca01eda725e9bc7d4e955248fbb62a  sha_match=True  nrows=38157  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-10_M1_ASK.csv  94fd690c78035b734dcf63bd205f644c31e815e111562ad75838afaf2ad2b18a  sha_match=True  nrows=38157  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-11_M1_BID.csv  0043ba52a99e518ef0fe1cf9d9cd88b9f5fe3cc76174d86e9905b8506e7b7321  sha_match=True  nrows=36779  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-11_M1_ASK.csv  774909a5750171a0261ab201166a9bd3d3d0009f8efa0b2d2c69b5d572cbcd11  sha_match=True  nrows=36779  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-12_M1_BID.csv  990ca20efe9f346af4e04c7d2d5351420903871b77e38beb5582045e3b2ebb04  sha_match=True  nrows=36956  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2007-12_M1_ASK.csv  35fa32cd904a0a38a9d350ea4fbefa292086a48bbd4dba877d69c88673443f94  sha_match=True  nrows=36956  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-01_M1_BID.csv  500e4399a593c85df06cddb18d214f5cbcc75e4a9e613dd816149350029a991c  sha_match=True  nrows=38395  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-01_M1_ASK.csv  c89d97d0daba0ed546c5c834c4a46821464aaaaf09e0b18380bd2249bb577847  sha_match=True  nrows=38395  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-02_M1_BID.csv  c5bd5ed668f8dff5942ac9f5e649fab417ce6a6ffb5b7cca9d48ff4be5cc21bc  sha_match=True  nrows=35399  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-02_M1_ASK.csv  878cb3b1df9633bf64ad60847c2afccc1e9fe23291480a32afb1b2e6cba8bfb3  sha_match=True  nrows=35399  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-03_M1_BID.csv  be909df1e1dac5834b42d07bf93fbc06364430912bfb23969581697ac57bfe50  sha_match=True  nrows=36777  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-03_M1_ASK.csv  9afcca7f424acbf443d9aa8461d3c38b0b04ca5b66b33700ca0a69e184a9e6d1  sha_match=True  nrows=36777  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-04_M1_BID.csv  68d206444f9d1e6e080bd95136b9aac3893c54abd3828997660886e439c4614f  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-04_M1_ASK.csv  621f2eab88f3c7ebf1d4c1232f2e14edf7e773495c28a560965f083fb31cc275  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-05_M1_BID.csv  4420eedb1667f14d8b9ef524c584d8dbf09b41e5188d7f4bc9189413f3a03cc8  sha_match=True  nrows=36538  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-05_M1_ASK.csv  731b9555239b365b1758fbdd6aeb14cad528520aaf43b0b3bed15a462fbfa189  sha_match=True  nrows=36538  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-06_M1_BID.csv  d2a10f4398a9101f1c546459df24c035ec679ae74a3fb66378b31c7c15719712  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-06_M1_ASK.csv  018351c790136143fb1cb4ae735fea96eded5a3e204205b6364023b98c20dbc5  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-07_M1_BID.csv  26ddcf2671c14190fb34b813b1353e10f3bcc140329164159c7577c4a4a2b8c0  sha_match=True  nrows=38151  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-07_M1_ASK.csv  40f6a2bc8011ce715321766331be9dcd99e041b9c7f9abf3c38b265527ec715f  sha_match=True  nrows=38151  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-08_M1_BID.csv  dca7bd9eec7040840e183dc16025e09a585aedffdab7ef30b7d3d8884f0be36e  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-08_M1_ASK.csv  4d9fea76ad9ffaaf2b8e4c71a3c429bac8b16b1b7290423c91f103d5c06625b0  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-09_M1_BID.csv  f2b1dbce68db5e6bb32e53fbaa05327ae37234410f54d3cd11e0341a877c353a  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-09_M1_ASK.csv  9edfc7e61260eaaa3ec3f19e89f9459c62e56ffbd6faf0bcc1891977639f7bb4  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-10_M1_BID.csv  f0ca33f604a416cf1d95ccdb9bafe38700214d75d0e3f5e2b473bebd7bf5838f  sha_match=True  nrows=37979  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-10_M1_ASK.csv  8d0be831d63f6318e01d54f144837466e768f135ad7d0832c238ef8984ccebcf  sha_match=True  nrows=37979  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-11_M1_BID.csv  982c632890b5624c499b595d917219de29148bf8cc62d0d4c0382e8a1bfe94fb  sha_match=True  nrows=35518  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-11_M1_ASK.csv  fdb1270aa4babdfa6bb3eea3ee019a3b883055652a14697094e2e37a4d58852b  sha_match=True  nrows=35518  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-12_M1_BID.csv  05e4127f3bdc6239a5ec259c4b2b2bf3a0d2f1ef2ea1766b1355782dc93c2ed8  sha_match=True  nrows=38397  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2008-12_M1_ASK.csv  f38c148fa4ed39d00dfa5a9d341508868730095ed77414754edb2a15ebd119fb  sha_match=True  nrows=38397  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-01_M1_BID.csv  cbca4ac57642021818e52836cd9fe0bcf414d42c2baf6cb505a1f61a58bcb4fa  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-01_M1_ASK.csv  2e3addbb3d9882a29d5fcd68844af1d610542cc1a7a46cd5e26ab47a1225e40f  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-02_M1_BID.csv  1749e7969039a179c0699140b36dfaa229a1839e117fcb2870eaa3bbcdacafbc  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-02_M1_ASK.csv  50f1b1e301ac974d4ce74580947edb6c75a0cc00efd11f45c34c7cec8cb4d544  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-03_M1_BID.csv  b58c8f9f04fe5213501ff30b5c0d51cc8aa6f65c52040e93857551ea7f8580a3  sha_match=True  nrows=38219  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-03_M1_ASK.csv  b3e28e4105a233035cc90509b64aa167e5da7e2e38a310e31609e975ed9b2de6  sha_match=True  nrows=38219  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-04_M1_BID.csv  69004dc8b949a54f71f7e68d92fc0fa36f23d8729fdfbd754d3815e89df016c9  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-04_M1_ASK.csv  8edd898868a45d745f8c0afc4116781bdb8ad6904b383e1dbcc58c9f913fcae5  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-05_M1_BID.csv  16d66e47295607db2da2db274f1b9902511706d4777197478f01093e021457f8  sha_match=True  nrows=36537  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-05_M1_ASK.csv  b14d8333d8be57245aa5583b6b4fe2d34ad886f229b9eda590dd107de4f53c4d  sha_match=True  nrows=36537  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-06_M1_BID.csv  aa973686b9ee036b8daf1b7108b675c06fe6a4aad356035f1092568a8a735990  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-06_M1_ASK.csv  c0decb6c57370180cb035850ab46fe26b6bea80f075d5ea6881de33c8557b1c1  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-07_M1_BID.csv  2b4aa0732daaebda7750cf99f4ee12d56dd2f0c5b24e0ec20243e6713ff65fba  sha_match=True  nrows=37978  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-07_M1_ASK.csv  dd10dfa2d6e0b7a4087cd27d181efb26309e9aaf3645dc7676e736443c936830  sha_match=True  nrows=37978  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-08_M1_BID.csv  2f80bfed7358b075799a9b4c10c7fc6f9426ad6329b4c4686531475e2bbdba03  sha_match=True  nrows=36717  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-08_M1_ASK.csv  e4aa8bddeaf06b6e7c947adac296c2b4daf9927d3053ac2cd932f574fce214a3  sha_match=True  nrows=36717  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-09_M1_BID.csv  e90cf4d2af6e4241ae1e7bdf285a13c8d775219f88caa360cb4686110ab235e9  sha_match=True  nrows=36717  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-09_M1_ASK.csv  b293b8e5d820dbe91a8cc328d7a729300e80a9f575e088dedd72f68c0e00fb02  sha_match=True  nrows=36717  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-10_M1_BID.csv  d1b9ece2c8baac55cbcb593f1ea13c10ae63bfb3323d6788dec7b3e8c5f2c11d  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-10_M1_ASK.csv  5b8098aadc183d43727f9366d1cd3763990c895116a1d25535d9aaf8131cb146  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-11_M1_BID.csv  c101e5d573fbd47b1f4f5c4b92886236e389e647d80d6028c3e5d32a5686becb  sha_match=True  nrows=36954  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-11_M1_ASK.csv  180596a20e3222445b58ea9d15d8679240de0bb50aa0bd6fe065ba140d825805  sha_match=True  nrows=36954  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-12_M1_BID.csv  70ec8b8d43f07d621a05ec589819017db5bf18dabfd2335472bdf7d1e63a216e  sha_match=True  nrows=38397  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2009-12_M1_ASK.csv  7174a78236dd70500419aced1f59067282f72e454a8ce4da115c8eb37b9cdea4  sha_match=True  nrows=38397  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-01_M1_BID.csv  4594eeb45161491eac114df17c578217c562a6be2eb096356d5be06319b1b1a6  sha_match=True  nrows=36838  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-01_M1_ASK.csv  b9326416e414c25057f7b5b5180d75ed4f255ec5a2931f9e8fa2a6931b52f2d7  sha_match=True  nrows=36838  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-02_M1_BID.csv  1d5356197cfaef98bb6b2f959d35b277ce763b95f597e0755dfc66ef761dd566  sha_match=True  nrows=34079  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-02_M1_ASK.csv  5af75fd259030c5f2910d06c075241aaa3a283277074eaafeac0a01e688fc018  sha_match=True  nrows=34079  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-03_M1_BID.csv  4b9248e776791a82019be02e8dd5b55a8e9cf57715e8cde58fd4fa8244b92f69  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-03_M1_ASK.csv  afe97a38c1133e85ee1e19b0fa2a6e86be4942d34ed1c6b57713109055544e8a  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-04_M1_BID.csv  be18de7a06dd641b8779c4cf777bbb3018e0bc74d8ddb9ecee18dcdfe1c61571  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-04_M1_ASK.csv  e83e85219e059ee7befa1fb5eddf2b4c1f9771b38c938abd3dbc1a04dd239d03  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-05_M1_BID.csv  459e0689eff599a1d6bf0b4d1864ec6d5ad189aaacd41d0ac057e52df710be71  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-05_M1_ASK.csv  40ba54c31dbfa8dd1c3a2ae4bd511e0bf5ff4abbf074422854fdf70b2118d609  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-06_M1_BID.csv  e62ad4fcded622971a451c25f4058287236b1a5b50c115c2ff9b1fbd3f5616fa  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-06_M1_ASK.csv  f3d5b20fd893ba4885578da25df30a98bad61e1c9329a3337f9847a171c5bc7d  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-07_M1_BID.csv  dff8b8435c09555f03541a52340bab7cfd58b0846a75c7f17288b12110abae67  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-07_M1_ASK.csv  76178b8f4cb88b658e02f3f84d86eacdddfa80d95e2704b1ab05e727a1d10392  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-08_M1_BID.csv  86590617615bfe0ba44d84b46507e3d3e431644e25cefcd25cb6c333d71b9937  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-08_M1_ASK.csv  0512853490993a898f3b4afc9435552a55acdf8b0b4d34f691eb380255f2cd00  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-09_M1_BID.csv  45111a0a5219e7085e090d35f6d094f33b6cd4cbdc12b1b6345896393cf3c259  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-09_M1_ASK.csv  329a57370a9e09c2c932d4ca5ec7088607e38883075a453ee3a6941da7d91fe1  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-10_M1_BID.csv  d3e8908195191b2af700f7cbfccc4a2164a6d83a5727863e05ef36ea86db072e  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-10_M1_ASK.csv  eccb1c1aeec0dcd83a6b3263813c41a583a7ae6739195d0707c06b4aece3d9a1  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-11_M1_BID.csv  28f78ed2ea4488080acad878a983343ba119f15fe8e6de94660957a8d311b893  sha_match=True  nrows=36899  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-11_M1_ASK.csv  a184bc463a874ef9d079f4c18ce770c16fb171f676af926c2dc91262edee4ded  sha_match=True  nrows=36899  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-12_M1_BID.csv  ae0e9dc5139144de1b4eec4ec94cf63631cc879afd21af5c4cc152c576c5f65a  sha_match=True  nrows=38278  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2010-12_M1_ASK.csv  6dc102969ca558f42fac26b51253737f08d66f524c7cd45724c6228f624aec9f  sha_match=True  nrows=38278  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-01_M1_BID.csv  066cb11c61af4f52283db13db956394a6baf1c3976d6c40d2063b4e7530e80d6  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-01_M1_ASK.csv  ac0dd18aea5934055eef501613a138b327a52ec23e02058a553a97fa44146e11  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-02_M1_BID.csv  27e36d23c56c4dc9bd6fadd8b77f6e90c22a2bb6ad1b5a7828a52ed93ea5809e  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-02_M1_ASK.csv  01429ca280bb738852c17d4734b0a3ca9f05bc56fc97b3f13b7e66b9aa0e022e  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-03_M1_BID.csv  ee9e2ada96666dbac9bd6209017ca80462761ad86432cc0e8baf89278f279e28  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-03_M1_ASK.csv  73f1af3469bf0887675fda60c22190aef1fa62cc0135fb33f57cc7289406f28b  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-04_M1_BID.csv  e783fa1b7516c4c1ec6e5de136ceec727612dd9a31e04b1f3256ed728c6205d0  sha_match=True  nrows=35099  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-04_M1_ASK.csv  cf6ed53ac000884f6375369447560875056d7a555716ec284166c3694653911e  sha_match=True  nrows=35099  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-05_M1_BID.csv  7fbc7d179c4cb79b6b159fffdc5970584fab9ac78d35f961945e044a3836546c  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-05_M1_ASK.csv  00903ea2069bfe938711be8abecc6c9fb78b735cad8844bd03dcdbf10f1a46a7  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-06_M1_BID.csv  9d30f538945e7a270798d518161b39a63094d5a5e090c8b46674580883198fa1  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-06_M1_ASK.csv  29099021308408b9bb13795460696e583d2b72afe7d0d9274f3398f91a585683  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-07_M1_BID.csv  b9403f7dcbe7e3bf525e0709d6f689b5d66cdc0bf02563de5b22882487ae9a3d  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-07_M1_ASK.csv  10327bb3d667ca7589ed012d6037878d4d3f44289bf1d00e7ead0ddb296fec3b  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-08_M1_BID.csv  fe8c0e94e5840a2f12f8c855bf33cc47c4ee8856fa3de32f452029f6a4266cf4  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-08_M1_ASK.csv  1d9b41815fec1966706b5d66b32588981c553783a7dd1c8281ce04d26b25b9a3  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-09_M1_BID.csv  9e94d381023e017fb982013fe16416cde675878fb1ff6a879002719671b9c1f1  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-09_M1_ASK.csv  0fb9509797861964de95d5f507b9030d0af3eca0e33b7de1395f9f73b694c685  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-10_M1_BID.csv  0de3e47fd5fb0e58403adde6db34ba3cd33dc9a98fd884cb044802f2d10b195e  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-10_M1_ASK.csv  bb797c19a37765564fa3d952a334513a2e8ba7d9f8c9ad509d62b1d1cd06efcc  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-11_M1_BID.csv  63a61cc25436cfb690e91794241c9945867443610eb2e0477c60c2f60814bfe0  sha_match=True  nrows=36899  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-11_M1_ASK.csv  01200abe689a57bc204096392f952836ad6b51c231e661af9726763a48bcdfed  sha_match=True  nrows=36899  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-12_M1_BID.csv  88e07a0fdb5779be27596c651ec7edd2fe7105b1d2869faea8ec52df323aba8f  sha_match=True  nrows=35400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2011-12_M1_ASK.csv  70cd146f46bf641fa095a18cb19fd55c776193f3ffcaeef0225f233b104752da  sha_match=True  nrows=35400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-01_M1_BID.csv  3e489b433ae19a5cde98058aea416c2b7b830b673ef43566f9b372ed1aaf3169  sha_match=True  nrows=38347  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-01_M1_ASK.csv  34c319e92a3232596c1861749f2b12e5ca989890dbd73e8b66069cbf228cac90  sha_match=True  nrows=38347  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-02_M1_BID.csv  965bf8dd31ec20ec585390e7be6b926527e4b23cc0effad04b58a77619424d6f  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-02_M1_ASK.csv  043c487dfd3e309041a5d0015b7099a9f5c647e342acfafc4bc4c7de9733a560  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-03_M1_BID.csv  31c30dcbcaf1850c9527e598ad771e410721119dfd7f74036fbc8c023d6145f1  sha_match=True  nrows=36660  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-03_M1_ASK.csv  1983c6ae3573793a23294e90b3ff612b4ec5e346242b38e2ac97aaa98c260e3f  sha_match=True  nrows=36660  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-04_M1_BID.csv  17550b99dc552cb5dd2b4e003e40adde749767c080124d8d2ea1340443b17621  sha_match=True  nrows=36716  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-04_M1_ASK.csv  178f6b08780d6b62d4ca27f0adc5ce75f55d87396639db53e86c5b256ef86d60  sha_match=True  nrows=36716  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-05_M1_BID.csv  ca0f457f2d0620d6b56586f4b9c2d54eb719460cb857e547cde34a68cbcb0336  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-05_M1_ASK.csv  7456b17deb5f099a8dd24877b4851a2d934124ffb19d96c74a43e6da157c557d  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-06_M1_BID.csv  2899f6693582fa46f9f06026dfca3f688388c7b516c5ed85cf533df4223ab708  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-06_M1_ASK.csv  d9c7ee9f85045cf313a982f4c69b87c22877a8c2c1f6fdfd5e5fed04a61146af  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-07_M1_BID.csv  17536b2860c528235ec8f315832a0df61f392bd4013247918d5aa16917ea81bf  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-07_M1_ASK.csv  c65318f95c6ad06d8f1ed6a0c4a39f9a747e0248052fa4f20f930f0c66e766dd  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-08_M1_BID.csv  2e2d0ab42d91825e49f2b05a39973fb573a160c8cc125229c57b6dcd67a39ff1  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-08_M1_ASK.csv  df1f092d44eaffe19644ad4081d82f64cdadf4499db5a7ccd20915a1996a9ec4  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-09_M1_BID.csv  7afb00cfcf23855de4b49030848490b6ccc61d367a62bebcefa4aea10c3c1047  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-09_M1_ASK.csv  b1fee4000cbfdeab35cf115f49f43ead4489785f1b82d443d6897b5e9b1848ed  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-10_M1_BID.csv  31a1175cfa8a4261b830c81d34a2871b2b1be128ccb62d87a5f5bcfe524d4b1f  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-10_M1_ASK.csv  83333fa5e5cd0edc49f18dad62cdd84581b94c237edea85aedf1b96e15e3ef18  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-11_M1_BID.csv  b90c844aa79b0fccccc5c304cfaa6daa023ce43203ff25ef7dda1729221b2d46  sha_match=True  nrows=36780  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-11_M1_ASK.csv  409a96952b67642730337898c220d5ef7a32abf3c47a4430c58ce76966d3ba1a  sha_match=True  nrows=36780  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-12_M1_BID.csv  5d45dc0670348a9d658d9ebc37d30e977c8e2799384d286990b25838c6808e22  sha_match=True  nrows=35216  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2012-12_M1_ASK.csv  8f243be508148698f5c7e2dc8112b41753f0271b556df6ce248ecfd68fd7cd54  sha_match=True  nrows=35216  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-01_M1_BID.csv  3ab125dd9ee719642d667dd6d453b9ce59f4b92f300c4c6c2a206fb061925525  sha_match=True  nrows=38400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-01_M1_ASK.csv  47dc1d3a1bd09a774b25440c85eddffc52e41140d7f36cd7beb1913c835f4f2a  sha_match=True  nrows=38400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-02_M1_BID.csv  da4231be67a2640b7ef225ae3e31f98bf03f74ae62d2248b9bf5978eb0ac2c9e  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-02_M1_ASK.csv  147e21ba8a04a2afc0ac2ac3bc181df6ac9e17873f5f5de2cf40b02f9546741e  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-03_M1_BID.csv  036f894825a7d318f5f8fe539b952d6b1bf9a867b1187a7acf5f9650b87535e8  sha_match=True  nrows=35220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-03_M1_ASK.csv  c14f6aa032010e61a5dbaa8501cd76a3b3efdb323503cd4693a53fe316515e94  sha_match=True  nrows=35220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-04_M1_BID.csv  b55d8a5a543b4e670dfe39ae884807996c4b8db6e913153d86efb5ec6df899a6  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-04_M1_ASK.csv  af5e1ffb90dec4787b26cf35b29af0158f04c0789c231ad35df7f4f9e3ee5c60  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-05_M1_BID.csv  afef612a38494dfcd94b4af8101a39babb7cb101cd3a5c558175343efde3924d  sha_match=True  nrows=37958  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-05_M1_ASK.csv  f3dd3c5966bd94dbce69cb1eae38d358c3a68c232bd51fde79585e1917728f5d  sha_match=True  nrows=37958  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-06_M1_BID.csv  78e9817ed2ad340d919bbf2bdce44373fe1f7f414e35467ce06c2e4a1d01aa40  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-06_M1_ASK.csv  c5a07d39568fc1dd6b3d5f25108cbb0bba8aefb076f5297ecf79f548fcac294c  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-07_M1_BID.csv  0f712b5a78d718e2e32e64720f105f864a42aae7f620f293e822545383d99dc0  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-07_M1_ASK.csv  e0c809c1549011a1854f50c3273b2889468902e6e25fbf89d3bc281d65ccba05  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-08_M1_BID.csv  747573381b2141364a33c5d2fa6e9fcd4afb3055fb2b998c68b1322c6eb4c789  sha_match=True  nrows=36538  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-08_M1_ASK.csv  6a1683a4be4481560777d48c9b3d013d1a4238aaa293c28bf65b2c74f480474d  sha_match=True  nrows=36538  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-09_M1_BID.csv  ccb825a76666cc969805297118720bcdda47f9cec4e0d8f5c77752041ea3a98c  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-09_M1_ASK.csv  eba3351a0045bfc29dcff8a7bb0012940c3f6fa9304928a669bd6d1737f4493f  sha_match=True  nrows=36718  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-10_M1_BID.csv  711e17702828dc49780c278492816468df7daee3f15c599d5fab027a0e678986  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-10_M1_ASK.csv  0ec883d8ced5fc169bf21e3357070ced3e7a8ecfa1348f0f496d7d50d4994173  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-11_M1_BID.csv  5499cbe323fcdcae6248b11598df0f05a4e6800b321d3ab04d6ec46c0ef9bcd0  sha_match=True  nrows=35143  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-11_M1_ASK.csv  fab7d9b975cf0006888f3793c497e4020e073d6c9510adb6bfde1d4432eb31f8  sha_match=True  nrows=35143  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-12_M1_BID.csv  b297e255ecd97ed1de60afc8e23f71712cbe6c475de7e7199a420668c229b95b  sha_match=True  nrows=36510  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2013-12_M1_ASK.csv  714af4c65678a30e849ec2084bdea9a62f8448d59d25e58ce7ffb17455bc337e  sha_match=True  nrows=36510  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-01_M1_BID.csv  2c2dca5b48c3abc024ae6e8a9014dfefa7334be5cb8b760c1b7f21e392a56365  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-01_M1_ASK.csv  a55b03aa933f0668860c910cd150cd1566a50add5968b6b3f911e55553c69f76  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-02_M1_BID.csv  82f846c081c04c8365bdad461c7938cb03c44fc9ee1b23426d58401e4559e7c2  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-02_M1_ASK.csv  c565fced7a4f9195d656ce2a52817abf8b1c104d30b65ff30faad7afd38fe8e1  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-03_M1_BID.csv  69b8d74cf4a63f01d7f41d991653879ee5ac63f9b0ed7c002a0ae80fe78f0b31  sha_match=True  nrows=36780  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-03_M1_ASK.csv  36459c019803bbbe8b1dea34301b87fa7c25a6d5985b162fbb8dcab5d0f21e44  sha_match=True  nrows=36780  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-04_M1_BID.csv  48ca79b844a6bd34f7b17c15c9d7163ed77156b3415f5a1266e2d2b6a435d92e  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-04_M1_ASK.csv  3df832fc6bc9cb62d42fd69f71cfe38aad48e921e26da0f5123b3c4ca9488185  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-05_M1_BID.csv  bdc6205b1c1b65446d8336ebb9b894b011a51692b121a0b7e423b41cd90abeb4  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-05_M1_ASK.csv  817cceda1a9bc9cf5338e0836f8252f8c00d1cc227fd2ea6245a71c5a062bef9  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-06_M1_BID.csv  cbf97dd43400c36d17738c8018350b37e1b4b2c34fa8ee0abe65b2adaadf0398  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-06_M1_ASK.csv  60b8264dec5432034cd20693750892b43140347029441e8a2ccb7cdc1a7576b4  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-07_M1_BID.csv  69990659e8b5251fc743ae7c965f53717930530a673be0dd41f88defdbd7ddcd  sha_match=True  nrows=37921  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-07_M1_ASK.csv  60743f899ea1b0b070b43e6a58116d81082eb9ffee67cb4e0958678d77320e7d  sha_match=True  nrows=37921  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-08_M1_BID.csv  ce52493e333353e0663b5afa17d7c6779ecf8f6160eff3f7b6cbda4e648f000b  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-08_M1_ASK.csv  aba1738ed4d0aa8336c8fa2f60a004e76752afbec97c32765dffe0cca822df74  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-09_M1_BID.csv  b25cf49e5c66dda8ed9681bc63c4e56df12bfb13e5df42f3678ecdd343c77377  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-09_M1_ASK.csv  b1077235d8fc090dfd680373f3fa80a2b938188df2591de2189ade20e74b6167  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-10_M1_BID.csv  24f88aacd30a648e57c5d39a48968981e97ae0a3c0af2057da5a0f18c211825b  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-10_M1_ASK.csv  dc9c29ea67040e328845ba370d1c3fd39958d0a56de7ccefee0ede672ab4b294  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-11_M1_BID.csv  8038afd75320c44fcd64c7302e156716c88bb937aff1a1157ae587658608ddbe  sha_match=True  nrows=35325  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-11_M1_ASK.csv  12875d69833a3fc1aa8a119e55a5605e93f1b529f39534afb3ed94bbf433bd47  sha_match=True  nrows=35325  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-12_M1_BID.csv  3f47692cd44904f181cb521541caf8565cd853a2872739ed7efa49e8e2e9dade  sha_match=True  nrows=37965  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2014-12_M1_ASK.csv  6f012427c11d9e8ffe00d9d026409c1b3e33b502482e5c1f9fd72296730e0105  sha_match=True  nrows=37965  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-01_M1_BID.csv  5a15bc443a436a5d8904275e81ce1fe9e46b99157ae9fefdb6c6611e553cd3bb  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-01_M1_ASK.csv  21e46330c63a7b6b9496904bc9ee0e0a3aaa6d397a54b37070253e5f4c69f9b3  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-02_M1_BID.csv  74060bbb533f300b346616bbc12136dc16ec83f76d8d77d8fbb082dab12c6644  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-02_M1_ASK.csv  6ca18b8eeb1aa136d2f909a693d15202b09f1a1e8eb12747ae0cff462ad356d3  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-03_M1_BID.csv  a90a291644e46df2295ea538c952a7d1ee8808467425b7b4328a8ed9b5c8615a  sha_match=True  nrows=38220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-03_M1_ASK.csv  e4f4e66949925ad057cd738d3630d0ea0863cf057079c0aaf1d92b44d8e75868  sha_match=True  nrows=38220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-04_M1_BID.csv  f2ec312a12dd63b0e9bc37d7c7bcb16589521eae1a477acad5238bdc87c9029f  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-04_M1_ASK.csv  fc3b2340a4796e193b0d1b911c56cd9c422cacd5a13b808efde7a6c40db25a5d  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-05_M1_BID.csv  b2b341ff485c3473365f7f157132e2a0abfd8f578aa5bda93c2deb56b491e055  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-05_M1_ASK.csv  f9072b8842ecaf6c6f22b3aa67b62b020560a730c7587793321674d31d7e43f4  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-06_M1_BID.csv  841a2359d3d725c9276a9b8189bef87d2d36e98af651c775f1c8cf4336159fff  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-06_M1_ASK.csv  9f8d57fc05b09e0e3e571f80329650b97077f70925abec0dd2428e549101e411  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-07_M1_BID.csv  5d2cea18f88ec7ec3a334728f09b168f46e3994c02b3823e1d011fb8351c9aa9  sha_match=True  nrows=37741  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-07_M1_ASK.csv  efb51e10d93974440401475710a6a78ed295228b002e9833df2ae9263012d3db  sha_match=True  nrows=37741  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-08_M1_BID.csv  236ae9ac043061381efbce7f2544b3ba64c1efa3e2c609d900b277782fa971cb  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-08_M1_ASK.csv  594548a72273fd8844dc002a38fd5bfc4922de0c7f2664be3e0089ae61cd8be2  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-09_M1_BID.csv  938a34e303f8a929d3470f88bad75973ef72b15a2b5654545e75f65be48970aa  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-09_M1_ASK.csv  6868e167318153c4cddf2fc29787366ad9c6a7eed3e99ab7192ed9d817cd9336  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-10_M1_BID.csv  0c6678f6e9a38670f8c1e942fe63caa6e10dcae2f5d6a2a5438f8802f7adbc91  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-10_M1_ASK.csv  be391a1f4462daac9af6ba0cadca97395deb43483f5fbc6835a3b91df9395209  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-11_M1_BID.csv  7b98a988a6f44469ad8045c65255ffa78051c3308faf29170e273bce748f3a19  sha_match=True  nrows=36766  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-11_M1_ASK.csv  5d61724182912dcd351a4a9a6fcc76baf86596c07111c5ea8fbea2d5be5ccf1a  sha_match=True  nrows=36766  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-12_M1_BID.csv  4703a6591980eb25dd082f7d4aa25acd732730ab0bd1acfaebe83531def321cc  sha_match=True  nrows=36631  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2015-12_M1_ASK.csv  282a0faee482525be98e3f100209ae51026fdbd61de9b1425b8c4947552b46ff  sha_match=True  nrows=36631  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-01_M1_BID.csv  b5beca42003c4e6b5944a75e2fee57ed28957a8e261fd5d8c158cfeb6adedccc  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-01_M1_ASK.csv  91d94b30b1b6ce3314e9a8c551821b82e2b1ee59aa6d006ee05f2474a45980e2  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-02_M1_BID.csv  722f96f5d380f2253b8c2c2ece5d2da0e37a8d4875294a7ff0c6148f7f60e5b3  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-02_M1_ASK.csv  47d4c0c722da46cf98adfd5c467de4ef7b74334c2c84c46881cebf81287f0758  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-03_M1_BID.csv  62b75bee6fdffd9ae9f90fdbc0a14312f8e1910a5abad3c452213a7361c52ef6  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-03_M1_ASK.csv  45e3c19259b97322de397a1ead33a63965e3a17d6510068dfeece548ffb101ed  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-04_M1_BID.csv  9be9138edaffbebb0952a9722605c6f613651f40e6dd8490f1067c930725cf6e  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-04_M1_ASK.csv  4bce025c07aa96ada8027233b8cdb0ee5bcffeccd35d29d271bd3c198ec768b6  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-05_M1_BID.csv  ab3ffdb3c73346b8961fab253fbbfff53685cad5216d0f480a10858f4289451b  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-05_M1_ASK.csv  67f352f95f2ec70820aae523af992d23cc126361063be1893a935c50505a270d  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-06_M1_BID.csv  e0558e2bf456bf45338c444b0657f88619190a319c97b71117deaf7b5f7aac01  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-06_M1_ASK.csv  4093f3be1338647eb6adaac6e878124da7d6a2c3233a7f6cb9e522bc209a24e2  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-07_M1_BID.csv  1183e38dce2eaa60aef6fd22411375b8f1cabdafe41fb6966e6da1ed6dd31941  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-07_M1_ASK.csv  3c4abccdf553afd94b979b4e9a3ff893ef8d087913677a332c14e6ad5da7e382  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-08_M1_BID.csv  d91a2b0eacec735e7d269b664aeef65bc4bba62bd900d281ac705c6a7422b509  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-08_M1_ASK.csv  ed3993e85f2a25bcb1c9f0eff09d9a6b9c7248079b0b6528f107738e84f214dc  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-09_M1_BID.csv  841f710538857363dbff74520739cfdc36573d83a93b696065e3f59ce6ef2db1  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-09_M1_ASK.csv  cdecf256845504d97a869b5383c3280ed8a5990b773fa44f0dfca81bd364ad0b  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-10_M1_BID.csv  1a499639822cadb0d457723827e401998463fbd096b0f75d0ed351243672c196  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-10_M1_ASK.csv  c6ed2ee1f41fac9cfa31efcfb688be7d9efe6c04908b82457f7e1d4827c60dae  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-11_M1_BID.csv  53045666a2b61d0c3a81b13fc792dec2b7d4aab2916a6ac91f82086a50d45327  sha_match=True  nrows=36705  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-11_M1_ASK.csv  2138f69b3525946cc23a37785b68bacd973a733321be8b0b2a37a35b43c31dcf  sha_match=True  nrows=36705  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-12_M1_BID.csv  48b8a5a43f9e370d410f4a4c3ab8057b1d010d9f0e8b741627b52b8ea50ecf1d  sha_match=True  nrows=35400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2016-12_M1_ASK.csv  1eaa192202fb9dc0e0e2f2d51d64522830bd867889cf73a09669c791ab0c617a  sha_match=True  nrows=35400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-01_M1_BID.csv  bc0969cda15cbd219711c7bf8dff82fd88e461ebd0a70c2b25ece38d530d63b7  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-01_M1_ASK.csv  a70a7c4ba7b66322a33c51d5fad482e7b36234008f161cb226bf58e9ef5acc1e  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-02_M1_BID.csv  f0855585a921efa15efad2b7e4ea91332d554b682ed0f9fc313949b1f1919511  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-02_M1_ASK.csv  2cd5cb4e661cc8351d263e807cdc252abe54c5f5879f4bb5b1b997da4d852977  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-03_M1_BID.csv  d48e1f7b9f78712ca965de389c36a10bb88ddf4bde6191507dff46ff753869c1  sha_match=True  nrows=38100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-03_M1_ASK.csv  736efb6fcd8f47a29281d5db4ff39fbe3a9e838afd7eb61179232a54c7235c89  sha_match=True  nrows=38100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-04_M1_BID.csv  165d50b235eb8e8348bced8b1359c6ccc40df73ac3056f9db02e3c699d78f00c  sha_match=True  nrows=33838  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-04_M1_ASK.csv  f5ab3d2b392c697972e9cb1bb03d0c933da72bc15f316b070d159c29ca20ef22  sha_match=True  nrows=33838  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-05_M1_BID.csv  cce272be29cf25c19b3ceb2e0a9164e439d2150b2d26c5e9cff9585eb454ac89  sha_match=True  nrows=38158  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-05_M1_ASK.csv  499a7e39f9007afaf4fe3b19c696b239e614caaeaaf5b74305ba4b94eea59c7c  sha_match=True  nrows=38158  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-06_M1_BID.csv  a3df0d60969edc9ced9caf3016f2ce4d6429145ea74a05901de9aabe884d6f11  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-06_M1_ASK.csv  cbc5bb76561b93564de6c6d504493431a23c7e8aa23e9e9c017f89ff9b86ed4d  sha_match=True  nrows=36539  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-07_M1_BID.csv  c5df0791dab63923062cf6aa3b9e9b18cf85bb307ac52be43c7232ad8646596b  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-07_M1_ASK.csv  64acfe81e3eb6e0b51866e32d8928eeff5fbf69ed9c07326138a1034e2484069  sha_match=True  nrows=36719  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-08_M1_BID.csv  5a2874726e04242562c5a2a690c479960bfcc72a4ce17e5cf75809508bba7bf9  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-08_M1_ASK.csv  8de87a3f566db6423e48dd045bc931b92ee89099d12948496d7981a839441413  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-09_M1_BID.csv  b4f81d42ab406539cbc0aa93c749b75eb66d28f3b8984e754c591d812bc8829e  sha_match=True  nrows=35098  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-09_M1_ASK.csv  78500307575d057f26959629eaff46eb0c14d9082ab62c2d24a38896df441d26  sha_match=True  nrows=35098  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-10_M1_BID.csv  79685cc0ef3bce49233e95ae56dc44399d93dec0e9b3f7eab62fe84820c884d3  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-10_M1_ASK.csv  b371582eabc504d7730436df3aba2e7361d31fdc30e87d60c01dcd4e9072e25c  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-11_M1_BID.csv  d3ea4690a0f12de516c9f017ade4cb07a2c60693efcc796ec11f0c753cf85b92  sha_match=True  nrows=36703  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-11_M1_ASK.csv  65719074916abb01bfdb78da4c2bd2e5fb62c6584fb33a34f4b34d59f48ff63d  sha_match=True  nrows=36703  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-12_M1_BID.csv  12fd6376a716c8cf81c5e0ce29d71c63e82a72f49c826cd363c8c7fde5cf29a9  sha_match=True  nrows=33955  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2017-12_M1_ASK.csv  a95c0c78a104970e6f237bab4ad4bce0811e27c552cd28d1c8c48b4e3ff15dea  sha_match=True  nrows=33955  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-01_M1_BID.csv  cb095e93b002e9adc5181cc3abb6f1f63f8d3a13842d82e98915c0ed3dff005c  sha_match=True  nrows=38397  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-01_M1_ASK.csv  8f0c57e75d835ac0617fc8f0ed2ac885e42564c77f3d1f271522669ae33ba72c  sha_match=True  nrows=38397  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-02_M1_BID.csv  9c144c70bae7c5cd2a2c8e28ffb183b57bb3031486deadbdfd79806251131706  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-02_M1_ASK.csv  617c4f839ba49c646ab3597cfe9fecbdb4275a48a1ccccb58e571a34a6033dc2  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-03_M1_BID.csv  723c791c5da5436a215742a5dedbfd2bb9363d077bfdbf8bdc1ef0cbf466c05a  sha_match=True  nrows=35219  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-03_M1_ASK.csv  b0ea67b6d2faded46c2316350ec431aa6ad102b55a69ec660fc64640f999203c  sha_match=True  nrows=35219  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-04_M1_BID.csv  e85a84c23701a3fbf9139754419b445f7848536793d349774276c0735550740b  sha_match=True  nrows=36717  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-04_M1_ASK.csv  d09b8441e014eeca9e5c1e4e6692a7ad26ac8ebd1bfe03eea453322898eea03b  sha_match=True  nrows=36717  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-05_M1_BID.csv  36c3d079c1e1cb5fe90a7c68bcd26fa9998c28e053a9038aa25e7ee2f056334b  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-05_M1_ASK.csv  adb9ffef4dfd722237d1e7417a99d1e6f4601b1435d0a1a2213cdb0764e91efb  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-06_M1_BID.csv  412fbdfe1145661908f35e1fbb39a43900f5d46e9d5a6dc8e89dd935da2848cb  sha_match=True  nrows=35096  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-06_M1_ASK.csv  727aea65d48d53d143ddc512e4591b467feeb37e920ac2d486ff7fc88d465f60  sha_match=True  nrows=35096  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-07_M1_BID.csv  0529a58f1092830e19b0f024f771cbbda8be66f9a52597300c634a342e130570  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-07_M1_ASK.csv  98ee6c4423899feca0ac73ecfceb5eb540fe113b1d4a169b2db8c321c035964c  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-08_M1_BID.csv  badff037c7b847223bcd695b7e9ab731665b158efdbd57cebfafcf84570b97ea  sha_match=True  nrows=37975  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-08_M1_ASK.csv  c8c408586c12b3ca185a4584506954e584f13716dcb1a33ffa0eb2e14119803a  sha_match=True  nrows=37975  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-09_M1_BID.csv  21895ae66425b50e1f25efd5b34e07258cda60727135be8a23294de075e28b3e  sha_match=True  nrows=35276  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-09_M1_ASK.csv  56f6c02717a2bb2c923cdb9966f83cc09d2c8f9b6c63ba0e9c10b628c6038ec5  sha_match=True  nrows=35276  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-10_M1_BID.csv  f6c6589ea8629ac3d23224717f669b97267582ccfd3624ef9999daccd2c6aef8  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-10_M1_ASK.csv  3756955fe66879a2b84657ac6768626272a1f20962156f3dfa13e33f776d62d3  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-11_M1_BID.csv  53fb55c29cb0252425326d5172013ea23d766ab9452058b73041ab22654c8b88  sha_match=True  nrows=36584  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-11_M1_ASK.csv  712e0aeab955577e1fe201af1b66ff4f0aafb34dfd9b43c973871affce5f24a3  sha_match=True  nrows=36584  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-12_M1_BID.csv  ce0294bfbbb0bedd90d55ddccd5572e937deb988c2f6de6e8ea53642f06245ca  sha_match=True  nrows=36525  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2018-12_M1_ASK.csv  9d3b7ff8eb4fe7d30ed6a74ea5db4c37b19187617943fd122188f162c5948858  sha_match=True  nrows=36525  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-01_M1_BID.csv  f33a7ae9daab2ccc5e9b6022ed1a69e8e4264778842312217f0fca6cd6c6d085  sha_match=True  nrows=38400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-01_M1_ASK.csv  1017ce458e838bdb9c481b0f4575c48a80c832a43ac6b7eb35173a1169fbf7ef  sha_match=True  nrows=38400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-02_M1_BID.csv  b1b0e13330e49e82e66eaca2291d2773960a196a5f737a9aaec058ad03015ad1  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-02_M1_ASK.csv  d774eb6bed0849bf711c9b4127c59444cff2a1dff4a78c590a6f29ba19a8960d  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-03_M1_BID.csv  51bbbb8f91406b4abc467cf00dfa01276b469a049cffc35ee9b036c2aeb5dc8e  sha_match=True  nrows=36597  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-03_M1_ASK.csv  e07070b1bcbaa791ad576c9e860acd302519a7670c5cc391eddbd1c0580a7f61  sha_match=True  nrows=36597  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-04_M1_BID.csv  bd490c30b603236849f6e5144dddfe9dbbd3888af5f73cd8e3d65000033b93b2  sha_match=True  nrows=35275  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-04_M1_ASK.csv  6e2cfc6de2cd7082c79fddc1a5ba949dfe17399646de234cc72f45307a4fb9cf  sha_match=True  nrows=35275  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-05_M1_BID.csv  4f7ec74da81d460104b11b651ac1bc3446daebbf3c82c31063b8e8e3c312a89a  sha_match=True  nrows=37975  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-05_M1_ASK.csv  045bbb3bbb85cab537aa237c2b9a4e3e8076d6dae40ee37a53d63ba14c452e9f  sha_match=True  nrows=37975  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-06_M1_BID.csv  1e05b79e79f709dbd658035019594b4e74b4f19877eb3ead3287407d08041eca  sha_match=True  nrows=35277  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-06_M1_ASK.csv  c03853024f98491d53a69ead62e86eed81eec33b0c740bbf6d99f98bdfbb4613  sha_match=True  nrows=35277  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-07_M1_BID.csv  ffa8bcbdf6759f9fdfbd41034cfce63be82ac0ce46a7cf89fc188e79c09d3c52  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-07_M1_ASK.csv  97e40af2af4506b2edf68f8396682f738a07889baa5da56ccc74e8957d0dfae2  sha_match=True  nrows=38156  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-08_M1_BID.csv  0b6e3af62e445cd21c2efe421fd6ba1c517988ac7c979f9ac3153981914b4ddf  sha_match=True  nrows=36536  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-08_M1_ASK.csv  e9c58537a295a502fcbd0120bb929b453d25f167b8d715bed19318cba73bf148  sha_match=True  nrows=36536  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-09_M1_BID.csv  b6e08a090b0db2e41ab0e8a76b89522701d24c9fc5c5f7ee90a42d5d83a8f237  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-09_M1_ASK.csv  60814d5d0b6065940715ae95c417124885b2718a8e7dae15f1be7c0e11d939d3  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-10_M1_BID.csv  461944d67ae9a5e4ae6d374482b29b00bf2126fa114c3650af1daf16fcfd17fa  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-10_M1_ASK.csv  1ae0fa7987bcffd76505bca70ac369980946c093cea088c6853405e179fb6d71  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-11_M1_BID.csv  4bd32413a1f42c14957f20d293e766837dbb8c33152b5c887ad961b85b3d0a96  sha_match=True  nrows=35166  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-11_M1_ASK.csv  003427b9d611f5a4d634809bf2e64176b7e99208f69c048b5c61f7939274d79e  sha_match=True  nrows=35166  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-12_M1_BID.csv  8b7cc9ceaedaea14ba2082552b0889c259715af5b453a2de0503a8cc23430296  sha_match=True  nrows=37965  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2019-12_M1_ASK.csv  f6498509d78e6afc823d23286486706a84dfd18a1b546700b1d2367b275bea50  sha_match=True  nrows=37965  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-01_M1_BID.csv  45ef6e2ed40b75247576bcec0ab02ef7e19bf404b03956c935a421d248e183e0  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-01_M1_ASK.csv  7fedffc04e9932ec62a70d519134ac78aae8c65ac6c63494a0437b8992e5ab49  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-02_M1_BID.csv  8c25f602a22bf37b4fa413e05d17993d7f6367aff733e4456a22f0b19d1a7e16  sha_match=True  nrows=34079  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-02_M1_ASK.csv  dbf74b527008636a92b7469b9c3b053c3c1be49ecfa330f24c8d1bcf36d4f8e3  sha_match=True  nrows=34079  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-03_M1_BID.csv  9600c4c37e1ff3ebbee65868892a7ed4531ac241dd2617d9823c4e9174fe550b  sha_match=True  nrows=38220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-03_M1_ASK.csv  a7a170d797d84026a15bb09ca183b742e1f4b09bba7878f3265021090b760566  sha_match=True  nrows=38220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-04_M1_BID.csv  2595716bf619aef62ce02264a83be0dca826c76f35918def77b2050fa9231228  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-04_M1_ASK.csv  fd99d7a26ed2b9c5ff316f7e7b3cb87538afce83e31dd055fefe8ca194c57773  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-05_M1_BID.csv  8a6475463655cd265dbd826e6972638d52853bd2ed8ac764b3b97e8fb6fde111  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-05_M1_ASK.csv  9d5b20f37790bc6f535fb2cf12f5ce36558f95628ee2d6a3db61192774005f06  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-06_M1_BID.csv  5bbc1c848ce3cf6d388076dad05d7be0f0906db2132dda8090d18388d49d87c3  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-06_M1_ASK.csv  6acd006a910d8b90c344f284aa6c34fb0bd12d91bafd6f1295164a9129db55d7  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-07_M1_BID.csv  c21b88991d9e1ec5775a82376668ff9bc1c0207e0bae721a463ca35167a2b6a0  sha_match=True  nrows=37740  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-07_M1_ASK.csv  c1155efcdff9f0aadad710d57ce76480e92ef3c9c028cf03ea3f090150058f75  sha_match=True  nrows=37740  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-08_M1_BID.csv  e4233a12004c38f7b8d691c77a7a0058ea6c334093ea56f688f7c8c9a7cd9569  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-08_M1_ASK.csv  19cb16f583f34e53c04ac68c63407d90c51d11d2adee92e73ef5177771ac44d0  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-09_M1_BID.csv  9594669489e0bf18ccf6ab81e4f6172d42fc982164c57f0c9bb6f234a10e4eab  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-09_M1_ASK.csv  0b380e678bdf7a52fcf9a15146d4caa1d67f3a73e18527a13247a4e6dde03cb7  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-10_M1_BID.csv  6c39242cc36df6007665feb4fb499732603f8759ece1998a8ab2bca64deeacf7  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-10_M1_ASK.csv  35503c8a23837e157afab12f5ee34de30f44e3ec8744a497c803b6256768b6b2  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-11_M1_BID.csv  732678df4b8b0fc3739d3174ecb6233404915148fb2a839834d56c8ef42b3a0b  sha_match=True  nrows=36765  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-11_M1_ASK.csv  4a2ad6b5b69673f246c1c5194c35a9daf977d5ca4d7b51ee22a5e3561b80a95b  sha_match=True  nrows=36765  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-12_M1_BID.csv  b81db32b10780b179fdd95f043f049ad271a9b1cddc3b436d16c743d72316f02  sha_match=True  nrows=36645  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2020-12_M1_ASK.csv  73ce92350f7f560a4b85bf129568307aa6789486141767d635169208050ced6f  sha_match=True  nrows=36645  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-01_M1_BID.csv  fff72395812f58a9fe526a5ba37d50284d9ae2fc7fa42117a8282bf73a3f5281  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-01_M1_ASK.csv  53c63e2a8e97d9643005aec2a24fd4e670bfc01913f23703ab1f5f0cff26c14a  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-02_M1_BID.csv  6b2540795e541efc6cb864e9894b0480df506501a398fb214e8c90b6d2c37a5f  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-02_M1_ASK.csv  aa3df0321f3e4d49ec8a80b387e572f6e8ed038058de2cc27b5a8324a41b952a  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-03_M1_BID.csv  821c6b15453a1bf51fcdc951c4a4668302c91992408682e4917253abe4116245  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-03_M1_ASK.csv  c8b25ca3707774720033de13939dde7ae30d74f9b3510caec53b701dad583407  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-04_M1_BID.csv  bb55e2070a963fa5612d5cd1244ec664f0cb7c5aeff8f7dcace515d2dcfb917d  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-04_M1_ASK.csv  7f92e65f67f89f6ad17ef99162cffda3ceb7722184be263b64ff90f0dfd3c9ec  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-05_M1_BID.csv  ba565c5f78996580584e34407c0a9494ae6b61978ec8bbf1fd114fc496dcf43e  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-05_M1_ASK.csv  9a2010ce277defb36c962ff123d44e744ca88416f2aa7dde534d064588a66a81  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-06_M1_BID.csv  7013eaeb67267c8e047685a471cb4dd35a262641ace502d4d50d6e428d8bf431  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-06_M1_ASK.csv  6f98d807cfe32f06c94ed790a6dd0380d043bc90a7e98e945b00b13de0b0673e  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-07_M1_BID.csv  a1a00b44f248f91a455a0962350b25d9fc1e4e7f89fabdfcf1f829822ced47e9  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-07_M1_ASK.csv  d78d4b26b3e6c77abbe4a3c7211fed19b72a518b1720d1149ed75a3d7bc882f0  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-08_M1_BID.csv  08c30f0dbdffadad624fd5f52931203a47208fbb44d1076d778580dfe3416553  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-08_M1_ASK.csv  9e8d69af0a93582efb530e09712028e7c6cb0f8569332b2820e73240b091654d  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-09_M1_BID.csv  1d0f8e5287d0953defdd9c49bdfe06a700917f53dbb4fac1e8738bdea650e6b4  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-09_M1_ASK.csv  36146730745eeaaabff9f2c7875b5b75c00646e9aef5f330e9bbfdeefee107a3  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-10_M1_BID.csv  3e68432ee87b1bdd1127bd2314065e20aa59e448e8e9b30aee2bca494df968ec  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-10_M1_ASK.csv  75d5c30cb989ca1c39ce84aebe0f6d6e825ef37a9599420a3fc987555e1b6010  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-11_M1_BID.csv  7f5f62c0ba1046439a96b80644c17ae6705e2edc9d72ed33dfbd9faa19993d09  sha_match=True  nrows=36704  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-11_M1_ASK.csv  203c79248dc91c195e17eaf9584e86ac427509a10e5b550f7c77f7dfec6b2a14  sha_match=True  nrows=36704  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-12_M1_BID.csv  10ac307d2b05b2902b418a5a1a19f1b2de1c35096620dd3e654a3933d40c7cb9  sha_match=True  nrows=36839  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2021-12_M1_ASK.csv  277807a190bec904bf3995fa3c876dbcddd3e2025b297f6585b26ff907fc61b1  sha_match=True  nrows=36839  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-01_M1_BID.csv  b1bf0c904ec9fbf7e92cc690fdc9681740eef27c20be03517237edb4755239d6  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-01_M1_ASK.csv  9710ac0e1c243416e337158b06536380683e527e20d99ac92e65a41d5446b4ff  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-02_M1_BID.csv  f32b25335e6484d49fccb4c5c7a7f33f23b2ab9e2a014e21ff024470f3223a00  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-02_M1_ASK.csv  ecdb22b8bf5c0f19b7ce5b776d13b7d8c63114e808c2baf7d808878f9ad8e0f8  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-03_M1_BID.csv  6b8e97c1428d678eb60018b238d98804bbb476768f5b8670c0a12092b1c006b8  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-03_M1_ASK.csv  0784959827bfc60d52f13144b0ea68d74304176d04e0559703f12857b2262004  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-04_M1_BID.csv  58ef010fae3e1802b58e0b23df10cc872f13f7279cecfc5264c641e1f73cc9d7  sha_match=True  nrows=33659  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-04_M1_ASK.csv  ec0b45fa5f6e783e0caff5adf76742fbdca0177b90106c95187b18c9d5f92831  sha_match=True  nrows=33659  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-05_M1_BID.csv  1261ea112bab6345690a0371e35fe3c2a16fc29e2ad90b9efbca6d38b2edbcf9  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-05_M1_ASK.csv  4a93e1f5eeec30362282f72fb5912f8c8fcd4bbc0db24e6b0871d66e745519d8  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-06_M1_BID.csv  0900a568ad6f8d03524c5e7e853fb995b668ea61c2a7ea8726e5d879c71c7bc1  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-06_M1_ASK.csv  265e2bd4ca8ce06fba30dcb2ec078b69f831559814755318cc184e7c776b5c5e  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-07_M1_BID.csv  937c9f8f1e83bd78c6b8bf964b7441630ebc8aadf4d635d56cb283b94fa365ba  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-07_M1_ASK.csv  cee992c01c4654b8955b1b219d4da27e3e6c8b709c057dae44c768aecc182c99  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-08_M1_BID.csv  c0a56d59e94ba3d6dfc70c09457193964634501c7645f56f0f8bfa0506380478  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-08_M1_ASK.csv  c4b3df191281b2d8703919da9c36ffe4116787fe7e17614a3717a0b01ef4b284  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-09_M1_BID.csv  735a54ebb6d8caa22833c85990b983c09c7a064fd2c0d6ecd7944e9b8ee4f527  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-09_M1_ASK.csv  27cd51a942279536df2b0e2e4a5afc3777ee7f9c6f07a808055b7e9e88cf38f5  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-10_M1_BID.csv  ccd3b0cf3482d6832e5aa6dfdbc5819665c60cb2f646af306cb1c103ac00d2e0  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-10_M1_ASK.csv  03c7ad4156bde96bcb79d2701c362c0da374bc4a9fe7d32c63ebf0ff1c9fe44e  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-11_M1_BID.csv  f85020ab4a7ab2010c46839c8f115ef7596c94bb7ad01313b9be740f0a20f762  sha_match=True  nrows=36704  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-11_M1_ASK.csv  5fa353fbb1ac93e4e44cbb9c74531b4d8f51c2404f3cb03836dc30161b6b5d01  sha_match=True  nrows=36704  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-12_M1_BID.csv  745194b2dfe082fe1d0ca2dbb26dc5903ff51800f2e997ea13c37d7f5e130935  sha_match=True  nrows=35398  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2022-12_M1_ASK.csv  f7974f94df52a0c012bf586610eca15433d684eed8c0e2f8d291fd1c46ddeb76  sha_match=True  nrows=35398  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-01_M1_BID.csv  f8a67b3e83f9f1aef253dc9f68d130d1cf4e5c83aea75919c6331bd124743541  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-01_M1_ASK.csv  e49671534cefb940b610e6b85ff3264356436f5fdba47b4530ab53ac6a972a71  sha_match=True  nrows=36960  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-02_M1_BID.csv  eaee5ae86e0acac3e869fb88f9d9822632bd0f31783bd66c6d8820145d4f1bb7  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-02_M1_ASK.csv  44a9b222153263e2db5f3a2fd72c7249f16fe0478e9483509c553c253827369b  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-03_M1_BID.csv  a3c4de4c24b8695540a971b57f97d30df63ad40cb7e4a8fe28752b8eb639699b  sha_match=True  nrows=38100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-03_M1_ASK.csv  87e1cf237c99d3ba8feca7702bd401c6c83704ed80601e135d1b6b39ce5c321b  sha_match=True  nrows=38100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-04_M1_BID.csv  679476e511fca68b21e093a516a0b7ac77a555bc59a8560ca35419e208f56eb4  sha_match=True  nrows=33839  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-04_M1_ASK.csv  d9e3377df226a095b7c29ff6fdc23de39b6006ebc0f8cc9ba7c2f46b2e61d073  sha_match=True  nrows=33839  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-05_M1_BID.csv  72fdcc4d2e52ab6c5b390aa0b1b2565902f3e85d9390ae528875e5752e2a2290  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-05_M1_ASK.csv  d63e0098d62a18672d1bed995a261d54b6ae5d31a1bcb2599fb295c1c3c9cf36  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-06_M1_BID.csv  1b1c14017663ce86520594176060fd90cb71dd3cdcb0f3d33892f50feb918743  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-06_M1_ASK.csv  ad0b2d74fd05b3df5da4960b154135a92eb6bd8003daae1fe503bce8b490a2da  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-07_M1_BID.csv  df9f784d459ad517eb114ec47eec27f06a5f83119773a13dbfd28f8d4d7f855b  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-07_M1_ASK.csv  5fd9ba8b7293f36054ff033f039b2b375595c12e87d7eb9ae44f3ea66c7d286c  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-08_M1_BID.csv  355a0b3510977253ea981cc3bf727fe2c782238c47bb36a9642530cd4936e63a  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-08_M1_ASK.csv  36e0280256b0c387b5c0e8e649b16bcfa0d05afd247bbc79071935866f2f5cf8  sha_match=True  nrows=38159  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-09_M1_BID.csv  6de82a6664f5bd3b23b3ac50d77270ddb9e6d34023db46f2bfd43a63e5e0d143  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-09_M1_ASK.csv  eb10504ec03a743cc77b1be31feb09d2fe041f2a11e403a3b071c96fd98ac7b1  sha_match=True  nrows=35100  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-10_M1_BID.csv  99e6c0b0f77755fe882f83090956a913b502476f629f5a538c2bf9a7098d9030  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-10_M1_ASK.csv  53d904556dd71797bcdf327fd9f47ba543f5a7fd5e606be06840d64c31157d6c  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-11_M1_BID.csv  2cda475ed917c0f701d1d24bf4d812c65f518e0a61bcacbf8436eeb10667b600  sha_match=True  nrows=36644  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-11_M1_ASK.csv  3d479416895ce64f2725d287f1e9b0c63e2a294f9040fb054a4d85b82b29752f  sha_match=True  nrows=36644  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-12_M1_BID.csv  78da946d8ac19e341ea1e009507dc20637c51a8ab4a0402cdec134e90aa51136  sha_match=True  nrows=33958  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2023-12_M1_ASK.csv  88e718668649c4568ef0f039c3833930ba984035b38b470cf9806cb8b545047d  sha_match=True  nrows=33958  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-01_M1_BID.csv  af803391bdcfc06f12fab3244cc8faf3cbe34c14a7e7a0418f094a583b6a0024  sha_match=True  nrows=38400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-01_M1_ASK.csv  530fe6e3897f100960013950338c12a2b208d8c1ae8ffd4882cf8ae1dbb3283e  sha_match=True  nrows=38400  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-02_M1_BID.csv  1f0738098a58c7be58cbdc968ca49c1663ca0977fe207c99783330d18b6d4a37  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-02_M1_ASK.csv  24d85ee430d4c0e5534d2b332d4b95426da57b65d75329ad9cd0c148a3f51020  sha_match=True  nrows=35520  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-03_M1_BID.csv  c8f6855bb32e21a5cad18f3a3d9729f277f851c07b9b829793f7f5d6af471c8f  sha_match=True  nrows=35218  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-03_M1_ASK.csv  33bc677b7693113642a4fae6ce3e8cb8543f3e31f5d88b8e4ff6bf88404612db  sha_match=True  nrows=35218  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-04_M1_BID.csv  771fbc304fe6a392a5a779f5fce60664a4209c9d212f8bdf4c643cf369edba91  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-04_M1_ASK.csv  6baa03c1801de05a6cea39a36e5036a6392c178ec5f55307b02afd71ff01063c  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-05_M1_BID.csv  137e423c8de1a2229da726f38b74a155676ebf29b895be0322896af4d8fbab6b  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-05_M1_ASK.csv  4bad43cb1beac228b32717a7dda8420c0dfe5c3fc084fab3d22610c6820250ab  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-06_M1_BID.csv  f772dc736a5debce6a4486e4695855228a88d6addc468ec3953cedbf07ae3beb  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-06_M1_ASK.csv  0a43de30fe1d53f0e2bbb0d1a9bebadbd8adfe3afe21f97b40e9f1f0fc2df977  sha_match=True  nrows=35280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-07_M1_BID.csv  fc5ba972475242ae262f3bdf97029479bcba5334597aef404e1bc81cf8227247  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-07_M1_ASK.csv  83e73841d6674b16dd1972ecc7110a0de30a3930d7fe7fd859510988b77f33ab  sha_match=True  nrows=38160  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-08_M1_BID.csv  d67d3bf2a69940ade200a26f0d0a54d90335449d32a65bc35487ea48cf5e1fb7  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-08_M1_ASK.csv  89dee1d123491f2e860814cca652abee5f7443539b41954f4d80ce80da2f8281  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-09_M1_BID.csv  32df5ca3b3675a5434cbb62c7069b1845527e17d1635df684ed465fa0adfd9e5  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-09_M1_ASK.csv  a2a5d15982c9bd41cf936076557b4782ede0ad328c424b4f711627ff5318d410  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-10_M1_BID.csv  1bbff502a3e2b2b2f9b05a952514659eb1ac9e9db0c3da19311a99387168677d  sha_match=True  nrows=38106  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-10_M1_ASK.csv  b0ff29869ee28a79d99c8eeea4ed3353e0d424ab887911a42bfa048f594bbad6  sha_match=True  nrows=38106  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-11_M1_BID.csv  1b5b2b5e5eee21a7bc7bf404944fb6a256bbb8545051116577cddfa7df3f442a  sha_match=True  nrows=35204  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-11_M1_ASK.csv  2dfc0f37f98c91f0b9fea31fff29cb8b7eb4dff8c92d8aefa05b76eabe3113be  sha_match=True  nrows=35204  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-12_M1_BID.csv  9b3f376bc9ad6b257e7aa42acc432800a527377301c2ea00ce2e5f11d08a2fdf  sha_match=True  nrows=37962  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2024-12_M1_ASK.csv  952176a8bcf8379d23be18357c2d610cc6e76d75dad4947bd5275733c9ef2a9c  sha_match=True  nrows=37962  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-01_M1_BID.csv  2f2fa5229e52586d7ec8586a1e6eed0d83e5472ac83fd151b486e760b705f3f3  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-01_M1_ASK.csv  d0d562f3387530b7f4c165a3334aae229d5e127ff24e90424335b04b634c4d0a  sha_match=True  nrows=38280  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-02_M1_BID.csv  3e0aeae45bc00835e278673846be5ed0b2db4aae8246dbd384af03c9ce870612  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-02_M1_ASK.csv  6c746fe4583e5bc98e72ca21bbbc8a3cdb09c4ebc04e151d03a33ba712af6c96  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-03_M1_BID.csv  d9c7caf94c5362af84f8964a444606d5e4c039a1af5f6099df4852f1eb74b3f5  sha_match=True  nrows=36780  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-03_M1_ASK.csv  d13e19c1a5cb0e2d72f0bb554acba855a967f2b8f3791818f9b64821f98fc123  sha_match=True  nrows=36780  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-04_M1_BID.csv  7848bdee9a35a85d711f56e62c80900a7e9bea5ac4425b608677cfb71fe43f94  sha_match=True  nrows=35279  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-04_M1_ASK.csv  48dc5591c2aabce891315bb05b586ea1e35dce06c2d6beae65e215782321ed33  sha_match=True  nrows=35279  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-05_M1_BID.csv  9e500464ada5f86563ece29964e384bd632f9e690ec1ce436191acf1a098713f  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-05_M1_ASK.csv  a01ba75c5daee15b29a42cb22b0e68cdf387d0af5242b2dc06c325926d984fcc  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-06_M1_BID.csv  e844f42b4c0f06c03d4102dfaec5f3890de6d74b19bd2c3506eaae3317b1db98  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-06_M1_ASK.csv  2294fb3fa942400fd17c4e55829e65e3c7cc637a79d98ba5beb3891ba5fc3aef  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-07_M1_BID.csv  b61153c35442ebc429acdaf5a30a7ff56e077a2f5557bec2a3d2e0980f5997a5  sha_match=True  nrows=37919  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-07_M1_ASK.csv  fd62d13a65a3ce4877abf34f956944ef7f5a69d9aaf0f222ade0e0f6ad6b9431  sha_match=True  nrows=37919  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-08_M1_BID.csv  cc928c3dca9bfe9697a6206275cc9aec6d68c56713f90da5312c6d3c7cdae2e9  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-08_M1_ASK.csv  423acf8e99418a27433e98cf0aad129e4e33a877e4b376cdb4badb12ec79c1b0  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-09_M1_BID.csv  fe588026badfc4852bbc8ffde6e6a2d7bcdb628a0c4d8a2b64269fdf31f1b3a9  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-09_M1_ASK.csv  c0b7bb7aa5470c50ec2595bc5bb85aaa686774dc82ad5b2f97a67634fe5237a3  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-10_M1_BID.csv  c4b01040df00c03e876769aca03cf8b22f65f368f74cda9749f9940d162eff5c  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-10_M1_ASK.csv  0b90cf66c89990fec4afc64572104905df468eeb5fd8df102137f2ae2ee15abe  sha_match=True  nrows=37980  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-11_M1_BID.csv  9abb68d0f37c93c0f017e94f7188279d168254534138d28113adf32f8fade998  sha_match=True  nrows=35384  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-11_M1_ASK.csv  a07f71dd49760031c6fc427f863e5060e123bfc2fef32149b656230254e8e739  sha_match=True  nrows=35384  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-12_M1_BID.csv  1d64c5ddd53194b422643354129aae19953cf7dd66e6932cf32fb27fb93bc319  sha_match=True  nrows=37963  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2025-12_M1_ASK.csv  a3ed5a3c13fdcadeb64b489b3607b05fb991e1820644bd56bf7c4cc9b164a980  sha_match=True  nrows=37963  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-01_M1_BID.csv  a22ea167a371bbcdde2a975af1cf2e3c85385d21c0cb1d74927571e58e5483fe  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-01_M1_ASK.csv  784232cb7f9da0eb791aa19f9c9d207713be6d5d8c622c9f88b77bc0ce0f08a2  sha_match=True  nrows=36840  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-02_M1_BID.csv  0634065b9f36eb8399e8f340227ef93c06943355b3b1e55f3bc98c15636e56a5  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-02_M1_ASK.csv  e36c70257e869d504b8a89930b43087d377c3a9e0f749b45fc18beaf60fecfa7  sha_match=True  nrows=34080  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-03_M1_BID.csv  bc499555376aa84cd6974e5edd58e2f3633905c6d33ac2818fcf6d42ef09821b  sha_match=True  nrows=38220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-03_M1_ASK.csv  cd282df28af3d3402ad609b3a2886310dfa4a5b2fcf11549c37a6555a24330bc  sha_match=True  nrows=38220  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-04_M1_BID.csv  d825baf176d5d1fe547e076a1c07e093031d15bc953a63d979c19eca66f710b9  sha_match=True  nrows=35279  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-04_M1_ASK.csv  a216519074c2fcd6cb3663ec1adea8031ca2482e8b75f980dcf29065b90795e9  sha_match=True  nrows=35279  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-05_M1_BID.csv  3e99864f7578d25c94ca2b25ea02baf9d1610c135b15e56827a2153434ec492a  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-05_M1_ASK.csv  692a98a00652feaaa1b76114d56b7ab8b411bdca33890f1106465fd10d5a61f2  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-06_M1_BID.csv  4b0221ed79424227e3206e1a3a33470b652dcc2c6db355a8debcdf6db9e856e8  sha_match=True  nrows=36479  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-06_M1_ASK.csv  0d039c918867519fc461ace3523db717b58b3951d2be0e01264897e741e8f406  sha_match=True  nrows=36479  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-07_M1_BID.csv  7846a2b52d13db685331341c8b21c84c446cee71a581c12d09044d09efb2ce4b  sha_match=True  nrows=37739  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-07_M1_ASK.csv  72c751ad61dd874ba44405d251f14bea9ab788660de9c17740f5bed58b832c43  sha_match=True  nrows=37739  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-08_M1_BID.csv  74ce60177795a1c9654daa1c99b6e31409f4e334e1cceed54c3da6cdec62ee39  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-08_M1_ASK.csv  58074b6b004dcff9b0550904b93f5469099389b6f245b0c265bda78e42ebf100  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-09_M1_BID.csv  0ada33adc29887108a3e7360e61fa1045584829d1e42a811ae85aa23064a5f71  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-09_M1_ASK.csv  ea612b24c59d1ef3f820e6904b2f5896178b763574f119cfdf83831dba6dae5e  sha_match=True  nrows=36720  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-10_M1_BID.csv  4970b66773258849efd503d37d4426bad0f7a65989d0524ded0840cae56e1719  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-10_M1_ASK.csv  de819bf3b000a82bf4781da8bd5088fad64a3322ffe6e3ae0ba26a967eccf39e  sha_match=True  nrows=36540  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-11_M1_BID.csv  bbc9891e5bf5412eb87fcc000fe6de98ce5411075d85c07bf7021154698e5c3e  sha_match=True  nrows=36825  rows_match=True  invalid=0  dups=0  nonmono=0
- XAUUSD_2026-11_M1_ASK.csv  43aea8cadbbb0a931e4db6bdb963e1c92d30a7131b5b3ba766354ff54a3811c3  sha_match=True  nrows=36825  rows_match=True  invalid=0  dups=0  nonmono=0

## Checkpoint notes

- All 3396 timeframe files were validated in a single pass against recomputed expectations using corrected conventions.
- M1 validation previously completed and re-verified: 566 files, 0 SHA mismatches, 0 row mismatches, 0 invalid, 0 duplicates, 0 non-monotonic.
- Incomplete (single-tick) bars are expected at market-gap boundaries and are not errors; they are recorded per month/side/timeframe in progress JSON.
- W1 week boundaries across month boundaries are handled correctly via UTC Monday-week buckets; no double-counting or splitting detected across months.
- Raw M1 files are unchanged (immutable source).
- statuses: BACKTEST-READY candidate pending review of session/DST/holiday requirements and Kaggle credential binding.


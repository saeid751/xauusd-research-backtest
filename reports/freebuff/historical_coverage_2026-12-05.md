# Historical coverage status and plan (2003-2005)

This preserves the earlier project plan; nothing in it was cancelled.

## What actually exists today

In the repo worktree (`data/raw/dukascopy/`), **2003-05-05 .. 2003-10-31** is present with
**both sides**:

| month | bid rows | ask rows | first UTC | last UTC |
|---|---:|---:|---|---|
| 2003-05 | 9,189 | 9,189 | 2003-05-05T00:01Z | 2003-05-30T20:59Z |
| 2003-06 | 9,751 | 9,751 | 2003-06-02T00:01Z | 2003-06-30T23:58Z |
| 2003-07 | 10,568 | 10,568 | 2003-07-01T00:01Z | 2003-07-31T23:50Z |
| 2003-08 | 13,827 | 13,827 | 2003-08-01T00:05Z | 2003-08-31T23:58Z |
| 2003-09 | 16,083 | 16,083 | 2003-09-01T00:00Z | 2003-09-30T23:57Z |
| 2003-10 | 16,254 | 16,254 | 2003-10-01T00:00Z | 2003-10-31T21:41Z |
| **total** | **75,672** | **75,672** | | |

Also present: **2025-01** (30,197 rows, bid + ask) as a modern sample.

## What is missing in 2003-2005

- **2003-11-01 .. 2005-12-31: 26 months, zero files.**
- No D1/W1 for any historical range; the policy says D1 must come directly from Dukascopy
  (1999-06-03+), never built from M1.
- The 2003 months cover only part of the trading day (~9k-16k M1/month), so their coverage is
  thinner than 2025-2026 and must be reported as-is, not filled.

## Preserved plan (not executed)

1. 2003-05-05 -> 2005-01-01 (20 months)
2. 2005-01-01 -> 2010-01-01 (60 months)
3. 2010-01-01 -> 2020-01-01 (two 60-month runs)
4. 2020-01-01 -> today

No bulk download for 2003-2005 has been started. Before starting it, a coverage report and the
Ask provisioning method must be produced (this file plus `data/xauusd/SOURCE_AND_ASK.md`).

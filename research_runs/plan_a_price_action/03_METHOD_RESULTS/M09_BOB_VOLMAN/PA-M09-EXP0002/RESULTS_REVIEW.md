# PA-M09-EXP0002 — External 70-tick acquisition pilot result

## Verdict

**PILOT_PASS — DATA ACQUISITION ONLY.** The one-day Dukascopy XAUUSD quote feed was downloaded and converted into deterministic 70-tick Bid/Ask OHLC bars. No strategy signals or trading performance were tested.

## Evidence
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52836367658
- Run conclusion: success.
- Artifact ID: 18276725646.
- Artifact SHA-256: a1d346c2a3280c19496f5b6cffe169642d1d221dab489d963b916e285021905b.
- Tick source CSV SHA-256: a3b3e1fbf04b039e99f88d46662412b78d065a19eedd4e3ad14ffe1786f90653.
- Provider/package: Dukascopy XAUUSD, dukascopy-node v1.52.0.
- Window: 2024-01-15 00:00:00 UTC through 2024-01-16 00:00:00 UTC exclusive.
- 87,293 quote rows; columns timestamp, askPrice, bidPrice, askVolume, bidVolume.
- 1,247 complete 70-tick bars; 3 final tail ticks discarded; zero duplicate timestamps.
- First tick 00:00:00.124 UTC; last tick 23:59:58.572 UTC.
- Maximum intertick gap: 12,606,411 ms (about 3.50 hours). The pilot report did not retain the gap endpoints; the monthly pilot will report exact gap intervals and count all gaps over 15 minutes.

## Fidelity boundary

This is Dukascopy XAUUSD, not LiteFinance XAUUSD_l. It proves the download and 70-tick aggregation pipeline works on one UTC day; it does not prove complete historical coverage, broker-feed equivalence or Volman setup performance. The large intertick gap must be investigated in the monthly manifest before full-period use.

## Next stage
PA-M09-EXP0003 is testing the January 2024 monthly download and cross-chunk carry pipeline. Only after monthly gap and integrity review will the 2016–2024 external-feed archive be downloaded and tested.

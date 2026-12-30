# PA-M09-EXP0003 — One-month external tick archive pipeline pilot

Status: SUPERSEDED_BY_PA-M09-EXP0005. The full 108-month stream build includes monthly integrity checks, cross-month carry, gap manifests and 15-minute reset rules; a separate one-month pipeline run is no longer needed.

## Objective
Validate monthly Dukascopy XAUUSD tick acquisition, exact 70-tick grouping across chunks, carry across month boundaries, per-file SHA-256, and gap manifests before attempting the full 2016–2024 external-feed archive.

## Frozen pilot
- Provider: Dukascopy public quote API via dukascopy-node v1.52.0.
- Instrument: XAUUSD; external feed, not LiteFinance XAUUSD_l.
- Window: 2024-01-01 inclusive to 2024-02-01 exclusive (UTC).
- One monthly CSV, with Bid/Ask quote fields and volume columns where provider returns them.
- 70 consecutive quote rows per bar; carry incomplete groups between chunks and month files; discard only final tail at end of the full multi-month stream.
- Record raw CSV SHA-256, row counts, timestamp range, duplicate timestamps, max intertick gap, gaps >15 minutes, and exact 70-tick bar counts.

## Acceptance
- Monthly CSV exists and is nonempty.
- All rows pass positive Bid/Ask and Ask >= Bid checks.
- Timestamps are non-decreasing across the full file.
- Every bar has exactly 70 ticks.
- Cross-chunk carry test passes.
- Gap manifest is explicit; no missing periods are silently treated as continuous.
- External feed remains separate from broker-native LiteFinance data.

## Next stage
If this month passes, build the full 2016–2024 DEV/VAL archive in monthly chunks with pinned package version, per-month hashes, and gap manifests. Only after full archive QA, preregister a distinct Volman 70-tick setup experiment.

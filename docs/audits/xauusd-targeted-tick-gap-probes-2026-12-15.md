# XAUUSD targeted tick-source probes — 2026-12-15

## Purpose
Investigate selected residual expected-open M1 gaps from the v18 calendar audit. This is extraction/data-integrity work only. No strategy research or backtest.

## Baseline
The v18 calendar audit covers 283 monthly files through 2026-11:
- Dev 2016-2022: 139 expected-open M1 minutes missing.
- Validation 2023-2024: 57 expected-open M1 minutes missing.
- Lockbox 2025-2026: 0 expected-open M1 minutes missing.
- Three dated official-closure conflicts remain in 2012.
The full archive gate remains BLOCKED.

## Tick-source probes

| UTC hour | Tick file result | Interpretation |
|---|---|---|
| 2019-03-10 23:00 | HTTP 200; 6,314 compressed bytes; 30,100 decompressed bytes; 1,505 records of 20 bytes; first tick 23:00:00.115; last tick 23:59:59.645 | The source tick archive contains activity across the full hour while the M1 audit reports 60 expected-open minutes missing. This is a strong candidate for a recoverable M1 archive/extraction gap. No reconstruction or raw-file replacement has been performed. |
| 2024-10-09 23:00 | HTTP 200; 614 compressed bytes; 2,520 decompressed bytes; 126 records; first tick 23:00:00.135; last tick 23:05:51.001 | No ticks after 23:05:51 appear in this provider hour file. The 54-minute M1 gap remains unresolved: this evidence cannot distinguish genuine absence of ticks from a provider/feed outage. |
| 2017-04-21 20:00 | HEAD HTTP 200, 12,269 bytes; GET connection reset | Not parsed; retry required. |
| 2016-06-24 20:00 | HEAD connection reset | Not verified. |
| 2023-08-10 23:00 | HEAD HTTP 200, 5,860 bytes | Metadata only; not downloaded or parsed. |
| 2024-03-11 23:00 | HEAD HTTP 200, 10,091 bytes | Metadata only; not downloaded or parsed. |
| 2024-12-11 23:00 | HEAD HTTP 200, 10,897 bytes | Metadata only; not downloaded or parsed. |

## Interpretation and constraints
1. The 2019-03-10 hour is not explained by a market closure or a lack of ticks in the Dukascopy tick file. It should be reconstructed into a separate diagnostic artifact, then compared against an independent source and the original Bid/Ask schema before any derived dataset is changed.
2. The 2024-10-09 gap cannot be labelled a no-trade period solely from the Dukascopy file. An independent source is required to distinguish a market-data outage from a genuine no-tick interval.
3. Repeated one-minute gaps at the Friday session boundary must be checked against exact tick records and the provider's final-minute convention. Do not silently relax the session calendar to make the gate pass.
4. The 2017 and 2016 probes are incomplete because of connection resets.
5. The three 2012 holiday conflicts remain separate unresolved provenance issues.

## Safety and current status
- Probes were small and targeted.
- No raw M1 Bid/Ask file was overwritten or modified.
- No synthetic bars were inserted.
- No derived timeframe was rebuilt.
- No backtest was run.
- XAUUSD remains **BLOCKED** for full archive/backtest readiness until expected-open gaps and closure conflicts are resolved or formally excluded by a documented research-window policy.


## Attempted tick-to-M1 control (not completed)
The March 2019 Bid/Ask monthly files were referenced through the existing Kaggle manifest:
- BID: 2,069,879 bytes, 36,597 rows, SHA-256 `51bbbb8f91406b4abc467cf00dfa01276b469a049cffc35ee9b036c2aeb5dc8e`.
- ASK: 2,070,549 bytes, 36,597 rows, SHA-256 `e07070b1bcbaa791ad576c9e860acd302519a7670c5cc391eddbd1c0580a7f61`.

A read-only comparison attempt retrieved those monthly file bytes in memory, then timed out while fetching the adjacent `2019-03-10 22:00 UTC` tick file. No tick-to-M1 control comparison or reconstruction CSV was completed; no file was written to or changed in the raw archive. The price scale, tick aggregation, and volume mapping for the missing 23:00 hour therefore remain unverified.

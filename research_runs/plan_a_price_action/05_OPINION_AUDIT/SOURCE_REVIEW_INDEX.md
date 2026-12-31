# Opinion source index — Plan A

## Preserved source

- Original file: Library item `Pasted text(20261226-091732).txt`.
- GitHub verbatim copy: `research_runs/plan_a_price_action/05_OPINION_AUDIT/source_reviews/2026-12-26-independent-methodology-review-original.txt`.
- Source is preserved unchanged. It is a prior independent methodological review, not a backtest result and not proof of profitability.

## Action map

| Recommendation in source review | Current status | Evidence / next action |
|---|---|---|
| Executable pre-registration and candidate budget | PARTIAL / VIOLATION | Candidate rules and IDs are registered, but the accumulated universe is now 370 hypotheses, exceeding the source's suggested 300-candidate budget. Freeze new hypothesis creation until a new budget is explicitly registered. |
| One-use Validation and sealed Lockbox | PARTIAL | DEV/VAL split used; 2025+ lockbox not opened. Before any Lockbox run, hash code, parameters, candidate list and data manifest; use read-only inputs. |
| Block permutation / circular-shift null | NOT RUN | Implement matched session-preserving block shifts; IID permutation is prohibited for dependent returns. |
| Block-length sensitivity and automatic length selection | NOT RUN | Re-run dependent-series inference at block lengths 3/5/10/20 and evaluate Politis-White automatic selection. |
| DSR with effective number of independent trials (N_eff) | AUDIT REQUIRED | Inspect current DSR implementation and its N_eff estimation; raw candidate count is not automatically N_eff. |
| PBO interpretation | PARTIAL | PBO is reported alongside step-down/DSR; never use it as a standalone hypothesis test. |
| WFE interpretation | PARTIAL | Current WFE is explicitly a descriptive mean-R proxy; add absolute return/risk values and do not use WFE alone for acceptance. |
| Exact fill contract / next-bar entry / SL-first | PARTIAL | Plan A and G4 v3 engines have explicit rules; G4 v3 handles gap-through opening quotes. Independent engine parity is still required. |
| Episode-level clustering | PARTIAL | 60-minute same-direction grouping was computed for the 33-family supplemental trades. Extend 30/60/120-minute and parent-event grouping to all 370 hypotheses. |
| Portfolio overlap and cross-candidate concurrency | NOT RUN | Build portfolio-level replay with shared one-position and risk constraints across strategies; current per-candidate tests do not establish combined portfolio performance. |
| Ex-ante regime classification | NOT RUN | Build regime features from lagged data only and test interaction effects with block-bootstrap CI. |
| Separate BID feature basis and BID/ASK execution | PARTIAL | BID-only source archive; base uses zero spread and fixed 26/62-point cost stresses. Historical Ask/tick replay remains unavailable. |
| Null motif frequency / random baseline | NOT RUN | Compare motif frequency and performance against block-preserving nulls and matched random entries. |
| IC, DM, Clark-West and predictability tests | NOT RUN | Implement block-bootstrap IC and forecast-loss comparisons before approving data-mined motifs. |
| CPCV with purge and embargo | NOT RUN | Nested rolling-origin and CSCV/PBO exist; CPCV is still required as a separate selection diagnostic, not a Lockbox replacement. |
| Matrix Profile, SAX/SFA, Shapelets, DTW/MIMIC-DTW, TRACER | NOT RUN | Register each discovery family before execution; use null filtering, candidate budget and multiple-testing correction. |
| Simple baselines | PARTIAL | Some momentum, breakout, mean-reversion and trend proxies exist; add a matched random-entry baseline and ablation of each filter. |
| Multi-broker replication | NOT RUN | Only LiteFinance XAUUSD_l is currently tested. No edge can be claimed as broker-independent. |

## NDS and MetaFibo source availability

- MetaFibo source code and public-source audit were found in branch `research/metafibo-methods-spec-2026-12-24`; the original 142-month BID/ASK data branch is now absent. The new experiment uses the available 2016-2024 BID-only archive and is explicitly labeled a proxy.
- The exact original NDS text, URL, and entry/exit contract were not found in the inspected Library files, repository branches, opinion inbox or raw opinion documents. The three NDS-inspired rules in PA-MF-NDS-EXP0001 are authored proxies only; do not represent them as the original NDS method.
- The prior review file does not contain the original NDS method definition. If the original NDS source is later recovered, preserve it unchanged and register a new source-faithful experiment rather than silently modifying the proxies.

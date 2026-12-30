# PA-PA-GLOBAL-EXP0005 — Count discrepancy and supersession

The first expanded global workflow, run [52844539421](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52844539421), was expected to include 189 family/target hypotheses but its output contained only 174.

## Root cause

The M15 Naked Forex M5 experiment reused five family identifiers already used by the M15 H1 experiment. The global analyzer keys hypotheses by family and target, so it merged the M5 and H1 versions and removed 15 distinct M5 family/target hypotheses (5 families × 3 targets).

The DSR trial count was set to 189 while the statistical table contained 174; therefore this run is **not valid for final inference** and is superseded.

## Correction

- M5 family IDs are now namespaced as `naked_m5_*` in the strategy code.
- A no-redownload reprocessor rewrites only the family identifiers in the frozen trades/metrics artifact, then recomputes method-level statistics, rolling-origin and robustness with 18 trials.
- The global workflow will consume the corrected M5 artifact and must report exactly 189 distinct family/target hypotheses before any final conclusion is accepted.
- No trade prices, timestamps, stops, targets or PnL values are changed by the namespace reprocessing.

A subsequent orchestration attempt [52845300041](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845300041) failed at the TTE/Ledge artifact download because the wrong source run ID was supplied; no statistical steps ran. The workflow was corrected to use the verified run/artifact IDs and now enforces exactly 189 distinct keys before continuing. Corrected orchestration: [52845500170](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845500170).

The next orchestration [52845500170](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845500170) downloaded all earlier inputs but failed to find the corrected M15 M5 artifact because its source run ID was stale; no statistical steps ran. The source run ID has been corrected to 52845075837. The latest corrected orchestration is [52845705783](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52845705783).

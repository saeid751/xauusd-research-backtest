# Statistical Validation — HSSD Setup Discovery Failure Mission

Date: 2026-12-31

## Status

DSR, PBO, WFE, Romano-Wolf stepdown and CSCV PBO are implemented in
scripts/path_a/run_pa_robustness_diagnostics.py (plan-a branch). They were not
run on the candidates in this session because no candidate showed a robust edge
in the discovery screen (VAL sign agreement 45%, tiny effect sizes).

## Acceptance thresholds (unchanged)

- Expectancy > 0.05R
- CI lower bound > 0
- PF x 1.5 > 1.1
- DSR >= 0.95
- PBO <= 0.25
- WFE >= 0.5
- Minimum 300 OOS trades

## Next step

Run robustness diagnostics only after a method with consistent DEV/VAL signed
return and a tradable edge is identified.

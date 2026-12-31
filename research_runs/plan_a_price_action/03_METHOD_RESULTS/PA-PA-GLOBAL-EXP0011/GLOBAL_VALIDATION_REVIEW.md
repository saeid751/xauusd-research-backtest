# Plan A global price-action validation — PA-PA-GLOBAL-EXP0011 (321 hypotheses)

Date: 2026-12-31
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52870525966
Artifact: 18290423632 (plan-a-global-pa-statistics-20261231-exp0011-321), 77,997 bytes
Artifact ZIP SHA-256: b60b7fd446151437b09da3e159f879e1b9e7258847773c313ad8b22cc05d6973
Branch: research/plan-a-independent-hypothesis-tests-20261230

## Universe and integrity

- Exactly 321 unique family/target hypotheses were asserted by the workflow; assertion passed.
- Universe = prior 300 M01–M25 family/target hypotheses + 21 new M09 external 70-tick family/target hypotheses.
- The M09 seven 70-tick setups remain distinct from earlier M1 Volman proxies; no duplicate family IDs were introduced.
- DEV 2016–2022 used for inference; VAL 2023–2024 descriptive holdout only; 2025+ lockbox untouched.
- Workflow downloaded existing immutable artifacts; no second raw-data download was required.

## Multiple-testing and robustness results

- 64/321 simple DEV flags (n>=300, mean R>0, PF>1).
- Holm-adjusted p<0.05: **0/321**.
- Romano–Wolf stepdown survivors: YTC trend-pullback 3R (DEV n=3,186, mean +0.136R, p=0.0025) and 2R (DEV n=3,219, mean +0.093R, p=0.0130).
- DSR maximum: 0.9351 (YTC 3R), below the 0.95 gate; YTC 2R DSR 0.8031.
- CSCV PBO: 0.3770 across 252 valid 5-of-10 block combinations, above the 0.25 gate.
- Five rolling-origin folds selected a candidate 5/5; next-year gross positive in 3/5 and positive after 0.05R stress in only 2/5. Selected candidates changed across years; this is a limited family-selection diagnostic, not full parameter-level nested walk-forward.
- The YTC 2R/3R survivors still do not constitute approved setups: their VAL gross mean returns are only +0.016R/+0.035R and both turn negative under the 0.05R-per-trade stress (as recorded in prior global results). This global run's cost stresses remain generic R assumptions, not calibrated LiteFinance costs.

## M09 impact

- All 21 new M09 70-tick family/target variants had negative DEV and VAL means and zero positive DEV flags.
- Adding M09 changed the registered trial universe from 300 to 321, reduced the highest DSR from the previous 300-test result to 0.9351, and increased PBO from 0.4127 to 0.3770 (still above gate).
- M09 produced no Holm or Romano–Wolf survivor and no rolling-origin selection. Its detailed seven-setup review is separate at `03_METHOD_RESULTS/M09_BOB_VOLMAN/PA-M09-EXP0005/RESULTS_REVIEW.md`.

## Verdict

**NO APPROVED PROFITABLE SETUP.** The 321-hypothesis global correction found zero Holm-significant hypotheses. The only two Romano–Wolf survivors fail DSR/PBO gates and the previously recorded VAL 0.05R cost stress. Existing portfolio studies remain BID-only / zero-spread proxies; historical spread cost calibration is separately blocked by unverified `XAUUSD_l SYMBOL_POINT` and high-end spread anomalies. No lockbox data was used.

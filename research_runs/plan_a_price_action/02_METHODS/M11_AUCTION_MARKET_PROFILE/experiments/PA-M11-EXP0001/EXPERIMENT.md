# PA-M11-EXP0001 — TPO Market Profile OHLC-range proxy

Status: COMPLETED_PROVISIONAL — NOT_APPROVED. Results review: ../../../03_METHOD_RESULTS/M11_AUCTION_MARKET_PROFILE/PA-M11-EXP0001/RESULTS_REVIEW.md. Workflow 52836926114; artifact 18276358862.

## Objective
Test four independent prior-session TPO profile hypotheses using the frozen construction in ../METHOD_CONTRACT.md.

## Required outputs
- M1 source manifest and source hash verification;
- complete 30-minute bracket counts and daily POC/VAH/VAL profile table;
- signal counts by family;
- trades.csv, equity_curve.csv, metrics.csv and independent execution QA;
- DEV-only bootstrap/Holm review and descriptive VAL cost stress;
- NOT_APPROVED unless every global validation gate is met.

## Rejection criteria
Missing source month, invalid OHLC, incomplete bracket inclusion, lookahead in prior-session profile, noncausal signal, split leakage, session/daily-risk/stop violation or failing tests invalidate the run. No threshold relaxation.

## Result
To be appended after execution; no result is claimed at preregistration.

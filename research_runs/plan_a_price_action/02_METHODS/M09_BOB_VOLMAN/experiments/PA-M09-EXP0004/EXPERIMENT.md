# PA-M09-EXP0004 — Seven Bob Volman setup proxies on 70-tick bars

Status: PILOT_COMPLETED — NOT_VALIDATED. One-month VAL smoke test only; no DEV sample. Results review: ../../../03_METHOD_RESULTS/M09_BOB_VOLMAN/PA-M09-EXP0004/RESULTS_REVIEW.md. Full gap-reset 108-month study is PA-M09-EXP0005.

## Objective
Run seven separately labelled deterministic proxies for Bob Volman's seven named entry setups on complete 70-tick Bid/Ask quote bars:
DD, FB, SB, BB, RB, IRB and ARB.

Tipping Point is a trade-management/exit technique, not an entry setup. This pilot uses Plan A fixed-R exits for comparison and does not claim to reproduce Volman's Tipping Point management.

## Data
- Source: Dukascopy XAUUSD quote feed, external to LiteFinance XAUUSD_l.
- Input monthly 70-tick artifact: workflow 52837127599, artifact 18277215885.
- Window: January 2024 UTC only.
- Bar size: exactly 70 sequential quote updates; Bid/Ask OHLC retained.
- This month is inside the Plan A VAL calendar period but is not a full 2023–2024 holdout.

## Frozen proxies
See `scripts/path_a/run_m09_volman_70tick.py` and its unit tests. Each setup is a separate family, each target 1R/2R/3R is independent. No setup combination or parameter tuning is permitted.

## Execution
- Next 70-tick bar open; long entry Ask, short entry Bid.
- Stop based on last confirmed 70-tick swing; 0.5–2 ATR eligibility.
- Bid/Ask quote-side stop/target checks, stop-first if both touch in one bar.
- 0.5% risk, max two trades per New York day, daily stop -2R, London/NY AM windows, 16:00 ET exit.
- This is a fixed-R Plan A comparison, not native Volman exit management.

## Acceptance and interpretation
This pilot only verifies signal/portfolio plumbing on a small period. It cannot establish DEV edge or profitability. Full external-feed DEV 2016–2022 and VAL 2023–2024 tests are required after the full tick archive passes coverage/gap QA. External-feed results must remain separate from LiteFinance-native studies.

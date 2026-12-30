# Plan A Price Action — Current Status

Updated: 2026-12-30

## M01 Al Brooks-style method
- Method contract: `research_runs/plan_a_price_action/02_METHODS/M01_AL_BROOKS/METHOD_CONTRACT.md`.
- Engine: `scripts/path_a/run_brooks_price_action_study.py`.
- The engine is an explicit, testable approximation of selected Brooks concepts, not a complete reproduction of discretionary Brooks methodology.

### EXP0001 — initial v0.1 full-data run
- Workflow: [52780449357](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52780449357) — success.
- Artifact ID: `18253557748`; SHA-256: `d2b9b424fa1c0cd613afa0261085aa3494db49c83843c8db00f9a066f54f2d0e`.
- Code revision: `0823460107bef0f0604e74e03f7bf71042176179`.
- 108 M1 monthly files, 3,211,071 unique rows, 11 identical duplicates removed, 0 conflicting duplicate groups.
- 640,570 complete M5 bars, 131,964 signals across 7 families, 22,062 trades across 21 separate family/target/split portfolios.
- Execution-contract QA: 0 off-session entries, 0 stop/ATR violations, max 2 trades/day, daily realized minimum -2R, 0 overlapping positions per candidate, 0 split-boundary violations, 0 exits after 16:00 ET.
- 15/15 regression tests passed for the v0.1 run.
- Review: `research_runs/plan_a_price_action/03_METHOD_RESULTS/M01_AL_BROOKS/PA-M01-EXP0001/RESULTS_REVIEW.md`.
- Verdict: `PROVISIONAL_RESEARCH_ONLY — NOT_APPROVED`. H1/H2 3R had DEV mean +0.122R/PF 1.170 and VAL mean +0.137R/PF 1.191 (819/292 trades), but VAL max drawdown was 37R. No costs, news exclusion, ASK verification, multiple-testing correction or lockbox validation. These are not profitability claims.
- EXP0001's trading-range regime did not include the overlap condition in the method contract; its range-reversal results are not valid evidence for the corrected regime.

### EXP0002 — corrected v0.2 regime
- H1 range now requires both 10-bar directional efficiency <0.20 and 10-pair mean adjacent-H1 range Jaccard overlap >0.25.
- Exact regime definition and code audit fields are recorded in the method contract and engine.
- Code revision: `31c05d7383216ba46eb594f8c0bee8e100193ab8`.
- Unit-test workflow: [52781291929](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52781291929) — success, 16/16 tests passed.
- Full-data EXP0002 has not been run. The dedicated full-data workflow is now manual-dispatch only to prevent accidental archive re-downloads.
- EXP0002 requires a fresh explicit approval before transferring the 79.3 MB source archive again. No additional full-data transfer has been started.

## Separate nine-family reference screen
- Workflow [52779567095](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52779567095) — success.
- Artifact ID `18254065046`; review: `research_runs/plan_a_independent_hypothesis_tests_20261230/NINE_FAMILY_SESSION_SCREEN_REVIEW.md`.
- 31/108 DEV-only positive-mean flags; 21/31 also positive in VAL descriptively. This is not a portfolio backtest and does not establish an edge.

## Common limitations
- Source is BID-only; the zero-spread proxy follows the user's stated broker setting but is not independent ASK verification.
- Scheduled NFP/CPI/FOMC ±15-minute exclusion is not applied.
- No commission, slippage, swap, latency model, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- Keep Brooks, free discovery, path-aware discovery, YTC and all combinations in separate method/experiment folders.
- 2025+ lockbox remains untouched. Main branch has not been modified.

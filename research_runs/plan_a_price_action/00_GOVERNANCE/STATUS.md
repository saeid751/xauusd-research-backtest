# Plan A Price Action — Current Status

Updated: 2026-12-30

## M01 Al Brooks-style method
- Method contract: `research_runs/plan_a_price_action/02_METHODS/M01_AL_BROOKS/METHOD_CONTRACT.md`.
- Engine: `scripts/path_a/run_brooks_price_action_study.py`.
- Unit-test workflow: [52780449367](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52780449367) — success, 15/15 tests passed.
- Full-data workflow: [52780449357](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52780449357) — running at this update. The immutable source archive was downloaded and SHA-256 verified; the script execution step is still running. No M01 result artifact exists yet.
- Current code revision for the full-data run: `0823460107bef0f0604e74e03f7bf71042176179`.
- Initial engine includes causal H1 regime context, confirmed M15 swing structure, M5 setup triggers, M1 path execution, structural stops constrained to 0.5–2 ATR, 1R/2R/3R target variants, stop-first same-bar collisions, session filters, two-trade daily limit and -2R daily stop.
- This is an explicit approximation of selected Brooks concepts, not a complete reproduction of discretionary Brooks methodology.

## Separate nine-family reference screen
- Workflow [52779567095](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52779567095) — success.
- Artifact ID `18254065046`; review: `research_runs/plan_a_independent_hypothesis_tests_20261230/NINE_FAMILY_SESSION_SCREEN_REVIEW.md`.
- 31/108 DEV-only positive-mean flags; 21/31 also positive in VAL descriptively. This is not a portfolio backtest and does not establish an edge.

## Known limitations before any approval
- Source is BID-only; the zero-spread proxy follows the user's stated broker setting but is not independent ASK verification.
- Scheduled NFP/CPI/FOMC ±15-minute exclusion is not applied.
- No commission, slippage, swap, latency, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- Do not interpret preliminary outputs as live-trading advice or a profitability claim.
- Keep M01, free discovery, path-aware discovery, YTC and all combinations in separate method/experiment folders.

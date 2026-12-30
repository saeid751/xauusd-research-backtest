# PA-M09-EXP0004 — Seven-set-up 70-tick pilot result

## Verdict

**PILOT_COMPLETED — NOT A VALID PERFORMANCE TEST.** The seven independent Volman-style entry proxies executed on a single month of external Dukascopy XAUUSD 70-tick bars. The portfolio engine and Bid/Ask execution QA passed, but the sample is only January 2024 (VAL calendar year), contains no DEV observations, and uses the first monthly builder that allowed 70-tick groups to carry across inactivity gaps. It is superseded by the full-history gap-reset stream experiment PA-M09-EXP0005.

## Immutable evidence

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52838787560
- Conclusion: success.
- Code/run revision: 3c852c3f1d21a4ced3493a9700766174a6e4ea7d.
- Artifact ID: 18277096485.
- Artifact SHA-256: 7a2433b8104911d6edb55a6f93ca7770d172321c1903fbb5553643aefe7b6e58.
- Input tick archive: Dukascopy XAUUSD, January 2024, 3,059,497 quote rows.
- 43,707 complete 70-tick bars.
- 10,167 eligible signals across seven separate families.
- 636 simulated trades across the seven families and 1R/2R/3R targets.
- Zero execution QA violations.
- Bid/Ask spread preserved: long entry Ask and exit Bid; short entry Bid and exit Ask; stop-first collision.
- No DEV trades because only January 2024 data was supplied; the metrics table's DEV rows are empty by design.

## VAL-only pilot results

All 21 family/target combinations have only January 2024 VAL trades, with negative mean R in this one-month smoke test:

| Setup | VAL trades per target | Mean R range across 1R/2R/3R |
|---|---:|---:|
| DD — Double Doji | 8 | -0.625 to -0.500 |
| FB — First Break | 15 | -0.733 to -0.600 |
| SB — Second Break | 35 | -0.657 to -0.543 |
| BB — Block Break | 35 | -0.600 to -0.543 |
| RB — Range Break | 44 | -0.932 to -0.909 |
| IRB — Inside Range Break | 44 | -0.455 to -0.364 |
| ARB — Advanced Range Break | 31 | -0.516 to -0.355 |

This is not evidence that the full Volman method is unprofitable: the test is only one month, uses deterministic proxies, and is not broker-native. It does show the current proxies are not immediately positive in this small pilot.

## Critical fidelity caveat

The input 70-tick bars came from the first January monthly builder, which carried the 70-tick accumulator across long inactivity gaps. The subsequent gap audit identified normal 1-hour daily breaks, weekends and a 3.5-hour January 15 holiday closure. The full-history EXP0005 stream builder resets the 70-tick accumulator after gaps over 15 minutes and records every gap. The EXP0004 metrics must not be mixed with or treated as equivalent to EXP0005.

## Next stage
The full 108-month external-feed study PA-M09-EXP0005 is now running. It will cover DEV 2016–2022 and VAL 2023–2024, reset bars at >15-minute inactivity gaps, retain all per-month hashes/gap intervals, and run independent 7-family statistical and robustness reviews. Dukascopy remains an external feed, not LiteFinance XAUUSD_l.

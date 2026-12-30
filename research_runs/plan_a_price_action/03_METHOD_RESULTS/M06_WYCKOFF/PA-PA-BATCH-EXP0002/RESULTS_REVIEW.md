# Wyckoff — portfolio screen result

Experiment: PA-PA-BATCH-EXP0002  
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488  
Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`  
Source: 108 months of LiteFinance XAUUSD_l M1 BID; M5 signals, M1 execution.  

This is an OHLC proxy for selected setups, not a complete reproduction of discretionary methodology. Results are provisional and are not a profitability approval.

| Family | Split | Target | Trades | Mean R/trade | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|
| Wyckoff spring/upthrust proxy | DEV | 1R | 981 | -0.0031 | 0.994 | 53 |
| Wyckoff spring/upthrust proxy | DEV | 2R | 974 | -0.0175 | 0.974 | 86 |
| Wyckoff spring/upthrust proxy | DEV | 3R | 971 | 0.0340 | 1.046 | 78 |
| Wyckoff spring/upthrust proxy | VAL | 1R | 286 | -0.0629 | 0.882 | 25 |
| Wyckoff spring/upthrust proxy | VAL | 2R | 282 | -0.1596 | 0.778 | 51 |
| Wyckoff spring/upthrust proxy | VAL | 3R | 280 | -0.1143 | 0.853 | 43 |

## Interpretation

The spring/upthrust proxy is negative in VAL at all targets despite one positive DEV result. Volume/effort-result confirmation was unavailable; this is not a full Wyckoff test.

## Execution and limitations

- 123,990 trades across 17 families and 3 target variants; portfolio QA reported zero violations.
- One position per candidate; max two entries per New York day; daily stop -2R; London/NY AM sessions; 16:00 ET time exit; stop-first M1 collision rule.
- BID-only zero-spread proxy; no Ask-side verification, spread, commission, slippage, swap or latency.
- No NFP/CPI/FOMC exclusion, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- VAL is a descriptive holdout and must not be repeatedly optimized against.
- All 2025+ lockbox data remained unused.

## Verdict

`PROVISIONAL_SCREEN_ONLY — NOT_APPROVED`.

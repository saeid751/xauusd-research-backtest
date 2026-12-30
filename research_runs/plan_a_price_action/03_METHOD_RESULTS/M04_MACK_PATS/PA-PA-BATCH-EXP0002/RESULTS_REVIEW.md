# Mack / PATs — portfolio screen result

Experiment: PA-PA-BATCH-EXP0002  
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488  
Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`  
Source: 108 months of LiteFinance XAUUSD_l M1 BID; M5 signals, M1 execution.  

This is an OHLC proxy for selected setups, not a complete reproduction of discretionary methodology. Results are provisional and are not a profitability approval.

| Family | Split | Target | Trades | Mean R/trade | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|
| Mack second-entry proxy | DEV | 1R | 3542 | 0.0327 | 1.068 | 46 |
| Mack second-entry proxy | DEV | 2R | 3513 | 0.0606 | 1.094 | 46 |
| Mack second-entry proxy | DEV | 3R | 3488 | 0.0916 | 1.126 | 52 |
| Mack second-entry proxy | VAL | 1R | 1015 | -0.0108 | 0.979 | 42 |
| Mack second-entry proxy | VAL | 2R | 1007 | 0.0218 | 1.033 | 57 |
| Mack second-entry proxy | VAL | 3R | 998 | 0.0220 | 1.030 | 74 |

## Interpretation

Second-entry proxy is positive in DEV at all targets; VAL is slightly negative at 1R and only +0.022R at 2R/3R with PF near 1.03. Weak holdout evidence; not approved.

## Execution and limitations

- 123,990 trades across 17 families and 3 target variants; portfolio QA reported zero violations.
- One position per candidate; max two entries per New York day; daily stop -2R; London/NY AM sessions; 16:00 ET time exit; stop-first M1 collision rule.
- BID-only zero-spread proxy; no Ask-side verification, spread, commission, slippage, swap or latency.
- No NFP/CPI/FOMC exclusion, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- VAL is a descriptive holdout and must not be repeatedly optimized against.
- All 2025+ lockbox data remained unused.

## Verdict

`PROVISIONAL_SCREEN_ONLY — NOT_APPROVED`.

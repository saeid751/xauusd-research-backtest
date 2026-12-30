# Support and resistance price action — portfolio screen result

Experiment: PA-PA-BATCH-EXP0002  
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488  
Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`  
Source: 108 months of LiteFinance XAUUSD_l M1 BID; M5 signals, M1 execution.  

This is an OHLC proxy for selected setups, not a complete reproduction of discretionary methodology. Results are provisional and are not a profitability approval.

| Family | Split | Target | Trades | Mean R/trade | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|
| Market-structure break | DEV | 1R | 1014 | -0.0631 | 0.881 | 68 |
| Market-structure break | DEV | 2R | 988 | -0.0921 | 0.868 | 106 |
| Market-structure break | DEV | 3R | 981 | -0.0478 | 0.937 | 78 |
| Market-structure break | VAL | 1R | 343 | -0.0204 | 0.960 | 18 |
| Market-structure break | VAL | 2R | 337 | 0.0148 | 1.022 | 19 |
| Market-structure break | VAL | 3R | 333 | 0.0330 | 1.045 | 17 |
| S/R break-retest | DEV | 1R | 1007 | -0.0328 | 0.937 | 64 |
| S/R break-retest | DEV | 2R | 976 | -0.0410 | 0.940 | 83 |
| S/R break-retest | DEV | 3R | 968 | -0.0708 | 0.907 | 97.6 |
| S/R break-retest | VAL | 1R | 363 | -0.0523 | 0.901 | 31 |
| S/R break-retest | VAL | 2R | 350 | -0.0657 | 0.905 | 34 |
| S/R break-retest | VAL | 3R | 346 | -0.0867 | 0.888 | 43 |

## Interpretation

Both mechanical support/resistance families are negative or near-flat in DEV; market-structure break becomes mildly positive in VAL, while break-retest remains negative. No stable evidence.

## Execution and limitations

- 123,990 trades across 17 families and 3 target variants; portfolio QA reported zero violations.
- One position per candidate; max two entries per New York day; daily stop -2R; London/NY AM sessions; 16:00 ET time exit; stop-first M1 collision rule.
- BID-only zero-spread proxy; no Ask-side verification, spread, commission, slippage, swap or latency.
- No NFP/CPI/FOMC exclusion, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- VAL is a descriptive holdout and must not be repeatedly optimized against.
- All 2025+ lockbox data remained unused.

## Verdict

`PROVISIONAL_SCREEN_ONLY — NOT_APPROVED`.

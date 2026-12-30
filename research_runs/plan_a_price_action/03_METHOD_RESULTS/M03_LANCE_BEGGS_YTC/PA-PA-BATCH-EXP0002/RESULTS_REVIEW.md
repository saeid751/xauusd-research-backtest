# Lance Beggs / YTC — portfolio screen result

Experiment: PA-PA-BATCH-EXP0002  
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488  
Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`  
Source: 108 months of LiteFinance XAUUSD_l M1 BID; M5 signals, M1 execution.  

This is an OHLC proxy for selected setups, not a complete reproduction of discretionary methodology. Results are provisional and are not a profitability approval.

| Family | Split | Target | Trades | Mean R/trade | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|
| YTC trend pullback proxy | DEV | 1R | 3284 | 0.0445 | 1.093 | 33 |
| YTC trend pullback proxy | DEV | 2R | 3219 | 0.0932 | 1.147 | 35 |
| YTC trend pullback proxy | DEV | 3R | 3186 | 0.1363 | 1.190 | 36 |
| YTC trend pullback proxy | VAL | 1R | 945 | -0.0032 | 0.994 | 35 |
| YTC trend pullback proxy | VAL | 2R | 927 | 0.0162 | 1.024 | 29 |
| YTC trend pullback proxy | VAL | 3R | 916 | 0.0349 | 1.047 | 58 |

## Interpretation

The YTC trend-pullback proxy is positive in DEV at all targets, but VAL means are small (+0.016R at 2R and +0.035R at 3R) with PF only 1.024/1.047. It is a shortlist candidate for stricter validation, not an approved setup.

## Execution and limitations

- 123,990 trades across 17 families and 3 target variants; portfolio QA reported zero violations.
- One position per candidate; max two entries per New York day; daily stop -2R; London/NY AM sessions; 16:00 ET time exit; stop-first M1 collision rule.
- BID-only zero-spread proxy; no Ask-side verification, spread, commission, slippage, swap or latency.
- No NFP/CPI/FOMC exclusion, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- VAL is a descriptive holdout and must not be repeatedly optimized against.
- All 2025+ lockbox data remained unused.

## Verdict

`PROVISIONAL_SCREEN_ONLY — NOT_APPROVED`.

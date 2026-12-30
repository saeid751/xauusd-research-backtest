# Nial Fuller-style price action — portfolio screen result

Experiment: PA-PA-BATCH-EXP0002  
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488  
Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`  
Source: 108 months of LiteFinance XAUUSD_l M1 BID; M5 signals, M1 execution.  

This is an OHLC proxy for selected setups, not a complete reproduction of discretionary methodology. Results are provisional and are not a profitability approval.

| Family | Split | Target | Trades | Mean R/trade | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|
| Pin bar proxy | DEV | 1R | 1621 | -0.0524 | 0.900 | 93 |
| Pin bar proxy | DEV | 2R | 1592 | -0.0964 | 0.862 | 174.4 |
| Pin bar proxy | DEV | 3R | 1575 | -0.0636 | 0.917 | 180.1 |
| Pin bar proxy | VAL | 1R | 458 | 0.0044 | 1.009 | 16 |
| Pin bar proxy | VAL | 2R | 456 | 0.0197 | 1.030 | 24 |
| Pin bar proxy | VAL | 3R | 449 | 0.0067 | 1.009 | 30 |
| Fakey proxy | DEV | 1R | 993 | -0.0554 | 0.895 | 66 |
| Fakey proxy | DEV | 2R | 983 | -0.0009 | 0.999 | 53.9 |
| Fakey proxy | DEV | 3R | 975 | 0.0473 | 1.064 | 38.9 |
| Fakey proxy | VAL | 1R | 296 | -0.0405 | 0.922 | 29 |
| Fakey proxy | VAL | 2R | 290 | -0.0483 | 0.929 | 32 |
| Fakey proxy | VAL | 3R | 285 | -0.1719 | 0.783 | 58 |

## Interpretation

Pin-bar proxy is near-flat/slightly positive in VAL but negative in DEV; fakey proxy is negative in VAL at all targets. Engulfing is shared with M02 and must not be counted as independent evidence twice.

## Execution and limitations

- 123,990 trades across 17 families and 3 target variants; portfolio QA reported zero violations.
- One position per candidate; max two entries per New York day; daily stop -2R; London/NY AM sessions; 16:00 ET time exit; stop-first M1 collision rule.
- BID-only zero-spread proxy; no Ask-side verification, spread, commission, slippage, swap or latency.
- No NFP/CPI/FOMC exclusion, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- VAL is a descriptive holdout and must not be repeatedly optimized against.
- All 2025+ lockbox data remained unused.

## Verdict

`PROVISIONAL_SCREEN_ONLY — NOT_APPROVED`.

# Classical candle price action — portfolio screen result

Experiment: PA-PA-BATCH-EXP0002  
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488  
Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`  
Source: 108 months of LiteFinance XAUUSD_l M1 BID; M5 signals, M1 execution.  

This is an OHLC proxy for selected setups, not a complete reproduction of discretionary methodology. Results are provisional and are not a profitability approval.

| Family | Split | Target | Trades | Mean R/trade | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|
| Engulfing | DEV | 1R | 3563 | 0.0014 | 1.003 | 91 |
| Engulfing | DEV | 2R | 3544 | 0.0365 | 1.056 | 81 |
| Engulfing | DEV | 3R | 3528 | 0.0242 | 1.033 | 77 |
| Engulfing | VAL | 1R | 1023 | -0.0577 | 0.891 | 74 |
| Engulfing | VAL | 2R | 1021 | -0.0833 | 0.880 | 90 |
| Engulfing | VAL | 3R | 1015 | -0.0975 | 0.874 | 101 |
| Inside-bar breakout | DEV | 1R | 2369 | -0.0612 | 0.885 | 161 |
| Inside-bar breakout | DEV | 2R | 2325 | -0.0310 | 0.954 | 97 |
| Inside-bar breakout | DEV | 3R | 2298 | -0.0150 | 0.980 | 126 |
| Inside-bar breakout | VAL | 1R | 667 | -0.0255 | 0.950 | 36 |
| Inside-bar breakout | VAL | 2R | 653 | 0.0291 | 1.044 | 38 |
| Inside-bar breakout | VAL | 3R | 641 | 0.0359 | 1.048 | 33 |

## Interpretation

Engulfing is positive in DEV at 2R/3R but materially negative in VAL at all targets. Inside-bar breakout is negative in DEV; VAL is mildly positive only at 2R/3R. No stable edge is established.

## Execution and limitations

- 123,990 trades across 17 families and 3 target variants; portfolio QA reported zero violations.
- One position per candidate; max two entries per New York day; daily stop -2R; London/NY AM sessions; 16:00 ET time exit; stop-first M1 collision rule.
- BID-only zero-spread proxy; no Ask-side verification, spread, commission, slippage, swap or latency.
- No NFP/CPI/FOMC exclusion, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- VAL is a descriptive holdout and must not be repeatedly optimized against.
- All 2025+ lockbox data remained unused.

## Verdict

`PROVISIONAL_SCREEN_ONLY — NOT_APPROVED`.

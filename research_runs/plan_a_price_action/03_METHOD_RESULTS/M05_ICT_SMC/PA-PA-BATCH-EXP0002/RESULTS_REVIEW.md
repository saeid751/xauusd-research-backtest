# ICT / SMC — portfolio screen result

Experiment: PA-PA-BATCH-EXP0002  
Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52792153488  
Artifact ZIP SHA-256: `48993d517ab0cf0b21cc1f6f07fb40903a3bd2e33a2460378cbf30ea28447b7f`  
Source: 108 months of LiteFinance XAUUSD_l M1 BID; M5 signals, M1 execution.  

This is an OHLC proxy for selected setups, not a complete reproduction of discretionary methodology. Results are provisional and are not a profitability approval.

| Family | Split | Target | Trades | Mean R/trade | PF | Max DD (R) |
|---|---:|---:|---:|---:|---:|---:|
| Liquidity sweep reversal | DEV | 1R | 1403 | -0.0349 | 0.933 | 78 |
| Liquidity sweep reversal | DEV | 2R | 1396 | -0.0372 | 0.945 | 118 |
| Liquidity sweep reversal | DEV | 3R | 1393 | -0.0065 | 0.991 | 124 |
| Liquidity sweep reversal | VAL | 1R | 416 | -0.0192 | 0.962 | 24 |
| Liquidity sweep reversal | VAL | 2R | 414 | -0.0435 | 0.936 | 42 |
| Liquidity sweep reversal | VAL | 3R | 411 | -0.0365 | 0.952 | 52 |
| Geometric FVG continuation | DEV | 1R | 3516 | -0.0182 | 0.964 | 91 |
| Geometric FVG continuation | DEV | 2R | 3478 | -0.0083 | 0.988 | 72 |
| Geometric FVG continuation | DEV | 3R | 3456 | 0.0199 | 1.027 | 86.4 |
| Geometric FVG continuation | VAL | 1R | 1009 | 0.0109 | 1.022 | 44 |
| Geometric FVG continuation | VAL | 2R | 996 | 0.0633 | 1.098 | 45 |
| Geometric FVG continuation | VAL | 3R | 983 | 0.1047 | 1.145 | 54 |
| Displacement-qualified FVG | DEV | 1R | 2109 | 0.0251 | 1.052 | 38 |
| Displacement-qualified FVG | DEV | 2R | 2053 | 0.0283 | 1.043 | 55 |
| Displacement-qualified FVG | DEV | 3R | 2033 | 0.0604 | 1.082 | 51 |
| Displacement-qualified FVG | VAL | 1R | 605 | 0.0612 | 1.130 | 15 |
| Displacement-qualified FVG | VAL | 2R | 591 | 0.1574 | 1.256 | 23 |
| Displacement-qualified FVG | VAL | 3R | 578 | 0.1684 | 1.238 | 22 |
| Order-block retest | DEV | 1R | 368 | -0.0272 | 0.947 | 38 |
| Order-block retest | DEV | 2R | 366 | -0.0164 | 0.976 | 48 |
| Order-block retest | DEV | 3R | 365 | -0.0575 | 0.925 | 55 |
| Order-block retest | VAL | 1R | 89 | -0.1236 | 0.780 | 16 |
| Order-block retest | VAL | 2R | 89 | -0.2247 | 0.697 | 25 |
| Order-block retest | VAL | 3R | 89 | -0.1910 | 0.761 | 27 |
| SMC CHoCH proxy | DEV | 1R | 336 | -0.1250 | 0.778 | 56 |
| SMC CHoCH proxy | DEV | 2R | 332 | -0.0873 | 0.874 | 55 |
| SMC CHoCH proxy | DEV | 3R | 332 | -0.0056 | 0.993 | 35.9 |
| SMC CHoCH proxy | VAL | 1R | 116 | 0.0000 | 1.000 | 10 |
| SMC CHoCH proxy | VAL | 2R | 115 | -0.1913 | 0.738 | 27 |
| SMC CHoCH proxy | VAL | 3R | 114 | -0.1579 | 0.800 | 21 |

## Interpretation

The displacement-qualified FVG proxy is the strongest VAL result in this batch (+0.157R at 2R, PF 1.256; +0.168R at 3R, PF 1.238), with DEV also positive. However, it is one of many tested correlated variants without multiple-testing correction or costs, so it is only a candidate for independent robustness testing. Plain liquidity sweep, order-block retest and CHoCH proxies are negative/weak in VAL. Geometric FVG is positive in VAL but less strong.

## Execution and limitations

- 123,990 trades across 17 families and 3 target variants; portfolio QA reported zero violations.
- One position per candidate; max two entries per New York day; daily stop -2R; London/NY AM sessions; 16:00 ET time exit; stop-first M1 collision rule.
- BID-only zero-spread proxy; no Ask-side verification, spread, commission, slippage, swap or latency.
- No NFP/CPI/FOMC exclusion, nested walk-forward, multiple-testing correction, DSR/PBO/WFE or lockbox validation.
- VAL is a descriptive holdout and must not be repeatedly optimized against.
- All 2025+ lockbox data remained unused.

## Verdict

`PROVISIONAL_SCREEN_ONLY — NOT_APPROVED`.

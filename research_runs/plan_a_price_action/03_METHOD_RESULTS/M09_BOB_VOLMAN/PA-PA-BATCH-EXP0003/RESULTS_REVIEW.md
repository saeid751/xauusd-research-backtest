# M09 Bob Volman — PA-PA-BATCH-EXP0003 results

- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52795443770 (success).
- Artifact: `18260171949`, `plan-a-19-family-price-action-batch-20261230`.
- Artifact SHA-256: `41737aa890a69321774105983405ae938fb0261e32ca9a2abc96b75640cf4adc`.
- Source: 108 months of LiteFinance XAUUSD_l M1 BID; portfolio signals on M5 bars, M1 execution.
- These are explicitly simplified OHLC proxies. The original Volman 70-tick method is not replicated.

## Portfolio results

| Proxy | Target | DEV trades | DEV mean R | DEV PF | VAL trades | VAL mean R | VAL PF |
|---|---:|---:|---:|---:|---:|---:|---:|
| First Break after impulse/pullback | 1R | 146 | +0.0411 | 1.086 | 52 | +0.0769 | 1.167 |
| First Break after impulse/pullback | 2R | 145 | -0.0483 | 0.929 | 52 | -0.1346 | 0.811 |
| First Break after impulse/pullback | 3R | 145 | +0.0207 | 1.028 | 52 | 0.0000 | 1.000 |
| Tipping Point compression | 1R | 13 | +0.2308 | 1.600 | 2 | +1.0000 | inf |
| Tipping Point compression | 2R | 13 | -0.0769 | 0.889 | 2 | +2.0000 | inf |
| Tipping Point compression | 3R | 13 | +0.2308 | 1.333 | 2 | +3.0000 | inf |

Tipping Point's apparent VAL gains are only two trades; they are statistically unusable. First Break does not meet the 300-trade DEV screening minimum, and its 2R/3R variants are weak or negative. None of the M09 variants passed the DEV screen or Holm correction.

## Event-screen evidence

The 19-family event screen tested M1/M5/M15/H1 at 5/10/20-bar horizons, with 456 family/timeframe/horizon/split metric rows and 1,368 session-conditioned rows. For First Break, M1 DEV events were 16,190 and VAL events 4,983, with mean signed returns close to zero and slightly negative in DEV. For Tipping Point, M1 counts were 886 DEV and 143 VAL; VAL means were negative at all three horizons. M5 Tipping Point had only 32 VAL events and negative mean signed returns at all horizons. These are overlapping forward-event observations, not portfolio returns.

## Verdict

`PROXY_TESTED — NOT_APPROVED`. No evidence that the original tick-chart Volman method is profitable. A faithful test still requires tick-level data and a validated reconstruction of its 70-tick setup logic. Do not treat the two VAL Tipping Point trades as an edge.

# Plan A corrected first-pass review — 2026-12-30

## Provenance
- Workflow: [52731709780](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52731709780)
- Artifact: [18231329368](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52731709780/artifacts/18231329368)
- Artifact SHA-256: `506ef37da8e5cfb006ce4fae8b264345532923cfe29a123dff682a5c9a7c73a4`
- Immutable source archive SHA-256 verified in runner: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`
- 108 monthly files, 3,211,082 raw rows, 11 identical cross-month duplicate copies removed, 3,211,071 unique rows, zero conflicting duplicate groups.

## Corrected methodology
Six independent signal families were screened on M1/M5/M15/H1 with 5/10/20 observed-bar horizons. Entry is next observed bar Open; exit is the horizon-th observed bar Close. Entry and exit are both constrained to the same DEV or VAL split. DEV-only positive-mean flags are screening indicators, not strategy approvals. VAL is descriptive only.

## Main observations
- 144 metric rows and 72 DEV screen rows.
- 26/72 DEV screen flags positive; 19/72 also have positive VAL mean, viewed only after the DEV screen was frozen.
- Strongest descriptive VAL means by timeframe:
  - H1 trend pullback, 20 bars: +0.0267% mean, -0.0053% median, 49.67% wins, 2,277 events. Its DEV mean is negative, so it does not pass the DEV-only screen.
  - H1 market-structure break, 20 bars: +0.0180% mean, +0.0031% median, 50.17% wins, 1,182 events; DEV mean +0.0298%.
  - M15 mean-reversion Z=2, 20 bars: +0.0037% mean, +0.0089% median, 51.32% wins, 6,193 events; DEV mean is slightly negative, so it does not pass the DEV-only screen.
  - M5 liquidity-sweep reversal, 20 bars: +0.0020% mean, +0.0052% median, 51.38% wins, 16,262 events; DEV mean +0.0043%.
- M1 results are extremely small in percentage terms; the better-looking M1 candidates do not establish an edge after costs.
- Some DEV-positive families reverse in VAL (e.g. H1 volatility expansion and M15 liquidity sweep at shorter horizons), demonstrating regime sensitivity.

## Interpretation and controls
These are overlapping event returns, not independent samples and not a portfolio simulation. Mean returns are small relative to event-return standard deviations; repeated overlapping observations can make raw event counts misleading. BID-only results omit Ask-side execution and all trading costs. No SL/TP, stop-first logic, daily risk controls, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, confidence intervals, or untouched lockbox test was run. Therefore no profitability claim or live-trading recommendation is justified.

## Next Plan A work
1. Add and test further independent hypotheses: explicit Order Block definitions, classical price-action structures, session-conditioned variants, volatility/regime-conditioned variants, and scheduled-news exclusions.
2. Keep each family independently specified with causal signal timestamp, next-observed-bar execution, exact horizon, and split-safe event filtering.
3. Avoid selecting on VAL; perform development-only family screening and reserve a new independent validation stage after the hypothesis universe and contracts are frozen.
4. Only after independent screens, construct limited combinations and executable bid/ask-aware SL/TP portfolio tests with costs, daily loss controls, overlap handling, and multiple-testing correction.

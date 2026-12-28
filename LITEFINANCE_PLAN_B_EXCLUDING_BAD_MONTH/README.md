# LITEFINANCE_PLAN_B_EXCLUDING_BAD_MONTH

Canonical index for the isolated LiteFinance XAUUSD_l Path B study.

## Scope

- Source: verified GitHub Release `litefinance-xauusd-l-20261228`.
- 188 monthly source files found; only `2012-03` excluded; 187 staged files retained.
- 163 months loaded for historical/DEV/VAL discovery (2011-05 through 2024-12).
- 24 months (2025-01 through 2026-12) intentionally excluded as the untouched lockbox.
- No Dukascopy data used. Raw Release data was not modified.

## Results

- Discovery: 78,970 line-series motifs across nine timeframes.
- Candle expansion: 801 common DEV/VAL signatures, 11 preliminary candidates, 3,204 matched candle examples.
- Full occurrence: 14,994 exact-correlation accepted occurrences across 11 candidates.
- Conclusion: no candidate met the minimum positive-mean plus 55%-positive-outcome condition in both DEV and VAL; no stable positive edge was found.

## Detailed evidence

- Discovery workflow run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52269371056 (artifact: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52269371056/artifacts/18042236421)
- Candle-profile workflow run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52275925842 (artifact: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52275925842/artifacts/18041977325)
- Full-occurrence workflow run: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52276181402 (artifact: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52276181402/artifacts/18042466812)
- Candle-profile reports: [reports/path_b_litefinance/candle_expansion](../reports/path_b_litefinance/candle_expansion/)
- Full-occurrence reports: [reports/path_b_litefinance/full_occurrence_expansion](../reports/path_b_litefinance/full_occurrence_expansion/)

See the detailed [full-occurrence assessment](../reports/path_b_litefinance/full_occurrence_expansion/full_occurrence_assessment.md).

## Important limitations

This is diagnostic motif discovery, not an executable or validated trading strategy. The source is single-quote OHLC; no Bid/Ask execution, costs, SL/TP, multiple-testing correction, nested walk-forward, DSR/PBO/WFE, or lockbox test was run. VAL was used in candidate screening and is selection-biased. H4/D1 use 60h/96h continuity thresholds to bridge market closures; although weekend-bridging self-tests passed and no bars were synthesized, shorter data outages may also be bridged. Do not treat any candidate as a profitable setup.

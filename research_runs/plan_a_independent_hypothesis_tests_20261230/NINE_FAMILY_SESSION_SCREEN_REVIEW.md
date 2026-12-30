# Nine-family Plan A reference screen — full-data review

## Provenance
- Workflow run: [52779567095](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52779567095) — success.
- Artifact ID: `18254065046`; artifact ZIP SHA-256: `fc2757d79c3a6d43c71277631cb0154f3900c27c3e4b54a2774bf5a11aa7f101`.
- Source archive: 79,310,569 bytes; SHA-256 verified by the runner: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.
- Coverage: 108 monthly M1 files, 2016-01 through 2024-12; 3,211,082 source rows; 11 identical cross-month duplicate copies removed; 3,211,071 unique rows; zero conflicting duplicate groups.
- Lockbox 2025+ excluded.

## Screen scope
- 9 families × 4 timeframes (M1/M5/M15/H1) × 3 horizons (5/10/20 observed bars) × 2 splits (DEV/VAL) = 216 metric rows.
- 108 DEV-only candidate-screen rows.
- 648 session-conditioned rows: 108 per split/session bucket.
- DEV: 2016–2022; VAL: 2023–2024.
- Families: market_structure_break, liquidity_sweep_reversal, trend_pullback, mean_reversion_z2, fvg_continuation, volatility_expansion, engulfing_reversal, inside_bar_breakout, order_block_retest.

## Results
- 31/108 rows met the simple DEV-only positive-mean screen (minimum 100 events).
- 21/31 DEV-screened rows also had positive VAL means. This is a descriptive count only, not a significance test or approval.
- The largest DEV mean was H1 market_structure_break at 20 bars: DEV mean +0.0298%, DEV median -0.0098%, DEV win rate 49.21%; VAL mean +0.0180%, VAL median +0.0031%, VAL win rate 50.17%.
- M5 liquidity_sweep_reversal at 20 bars: DEV mean +0.0043%, median +0.0087%, win rate 52.39%; VAL mean +0.0020%, median +0.0052%, win rate 51.38%.
- Session-conditioned positive-mean row counts: DEV LONDON 34/108, NY_AM 44/108, OTHER 33/108; VAL LONDON 32/108, NY_AM 49/108, OTHER 53/108. These are exploratory partitions, not session-specific strategy approvals.

## Interpretation and limitations
This is an overlapping forward-event study, not a portfolio backtest. The high event counts do not represent independent observations. Results are BID-only and do not include ASK, spread/slippage/commission/swap, executable SL/TP, intrabar path simulation, daily risk constraints, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, confidence intervals, or lockbox validation. Several positive means coexist with negative medians or win rates below 50%. No profitable edge is established.

## Separation from M01
This artifact belongs only to the 9-family independent event screen. It is not the Al Brooks engine and must not be used as M01 trade results. M01 has its own method contract, simulator, tests and workflow.

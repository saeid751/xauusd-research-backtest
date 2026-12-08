# XAUUSD March 2026 — strategy smoke-test comparison

**Common data:** XAUUSD M1, March 2026, 38,220 Bid + 38,220 Ask rows; exact timestamp alignment; both raw SHA-256 values match the committed month manifest. All runs read the existing Git blobs. No market data was downloaded or modified.

## Results

| Hypothesis | Trades | Win rate | Net PnL | Profit factor | Expectancy |
|---|---:|---:|---:|---:|---:|
| SMA(20), TP 50 / SL 30 | 158 | 32.91% | -580.0000 | 0.818 | -0.122R |
| 3-candle FVG midpoint retest | 505 | 26.93% | -98.4601 | 0.891 | -0.1245R |
| 20-bar sweep → 5-bar micro-MSS | 4 | 50.00% | +26.0775 | 2.615 | +0.500R |
| Sweep → MSS → same-direction FVG retest | 35 | 25.71% | -37.2811 | 0.738 | -0.2286R |

All PnL figures are XAUUSD price units (often called points in the scripts). Bid/Ask are used on the appropriate execution side, so spread is embedded in fills; it is not added a second time. Commissions, swap/rollover and slippage are not modelled.

## What this does and does not show

- The SMA benchmark, FVG-only retest, and sweep→MSS→FVG sequence were negative on this month under their exact coded rules.
- The sweep→MSS-only result is positive but contains only four trades; it is statistically uninformative and must not be ranked as a winning strategy.
- The four tests are not directly comparable in risk structure, holding time, or trade frequency.
- This is a one-month implementation smoke test, not a development/validation/lockbox evaluation. No claim of statistical edge is justified.
- The FVG implementation was strengthened to reject setups across missing M1 minutes and to fill stop/target gaps at the opening executable quote.
- The combined sequence requires ordered sweep, MSS, FVG formation, and a later FVG retest; the regression suite verifies that ordering.

## Reproducibility

- SMA + FVG + sweep/MSS + combined sequence: [GitHub Actions run #47](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48175168356)
- Regression matrix: [run #238](https://github.com/saeid751/xauusd-research-backtest/actions/runs/48175168398), **97/97 tests passed on Python 3.11 and 97/97 on Python 3.12**.
- Individual reports:
  - [SMA baseline](xauusd_2026-03_sma_baseline.md)
  - [FVG retest](xauusd_2026-03_ict_fvg_retest.md)
  - [Sweep → MSS](xauusd_2026-03_ict_sweep_mss.md)
  - [Sweep → MSS → FVG](xauusd_2026-03_ict_sweep_mss_fvg.md)

## Repository data availability audit

The monthly manifest lists 2026-04 through 2026-11 as `DATA_COMPLETE` and includes raw-data SHA-256 values, but the Git tree currently exposes only the March 2026 raw Bid/Ask month under `data/xauusd/2026`. The April–November per-month CSVs and manifests are not present at the expected monthly paths, so those months cannot yet be backtested from this checkout.

The only other monthly folder found is 2025-01. Its `STATUS.json` explicitly marks it `INVALID_SAMPLE_DO_NOT_USE`: both Bid and Ask files are identical 977-byte samples with 20 rows each, not the claimed full month. They were excluded from all tests.

Therefore March 2026 is currently the only verified full monthly raw sample found in the repository tree. The 2026-04..11 rows in the summary manifest are metadata claims, not evidence that the underlying raw CSV blobs are presently available at their expected paths.

## Next protocol

Freeze these four results. Do not optimize against March 2026. Next, recover or restore the already-claimed April–November raw CSV blobs from their verified Git history/object provenance without re-downloading. If those exact blobs cannot be recovered, stop and request authorization before any replacement extraction. Then run the exact same frozen rules month by month, with separate development/validation/lockbox periods. Only after that should parameter variants or additional filters be explored.

# Elliott Fib Confluence v3 — Review Report (2027-01-01)

Task ID: ELLIOTT_FIB_CONFLUENCE_V3_20270101
Branch: research/elliott-fib-confluence-setups-v3-20270101
Status: PARTIAL (compile + backtest ran; chart test on requested demo symbol BLOCKED)

## 1. Symbol verification (amendment)
- MT5 terminal connected to server `LiteFinance-MT5-Demo`, account `91678562` (Demo, Hedge), build 6410.
- Total symbols on demo server: 380.
- XAU/gold symbols present on demo: `XAUEUR_o`, `XAUUSD_o`, `XAUPUSD`.
- Requested symbol `xauusc-0` (and `XAUUSC-0`) was NOT found. No fallback was made.
- Near symbols listed above. Chart test on `xauusc-0` is BLOCKED per amendment.
- Generic smoke test performed on `XAUUSD_o` (see section 3).

## 2. Data source (backtest)
- Symbol used for historical research: `XAUUSD_l` (LiteFinance MT5 export), clearly labeled, NOT attributed to `xauusc-0`.
- Source archive: `litefinance_transfer_staging/LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz`
- Archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`
- M1 rows loaded (2016-2024): 3,210,755 (bad OHLC >10 removed: 316).
- Splits: Dev 2016-2022, Val 2023-2024, Lockbox 2025-2026 (excluded, not opened).
- Timeframes tested: M1, M5, M15, M30, H1, H2, H4, H6, H8, H12, D1, W1, MN1 (13).
- Pivot strengths: 3, 5, 10, 20. Cluster tolerance: 0.15 ATR.

## 3. Indicator v3
- Source: `research-hub/elliott_fib/full_wave_mtf_v3_20270101/Elliott_FullWave_MTF_v3.mq5`
- Source SHA-256: `f7ea0117941507ba2201303900337bc5395c575dc6c523bf1b88329f47d23470`
- Installed to: `MQL5/Indicators/Elliott_FullWave_MTF_v3.ex5`
- Compile: MetaEditor 0 errors, 0 warnings, 4800 ms.
- Behavior: current timeframe only; cleanup of `EWF3_` objects on rescan; v1/v2 untouched; confirmed vs candidate labels; fib zone box (watch) with candidate entry/SL/TP lines; debug off by default.
- Chart smoke test on `xauusc-0`: BLOCKED (symbol absent). Generic attach verified via compile + install only.

## 4. Backtest results (XAUUSD_l, v3)
- Signals: 4,057. Trade rows (row-level): 12,165. Coverage rows: 52.
- Families implemented: W2 (Wave-2 pullback), W4 (Wave-4 pullback). ABC-C family: UNIMPLEMENTED (candidate-only, honest).
- Risk/session caps, news blackout (NFP/CPI/FOMC), and real Ask OHLC: not available → documented as GAP. Spread proxied from MT5 spread points (1 point = 0.01 USD).
- Most groups have small n (often <30). No setup meets validation thresholds (min 300 OOS trades, expectancy>0.05R with CI lower>0, PF*1.5>1.1, DSR>=0.95, PBO<=0.25, WFE>=0.5). Results are EXPLORATORY only.
- Full row-level data: `trades.csv`, `confluence_events.csv`, `coverage.csv`, `trade_summary.csv`, `fib_overlap_zone_summary.csv`.

## 5. Gaps / limitations
1. `xauusc-0` not present on demo server → chart test BLOCKED.
2. XAUUSD_l historical data came from MT5 export archive (not the original `/mnt/data` file); labeled accordingly.
3. No real Ask OHLC; spread proxied from spread points.
4. No news calendar → news blackout not applied.
5. Session windows / risk caps / daily -2R stop not enforced in this backtest (documented).
6. ABC-C family not implemented (candidate only).
7. Multiple-testing controls (DSR/PBO/WFE/bootstrap CI) not run in this pass; required before any VALIDATED claim.

## 6. Verification
- SHA256SUMS.txt verified (all files OK).
- Manifest: `run_manifest.json`.
- No live or demo orders sent. Indicator only.

## 7. Status
PARTIAL. Compile PASS. Backtest ran (EXPLORATORY). Chart test on requested symbol BLOCKED. No VALIDATED setup.
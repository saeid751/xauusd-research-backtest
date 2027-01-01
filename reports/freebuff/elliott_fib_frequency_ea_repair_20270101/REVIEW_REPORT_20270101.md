# Elliott Fib Frequency EA Repair — Review Report (2027-01-01)

Task ID: ELLIOTT_FIB_FREQUENCY_EA_REPAIR_20270101
Branch: research/elliott-fib-confluence-setups-v3-20270101
Status: PARTIAL (backtest ran; EA compiled + Strategy Tester smoke test passed; no VALIDATED setup)

## 1. Audit of previous run (v3)
- v3 outputs remain in `reports/freebuff/elliott_fib_confluence_v3/` (unchanged). 4,057 signals, 12,165 trade rows, EXPLORATORY only.
- This mission reuses the same XAUUSD_l loader and pivot logic but extends: ABC-C family, DOWN direction, structural SL, frequency + cluster tables, deferred entry. No raw data changed.

## 2. Symbol / data
- Backtest data: LiteFinance XAUUSD_l (gold 1), M1 2016-2024, 3,210,755 rows (316 bad OHLC removed). Lockbox 2025+ excluded.
- Gold 0 not used for backtest; only for TradingView display. No xauusc-0 MT5 check repeated.
- Archive SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`.

## 3. Method
- Families: W2, W4, ABC-C (C-wave extension, C/A >= 1.0). Directions: UP and DOWN separately.
- Timeframes: 13 (M1..MN1), pivot strengths 3/5/10/20, cluster tolerance 0.15 ATR.
- SL: structural (wave-1 origin p0 +/- 0.10 ATR) plus tight C-based for comparison. TP at 1R, 2R, 3R (each evaluated separately).
- Entry deferred to next bar; TP/SL checked from bar after entry (no look-ahead); intrabar high/low used.
- Frequency: count of each retracement (0.382/0.5/0.618/0.786) and extension (1.0/1.272/1.618/2.0/2.618) level across setups.
- Clusters: setups where >=3 distinct levels from both fib families (retracement + extension) overlap.

## 4. Results
- Signals: 36,712. Trade rows (row-level): 220,221. Coverage rows: 52. Fib-frequency rows: 75,376. Cluster rows: 1,784.
- Most frequent levels: ABC-C dominates; extension 1.0/1.272 and retracement 0.618/0.786 most common. W2/W4 clusters are rare (11-16 setups).
- No setup meets validation thresholds (min 300 OOS trades with positive expectancy, CI lower>0, PF*1.5>1.1, DSR>=0.95, PBO<=0.25, WFE>=0.5). Results EXPLORATORY.
- Full tables: `fib_frequency.csv`, `fib_frequency_summary.csv`, `overlap_clusters.csv`, `cluster_summary.csv`, `trade_summary.csv`, `stats_tests.csv`.

## 5. EA
- Repaired/new EA: `research-hub/elliott_fib/frequency_ea_repair_20270101/ElliottFib_FrequencyEA_v1.mq5`.
- Structural SL at wave-1 origin; TP1=1R (input). Detects W2 UP/DOWN.
- Compile: MetaEditor 0 errors (ex5 produced, 33,384 bytes).
- Strategy Tester smoke test on XAUUSD_o M30 2024.01.01-2024.02.01: 1 trade, net profit 43.25, no errors/crashes. Report saved as `st_report_copy.htm`.

## 6. Gaps / limitations
- ABC-C defined as C-wave extension (candidate); not proven sub-wave.
- No news calendar, session/risk caps, real Ask (spread proxied) -> diagnostic only.
- DSR/PBO/WFE/bootstrap beyond basic t-test/CI not run.
- Lockbox 2025+ not opened.

## 7. Verification
- SHA256SUMS.txt verified (all 11 files OK).
- No orders sent outside Strategy Tester. Raw data and v1/v2/v3 unchanged.

## 8. Status
PARTIAL. Backtest ran (EXPLORATORY). EA compiled + ST smoke test passed. No VALIDATED setup.
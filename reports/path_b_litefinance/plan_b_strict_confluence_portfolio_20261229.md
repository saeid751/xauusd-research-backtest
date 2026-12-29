# Strict M30 → M5 → M1 confluence: account-level replay

**Run date:** 2026-12-29  
**Status:** COMPLETED_RESEARCH_PROXY — not a validated or tradable edge  
**Research branch:** `research/plan-b-full-patterns-confluence-20261229`  
**Replay workflow run:** [52575867967](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52575867967)  
**Output artifact:** `path-b-strict-confluence-portfolio-20261229` (71,458 bytes; SHA-256 `5c289f3a9cad5d6ad031785ac6334a5a4b31aa537c50455474ebc628b62a2713`)

## 1. Input provenance and integrity

The LiteFinance XAUUSD_l source Release asset was downloaded by the isolated GitHub Actions runner and verified before extraction:

- Asset: `LITEFINANCE_XAUUSD_L_MT5_EXPORTS_2011-05_2026-12.tar.gz`
- Exact size: **79,310,569 bytes**
- SHA-256: `adc3c7d8472d7042019e5369db3e1696d3ba2bdd16ee04fbb5d0ae473a84ddb5`
- Archive inventory: **188 M1 monthly files**; only 2016-01 through 2024-12 were loaded for this replay.
- Research window: **108 months**, DEV 2016–2022, VAL 2023–2024. The 2025+ lockbox was not loaded or used.
- Raw monthly source files contain 3,211,082 rows across the 108-month window. There were **11 duplicated month-boundary timestamps**, each with identical OHLC across the two adjacent monthly files; there were **zero conflicting duplicate OHLC groups**. The derived in-memory series removed only those 11 exact duplicates, leaving **3,211,071 unique M1 bars**. Original archive files were not modified.
- Canonical M1 time range: 2016-01-01 02:00:00 UTC through 2024-12-31 21:59:00 UTC.

The event artifact used was `litefinance-classic-swing-patterns-20261228`, 201,351,975 bytes, SHA-256 `4d67506715446780445cc2b4ccd66eefb5320dbf99096485886be835b63fc603`. Its source event CSV was processed by the current timestamp-causal matcher.

## 2. Causal confluence universe

The strict matcher was rerun on the frozen event artifact with:

- M30 event must be knowable by the M5 breakout-candle open and no older than 30 minutes.
- M5 event must be knowable by the M1 breakout-candle open and no older than 5 minutes.
- Direction and DEV/VAL split must match at all three timeframes.
- Each breakout event becomes knowable only at the close of its own timeframe candle.
- No 2025+ timestamps are permitted.

Result: **767 signal chains** — **596 DEV** and **171 VAL**. All three-timeframe timing inequalities and both freshness gates passed. These are signal chains, not 767 independent trades.

## 3. Account simulation contract

Each TP scenario was simulated as a separate account portfolio, with DEV and VAL also run separately:

- Entry: next eligible M1 bar open after the M1 breakout candle closes; maximum entry delay 180 seconds.
- Price input: LiteFinance BID OHLC only.
- Stop: M1 structural pivot extreme with a 0.25 ATR buffer; only trades with structural risk distance between **0.5 and 2.0 M1 ATR** are eligible. Signals outside that interval are skipped rather than distorting the structural stop.
- Targets: fixed 1R, 2R and 3R, each evaluated as a separate scenario.
- One global open position per scenario; maximum two trades per New York day; stop new entries after realized daily PnL reaches -2R.
- No new entry at/after 16:00 New York; open positions are forced out at 16:00 New York.
- Maximum holding window 240 M1 bars; gap-aware exits; stop-first resolution when stop and target occur in the same bar.

## 4. Results

| Split | TP | Trades | Win rate | Expectancy (R/trade) | Profit factor | Net R | Max drawdown (R) |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV | 1R | 7 | 85.7% | +0.714 | 6.00 | +5R | -1R |
| DEV | 2R | 7 | 42.9% | +0.286 | 1.50 | +2R | -2R |
| DEV | 3R | 7 | 42.9% | +0.714 | 2.25 | +5R | -2R |
| VAL | 1R | 1 | 0.0% | -1.000 | 0.00 | -1R | -1R |
| VAL | 2R | 1 | 0.0% | -1.000 | 0.00 | -1R | -1R |
| VAL | 3R | 1 | 0.0% | -1.000 | 0.00 | -1R | -1R |

The three TP rows reuse the same seven DEV entries and the same one VAL entry; they are not 24 independent trades. VAL's only accepted trade was a SHORT entered 2024-01-26 20:15 UTC and stopped for -1R. The observed maximum was one trade per NY day, below the two-trade cap. The worst daily realized result in these runs was -1R, so the -2R daily entry stop was not reached.

### Why the trade count is so low

The 0.5–2.0 ATR structural-stop eligibility gate rejected most candidate chains:

- DEV: 499 signals were beyond the 2 ATR maximum in the 1R scenario; 493 in the 2R and 3R scenarios.
- VAL: 144 of 171 signals were beyond the 2 ATR maximum.
- Additional signals were skipped because the entry would occur at/after the NY cutoff (82 DEV, 26 VAL), the market/entry delay exceeded the limit (1 DEV), or an account position was already open (7–13 DEV, depending on TP).

This filtering is intentional: it preserves the stop contract rather than widening risk beyond the stated maximum.

## 5. Interpretation

**No validated edge is established.** DEV has only seven unique trades and VAL only one. The attractive DEV win rate/expectancy at some targets is statistically uninformative at this sample size; VAL has one loss and cannot provide a reliable estimate either. No TP may be selected on the basis of this VAL sample.

This run does not meet the previously specified minimum of 300 OOS trades and does not provide confidence intervals, nested walk-forward validation, bootstrap uncertainty, DSR, PBO, WFE, or multiple-testing correction. It is not a candidate for an EA or live trading.

Execution limitations remain material:

- This is a **single-BID OHLC proxy**. Long entries are not Ask-priced and short exits are not Ask-priced.
- No Ask series was reconstructed; no spread, slippage, commission, swap, tick-level path, or partial-fill model was applied.
- Results are in R units. The 0.5% risk fraction was not converted into account-currency PnL or compounded equity.
- Broker fill parity and the user's zero-spread configuration are not established by this dataset.

## 6. Execution evidence and correction

- The first replay attempt stopped safely when it detected cross-month duplicate timestamps. The follow-up audit found 11 exact OHLC-identical month-boundary copies and zero conflicts; only those identical copies were deduplicated in memory. Raw monthly files remained unchanged.
- The successful replay run compiled the implementation and passed **22/22 unit tests** before downloading the event artifact and source archive.
- Source archive size/SHA and 188-file inventory passed; the replay produced the six-file artifact listed above. Its ZIP CRC check returned clean.
- No changes were merged into `main`.

## 7. Reproducible outputs

The workflow artifact contains:

- `strict_confluence_767.csv`
- `m1_source_manifest_2016_2024.json` (per-month hashes and the duplicate-boundary audit)
- `portfolio_trades.csv`
- `portfolio_skips.csv`
- `portfolio_summary.csv`
- `run_audit.json`

Artifact download is available from the [successful workflow run](https://github.com/saeid751/xauusd-research-backtest/actions/runs/52575867967).

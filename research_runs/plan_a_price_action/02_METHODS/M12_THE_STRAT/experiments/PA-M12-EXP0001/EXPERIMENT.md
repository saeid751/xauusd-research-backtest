# PA-M12-EXP0001 — The Strat bar-sequence OHLC proxies

## Research question
Do the four frozen The Strat bar-sequence proxies show a repeatable, executable XAUUSD_l edge under the common Plan A portfolio controls?

## Frozen source definitions
A candle is classified against the immediately preceding candle:
- Type 1: current High <= prior High and current Low >= prior Low.
- Type 2U: current High > prior High and current Low >= prior Low.
- Type 2D: current Low < prior Low and current High <= prior High.
- Type 3: current High > prior High and current Low < prior Low.
- Ties are treated as not broken; a candle breaking both sides is Type 3.

## Frozen families
1. `strat_212_continuation`: 2U-1-2U long; 2D-1-2D short.
2. `strat_212_reversal`: 2D-1-2U long; 2U-1-2D short.
3. `strat_312`: 3-1-2U long; 3-1-2D short.
4. `strat_122_revstrat`: 1-2D-2U long; 1-2U-2D short.

All signals are confirmed at the final bar close. Event screen entry is next observed bar; portfolio screen uses M5 signal close and next-observed M1 execution.

## Shared portfolio contract
- DEV 2016–2022; VAL 2023–2024 descriptive holdout; 2025+ lockbox untouched.
- 1R/2R/3R target variants; 0.5% risk; confirmed M5 swing stop, reject risk distance outside 0.5–2.0 M5 ATR.
- One position per candidate, max two trades per New York day, daily stop -2R, London 02:00–05:00 and NY AM 07:00–10:00, close by 16:00 ET, stop-first for same-M1-bar collisions.
- Source is LiteFinance XAUUSD_l M1 BID; higher timeframes are derived only from complete observed M1 buckets.

## Execution identity
- Batch: `PA-PA-BATCH-EXP0004`.
- Workflow: https://github.com/saeid751/xauusd-research-backtest/actions/runs/52797519367
- Run code revision: `8b1c2d788e990fbb650af6cb782edee4032b9c9b`.
- Run is in progress; final artifact and QA must be read back before recording results.

## Fidelity boundary and exclusions
This is a bar-sequence proxy, not a full reproduction of The Strat. Full timeframe continuity, broadening formations, lower-timeframe trigger/stop selection, 2-2 reversal and other extended combinations are not part of this experiment. Do not use VAL for candidate selection or touch 2025+ lockbox data.

## Verdict
Pending full-data event screen, portfolio execution, statistical review and independent artifact QA.

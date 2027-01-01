# Elliott/Fibonacci Wave 3 & Wave 5 — Specification and Results

Date: 2027-01-01
Instrument: LiteFinance MT5 XAUUSD_l
Status: RESEARCH_ONLY. No setup is validated or approved for live trading.

## Naming correction
The previous experiment entered in the motive direction after the confirmed C pivot of W2. That is an entry into Wave 3 after W2, not a trade in corrective Wave C itself. Likewise, an entry after W4/C in the direction of W3 is a Wave 5 entry. Earlier wording that Wave 3 had not been tested was inaccurate. What had not been tested was dedicated Fibonacci-extension targeting for Waves 3 and 5.

## Causal overlap trigger
- Source: M1 Bid OHLC plus historical spread, UTC, 2016-01 to 2024-12; SHA-256 734626eb454dda71fe18263730142dc95fbddff8fc40e8fe655e0302a2547e59.
- Timeframes: M5/M15/M30/H1/H4/D1/W1; confirmed pivot strengths k=3/5/10/20.
- After B is confirmed, project the overlap zone without using future C:
  - W2: retrace W1 at 0.382/0.500/0.618/0.786.
  - W4: retrace W3 at the same levels.
  - Corrective A-wave C-extension from B: 0.618/1.000/1.272/1.618/2.000.
  - Each projected level receives a ±0.25 ATR band; the intersection is the confluence zone.
- C must later be confirmed inside the precomputed zone. Enter at the next bar open, in the motive direction.
- Cross-k duplicate events are deduplicated by normalized zone width, center gap, then smaller k.
- If a projected Fib target is already behind the spread-adjusted entry, skip that target.

## Wave 3 after W2
- Direction: W1 direction.
- Entry: next bar after confirmed W2/C pivot.
- Stops tested: 0.10 ATR behind C; 0.25 ATR behind C; or beyond the far zone edge +0.10 ATR.
- Targets from W2/C end: W1 length × 1.272/1.618/2.000/2.618.
- Benchmarks: 1R/2R/3R.

## Wave 5 after W4
- Direction: W1/W3 direction.
- Entry: next bar after confirmed W4/C pivot.
- Same stop variants.
- Targets from W4/C end: W1 length × 0.618/1.000/1.618.
- Separate secondary hypothesis: 0.618 × (W1+W3).
- Benchmarks: 1R/2R/3R.

## Results
- 3,211,071 raw M1 rows; 316 impossible-range bars quarantined from analysis only; raw source unchanged.
- 7,536 raw signals; 6,458 unique events: W3=5,826; W5=632.
- OOS events: W3=1,094; W5=124.
- 133,854 unique event/stop/target trade rows after duplicate removal and skipping targets behind entry.
- Splits: DEV 2016-2020; VAL 2021-2022; OOS 2023-2024. This OOS is not virgin because those years were used in prior research.

| Candidate | DEV n / Exp | VAL n / Exp | OOS n | OOS win% | OOS Exp | PF | OOS CI95% | Monthly block CI95% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| W3 M30 UP; SL 0.25 ATR; TP 2.618×W1 | 166 / +0.318R | 71 / +0.460R | 61 | 19.7% | +0.256R | 1.32 | [-0.501,+1.012] | [-0.414,+0.906] |
| W3 M5 UP; SL 0.10 ATR; TP 2×W1 | 1,152 / -0.063R | 470 / +0.131R | 354 | 22.0% | +0.100R | 1.13 | [-0.178,+0.379] | [-0.153,+0.399] |
| W5 M5 DOWN; zone-edge SL +0.10 ATR; TP 1×W1 | 100 / +0.011R | 31 / +0.026R | 34 | 44.1% | +0.198R | 1.35 | [-0.421,+0.816] | [-0.364,+0.784] |

All confidence intervals include zero. The W3 M30 candidate has a median target distance of about 7.23R and a low win rate; W5 has only 34 OOS observations. None is profitable/validated.

## Frequent overlap pairs
- W2→W3, M5-H1 combined: 0.786/0.618 (1,276), 0.618/0.618 (956), 0.500/0.618 (781), 0.382/0.618 (538).
- W4→W5, M5-H1 combined: 0.500/0.618 (143), 0.382/0.618 (140), 0.618/0.618 (74).
Frequency is not evidence of profitability.

## EA and limitations
The MT5 research EA is in EA/ElliottFib_Wave3_Wave5_ResearchEA_v1_1.mq5 (patched risk sizing, tick-size normalization, and floating-plus-closed daily loss gate). The original v1.0 snapshot is retained for comparison. Defaults include 0.5% risk, one position per symbol, max two entries per ET day, daily stop -2R, London 02-05 ET and NY 07-10 ET filters, 16:00 ET close, and 200-bar expiry. The event-level Python study did not apply these portfolio/session constraints, so EA Strategy Tester results will differ.

The EA has not been compiled or run in MetaEditor/MT5 in this environment. Its Eastern-day accounting converts broker history timestamps using the current server/GMT offset; broker server DST history must be checked before relying on daily limits. Python rule tests passed 5/5. Still missing: native Ask/tick path, commissions, swaps, realistic slippage, session/news filters and portfolio-level simulation in the research run. Elliott labels are mechanical pivot approximations. No live deployment or profitability claim is authorized by these results.

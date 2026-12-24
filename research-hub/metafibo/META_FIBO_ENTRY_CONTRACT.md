# MetaFibo public-source entry contract — first causal test candidate

**Strategy ID:** META_FIBO_PUBLIC_SOURCE_LONG  
**Source routines:** mfbZone / mfbTP / mfbCalc in the public MetaFibo app script  
**Status:** IMPLEMENTED DETECTOR + SYNTHETIC TESTS; NOT BACKTESTED ON XAUUSD DATA

## Source-faithful signal definition

1. Input only completed 4h bars for the zone routine and completed D1 bars for the target routine. The public app uses 4h for ordinary chart timeframes and D1 for larger chart timeframes.
2. Require at least 112 completed intraday bars.
3. The public zone routine excludes the newest 12 bars from the support-vote history. It combines:
   - most recent confirmed 3-bar and 8-bar swing lows;
   - lowest prices over 30, 80 and 200 history bars;
   - the low of the strongest bullish-body candle in the last 100 history bars;
   - the 78.6% retracement level of the 150-bar high-low range.
4. Sort the seven candidate levels. Select the densest cluster containing at least three votes within one 30-bar mean high-low range (the source calls this ATR).
5. Zone top = cluster maximum + 0.10 × ATR; zone bottom = cluster minimum - 0.35 × ATR.
6. In the newest 12 bars, detect a sweep below cluster minimum followed by a close above zone top. The public code deliberately excludes the newest bar from this loop. It also cancels the setup if the penultimate bar closes below zone bottom.
7. D1 target: locate the lowest low in the latest 60 daily bars, then scan earlier confirmed 10-bar swing highs. The first qualifying level uses the public 0.2262 ratio and must remain above all highs observed after the selected low and above the entry reference.

## Causal timing correction for backtesting

The chart routine can display the selected buy candle's close as its entry reference. That is not an executable historical fill once the routine has only just confirmed the setup. The Python wrapper therefore emits a trade candidate only when the selected buy candle is exactly the second-newest completed intraday bar. The newest completed bar is the confirmation bar. Execution is no earlier than the first M1 quote after that confirmation bar closes.

This one-bar delay is intentional and prevents retrospective entry at the original buy candle's close. Duplicate signals are identified by the selected buy candle timestamp and must not be counted repeatedly while the zone remains visible.

## Execution adaptation (not asserted as MetaFibo's hidden broker rules)

- Long only; the inspected public mfbZone routine does not define a short setup.
- Entry: first executable M1 Ask after confirmation.
- Structural stop candidate: zone bottom.
- Target: public mfbTP target; if absent, no executable trade is emitted.
- Require stop < entry reference < target.
- Apply HSSD structural-risk gate of 0.5–2.0 ATR; reject out-of-range setups rather than moving the source zone.
- Use the common portfolio controls: 0.5% nominal risk, one position at a time, max two entries per New York day, daily stop -2R, session windows and 16:00 New York flat.
- Use Bid for long exits. Spread is already present in Bid/Ask; do not subtract it again.
- Same-M1 stop/target ambiguity is stop-first. Opening gaps must be resolved at the executable quote open before intrabar highs/lows.
- Stress slippage and costs at the pre-registered base, ×1.5 and ×2 settings. No parameter tuning on the lockbox.

## Known deviations and unresolved items

- The source app's exact FX feed, 4h candle alignment and D1 boundary must be matched or documented before the port is called exact for LiteFinance XAUUSD. Until then, this is a source-formula port evaluated on explicitly defined project-derived 4h/D1 bars.
- The source's target may be unavailable; those setups are scenario-only and excluded from the executable-trade ledger.
- The source chart draws the zone and reference entry; it does not expose a complete risk-sizing, expiry, partial-exit or portfolio implementation. The execution adaptation above is a pre-registered research wrapper, not a claim about MetaFibo's execution engine.
- No XAUUSD Parquet file has yet been loaded by this implementation. Synthetic unit tests do not establish profitability.

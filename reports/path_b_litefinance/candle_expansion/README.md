# Path B LiteFinance candle expansion

Representative OHLC candle/path profiles for line-chart signatures common to DEV and VAL.

- 2016-2024 M1 source only; 2025+ lockbox excluded.
- M5 through MN1 derived from complete M1 bins only; no fill-forward.
- First and last representative occurrence per signature/split only; not every occurrence.
- Features: body/range, wick ratios, candle polarity, doji fraction, path efficiency, excursions, and direction changes.

Limitations: descriptive motif expansion only, not an executable setup or validated backtest. Source has single-quote OHLC, no Bid/Ask pairing or fill simulation. No SL/TP, spread/slippage/commission, nested walk-forward, multiple-testing correction, DSR/PBO/WFE, or profitability conclusion. Per-match correlation values were not persisted in the prior motifs CSV.

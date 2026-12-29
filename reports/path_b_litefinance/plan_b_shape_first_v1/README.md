# Plan B — Shape-first recurring motif discovery
- Instrument: LiteFinance XAUUSD_l
- Source: immutable MT5 M1 BID archive; original source files are not modified.
- Method: normalized log-price line windows, PAA signatures, canonical shape grouping, exact correlation confirmation.
- Splits: DEV 2016–2022; VAL 2023–2024. 2025+ lockbox is excluded.
- Outputs are exploratory motif recurrence and forward event studies, not validated trading setups.
- No BID/ASK execution, SL/TP, spread/slippage/commission, nested walk-forward, or multiple-testing correction is claimed.

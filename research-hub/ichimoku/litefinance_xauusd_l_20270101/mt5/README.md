# Ichimoku Confluence EA — XAUUSD_l

- Expert Advisor source: \`mt5/Ichimoku_Confluence_XAUUSD_l.mq5\`
- Target: LiteFinance MT5 symbol \`XAUUSD_l\`, M5 only.
- Trading is **disabled by default** (\`EnableTrading=false\`). No live/demo orders are sent by this research task.
- Signal families: cloud breakout (A), TK cross (B), Kijun pullback (C), each with long/short logic.
- Conservative defaults: only family C long is enabled; short entries and families A/B are disabled until independently supported by validation.
- Optional independent filters: EMA50/EMA200, RSI14 regime, ADX14/DI. Filters default off; test each separately before enabling.
- Risk: 0.5%, max 2 entries/day, daily loss cap 1% equity/balance, one position per symbol/magic, structural stop and 0.5–2 ATR stop-distance gate.
- TP default 3R; compare 2R separately.
- Session filter is off by default because it uses broker-server time; configure after auditing server-to-New-York conversion.
- This is a research EA source, not a validated profitable system. Compile with MetaEditor for the broker's MT5 build and run demo-only after backtest gates.

- Compile workflow: `.github/workflows/ichimoku-mql5-compile.yml`; it uses the official MetaQuotes Windows installer, verifies its Authenticode signature, compiles with MetaEditor, requires 0 errors/0 warnings, and stores EX5/log only as a workflow artifact.

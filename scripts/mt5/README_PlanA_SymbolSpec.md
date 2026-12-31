# Plan A — Export the actual XAUUSD_l MT5 symbol properties

Script: `PlanA_Export_XAUUSD_l_SymbolSpec.mq5`

## Purpose
The archived spread column is stored in points, but the exact `SYMBOL_POINT` for the suffixed LiteFinance symbol `XAUUSD_l` is not present in the CSV archive. This script reads the actual symbol properties from the connected MT5 terminal and writes a small CSV. It does not open, modify or close trades.

## Run
1. Open the LiteFinance MT5 terminal connected to the account used for XAUUSD_l.
2. In MetaEditor, open `PlanA_Export_XAUUSD_l_SymbolSpec.mq5` and compile it.
3. In MT5, run the script once (Navigator → Scripts). It explicitly selects `XAUUSD_l`; it does not use the chart's current symbol as a substitute.
4. The output is `MQL5/Files/PlanA_XAUUSD_l_SYMBOL_SPEC.csv`.
5. Provide that CSV for the spread-point conversion and execution-cost replay.

## Fields exported
Symbol, broker server, digits, point, tick size/value, contract size, current spread points and floating/fixed flag, stop/freeze levels, terminal long/short swap fields and swap mode, calculation mode, and terminal timestamp. No account number, login, balance or trade history is exported.

## Validation note
This file has been reviewed for its intended MQL5 API usage but has **not** been compiled or run in a LiteFinance terminal in this environment. Do not treat it as verified until MetaEditor compilation and a successful output CSV are observed.

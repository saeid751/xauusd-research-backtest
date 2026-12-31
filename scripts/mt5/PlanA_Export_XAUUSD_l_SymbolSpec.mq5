#property strict
#property script_show_inputs

// Exports the exact symbol metadata from the connected LiteFinance MT5 terminal.
// No trades are opened and no account identifiers are written.
void OnStart()
{
   const string symbol = "XAUUSD_l";

   ResetLastError();
   if(!SymbolSelect(symbol, true))
   {
      Print("SYMBOL_SELECT_FAILED symbol=", symbol, " error=", GetLastError());
      return;
   }

   long digits = 0;
   long spread_points = 0;
   long spread_float = 0;
   long stops_level = 0;
   long freeze_level = 0;
   long swap_mode = 0;
   long calc_mode = 0;

   double point = 0.0;
   double tick_size = 0.0;
   double tick_value = 0.0;
   double tick_value_profit = 0.0;
   double tick_value_loss = 0.0;
   double contract_size = 0.0;
   double swap_long = 0.0;
   double swap_short = 0.0;

   if(!SymbolInfoInteger(symbol, SYMBOL_DIGITS, digits) ||
      !SymbolInfoDouble(symbol, SYMBOL_POINT, point) ||
      !SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_SIZE, tick_size) ||
      !SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_VALUE, tick_value) ||
      !SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_VALUE_PROFIT, tick_value_profit) ||
      !SymbolInfoDouble(symbol, SYMBOL_TRADE_TICK_VALUE_LOSS, tick_value_loss) ||
      !SymbolInfoDouble(symbol, SYMBOL_TRADE_CONTRACT_SIZE, contract_size) ||
      !SymbolInfoInteger(symbol, SYMBOL_SPREAD, spread_points) ||
      !SymbolInfoInteger(symbol, SYMBOL_SPREAD_FLOAT, spread_float) ||
      !SymbolInfoInteger(symbol, SYMBOL_TRADE_STOPS_LEVEL, stops_level) ||
      !SymbolInfoInteger(symbol, SYMBOL_TRADE_FREEZE_LEVEL, freeze_level) ||
      !SymbolInfoDouble(symbol, SYMBOL_SWAP_LONG, swap_long) ||
      !SymbolInfoDouble(symbol, SYMBOL_SWAP_SHORT, swap_short) ||
      !SymbolInfoInteger(symbol, SYMBOL_SWAP_MODE, swap_mode) ||
      !SymbolInfoInteger(symbol, SYMBOL_TRADE_CALC_MODE, calc_mode))
   {
      Print("SYMBOL_INFO_READ_FAILED symbol=", symbol, " error=", GetLastError());
      return;
   }

   const string filename = "PlanA_XAUUSD_l_SYMBOL_SPEC.csv";
   ResetLastError();
   int handle = FileOpen(filename, FILE_WRITE|FILE_CSV|FILE_ANSI, ',');
   if(handle == INVALID_HANDLE)
   {
      Print("FILE_OPEN_FAILED file=", filename, " error=", GetLastError());
      return;
   }

   FileWrite(handle,
      "symbol", "server", "digits", "point", "tick_size", "tick_value",
      "tick_value_profit", "tick_value_loss", "contract_size",
      "spread_points_at_export", "spread_is_floating", "stops_level_points",
      "freeze_level_points", "swap_long_terminal", "swap_short_terminal",
      "swap_mode", "trade_calc_mode", "terminal_time");

   FileWrite(handle,
      symbol,
      AccountInfoString(ACCOUNT_SERVER),
      digits,
      DoubleToString(point, 10),
      DoubleToString(tick_size, 10),
      DoubleToString(tick_value, 10),
      DoubleToString(tick_value_profit, 10),
      DoubleToString(tick_value_loss, 10),
      DoubleToString(contract_size, 10),
      spread_points,
      spread_float,
      stops_level,
      freeze_level,
      DoubleToString(swap_long, 10),
      DoubleToString(swap_short, 10),
      swap_mode,
      calc_mode,
      TimeToString(TimeCurrent(), TIME_DATE|TIME_SECONDS));

   FileClose(handle);
   Print("SYMBOL_SPEC_EXPORTED symbol=", symbol,
         " digits=", digits,
         " point=", DoubleToString(point, 10),
         " tick_size=", DoubleToString(tick_size, 10),
         " spread_points_now=", spread_points,
         " file=MQL5/Files/", filename);
}

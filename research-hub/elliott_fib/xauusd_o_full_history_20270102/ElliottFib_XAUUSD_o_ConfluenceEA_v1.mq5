//+------------------------------------------------------------------+
//| ElliottFib_XAUUSD_o_ConfluenceEA_v1.mq5                          |
//| Chart-attaching wrapper for the research confluence indicator.   |
//| No trading functions or order submission are present.            |
//+------------------------------------------------------------------+
#property copyright "Research (EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102)"
#property version   "1.01"
#property strict
#property description "Attaches the no-trade Fibonacci confluence indicator to the current chart."

input int    InpPivotStrength = 5;
input double InpTolATR        = 0.20;

int g_ind = INVALID_HANDLE;
string g_indicator_shortname = "";

int OnInit()
{
   ResetLastError();
   g_ind = iCustom(_Symbol, _Period,
                   "research-hub\\elliott_fib\\xauusd_o_full_history_20270102\\ElliottFib_XAUUSD_o_Confluence_v1",
                   InpPivotStrength, 14, InpTolATR, 0.5, 3000, 3);
   if(g_ind == INVALID_HANDLE)
   {
      Print("EFC EA ERROR: iCustom failed. Install the indicator under MQL5\\Indicators\\research-hub\\elliott_fib\\xauusd_o_full_history_20270102\\ and compile it. GetLastError=", GetLastError());
      return INIT_FAILED;
   }

   ResetLastError();
   if(!ChartIndicatorAdd(ChartID(), 0, g_ind))
   {
      Print("EFC EA ERROR: ChartIndicatorAdd failed. GetLastError=", GetLastError());
      IndicatorRelease(g_ind);
      g_ind = INVALID_HANDLE;
      return INIT_FAILED;
   }

   g_indicator_shortname = ChartIndicatorName(ChartID(), 0, ChartIndicatorsTotal(ChartID(), 0)-1);
   Print("EFC EA: indicator attached to chart. Symbol=", _Symbol,
         " TF=", EnumToString((ENUM_TIMEFRAMES)_Period),
         " shortname=", g_indicator_shortname);
   ChartRedraw(ChartID());
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   if(g_ind != INVALID_HANDLE)
   {
      if(g_indicator_shortname != "")
         ChartIndicatorDelete(ChartID(), 0, g_indicator_shortname);
      IndicatorRelease(g_ind);
      g_ind = INVALID_HANDLE;
   }
   ChartRedraw(ChartID());
}

void OnTick()
{
   // Deliberately empty: this EA never sends orders.
}
//+------------------------------------------------------------------+

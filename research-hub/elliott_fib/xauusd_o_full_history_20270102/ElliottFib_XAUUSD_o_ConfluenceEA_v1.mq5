//+------------------------------------------------------------------+
//| ElliottFib_XAUUSD_o_ConfluenceEA_v1.mq5                          |
//| Strategy Tester wrapper for the confluence indicator.            |
//| It sends NO orders (display/verification only, DEMO test only).  |
//+------------------------------------------------------------------+
#property copyright "Research (EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102)"
#property version   "1.00"
#property strict
#property description "No-trade EA wrapper that runs ElliottFib_XAUUSD_o_Confluence_v1 for tester verification."

input int InpPivotStrength = 5;
input double InpTolATR = 0.20;

int g_ind = INVALID_HANDLE;

int OnInit()
{
   // Attach the current-TF confluence indicator. No trading calls exist in this EA.
   g_ind = iCustom(_Symbol, _Period, "research-hub\\elliott_fib\\xauusd_o_full_history_20270102\\ElliottFib_XAUUSD_o_Confluence_v1",
                   InpPivotStrength, 14, InpTolATR, 0.5, 3000, 3);
   if(g_ind == INVALID_HANDLE) return INIT_FAILED;
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   if(g_ind != INVALID_HANDLE) IndicatorRelease(g_ind);
}

void OnTick()
{
   // Deliberately empty: this EA never sends orders.
   // Indicator objects are updated by the attached indicator instance.
}
//+------------------------------------------------------------------+

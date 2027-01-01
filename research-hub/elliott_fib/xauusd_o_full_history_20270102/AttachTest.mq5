//+------------------------------------------------------------------+
//| AttachTest.mq5                                                   |
//| Test-only: attaches indicator to the current chart, waits, then  |
//| counts EFC_ divergence lines on this chart. No trading calls.    |
//+------------------------------------------------------------------+
#property script_show_inputs false
#property version "1.00"

string g_ind = "research-hub\\elliott_fib\\xauusd_o_full_history_20270102\\ElliottFib_XAUUSD_o_Confluence_v1";

void OnStart()
{
   string sym = _Symbol;
   ENUM_TIMEFRAMES tf = (ENUM_TIMEFRAMES)_Period;
   MqlRates rr[];
   for(int a = 0; a < 30; a++){
      if(CopyRates(sym, tf, 0, 3000, rr) >= 1000) break;
      Sleep(1000);
   }
   int h = iCustom(sym, tf, g_ind);
   bool added = false;
   if(h != INVALID_HANDLE) added = ChartIndicatorAdd(0, 0, h);
   int rsi = 0, macd = 0, labels = 0, zones = 0, panels = 0, total = 0;
   string panel = "";
   for(int w = 0; w < 25; w++){
      Sleep(1000);
      rsi = macd = labels = zones = panels = total = 0; panel = "";
      int tot = ObjectsTotal(0, -1, -1);
      for(int i = 0; i < tot; i++){
         string nm = ObjectName(0, i, -1, -1);
         if(StringFind(nm, "EFC_") != 0) continue;
         total++;
         if(StringFind(nm, "DIV_RSI_") >= 0 && StringFind(nm, "_LINE") >= 0) rsi++;
         if(StringFind(nm, "DIV_MACD_") >= 0 && StringFind(nm, "_LINE") >= 0) macd++;
         if(StringFind(nm, "DIV_") >= 0 && (StringFind(nm, "_TEXT") >= 0 || StringFind(nm, "_TXT") >= 0)) labels++;
         if(StringFind(nm, "ZONE_") >= 0 && StringFind(nm, "ZONETXT_") < 0) zones++;
         if(StringFind(nm, "PANEL_") >= 0){ panels++; panel += ObjectGetString(0, nm, OBJPROP_TEXT) + " || "; }
      }
      if(total > 0) break;
   }
   int fh = FileOpen("attach_current_chart_test.txt", FILE_WRITE | FILE_TXT | FILE_ANSI);
   if(fh != INVALID_HANDLE){
      FileWrite(fh, "symbol=" + sym + " tf=" + EnumToString(tf) + " tfSec=" + IntegerToString(PeriodSeconds(tf)));
      FileWrite(fh, "indicatorHandleValid=" + (h != INVALID_HANDLE ? "true" : "false") + " indicatorAttached=" + (added ? "true" : "false"));
      FileWrite(fh, "totalEfcObjects=" + IntegerToString(total));
      FileWrite(fh, "RSI_divergence_lines=" + IntegerToString(rsi));
      FileWrite(fh, "MACD_divergence_lines=" + IntegerToString(macd));
      FileWrite(fh, "divergence_labels=" + IntegerToString(labels));
      FileWrite(fh, "zones=" + IntegerToString(zones) + " panels=" + IntegerToString(panels));
      FileWrite(fh, "panel=" + panel);
      FileClose(fh);
   }
}
//+------------------------------------------------------------------+

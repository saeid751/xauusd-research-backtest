//+------------------------------------------------------------------+
//| InspectCharts.mq5                                                |
//| Test-only: lists EFC_ objects on every open chart.              |
//+------------------------------------------------------------------+
#property script_show_inputs false
#property version "1.00"

void OnStart()
{
   int fh = FileOpen("inspect_charts.txt", FILE_WRITE | FILE_TXT | FILE_ANSI);
   if(fh == INVALID_HANDLE) return;
   long cid = ChartFirst();
   while(cid != -1){
      string sym = ChartSymbol(cid);
      int per = PeriodSeconds((ENUM_TIMEFRAMES)ChartPeriod(cid));
      int rsi = 0, macd = 0, labels = 0, zones = 0, panels = 0, total = 0;
      int tot = ObjectsTotal(cid, -1, -1);
      for(int i = 0; i < tot; i++){
         string nm = ObjectName(cid, i, -1, -1);
         if(StringFind(nm, "EFC_") != 0) continue;
         total++;
         if(StringFind(nm, "DIV_RSI_") >= 0 && StringFind(nm, "_LINE") >= 0) rsi++;
         if(StringFind(nm, "DIV_MACD_") >= 0 && StringFind(nm, "_LINE") >= 0) macd++;
         if(StringFind(nm, "DIV_") >= 0 && (StringFind(nm, "_TEXT") >= 0 || StringFind(nm, "_TXT") >= 0)) labels++;
         if(StringFind(nm, "ZONE_") >= 0 && StringFind(nm, "ZONETXT_") < 0) zones++;
         if(StringFind(nm, "PANEL_") >= 0) panels++;
      }
      FileWrite(fh, "chartId=" + IntegerToString((int)cid) + " symbol=" + sym + " tfSec=" + IntegerToString(per) +
                    " totalEfc=" + IntegerToString(total) + " RSI=" + IntegerToString(rsi) +
                    " MACD=" + IntegerToString(macd) + " labels=" + IntegerToString(labels) +
                    " zones=" + IntegerToString(zones) + " panels=" + IntegerToString(panels));
      cid = ChartNext(cid);
   }
   FileClose(fh);
}
//+------------------------------------------------------------------+

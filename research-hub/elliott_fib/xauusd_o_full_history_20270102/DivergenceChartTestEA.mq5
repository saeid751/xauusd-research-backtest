//+------------------------------------------------------------------+
//| DivergenceChartTestEA.mq5                                        |
//| Test-only EA for Strategy Tester. Attaches the research         |
//| indicator on the tester chart and writes object counts to a     |
//| common report file. No trading calls.                           |
//+------------------------------------------------------------------+
#property version "1.00"

input string InpIndicator = "research-hub\\elliott_fib\\xauusd_o_full_history_20270102\\ElliottFib_XAUUSD_o_Confluence_v1";

int      g_handle = INVALID_HANDLE;
int      g_ticks = 0;
datetime g_firstTick = 0;

int OnInit()
{
   g_handle = iCustom(_Symbol, _Period, InpIndicator);
   if(g_handle == INVALID_HANDLE){
      Print("TEST ERROR: iCustom failed, err=", GetLastError());
      return INIT_FAILED;
   }
   if(!ChartIndicatorAdd(0, 0, g_handle))
      Print("TEST ERROR: ChartIndicatorAdd failed, err=", GetLastError());
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   if(g_handle != INVALID_HANDLE) IndicatorRelease(g_handle);
}

void OnTick()
{
   if(g_firstTick == 0) g_firstTick = TimeCurrent();
   g_ticks++;
   if(g_ticks < 30) return;

   int rsiLines = 0, macdLines = 0, divLabels = 0, zones = 0, planObjs = 0, allEfc = 0;
   string rsiExamples = "", macdExamples = "", panel = "";
   int tot = ObjectsTotal(0, -1, -1);
   for(int i = 0; i < tot; i++){
      string nm = ObjectName(0, i, -1, -1);
      if(StringFind(nm, "EFC_") != 0) continue;
      allEfc++;
      if(StringFind(nm, "DIV_RSI_") >= 0 && StringFind(nm, "_LINE") >= 0){
         rsiLines++;
         if(rsiLines <= 3) rsiExamples += ObjectGetString(0, nm, OBJPROP_TOOLTIP) + "; ";
      }
      if(StringFind(nm, "DIV_MACD_") >= 0 && StringFind(nm, "_LINE") >= 0){
         macdLines++;
         if(macdLines <= 3) macdExamples += ObjectGetString(0, nm, OBJPROP_TOOLTIP) + "; ";
      }
      if(StringFind(nm, "DIV_") >= 0 && (StringFind(nm, "_TEXT") >= 0 || StringFind(nm, "_TXT") >= 0)) divLabels++;
      if(StringFind(nm, "ZONE_") >= 0 && StringFind(nm, "ZONETXT_") < 0) zones++;
      if(StringFind(nm, "PLAN_") >= 0) planObjs++;
      if(StringFind(nm, "PANEL_") >= 0) panel += ObjectGetString(0, nm, OBJPROP_TEXT) + " || ";
   }

   string tfName = EnumToString((ENUM_TIMEFRAMES)_Period);
   string fname = "divergence_chart_test_" + IntegerToString(PeriodSeconds(_Period)) + ".txt";
   int fh = FileOpen(fname, FILE_WRITE | FILE_TXT | FILE_ANSI | FILE_COMMON);
   if(fh == INVALID_HANDLE){
      Print("TEST ERROR: FileOpen failed, err=", GetLastError());
      ExpertRemove();
      return;
   }
   FileWrite(fh, "ElliottFib divergence tester chart test");
   FileWrite(fh, "symbol=" + _Symbol + " period=" + tfName + " periodSeconds=" + IntegerToString(PeriodSeconds(_Period)));
   FileWrite(fh, "testFirstTick=" + TimeToString(g_firstTick, TIME_DATE|TIME_SECONDS) + " testTickTime=" + TimeToString(TimeCurrent(), TIME_DATE|TIME_SECONDS) + " ticks=" + IntegerToString(g_ticks));
   FileWrite(fh, "RSI_divergence_lines=" + IntegerToString(rsiLines));
   FileWrite(fh, "MACD_divergence_lines=" + IntegerToString(macdLines));
   FileWrite(fh, "divergence_labels=" + IntegerToString(divLabels));
   FileWrite(fh, "zones=" + IntegerToString(zones) + " planObjects=" + IntegerToString(planObjs) + " allEfcObjects=" + IntegerToString(allEfc));
   FileWrite(fh, "RSI_examples=" + (rsiExamples == "" ? "(none)" : rsiExamples));
   FileWrite(fh, "MACD_examples=" + (macdExamples == "" ? "(none)" : macdExamples));
   FileWrite(fh, "panel=" + panel);
   FileClose(fh);
   Print("TEST REPORT WRITTEN: ", fname, " RSI=", rsiLines, " MACD=", macdLines, " labels=", divLabels);
   ExpertRemove();
}
//+------------------------------------------------------------------+

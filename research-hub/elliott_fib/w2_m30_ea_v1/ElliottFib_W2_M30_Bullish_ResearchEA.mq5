//+------------------------------------------------------------------+
//| ElliottFib_W2_M30_Bullish_ResearchEA.mq5                         |
//| Research implementation of the first Elliott/Fibonacci test.    |
//| NOT validated for live trading.                                  |
//+------------------------------------------------------------------+
#property strict
#property version   "1.10"
#property description "M30 bullish W2 Fibonacci confluence research EA; TP1=1R."

#include <Trade/Trade.mqh>
CTrade trade;

input ulong  InpMagic              = 2027010102;
input double InpRiskPercent        = 0.50;
input int    InpPivotStrength      = 5;       // Run separate tests: 3, 5, 10, 20
input int    InpATRPeriod          = 14;
input double InpOverlapATR         = 0.25;
input double InpStopATR            = 0.10;    // SL below confirmed C pivot
input double InpTargetR            = 1.00;    // First test's TP1
input int    InpMaxHoldingBars     = 200;
input int    InpMaxSpreadPoints    = 0;       // 0 = no additional spread gate
input int    InpDeviationPoints    = 30;
input bool   InpOnePositionSymbol  = true;

int      g_atrHandle = INVALID_HANDLE;
datetime g_lastBar = 0;
datetime g_lastTradedC = 0;

struct Pivot
{
   int shift;
   int type;       // 0=low, 1=high
   double price;
   datetime time;
};

bool IsNewBar()
{
   datetime t=iTime(_Symbol,PERIOD_M30,0);
   if(t<=0 || t==g_lastBar) return false;
   g_lastBar=t;
   return true;
}

double ATRAt(const int shift)
{
   double v[1];
   if(CopyBuffer(g_atrHandle,0,shift,1,v)!=1) return 0.0;
   return v[0];
}

bool HasOurPosition()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong ticket=PositionGetTicket(i);
      if(ticket==0) continue;
      if(PositionGetString(POSITION_SYMBOL)==_Symbol &&
         (ulong)PositionGetInteger(POSITION_MAGIC)==InpMagic)
         return true;
   }
   return false;
}

bool AnyPositionOnSymbol()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong ticket=PositionGetTicket(i);
      if(ticket==0) continue;
      if(PositionGetString(POSITION_SYMBOL)==_Symbol) return true;
   }
   return false;
}

double NormalizeVolume(double lots)
{
   double vmin=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN);
   double vmax=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX);
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   if(step<=0.0) return 0.0;
   lots=MathMax(vmin,MathMin(vmax,lots));
   lots=MathFloor(lots/step)*step;
   int digits=2;
   if(step<0.01) digits=3;
   if(step<0.001) digits=4;
   return NormalizeDouble(lots,digits);
}

double LotsForRisk(const double entry,const double sl)
{
   double riskCash=AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0;
   double tickSize=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   double tickValue=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE);
   double distance=MathAbs(entry-sl);
   if(tickSize<=0.0 || tickValue<=0.0 || distance<=0.0) return 0.0;
   double lossPerLot=(distance/tickSize)*tickValue;
   if(lossPerLot<=0.0) return 0.0;
   return NormalizeVolume(riskCash/lossPerLot);
}

bool BuildConfirmedPivots(MqlRates &rates[],const int n,const int k,Pivot &out[])
{
   ArrayResize(out,0);
   // rates[] is series: index 0 is the currently forming bar.
   // A pivot is confirmed only after k newer CLOSED bars: shift >= k+1.
   for(int s=n-k-1;s>=k+1;s--)
   {
      bool isHigh=true,isLow=true;
      for(int j=1;j<=k;j++)
      {
         if(rates[s].high<=rates[s-j].high || rates[s].high<rates[s+j].high)
            isHigh=false;
         if(rates[s].low>=rates[s-j].low || rates[s].low>rates[s+j].low)
            isLow=false;
      }
      if(!isHigh && !isLow) continue;
      int typ=isHigh ? 1 : 0;
      double price=isHigh ? rates[s].high : rates[s].low;
      int m=ArraySize(out);
      if(m>0 && out[m-1].type==typ)
      {
         bool moreExtreme=(typ==1 ? price>out[m-1].price : price<out[m-1].price);
         if(moreExtreme)
         {
            out[m-1].shift=s;
            out[m-1].price=price;
            out[m-1].time=rates[s].time;
         }
      }
      else
      {
         ArrayResize(out,m+1);
         out[m].shift=s;
         out[m].type=typ;
         out[m].price=price;
         out[m].time=rates[s].time;
      }
   }
   return ArraySize(out)>=5;
}


// ------------------------- Chart visualization -------------------------
#define EA_PREFIX "EWF_W2_"

void PutText(const string name,const datetime when,const double price,
             const string caption,const color clr,const int fontSize=9)
{
   string id=EA_PREFIX+name;
   if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_TEXT,0,when,price);
   else ObjectMove(0,id,0,when,price);
   ObjectSetString(0,id,OBJPROP_TEXT,caption);
   ObjectSetString(0,id,OBJPROP_FONT,"Arial");
   ObjectSetInteger(0,id,OBJPROP_FONTSIZE,fontSize);
   ObjectSetInteger(0,id,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,id,OBJPROP_ANCHOR,ANCHOR_CENTER);
   ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
void PutTrend(const string name,const datetime t1,const double p1,
              const datetime t2,const double p2,const color clr,
              const ENUM_LINE_STYLE style=STYLE_SOLID,const int width=2)
{
   string id=EA_PREFIX+name;
   if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_TREND,0,t1,p1,t2,p2);
   else { ObjectMove(0,id,0,t1,p1); ObjectMove(0,id,1,t2,p2); }
   ObjectSetInteger(0,id,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,id,OBJPROP_STYLE,style);
   ObjectSetInteger(0,id,OBJPROP_WIDTH,width);
   ObjectSetInteger(0,id,OBJPROP_RAY_RIGHT,false);
   ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
void PutLevel(const string name,const datetime fromTime,const double price,
              const string caption,const color clr,const ENUM_LINE_STYLE style=STYLE_DOT)
{
   string id=EA_PREFIX+name;
   datetime toTime=fromTime+PeriodSeconds(PERIOD_M30)*18;
   PutTrend(name,fromTime,price,toTime,price,clr,style,1);
   PutText(name+"_TXT",toTime,price,caption,clr,8);
}
void PutZone(const datetime fromTime,const double low,const double high,
             const color clr,const string caption)
{
   string id=EA_PREFIX+"CONFLUENCE_ZONE";
   datetime toTime=fromTime+PeriodSeconds(PERIOD_M30)*12;
   if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_RECTANGLE,0,fromTime,high,toTime,low);
   else { ObjectMove(0,id,0,fromTime,high); ObjectMove(0,id,1,toTime,low); }
   ObjectSetInteger(0,id,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,id,OBJPROP_FILL,true);
   ObjectSetInteger(0,id,OBJPROP_BACK,true);
   ObjectSetInteger(0,id,OBJPROP_STYLE,STYLE_SOLID);
   ObjectSetInteger(0,id,OBJPROP_WIDTH,1);
   ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
   PutText("ZONE_LABEL",fromTime,high,caption,clr,9);
}
void PutPanel(const string message,const color clr)
{
   string id=EA_PREFIX+"STATUS";
   if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_LABEL,0,0,0);
   ObjectSetInteger(0,id,OBJPROP_CORNER,CORNER_LEFT_UPPER);
   ObjectSetInteger(0,id,OBJPROP_XDISTANCE,12);
   ObjectSetInteger(0,id,OBJPROP_YDISTANCE,18);
   ObjectSetInteger(0,id,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,id,OBJPROP_FONTSIZE,10);
   ObjectSetString(0,id,OBJPROP_FONT,"Arial");
   ObjectSetString(0,id,OBJPROP_TEXT,message);
   ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
   ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
void DrawWaveCount(const Pivot &p0,const Pivot &p1,const Pivot &a,
                   const Pivot &b,const Pivot &c)
{
   PutTrend("W1_LINE",p0.time,p0.price,p1.time,p1.price,clrDodgerBlue,STYLE_SOLID,2);
   PutTrend("A_LINE",p1.time,p1.price,a.time,a.price,clrOrange,STYLE_SOLID,2);
   PutTrend("B_LINE",a.time,a.price,b.time,b.price,clrOrange,STYLE_SOLID,2);
   PutTrend("C_LINE",b.time,b.price,c.time,c.price,clrOrange,STYLE_SOLID,2);
   PutText("W1_LABEL",p0.time,p0.price,"0",clrDodgerBlue,10);
   PutText("W1_END_LABEL",p1.time,p1.price,"1",clrDodgerBlue,10);
   PutText("A_LABEL",a.time,a.price,"A",clrOrange,10);
   PutText("B_LABEL",b.time,b.price,"B",clrOrange,10);
   PutText("C_LABEL",c.time,c.price,"C",clrLimeGreen,10);
   PutPanel("Elliott/Fib W2 M30 | Confirmed bullish 1-A-B-C | k="+
            IntegerToString(InpPivotStrength),clrLimeGreen);
}
void DrawFibLevels(const Pivot &p0,const Pivot &p1,const Pivot &a,
                   const Pivot &b,const double atrB)
{
   double w1=p1.price-p0.price, aLen=p1.price-a.price;
   double retrs[4]={0.382,0.500,0.618,0.786};
   double exts[5]={0.618,1.000,1.272,1.618,2.000};
   for(int i=0;i<4;i++)
   {
      double px=p1.price-w1*retrs[i];
      PutLevel("RET_"+IntegerToString(i),p1.time,px,
               "W1 Fib "+DoubleToString(retrs[i]*100.0,1)+"%",clrDeepSkyBlue);
   }
   for(int j=0;j<5;j++)
   {
      double px=b.price-aLen*exts[j];
      PutLevel("EXT_"+IntegerToString(j),b.time,px,
               "C Ext "+DoubleToString(exts[j],3),clrDarkOrange);
   }
   PutPanel("Elliott/Fib W2 M30 | ABC confirmed | Fib bands +/- "+
            DoubleToString(InpOverlapATR,2)+" ATR | ATR="+
            DoubleToString(atrB,_Digits),clrDeepSkyBlue);
}
void DrawTradePlan(const double entry,const double sl,const double tp,
                   const double zoneLow,const double zoneHigh,
                   const double rr,const double ex,const bool orderAccepted)
{
   datetime t=iTime(_Symbol,PERIOD_M30,0);
   datetime t2=t+PeriodSeconds(PERIOD_M30)*20;
   PutTrend("ENTRY_LINE",t,entry,t2,entry,clrAqua,STYLE_SOLID,2);
   PutTrend("SL_LINE",t,sl,t2,sl,clrTomato,STYLE_SOLID,2);
   PutTrend("TP_LINE",t,tp,t2,tp,clrLimeGreen,STYLE_SOLID,2);
   PutText("ENTRY_TXT",t2,entry,"ENTRY "+DoubleToString(entry,_Digits),clrAqua,9);
   PutText("SL_TXT",t2,sl,"SL "+DoubleToString(sl,_Digits),clrTomato,9);
   PutText("TP_TXT",t2,tp,"TP "+DoubleToString(tp,_Digits)+" ("+
           DoubleToString(InpTargetR,2)+"R)",clrLimeGreen,9);
   string status=orderAccepted ? "ORDER ACCEPTED" : "SETUP / ORDER NOT SENT";
   PutPanel(status+" | W1 retr="+DoubleToString(rr,3)+
            " | C ext="+DoubleToString(ex,3)+
            " | Zone ["+DoubleToString(zoneLow,_Digits)+
            " .. "+DoubleToString(zoneHigh,_Digits)+"]",
            orderAccepted ? clrLimeGreen : clrGold);
   ChartRedraw(0);
}

bool FindFreshBullishW2(MqlRates &rates[],const int n,
                        double &cPrice,double &cATR,double &zoneLow,
                        double &zoneHigh,double &bestRetr,double &bestExt,
                        datetime &cTime,int &chosenK)
{
   Pivot piv[];
   if(!BuildConfirmedPivots(rates,n,InpPivotStrength,piv)) return false;
   int m=ArraySize(piv);
   Pivot p0=piv[m-5],p1=piv[m-4],a=piv[m-3],b=piv[m-2],c=piv[m-1];

   // Bullish W1 followed by A-B-C W2: Low-High-Low-High-Low.
   if(p0.type!=0 || p1.type!=1 || a.type!=0 || b.type!=1 || c.type!=0)
      return false;
   // Only act on a C pivot that has just become confirmed.
   if(c.shift!=InpPivotStrength+1) return false;
   if(!(p1.price>p0.price && a.price<p1.price && b.price>a.price &&
        c.price<b.price && c.price>p0.price)) return false;

   DrawWaveCount(p0,p1,a,b,c);
   double w1=p1.price-p0.price;
   double aLen=p1.price-a.price;
   double bRetr=(b.price-a.price)/aLen;
   if(w1<=0.0 || aLen<=0.0 || bRetr<0.236 || bRetr>0.886) return false;

   double atrB=ATRAt(b.shift);
   cATR=ATRAt(c.shift);
   if(atrB<=0.0 || cATR<=0.0) return false;

   DrawFibLevels(p0,p1,a,b,atrB);
   double tolerance=MathMax(InpOverlapATR*atrB,0.005*w1);
   bool found=false;
   double bestScore=1.0e100,bestGap=1.0e100;
   for(int ri=0;ri<4;ri++)
   {
      double rr=(ri==0 ? 0.382 : ri==1 ? 0.500 : ri==2 ? 0.618 : 0.786);
      double retrPrice=p1.price-w1*rr;
      for(int ei=0;ei<5;ei++)
      {
         double ex=(ei==0 ? 0.618 : ei==1 ? 1.000 : ei==2 ? 1.272 : ei==3 ? 1.618 : 2.000);
         double extPrice=b.price-aLen*ex;
         double lo=MathMax(retrPrice-tolerance,extPrice-tolerance);
         double hi=MathMin(retrPrice+tolerance,extPrice+tolerance);
         if(lo>hi || c.price<lo || c.price>hi) continue;
         double widthScore=(hi-lo)/cATR;
         double gapScore=MathAbs(retrPrice-extPrice)/atrB;
         if(!found || widthScore<bestScore ||
            (MathAbs(widthScore-bestScore)<1e-10 && gapScore<bestGap))
         {
            found=true;
            bestScore=widthScore;
            bestGap=gapScore;
            zoneLow=lo;
            zoneHigh=hi;
            bestRetr=rr;
            bestExt=ex;
         }
      }
   }
   if(!found)
   {
      PutPanel("ABC confirmed | NO FIB CONFLUENCE - no entry",clrOrangeRed);
      ChartRedraw(0);
      return false;
   }
   PutZone(c.time,zoneLow,zoneHigh,clrMediumSeaGreen,
           "FIB CONFLUENCE | retr "+DoubleToString(bestRetr,3)+
           " / ext "+DoubleToString(bestExt,3));
   cPrice=c.price;
   cTime=c.time;
   chosenK=InpPivotStrength;
   return true;
}

void ManageTimeExit()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong ticket=PositionGetTicket(i);
      if(ticket==0) continue;
      if(PositionGetString(POSITION_SYMBOL)!=_Symbol ||
         (ulong)PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
      datetime opened=(datetime)PositionGetInteger(POSITION_TIME);
      int bars=iBarShift(_Symbol,PERIOD_M30,opened,false);
      if(bars>=InpMaxHoldingBars)
         trade.PositionClose(ticket);
   }
}

int OnInit()
{
   if(_Period!=PERIOD_M30)
      Print("WARNING: attach EA to M30. Internal calculations always use M30.");
   if(InpPivotStrength<3 || InpATRPeriod<2 || InpRiskPercent<=0.0 ||
      InpTargetR<=0.0 || InpMaxHoldingBars<1)
      return INIT_PARAMETERS_INCORRECT;
   g_atrHandle=iATR(_Symbol,PERIOD_M30,InpATRPeriod);
   if(g_atrHandle==INVALID_HANDLE) return INIT_FAILED;
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(InpDeviationPoints);
   trade.SetTypeFillingBySymbol(_Symbol);
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   if(g_atrHandle!=INVALID_HANDLE) IndicatorRelease(g_atrHandle);
}

void OnTick()
{
   ManageTimeExit();
   if(!IsNewBar()) return;
   if(InpOnePositionSymbol && AnyPositionOnSymbol()) return;
   if(HasOurPosition()) return;

   MqlRates rates[];
   ArraySetAsSeries(rates,true);
   int need=MathMax(600,InpPivotStrength*12+100);
   int copied=CopyRates(_Symbol,PERIOD_M30,0,need,rates);
   if(copied<InpPivotStrength*6+50) return;

   double cPrice=0,cATR=0,zLow=0,zHigh=0,rr=0,ex=0;
   datetime cTime=0;
   int k=0;
   if(!FindFreshBullishW2(rates,copied,cPrice,cATR,zLow,zHigh,rr,ex,cTime,k))
      return;
   if(cTime==g_lastTradedC) return;

   MqlTick tick;
   if(!SymbolInfoTick(_Symbol,tick)) return;
   if(InpMaxSpreadPoints>0 &&
      (tick.ask-tick.bid)/_Point>InpMaxSpreadPoints) return;

   double entry=tick.ask;
   double sl=cPrice-InpStopATR*cATR;
   double risk=entry-sl;
   if(risk<=0.0) return;
   double tp=entry+InpTargetR*risk;
   DrawTradePlan(entry,sl,tp,zLow,zHigh,rr,ex,false);

   int stopsLevel=(int)SymbolInfoInteger(_Symbol,SYMBOL_TRADE_STOPS_LEVEL);
   double minDist=stopsLevel*_Point;
   if((entry-sl)<minDist || (tp-entry)<minDist) return;

   double lots=LotsForRisk(entry,sl);
   if(lots<=0.0) return;

   string comment=StringFormat("W2M30 rr%.3f ex%.3f k%d",rr,ex,k);
   bool ok=trade.Buy(lots,_Symbol,0.0,NormalizeDouble(sl,_Digits),
                     NormalizeDouble(tp,_Digits),comment);
   uint rc=trade.ResultRetcode();
   bool accepted=(ok && (rc==TRADE_RETCODE_DONE || rc==TRADE_RETCODE_DONE_PARTIAL || rc==TRADE_RETCODE_PLACED));
   DrawTradePlan(entry,sl,tp,zLow,zHigh,rr,ex,accepted);
   if(accepted)
   {
      g_lastTradedC=cTime;
      PrintFormat("W2 bullish entry. C=%s zone=[%.*f,%.*f] retr=%.3f ext=%.3f entry=%.*f SL=%.*f TP=%.*f lots=%.2f",
                  TimeToString(cTime),_Digits,zLow,_Digits,zHigh,rr,ex,
                  _Digits,entry,_Digits,sl,_Digits,tp,lots);
   }
   else
      PrintFormat("Order not accepted: request=%s retcode=%u %s",ok ? "true" : "false",rc,
                  trade.ResultRetcodeDescription());
}
//+------------------------------------------------------------------+

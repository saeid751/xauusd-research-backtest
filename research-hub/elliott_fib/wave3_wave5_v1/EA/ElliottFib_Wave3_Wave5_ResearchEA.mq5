//+------------------------------------------------------------------+
//| ElliottFib_Wave3_Wave5_ResearchEA.mq5                             |
//| Research EA: trade Wave 3 after confirmed W2/C, and Wave 5 after |
//| confirmed W4/C, using causal Fibonacci retracement/extension     |
//| confluence. Research only; no live-profitability claim.           |
//+------------------------------------------------------------------+
#property strict
#property version   "1.00"
#property description "Causal Elliott/Fibonacci Wave 3 & Wave 5 research EA"

#include <Trade/Trade.mqh>
CTrade trade;

enum ENUM_STOP_MODEL { STOP_C_010=0, STOP_C_025=1, STOP_ZONE_EDGE_010=2 };
enum ENUM_TARGET_MODEL { TARGET_FIB=0, TARGET_R_MULTIPLE=1 };

input ENUM_TIMEFRAMES InpTimeframe=PERIOD_M30;
input int      InpPivotStrength=3;
input int      InpATRPeriod=14;
input int      InpHistoryBars=1500;
input double   InpZoneToleranceATR=0.25;
input bool     InpEnableWave3=true;
input bool     InpEnableWave5=true;
input ENUM_STOP_MODEL InpWave3Stop=STOP_C_025;
input ENUM_STOP_MODEL InpWave5Stop=STOP_ZONE_EDGE_010;
input ENUM_TARGET_MODEL InpTargetModel=TARGET_FIB;
input double   InpWave3FibExtension=2.0;
input double   InpWave5FibExtension=1.0;
input bool     InpWave5UseW1PlusW3=false;
input double   InpTargetR=2.0;
input double   InpRiskPercent=0.50;
input int      InpMaxHoldingBars=200;
input int      InpMaxTradesPerETDay=2;
input double   InpDailyStopR=2.0;
input bool     InpOnePositionOnly=true;
input bool     InpUseSessionFilter=true;
input bool     InpCloseAt16ET=true;
input ulong    InpMagic=27010103;
input int      InpDeviationPoints=50;

struct Pivot { datetime time; double price; int type; int shift; };
struct Zone { bool valid; double low; double high; double mid; double width; double gap; double retr; double ext; };

int g_atrHandle=INVALID_HANDLE;
datetime g_lastBar=0;
datetime g_lastSignalC=0;

int NthSunday(const int year,const int month,const int nth)
{
   MqlDateTime x={}; x.year=year; x.mon=month; x.day=1;
   datetime t=StructToTime(x); MqlDateTime z; TimeToStruct(t,z);
   int firstSunday=1+((7-z.day_of_week)%7);
   return firstSunday+7*(nth-1);
}

datetime MakeUTC(const int year,const int month,const int day,const int hour)
{
   MqlDateTime x={}; x.year=year; x.mon=month; x.day=day; x.hour=hour;
   return StructToTime(x);
}

bool IsUSEasternDST(datetime utc)
{
   MqlDateTime z; TimeToStruct(utc,z); int y=z.year;
   datetime start=MakeUTC(y,3,NthSunday(y,3,2),7);
   datetime finish=MakeUTC(y,11,NthSunday(y,11,1),6);
   return (utc>=start && utc<finish);
}

datetime EasternNow()
{
   datetime utc=TimeGMT(); int offset=IsUSEasternDST(utc)?-4:-5;
   return utc+offset*3600;
}

int ETDateKey(datetime t)
{
   MqlDateTime z; TimeToStruct(t,z);
   return z.year*10000+z.mon*100+z.day;
}

bool InAllowedSession()
{
   if(!InpUseSessionFilter) return true;
   MqlDateTime et; TimeToStruct(EasternNow(),et);
   return ((et.hour>=2 && et.hour<5) || (et.hour>=7 && et.hour<10));
}

bool ATRAtShift(const int shift,double &value)
{
   double b[]; ArraySetAsSeries(b,true);
   if(CopyBuffer(g_atrHandle,0,shift,1,b)!=1) return false;
   value=b[0]; return (value>0 && MathIsValidNumber(value));
}

int BuildConfirmedPivots(MqlRates &rates[],Pivot &out[])
{
   ArrayResize(out,0);
   int n=ArraySize(rates),k=InpPivotStrength;
   if(n<2*k+20) return 0;
   for(int s=n-k-2;s>=k+1;s--)
   {
      bool isHigh=true,isLow=true;
      double h=rates[s].high,l=rates[s].low;
      for(int j=1;j<=k;j++)
      {
         if(rates[s-j].high>h || rates[s+j].high>h) isHigh=false;
         if(rates[s-j].low<l || rates[s+j].low<l) isLow=false;
      }
      if(!isHigh && !isLow) continue;
      int typ=(isHigh?1:0); double price=(typ==1?h:l);
      int count=ArraySize(out);
      if(count>0 && out[count-1].type==typ)
      {
         bool better=(typ==1?price>out[count-1].price:price<out[count-1].price);
         if(better) { out[count-1].time=rates[s].time; out[count-1].price=price; out[count-1].shift=s; }
      }
      else
      {
         ArrayResize(out,count+1); out[count].time=rates[s].time;
         out[count].price=price; out[count].type=typ; out[count].shift=s;
      }
   }
   return ArraySize(out);
}

bool Alternating(const Pivot &p[],const int start,const int count,const int direction)
{
   for(int i=0;i<count;i++)
   {
      int expected;
      if(direction==1) expected=(i%2==0?0:1);
      else expected=(i%2==0?1:0);
      if(p[start+i].type!=expected) return false;
   }
   return true;
}

bool BuildOverlapZone(const Pivot &p0,const Pivot &p1,const Pivot &A,const Pivot &B,
                      const Pivot &C,const int direction,const double atrB,
                      const double atrC,Zone &best)
{
   best.valid=false; double L=MathAbs(p1.price-p0.price);
   if(L<=0 || atrB<=0 || atrC<=0) return false;
   double tol=MathMax(InpZoneToleranceATR*atrB,0.005*L);
   double retrs[4]={0.382,0.500,0.618,0.786};
   double exts[5]={0.618,1.000,1.272,1.618,2.000};
   double bestWidth=1.0e100,bestGap=1.0e100;
   for(int i=0;i<4;i++)
   {
      double rp=p1.price-direction*L*retrs[i];
      for(int j=0;j<5;j++)
      {
         double ep=B.price-direction*MathAbs(A.price-p1.price)*exts[j];
         double zl=MathMax(rp-tol,ep-tol),zh=MathMin(rp+tol,ep+tol);
         if(zl>zh || C.price<zl || C.price>zh) continue;
         double width=(zh-zl)/atrC,gap=MathAbs(rp-ep)/atrB;
         if(width<bestWidth || (MathAbs(width-bestWidth)<1e-9 && gap<bestGap))
         {
            best.valid=true; best.low=zl; best.high=zh; best.mid=(zl+zh)/2;
            best.width=zh-zl; best.gap=gap; best.retr=retrs[i]; best.ext=exts[j];
            bestWidth=width; bestGap=gap;
         }
      }
   }
   return best.valid;
}

bool HasOurPosition()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong ticket=PositionGetTicket(i);
      if(ticket>0 && PositionGetString(POSITION_SYMBOL)==_Symbol &&
         (ulong)PositionGetInteger(POSITION_MAGIC)==InpMagic) return true;
   }
   return false;
}

bool HasAnyPositionOnSymbol()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong ticket=PositionGetTicket(i);
      if(ticket>0 && PositionGetString(POSITION_SYMBOL)==_Symbol) return true;
   }
   return false;
}

int TradesTodayET()
{
   datetime et=EasternNow();
   if(!HistorySelect(TimeCurrent()-3*86400,TimeCurrent())) return 0;
   int count=0;
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i); if(d==0) continue;
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol || (ulong)HistoryDealGetInteger(d,DEAL_MAGIC)!=InpMagic) continue;
      if((ENUM_DEAL_ENTRY)HistoryDealGetInteger(d,DEAL_ENTRY)!=DEAL_ENTRY_IN) continue;
      datetime etDeal=(datetime)HistoryDealGetInteger(d,DEAL_TIME);
      int serverOffset=(int)(TimeCurrent()-TimeGMT()); datetime utcDeal=etDeal-serverOffset;
      int offset=IsUSEasternDST(utcDeal)?-4:-5;
      if(ETDateKey(utcDeal+offset*3600)==ETDateKey(et)) count++;
   }
   return count;
}

double ClosedProfitTodayET()
{
   datetime et=EasternNow();
   if(!HistorySelect(TimeCurrent()-3*86400,TimeCurrent())) return 0;
   double total=0; int serverOffset=(int)(TimeCurrent()-TimeGMT());
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i); if(d==0) continue;
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol || (ulong)HistoryDealGetInteger(d,DEAL_MAGIC)!=InpMagic) continue;
      datetime utcDeal=(datetime)HistoryDealGetInteger(d,DEAL_TIME)-serverOffset;
      int offset=IsUSEasternDST(utcDeal)?-4:-5;
      if(ETDateKey(utcDeal+offset*3600)!=ETDateKey(et)) continue;
      ENUM_DEAL_ENTRY e=(ENUM_DEAL_ENTRY)HistoryDealGetInteger(d,DEAL_ENTRY);
      if(e==DEAL_ENTRY_OUT || e==DEAL_ENTRY_OUT_BY)
         total+=HistoryDealGetDouble(d,DEAL_PROFIT)+HistoryDealGetDouble(d,DEAL_SWAP)+HistoryDealGetDouble(d,DEAL_COMMISSION);
   }
   return total;
}

void ManageOpenPosition()
{
   if(!HasOurPosition()) return;
   if(InpCloseAt16ET)
   {
      MqlDateTime et; TimeToStruct(EasternNow(),et);
      if(et.hour>=16) { trade.PositionClose(_Symbol); return; }
   }
   if(InpMaxHoldingBars>0)
   {
      for(int i=PositionsTotal()-1;i>=0;i--)
      {
         ulong t=PositionGetTicket(i);
         if(t==0 || PositionGetString(POSITION_SYMBOL)!=_Symbol || (ulong)PositionGetInteger(POSITION_MAGIC)!=InpMagic) continue;
         datetime opened=(datetime)PositionGetInteger(POSITION_TIME);
         int shift=iBarShift(_Symbol,InpTimeframe,opened,false);
         if(shift>=InpMaxHoldingBars) trade.PositionClose(_Symbol);
      }
   }
}

bool RiskAndDailyGates()
{
   if(InpOnePositionOnly && HasAnyPositionOnSymbol()) return false;
   if(InpMaxTradesPerETDay>0 && TradesTodayET()>=InpMaxTradesPerETDay) return false;
   double riskCash=AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0*InpDailyStopR;
   if(InpDailyStopR>0 && ClosedProfitTodayET()<=-riskCash) return false;
   if(!InAllowedSession()) return false;
   MqlDateTime et; TimeToStruct(EasternNow(),et);
   if(InpCloseAt16ET && et.hour>=16) return false;
   return true;
}

double NormalizeLots(double lots)
{
   double vmin=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN),vmax=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX);
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   if(step<=0 || lots<vmin) return 0;
   lots=MathFloor(lots/step)*step;
   lots=MathMin(vmax,lots);
   return NormalizeDouble(lots,8);
}

bool SendTrade(const int direction,const double stop,const double target,const string label)
{
   if(!RiskAndDailyGates()) return false;
   double ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK),bid=SymbolInfoDouble(_Symbol,SYMBOL_BID);
   double entry=(direction==1?ask:bid);
   if((direction==1 && (stop>=entry || target<=entry)) || (direction==-1 && (stop<=entry || target>=entry))) return false;
   ENUM_ORDER_TYPE type=(direction==1?ORDER_TYPE_BUY:ORDER_TYPE_SELL);
   double oneLotProfit=0;
   if(!OrderCalcProfit(type,_Symbol,1.0,entry,stop,oneLotProfit)) return false;
   double riskPerLot=MathAbs(oneLotProfit); if(riskPerLot<=0) return false;
   double cashRisk=AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0;
   double lots=NormalizeLots(cashRisk/riskPerLot); if(lots<=0) return false;
   trade.SetExpertMagicNumber(InpMagic); trade.SetDeviationInPoints(InpDeviationPoints);
   string comment="ElliottFib_"+label;
   bool ok=(direction==1?trade.Buy(lots,_Symbol,0,stop,target,comment):trade.Sell(lots,_Symbol,0,stop,target,comment));
   if(ok) Print("ENTRY ",label," dir=",direction," lots=",lots," SL=",DoubleToString(stop,_Digits)," TP=",DoubleToString(target,_Digits));
   else Print("Order failed ",label," ret=",trade.ResultRetcode()," ",trade.ResultRetcodeDescription());
   return ok;
}

bool EvaluateWave3(const Pivot &p[],const int n,MqlRates &rates[])
{
   if(!InpEnableWave3 || n<5) return false;
   int s=n-5; int direction=(p[s].type==0?1:-1);
   if(!Alternating(p,s,5,direction)) return false;
   Pivot p0=p[s],p1=p[s+1],A=p[s+2],B=p[s+3],C=p[s+4];
   double L=MathAbs(p1.price-p0.price),a=MathAbs(A.price-p1.price),b=(B.price-A.price)*direction;
   if(L<=0 || a<=0 || b<=0 || b/a<0.236 || b/a>0.886) return false;
   if((direction==1 && C.price<=p0.price) || (direction==-1 && C.price>=p0.price)) return false;
   if(C.time==g_lastSignalC || C.shift!=InpPivotStrength+1) return false;
   double atrB,atrC; if(!ATRAtShift(B.shift,atrB)||!ATRAtShift(C.shift,atrC)) return false;
   Zone z; if(!BuildOverlapZone(p0,p1,A,B,C,direction,atrB,atrC,z)) return false;
   double stop=0;
   if(InpWave3Stop==STOP_C_010) stop=C.price-direction*.10*atrC;
   else if(InpWave3Stop==STOP_C_025) stop=C.price-direction*.25*atrC;
   else stop=(direction==1?MathMin(C.price-.10*atrC,z.low-.10*atrC):MathMax(C.price+.10*atrC,z.high+.10*atrC));
   double target;
   if(InpTargetModel==TARGET_R_MULTIPLE)
   {
      double entry=(direction==1?SymbolInfoDouble(_Symbol,SYMBOL_ASK):SymbolInfoDouble(_Symbol,SYMBOL_BID));
      double risk=(direction==1?entry-stop:stop-entry); target=entry+direction*InpTargetR*risk;
   }
   else target=C.price+direction*L*InpWave3FibExtension;
   double market=(direction==1?SymbolInfoDouble(_Symbol,SYMBOL_ASK):SymbolInfoDouble(_Symbol,SYMBOL_BID));
   if(direction*(target-market)<=0) { Print("Skip W3: Fib target already behind entry"); g_lastSignalC=C.time; return false; }
   Print("W3 confluence C=",TimeToString(C.time)," fib=",z.retr,"/",z.ext," zone=",z.low,"..",z.high," W1=",L);
   g_lastSignalC=C.time;
   return SendTrade(direction,stop,target,"W3");
}

bool EvaluateWave5(const Pivot &p[],const int n,MqlRates &rates[])
{
   if(!InpEnableWave5 || n<7) return false;
   int s=n-7; int direction=(p[s].type==0?1:-1);
   if(!Alternating(p,s,7,direction)) return false;
   Pivot q0=p[s],q1=p[s+1],q2=p[s+2],q3=p[s+3],A=p[s+4],B=p[s+5],C=p[s+6];
   double w1=MathAbs(q1.price-q0.price),w2=MathAbs(q2.price-q1.price),w3=MathAbs(q3.price-q2.price);
   double a=MathAbs(A.price-q3.price),b=(B.price-A.price)*direction;
   bool noOverlap=(direction==1?C.price>q1.price:C.price<q1.price);
   if(w1<=0 || a<=0 || b<=0 || w2/w1<0.236 || w2/w1>=1.0 || b/a<0.236 || b/a>0.886 || w3<w1 || !noOverlap) return false;
   if(C.time==g_lastSignalC || C.shift!=InpPivotStrength+1) return false;
   double atrB,atrC; if(!ATRAtShift(B.shift,atrB)||!ATRAtShift(C.shift,atrC)) return false;
   Zone z; if(!BuildOverlapZone(q2,q3,A,B,C,direction,atrB,atrC,z)) return false;
   double stop=0;
   if(InpWave5Stop==STOP_C_010) stop=C.price-direction*.10*atrC;
   else if(InpWave5Stop==STOP_C_025) stop=C.price-direction*.25*atrC;
   else stop=(direction==1?MathMin(C.price-.10*atrC,z.low-.10*atrC):MathMax(C.price+.10*atrC,z.high+.10*atrC));
   double target;
   if(InpTargetModel==TARGET_R_MULTIPLE)
   {
      double entry=(direction==1?SymbolInfoDouble(_Symbol,SYMBOL_ASK):SymbolInfoDouble(_Symbol,SYMBOL_BID));
      double risk=(direction==1?entry-stop:stop-entry); target=entry+direction*InpTargetR*risk;
   }
   else
   {
      double distance=(InpWave5UseW1PlusW3?0.618*(w1+w3):InpWave5FibExtension*w1);
      target=C.price+direction*distance;
   }
   double market=(direction==1?SymbolInfoDouble(_Symbol,SYMBOL_ASK):SymbolInfoDouble(_Symbol,SYMBOL_BID));
   if(direction*(target-market)<=0) { Print("Skip W5: Fib target already behind entry"); g_lastSignalC=C.time; return false; }
   Print("W5 confluence C=",TimeToString(C.time)," fib=",z.retr,"/",z.ext," zone=",z.low,"..",z.high," W1=",w1," W3=",w3);
   g_lastSignalC=C.time;
   return SendTrade(direction,stop,target,"W5");
}

int OnInit()
{
   if(InpPivotStrength<2 || InpATRPeriod<2 || InpHistoryBars<100 || InpRiskPercent<=0) return INIT_PARAMETERS_INCORRECT;
   g_atrHandle=iATR(_Symbol,InpTimeframe,InpATRPeriod);
   if(g_atrHandle==INVALID_HANDLE) return INIT_FAILED;
   trade.SetExpertMagicNumber(InpMagic);
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   if(g_atrHandle!=INVALID_HANDLE) IndicatorRelease(g_atrHandle);
}

void OnTick()
{
   ManageOpenPosition();
   datetime bar=iTime(_Symbol,InpTimeframe,0);
   if(bar==0 || bar==g_lastBar) return;
   g_lastBar=bar;
   MqlRates rates[]; ArraySetAsSeries(rates,true);
   int copied=CopyRates(_Symbol,InpTimeframe,0,InpHistoryBars,rates);
   if(copied<2*InpPivotStrength+30) return;
   Pivot pivots[]; int n=BuildConfirmedPivots(rates,pivots);
   if(n<5) return;
   // If both structures qualify at the same C pivot, Wave 5 takes priority to avoid duplicate entries.
   if(EvaluateWave5(pivots,n,rates)) return;
   EvaluateWave3(pivots,n,rates);
}
//+------------------------------------------------------------------+
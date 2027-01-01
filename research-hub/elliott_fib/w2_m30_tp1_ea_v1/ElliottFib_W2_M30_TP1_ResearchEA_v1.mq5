//+------------------------------------------------------------------+
//| ElliottFib_W2_M30_ResearchEA_v1.mq5                              |
//| Research prototype for the M30 bullish W2 -> Wave 3 candidate.   |
//| NOT validated for live trading. Compile/test in MT5 first.        |
//+------------------------------------------------------------------+
#property strict
#property version   "1.00"
#property description "M30 bullish Elliott W2 causal Fib confluence; 0.10 ATR SL; 1R TP"
#include <Trade/Trade.mqh>
CTrade trade;

input int      InpPivotStrength       = 3;       // Sweep 3,5,10,20 separately
input int      InpATRPeriod           = 14;
input int      InpHistoryBars         = 2500;
input double   InpZoneToleranceATR    = 0.25;
input double   InpRiskPercent         = 0.50;
input double   InpTargetR             = 1.00;
input int      InpMaxHoldingBars      = 200;
input int      InpMaxTradesPerETDay   = 2;
input double   InpDailyStopR          = 2.0;     // Cash approximation: equity*risk%*R
input bool     InpUseSessionFilter    = true;   // London 02-05 ET, NY AM 07-10 ET
input bool     InpCloseAt16ET         = true;
input bool     InpOnePositionOnly     = true;
input ulong    InpMagic               = 27010121;
input int      InpDeviationPoints     = 50;

struct Pivot { datetime time; double price; int type; int shift; };
struct Zone  { bool valid; double low; double high; double width; double gap; double retr; double ext; };

int g_atr=INVALID_HANDLE;
datetime g_lastBar=0, g_lastSignalC=0;

int NthSunday(const int y,const int m,const int nth)
{
   MqlDateTime x={}; x.year=y; x.mon=m; x.day=1;
   MqlDateTime z; TimeToStruct(StructToTime(x),z);
   return 1+((7-z.day_of_week)%7)+7*(nth-1);
}
datetime UtcAt(const int y,const int m,const int d,const int h)
{
   MqlDateTime x={}; x.year=y; x.mon=m; x.day=d; x.hour=h;
   return StructToTime(x);
}
bool IsETDST(datetime utc)
{
   MqlDateTime z; TimeToStruct(utc,z); int y=z.year;
   return utc>=UtcAt(y,3,NthSunday(y,3,2),7) && utc<UtcAt(y,11,NthSunday(y,11,1),6);
}
datetime ETNow()
{
   datetime u=TimeGMT();
   return u+(IsETDST(u)?-4:-5)*3600;
}
int ETKey(datetime t)
{
   MqlDateTime x; TimeToStruct(t,x);
   return x.year*10000+x.mon*100+x.day;
}
bool SessionOK()
{
   if(!InpUseSessionFilter) return true;
   MqlDateTime x; TimeToStruct(ETNow(),x);
   return ((x.hour>=2 && x.hour<5)||(x.hour>=7 && x.hour<10));
}
bool ATRShift(int shift,double &v)
{
   double b[]; ArraySetAsSeries(b,true);
   if(CopyBuffer(g_atr,0,shift,1,b)!=1) return false;
   v=b[0]; return v>0 && MathIsValidNumber(v);
}
int MakePivots(MqlRates &r[],Pivot &p[])
{
   ArrayResize(p,0);
   int n=ArraySize(r),k=InpPivotStrength;
   if(n<2*k+30) return 0;
   // rates[] is series; descending shift walks from older bars to newer bars.
   for(int s=n-k-2;s>=k+1;s--)
   {
      bool hi=true,lo=true;
      for(int j=1;j<=k;j++)
      {
         if(r[s-j].high>r[s].high || r[s+j].high>r[s].high) hi=false;
         if(r[s-j].low<r[s].low || r[s+j].low<r[s].low) lo=false;
      }
      if(!hi && !lo) continue;
      int typ=hi?1:0; double px=hi?r[s].high:r[s].low;
      int n0=ArraySize(p);
      if(n0>0 && p[n0-1].type==typ)
      {
         bool better=typ==1?px>p[n0-1].price:px<p[n0-1].price;
         if(better) { p[n0-1].time=r[s].time; p[n0-1].price=px; p[n0-1].shift=s; }
      }
      else
      {
         ArrayResize(p,n0+1);
         p[n0].time=r[s].time; p[n0].price=px; p[n0].type=typ; p[n0].shift=s;
      }
   }
   return ArraySize(p);
}
bool MakeBestZone(const Pivot &p0,const Pivot &p1,const Pivot &A,const Pivot &B,
                  const Pivot &C,double atrB,double atrC,Zone &best)
{
   best.valid=false;
   double dir=1.0,L=p1.price-p0.price;
   if(L<=0 || atrB<=0 || atrC<=0) return false;
   double tol=MathMax(InpZoneToleranceATR*atrB,0.005*L);
   double rr[4]={0.382,0.500,0.618,0.786};
   double ee[5]={0.618,1.000,1.272,1.618,2.000};
   double bw=1e100,bg=1e100;
   for(int i=0;i<4;i++)
   {
      double rp=p1.price-dir*L*rr[i];
      for(int j=0;j<5;j++)
      {
         double ep=B.price-dir*MathAbs(A.price-p1.price)*ee[j];
         double zl=MathMax(rp-tol,ep-tol),zh=MathMin(rp+tol,ep+tol);
         if(zl>zh || C.price<zl || C.price>zh) continue;
         double w=(zh-zl)/atrC,g=MathAbs(rp-ep)/atrB;
         if(w<bw || (MathAbs(w-bw)<1e-9 && g<bg))
         {
            best.valid=true; best.low=zl; best.high=zh; best.width=zh-zl;
            best.gap=g; best.retr=rr[i]; best.ext=ee[j]; bw=w; bg=g;
         }
      }
   }
   return best.valid;
}
bool OurPosition()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong t=PositionGetTicket(i);
      if(t>0 && PositionGetString(POSITION_SYMBOL)==_Symbol &&
         (ulong)PositionGetInteger(POSITION_MAGIC)==InpMagic) return true;
   }
   return false;
}
int EntriesToday()
{
   datetime now=TimeCurrent();
   if(!HistorySelect(now-4*86400,now)) return 0;
   int count=0,serverOffset=(int)(TimeCurrent()-TimeGMT());
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i); if(!d) continue;
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol ||
         (ulong)HistoryDealGetInteger(d,DEAL_MAGIC)!=InpMagic ||
         (ENUM_DEAL_ENTRY)HistoryDealGetInteger(d,DEAL_ENTRY)!=DEAL_ENTRY_IN) continue;
      datetime utc=(datetime)HistoryDealGetInteger(d,DEAL_TIME)-serverOffset;
      int off=IsETDST(utc)?-4:-5;
      if(ETKey(utc+off*3600)==ETKey(ETNow())) count++;
   }
   return count;
}
double PnLToday()
{
   datetime now=TimeCurrent();
   if(!HistorySelect(now-4*86400,now)) return 0;
   double sum=0; int serverOffset=(int)(TimeCurrent()-TimeGMT());
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong d=HistoryDealGetTicket(i); if(!d) continue;
      if(HistoryDealGetString(d,DEAL_SYMBOL)!=_Symbol ||
         (ulong)HistoryDealGetInteger(d,DEAL_MAGIC)!=InpMagic) continue;
      datetime utc=(datetime)HistoryDealGetInteger(d,DEAL_TIME)-serverOffset;
      int off=IsETDST(utc)?-4:-5;
      if(ETKey(utc+off*3600)==ETKey(ETNow()))
         sum+=HistoryDealGetDouble(d,DEAL_PROFIT)+HistoryDealGetDouble(d,DEAL_SWAP)+HistoryDealGetDouble(d,DEAL_COMMISSION);
   }
   for(int j=PositionsTotal()-1;j>=0;j--)
   {
      ulong t=PositionGetTicket(j);
      if(t>0 && PositionGetString(POSITION_SYMBOL)==_Symbol &&
         (ulong)PositionGetInteger(POSITION_MAGIC)==InpMagic)
         sum+=PositionGetDouble(POSITION_PROFIT)+PositionGetDouble(POSITION_SWAP);
   }
   return sum;
}
double LotSize(double entry,double stop)
{
   double one=0;
   if(!OrderCalcProfit(ORDER_TYPE_BUY,_Symbol,1.0,entry,stop,one)) return 0;
   double risk=MathAbs(one);
   if(risk<=0) return 0;
   double cash=AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0;
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   double minv=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN);
   double maxv=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX);
   if(step<=0) return 0;
   double lots=MathFloor((cash/risk)/step)*step;
   if(lots<minv) return 0;
   return NormalizeDouble(MathMin(lots,maxv),8);
}
void ManagePosition()
{
   if(!OurPosition()) return;
   if(InpDailyStopR>0 && PnLToday()<=-AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0*InpDailyStopR)
   { trade.PositionClose(_Symbol); return; }
   MqlDateTime et; TimeToStruct(ETNow(),et);
   if(InpCloseAt16ET && et.hour>=16) { trade.PositionClose(_Symbol); return; }
   if(InpMaxHoldingBars>0)
      for(int i=PositionsTotal()-1;i>=0;i--)
      {
         ulong t=PositionGetTicket(i);
         if(t>0 && PositionGetString(POSITION_SYMBOL)==_Symbol &&
            (ulong)PositionGetInteger(POSITION_MAGIC)==InpMagic)
         {
            int sh=iBarShift(_Symbol,PERIOD_M30,(datetime)PositionGetInteger(POSITION_TIME),false);
            if(sh>=InpMaxHoldingBars) trade.PositionClose(_Symbol);
         }
      }
}
bool TradeGate()
{
   if(InpOnePositionOnly && PositionSelect(_Symbol)) return false;
   if(InpMaxTradesPerETDay>0 && EntriesToday()>=InpMaxTradesPerETDay) return false;
   if(InpDailyStopR>0 && PnLToday()<=-AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0*InpDailyStopR) return false;
   MqlDateTime et; TimeToStruct(ETNow(),et);
   if(InpCloseAt16ET && et.hour>=16) return false;
   return SessionOK();
}
bool EvaluateW2(Pivot &p[],int n)
{
   if(n<5) return false;
   int s=n-5;
   // Bullish W2: low -> high -> low(A) -> high(B) -> low(C).
   if(p[s].type!=0 || p[s+1].type!=1 || p[s+2].type!=0 ||
      p[s+3].type!=1 || p[s+4].type!=0) return false;
   Pivot p0=p[s],p1=p[s+1],A=p[s+2],B=p[s+3],C=p[s+4];
   if(C.shift!=InpPivotStrength+1 || C.time==g_lastSignalC) return false;
   double w1=p1.price-p0.price,alen=p1.price-A.price,blen=B.price-A.price;
   if(w1<=0 || alen<=0 || blen<=0) return false;
   double br=blen/alen;
   if(br<0.236 || br>0.886 || C.price<=p0.price) return false;
   double atrB,atrC;
   if(!ATRShift(B.shift,atrB)||!ATRShift(C.shift,atrC)) return false;
   Zone z;
   if(!MakeBestZone(p0,p1,A,B,C,atrB,atrC,z)) return false;
   double ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK);
   double tick=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE);
   double stop=C.price-0.10*atrC;
   if(tick>0) stop=MathFloor(stop/tick)*tick;
   stop=NormalizeDouble(stop,_Digits);
   double risk=ask-stop;
   if(risk<=0) return false;
   double target=ask+InpTargetR*risk;
   if(tick>0) target=MathCeil(target/tick)*tick;
   target=NormalizeDouble(target,_Digits);
   double minDist=(double)SymbolInfoInteger(_Symbol,SYMBOL_TRADE_STOPS_LEVEL)*_Point;
   if(ask-stop<minDist || target-ask<minDist) return false;
   if(!TradeGate()) return false;
   double lots=LotSize(ask,stop);
   if(lots<=0) return false;
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(InpDeviationPoints);
   bool ok=trade.Buy(lots,_Symbol,0,stop,target,"EF_W2_M30_TP1");
   if(ok)
   {
      g_lastSignalC=C.time;
      Print("W2 M30 BUY: Fib retr=",z.retr," ext=",z.ext,
            " zone=",DoubleToString(z.low,_Digits),"-",DoubleToString(z.high,_Digits),
            " C=",DoubleToString(C.price,_Digits)," SL=",DoubleToString(stop,_Digits),
            " TP=",DoubleToString(target,_Digits)," R=",InpTargetR);
   }
   else Print("BUY rejected: ",trade.ResultRetcode()," ",trade.ResultRetcodeDescription());
   return ok;
}
int OnInit()
{
   if(_Period!=PERIOD_M30 || InpPivotStrength<2 || InpATRPeriod<2 ||
      InpHistoryBars<200 || InpRiskPercent<=0 || InpTargetR<=0) return INIT_PARAMETERS_INCORRECT;
   g_atr=iATR(_Symbol,PERIOD_M30,InpATRPeriod);
   if(g_atr==INVALID_HANDLE) return INIT_FAILED;
   trade.SetExpertMagicNumber(InpMagic);
   return INIT_SUCCEEDED;
}
void OnDeinit(const int reason)
{
   if(g_atr!=INVALID_HANDLE) IndicatorRelease(g_atr);
}
void OnTick()
{
   ManagePosition();
   datetime b=iTime(_Symbol,PERIOD_M30,0);
   if(b==0 || b==g_lastBar) return;
   g_lastBar=b;
   MqlRates r[]; ArraySetAsSeries(r,true);
   int copied=CopyRates(_Symbol,PERIOD_M30,0,InpHistoryBars,r);
   if(copied<2*InpPivotStrength+30) return;
   Pivot p[]; int n=MakePivots(r,p);
   if(n>=5) EvaluateW2(p,n);
}
//+------------------------------------------------------------------+

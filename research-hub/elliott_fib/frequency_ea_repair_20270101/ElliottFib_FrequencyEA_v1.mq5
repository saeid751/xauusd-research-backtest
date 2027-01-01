//+------------------------------------------------------------------+
//| ElliottFib_FrequencyEA_v1.mq5                                     |
//| Research EA for Elliott/Fibonacci frequency & cluster setups.    |
//| Detects W2 (UP/DOWN) with structural SL and TP at 1R+.           |
//| NOT validated for live trading.                                  |
//+------------------------------------------------------------------+
#property strict
#property version   "1.00"
#property description "Elliott/Fib frequency EA v1; structural SL; TP1=1R."

#include <Trade/Trade.mqh>
CTrade trade;

input ulong  InpMagic              = 2027010103;
input double InpRiskPercent        = 0.50;
input int    InpPivotStrength      = 5;
input int    InpATRPeriod          = 14;
input double InpOverlapATR         = 0.15;
input double InpStopBufferATR      = 0.10;
input double InpTargetR            = 1.00;
input int    InpMaxHoldingBars     = 200;
input int    InpDeviationPoints    = 30;
input bool   InpOnePositionSymbol  = true;

int      g_atrHandle = INVALID_HANDLE;
datetime g_lastBar = 0;
datetime g_lastTradedC = 0;

struct Pivot { int shift; int type; double price; datetime time; };

bool IsNewBar(ENUM_TIMEFRAMES tf) {
   datetime t=iTime(_Symbol,tf,0);
   if(t<=0 || t==g_lastBar) return false;
   g_lastBar=t; return true;
}
double ATRAt(int handle,int shift){ double v[1]; if(CopyBuffer(handle,0,shift,1,v)!=1) return 0.0; return v[0]; }
bool HasOurPosition(){ for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue; if(PositionGetString(POSITION_SYMBOL)==_Symbol && (ulong)PositionGetInteger(POSITION_MAGIC)==InpMagic) return true;} return false;}
bool AnyPositionOnSymbol(){ for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue; if(PositionGetString(POSITION_SYMBOL)==_Symbol) return true;} return false;}

double NormalizeVolume(double lots){ double vmin=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN); double vmax=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX); double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP); if(step<=0.0) return 0.0; lots=MathMax(vmin,MathMin(vmax,lots)); lots=MathFloor(lots/step)*step; int digits=2; if(step<0.01) digits=3; if(step<0.001) digits=4; return NormalizeDouble(lots,digits);}
double LotsForRisk(double entry,double sl){ double riskCash=AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0; double tickSize=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE); double tickValue=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE); double distance=MathAbs(entry-sl); if(tickSize<=0.0||tickValue<=0.0||distance<=0.0) return 0.0; double lossPerLot=(distance/tickSize)*tickValue; if(lossPerLot<=0.0) return 0.0; return NormalizeVolume(riskCash/lossPerLot);}

bool BuildPivots(MqlRates &rates[],int n,int k,Pivot &out[]){
   ArrayResize(out,0);
   for(int s=n-k-1;s>=k+1;s--){
      bool isHigh=true,isLow=true;
      for(int j=1;j<=k;j++){
         if(rates[s].high<=rates[s-j].high || rates[s].high<rates[s+j].high) isHigh=false;
         if(rates[s].low>=rates[s-j].low || rates[s].low>rates[s+j].low) isLow=false;
      }
      if(!isHigh && !isLow) continue;
      int typ=isHigh?1:0; double price=isHigh?rates[s].high:rates[s].low;
      int m=ArraySize(out);
      if(m>0 && out[m-1].type==typ){ bool moreExtreme=(typ==1?price>out[m-1].price:price<out[m-1].price); if(moreExtreme){out[m-1].shift=s;out[m-1].price=price;out[m-1].time=rates[s].time;} }
      else { ArrayResize(out,m+1); out[m].shift=s; out[m].type=typ; out[m].price=price; out[m].time=rates[s].time;}
   }
   return ArraySize(out)>=5;
}

int OnInit(){
   if(InpPivotStrength<3 || InpATRPeriod<2 || InpRiskPercent<=0.0 || InpTargetR<=0.0 || InpMaxHoldingBars<1) return INIT_PARAMETERS_INCORRECT;
   g_atrHandle=iATR(_Symbol,_Period,InpATRPeriod);
   if(g_atrHandle==INVALID_HANDLE) return INIT_FAILED;
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(InpDeviationPoints);
   trade.SetTypeFillingBySymbol(_Symbol);
   return INIT_SUCCEEDED;
}
void OnDeinit(const int reason){ if(g_atrHandle!=INVALID_HANDLE) IndicatorRelease(g_atrHandle); }

void OnTick(){
   if(!IsNewBar(_Period)) return;
   if(InpOnePositionSymbol && AnyPositionOnSymbol()) return;
   if(HasOurPosition()) return;

   MqlRates rates[]; ArraySetAsSeries(rates,true);
   int need=MathMax(200,InpPivotStrength*12+100);
   int copied=CopyRates(_Symbol,_Period,0,need,rates);
   if(copied<InpPivotStrength*6+50) return;

   Pivot piv[]; if(!BuildPivots(rates,copied,InpPivotStrength,piv)) return;
   int m=ArraySize(piv);
   // try last 5 pivots as W2 (both directions)
   for(int start=m-5; start>=0 && start==m-5; start--){
      Pivot p0=piv[start],p1=piv[start+1],a=piv[start+2],b=piv[start+3],c=piv[start+4];
      int seqType0=p0.type,p1t=p1.type,at=a.type,bt=b.type,ct=c.type;
      bool bullishSeq=(p0.type==0 && p1.type==1 && a.type==0 && b.type==1 && c.type==0);
      bool bearishSeq=(p0.type==1 && p1.type==0 && a.type==1 && b.type==0 && c.type==1);
      if(!bullishSeq && !bearishSeq) continue;
      int direction=bullishSeq?1:-1;
      double impulse=(p1.price-p0.price)*direction;
      double aLen=MathAbs(a.price-p1.price);
      double bLen=(b.price-a.price)*direction;
      if(impulse<=0 || aLen<=0 || bLen<=0) continue;
      double bRetr=bLen/aLen;
      if(bRetr<0.236 || bRetr>0.886) continue;
      // C must not have passed p0 (no overlap)
      if(direction==1 && c.price<=p0.price) continue;
      if(direction==-1 && c.price>=p0.price) continue;
      // C just confirmed
      if(c.shift!=InpPivotStrength+1) continue;

      double atrB=ATRAt(g_atrHandle,b.shift);
      double cATR=ATRAt(g_atrHandle,c.shift);
      if(atrB<=0 || cATR<=0) continue;

      // confluence zone
      double L=MathAbs(p1.price-p0.price);
      double tol=MathMax(InpOverlapATR*atrB,0.005*L);
      bool found=false; double bestScore=1e100,bestGap=1e100;
      double zoneLow=0,zoneHigh=0,bestRetr=0,bestExt=0;
      double retrs[4]={0.382,0.5,0.618,0.786};
      double exts[5]={0.618,1.0,1.272,1.618,2.0};
      for(int ri=0;ri<4;ri++){
         double rr=retrs[ri]; double retrPrice=p1.price-direction*L*rr;
         for(int ei=0;ei<5;ei++){
            double ex=exts[ei]; double extPrice=b.price-direction*MathAbs(a.price-p1.price)*ex;
            double lo=MathMax(retrPrice-tol,extPrice-tol);
            double hi=MathMin(retrPrice+tol,extPrice+tol);
            if(lo>hi || c.price<lo || c.price>hi) continue;
            double widthScore=(hi-lo)/cATR; double gapScore=MathAbs(retrPrice-extPrice)/atrB;
            if(!found || widthScore<bestScore || (MathAbs(widthScore-bestScore)<1e-10 && gapScore<bestGap)){
               found=true; bestScore=widthScore; bestGap=gapScore;
               zoneLow=lo; zoneHigh=hi; bestRetr=rr; bestExt=ex;
            }
         }
      }
      if(!found) continue;

      MqlTick tick; if(!SymbolInfoTick(_Symbol,tick)) return;
      double entry = (direction==1)?tick.ask:tick.bid;
      // structural SL at p0 with buffer
      double sl = (direction==1)? (p0.price - InpStopBufferATR*cATR) : (p0.price + InpStopBufferATR*cATR);
      double risk = (direction==1)? entry-sl : sl-entry;
      if(risk<=0) continue;
      double tp = (direction==1)? entry+InpTargetR*risk : entry-InpTargetR*risk;

      int stopsLevel=(int)SymbolInfoInteger(_Symbol,SYMBOL_TRADE_STOPS_LEVEL);
      double minDist=stopsLevel*_Point;
      if((entry-sl)<minDist || (tp-entry)*direction<minDist*direction) { /* allow if broker min 0 */ }

      double lots=LotsForRisk(entry,sl); if(lots<=0) continue;

      if(g_lastTradedC==c.time) continue;
      string comment=StringFormat("FREQ_W2_%s rr%.3f ex%.3f", bullishSeq?"UP":"DOWN", bestRetr, bestExt);
      bool ok;
      if(direction==1) ok=trade.Buy(lots,_Symbol,0.0,NormalizeDouble(sl,_Digits),NormalizeDouble(tp,_Digits),comment);
      else ok=trade.Sell(lots,_Symbol,0.0,NormalizeDouble(sl,_Digits),NormalizeDouble(tp,_Digits),comment);
      uint rc=trade.ResultRetcode();
      bool accepted=(ok && (rc==TRADE_RETCODE_DONE || rc==TRADE_RETCODE_DONE_PARTIAL || rc==TRADE_RETCODE_PLACED));
      if(accepted) g_lastTradedC=c.time;
   }
}
//+------------------------------------------------------------------+

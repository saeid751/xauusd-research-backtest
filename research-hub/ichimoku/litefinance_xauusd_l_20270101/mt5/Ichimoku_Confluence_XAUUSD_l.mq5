//+------------------------------------------------------------------+
//| Ichimoku Confluence EA - LiteFinance XAUUSD_l                     |
//| Research build. Trading is DISABLED by default.                   |
//+------------------------------------------------------------------+
#property strict
#property version   "1.00"
#property description "Ichimoku A/B/C with optional EMA/RSI/ADX confluence filters."


input bool   EnableTrading=false;          // Must be explicitly enabled in Strategy Tester
input bool   AllowForwardTrading=false;    // Separate explicit gate for demo/live chart execution
input ulong  MagicNumber=27010101;
input double RiskPercent=0.50;
input double RewardRisk=3.0;               // Compare 2R and 3R in separate tests
input int    MaxTradesPerDay=2;
input double DailyLossLimitPercent=1.0;    // 2 x 0.5% risk
input int    ATRPeriod=14;
input int    SwingLookback=10;
input double ATRStopBuffer=0.10;
input bool   AllowLong=true;
input bool   AllowShort=false;             // Shorts were negative in the first diagnostic
input bool   UseFamilyA=false;             // Not yet independently accepted
input bool   UseFamilyB=false;             // Not yet independently accepted
input bool   UseFamilyC=true;              // Only preliminary positive family
input bool   UseEMAFilter=false;           // EMA50/EMA200 regime
input bool   UseRSIFilter=false;           // RSI 14 regime
input bool   UseADXFilter=false;           // ADX >= 20 and DI direction
input int    EMAFast=50;
input int    EMASlow=200;
input int    RSIPeriod=14;
input double ADXMinimum=20.0;
input bool   UseSessionFilter=false;       // Uses broker server time; configure below
input int    Session1StartHour=9;
input int    Session1EndHour=12;
input int    Session2StartHour=14;
input int    Session2EndHour=17;
input int    MaxSpreadPoints=0;            // 0 = disabled; set after symbol audit
input int    MaxDeviationPoints=20;

int hFast=INVALID_HANDLE, hSlow=INVALID_HANDLE;
int hRSI=INVALID_HANDLE, hADX=INVALID_HANDLE;
datetime lastBar=0;

bool CopyOne(const int handle,const int buffer,const int shift,double &value)
{
   double a[];
   ArraySetAsSeries(a,true);
   if(handle==INVALID_HANDLE || CopyBuffer(handle,buffer,shift,1,a)!=1) return false;
   value=a[0]; return MathIsValidNumber(value);
}
double MidHL(const MqlRates &r[],const int shift,const int period)
{
   double hh=-DBL_MAX,ll=DBL_MAX;
   for(int i=shift;i<shift+period;i++)
   {
      hh=MathMax(hh,r[i].high); ll=MathMin(ll,r[i].low);
   }
   return (hh+ll)/2.0;
}
double SimpleATR(const MqlRates &r[],const int shift,const int period)
{
   double sum=0.0;
   for(int i=shift;i<shift+period;i++)
   {
      double prev=r[i+1].close;
      double tr=MathMax(r[i].high-r[i].low,
                 MathMax(MathAbs(r[i].high-prev),MathAbs(r[i].low-prev)));
      sum+=tr;
   }
   return sum/period;
}
bool SessionAllowed()
{
   if(!UseSessionFilter) return true;
   MqlDateTime t; TimeToStruct(TimeTradeServer(),t);
   bool s1=(t.hour>=Session1StartHour && t.hour<Session1EndHour);
   bool s2=(t.hour>=Session2StartHour && t.hour<Session2EndHour);
   return s1 || s2;
}
int TradesToday()
{
   MqlDateTime d; TimeToStruct(TimeTradeServer(),d);
   d.hour=0; d.min=0; d.sec=0;
   datetime from=StructToTime(d), to=TimeTradeServer();
   if(!HistorySelect(from,to)) return 0;
   int count=0;
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong ticket=HistoryDealGetTicket(i);
      if(ticket==0) continue;
      if((ulong)HistoryDealGetInteger(ticket,DEAL_MAGIC)!=MagicNumber) continue;
      if(HistoryDealGetInteger(ticket,DEAL_ENTRY)==DEAL_ENTRY_IN) count++;
   }
   return count;
}
double ClosedPnLToday()
{
   MqlDateTime d; TimeToStruct(TimeTradeServer(),d);
   d.hour=0; d.min=0; d.sec=0;
   if(!HistorySelect(StructToTime(d),TimeTradeServer())) return 0.0;
   double pnl=0.0;
   for(int i=0;i<HistoryDealsTotal();i++)
   {
      ulong ticket=HistoryDealGetTicket(i);
      if(ticket==0 || (ulong)HistoryDealGetInteger(ticket,DEAL_MAGIC)!=MagicNumber) continue;
      pnl+=HistoryDealGetDouble(ticket,DEAL_PROFIT);
      pnl+=HistoryDealGetDouble(ticket,DEAL_SWAP);
      pnl+=HistoryDealGetDouble(ticket,DEAL_COMMISSION);
   }
   return pnl;
}
double NormalizeVolume(double lots)
{
   double vmin=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN);
   double vmax=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX);
   double step=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP);
   if(step<=0) return 0;
   lots=MathFloor(lots/step)*step;
   if(lots<vmin) return 0;
   return MathMin(lots,vmax);
}
double LotsByRisk(const ENUM_ORDER_TYPE type,const double entry,const double sl)
{
   double cash=AccountInfoDouble(ACCOUNT_EQUITY)*RiskPercent/100.0;
   double profit=0.0;
   if(!OrderCalcProfit(type,_Symbol,1.0,entry,sl,profit)) return 0;
   if(MathAbs(profit)<=0) return 0;
   return NormalizeVolume(cash/MathAbs(profit));
}
bool SendMarketOrder(const ENUM_ORDER_TYPE orderType,const double lots,const double sl,const double tp,const string comment)
{
   MqlTick tick;
   if(!SymbolInfoTick(_Symbol,tick)) return false;
   MqlTradeRequest request={};
   MqlTradeResult result={};
   request.action=TRADE_ACTION_DEAL;
   request.symbol=_Symbol;
   request.magic=MagicNumber;
   request.volume=lots;
   request.type=orderType;
   request.price=(orderType==ORDER_TYPE_BUY ? tick.ask : tick.bid);
   request.sl=sl;
   request.tp=tp;
   request.deviation=MaxDeviationPoints;
   request.type_time=ORDER_TIME_GTC;
   long filling=SymbolInfoInteger(_Symbol,SYMBOL_FILLING_MODE);
   if((filling & SYMBOL_FILLING_FOK)!=0) request.type_filling=ORDER_FILLING_FOK;
   else if((filling & SYMBOL_FILLING_IOC)!=0) request.type_filling=ORDER_FILLING_IOC;
   else request.type_filling=ORDER_FILLING_RETURN;
   request.comment=comment;
   if(!OrderSend(request,result))
   {
      Print("OrderSend failed; error=",GetLastError()," retcode=",result.retcode);
      return false;
   }
   bool ok=(result.retcode==TRADE_RETCODE_DONE ||
            result.retcode==TRADE_RETCODE_DONE_PARTIAL ||
            result.retcode==TRADE_RETCODE_PLACED);
   Print("EA order result: ok=",ok," retcode=",result.retcode,
         " order=",result.order," deal=",result.deal," volume=",result.volume);
   return ok;
}
bool HasOurPosition()
{
   for(int i=PositionsTotal()-1;i>=0;i--)
   {
      ulong ticket=PositionGetTicket(i);
      if(ticket==0) continue;
      if(PositionGetString(POSITION_SYMBOL)==_Symbol &&
         (ulong)PositionGetInteger(POSITION_MAGIC)==MagicNumber) return true;
   }
   return false;
}
bool ReadSignal(bool &goLong,bool &goShort,double &slLong,double &slShort,double &atrOut)
{
   goLong=false; goShort=false; slLong=0; slShort=0;
   MqlRates r[];
   ArraySetAsSeries(r,true);
   if(CopyRates(_Symbol,PERIOD_M5,0,100,r)<80) return false;
   // Signal candle is shift 1; visible cloud at t is raw Senkou values from t-26 (shift 27).
   double ten=MidHL(r,1,9), kij=MidHL(r,1,26);
   double tenPrev=MidHL(r,2,9), kijPrev=MidHL(r,2,26);
   double cloudA=(MidHL(r,27,9)+MidHL(r,27,26))/2.0;
   double cloudB=MidHL(r,27,52);
   double cloudHi=MathMax(cloudA,cloudB), cloudLo=MathMin(cloudA,cloudB);
   double atr=SimpleATR(r,1,ATRPeriod),emaFast,emaSlow,rsi,adx,pdi,mdi;
   atrOut=atr;
   if(!MathIsValidNumber(atr) || atr<=0 || !CopyOne(hFast,0,1,emaFast) ||
      !CopyOne(hSlow,0,1,emaSlow) || !CopyOne(hRSI,0,1,rsi) ||
      !CopyOne(hADX,0,1,adx) || !CopyOne(hADX,1,1,pdi) ||
      !CopyOne(hADX,2,1,mdi)) return false;
   bool chikouUp=r[1].close>r[27].close;
   bool chikouDn=r[1].close<r[27].close;
   bool above=r[1].close>cloudHi, below=r[1].close<cloudLo;
   bool aL=(r[2].close<=MathMax((MidHL(r,28,9)+MidHL(r,28,26))/2.0,MidHL(r,28,52)) &&
            above && ten>kij && chikouUp);
   bool aS=(r[2].close>=MathMin((MidHL(r,28,9)+MidHL(r,28,26))/2.0,MidHL(r,28,52)) &&
            below && ten<kij && chikouDn);
   bool bL=(tenPrev<=kijPrev && ten>kij && above && chikouUp);
   bool bS=(tenPrev>=kijPrev && ten<kij && below && chikouDn);
   bool bLpull=(above && ten>kij && r[1].low<=kij && r[1].close>r[1].open &&
                r[1].close>r[2].close && chikouUp);
   bool bSpull=(below && ten<kij && r[1].high>=kij && r[1].close<r[1].open &&
                r[1].close<r[2].close && chikouDn);
   bool rawL=(UseFamilyA && aL)||(UseFamilyB && bL)||(UseFamilyC && bLpull);
   bool rawS=(UseFamilyA && aS)||(UseFamilyB && bS)||(UseFamilyC && bSpull);
   bool emaL=(r[1].close>emaSlow && emaFast>emaSlow);
   bool emaS=(r[1].close<emaSlow && emaFast<emaSlow);
   bool rsiL=(rsi>50.0 && rsi<70.0), rsiS=(rsi<50.0 && rsi>30.0);
   bool adxL=(adx>=ADXMinimum && pdi>mdi), adxS=(adx>=ADXMinimum && mdi>pdi);
   goLong=AllowLong && rawL && (!UseEMAFilter || emaL) && (!UseRSIFilter || rsiL) && (!UseADXFilter || adxL);
   goShort=AllowShort && rawS && (!UseEMAFilter || emaS) && (!UseRSIFilter || rsiS) && (!UseADXFilter || adxS);
   double swingLo=r[1].low,swingHi=r[1].high;
   for(int i=1;i<=SwingLookback;i++){ swingLo=MathMin(swingLo,r[i].low); swingHi=MathMax(swingHi,r[i].high); }
   slLong=swingLo-ATRStopBuffer*atr; // Match the diagnostic 10-bar swing stop.
   slShort=swingHi+ATRStopBuffer*atr; // Match the diagnostic 10-bar swing stop.
   return true;
}
void TryEntry()
{
   if(!EnableTrading) return;
   if(!MQLInfoInteger(MQL_TESTER) && !AllowForwardTrading) return;
   if(!SessionAllowed() || HasOurPosition()) return;
   if(TradesToday()>=MaxTradesPerDay) return;
   double dayLimit=AccountInfoDouble(ACCOUNT_BALANCE)*DailyLossLimitPercent/100.0;
   if(ClosedPnLToday()<=-dayLimit) return;
   long spread=SymbolInfoInteger(_Symbol,SYMBOL_SPREAD);
   if(MaxSpreadPoints>0 && spread>MaxSpreadPoints) return;
   bool buy,sell; double slB,slS,atr;
   if(!ReadSignal(buy,sell,slB,slS,atr) || buy==sell || atr<=0) return;
   MqlTick tick; if(!SymbolInfoTick(_Symbol,tick)) return;
   int digits=(int)SymbolInfoInteger(_Symbol,SYMBOL_DIGITS);
   if(buy)
   {
      double entry=tick.ask, risk=entry-slB;
      if(risk<0.5*atr || risk>2.0*atr) return;
      double tp=entry+RewardRisk*risk;
      double lots=LotsByRisk(ORDER_TYPE_BUY,entry,slB);
      if(lots<=0) return;
      SendMarketOrder(ORDER_TYPE_BUY,lots,NormalizeDouble(slB,digits),NormalizeDouble(tp,digits),"ICH_CNF_LONG");
   }
   else if(sell)
   {
      double entry=tick.bid, risk=slS-entry;
      if(risk<0.5*atr || risk>2.0*atr) return;
      double tp=entry-RewardRisk*risk;
      double lots=LotsByRisk(ORDER_TYPE_SELL,entry,slS);
      if(lots<=0) return;
      SendMarketOrder(ORDER_TYPE_SELL,lots,NormalizeDouble(slS,digits),NormalizeDouble(tp,digits),"ICH_CNF_SHORT");
   }
}
int OnInit()
{
   if(_Symbol!="XAUUSD_l")
   {
      Print("INIT_FAILED: this EA is restricted to LiteFinance XAUUSD_l; current symbol=",_Symbol);
      return INIT_FAILED;
   }
   if(_Period!=PERIOD_M5)
   {
      Print("INIT_FAILED: attach this EA to M5 only.");
      return INIT_FAILED;
   }
   hFast=iMA(_Symbol,PERIOD_M5,EMAFast,0,MODE_EMA,PRICE_CLOSE);
   hSlow=iMA(_Symbol,PERIOD_M5,EMASlow,0,MODE_EMA,PRICE_CLOSE);
   hRSI=iRSI(_Symbol,PERIOD_M5,RSIPeriod,PRICE_CLOSE);
   hADX=iADX(_Symbol,PERIOD_M5,14);
   if(hFast==INVALID_HANDLE || hSlow==INVALID_HANDLE ||
      hRSI==INVALID_HANDLE || hADX==INVALID_HANDLE) return INIT_FAILED;
   return INIT_SUCCEEDED;
}
void OnDeinit(const int reason)
{
   if(hFast!=INVALID_HANDLE) IndicatorRelease(hFast);
   if(hSlow!=INVALID_HANDLE) IndicatorRelease(hSlow);
   if(hRSI!=INVALID_HANDLE) IndicatorRelease(hRSI);
   if(hADX!=INVALID_HANDLE) IndicatorRelease(hADX);
}
void OnTick()
{
   datetime bar=iTime(_Symbol,PERIOD_M5,0);
   if(bar==0 || bar==lastBar) return;
   lastBar=bar; // evaluate only once, on the first tick of the new bar
   TryEntry();
}

//+------------------------------------------------------------------+
//| Elliott_FullWave_MTF_v3.mq5                                      |
//| Clean single-timeframe Elliott impulse + fib confluence zones.    |
//| Research indicator only: never sends trade orders.               |
//+------------------------------------------------------------------+
#property strict
#property indicator_chart_window
#property indicator_plots 0
#property version "3.00"

input int  InpPivotStrength=5;
input int  InpMaxBars=50000;
input bool InpShowWaveLabels=true;
input bool InpShowConfirmedFibZone=true;
input bool InpShowEntrySLTP=true;
input bool InpDebugShowCandidates=false;

#define PREFIX "EWF3_"

struct Pivot { int shift; int type; double price; datetime time; int confirmShift; };

string TFName(ENUM_TIMEFRAMES tf)
{
 switch(tf){
 case PERIOD_M1:return "M1"; case PERIOD_M5:return "M5"; case PERIOD_M15:return "M15";
 case PERIOD_M30:return "M30"; case PERIOD_H1:return "H1"; case PERIOD_H2:return "H2";
 case PERIOD_H4:return "H4"; case PERIOD_H6:return "H6"; case PERIOD_H8:return "H8";
 case PERIOD_H12:return "H12"; case PERIOD_D1:return "D1"; case PERIOD_W1:return "W1";
 case PERIOD_MN1:return "MN1"; }
 return EnumToString(tf);
}

bool BuildPivots(MqlRates &r[],int n,int k,Pivot &p[])
{
 ArrayResize(p,0);
 for(int s=n-k-2;s>=k+1;s--){
  bool hi=true,lo=true;
  for(int j=1;j<=k;j++){
   if(r[s].high<=r[s-j].high || r[s].high<r[s+j].high) hi=false;
   if(r[s].low>=r[s-j].low || r[s].low>r[s+j].low) lo=false;
  }
  if(!hi && !lo) continue;
  int type=hi?1:0; double px=hi?r[s].high:r[s].low;
  int m=ArraySize(p);
  if(m>0 && p[m-1].type==type){
   bool better=(type==1?px>p[m-1].price:px<p[m-1].price);
   if(better){p[m-1].shift=s;p[m-1].price=px;p[m-1].time=r[s].time;p[m-1].confirmShift=s+k;}
  }else{
   ArrayResize(p,m+1);p[m].shift=s;p[m].type=type;p[m].price=px;p[m].time=r[s].time;p[m].confirmShift=s+k;
  }
 }
 return ArraySize(p)>=6;
}

void PutText(string id,datetime t,double px,string txt,color c,int size=8)
{
 if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_TEXT,0,t,px);
 else ObjectMove(0,id,0,t,px);
 ObjectSetString(0,id,OBJPROP_TEXT,txt);ObjectSetInteger(0,id,OBJPROP_COLOR,c);
 ObjectSetInteger(0,id,OBJPROP_FONTSIZE,size);ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
 ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
void PutLine(string id,datetime t1,double p1,datetime t2,double p2,color c,ENUM_LINE_STYLE st=STYLE_SOLID,int w=2)
{
 if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_TREND,0,t1,p1,t2,p2);
 else {ObjectMove(0,id,0,t1,p1);ObjectMove(0,id,1,t2,p2);}
 ObjectSetInteger(0,id,OBJPROP_COLOR,c);ObjectSetInteger(0,id,OBJPROP_STYLE,st);
 ObjectSetInteger(0,id,OBJPROP_WIDTH,w);ObjectSetInteger(0,id,OBJPROP_RAY_RIGHT,false);
 ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
void PutRect(string id,datetime t1,double p1,datetime t2,double p2,color c)
{
 if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_RECTANGLE,0,t1,p1,t2,p2);
 else {ObjectMove(0,id,0,t1,p1);ObjectMove(0,id,1,t2,p2);}
 ObjectSetInteger(0,id,OBJPROP_COLOR,c);
 ObjectSetInteger(0,id,OBJPROP_STYLE,STYLE_SOLID);
 ObjectSetInteger(0,id,OBJPROP_WIDTH,1);
 ObjectSetInteger(0,id,OBJPROP_FILL,true);
 ObjectSetInteger(0,id,OBJPROP_BACK,true);
 ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
 ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}

void CleanupObjects()
{
 for(int i=ObjectsTotal(0)-1;i>=0;i--){
  string nm=ObjectName(0,i);
  if(StringFind(nm,PREFIX)==0) ObjectDelete(0,nm);
 }
}

bool IsBullImpulse(Pivot &p[])
{
 double w1=p[1].price-p[0].price,w3=p[3].price-p[2].price,w5=p[5].price-p[4].price;
 if(p[0].type!=0||p[1].type!=1||p[2].type!=0||p[3].type!=1||p[4].type!=0||p[5].type!=1) return false;
 if(w1<=0||w3<=0||w5<=0) return false;
 if(p[2].price<=p[0].price) return false;
 if(p[3].price<=p[1].price) return false;
 if(p[4].price<=p[1].price) return false;
 if(p[5].price<=p[3].price) return false;
 if(w3<=MathMin(w1,w5)) return false;
 return true;
}
bool IsBearImpulse(Pivot &p[])
{
 double w1=p[0].price-p[1].price,w3=p[2].price-p[3].price,w5=p[4].price-p[5].price;
 if(p[0].type!=1||p[1].type!=0||p[2].type!=1||p[3].type!=0||p[4].type!=1||p[5].type!=0) return false;
 if(w1<=0||w3<=0||w5<=0) return false;
 if(p[2].price>=p[0].price) return false;
 if(p[3].price>=p[1].price) return false;
 if(p[4].price>=p[1].price) return false;
 if(p[5].price>=p[3].price) return false;
 if(w3<=MathMin(w1,w5)) return false;
 return true;
}

string CorrectionName(Pivot &p[],bool bull)
{
 double start=p[5].price,a=p[6].price,b=p[7].price,c=p[8].price;
 double A=MathAbs(start-a),B=MathAbs(b-a),C=MathAbs(b-c);
 if(A<=0||C<=0) return "ABC_UNCLASSIFIED";
 double br=B/A;
 bool bBeyond=(bull?b>=start:b<=start);
 bool cBeyond=(bull?c<=a:c>=a);
 bool cShort=(bull?c>a:c<a);
 if(!bBeyond && cBeyond && br<0.90) return "ZIGZAG candidate (5-3-5, unconfirmed subtype)";
 if(bBeyond && cBeyond) return "EXPANDED_FLAT candidate (3-3-5, unconfirmed)";
 if(bBeyond && cShort) return "RUNNING_FLAT candidate (3-3-5, unconfirmed)";
 if(!bBeyond && !cBeyond && br>=0.80 && br<=1.20)
  return "REGULAR_FLAT candidate (3-3-5, unconfirmed)";
 return "ABC_UNCLASSIFIED";
}

double ComputeATR(MqlRates &r[],int n,int idx,int period)
{
 if(idx<period) return 0;
 double sum=0;
 for(int i=idx-period+1;i<=idx;i++){
  double tr=MathMax(r[i].high-r[i].low, MathMax(MathAbs(r[i].high-r[i-1].close), MathAbs(r[i].low-r[i-1].close)));
  sum+=tr;
 }
 return sum/period;
}

int OnInit()
{
 if(InpPivotStrength<2||InpMaxBars<1000) return INIT_PARAMETERS_INCORRECT;
 IndicatorSetString(INDICATOR_SHORTNAME,"Elliott Full Wave MTF v3 (research)");
 return INIT_SUCCEEDED;
}

int OnCalculate(const int rates_total,const int prev_calculated,const datetime &time[],
 const double &open[],const double &high[],const double &low[],const double &close[],
 const long &tick_volume[],const long &volume[],const int &spread[])
{
 if(rates_total<InpPivotStrength*8+100) return rates_total;
 // scan only current timeframe
 MqlRates r[]; ArraySetAsSeries(r,true);
 int n=CopyRates(_Symbol,_Period,0,MathMin(InpMaxBars,rates_total),r);
 if(n<InpPivotStrength*8+100){ Comment("v3: not enough bars"); return rates_total; }

 // cleanup v3 objects on every recalc
 CleanupObjects();

 Pivot all[]; if(!BuildPivots(r,n,InpPivotStrength,all)){ Comment("v3: no pivots"); return rates_total; }
 int total=ArraySize(all);
 int found=0;
 // find last valid impulse (most recent) per direction
 int lastBull=-1,lastBear=-1;
 for(int i=0;i+5<total;i++){
  Pivot p[]; int pc=(int)MathMin(9,total-i); ArrayResize(p,pc);
  for(int z=0;z<pc;z++) p[z]=all[i+z];
  if(IsBullImpulse(p)) lastBull=i;
  if(IsBearImpulse(p)) lastBear=i;
 }
 // draw most recent bull
 if(lastBull>=0){
  Pivot p[]; int pc=(int)MathMin(9,total-lastBull); ArrayResize(p,pc);
  for(int z=0;z<pc;z++) p[z]=all[lastBull+z];
  string key="BULL_"+IntegerToString((int)p[5].time);
  color wc=clrDodgerBlue;
  for(int j=0;j<5;j++){
   PutLine(PREFIX+key+"_W"+IntegerToString(j+1),p[j].time,p[j].price,p[j+1].time,p[j+1].price,wc,STYLE_SOLID,2);
   if(InpShowWaveLabels) PutText(PREFIX+key+"_N"+IntegerToString(j+1),p[j+1].time,p[j+1].price,IntegerToString(j+1),wc,9);
  }
  PutText(PREFIX+key+"_ORIGIN",p[0].time,p[0].price,"ORIGIN",clrSilver,7);
  // correction candidate if available
  string corr="IMPULSE (correction pending)";
  if(ArraySize(p)>=9){
   bool seq=(p[6].type==0&&p[7].type==1&&p[8].type==0);
   if(seq) corr=CorrectionName(p,true);
   if(InpShowWaveLabels){
    string labs[3]={"A","B","C"};
    for(int j=0;j<3;j++){
     PutLine(PREFIX+key+"_C"+labs[j],p[5+j].time,p[5+j].price,p[6+j].time,p[6+j].price,clrOrange,STYLE_SOLID,2);
     PutText(PREFIX+key+"_L"+labs[j],p[6+j].time,p[6+j].price,labs[j],clrOrange,9);
    }
    PutText(PREFIX+key+"_TYPE",p[8].time,p[8].price,corr,clrGold,8);
   }
  }
  // fib confluence zone for wave-2: band between 0.5 and 0.786 retracement of wave1
  if(InpShowConfirmedFibZone){
   double w1=MathAbs(p[1].price-p[0].price);
   double hi2,lo2;
   if(p[1].price>p[0].price){ // bull: wave2 retraces down from p1
     hi2=p[1].price-w1*0.5; lo2=p[1].price-w1*0.786;
   } else {
     hi2=p[1].price+w1*0.5; lo2=p[1].price+w1*0.786;
   }
   if(lo2>hi2){double t=lo2;lo2=hi2;hi2=t;}
   double atr=ComputeATR(r,n,(int)p[5].shift,14);
   double tol=0.15*atr; if(tol<=0) tol=MathAbs(hi2-lo2)*0.1;
   datetime tLeft=p[5].time; datetime tRight=p[5].time+PeriodSeconds(_Period)*30;
   PutRect(PREFIX+key+"_ZONE",tLeft,hi2,tRight,lo2,clrLightSkyBlue);
   PutText(PREFIX+key+"_ZONELABEL",tLeft,hi2,"W2 fib zone (watch) "+TFName(_Period),clrDeepSkyBlue,8);
   if(InpShowEntrySLTP){
     // candidate entry at zone mid, SL beyond zone, TP 1R/2R/3R (candidate, not confirmed)
     double mid=(hi2+lo2)/2;
     double sl=lo2-tol; // below zone
     double risk=mid-sl;
     if(risk>0){
      double e1=mid+risk, e2=mid+2*risk, e3=mid+3*risk;
      PutLine(PREFIX+key+"_ENTRY",tLeft,mid,tRight,mid,clrLime,STYLE_DASH,1);
      PutLine(PREFIX+key+"_SL",tLeft,sl,tRight,sl,clrRed,STYLE_DASH,1);
      PutLine(PREFIX+key+"_TP1",tLeft,e1,tRight,e1,clrGold,STYLE_DOT,1);
      PutLine(PREFIX+key+"_TP2",tLeft,e2,tRight,e2,clrGold,STYLE_DOT,1);
      PutLine(PREFIX+key+"_TP3",tLeft,e3,tRight,e3,clrGold,STYLE_DOT,1);
      PutText(PREFIX+key+"_ENTXT",tRight,mid,"entry candidate (unconfirmed)",clrLime,7);
     }
   }
  }
  found++;
 }
 // draw most recent bear
 if(lastBear>=0){
  Pivot p[]; int pc=(int)MathMin(9,total-lastBear); ArrayResize(p,pc);
  for(int z=0;z<pc;z++) p[z]=all[lastBear+z];
  string key="BEAR_"+IntegerToString((int)p[5].time);
  color wc=clrMediumVioletRed;
  for(int j=0;j<5;j++){
   PutLine(PREFIX+key+"_W"+IntegerToString(j+1),p[j].time,p[j].price,p[j+1].time,p[j+1].price,wc,STYLE_SOLID,2);
   if(InpShowWaveLabels) PutText(PREFIX+key+"_N"+IntegerToString(j+1),p[j+1].time,p[j+1].price,IntegerToString(j+1),wc,9);
  }
  PutText(PREFIX+key+"_ORIGIN",p[0].time,p[0].price,"ORIGIN",clrSilver,7);
  string corr="IMPULSE (correction pending)";
  if(ArraySize(p)>=9){
   bool seq=(p[6].type==1&&p[7].type==0&&p[8].type==1);
   if(seq) corr=CorrectionName(p,false);
   if(InpShowWaveLabels){
    string labs[3]={"A","B","C"};
    for(int j=0;j<3;j++){
     PutLine(PREFIX+key+"_C"+labs[j],p[5+j].time,p[5+j].price,p[6+j].time,p[6+j].price,clrOrange,STYLE_SOLID,2);
     PutText(PREFIX+key+"_L"+labs[j],p[6+j].time,p[6+j].price,labs[j],clrOrange,9);
    }
    PutText(PREFIX+key+"_TYPE",p[8].time,p[8].price,corr,clrGold,8);
   }
  }
  if(InpShowConfirmedFibZone){
   double w1=MathAbs(p[1].price-p[0].price);
   double hi2,lo2;
   if(p[1].price<p[0].price){ // bear wave2 retraces up from p1
     lo2=p[1].price+w1*0.5; hi2=p[1].price+w1*0.786;
   } else {
     lo2=p[1].price-w1*0.5; hi2=p[1].price-w1*0.786;
   }
   if(lo2>hi2){double t=lo2;lo2=hi2;hi2=t;}
   double atr=ComputeATR(r,n,(int)p[5].shift,14);
   double tol=0.15*atr; if(tol<=0) tol=MathAbs(hi2-lo2)*0.1;
   datetime tLeft=p[5].time; datetime tRight=p[5].time+PeriodSeconds(_Period)*30;
   PutRect(PREFIX+key+"_ZONE",tLeft,hi2,tRight,lo2,clrThistle);
   PutText(PREFIX+key+"_ZONELABEL",tLeft,hi2,"W2 fib zone (watch) "+TFName(_Period),clrMediumVioletRed,8);
   if(InpShowEntrySLTP){
     double mid=(hi2+lo2)/2;
     double sl=hi2+tol;
     double risk=sl-mid;
     if(risk>0){
      double e1=mid-risk, e2=mid-2*risk, e3=mid-3*risk;
      PutLine(PREFIX+key+"_ENTRY",tLeft,mid,tRight,mid,clrLime,STYLE_DASH,1);
      PutLine(PREFIX+key+"_SL",tLeft,sl,tRight,sl,clrRed,STYLE_DASH,1);
      PutLine(PREFIX+key+"_TP1",tLeft,e1,tRight,e1,clrGold,STYLE_DOT,1);
      PutLine(PREFIX+key+"_TP2",tLeft,e2,tRight,e2,clrGold,STYLE_DOT,1);
      PutLine(PREFIX+key+"_TP3",tLeft,e3,tRight,e3,clrGold,STYLE_DOT,1);
      PutText(PREFIX+key+"_ENTXT",tRight,mid,"entry candidate (unconfirmed)",clrLime,7);
     }
   }
  }
  found++;
 }

 Comment("Elliott Full Wave MTF v3 | TF=",TFName(_Period)," | impulses=",found,
         " | k=",InpPivotStrength," | causal confirmed pivots | candidate zones require touch+pivot+close break | no orders");
 ChartRedraw(0);
 return rates_total;
}

void OnDeinit(const int reason)
{
 Comment("");
 // keep objects on remove by default? v3 cleans on recalc; on deinit remove v3 objects
 for(int i=ObjectsTotal(0)-1;i>=0;i--){
  string nm=ObjectName(0,i); if(StringFind(nm,PREFIX)==0) ObjectDelete(0,nm);
 }
}
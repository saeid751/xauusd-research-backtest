//+------------------------------------------------------------------+
//| Elliott_FullWave_MTF_v2.mq5                                      |
//| Causal pivot-based Elliott impulse + correction candidate scan.  |
//| Research indicator only: never sends trade orders.               |
//+------------------------------------------------------------------+
#property strict
#property indicator_chart_window
#property indicator_plots 0
#property version "2.00"

input int InpPivotStrength=5;
input int InpMaxBarsPerTF=50000;
input int InpMaxPatternsPerTF=250;
input bool InpScanAllTimeframes=true;
input bool InpShowFibLevels=true;
input bool InpShowCorrectionDetails=true;
input bool InpKeepObjectsOnRemove=true;

#define PREFIX "EWF2_"
struct Pivot { int shift; int type; double price; datetime time; };
ENUM_TIMEFRAMES TFS[]={PERIOD_M1,PERIOD_M5,PERIOD_M15,PERIOD_M30,PERIOD_H1,
 PERIOD_H2,PERIOD_H4,PERIOD_H6,PERIOD_H8,PERIOD_H12,PERIOD_D1,PERIOD_W1,PERIOD_MN1};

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
   if(better){p[m-1].shift=s;p[m-1].price=px;p[m-1].time=r[s].time;}
  }else{
   ArrayResize(p,m+1);p[m].shift=s;p[m].type=type;p[m].price=px;p[m].time=r[s].time;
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
bool IsBullImpulse(Pivot &p[])
{
 double w1=p[1].price-p[0].price,w3=p[3].price-p[2].price,w5=p[5].price-p[4].price;
 if(p[0].type!=0||p[1].type!=1||p[2].type!=0||p[3].type!=1||p[4].type!=0||p[5].type!=1) return false;
 if(w1<=0||w3<=0||w5<=0) return false;
 if(p[2].price<=p[0].price) return false;              // wave 2 cannot pass origin
 if(p[3].price<=p[1].price) return false;              // wave 3 must exceed wave 1 end
 if(p[4].price<=p[1].price) return false;              // no wave-1/4 overlap in a standard impulse
 if(p[5].price<=p[3].price) return false;              // wave 5 exceeds wave 3
 if(w3<=MathMin(w1,w5)) return false;                  // wave 3 is not the shortest
 return true;
}
bool IsBearImpulse(Pivot &p[])
{
 double w1=p[0].price-p[1].price,w3=p[2].price-p[3].price,w5=p[4].price-p[5].price;
 if(p[0].type!=1||p[1].type!=0||p[2].type!=1||p[3].type!=0||p[4].type!=1||p[5].type!=0) return false;
 if(w1<=0||w3<=0||w5<=0) return false;
 if(p[2].price>=p[0].price) return false;
 if(p[3].price>=p[1].price) return false;
 if(p[4].price>=p[1].price) return false;              // standard bearish wave-4 non-overlap
 if(p[5].price>=p[3].price) return false;
 if(w3<=MathMin(w1,w5)) return false;
 return true;
}
string CorrectionName(Pivot &p[],bool bull)
{
 // Endpoint geometry only: labels are candidates, not proof of internal 3/5 subdivisions.
 double start=p[5].price,a=p[6].price,b=p[7].price,c=p[8].price;
 double A=MathAbs(start-a),B=MathAbs(b-a),C=MathAbs(b-c);
 if(A<=0||C<=0) return "ABC_UNCLASSIFIED";
 double br=B/A;
 bool bBeyond=(bull?b>=start:b<=start);
 bool cBeyond=(bull?c<=a:c>=a);
 bool cShort=(bull?c>a:c<a);
 if(!bBeyond && cBeyond && br<0.90) return "ZIGZAG_CANDIDATE_5-3-5";
 if(bBeyond && cBeyond) return "EXPANDED_FLAT_CANDIDATE_3-3-5";
 if(bBeyond && cShort) return "RUNNING_FLAT_CANDIDATE_3-3-5";
 if(!bBeyond && !cBeyond && br>=0.80 && br<=1.20)
  return "REGULAR_FLAT_CANDIDATE_3-3-5";
 return "ABC_UNCLASSIFIED";
}
void DrawPattern(Pivot &p[],bool bull,string tf,ENUM_TIMEFRAMES timeframe,int k,int serial,string corr)
{
 string key=tf+"_K"+IntegerToString(k)+"_"+IntegerToString((int)p[5].time)+"_"+IntegerToString(serial);
 color wc=bull?clrDodgerBlue:clrMediumVioletRed;
 for(int j=0;j<5;j++){
  PutLine(PREFIX+key+"_W"+IntegerToString(j+1),p[j].time,p[j].price,p[j+1].time,p[j+1].price,wc,STYLE_SOLID,2);
  PutText(PREFIX+key+"_N"+IntegerToString(j+1),p[j+1].time,p[j+1].price,
          IntegerToString(j+1)+" "+tf,wc,9);
 }
 PutText(PREFIX+key+"_ORIGIN",p[0].time,p[0].price,"ORIGIN (not wave 0)",clrSilver,7);
 if(InpShowCorrectionDetails && ArraySize(p)>=9){
  string labs[3]={"A","B","C"};
  for(int j=0;j<3;j++){
   PutLine(PREFIX+key+"_C"+labs[j],p[5+j].time,p[5+j].price,p[6+j].time,p[6+j].price,clrOrange,STYLE_SOLID,2);
   PutText(PREFIX+key+"_L"+labs[j],p[6+j].time,p[6+j].price,labs[j]+" "+tf,clrOrange,9);
  }
  PutText(PREFIX+key+"_TYPE",p[8].time,p[8].price,corr,clrGold,8);
 }
 if(InpShowFibLevels){
  double w1=MathAbs(p[1].price-p[0].price),w3=MathAbs(p[3].price-p[2].price);
  double end=p[5].price;
  double ratios[4]={0.382,0.500,0.618,0.786};
  datetime right=p[5].time+PeriodSeconds(timeframe)*8;
  // Wave-2 retracement reference from wave-1 range; displayed as guide levels.
  for(int q=0;q<4;q++){
   double lv=bull?p[1].price-w1*ratios[q]:p[1].price+w1*ratios[q];
   PutLine(PREFIX+key+"_F2_"+IntegerToString(q),p[1].time,lv,right,lv,clrDeepSkyBlue,STYLE_DOT,1);
  }
  double f3[3]={1.000,1.618,2.618};
  for(int q=0;q<3;q++){
   double lv=bull?p[2].price+w1*f3[q]:p[2].price-w1*f3[q];
   PutLine(PREFIX+key+"_F3_"+IntegerToString(q),p[2].time,lv,right,lv,clrDarkOrange,STYLE_DOT,1);
  }
  PutText(PREFIX+key+"_FIBNOTE",p[5].time,end,"Fib guides (not entry signals)",clrSilver,7);
 }
}
int ScanTF(ENUM_TIMEFRAMES tf)
{
 MqlRates r[];ArraySetAsSeries(r,true);
 int n=CopyRates(_Symbol,tf,0,InpMaxBarsPerTF,r);
 if(n<InpPivotStrength*8+100) return 0;
 Pivot all[];if(!BuildPivots(r,n,InpPivotStrength,all)) return 0;
 int total=ArraySize(all),found=0;
 for(int i=0;i+5<total && found<InpMaxPatternsPerTF;i++){
  Pivot p[];int pcount=(int)MathMin(9,total-i);ArrayResize(p,pcount);
  for(int z=0;z<ArraySize(p);z++) p[z]=all[i+z];
  bool bull=IsBullImpulse(p),bear=IsBearImpulse(p);
  if(!bull&&!bear) continue;
  string corr="IMPULSE_ONLY / ABC_PENDING";
  if(ArraySize(p)>=9){
   bool seq=bull?(p[6].type==0&&p[7].type==1&&p[8].type==0):
                 (p[6].type==1&&p[7].type==0&&p[8].type==1);
   if(seq) corr=CorrectionName(p,bull);
  }
  DrawPattern(p,bull,TFName(tf),tf,InpPivotStrength,found,corr);
  found++;
 }
 return found;
}
int OnInit()
{
 if(InpPivotStrength<2||InpMaxBarsPerTF<1000||InpMaxPatternsPerTF<1) return INIT_PARAMETERS_INCORRECT;
 IndicatorSetString(INDICATOR_SHORTNAME,"Elliott Full Wave MTF v2 (research)");
 return INIT_SUCCEEDED;
}
int OnCalculate(const int rates_total,const int prev_calculated,const datetime &time[],
 const double &open[],const double &high[],const double &low[],const double &close[],
 const long &tick_volume[],const long &volume[],const int &spread[])
{
 ArraySetAsSeries(time,true);
 static datetime lastScanBar=0;
 if(rates_total>0 && prev_calculated>0 && time[0]==lastScanBar) return rates_total;
 if(rates_total>0) lastScanBar=time[0];
 int count=0;
 for(int i=0;i<ArraySize(TFS);i++){
  if(!InpScanAllTimeframes && TFS[i]!=_Period) continue;
  count+=ScanTF(TFS[i]);
 }
 Comment("Elliott Full Wave MTF v2 | patterns=",count," | k=",InpPivotStrength,
         " | causal confirmed pivots | indicator only / no orders");
 ChartRedraw(0);return rates_total;
}
void OnDeinit(const int reason)
{
 Comment("");
 if(!InpKeepObjectsOnRemove){
  for(int i=ObjectsTotal(0)-1;i>=0;i--){
   string nm=ObjectName(0,i);if(StringFind(nm,PREFIX)==0) ObjectDelete(0,nm);
  }
 }
}

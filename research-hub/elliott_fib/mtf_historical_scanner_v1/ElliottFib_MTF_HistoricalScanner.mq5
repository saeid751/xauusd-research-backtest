//+------------------------------------------------------------------+
//| ElliottFib_MTF_HistoricalScanner.mq5                              |
//| Read-only multi-timeframe historical Elliott/Fibonacci scanner.  |
//| No orders are sent. Research tool; compile/test before use.       |
//+------------------------------------------------------------------+
#property strict
#property indicator_chart_window
#property indicator_plots 0
#property version "1.00"

input int    InpPivotStrength=5;
input int    InpATRPeriod=14;
input double InpOverlapATR=0.25;
input double InpStopATR=0.10;
input double InpTargetR=1.0;
input int    InpMaxBarsPerTF=50000;
input int    InpMaxSetupsPerTF=500;
input int    InpMaxHoldingBars=200;
input bool   InpShowAllTimeframes=true;
input bool   InpShowTradeLevels=true;
input bool   InpDeleteOwnObjectsOnRemove=false;

#define PREFIX "EWF_MTF_HIST_"
struct Pivot { int shift; int type; double price; datetime time; };

ENUM_TIMEFRAMES TFS[]={PERIOD_M1,PERIOD_M5,PERIOD_M15,PERIOD_M30,
 PERIOD_H1,PERIOD_H2,PERIOD_H4,PERIOD_H6,PERIOD_H8,PERIOD_H12,
 PERIOD_D1,PERIOD_W1,PERIOD_MN1};
string TFName(ENUM_TIMEFRAMES tf)
{
 switch(tf){
 case PERIOD_M1:return "M1"; case PERIOD_M5:return "M5";
 case PERIOD_M15:return "M15"; case PERIOD_M30:return "M30";
 case PERIOD_H1:return "H1"; case PERIOD_H2:return "H2";
 case PERIOD_H4:return "H4"; case PERIOD_H6:return "H6";
 case PERIOD_H8:return "H8"; case PERIOD_H12:return "H12";
 case PERIOD_D1:return "D1"; case PERIOD_W1:return "W1";
 case PERIOD_MN1:return "MN1"; }
 return EnumToString(tf);
}
double ATRAt(MqlRates &r[],int n,int shift,int period)
{
 if(shift+period+1>=n) return 0.0;
 double sum=0.0;
 for(int x=shift;x<shift+period;x++){
  double tr1=r[x].high-r[x].low;
  double tr2=MathAbs(r[x].high-r[x+1].close);
  double tr3=MathAbs(r[x].low-r[x+1].close);
  sum+=MathMax(tr1,MathMax(tr2,tr3));
 }
 return sum/period;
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
  int type=hi?1:0; double price=hi?r[s].high:r[s].low;
  int m=ArraySize(p);
  if(m>0 && p[m-1].type==type){
   bool extreme=(type==1?price>p[m-1].price:price<p[m-1].price);
   if(extreme){p[m-1].shift=s;p[m-1].price=price;p[m-1].time=r[s].time;}
  }else{
   ArrayResize(p,m+1);p[m].shift=s;p[m].type=type;
   p[m].price=price;p[m].time=r[s].time;
  }
 }
 return ArraySize(p)>=5;
}
void TextObj(string id,datetime t,double price,string txt,color c,int size=8)
{
 if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_TEXT,0,t,price);
 else ObjectMove(0,id,0,t,price);
 ObjectSetString(0,id,OBJPROP_TEXT,txt);
 ObjectSetInteger(0,id,OBJPROP_COLOR,c);
 ObjectSetInteger(0,id,OBJPROP_FONTSIZE,size);
 ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
 ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
void LineObj(string id,datetime t1,double p1,datetime t2,double p2,color c,ENUM_LINE_STYLE st=STYLE_SOLID,int w=1)
{
 if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_TREND,0,t1,p1,t2,p2);
 else {ObjectMove(0,id,0,t1,p1);ObjectMove(0,id,1,t2,p2);}
 ObjectSetInteger(0,id,OBJPROP_COLOR,c);ObjectSetInteger(0,id,OBJPROP_STYLE,st);
 ObjectSetInteger(0,id,OBJPROP_WIDTH,w);ObjectSetInteger(0,id,OBJPROP_RAY_RIGHT,false);
 ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
void RectangleObj(string id,datetime t1,double hi,datetime t2,double lo,color c)
{
 if(ObjectFind(0,id)<0) ObjectCreate(0,id,OBJ_RECTANGLE,0,t1,hi,t2,lo);
 else {ObjectMove(0,id,0,t1,hi);ObjectMove(0,id,1,t2,lo);}
 ObjectSetInteger(0,id,OBJPROP_COLOR,c);ObjectSetInteger(0,id,OBJPROP_FILL,true);
 ObjectSetInteger(0,id,OBJPROP_BACK,true);ObjectSetInteger(0,id,OBJPROP_SELECTABLE,false);
 ObjectSetInteger(0,id,OBJPROP_HIDDEN,true);
}
string Outcome(MqlRates &r[],int n,int entryShift,double entry,double sl,double tp)
{
 // Series array: smaller shift is later in time. Stop-first if both hit in one bar.
 int oldest=MathMax(1,entryShift-InpMaxHoldingBars);\n for(int s=entryShift-1;s>=oldest;s--){
  bool stop=(r[s].low<=sl),target=(r[s].high>=tp);
  if(stop && target) return "AMBIGUOUS_STOP_FIRST";
  if(stop) return "SL";
  if(target) return "TP";
 }
 return (oldest==1 && entryShift<=InpMaxHoldingBars+1) ? "OPEN_OR_DATA_END" : "EXPIRED";
}
int ScanTF(ENUM_TIMEFRAMES tf)
{
 MqlRates r[];ArraySetAsSeries(r,true);
 int requested=MathMax(InpMaxBarsPerTF,InpPivotStrength*8+100);
 int n=CopyRates(_Symbol,tf,0,requested,r);
 if(n<InpPivotStrength*8+100) return 0;
 Pivot p[];if(!BuildPivots(r,n,InpPivotStrength,p)) return 0;
 int found=0,limit=MathMin(ArraySize(p)-4,InpMaxSetupsPerTF);
 string tag=TFName(tf);
 for(int i=0;i<limit;i++){
  Pivot p0=p[i],p1=p[i+1],a=p[i+2],b=p[i+3],c=p[i+4];
  if(p0.type!=0||p1.type!=1||a.type!=0||b.type!=1||c.type!=0) continue;
  if(!(p1.price>p0.price && a.price<p1.price && b.price>a.price &&
       c.price<b.price && c.price>p0.price)) continue;
  double w1=p1.price-p0.price,alen=p1.price-a.price;
  if(w1<=0||alen<=0) continue;
  double atr=ATRAt(r,n,b.shift,InpATRPeriod);
  if(atr<=0) continue;
  double tol=MathMax(InpOverlapATR*atr,0.005*w1);
  double zlo=-DBL_MAX,zhi=DBL_MAX,brr=0,bex=0,bscore=DBL_MAX;
  double retrs[]={0.382,0.500,0.618,0.786};
  double exts[]={0.618,1.000,1.272,1.618,2.000};
  for(int x=0;x<4;x++) for(int y=0;y<5;y++){
   double rp=p1.price-w1*retrs[x], ep=b.price-alen*exts[y];
   double low=MathMax(rp-tol,ep-tol), high=MathMin(rp+tol,ep+tol);
   if(low<=high && c.price>=low && c.price<=high){
    double score=(high-low)/atr;
    if(score<bscore){bscore=score;zlo=low;zhi=high;brr=retrs[x];bex=exts[y];}
   }
  }
  if(bscore==DBL_MAX) continue;
  int entryShift=c.shift-InpPivotStrength-1;
  if(entryShift<1 || entryShift>=n) continue;
  double entry=r[entryShift].open;
  double atrC=ATRAt(r,n,c.shift,InpATRPeriod);
  if(atrC<=0) continue;
  double sl=c.price-InpStopATR*atrC,risk=entry-sl;
  if(risk<=0) continue;
  double tp=entry+InpTargetR*risk;
  string key=tag+"_K"+IntegerToString(InpPivotStrength)+"_"+IntegerToString((int)c.time);
  color wave=clrDodgerBlue;
  LineObj(PREFIX+key+"_W1",p0.time,p0.price,p1.time,p1.price,wave,STYLE_SOLID,2);
  LineObj(PREFIX+key+"_A",p1.time,p1.price,a.time,a.price,clrOrange);
  LineObj(PREFIX+key+"_B",a.time,a.price,b.time,b.price,clrOrange);
  LineObj(PREFIX+key+"_C",b.time,b.price,c.time,c.price,clrLimeGreen);
  TextObj(PREFIX+key+"_0",p0.time,p0.price,"0 "+tag,clrDodgerBlue);
  TextObj(PREFIX+key+"_1",p1.time,p1.price,"1 "+tag,clrDodgerBlue);
  TextObj(PREFIX+key+"_A_TX",a.time,a.price,"A",clrOrange);
  TextObj(PREFIX+key+"_B_TX",b.time,b.price,"B",clrOrange);
  TextObj(PREFIX+key+"_C_TX",c.time,c.price,"C",clrLimeGreen);
  datetime right=r[entryShift].time+PeriodSeconds(tf)*18;
  for(int x=0;x<4;x++){
   double fibPrice=p1.price-w1*retrs[x];
   LineObj(PREFIX+key+"_RET"+IntegerToString(x),p1.time,fibPrice,right,fibPrice,clrDeepSkyBlue,STYLE_DOT,1);
  }
  for(int y=0;y<5;y++){
   double fibPrice=b.price-alen*exts[y];
   LineObj(PREFIX+key+"_EXT"+IntegerToString(y),b.time,fibPrice,right,fibPrice,clrDarkOrange,STYLE_DOT,1);
  }
  RectangleObj(PREFIX+key+"_ZONE",c.time,zhi,right,zlo,clrDarkSeaGreen);
  string result=Outcome(r,n,entryShift,entry,sl,tp);
  TextObj(PREFIX+key+"_RESULT",r[entryShift].time,entry,
          tag+" "+result+" R:"+DoubleToString(brr,3)+"/"+DoubleToString(bex,3),
          result=="TP"?clrLimeGreen:(result=="SL"?clrTomato:clrGold),8);
  if(InpShowTradeLevels){
   datetime endTime=r[0].time;
   LineObj(PREFIX+key+"_ENTRY",r[entryShift].time,entry,endTime,entry,clrAqua,STYLE_DASH,1);
   LineObj(PREFIX+key+"_SL",r[entryShift].time,sl,endTime,sl,clrTomato,STYLE_DASH,1);
   LineObj(PREFIX+key+"_TP",r[entryShift].time,tp,endTime,tp,clrLimeGreen,STYLE_DASH,1);
  }
  found++;if(found>=InpMaxSetupsPerTF) break;
 }
 return found;
}
int OnInit()
{
 if(InpPivotStrength<3||InpATRPeriod<2||InpMaxBarsPerTF<1000||InpMaxHoldingBars<1) return INIT_PARAMETERS_INCORRECT;
 IndicatorSetString(INDICATOR_SHORTNAME,"Elliott/Fib MTF Historical Scanner");
 return INIT_SUCCEEDED;
}
int OnCalculate(const int rates_total,const int prev_calculated,const datetime &time[],
 const double &open[],const double &high[],const double &low[],const double &close[],
 const long &tick_volume[],const long &volume[],const int &spread[])
{
 if(prev_calculated>0) return rates_total;
 int total=ArraySize(TFS),shown=0;
 for(int i=0;i<total;i++){
  if(!InpShowAllTimeframes && TFS[i]!=_Period) continue;
  shown+=ScanTF(TFS[i]);
 }
 Comment("Elliott/Fib MTF historical scan | k=",InpPivotStrength,
         " | setups drawn=",shown," | read-only / no orders");
 ChartRedraw(0);
 return rates_total;
}
void OnDeinit(const int reason)
{
 Comment("");
 if(InpDeleteOwnObjectsOnRemove){
  for(int i=ObjectsTotal(0)-1;i>=0;i--){
   string name=ObjectName(0,i);
   if(StringFind(name,PREFIX)==0) ObjectDelete(0,name);
  }
 }
}

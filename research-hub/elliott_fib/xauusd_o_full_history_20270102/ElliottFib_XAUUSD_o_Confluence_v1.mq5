//+------------------------------------------------------------------+
//| ElliottFib_XAUUSD_o_Confluence_v1.mq5                            |
//| Research indicator: current-TF Fibonacci confluence zones        |
//| (Retracement + Extension, 3 anchors) and Entry/SL/TP1-3 plan.    |
//| No orders. Objects prefixed EFC_<SYMBOL>_ are removed on TF      |
//| change so manual drawings and other indicators stay untouched.   |
//+------------------------------------------------------------------+
#property copyright "Research (EASYTRADER_FIB_CONFLUENCE_FULL_HISTORY_20270102)"
#property version   "1.00"
#property description "Fibonacci Retracement+Extension confluence zones, current TF only."
#property indicator_chart_window
#property indicator_plots 0

input int    InpPivotStrength   = 5;
input int    InpATRPeriod       = 14;
input double InpTolATR          = 0.20;   // cluster tolerance (selected on DEV = 0.20)
input double InpStopBufferATR   = 0.50;   // structural SL buffer, must be 0.5..2.0 ATR
input int    InpLookbackBars    = 3000;
input int    InpMaxZonesDrawn   = 3;
input bool   InpShowRSIDivergence  = true;
input bool   InpShowMACDDivergence = true;
input int    InpMaxDivergencesDrawn = 12;

double  g_retrW1[4] = {0.382,0.500,0.618,0.786};
double  g_extA[5]   = {0.618,1.000,1.272,1.618,2.000};
double  g_retrAB[5] = {0.236,0.382,0.500,0.618,0.786};

int      g_atrHandle = INVALID_HANDLE;
int      g_rsiHandle = INVALID_HANDLE;
int      g_macdHandle = INVALID_HANDLE;
string   g_prefix = "";
datetime g_lastBar = 0;

void stringsClean(string pfx);
void DeleteOurObjects();
bool DrawFibTradePlan(const ENUM_TIMEFRAMES setup_tf, const ulong setup_id,
                      const bool is_buy, const double entry_price, const double structural_sl);

struct Pivot { int shift; int type; double price; datetime time; };

int DrawDivergences(Pivot &pv[], int pivot_count, const double &rsi[], const double &macd[],
                    bool rsi_ready, bool macd_ready, int max_drawn);
void DrawOneDivergence(string kind, const Pivot &older, const Pivot &newer, double osc_old, double osc_new,
                       bool bullish, bool hidden, int sequence);

struct Level { double price; string family; string anchor; double ratio; };

struct Cluster {
   bool   valid;
   bool   strong;
   double zone_low, zone_high, zone_mid, width, atr;
   int    n_levels, n_anchors, n_families;
   string ratios;
};

string PrefixTF(){ return g_prefix + IntegerToString((int)Period()) + "_"; }

void DeleteOurObjects(){
   int total = ObjectsTotal(0, -1, -1);
   for(int i = total-1; i >= 0; i--){
      string nm = ObjectName(0, i, -1, -1);
      if(StringFind(nm, g_prefix) == 0) ObjectDelete(0, nm);
   }
}

// Draws only the active chart timeframe's confirmed trade plan.
bool DrawFibTradePlan(const ENUM_TIMEFRAMES setup_tf, const ulong setup_id,
                      const bool is_buy, const double entry_price,
                      const double structural_sl)
{
   if(setup_tf != (ENUM_TIMEFRAMES)_Period) return false;
   if(entry_price <= 0.0 || structural_sl <= 0.0 || entry_price == structural_sl) return false;
   if(is_buy && structural_sl >= entry_price) return false;
   if(!is_buy && structural_sl <= entry_price) return false;

   const double risk = MathAbs(entry_price - structural_sl);
   const double tp1  = is_buy ? entry_price + risk     : entry_price - risk;
   const double tp2  = is_buy ? entry_price + 2.0*risk : entry_price - 2.0*risk;
   const double tp3  = is_buy ? entry_price + 3.0*risk : entry_price - 3.0*risk;
   const int digits = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   const string tf_text = EnumToString(setup_tf);
   const string prefix = PrefixTF() + "PLAN_" + (string)setup_id + "_";
   ObjectsDeleteAll(0, prefix);

   datetime label_time = iTime(_Symbol, setup_tf, 0);
   if(label_time <= 0) label_time = TimeCurrent();
   label_time += (datetime)(MathMax(1, PeriodSeconds(setup_tf)) * 3);

   string names[5]  = {"ENTRY","SL","TP1","TP2","TP3"};
   double prices[5] = {entry_price, structural_sl, tp1, tp2, tp3};
   color colors[5]  = {clrDodgerBlue, clrTomato, clrLimeGreen, clrMediumSeaGreen, clrSeaGreen};
   ENUM_LINE_STYLE styles[5] = {STYLE_SOLID, STYLE_DASH, STYLE_DOT, STYLE_DOT, STYLE_DOT};
   int widths[5] = {2,2,1,1,1};
   bool ok = true;
   for(int i = 0; i < 5; i++){
      string line_name = prefix + names[i] + "_LINE";
      string text_name = prefix + names[i] + "_LABEL";
      if(!ObjectCreate(0, line_name, OBJ_HLINE, 0, 0, prices[i])){ ok = false; continue; }
      ObjectSetInteger(0, line_name, OBJPROP_COLOR, colors[i]);
      ObjectSetInteger(0, line_name, OBJPROP_STYLE, styles[i]);
      ObjectSetInteger(0, line_name, OBJPROP_WIDTH, widths[i]);
      ObjectSetInteger(0, line_name, OBJPROP_SELECTABLE, false);
      ObjectSetInteger(0, line_name, OBJPROP_HIDDEN, true);
      ObjectSetString(0, line_name, OBJPROP_TOOLTIP, names[i] + " " + DoubleToString(prices[i], digits));

      if(!ObjectCreate(0, text_name, OBJ_TEXT, 0, label_time, prices[i])){ ok = false; continue; }
      string label = names[i] + "  " + DoubleToString(prices[i], digits);
      if(i == 0) label = (is_buy ? "BUY " : "SELL ") + label + "  |  " + tf_text;
      ObjectSetString(0, text_name, OBJPROP_TEXT, label);
      ObjectSetInteger(0, text_name, OBJPROP_COLOR, colors[i]);
      ObjectSetInteger(0, text_name, OBJPROP_FONTSIZE, 9);
      ObjectSetInteger(0, text_name, OBJPROP_ANCHOR, ANCHOR_LEFT);
      ObjectSetInteger(0, text_name, OBJPROP_SELECTABLE, false);
      ObjectSetInteger(0, text_name, OBJPROP_HIDDEN, true);
   }
   ChartRedraw(0);
   return ok;
}

void DrawOneDivergence(string kind, const Pivot &older, const Pivot &newer, double osc_old, double osc_new,
                       bool bullish, bool hidden, int sequence)
{
   string type = hidden ? "HIDDEN" : "REGULAR";
   string side = bullish ? "BULL" : "BEAR";
   // Short unique name: MT5 limits object names to 63 characters, so do not
   // embed full pivot timestamps (H1/H4 names exceeded the limit).
   string base = PrefixTF() + "DIV_" + kind + "_" + (hidden ? "HID" : "REG") + "_" +
                 (bullish ? "BULL" : "BEAR") + "_" + IntegerToString(sequence);
   if(ObjectFind(0, base + "_LINE") >= 0) return;

   if(!ObjectCreate(0, base + "_LINE", OBJ_TREND, 0,
                    older.time, older.price, newer.time, newer.price)) return;
   ObjectSetInteger(0, base + "_LINE", OBJPROP_COLOR,
                    bullish ? (hidden ? clrAqua : clrLimeGreen) :
                              (hidden ? clrMagenta : clrTomato));
   ObjectSetInteger(0, base + "_LINE", OBJPROP_STYLE, hidden ? STYLE_DASH : STYLE_SOLID);
   ObjectSetInteger(0, base + "_LINE", OBJPROP_WIDTH, 2);
   ObjectSetInteger(0, base + "_LINE", OBJPROP_RAY_RIGHT, false);
   ObjectSetInteger(0, base + "_LINE", OBJPROP_SELECTABLE, false);
   ObjectSetInteger(0, base + "_LINE", OBJPROP_HIDDEN, true);
   ObjectSetString(0, base + "_LINE", OBJPROP_TOOLTIP,
                   kind + " " + type + " " + side +
                   " | price " + DoubleToString(older.price, _Digits) + " -> " +
                   DoubleToString(newer.price, _Digits) +
                   " | osc " + DoubleToString(osc_old, 2) + " -> " + DoubleToString(osc_new, 2));

   datetime mid_time = older.time + (datetime)((newer.time - older.time) / 2);
   double mid_price = (older.price + newer.price) / 2.0;
   string label = kind + " " + type + " " + side +
                  " (" + DoubleToString(osc_old, 3) + "->" + DoubleToString(osc_new, 3) + ")";
   if(ObjectCreate(0, base + "_TEXT", OBJ_TEXT, 0, mid_time, mid_price))
   {
      ObjectSetString(0, base + "_TEXT", OBJPROP_TEXT, label);
      ObjectSetInteger(0, base + "_TEXT", OBJPROP_COLOR,
                       bullish ? (hidden ? clrAqua : clrLimeGreen) :
                                 (hidden ? clrMagenta : clrTomato));
      ObjectSetInteger(0, base + "_TEXT", OBJPROP_FONTSIZE, 8);
      ObjectSetInteger(0, base + "_TEXT", OBJPROP_ANCHOR, ANCHOR_CENTER);
      ObjectSetInteger(0, base + "_TEXT", OBJPROP_SELECTABLE, false);
      ObjectSetInteger(0, base + "_TEXT", OBJPROP_HIDDEN, true);
   }
}

int DrawDivergences(Pivot &pv[], int pivot_count, const double &rsi[], const double &macd[],
                    bool rsi_ready, bool macd_ready, int max_drawn)
{
   int drawn = 0;
   int rsi_count = 0, macd_count = 0;
   for(int i = pivot_count - 1; i >= 1 && drawn < max_drawn; i--)
   {
      Pivot newer = pv[i];
      // nearest earlier confirmed pivot of the same type (0=bottom, 1=top)
      int olderIndex = -1;
      for(int j = i - 1; j >= 0; j--)
      {
         if(pv[j].type == newer.type)
         {
            olderIndex = j;
            break;
         }
      }
      if(olderIndex < 0) continue;
      Pivot older = pv[olderIndex];
      int ns = newer.shift, os = older.shift;
      if(ns < 0 || os < 0) continue;

      bool priceHigher = newer.price > older.price;
      bool priceLower  = newer.price < older.price;
      bool oscHigher, oscLower;

      if(newer.type == 0) // swing lows: bullish regular / hidden
      {
         if(rsi_ready && ns < ArraySize(rsi) && os < ArraySize(rsi))
         {
            oscHigher = rsi[ns] > rsi[os];
            oscLower  = rsi[ns] < rsi[os];
            if((priceLower && oscHigher) || (priceHigher && oscLower))
            {
               bool hidden = priceHigher && oscLower;
               DrawOneDivergence("RSI", older, newer, rsi[os], rsi[ns], true, hidden, ++rsi_count);
               drawn++;
               if(drawn >= max_drawn) break;
            }
         }
         if(macd_ready && ns < ArraySize(macd) && os < ArraySize(macd))
         {
            oscHigher = macd[ns] > macd[os];
            oscLower  = macd[ns] < macd[os];
            if((priceLower && oscHigher) || (priceHigher && oscLower))
            {
               bool hidden = priceHigher && oscLower;
               DrawOneDivergence("MACD", older, newer, macd[os], macd[ns], true, hidden, ++macd_count);
               drawn++;
            }
         }
      }
      else // swing highs: bearish regular / hidden
      {
         if(rsi_ready && ns < ArraySize(rsi) && os < ArraySize(rsi))
         {
            oscHigher = rsi[ns] > rsi[os];
            oscLower  = rsi[ns] < rsi[os];
            if((priceHigher && oscLower) || (priceLower && oscHigher))
            {
               bool hidden = priceLower && oscHigher;
               DrawOneDivergence("RSI", older, newer, rsi[os], rsi[ns], false, hidden, ++rsi_count);
               drawn++;
               if(drawn >= max_drawn) break;
            }
         }
         if(macd_ready && ns < ArraySize(macd) && os < ArraySize(macd))
         {
            oscHigher = macd[ns] > macd[os];
            oscLower  = macd[ns] < macd[os];
            if((priceHigher && oscLower) || (priceLower && oscHigher))
            {
               bool hidden = priceLower && oscHigher;
               DrawOneDivergence("MACD", older, newer, macd[os], macd[ns], false, hidden, ++macd_count);
               drawn++;
            }
         }
      }
   }
   return drawn;
}

void DrawZone(string prefix, int id, datetime t1, datetime t2, double lo, double hi,
              bool is_buy, string text)
{
   string rn = prefix + "ZONE_" + IntegerToString(id);
   if(ObjectFind(0, rn) < 0){
      if(!ObjectCreate(0, rn, OBJ_RECTANGLE, 0, t1, hi, t2, lo)) return;
   } else {
      ObjectMove(0, rn, 0, t1, hi);
      ObjectMove(0, rn, 1, t2, lo);
   }
   ObjectSetInteger(0, rn, OBJPROP_COLOR, is_buy ? clrRoyalBlue : clrFireBrick);
   ObjectSetInteger(0, rn, OBJPROP_FILL, true);
   ObjectSetInteger(0, rn, OBJPROP_BACK, true);
   ObjectSetInteger(0, rn, OBJPROP_SELECTABLE, false);
   ObjectSetInteger(0, rn, OBJPROP_HIDDEN, true);
   ObjectSetString(0, rn, OBJPROP_TOOLTIP, text);

   string ln = prefix + "ZONETXT_" + IntegerToString(id);
   datetime tm = t2 + (datetime)PeriodSeconds(_Period) * 2;
   if(ObjectFind(0, ln) < 0){
      if(!ObjectCreate(0, ln, OBJ_TEXT, 0, tm, (lo+hi)/2.0)) return;
   } else ObjectMove(0, ln, 0, tm, (lo+hi)/2.0);
   ObjectSetString(0, ln, OBJPROP_TEXT, (is_buy ? "ZONE BUY " : "ZONE SELL ") + text);
   ObjectSetInteger(0, ln, OBJPROP_COLOR, is_buy ? clrRoyalBlue : clrFireBrick);
   ObjectSetInteger(0, ln, OBJPROP_FONTSIZE, 8);
   ObjectSetInteger(0, ln, OBJPROP_SELECTABLE, false);
   ObjectSetInteger(0, ln, OBJPROP_HIDDEN, true);
}

void DrawPanel(string line1, string line2, string line3, color col)
{
   string p = PrefixTF() + "PANEL_";
   for(int i = 0; i < 3; i++){
      string nm = p + IntegerToString(i);
      if(ObjectFind(0, nm) < 0){
         if(!ObjectCreate(0, nm, OBJ_LABEL, 0, 0, 0)) continue;
      }
      ObjectSetInteger(0, nm, OBJPROP_CORNER, CORNER_LEFT_UPPER);
      ObjectSetInteger(0, nm, OBJPROP_XDISTANCE, 8);
      ObjectSetInteger(0, nm, OBJPROP_YDISTANCE, 18 + i*16);
      ObjectSetInteger(0, nm, OBJPROP_FONTSIZE, 9);
      ObjectSetInteger(0, nm, OBJPROP_COLOR, i == 0 ? col : clrWhite);
      ObjectSetString(0, nm, OBJPROP_TEXT, i == 0 ? line1 : (i == 1 ? line2 : line3));
      ObjectSetInteger(0, nm, OBJPROP_SELECTABLE, false);
      ObjectSetInteger(0, nm, OBJPROP_HIDDEN, true);
   }
}

bool BuildPivots(int count, const datetime &t[], const double &h[], const double &l[], int k, Pivot &out[])
{
   ArrayResize(out, 0);
   // series arrays: scan oldest -> newest closed bars (shift count-1 .. k+1)
   for(int s = count - k - 1; s >= k + 1; s--){
      bool isHigh = true, isLow = true;
      for(int j = 1; j <= k; j++){
         if(h[s] <= h[s-j] || h[s] < h[s+j]) isHigh = false;
         if(l[s] >= l[s-j] || l[s] > l[s+j]) isLow = false;
      }
      if(!isHigh && !isLow) continue;
      int typ = isHigh ? 1 : 0;
      double price = isHigh ? h[s] : l[s];
      int m = ArraySize(out);
      if(m > 0 && out[m-1].type == typ){
         bool more = (typ == 1) ? (price > out[m-1].price) : (price < out[m-1].price);
         if(more){
            out[m-1].shift = s; out[m-1].price = price; out[m-1].time = t[s];
         }
      } else {
         ArrayResize(out, m+1);
         out[m].shift = s; out[m].type = typ; out[m].price = price; out[m].time = t[s];
      }
   }
   return ArraySize(out) >= 5;
}

void BuildLevels(double p0, double p1, double A, double B, int direction, Level &lv[])
{
   double L  = MathAbs(p1 - p0);
   double LA = MathAbs(A - p1);
   double LB = MathAbs(B - A);
   ArrayResize(lv, 14);
   int n = 0;
   for(int i = 0; i < 4; i++){
      lv[n].price = p1 - direction * L * g_retrW1[i]; lv[n].family = "retracement"; lv[n].anchor = "RETR_W1"; lv[n].ratio = g_retrW1[i]; n++;
   }
   for(int i = 0; i < 5; i++){
      lv[n].price = B - direction * LA * g_extA[i]; lv[n].family = "extension"; lv[n].anchor = "EXT_A"; lv[n].ratio = g_extA[i]; n++;
   }
   for(int i = 0; i < 5; i++){
      lv[n].price = B - direction * LB * g_retrAB[i]; lv[n].family = "retracement"; lv[n].anchor = "RETR_AB"; lv[n].ratio = g_retrAB[i]; n++;
   }
}

Cluster FindCluster(Level &lv[], double tol, double atr, double cprice, int direction)
{
   Cluster best; best.valid = false; best.strong = false;
   int n = ArraySize(lv);
   for(int i = 0; i < n; i++){
      double pmin = lv[i].price, pmax = lv[i].price;
      bool hasR1=false, hasEA=false, hasRAB=false, hasRetr=false, hasExt=false;
      int nl = 0;
      string ratios = "";
      for(int j = 0; j < n; j++){
         if(MathAbs(lv[j].price - lv[i].price) <= tol){
            pmin = MathMin(pmin, lv[j].price);
            pmax = MathMax(pmax, lv[j].price);
            nl++;
            if(lv[j].anchor == "RETR_W1") hasR1 = true;
            if(lv[j].anchor == "EXT_A") hasEA = true;
            if(lv[j].anchor == "RETR_AB") hasRAB = true;
            if(lv[j].family == "retracement") hasRetr = true;
            if(lv[j].family == "extension") hasExt = true;
            ratios += lv[j].anchor + ":" + DoubleToString(lv[j].ratio, 3) + "  ";
         }
      }
      int anchors = (hasR1?1:0) + (hasEA?1:0) + (hasRAB?1:0);
      int fams = (hasRetr?1:0) + (hasExt?1:0);
      if(nl < 3 || anchors < 2) continue;
      bool strong = (anchors >= 3 && fams >= 2);
      bool weak = (anchors == 2 && fams >= 2);
      bool single = (anchors >= 2 && fams == 1);
      if(!strong && !weak && !single) continue;
      double zlo = pmin - tol, zhi = pmax + tol;
      bool hasC = (cprice >= zlo && cprice <= zhi);
      if(!hasC) continue;
      double width = zhi - zlo;
      // prefer strong, then smallest width
      bool better = false;
      if(!best.valid) better = true;
      else {
         int rankNew = strong ? 0 : (weak ? 1 : 2);
         int rankOld = best.strong ? 0 : (best.n_anchors == 2 && best.n_families >= 2 ? 1 : 2);
         if(rankNew < rankOld) better = true;
         else if(rankNew == rankOld && width < best.width) better = true;
      }
      if(better){
         best.valid = true; best.strong = strong;
         best.zone_low = zlo; best.zone_high = zhi; best.zone_mid = (zlo+zhi)/2.0;
         best.width = width; best.atr = atr;
         best.n_levels = nl; best.n_anchors = anchors; best.n_families = fams;
         best.ratios = ratios;
      }
   }
   return best;
}

int OnInit()
{
   if(InpPivotStrength < 2 || InpATRPeriod < 2 || InpStopBufferATR < 0.5 || InpStopBufferATR > 2.0) return INIT_PARAMETERS_INCORRECT;
   g_prefix = "EFC_" + _Symbol + "_";
   DeleteOurObjects();          // clears objects from a previous timeframe of THIS indicator
   g_atrHandle = iATR(_Symbol, _Period, InpATRPeriod);
   if(g_atrHandle == INVALID_HANDLE) return INIT_FAILED;
   if(InpShowRSIDivergence){
      g_rsiHandle = iRSI(_Symbol, _Period, 14, PRICE_CLOSE);
      if(g_rsiHandle == INVALID_HANDLE) Print("EFC: RSI handle unavailable; RSI divergence disabled.");
   }
   if(InpShowMACDDivergence){
      g_macdHandle = iMACD(_Symbol, _Period, 12, 26, 9, PRICE_CLOSE);
      if(g_macdHandle == INVALID_HANDLE) Print("EFC: MACD handle unavailable; MACD divergence disabled.");
   }
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   DeleteOurObjects();          // only our prefixed objects; manual/other indicator objects untouched
   if(g_atrHandle != INVALID_HANDLE) IndicatorRelease(g_atrHandle);
   if(g_rsiHandle != INVALID_HANDLE) IndicatorRelease(g_rsiHandle);
   if(g_macdHandle != INVALID_HANDLE) IndicatorRelease(g_macdHandle);
}

int OnCalculate(const int rates_total, const int prev_calculated,
                const datetime &time[], const double &open[], const double &high[],
                const double &low[], const double &close[],
                const long &tick_volume[], const long &volume[], const int &spread[])
{
   ArraySetAsSeries(time, true);
   if(rates_total < 200){
      DrawPanel("Elliott Fib Confluence | " + _Symbol, "Waiting: need at least 200 chart bars", "", clrOrange);
      return rates_total;
   }
   if(time[0] == g_lastBar && prev_calculated > 0) return rates_total;

   int count = MathMin(InpLookbackBars, rates_total);
   MqlRates r[];
   ArraySetAsSeries(r, true);
   int copied = CopyRates(_Symbol, _Period, 0, count, r);
   if(copied < 200){
      DrawPanel("Elliott Fib Confluence | " + _Symbol, "Waiting: CopyRates returned fewer than 200 bars", "", clrOrange);
      return rates_total;
   }

   datetime t[]; double o[], h[], l[], c[];
   ArrayResize(t, copied); ArrayResize(o, copied); ArrayResize(h, copied);
   ArrayResize(l, copied); ArrayResize(c, copied);
   for(int i = 0; i < copied; i++){
      t[i] = r[i].time; o[i] = r[i].open; h[i] = r[i].high; l[i] = r[i].low; c[i] = r[i].close;
   }
   double atr[];
   ArraySetAsSeries(atr, true);
   int atrCopied = CopyBuffer(g_atrHandle, 0, 0, copied, atr);
   if(atrCopied < copied){
      DrawPanel("Elliott Fib Confluence | " + _Symbol,
                "Waiting: ATR history not ready (" + IntegerToString(atrCopied) + "/" + IntegerToString(copied) + ")",
                "Scroll chart left / wait for history synchronization", clrOrange);
      return rates_total;
   }

   Pivot pv[];
   if(!BuildPivots(copied, t, h, l, InpPivotStrength, pv)){
      DrawPanel("Elliott Fib Confluence | " + _Symbol,
                "No valid setup: insufficient confirmed pivots",
                "Bars=" + IntegerToString(copied) + "  PivotStrength=" + IntegerToString(InpPivotStrength),
                clrOrange);
      g_lastBar = time[0];
      return rates_total;
   }
   int m = ArraySize(pv);

   double rsiValues[], macdValues[];
   ArraySetAsSeries(rsiValues, true);
   ArraySetAsSeries(macdValues, true);
   bool rsiReady = false, macdReady = false;
   if(InpShowRSIDivergence && g_rsiHandle != INVALID_HANDLE)
      rsiReady = (CopyBuffer(g_rsiHandle, 0, 0, copied, rsiValues) >= copied);
   if(InpShowMACDDivergence && g_macdHandle != INVALID_HANDLE)
      macdReady = (CopyBuffer(g_macdHandle, 0, 0, copied, macdValues) >= copied);

   string pfx = PrefixTF();
   // remove only current-TF drawing objects, keep panel
   stringsClean(pfx);

   int divergenceCount = DrawDivergences(pv, m, rsiValues, macdValues,
                                           rsiReady, macdReady, InpMaxDivergencesDrawn);
   bool planDrawn = false;
   int zones = 0;
   int entryShift = -1, cShift = -1;
   bool isBuy = false;
   double entry = 0.0, stop = 0.0;
   string status = "No valid setup";
   string detail = "";

   // walk all setups; draw most recent strong clusters (last InpMaxZonesDrawn) and the latest plan
   for(int ci = m - 1; ci >= 4; ci--){
      // check 5-pivot W2/ABC-C
      for(int mode = 0; mode < 2; mode++){
         if(mode == 0){
            Pivot p0 = pv[ci-4], p1 = pv[ci-3], A = pv[ci-2], B = pv[ci-1], C = pv[ci];
            if(p0.type == p1.type || p1.type == A.type || A.type == B.type || B.type == C.type) continue;
            int dir = (p0.type == 0) ? 1 : -1;
            double impulse = (p1.price - p0.price) * dir;
            double aLen = MathAbs(A.price - p1.price);
            double bLen = (B.price - A.price) * dir;
            if(impulse <= 0 || aLen <= 0 || bLen <= 0) continue;
            if((dir == 1 && C.price <= p0.price) || (dir == -1 && C.price >= p0.price)) continue;
            double bRetr = bLen / aLen;
            double cLen = MathAbs(C.price - B.price);
            bool isW2 = (bRetr >= 0.236 && bRetr <= 0.886);
            bool isABC = (cLen > 0 && (cLen / aLen) >= 1.0);
            if(!isW2 && !isABC) continue;
            Level lv[];
            BuildLevels(p0.price, p1.price, A.price, B.price, dir, lv);
            double atrC = atr[C.shift];
            if(atrC <= 0) continue;
            Cluster cl = FindCluster(lv, InpTolATR * atrC, atrC, C.price, dir);
            if(!cl.valid || !cl.strong) continue;
            int confirmShift = C.shift - InpPivotStrength;
            if(confirmShift < 1) continue;
            int eShift = confirmShift - 1;
            // draw recent zones
            if(zones < InpMaxZonesDrawn){
               string ztxt = "L:" + IntegerToString(cl.n_levels) + " A:" + IntegerToString(cl.n_anchors) + "  " + cl.ratios;
               DrawZone(pfx, ci*2+mode, p0.time, t[0] + (datetime)PeriodSeconds(_Period)*10,
                        cl.zone_low, cl.zone_high, dir == 1, ztxt);
               zones++;
            }
            // latest confirmed setup -> plan (only if entry bar exists)
            if(ci == m - 1 && eShift >= 0){
               double atrBuf = InpStopBufferATR * atrC;
               double sl = (dir == 1) ? p0.price - atrBuf : p0.price + atrBuf;
               double en = o[eShift];
               if(en > 0 && ((dir == 1 && sl < en) || (dir == -1 && sl > en))){
                  planDrawn = DrawFibTradePlan((ENUM_TIMEFRAMES)_Period, (ulong)(C.time),
                                               dir == 1, en, sl);
                  entry = en; stop = sl; isBuy = (dir == 1);
                  status = planDrawn ? (dir == 1 ? "BUY setup confirmed" : "SELL setup confirmed") : "Plan draw failed";
                  detail = "W" + (isW2 ? "2" : "ABC-C") + "  zone " +
                           DoubleToString(cl.zone_low, 2) + "-" + DoubleToString(cl.zone_high, 2) +
                           "  L" + IntegerToString(cl.n_levels) + " A" + IntegerToString(cl.n_anchors);
               } else {
                  detail = "Rejected: invalid structural SL";
               }
            }
            break;
         } else {
            // W4 from 7 pivots
            if(ci < 6) continue;
            Pivot q0 = pv[ci-6], q1 = pv[ci-5], q2 = pv[ci-4], q3 = pv[ci-3];
            Pivot A4 = pv[ci-2], B4 = pv[ci-1], C = pv[ci];
            if(q0.type == q1.type || q1.type == q2.type || q2.type == q3.type || q3.type == A4.type || A4.type == B4.type || B4.type == C.type) continue;
            int dir = (q0.type == 0) ? 1 : -1;
            double w1 = MathAbs(q1.price - q0.price);
            double w2 = MathAbs(q2.price - q1.price);
            double w3 = MathAbs(q3.price - q2.price);
            double a4 = MathAbs(A4.price - q3.price);
            double b4 = (B4.price - A4.price) * dir;
            if(w1 <= 0 || a4 <= 0 || b4 <= 0) continue;
            double w2r = w2 / w1, b4r = b4 / a4;
            bool w3ok = (w3 >= w1);
            bool noOverlap = (dir == 1) ? (C.price > q1.price) : (C.price < q1.price);
            if(!(w2r >= 0.236 && w2r < 1.0 && b4r >= 0.236 && b4r <= 0.886 && w3ok && noOverlap)) continue;
            Level lv[];
            BuildLevels(q2.price, q3.price, A4.price, B4.price, dir, lv);
            double atrC = atr[C.shift];
            if(atrC <= 0) continue;
            Cluster cl = FindCluster(lv, InpTolATR * atrC, atrC, C.price, dir);
            if(!cl.valid || !cl.strong) continue;
            int confirmShift = C.shift - InpPivotStrength;
            if(confirmShift < 1) continue;
            int eShift = confirmShift - 1;
            if(zones < InpMaxZonesDrawn){
               string ztxt = "L:" + IntegerToString(cl.n_levels) + " A:" + IntegerToString(cl.n_anchors) + "  " + cl.ratios;
               DrawZone(pfx, ci*2+mode, q2.time, t[0] + (datetime)PeriodSeconds(_Period)*10,
                        cl.zone_low, cl.zone_high, dir == 1, ztxt);
               zones++;
            }
            if(ci == m - 1 && eShift >= 0){
               double atrBuf = InpStopBufferATR * atrC;
               double sl = (dir == 1) ? q2.price - atrBuf : q2.price + atrBuf;
               double en = o[eShift];
               if(en > 0 && ((dir == 1 && sl < en) || (dir == -1 && sl > en))){
                  planDrawn = DrawFibTradePlan((ENUM_TIMEFRAMES)_Period, (ulong)(C.time),
                                               dir == 1, en, sl);
                  entry = en; stop = sl; isBuy = (dir == 1);
                  status = planDrawn ? (dir == 1 ? "BUY setup confirmed" : "SELL setup confirmed") : "Plan draw failed";
                  detail = "W4  zone " + DoubleToString(cl.zone_low, 2) + "-" + DoubleToString(cl.zone_high, 2) +
                           "  L" + IntegerToString(cl.n_levels) + " A" + IntegerToString(cl.n_anchors);
               }
            }
         }
      }
   }

   string line1 = "Elliott Fib Confluence  |  " + _Symbol + "  " + EnumToString((ENUM_TIMEFRAMES)_Period);
   string line2 = "";
   string line3 = "";
   if(planDrawn && entry > 0 && stop > 0){
      double risk = MathAbs(entry - stop);
      line2 = status + "  |  " + detail + "  |  Divergences: " + IntegerToString(divergenceCount);
      line3 = StringFormat("Entry %.*f  SL %.*f  TP1 %.*f  TP2 %.*f  TP3 %.*f  RR %.2f",
                           _Digits, entry, _Digits, stop,
                           _Digits, entry + (isBuy ? 1 : -1)*risk,
                           _Digits, entry + (isBuy ? 2 : -2)*risk,
                           _Digits, entry + (isBuy ? 3 : -3)*risk, 3.0);
      DrawPanel(line1, line2, line3, isBuy ? clrLimeGreen : clrTomato);
   } else {
      line2 = "No valid setup" + (detail == "" ? "" : ("  |  " + detail));
      line3 = "Divergences drawn: " + IntegerToString(divergenceCount) +
              " | RSI " + (rsiReady ? "ON" : "OFF") +
              " | MACD " + (macdReady ? "ON" : "OFF");
      DrawPanel(line1, line2, line3, clrOrange);
   }
   ChartRedraw(0);
   g_lastBar = time[0];
   return rates_total;
}

void stringsClean(string pfx)
{
   int total = ObjectsTotal(0, -1, -1);
   for(int i = total-1; i >= 0; i--){
      string nm = ObjectName(0, i, -1, -1);
      if(StringFind(nm, pfx) == 0 && StringFind(nm, "PANEL_") < 0) ObjectDelete(0, nm);
   }
}
//+------------------------------------------------------------------+

//+------------------------------------------------------------------+
//| CastimofxAF_GG.mq5  v1.00 (20 Dec 2026)                          |
//| A-F staircase -> sweep of E -> G1 / G2 zone -> H break entry.    |
//| Fixed from Meta AI's v2 by Claude. Python twin:                  |
//| research/af_ea_fixed.py (same rules, used for the tests).        |
//| Buy shown, sell = mirror (all logic runs in "setup space":       |
//| x = d*price, so one state machine serves both sides).            |
//+------------------------------------------------------------------+
#property strict
#property version "1.00"

input double InpLot      = 0.01;
input double InpSL       = 10.0;   // stop in $ price distance
input double InpTP       = 40.0;   // target in $ price distance
input int    InpRSI      = 14;
input double InpRSIHigh  = 68.0;
input double InpRSILow   = 32.0;
input bool   InpReentry  = true;   // one re-entry after a stop
input long   InpMagic    = 20261221;

int      hRSI;
datetime lastBar = 0;
// RSI swing collector
double cH = 0, cL = 0; bool hasH = false, hasL = false; datetime cHt = 0, cLt = 0;
char     swK[6]; double swP[6]; datetime swT[6]; int swN = 0;
// setup (one at a time, newest leads)
bool   sOn = false; int sD = 0, sStage = 0, sModel = 0, sM2 = 0;
double sE = 0, sF = 0, sRunLow = 0, sG1 = 0, sG2 = 0, sZone = 0, sRaceHigh = 0, sH = 0, sM2Low = 0, sM2PrevHigh = 0;
bool   sHasH = false, sHasLastSmallHigh = false, sHasM2PrevHigh = false; double sLastSmallHigh = 0;
datetime sZoneT = 0;
// position / re-entry
bool posWas = false; int posDir = 0; double posEntry = 0; bool posReOk = true;
bool reOn = false; int reDir = 0; double rePrice = 0, reHigh = 0; bool reHasHigh = false; datetime reT = 0;

//------------------------------------------------------------------
bool HasPos()
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong t = PositionGetTicket(i);
      if(t > 0 && PositionGetInteger(POSITION_MAGIC) == InpMagic && PositionGetString(POSITION_SYMBOL) == _Symbol)
         return true;
   }
   return false;
}

bool LastCloseWasSL()
{
   if(!HistorySelect(TimeCurrent() - 86400 * 7, TimeCurrent() + 60)) return false;
   for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
   {
      ulong t = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(t, DEAL_MAGIC) == InpMagic && HistoryDealGetString(t, DEAL_SYMBOL) == _Symbol &&
         HistoryDealGetInteger(t, DEAL_ENTRY) == DEAL_ENTRY_OUT)
         return HistoryDealGetInteger(t, DEAL_REASON) == DEAL_REASON_SL;
   }
   return false;
}

bool OpenTrade(int dir, string why, bool reOk)
{
   if(HasPos()) return false;
   MqlTick tk; if(!SymbolInfoTick(_Symbol, tk)) return false;
   MqlTradeRequest r = {}; MqlTradeResult res = {};
   r.action = TRADE_ACTION_DEAL; r.symbol = _Symbol; r.volume = InpLot; r.magic = InpMagic; r.deviation = 50;
   r.type  = dir > 0 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   r.price = dir > 0 ? tk.ask : tk.bid;
   r.sl = NormalizeDouble(r.price - dir * InpSL, _Digits);
   r.tp = NormalizeDouble(r.price + dir * InpTP, _Digits);
   r.comment = why;
   long fm = SymbolInfoInteger(_Symbol, SYMBOL_FILLING_MODE);
   r.type_filling = (fm & SYMBOL_FILLING_FOK) ? ORDER_FILLING_FOK : ((fm & SYMBOL_FILLING_IOC) ? ORDER_FILLING_IOC : ORDER_FILLING_RETURN);
   if(!OrderSend(r, res) || (res.retcode != TRADE_RETCODE_DONE && res.retcode != TRADE_RETCODE_PLACED))
   { Print("Order failed ", res.retcode); return false; }
   posWas = true; posDir = dir; posEntry = r.price; posReOk = reOk;
   PrintFormat("OPEN %s %s at %.2f", dir > 0 ? "BUY" : "SELL", why, r.price);
   return true;
}

string Nm(int d) { return d > 0 ? "BUY" : "SELL"; }

//------------------------------------------------------------------
void NewSetup(int d)
{
   sOn = true; sD = d; sStage = 1; sModel = 0; sM2 = 0;
   sE = d * swP[4]; sF = d * swP[5];
   sRaceHigh = sF; sHasLastSmallHigh = false; sHasH = false; sHasM2PrevHigh = false;
   PrintFormat("%s A-F  E=%.2f F=%.2f", Nm(d), swP[4], swP[5]);
}

void NewSwing(char k, double p, datetime bt)
{
   if(swN == 6) { for(int j = 0; j < 5; j++) { swK[j] = swK[j + 1]; swP[j] = swP[j + 1]; swT[j] = swT[j + 1]; } swN = 5; }
   swK[swN] = k; swP[swN] = p; swT[swN] = bt; swN++;
   // H for the buy hunt: real RSI swing high (setup space) made after the zone went live, under the zone
   if(sOn && sStage == 6)
   {
      char xk = sD > 0 ? 'H' : 'L';
      if(k == xk && bt >= sZoneT && sD * p < sZone)
      { sH = sD * p; sHasH = true; PrintFormat("%s H=%.2f", Nm(sD), p); }
   }
   if(swN < 6) return;
   bool up = swK[0] == 'L' && swK[1] == 'H' && swK[2] == 'L' && swK[3] == 'H' && swK[4] == 'L' && swK[5] == 'H' &&
             swP[0] < swP[2] && swP[2] < swP[4] && swP[1] < swP[3] && swP[3] < swP[5];
   bool dn = swK[0] == 'H' && swK[1] == 'L' && swK[2] == 'H' && swK[3] == 'L' && swK[4] == 'H' && swK[5] == 'L' &&
             swP[0] > swP[2] && swP[2] > swP[4] && swP[1] > swP[3] && swP[3] > swP[5];
   int d = up ? 1 : (dn ? -1 : 0);
   if(d == 0) return;
   if(!sOn || sD != d || sStage == 1 || sStage == 99) NewSetup(d);   // newest leads
}

void RsiBar(double rsi, double hi, double lo, datetime bt)
{
   if(rsi >= InpRSIHigh)
   {
      if(!hasH || hi > cH) { cH = hi; cHt = bt; }
      hasH = true;
      if(hasL) { hasL = false; NewSwing('L', cL, cLt); }
   }
   if(rsi <= InpRSILow)
   {
      if(!hasL || lo < cL) { cL = lo; cLt = bt; }
      hasL = true;
      if(hasH) { hasH = false; NewSwing('H', cH, cHt); }
   }
}

void Model2()
{
   sModel = 2; sStage = 7; sM2 = 1;
   PrintFormat("%s M2: back up first, G1 %.2f kept", Nm(sD), sD * sG1);
}

// bar 3 is a 5-bar fractal (2 bars each side)
void Fractal()
{
   double h1 = iHigh(_Symbol, PERIOD_M1, 1), h2 = iHigh(_Symbol, PERIOD_M1, 2), h3 = iHigh(_Symbol, PERIOD_M1, 3),
          h4 = iHigh(_Symbol, PERIOD_M1, 4), h5 = iHigh(_Symbol, PERIOD_M1, 5);
   double l1 = iLow(_Symbol, PERIOD_M1, 1), l2 = iLow(_Symbol, PERIOD_M1, 2), l3 = iLow(_Symbol, PERIOD_M1, 3),
          l4 = iLow(_Symbol, PERIOD_M1, 4), l5 = iLow(_Symbol, PERIOD_M1, 5);
   datetime t3 = iTime(_Symbol, PERIOD_M1, 3);
   bool upH = h3 > MathMax(MathMax(h4, h5), MathMax(h1, h2));
   bool dnL = l3 < MathMin(MathMin(l4, l5), MathMin(l1, l2));
   for(int d = 1; d >= -1; d -= 2)
   {
      bool isH = d > 0 ? upH : dnL;  double vH = d > 0 ? h3 : -l3;
      bool isL = d > 0 ? dnL : upH;  double vL = d > 0 ? l3 : -h3;
      if(reOn && reDir == d && isH && t3 > reT && !reHasHigh) { reHigh = vH; reHasHigh = true; }
      if(!sOn || sD != d) continue;
      if(isH && (sStage == 2 || sStage == 3)) { sLastSmallHigh = vH; sHasLastSmallHigh = true; }
      if(isL && sStage == 2 && vL < sE)
      {
         sG1 = vL; sStage = 3;
         sRaceHigh = sHasLastSmallHigh ? MathMin(sF, sLastSmallHigh) : sF;
         PrintFormat("%s G1=%.2f", Nm(d), d * vL);
      }
      else if(isL && sStage == 4 && vL < sG1)
      { sG2 = vL; sStage = 5; PrintFormat("%s M1 G2=%.2f", Nm(d), d * vL); }
      if(sModel == 2 && sM2 >= 1 && sM2 <= 3)
      {
         if(isL && (sM2 == 1 || sM2 == 2)) { sM2Low = vL; sM2 = 2; }
         else if(isH && sM2 == 2 && vH > sF && (!sHasM2PrevHigh || vH > sM2PrevHigh))
         { sM2 = 3; PrintFormat("%s M2 higher high, trade on break %.2f", Nm(d), d * sM2Low); }
         if(isH) { sM2PrevHigh = sHasM2PrevHigh ? MathMax(sM2PrevHigh, vH) : vH; sHasM2PrevHigh = true; }
      }
   }
}

//------------------------------------------------------------------
int OnInit()
{
   hRSI = iRSI(_Symbol, PERIOD_M1, InpRSI, PRICE_CLOSE);
   return hRSI == INVALID_HANDLE ? INIT_FAILED : INIT_SUCCEEDED;
}

void OnTick()
{
   MqlTick tk; if(!SymbolInfoTick(_Symbol, tk)) return;
   bool open = HasPos();
   // position just closed -> arm the one re-entry after a stop
   if(posWas && !open)
   {
      posWas = false;
      reOn = false;
      if(InpReentry && posReOk && LastCloseWasSL())
      { reOn = true; reDir = posDir; rePrice = posEntry; reHasHigh = false; reT = TimeCurrent(); }
   }
   MqlDateTime dt; TimeToStruct(TimeCurrent(), dt);
   if(dt.day_of_week < 1 || dt.day_of_week > 5) return;

   datetime bar = iTime(_Symbol, PERIOD_M1, 0);
   if(bar != lastBar)
   {
      lastBar = bar;
      double r[1];
      if(CopyBuffer(hRSI, 0, 1, 1, r) == 1)
         RsiBar(r[0], iHigh(_Symbol, PERIOD_M1, 1), iLow(_Symbol, PERIOD_M1, 1), iTime(_Symbol, PERIOD_M1, 1));
      Fractal();
   }
   double bid = tk.bid;

   if(reOn && !open)
   {
      int d = reDir;
      if(d * bid >= d * rePrice || (reHasHigh && d * bid > reHigh))
      { reOn = false; OpenTrade(d, "re-entry", false); return; }
   }
   if(!sOn || sStage == 99) return;
   double x = sD * bid;

   if(sStage == 1 && x < sE) { sStage = 2; sRunLow = x; }
   if(sStage == 2)
   {
      sRunLow = MathMin(sRunLow, x);
      if(x >= sF) { sG1 = sRunLow; Model2(); }
   }
   else if(sStage == 3)
   {
      if(x < sG1) { sStage = 4; sModel = 1; PrintFormat("%s M1: G1 broken first", Nm(sD)); }
      else if(x > sRaceHigh) Model2();
   }
   else if(sStage == 5 && x < sG2)
   {
      sStage = 6; sZone = sG2; sZoneT = bar; sHasH = false;
      PrintFormat("%s zone live at G2 %.2f", Nm(sD), sD * sG2);
   }
   if(sModel == 2)
   {
      if(sM2 == 3 && x < sM2Low)
      {
         sM2 = 4;
         if(!reOn) OpenTrade(-sD, sD > 0 ? "M2 sell above F" : "M2 buy below F", true);
      }
      if(sStage == 7 && x < sG1)
      {
         sStage = 6; sZone = sG1; sZoneT = bar; sHasH = false;
         PrintFormat("%s zone live at G1 %.2f", Nm(sD), sD * sG1);
      }
   }
   if(sStage == 6 && sHasH && x > sH && x < sZone)
   {
      if(!reOn && OpenTrade(sD, sD > 0 ? "buy below zone" : "sell above zone", true)) sStage = 99;
   }
}
//+------------------------------------------------------------------+

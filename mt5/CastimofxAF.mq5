//+------------------------------------------------------------------+
//|                                                 CastimofxAF.mq5  |
//|  Owner's A-B-C-D-E-F strategy, full mix (1 Dec 2026), SEPARATE   |
//|  EA for testing on its own (not mixed with CastimofxSweep yet).  |
//|  Python: research/owner_af_*.py, research/owner_smc.py,          |
//|  notes: research/OWNER_LEVELS_NOTES.md (bottom).                 |
//|  Python 2026 at 0.01: +$6,807 (min balance $718), 2025 Jan-Jul   |
//|  +$2,227 (min $303).                                             |
//|                                                                  |
//|  SWINGS: M1 RSI14 (Wilder). Low swing = lowest low from RSI<=lo  |
//|  until RSI>=hi; high swing = highest high from RSI>=hi until     |
//|  RSI<=lo. Three swing sets: 35/65, 38/62, 32/68.                 |
//|  SHAPE (BUY, SELL = mirror): A low, B high (THE LINE), C low at  |
//|  least $3 under A, E high above B. Works 24 h from E; dead when  |
//|  price breaks C.                                                 |
//|  ENGINES (one trade at a time each, 0.01, own magic):            |
//|   0 MAIN 35/65  limit at the B line after RSI<=30 in the pullback|
//|                 (+2 re-entries after +$10 away) and CHoCH after  |
//|                 F (close under B, RSI<=30, close above last 5    |
//|                 highs). Stop $30, trail $15 after +$15.          |
//|   1 MAIN 38/62  2 MAIN C>=0 (35/65)  3 MAIN 32/68  (same rules)   |
//|   4 FAIL 35/65  shape failed: SELL when price breaks C. Stop $30,|
//|                 trail $10 after +$20.  5 FAIL 38/62  6 FAIL 32/68 |
//|   7 AC-B        pullback reached A -> BUY the break back above B,|
//|                 stop $3 under the zone low, trail $15 after +$15 |
//|   8 AC-E        pullback reached A -> BUY the break above E,     |
//|                 stop $30, trail $10 after +$20                   |
//|   9 ORDER BLOCK M5   10 FVG M15  (break of structure, limit at   |
//|                 the zone top, stop $1 beyond the zone, risk      |
//|                 $3-$30, trail $15 after +$15)                    |
//|  PYRAMID: at +$15 a second 0.01 is added; it closes with the     |
//|  first (same stop).                                              |
//|  FILTERS: no new trades 12:00-15:59, 08:xx and 18:xx (HF time);  |
//|  MAIN engines pause for the day after 3 losses in a row; engines |
//|  1,2,3,5,6,9,10 skip a trade if the EA opened one in the last    |
//|  10 minutes (no copies).                                         |
//|  All prices in $ of gold; the EA must run on XAUUSD (any suffix).|
//|  Not compiled here: compile in MetaEditor and report any error.  |
//|  v1.01 (1 Dec): extras no longer copy base trades in the same    |
//|  second (queue); no pyramid lot when price jumped > $3 past +15. |
//|  v1.02: each engine skips the hours where it lost in 2026 AND 2025|
//|  v1.03: MAIN buys at B, or after F when price comes back UP to B  |
//|         (owner's rule); the CHoCH entry is off.                  |
//+------------------------------------------------------------------+
#property copyright "Castimofx"
#property version   "1.03"
#include <Trade/Trade.mqh>

input double InpFixedLot   = 0.01;    // lot per trade (tests: 0.01)
input long   InpMagic      = 730100;  // base magic (engine = +0..+10, pyramid = +100)
input bool   InpPyramid    = true;    // add a second lot at +$15
input double InpPyrAt      = 15.0;    // pyramid distance ($)
input int    InpHFShift    = 0;       // hours to ADD to server time to get HF Markets time (HFM = 0)
input int    InpWarmDays   = 3;       // days of M1 history replayed at start (no trading)
input bool   InpMain       = true;    // engines 0-3
input bool   InpFail       = true;    // engines 4-6
input bool   InpAC         = true;    // engines 7-8
input bool   InpSMC        = true;    // engines 9-10
input int    InpSlippage   = 30;      // max slippage (points)
input double InpPyrMaxGap  = 3.0;     // v1.01: no pyramid lot if price already jumped more than this beyond +InpPyrAt

CTrade tr;

//--- engine settings
double ENG_ARM[11]   = {15,15,15,15,20,20,20,15,20,15,15};
double ENG_TRAIL[11] = {15,15,15,15,10,10,10,15,10,15,15};
bool   ENG_EXTRA[11] = {false,true,true,true,false,true,true,false,false,true,true};
string ENG_NAME[11]  = {"MAIN","MAIN38","MAINC0","MAIN32","FAIL","FAIL38","FAIL32","ACB","ACE","OB5","FVG15"};

//--- M1 bar buffer (absolute index = base + array index)
datetime BT[]; double BO[], BH[], BL[], BC[], BR[];
int Bbase = 0, Bn = 0;
double gG = 0, gL = 0, gPrev = 0; bool gInit = false;
datetime lastBar = 0; bool LIVE = false;

double Hb(int a) { return BH[a - Bbase]; }
double Lb(int a) { return BL[a - Bbase]; }
double Cb(int a) { return BC[a - Bbase]; }
double Ob(int a) { return BO[a - Bbase]; }
double Rb(int a) { return BR[a - Bbase]; }
datetime Tb(int a) { return BT[a - Bbase]; }
int LastIdx() { return Bbase + Bn - 1; }

//--- swing detectors
struct SwDet { double lo, hi; int st; double ext; int eidx; int cnt; int k[4]; double p[4]; int ix[4]; };
SwDet DET[3];

//--- shapes
struct Shape {
   bool live; int fam; int d;
   double A, Bl, C, E; int eIdx; datetime tEnd;
   // main at-line
   bool under, rsiok, waitAway, mainOff; int left; int rearmAt;
   // choch
   bool fz, rs, chOff;
   // fail
   bool fcOff;
   // ac
   bool zone; double zext; int zIdx; bool acBOff, acEOff;
   bool dead;
};
Shape SH[]; int SHn = 0;
// family -> engines: main, fail, acB, acE ; det ; acmin
int FAM_MAIN[4] = {0, 2, 1, 3};
int FAM_FAIL[4] = {4, -1, 5, 6};
bool FAM_AC[4]  = {true, false, false, false};
int FAM_DET[4]  = {0, 0, 1, 2};
double FAM_AC_MIN[4] = {3.0, 0.0, 3.0, 3.0};

//--- SMC (two engines: OB on M5, FVG on M15)
struct Zone { int d; double top, stp; int i0; bool live; };
struct SmcEng { int tf; int kind; double o[], h[], l[], c[]; int n; datetime cur; double co, ch, cl, cc; bool has;
                double ph, pl; int phi, pli; Zone z[]; int zn; };
SmcEng SM[2];

//--- position memory
ulong PT[]; double PB[]; int PE[]; ulong PC[]; int Pn = 0;
datetime lastOpen = 0;
int dayLoss[4]; datetime dayLossDay = 0;

//+------------------------------------------------------------------+
int HFHour(datetime t) { MqlDateTime s; TimeToStruct(t + InpHFShift * 3600, s); return s.hour; }
bool SkipHour(datetime t) { int h = HFHour(t); return (h >= 12 && h <= 15) || h == 8 || h == 18; }
//--- v1.02: hours (HF time) where each engine LOST in BOTH 2026 and 2025 (Python, research/OWNER_LEVELS_NOTES.md)
string ENG_BAD[11] = {",8,17,18,", ",1,4,18,", ",4,17,", ",2,17,", ",2,9,20,23,", ",5,17,19,", ",", ",8,", ",4,", ",11,17,18,", ",5,6,"};
bool EngBadHour(int e, datetime t) { return StringFind(ENG_BAD[e], "," + IntegerToString(HFHour(t)) + ",") >= 0; }
double Ask() { return SymbolInfoDouble(_Symbol, SYMBOL_ASK); }
double Bid() { return SymbolInfoDouble(_Symbol, SYMBOL_BID); }
double Spread() { return Ask() - Bid(); }

//+------------------------------------------------------------------+
void AddBar(datetime t, double o, double h, double l, double c)
{
   if(Bn >= 12000) {                       // trim: drop the oldest 6000 bars
      int cut = 6000;
      for(int q = cut; q < Bn; q++) { BT[q - cut] = BT[q]; BO[q - cut] = BO[q]; BH[q - cut] = BH[q];
                                      BL[q - cut] = BL[q]; BC[q - cut] = BC[q]; BR[q - cut] = BR[q]; }
      Bn -= cut; Bbase += cut;
   }
   ArrayResize(BT, Bn + 1, 2000); ArrayResize(BO, Bn + 1, 2000); ArrayResize(BH, Bn + 1, 2000);
   ArrayResize(BL, Bn + 1, 2000); ArrayResize(BC, Bn + 1, 2000); ArrayResize(BR, Bn + 1, 2000);
   double ch = gInit ? c - gPrev : 0.0;
   double up = MathMax(ch, 0), dn = MathMax(-ch, 0);
   if(!gInit) { gG = up; gL = dn; gInit = true; }
   else { gG += (up - gG) / 14.0; gL += (dn - gL) / 14.0; }
   gPrev = c;
   double r = 100.0 - 100.0 / (1.0 + gG / MathMax(gL, 1e-9));
   BT[Bn] = t; BO[Bn] = o; BH[Bn] = h; BL[Bn] = l; BC[Bn] = c; BR[Bn] = r; Bn++;
}

//+------------------------------------------------------------------+
void PushSwing(int di, int kind, double px, int ix)
{
   for(int q = 0; q < 3; q++) { DET[di].k[q] = DET[di].k[q + 1]; DET[di].p[q] = DET[di].p[q + 1]; DET[di].ix[q] = DET[di].ix[q + 1]; }
   DET[di].k[3] = kind; DET[di].p[3] = px; DET[di].ix[3] = ix; DET[di].cnt++;
   if(DET[di].cnt < 4) return;
   for(int f = 0; f < 4; f++) {
      if(FAM_DET[f] != di) continue;
      int d = (DET[di].k[3] == 1) ? 1 : -1;                     // E high -> buy shape
      double A = DET[di].p[0], Bl = DET[di].p[1], C = DET[di].p[2], E = DET[di].p[3];
      bool ok = (d == 1) ? (DET[di].k[0] == -1 && C < A - FAM_AC_MIN[f] && E > Bl)
                         : (DET[di].k[0] == 1 && C > A + FAM_AC_MIN[f] && E < Bl);
      if(!ok) continue;
      Shape s; ZeroMemory(s);
      s.live = true; s.fam = f; s.d = d; s.A = A; s.Bl = Bl; s.C = C; s.E = E; s.eIdx = DET[di].ix[3];
      s.tEnd = Tb(s.eIdx) + 24 * 3600; s.left = 2; s.rearmAt = 0; s.zIdx = -1;
      ArrayResize(SH, SHn + 1, 200); SH[SHn] = s; SHn++;
      // replay the bars between E and now (states only)
      for(int a = s.eIdx + 1; a <= LastIdx(); a++) ShapeBar(SHn - 1, a, false);
   }
}

void SwingBar(int di, int i)
{
   if(i - Bbase < 20) return;
   double r = Rb(i);
   if(DET[di].st == 0) {
      if(r <= DET[di].lo) { DET[di].st = -1; DET[di].ext = Lb(i); DET[di].eidx = i; }
      else if(r >= DET[di].hi) { DET[di].st = 1; DET[di].ext = Hb(i); DET[di].eidx = i; }
      return;
   }
   if(DET[di].st == -1) {
      if(Lb(i) < DET[di].ext) { DET[di].ext = Lb(i); DET[di].eidx = i; }
      if(r >= DET[di].hi) { int e = DET[di].eidx; double p = DET[di].ext; DET[di].st = 1; DET[di].ext = Hb(i); DET[di].eidx = i; PushSwing(di, -1, p, e); }
   } else {
      if(Hb(i) > DET[di].ext) { DET[di].ext = Hb(i); DET[di].eidx = i; }
      if(r <= DET[di].lo) { int e = DET[di].eidx; double p = DET[di].ext; DET[di].st = -1; DET[di].ext = Lb(i); DET[di].eidx = i; PushSwing(di, 1, p, e); }
   }
}

//+------------------------------------------------------------------+
//| Bar-level shape update. live=false: history replay (entries are  |
//| only consumed). live=true: closed-bar states + CHoCH entries     |
//| (the limit / stop style entries are done on ticks).              |
//+------------------------------------------------------------------+
void ShapeBar(int si, int a, bool live)
{
   if(!SH[si].live) return;
   if(Tb(a) >= SH[si].tEnd) { SH[si].live = false; return; }
   int d = SH[si].d; double line = SH[si].Bl, C = SH[si].C;
   double h = Hb(a), l = Lb(a), c = Cb(a), r = Rb(a), rp = Rb(a - 1);
   int fam = SH[si].fam; int me = FAM_MAIN[fam], fe = FAM_FAIL[fam];

   // ---- FAIL (first touch of C, no cancel)
   if(fe >= 0 && !SH[si].fcOff) {
      bool hit = (d == 1) ? (l <= C) : (h >= C);
      if(hit) SH[si].fcOff = true;                       // history: consumed; live: handled on ticks
   }
   if(SH[si].dead) return;
   // ---- MAIN at-line (entries consumed here only in history)
   if(!SH[si].mainOff && !live) {
      if(SH[si].waitAway) {
         if((d == 1 && h >= line + 10) || (d == -1 && l <= line - 10)) { SH[si].waitAway = false; SH[si].under = false; }
      } else {
         bool touch = (d == 1) ? (l <= line) : (h >= line);
         bool back  = (d == 1) ? (h >= line) : (l <= line);
         bool rprev = (d == 1) ? (rp <= 30) : (rp >= 70);
         if(!SH[si].under && SH[si].rsiok && touch) ConsumeMain(si);
         else if(SH[si].under && SH[si].rsiok && back && !rprev) ConsumeMain(si);
      }
   }
   // ---- AC zone (history)
   if(FAM_AC[fam] && !live) {
      if(!SH[si].zone) { if((d == 1 && l <= SH[si].A) || (d == -1 && h >= SH[si].A)) { SH[si].zone = true; SH[si].zext = (d == 1) ? l : h; SH[si].zIdx = a; } }
      else {
         if((d == 1 && l < C) || (d == -1 && h > C)) { SH[si].acBOff = true; SH[si].acEOff = true; }
         if(!SH[si].acBOff && ((d == 1 && h > line) || (d == -1 && l < line))) SH[si].acBOff = true;
         if(!SH[si].acEOff && ((d == 1 && h > SH[si].E) || (d == -1 && l < SH[si].E))) SH[si].acEOff = true;
         SH[si].zext = (d == 1) ? MathMin(SH[si].zext, l) : MathMax(SH[si].zext, h);
      }
   }
   if(FAM_AC[fam] && live && SH[si].zone) SH[si].zext = (d == 1) ? MathMin(SH[si].zext, l) : MathMax(SH[si].zext, h);
   // ---- C broken: shape dead for MAIN / CHoCH / AC
   if((d == 1 && l < C) || (d == -1 && h > C)) { SH[si].dead = true; return; }
   // ---- states
   if((d == 1 && c < line) || (d == -1 && c > line)) { SH[si].under = true; SH[si].fz = true; }
   if((d == 1 && r <= 30) || (d == -1 && r >= 70)) { SH[si].rsiok = true; SH[si].rs = true; }
   // ---- CHoCH: close beyond the last 5 bars after F + RSI
   if(!SH[si].chOff && SH[si].fz && SH[si].rs && a - 5 >= Bbase) {
      double ex = (d == 1) ? Hb(a - 1) : Lb(a - 1);
      for(int q = a - 5; q < a; q++) ex = (d == 1) ? MathMax(ex, Hb(q)) : MathMin(ex, Lb(q));
      if((d == 1 && c > ex) || (d == -1 && c < ex)) {
         SH[si].chOff = true;
         // v1.03: CHoCH entry OFF (owner's F -> B rule tested better after the look-ahead fix)
      }
   }
}

void ConsumeMain(int si)
{
   if(SH[si].left <= 0) { SH[si].mainOff = true; return; }
   SH[si].left--; SH[si].waitAway = true;
}

//+------------------------------------------------------------------+
//| live tick checks for limit / stop style entries                  |
//+------------------------------------------------------------------+
void ShapeTick(int si)
{
   if(!SH[si].live) return;
   datetime now = TimeCurrent(); if(now >= SH[si].tEnd) return;
   int d = SH[si].d; double line = SH[si].Bl, C = SH[si].C; int fam = SH[si].fam;
   double ask = Ask(), bid = Bid();
   // FAIL: sell when the buy-shape price reaches C (buy for the sell shape)
   int fe = FAM_FAIL[fam];
   if(fe >= 0 && !SH[si].fcOff && InpFail) {
      if((d == 1 && bid <= C) || (d == -1 && ask >= C)) { SH[si].fcOff = true; Enter(fe, -d, 0.0, now, "fail"); }
   }
   if(SH[si].dead) return;
   if((d == 1 && bid < C) || (d == -1 && ask > C)) { SH[si].dead = true; return; }
   // MAIN at the line
   int me = FAM_MAIN[fam];
   if(!SH[si].mainOff && InpMain) {
      if(SH[si].waitAway) {
         if((d == 1 && bid >= line + 10) || (d == -1 && ask <= line - 10)) { SH[si].waitAway = false; SH[si].under = false; }
      } else {
         bool touch = (d == 1) ? (ask <= line) : (bid >= line);
         bool back  = (d == 1) ? (ask >= line) : (bid <= line);
         double rp = Rb(LastIdx()); bool rprev = (d == 1) ? (rp <= 30) : (rp >= 70);
         if(!SH[si].under && SH[si].rsiok && touch) { bool can = SH[si].left > 0; ConsumeMain(si); if(can) Enter(me, d, 0.0, now, "line"); }
         else if(SH[si].under && SH[si].rsiok && back && !rprev) {                      // v1.03 owner rule: F, then back up to B
            bool can = SH[si].left > 0; ConsumeMain(si); if(can) Enter(me, d, 0.0, now, "F>B"); }
      }
   }
   // AC-B / AC-E
   if(FAM_AC[fam] && InpAC) {
      if(!SH[si].zone) {
         if((d == 1 && bid <= SH[si].A) || (d == -1 && ask >= SH[si].A)) { SH[si].zone = true; SH[si].zext = (d == 1) ? bid : ask; SH[si].zIdx = LastIdx() + 1; }
      } else {
         SH[si].zext = (d == 1) ? MathMin(SH[si].zext, bid) : MathMax(SH[si].zext, ask);
         if(LastIdx() + 1 > SH[si].zIdx) {
            if(!SH[si].acBOff && ((d == 1 && ask > line) || (d == -1 && bid < line))) {
               SH[si].acBOff = true; Enter(7, d, SH[si].zext - d * 3.0, now, "acB");
            }
            if(!SH[si].acEOff && ((d == 1 && ask > SH[si].E) || (d == -1 && bid < SH[si].E))) {
               SH[si].acEOff = true; Enter(8, d, 0.0, now, "acE");
            }
         }
      }
   }
}

//+------------------------------------------------------------------+
//| SMC: M5 order block (engine 9), M15 FVG (engine 10)              |
//+------------------------------------------------------------------+
void SmcClosed(int s)
{
   int n = SM[s].n; int k = 3;
   ArrayResize(SM[s].o, n + 1, 500); ArrayResize(SM[s].h, n + 1, 500); ArrayResize(SM[s].l, n + 1, 500); ArrayResize(SM[s].c, n + 1, 500);
   SM[s].o[n] = SM[s].co; SM[s].h[n] = SM[s].ch; SM[s].l[n] = SM[s].cl; SM[s].c[n] = SM[s].cc; SM[s].n++;
   int i = n; if(i < 2 * k + 25) return;
   int p = i - k; bool isH = true, isL = true;
   for(int q = p - k; q <= p + k; q++) { if(SM[s].h[q] > SM[s].h[p]) isH = false; if(SM[s].l[q] < SM[s].l[p]) isL = false; }
   if(isH) { SM[s].ph = SM[s].h[p]; SM[s].phi = p; }
   if(isL) { SM[s].pl = SM[s].l[p]; SM[s].pli = p; }
   for(int dd = 0; dd < 2; dd++) {
      int d = dd == 0 ? 1 : -1; double lvl = d == 1 ? SM[s].ph : SM[s].pl; int src = d == 1 ? SM[s].pli : SM[s].phi;
      if(lvl <= 0 || src < 0 || src >= i) continue;
      if(!((SM[s].c[i] - lvl) * d > 0 && (SM[s].c[i - 1] - lvl) * d <= 0)) continue;
      double top = 0, stp = 0; bool got = false;
      if(SM[s].kind == 0) {                                    // order block: last opposite candle of the leg
         for(int q = i - 1; q >= src; q--) if((SM[s].c[q] - SM[s].o[q]) * d < 0) {
            top = d == 1 ? SM[s].h[q] : SM[s].l[q]; stp = d == 1 ? SM[s].l[q] - 1.0 : SM[s].h[q] + 1.0; got = true; break; }
      } else {                                                 // fair value gap: last gap of the leg
         for(int q = i; q >= src + 2; q--) {
            if(d == 1 && SM[s].l[q] > SM[s].h[q - 2]) { top = SM[s].l[q]; stp = SM[s].h[q - 2] - 1.0; got = true; break; }
            if(d == -1 && SM[s].h[q] < SM[s].l[q - 2]) { top = SM[s].h[q]; stp = SM[s].l[q - 2] + 1.0; got = true; break; }
         }
      }
      if(got) { ArrayResize(SM[s].z, SM[s].zn + 1, 100); SM[s].z[SM[s].zn].d = d; SM[s].z[SM[s].zn].top = top; SM[s].z[SM[s].zn].stp = stp;
                SM[s].z[SM[s].zn].i0 = i; SM[s].z[SM[s].zn].live = true; SM[s].zn++; }
   }
   for(int z = 0; z < SM[s].zn; z++) if(SM[s].z[z].live && i - SM[s].z[z].i0 > 48) SM[s].z[z].live = false;
   if(SM[s].zn > 400) {                                        // compact
      int w = 0; for(int z = 0; z < SM[s].zn; z++) if(SM[s].z[z].live) SM[s].z[w++] = SM[s].z[z];
      SM[s].zn = w; ArrayResize(SM[s].z, w);
   }
}

void SmcBar(int s, datetime t, double o, double h, double l, double c)
{
   datetime b = t - (t % (SM[s].tf * 60));
   if(SM[s].has && b != SM[s].cur) SmcClosed(s);
   if(!SM[s].has || b != SM[s].cur) { SM[s].cur = b; SM[s].co = o; SM[s].ch = h; SM[s].cl = l; SM[s].cc = c; SM[s].has = true; }
   else { SM[s].ch = MathMax(SM[s].ch, h); SM[s].cl = MathMin(SM[s].cl, l); SM[s].cc = c; }
   if(!LIVE) {                                                 // history: zones touched are used up
      for(int z = 0; z < SM[s].zn; z++) {
         if(!SM[s].z[z].live || SM[s].z[z].i0 >= SM[s].n) continue;
         if((SM[s].z[z].d == 1 && l <= SM[s].z[z].top) || (SM[s].z[z].d == -1 && h >= SM[s].z[z].top)) SM[s].z[z].live = false;
      }
   }
}

void SmcTick(int s)
{
   double ask = Ask(), bid = Bid();
   for(int z = 0; z < SM[s].zn; z++) {
      if(!SM[s].z[z].live || SM[s].z[z].i0 >= SM[s].n) continue;           // not before the next tf candle
      int d = SM[s].z[z].d; double top = SM[s].z[z].top;
      if((d == 1 && ask <= top) || (d == -1 && bid >= top)) {
         SM[s].z[z].live = false;
         double px = d == 1 ? ask : bid; double risk = MathAbs(px - SM[s].z[z].stp);
         if(risk >= 3.0 && risk <= 30.0) Enter(9 + s, d, SM[s].z[z].stp, TimeCurrent(), SM[s].kind == 0 ? "ob" : "fvg");
      }
   }
}

//+------------------------------------------------------------------+
//| trading                                                          |
//+------------------------------------------------------------------+
bool EngineBusy(int e)
{
   for(int i = PositionsTotal() - 1; i >= 0; i--) {
      ulong tk = PositionGetTicket(i); if(tk == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) == _Symbol && PositionGetInteger(POSITION_MAGIC) == InpMagic + e) return true;
   }
   return false;
}

bool MainPaused(int e)
{
   if(e > 3) return false;
   MqlDateTime s; TimeToStruct(TimeCurrent(), s); s.hour = 0; s.min = 0; s.sec = 0; datetime d0 = StructToTime(s);
   if(!HistorySelect(d0, TimeCurrent() + 60)) return false;
   int run = 0;
   for(int i = HistoryDealsTotal() - 1; i >= 0; i--) {
      ulong dk = HistoryDealGetTicket(i);
      if(HistoryDealGetString(dk, DEAL_SYMBOL) != _Symbol) continue;
      if(HistoryDealGetInteger(dk, DEAL_MAGIC) != InpMagic + e) continue;
      if(HistoryDealGetInteger(dk, DEAL_ENTRY) != DEAL_ENTRY_OUT) continue;
      double pr = HistoryDealGetDouble(dk, DEAL_PROFIT) + HistoryDealGetDouble(dk, DEAL_SWAP) + HistoryDealGetDouble(dk, DEAL_COMMISSION);
      if(pr < 0) run++; else break;
      if(run >= 3) return true;
   }
   return false;
}

double NormP(double p) { return NormalizeDouble(p, _Digits); }

bool StopOk(int d, double price, double sl)
{
   double lvl = SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) * _Point;
   return d == 1 ? (price - sl > lvl) : (sl - price > lvl);
}

//--- v1.01: extra engines wait until the base engines of the same tick/bar had their turn (Python keeps only
//--- extra trades that do not copy a base trade; v1.00 let MAIN38 / MAINC0 copy MAIN at the same second)
int QE[]; int QD[]; double QS[]; datetime QT[]; string QW[]; int Qn = 0;

void Enter(int e, int d, double stopPx, datetime t, string why)
{
   if(!LIVE) return;
   if(ENG_EXTRA[e]) {
      ArrayResize(QE, Qn + 1, 20); ArrayResize(QD, Qn + 1, 20); ArrayResize(QS, Qn + 1, 20); ArrayResize(QT, Qn + 1, 20); ArrayResize(QW, Qn + 1, 20);
      QE[Qn] = e; QD[Qn] = d; QS[Qn] = stopPx; QT[Qn] = t; QW[Qn] = why; Qn++;
      return;
   }
   DoEnter(e, d, stopPx, t, why);
}

void FlushExtras()
{
   for(int q = 0; q < Qn; q++) DoEnter(QE[q], QD[q], QS[q], QT[q], QW[q]);
   Qn = 0;
}

void DoEnter(int e, int d, double stopPx, datetime t, string why)
{
   if(SkipHour(t)) return;
   if(EngBadHour(e, t)) return;
   if(EngineBusy(e)) return;
   if(MainPaused(e)) return;
   if(ENG_EXTRA[e] && TimeCurrent() - lastOpen < 600) return;
   double px = d == 1 ? Ask() : Bid();
   double sl = stopPx > 0 ? stopPx : px - d * 30.0;
   if(!StopOk(d, px, sl)) return;
   tr.SetExpertMagicNumber(InpMagic + e); tr.SetDeviationInPoints(InpSlippage);
   bool ok = d == 1 ? tr.Buy(InpFixedLot, _Symbol, 0, NormP(sl), 0, ENG_NAME[e] + " " + why)
                    : tr.Sell(InpFixedLot, _Symbol, 0, NormP(sl), 0, ENG_NAME[e] + " " + why);
   if(ok && tr.ResultDeal() > 0) {
      lastOpen = TimeCurrent();
      ulong tk = tr.ResultOrder();
      ArrayResize(PT, Pn + 1, 50); ArrayResize(PB, Pn + 1, 50); ArrayResize(PE, Pn + 1, 50); ArrayResize(PC, Pn + 1, 50);
      PT[Pn] = tk; PB[Pn] = tr.ResultPrice(); PE[Pn] = e; PC[Pn] = 0; Pn++;
   }
}

void Manage()
{
   for(int k = Pn - 1; k >= 0; k--) {
      if(!PositionSelectByTicket(PT[k])) {                        // parent closed -> close its pyramid lot
         if(PC[k] > 0 && PositionSelectByTicket(PC[k])) tr.PositionClose(PC[k]);
         for(int q = k; q < Pn - 1; q++) { PT[q] = PT[q + 1]; PB[q] = PB[q + 1]; PE[q] = PE[q + 1]; PC[q] = PC[q + 1]; }
         Pn--; ArrayResize(PT, Pn); ArrayResize(PB, Pn); ArrayResize(PE, Pn); ArrayResize(PC, Pn);
         continue;
      }
      int d = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
      double e = PositionGetDouble(POSITION_PRICE_OPEN), sl = PositionGetDouble(POSITION_SL);
      double now = d == 1 ? Bid() : Ask();
      PB[k] = d == 1 ? MathMax(PB[k], now) : MathMin(PB[k], now);
      double gain = (PB[k] - e) * d; int en = PE[k];
      double nsl = sl;
      if(gain >= ENG_ARM[en]) {
         double t2 = PB[k] - d * ENG_TRAIL[en];
         nsl = d == 1 ? MathMax(MathMax(sl, e), t2) : MathMin(MathMin(sl > 0 ? sl : 1e9, e), t2);
      }
      if(MathAbs(nsl - sl) >= _Point * 5 && StopOk(d, now, nsl)) {
         tr.PositionModify(PT[k], NormP(nsl), 0);
         if(PC[k] > 0 && PositionSelectByTicket(PC[k])) tr.PositionModify(PC[k], NormP(nsl), 0);
         sl = nsl;
      }
      double cur = (now - e) * d;
      if(InpPyramid && PC[k] == 0 && gain >= InpPyrAt && cur > InpPyrAt + InpPyrMaxGap) PC[k] = 1;   // jumped too far: no add
      if(InpPyramid && PC[k] == 0 && gain >= InpPyrAt) {
         tr.SetExpertMagicNumber(InpMagic + 100 + en);
         double ssl = sl > 0 ? sl : e - d * 30.0;
         bool ok = d == 1 ? tr.Buy(InpFixedLot, _Symbol, 0, NormP(ssl), 0, ENG_NAME[en] + " add")
                          : tr.Sell(InpFixedLot, _Symbol, 0, NormP(ssl), 0, ENG_NAME[en] + " add");
         PC[k] = (ok && tr.ResultDeal() > 0) ? tr.ResultOrder() : 1;   // 1 = tried, do not retry
      }
   }
}

//+------------------------------------------------------------------+
void ProcessBar(datetime t, double o, double h, double l, double c)
{
   AddBar(t, o, h, l, c);
   int a = LastIdx();
   for(int s = 0; s < SHn; s++) if(SH[s].live) ShapeBar(s, a, LIVE);
   for(int di = 0; di < 3; di++) SwingBar(di, a);
   if(InpSMC) for(int s = 0; s < 2; s++) SmcBar(s, t, o, h, l, c);
   if(SHn > 300) {                                             // drop finished shapes
      int w = 0; for(int s = 0; s < SHn; s++) if(SH[s].live) SH[w++] = SH[s];
      SHn = w; ArrayResize(SH, w);
   }
}

int OnInit()
{
   DET[0].lo = 35; DET[0].hi = 65; DET[1].lo = 38; DET[1].hi = 62; DET[2].lo = 32; DET[2].hi = 68;
   for(int di = 0; di < 3; di++) { DET[di].st = 0; DET[di].cnt = 0; }
   SM[0].tf = 5; SM[0].kind = 0; SM[1].tf = 15; SM[1].kind = 1;
   for(int s = 0; s < 2; s++) { SM[s].n = 0; SM[s].zn = 0; SM[s].has = false; SM[s].ph = 0; SM[s].pl = 0; SM[s].phi = -1; SM[s].pli = -1; }
   MqlRates r[]; ArraySetAsSeries(r, false);
   int got = CopyRates(_Symbol, PERIOD_M1, 1, InpWarmDays * 1440, r);
   if(got <= 100) { Print("CastimofxAF: not enough M1 history (", got, ")"); return INIT_FAILED; }
   LIVE = false;
   for(int i = 0; i < got; i++) ProcessBar(r[i].time, r[i].open, r[i].high, r[i].low, r[i].close);
   lastBar = r[got - 1].time; LIVE = true;
   Print("CastimofxAF ready: ", got, " M1 bars replayed, open shapes ", SHn);
   return INIT_SUCCEEDED;
}

void OnTick()
{
   datetime b0 = iTime(_Symbol, PERIOD_M1, 0);
   if(b0 != lastBar) {                                         // process every closed M1 bar we have not seen
      MqlRates r[]; ArraySetAsSeries(r, false);
      int got = CopyRates(_Symbol, PERIOD_M1, lastBar + 60, b0 - 60, r);
      for(int i = 0; i < got; i++) if(r[i].time > lastBar) { ProcessBar(r[i].time, r[i].open, r[i].high, r[i].low, r[i].close); lastBar = r[i].time; }
      if(got <= 0) lastBar = b0 - 60;
   }
   FlushExtras();                                              // CHoCH extras from the bar just closed
   for(int s = 0; s < SHn; s++) ShapeTick(s);
   if(InpSMC) for(int s = 0; s < 2; s++) SmcTick(s);
   FlushExtras();
   Manage();
}

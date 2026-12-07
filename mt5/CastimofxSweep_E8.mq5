//+------------------------------------------------------------------+
//|                                             CastimofxSweep.mq5   |
//|  Castimofx gold sweep strategy - chosen version "C+3m+MZ+FE"     |
//|  (backtest: research/SWEEP_RESULTS.md, Python: castimofx/,       |
//|   research/micro3_reentry.py, research/micro3_zone.py)           |
//|                                                                  |
//|  All logic runs on closed M1 bars of the chart symbol, whatever  |
//|  the chart timeframe. At start the EA replays the last           |
//|  InpWarmDays of M1 history (no trading) to rebuild structures,   |
//|  zones and open setups, then trades live.                        |
//|                                                                  |
//|  Parts:                                                          |
//|   MAIN  A-F staircase (RSI 14, 68/32 swings, takeout structure), |
//|         G sweeps E (or the last 5-candle low before F), H, then  |
//|         buy the wick break of H. Stop $30, target $20 (or the    |
//|         F-G size if smaller, min $5). RSI re-entries after a     |
//|         stop: target = first target + $15, up to 5.              |
//|   ZONE  every completed structure (A, E, F): 3-candle G inside   |
//|         E-A (and F-E), small H, I, buy the break of H.           |
//|         Stop $1 beyond G (min $5), target 2x risk, up to 40 per  |
//|         structure for 20 days; 1 re-entry after a zone stop.     |
//|   3M    after a taken losing trade: 3 rising candles closing     |
//|         above SMA 10 -> enter, stop beyond the low, 2x risk.     |
//|   MZ    G in the E-A zone at RSI 32 -> 3 micro -> enter early.   |
//|   DB    (+Both) double bottom $2 above E inside F-E, buy the    |
//|         break of the top between the two lows, 2x risk.          |
//|   Version input: Chosen / +Both / +Both without F-E / Robust.     |
//|   v1.18: Robust (default), day rule (+$20 per 0.01 or $0 after a  |
//|   red start -> no new trades until midnight), lot 0.01 per $500.  |
//|   v1.19 prop: constant lot on 4% of the funded start             |
//|   (100k -> 0.08, 25k -> 0.02), daily 3% / max 8% protection.     |
//|   v1.20 any broker: time rules follow HF time (InpBrokerUTC).     |
//|   v1.21 double bottom: one entry per bar (no stacked copies).    |
//|   v1.22 Robust+ (default): + 3-micro after main and zone stops.  |
//|   v1.23 InpLegs: leg trades inside the pattern (ON = final best). |
//|   v1.32 MIX (owner 6 Dec): + M5 STRUCTURE engine (magic +5) from  |
//|         ANY balance; ladder B: below $300 only M5 structure +    |
//|         normal legs, all engines from $300. Prop: day/max stop    |
//|         keeps closing until flat; day start survives restarts.   |
//|   v1.31 chart shows why the last small leg was skipped; broker  |
//|         min stop over $3 -> small leg uses it (max $6).          |
//|   v1.30 PROP (owner): tradable balance = 10% of the funded start, |
//|         owner lot plan on it, constant (100k -> 0.20, 25k ->      |
//|         0.05, 10k -> 0.02); -3% equity in a day closes all and    |
//|         pauses to the next day; -8% stops.                       |
//|   v1.29 LADDER one by one (owner): small legs always, $200 +      |
//|         Robust+, $300 +normal legs, $400 +3-green, $500 +chain.  |
//|         InpAllAt300 = true gives the v1.28 way.                  |
//|   v1.28 any broker: pending orders and stops respect the broker's |
//|         minimum distance (stops level); profile mt5/*.set.       |
//|   v1.27 small legs ($3 stop, magic +4) run ALWAYS; normal legs   |
//|         (magic +1) join from $300 (both together: more profit).  |
//|   v1.26 LADDER changed (owner): below $300 small legs only, from  |
//|         $300 ALL modes at once.                                  |
//|   v1.25 LADDER (owner, $100 accounts): modes switch on one by one |
//|         with the balance: < $200 small legs only ($3 stop),      |
//|         $200 + Robust+, $300 normal legs, $400 + M5 3-green,     |
//|         $500 + M5 chain. New engines: M5 3-green (magic +2) and  |
//|         M5 chain (magic +3), own magic, not in the day rule.     |
//|   v1.24 InpSafeLot: lot never above 0.01 per $640 of balance;    |
//|         chart warns when the balance is below the safe level.    |
//|   FLIP  a main/zone trade hits its stop -> trade the other way:   |
//|         stop = half its risk, target = 1.5x that stop.           |
//|  Filters: RSI side of 50, no new trades at 15:00 / 23:00 server, |
//|  (v1.17 quality) no new trades 08:00-13:59 server,               |
//|  no trades when the last hour is tight (< 0.6x normal) or when   |
//|  ADX(14) on M15 is 25-35.                                        |
//|  Sells mirror everything.                                        |
//|                                                                  |
//|  (c) Castimofx.com                                               |
//+------------------------------------------------------------------+
#property copyright "Castimofx.com"
#property link      "https://castimofx.com"
#property version   "1.35"
//  PROP copy of CastimofxSweep.mq5 (v1.32 mix): defaults = Prop, start 10000, share 6 (lot 0.01), day stop 3%, max stop 5%, challenge fixed lot 0.02 (funded: set InpFixedLot = 0 -> 0.01).
//  Do NOT use a fixed lot of 0.02 on a $10K account: the 2026 worst day at 0.02 is about -10%.
#property description "Castimofx gold sweep bot: Chosen / +Both (double bottom). Logic on M1, any chart timeframe."

#include <Trade/Trade.mqh>

//--- inputs
enum ENUM_CFX_ACCOUNT
  {
   CFX_NORMAL = 0,   // Normal account
   CFX_PROP   = 1    // Prop firm account
  };
input group "Account (the only choice you make)"
input ENUM_CFX_ACCOUNT InpAccount        = CFX_PROP;   // Account type: Normal or Prop

enum ENUM_CFX_VERSION
  {
   CFX_V_CHOSEN = 0,   // Chosen (E-A + F-E zones, main, micro)
   CFX_V_BOTH   = 1,   // +Both (Chosen + double bottom)
   CFX_V_BOTH_NOFE = 2,// +Both without the F-E zone
   CFX_V_ROBUST = 3,   // Robust (main, E-A zone, micro zone, double bottom)
   CFX_V_ROBUST_PLUS = 4 // Robust+ (Robust + 3-micro after main and zone stops)
  };
input ENUM_CFX_VERSION InpVersion   = CFX_V_ROBUST_PLUS; // Version
input bool             InpQuality   = true;          // Quality: no new trades 08:00-13:59 server time
input bool             InpDayRule   = true;          // Day rule: stop new trades at the day target, or at $0 after a red start
input double           InpDayTarget = 20.0;          // Day target in $ per 0.01 lot (20 = +$20 at 0.01, +$40 at 0.02 ...)
input bool             InpLegs      = true;          // Leg trades inside the pattern ($10 target, own magic +1, not in the day rule)
input double           InpLotPer    = 500;           // Lot step (500: 0.01 below $500, 0.02 $500-$1,499, 0.03 at $1,500, 0.04 at $2,000 ...)
input bool             InpLadder    = true;          // Ladder: small legs always; $200 +Robust+, $300 +legs, $400 +3-green, $500 +chain
input bool             InpAllAt300  = false;         // Ladder variant: everything at once from $300 (v1.28 way)
input bool             InpG3        = true;          // v1.25 M5 3-green engine (own magic +2)
input bool             InpChain     = true;          // v1.25 M5 chain engine (own magic +3)
input bool             InpM5S       = true;          // v1.32 M5 structure engine (magic +5), trades from ANY balance
input bool             InpLadderB   = true;          // v1.32 ladder B: M5 structure + normal legs from any balance, + 3-green + chain at $250, + main at $300
input bool             InpLotLinear = false;         // v1.34: lot = 0.01 per InpLotPer of balance, min 0.01, no cap (1000: $1,000 0.01, $2,000 0.02, $6,000 0.06)
input bool             InpSafeLot   = false;         // v1.24: cap the lot at 0.01 per $640 (OFF: owner plan 0.01 per $500 rise)

input group "Broker clock (all time rules follow HF Markets time, as in the backtest)"
input int              InpBrokerUTC = -99;           // Broker server hours from UTC in winter (-99 = auto live; HF/IC = 2, Exness = 0)
input bool             InpBrokerDST = true;          // Broker moves its clock +1h in US summer (HF/IC = true, Exness = false)

input group "Prop firm protection"
input double           InpPropStart      = 10000;       // Prop: starting balance of the funded account
input double           InpPropShare      = 6.0;         // Prop: tradable balance = this % of the start, CONSTANT lot (10% of 100k = $10,000 -> 0.20; 10k -> 0.02)
input double           InpPropDailyStop  = 3.0;          // Prop: stop for the day at this % loss
input double           InpPropMaxStop    = 5.0;          // Prop: stop trading at this % drawdown

input group "General"
input long             InpMagic          = 26112601;     // Magic number
input int              InpWarmDays       = 31;           // History replayed at start (days)
input bool             InpTrade          = true;         // Trading on (false = only log signals)
input bool             InpLog            = true;         // Log signals in the Experts tab
input double           InpFixedLot       = 0.02;            // Test only: fixed lot (0 = automatic lot plan)

//--- lot settings (automatic, not inputs)
// The lot grows with the balance, but more slowly as the account gets bigger (less risk on big money):
//   up to $10,000      : 0.01 per $2,000             ($2k 0.01, $4k 0.02, $10k 0.05)
//   $10,000 - $50,000  : 0.05 + 0.01 per $4,000      ($30k 0.10, $50k 0.15)
//   above $50,000      : 0.15 + 0.01 per $8,000      ($100k 0.21, $250k 0.40, $500k 0.71)
bool FeOn() { return InpVersion == CFX_V_CHOSEN || InpVersion == CFX_V_BOTH; }   // F-E zone by version
bool DbOn() { return InpVersion != CFX_V_CHOSEN; }      // double bottom $2 above E (+Both, Robust)
const double DB_TOL     = 2.0;     // double bottom: the two lows within $2
const int    DB_GAP     = 10;      // at least 10 bars between the two lows
const int    DB_BARS    = 1440;    // the break of the top must come within 24 h
const bool   FLIPS_ON        = false;   // flips switched off in v1.13 (lost in both EA tests)
const int    LOT_HALF_AFTER  = 3;       // half lot after 3 losses in a row
const double FLIP_STOP       = 0.5;     // flip: stop = half the stopped trade's risk
const double FLIP_TARGET     = 1.5;     // flip: target = 1.5x the flip stop
const double MKT_MAX_SLIP    = 0.5;     // v1.14: price already past the level -> buy at market if within 0.5x risk

//--- strategy constants (from the backtest)
#define CAP          65536
#define IX(i)        ((i) & (CAP - 1))
const double TOL        = 1.0;     // $ a wick must come within to take out a level
const int    MINOR_K    = 5;       // small pivot size for the level G must sweep
const double HI_LV      = 68.0;
const double LO_LV      = 32.0;
const int    SETUP_BARS = 600;     // a main setup dies after 600 bars without a new swing
const double MAIN_SL    = 30.0;
const double MAIN_TP    = 20.0;
const double MAIN_EXTRA = 15.0;
const int    MAIN_MAXRE = 5;
const int    ZONE_PER   = 40;
const int    ZONE_BARS  = 20 * 1440;
const int    ZRE_BARS   = 4320;
const double RISK_MIN   = 5.0;
const int    M3_BARS    = 1440;
const int    MZ_PER     = 3;
const int    MZ_WAIT    = 240;
const double MZ_RSI     = 32.0;

//--- trade types (bit mask for account modes)
#define T_MAIN    1
#define T_MAINRE  2
#define T_ZEA     4
#define T_ZEARE   8
#define T_ZFE     16
#define T_ZFERE   32
#define T_M3C     64
#define T_M3FE    128
#define T_MZ      256
#define T_FLIP    512
#define T_DB      1024
#define T_M3DB    2048
#define T_M3MZ    4096
#define T_ALL     8191
#define T_C       (T_MAIN | T_MAINRE | T_ZEA | T_ZEARE)

//--- bar ring buffer (closed M1 bars), absolute index t = 0..N-1
datetime BT[CAP];
double   BO[CAP], BH[CAP], BL[CAP], BC[CAP], BS[CAP], RS[CAP], MA[CAP], RG[CAP];
int      N = 0;
double Hh(int i) { return BH[IX(i)]; }
double Ll(int i) { return BL[IX(i)]; }
double Cc(int i) { return BC[IX(i)]; }
double Oo(int i) { return BO[IX(i)]; }
double Sp(int i) { return BS[IX(i)]; }
double Rr(int i) { return RS[IX(i)]; }
double Mm(int i) { return MA[IX(i)]; }
datetime Tt(int i) { return BT[IX(i)]; }

bool   g_live = false;
CTrade trade;
bool   g_dayStop = false, g_hardStop = false;   // prop protection (declared early: leg trades check it)

//+------------------------------------------------------------------+
//| indicators: Wilder RSI 14, SMA 10, 60-bar range, ADX M15         |
//+------------------------------------------------------------------+
double rsi_au = 0, rsi_ad = 0, sma_sum = 0;
// ADX on M15 built from M1 (EWM alpha 1/14), value of the last finished M15 block
datetime adx_block = 0;
bool     adx_have = false;
double   blkH, blkL, blkC, prevH, prevL, prevC;
int      adx_n = 0;
double   eTR, ePDM, eNDM, eDX;
bool     dx_init = false;
double   adx_prev = EMPTY_VALUE;
double   ADXB[CAP];   // ADX value valid for bar t (previous finished block)

void UpdIndicators(int t)
  {
   int k = IX(t);
   // RSI (same seeding as the backtest)
   if(t == 0) RS[k] = 50;
   else
     {
      double d = Cc(t) - Cc(t - 1);
      double up = d > 0 ? d : 0, dn = d < 0 ? -d : 0;
      if(t <= 14)
        {
         rsi_au += up; rsi_ad += dn; RS[k] = 50;
         if(t == 14) { rsi_au /= 14.0; rsi_ad /= 14.0; }
        }
      else
        {
         rsi_au = (rsi_au * 13.0 + up) / 14.0;
         rsi_ad = (rsi_ad * 13.0 + dn) / 14.0;
         RS[k] = (rsi_ad == 0) ? 100.0 : 100.0 - 100.0 / (1.0 + rsi_au / rsi_ad);
        }
     }
   // SMA 10
   sma_sum += Cc(t);
   if(t >= 10) sma_sum -= Cc(t - 10);
   MA[k] = (t >= 9) ? sma_sum / 10.0 : EMPTY_VALUE;
   // 60-bar range
   if(t >= 59)
     {
      double mx = Hh(t), mn = Ll(t);
      for(int i = t - 59; i < t; i++) { mx = MathMax(mx, Hh(i)); mn = MathMin(mn, Ll(i)); }
      RG[k] = mx - mn;
     }
   else RG[k] = EMPTY_VALUE;
   // ADX M15
   datetime blk = (datetime)(((long)Tt(t) / 900) * 900);
   if(!adx_have) { adx_have = true; adx_block = blk; blkH = Hh(t); blkL = Ll(t); blkC = Cc(t); }
   else if(blk != adx_block)
     {
      FinalizeAdxBlock();
      adx_block = blk; blkH = Hh(t); blkL = Ll(t); blkC = Cc(t);
     }
   else { blkH = MathMax(blkH, Hh(t)); blkL = MathMin(blkL, Ll(t)); blkC = Cc(t); }
   ADXB[k] = adx_prev;
  }

void FinalizeAdxBlock()
  {
   const double a = 1.0 / 14.0;
   double tr, pdm = 0, ndm = 0;
   if(adx_n == 0) tr = blkH - blkL;
   else
     {
      double up = blkH - prevH, dn = prevL - blkL;
      pdm = (up > dn && up > 0) ? up : 0;
      ndm = (dn > up && dn > 0) ? dn : 0;
      tr = MathMax(blkH - blkL, MathMax(MathAbs(blkH - prevC), MathAbs(blkL - prevC)));
     }
   if(adx_n == 0) { eTR = tr; ePDM = pdm; eNDM = ndm; }
   else { eTR += a * (tr - eTR); ePDM += a * (pdm - ePDM); eNDM += a * (ndm - eNDM); }
   if(eTR > 0)
     {
      double pdi = 100.0 * ePDM / eTR, ndi = 100.0 * eNDM / eTR;
      if(pdi + ndi > 0)
        {
         double dx = 100.0 * MathAbs(pdi - ndi) / (pdi + ndi);
         if(!dx_init) { eDX = dx; dx_init = true; }
         else eDX += a * (dx - eDX);
        }
     }
   adx_prev = dx_init ? eDX : EMPTY_VALUE;
   prevH = blkH; prevL = blkL; prevC = blkC; adx_n++;
  }

// last-hour range compared with its 5-day median (7200 bars, needs 1440)
double RangeRatio(int t)
  {
   if(RG[IX(t)] == EMPTY_VALUE) return EMPTY_VALUE;
   static double v[];
   ArrayResize(v, 7200);
   int n = 0;
   int from = MathMax(0, t - 7199);
   for(int i = from; i <= t; i++)
     {
      double r = RG[IX(i)];
      if(r != EMPTY_VALUE) v[n++] = r;
     }
   if(n < 1440) return EMPTY_VALUE;
   ArrayResize(v, n);
   ArraySort(v);
   double med = (n % 2 == 1) ? v[n / 2] : 0.5 * (v[n / 2 - 1] + v[n / 2]);
   return med > 0 ? RG[IX(t)] / med : EMPTY_VALUE;
  }

// the backtest filters, as known at bar t
//+------------------------------------------------------------------+
//| broker clock -> HF Markets time (UTC+2, UTC+3 in US summer)       |
//+------------------------------------------------------------------+
bool UsDst(datetime utc)
  {
   MqlDateTime dt; TimeToStruct(utc, dt);
   if(dt.mon < 3 || dt.mon > 11) return false;
   if(dt.mon > 3 && dt.mon < 11) return true;
   // 2nd Sunday of March / 1st Sunday of November, 2:00 local (about 7:00 UTC)
   MqlDateTime f = dt; f.day = 1; f.hour = 0; f.min = 0; f.sec = 0;
   MqlDateTime fw; TimeToStruct(StructToTime(f), fw);
   int firstSun = 1 + (7 - fw.day_of_week) % 7;
   int change = dt.mon == 3 ? firstSun + 7 : firstSun;
   datetime ch = StructToTime(f) + (change - 1) * 86400 + 7 * 3600;
   return dt.mon == 3 ? utc >= ch : utc < ch;
  }
int g_autoOffset = -999;
int BrokerOffsetSec(datetime srv)
  {
   if(InpBrokerUTC == -99)
     {
      if(!MQLInfoInteger(MQL_TESTER))
        {
         if(g_autoOffset == -999 || g_autoOffset != (int)MathRound((double)(TimeTradeServer() - TimeGMT()) / 1800.0) * 1800)
            g_autoOffset = (int)MathRound((double)(TimeTradeServer() - TimeGMT()) / 1800.0) * 1800;
         return g_autoOffset;
        }
      return (2 + (UsDst(srv - 2 * 3600) ? 1 : 0)) * 3600;     // tester: assume an HF-style clock (set InpBrokerUTC!)
     }
   int off = InpBrokerUTC * 3600;
   if(InpBrokerDST && UsDst(srv - off)) off += 3600;
   return off;
  }
// the same moment on the HF Markets clock used by the backtest
datetime RefTime(datetime srv)
  {
   datetime utc = srv - BrokerOffsetSec(srv);
   return utc + (2 + (UsDst(utc) ? 1 : 0)) * 3600;
  }

bool Keep(int t, int d)
  {
   double r = Rr(t);
   if(d == 1 && r < 50) return false;
   if(d == -1 && r > 50) return false;
   MqlDateTime dt; TimeToStruct(RefTime(Tt(t)), dt);
   if(dt.hour == 15 || dt.hour == 23) return false;
   if(InpQuality && dt.hour >= 8 && dt.hour <= 13) return false;   // v1.17: London morning loses in 2025 and 2026
   double rr = RangeRatio(t);
   if(rr != EMPTY_VALUE && rr < 0.6) return false;
   double ad = ADXB[IX(t)];
   if(ad != EMPTY_VALUE && ad > 25 && ad <= 35) return false;
   return true;
  }

// 3 micro inside SMA 10 at bar t (buy: 3 rising bullish candles, all closes above the SMA)
bool Micro3(int t, int d)
  {
   if(t < 12) return false;
   int a = t - 2, b = t - 1, e = t;
   if(Mm(a) == EMPTY_VALUE) return false;
   double mxma = MathMax(Mm(a), MathMax(Mm(b), Mm(e)));
   double mnma = MathMin(Mm(a), MathMin(Mm(b), Mm(e)));
   if(d == 1)
      return Cc(a) > Oo(a) && Cc(b) > Oo(b) && Cc(e) > Oo(e) && Cc(b) > Cc(a) && Cc(e) > Cc(b) &&
             MathMin(Cc(a), MathMin(Cc(b), Cc(e))) > mxma;
   return Cc(a) < Oo(a) && Cc(b) < Oo(b) && Cc(e) < Oo(e) && Cc(b) < Cc(a) && Cc(e) < Cc(b) &&
          MathMax(Cc(a), MathMax(Cc(b), Cc(e))) < mnma;
  }

//+------------------------------------------------------------------+
//| swings                                                           |
//+------------------------------------------------------------------+
struct Swing { int kind; double price; int index; int conf; };   // kind +1 high, -1 low

class CRsiSwings
  {
public:
   bool   takeout;
   int    state;          // 0 none, 1 looking for a high, -1 looking for a low
   double extp;
   int    exti;
   bool   seen;
   Swing  last;
   bool   has_last;
   Swing  out[4];
   int    nout;
   void   Init(bool to) { takeout = to; state = 0; has_last = false; nout = 0; seen = false; }
   void   Push(int kind, double p, int idx, int conf)
     {
      last.kind = kind; last.price = p; last.index = idx; last.conf = conf; has_last = true;
      out[nout] = last; nout++;
     }
   void   Step(int t)
     {
      nout = 0;
      double h = Hh(t), l = Ll(t), r = Rr(t);
      if(state == 0)
        {
         if(r >= HI_LV) { state = 1; extp = h; exti = t; seen = true; }
         else if(r <= LO_LV) { state = -1; extp = l; exti = t; seen = true; }
         return;
        }
      if(state == 1)
        {
         if(takeout && has_last && last.kind == -1 && l < last.price && exti < t)
           {
            int a = last.index + 1, hi_i = a; double mx = Hh(a);
            for(int i = a + 1; i <= t; i++) if(Hh(i) > mx) { mx = Hh(i); hi_i = i; }
            if(hi_i < t) { Push(1, mx, hi_i, t); state = -1; extp = l; exti = t; seen = true; return; }
           }
         if(h > extp) { extp = h; exti = t; }
         if(r >= HI_LV) seen = true;
         if(r <= LO_LV && seen)
           {
            Push(1, extp, exti, t);
            int k = exti; double mn = Ll(exti);
            for(int i = exti + 1; i <= t; i++) if(Ll(i) < mn) { mn = Ll(i); k = i; }
            state = -1; extp = mn; exti = k; seen = true;
           }
        }
      else
        {
         if(takeout && has_last && last.kind == 1 && h > last.price && exti < t)
           {
            int a = last.index + 1, lo_i = a; double mn = Ll(a);
            for(int i = a + 1; i <= t; i++) if(Ll(i) < mn) { mn = Ll(i); lo_i = i; }
            if(lo_i < t) { Push(-1, mn, lo_i, t); state = 1; extp = h; exti = t; seen = true; return; }
           }
         if(l < extp) { extp = l; exti = t; }
         if(r <= LO_LV) seen = true;
         if(r >= HI_LV && seen)
           {
            Push(-1, extp, exti, t);
            int k = exti; double mx = Hh(exti);
            for(int i = exti + 1; i <= t; i++) if(Hh(i) > mx) { mx = Hh(i); k = i; }
            state = 1; extp = mx; exti = k; seen = true;
           }
        }
     }
  };

CRsiSwings engA;   // structure swings (takeout exception on)
CRsiSwings engB;   // main re-entry swings (plain)

// small pivots (5 each side) for the level G must sweep
int    pv5_lo_i[], pv5_hi_i[];
double pv5_lo_p[], pv5_hi_p[];
void AddPivot5(int t)
  {
   int i = t - MINOR_K;
   if(i < MINOR_K) return;
   double mx = Hh(i), mn = Ll(i);
   bool isH = true, isL = true;
   for(int j = i - MINOR_K; j <= i + MINOR_K; j++) { if(Hh(j) > mx) isH = false; if(Ll(j) < mn) isL = false; }
   if(isL) { int n = ArraySize(pv5_lo_i); ArrayResize(pv5_lo_i, n + 1, 1000); ArrayResize(pv5_lo_p, n + 1, 1000); pv5_lo_i[n] = i; pv5_lo_p[n] = mn; }
   if(isH) { int n = ArraySize(pv5_hi_i); ArrayResize(pv5_hi_i, n + 1, 1000); ArrayResize(pv5_hi_p, n + 1, 1000); pv5_hi_i[n] = i; pv5_hi_p[n] = mx; }
  }

// 3-candle pivots confirmed at bar t (pivot at t-3): high first, then low (as in the backtest)
Swing x3[2]; int nx3 = 0;
void Pivots3(int t)
  {
   nx3 = 0;
   int i = t - 3;
   if(i < 3) return;
   double mx = Hh(i), mn = Ll(i);
   bool isH = true, isL = true;
   for(int j = i - 3; j <= i + 3; j++) { if(Hh(j) > mx) isH = false; if(Ll(j) < mn) isL = false; }
   if(isH) { x3[nx3].kind = 1;  x3[nx3].price = mx; x3[nx3].index = i; x3[nx3].conf = t; nx3++; }
   if(isL) { x3[nx3].kind = -1; x3[nx3].price = mn; x3[nx3].index = i; x3[nx3].conf = t; nx3++; }
  }

//+------------------------------------------------------------------+
//| main setups (find_signals with the takeout structure)            |
//+------------------------------------------------------------------+
struct MainSetup
  {
   bool   active;
   int    d;
   bool   hasE, hasF, hasG, hasH, hasEp;
   double e, f, g, h, e_pending;
   int    start, h_conf, f_idx, g_idx;
   bool   cont;
  };
MainSetup setup_[2];   // [0] buy, [1] sell
int SI(int d) { return d == 1 ? 0 : 1; }

struct Track
  {
   bool   hasLvl, hasBase, hasPull, hasA;
   double lvl, base, pull, a;
   int    cnt;
  };
Track trk[2];
Swing known[];   // last swings of engine A
int   boss = 0;

struct MainSignal { bool ok; int d; int bar; double entry, g, f; bool with_boss; };

void NewSetup(int d, bool hasE, double e, bool hasF, double f, int start, int f_idx, bool cont)
  {
   MainSetup s; ZeroMemory(s);
   s.active = true; s.d = d; s.hasE = hasE; s.e = e; s.hasF = hasF; s.f = f; s.start = start; s.f_idx = f_idx; s.cont = cont;
   s.h_conf = -1; s.g_idx = -1;
   setup_[SI(d)] = s;
  }

double LevelToSweep(MainSetup &st)
  {
   if(st.f_idx < 0) return st.e;
   if(st.d == 1)
     {
      double lv = 0; bool got = false;
      for(int j = ArraySize(pv5_lo_i) - 1; j >= 0; j--) if(pv5_lo_i[j] < st.f_idx) { lv = pv5_lo_p[j]; got = true; break; }
      return got ? MathMax(lv, st.e) : st.e;
     }
   double lv = 0; bool got = false;
   for(int j = ArraySize(pv5_hi_i) - 1; j >= 0; j--) if(pv5_hi_i[j] < st.f_idx) { lv = pv5_hi_p[j]; got = true; break; }
   return got ? MathMin(lv, st.e) : st.e;
  }

// step 1: wick triggers on bar t, levels known before this bar
void MainTriggers(int t, MainSignal &sig)
  {
   sig.ok = false;
   for(int k = 0; k < 2; k++)
     {
      int d = k == 0 ? 1 : -1;
      if(!setup_[k].active) continue;
      if(t - setup_[k].start > SETUP_BARS) { setup_[k].active = false; continue; }
      if(setup_[k].hasG && setup_[k].hasH && t > setup_[k].h_conf)
        {
         bool beyond_g = d == 1 ? Ll(t) < setup_[k].g + TOL : Hh(t) > setup_[k].g - TOL;
         bool broke_h  = d == 1 ? Hh(t) > setup_[k].h : Ll(t) < setup_[k].h;
         if(beyond_g && !broke_h) { setup_[k].active = false; continue; }   // G swept before H broke: invalid
         if(broke_h)
           {
            sig.ok = true; sig.d = d; sig.bar = t; sig.entry = setup_[k].h; sig.g = setup_[k].g; sig.f = setup_[k].f;
            sig.with_boss = (boss == d);
            setup_[k].active = false;
            if(boss == d) NewSetup(d, false, 0, false, 0, t, -1, true);
           }
        }
     }
  }

// new completed structures (A, E, F) for the zones
struct ALevel { int d; double A, E, F; int t0; };
ALevel newA[4]; int nNewA = 0;

// step 2: swings of engine A confirmed at bar t
void MainSwing(int t, Swing &s)
  {
   int n = ArraySize(known);
   if(n >= 50) { ArrayRemove(known, 0, 1); n--; }
   ArrayResize(known, n + 1); known[n] = s; n++;
   for(int k = 0; k < 2; k++)
     {
      if(!setup_[k].active) continue;
      int d = k == 0 ? 1 : -1;
      int g_kind = d == 1 ? -1 : 1, h_kind = -g_kind;
      if(!setup_[k].hasF)
        {
         if(s.kind == h_kind && n >= 2)
           { setup_[k].f = s.price; setup_[k].hasF = true; setup_[k].e = known[n - 2].price; setup_[k].hasE = true; setup_[k].start = t; setup_[k].f_idx = s.index; }
         continue;
        }
      setup_[k].start = t;
      if(s.kind == g_kind)
        {
         if(!setup_[k].hasG)
           {
            double lv = LevelToSweep(setup_[k]);
            bool swept = d == 1 ? s.price < lv + TOL : s.price > lv - TOL;
            if(swept) { setup_[k].g = s.price; setup_[k].hasG = true; setup_[k].g_idx = s.index; }
            else { setup_[k].e_pending = s.price; setup_[k].hasEp = true; }
           }
        }
      else if(s.kind == h_kind && setup_[k].hasG) { setup_[k].h = s.price; setup_[k].hasH = true; setup_[k].h_conf = t; }
      else if(s.kind == h_kind && setup_[k].hasEp)
        {
         bool higher = d == 1 ? s.price > setup_[k].f : s.price < setup_[k].f;
         if(higher)
           { setup_[k].e = setup_[k].e_pending; setup_[k].f = s.price; setup_[k].hasEp = false; setup_[k].start = t; setup_[k].f_idx = s.index; }
        }
     }
   // takeout structure
   for(int k = 0; k < 2; k++)
     {
      int d = k == 0 ? 1 : -1;
      int ext_kind = d == 1 ? 1 : -1;
      if(s.kind == ext_kind)
        {
         if(!trk[k].hasLvl)
           {
            trk[k].lvl = s.price; trk[k].hasLvl = true; trk[k].hasPull = false;
            trk[k].hasA = (n >= 2 && known[n - 2].kind != s.kind);
            if(trk[k].hasA) trk[k].a = known[n - 2].price;
           }
         else if(d == 1 ? s.price > trk[k].lvl : s.price < trk[k].lvl)
           {
            trk[k].cnt++;
            if(trk[k].hasPull) { trk[k].base = trk[k].pull; trk[k].hasBase = true; }
            trk[k].lvl = s.price; trk[k].hasPull = false;
            if(trk[k].cnt == 2 && trk[k].hasA && trk[k].hasBase && nNewA < 4)
              { newA[nNewA].d = d; newA[nNewA].A = trk[k].a; newA[nNewA].E = trk[k].base; newA[nNewA].F = s.price; newA[nNewA].t0 = t; nNewA++; }
            if(trk[k].cnt >= 2 && trk[k].hasBase)
              {
               bool new_boss = boss != d;
               boss = d;
               if(!setup_[k].active || !setup_[k].hasG || new_boss)
                  NewSetup(d, true, trk[k].base, true, s.price, t, s.index, false);
              }
           }
        }
      else
        {
         if(!trk[k].hasPull) { trk[k].pull = s.price; trk[k].hasPull = true; }
         else trk[k].pull = d == 1 ? MathMin(trk[k].pull, s.price) : MathMax(trk[k].pull, s.price);
         if(trk[k].hasBase && (d == 1 ? s.price < trk[k].base : s.price > trk[k].base))
           { trk[k].cnt = 0; trk[k].base = s.price; trk[k].hasPull = false; trk[k].hasLvl = false; }
        }
     }
  }

//+------------------------------------------------------------------+
//| 3-micro re-entry waits (after a taken losing trade)              |
//+------------------------------------------------------------------+
struct M3Wait { int d; int from; int until; int type; };
M3Wait m3w[];
void AddM3(int d, int exitBar, int type)
  {
   int n = ArraySize(m3w); ArrayResize(m3w, n + 1, 100);
   m3w[n].d = d; m3w[n].from = exitBar; m3w[n].until = exitBar + M3_BARS; m3w[n].type = type;
  }

//+------------------------------------------------------------------+
//| market entries decided at a bar close (3 micro, MZ)              |
//+------------------------------------------------------------------+
struct MktOrder { int d; int type; double risk; int bar; string tag; };
MktOrder mkt[];
void QueueMarket(int d, int type, double risk, int bar, string tag)
  {
   int n = ArraySize(mkt); ArrayResize(mkt, n + 1, 50);
   mkt[n].d = d; mkt[n].type = type; mkt[n].risk = risk; mkt[n].bar = bar; mkt[n].tag = tag;
  }

//+------------------------------------------------------------------+
//| main trade track (virtual, as in the backtest) + RSI re-entries  |
//+------------------------------------------------------------------+
struct MainPos { bool open; int d; double entry, sl, tp, tp0; int t; int n; bool taken; };
struct MainWait { bool on; int d; double target; int n; bool hasLvl; double lvl; bool seen; };
MainPos  mpos;
MainWait mwait;
datetime mwait_armed = 0;
double   MainTargetSize(double f, double g)
  {
   double size = MathAbs(f - g);
   return size < MAIN_TP ? MathMax(5.0, MathFloor(size)) : MAIN_TP;
  }

void MainStep(int t, MainSignal &sig, Swing &bsw[], int nb)
  {
   bool use = sig.ok && sig.with_boss && t >= 600;
   // manage the open trade
   if(mpos.open)
     {
      int d = mpos.d;
      bool hit_sl = d == 1 ? Ll(t) <= mpos.sl : Hh(t) + Sp(t) >= mpos.sl;
      bool hit_tp = (d == 1 ? Hh(t) >= mpos.tp : Ll(t) + Sp(t) <= mpos.tp) && t > mpos.t;
      double px = 0; int why = 0;
      if(hit_sl) { bool gap = d == 1 ? Oo(t) < mpos.sl : Oo(t) + Sp(t) > mpos.sl; px = gap ? Oo(t) : mpos.sl; why = 1; }
      else if(hit_tp) { px = mpos.tp; why = 2; }
      else if(use && sig.d != d) { px = sig.entry; why = 3; }
      if(why != 0)
        {
         double pnl = (px - mpos.entry) * d;
         if(pnl < 0 && mpos.taken) AddM3(d, t, T_M3C);
         if(why == 1 && mpos.n < MAIN_MAXRE)
           { mwait.on = true; mwait.d = d; mwait.target = mpos.tp0; mwait.n = mpos.n + 1; mwait.hasLvl = false; mwait.seen = false; }
         mpos.open = false;
        }
     }
   // a new signal opens a trade
   if(!mpos.open && use)
     {
      int d = sig.d;
      double entry = d == 1 ? MathMax(Oo(t), sig.entry) + Sp(t) : MathMin(Oo(t), sig.entry);
      double tp = MainTargetSize(sig.f, sig.g);
      mpos.open = true; mpos.d = d; mpos.entry = entry; mpos.sl = entry - d * MAIN_SL; mpos.tp = entry + d * tp;
      mpos.tp0 = mpos.tp; mpos.t = t; mpos.n = 0; mpos.taken = Keep(t, d);
      mwait.on = false;
      if(InpLog && g_live) PrintFormat("CFX main %s signal at %.2f (target $%.0f)%s", d == 1 ? "BUY" : "SELL", sig.entry, tp, mpos.taken ? "" : " - filtered");
      return;
     }
   // waiting to re-enter: a high then a low, then price takes out that high
   if(mwait.on && !mpos.open)
     {
      int d = mwait.d;
      if(mwait.hasLvl && mwait.seen)
        {
         bool broke = d == 1 ? Hh(t) >= mwait.lvl : Ll(t) <= mwait.lvl;
         if(broke)
           {
            double entry = d == 1 ? MathMax(Oo(t), mwait.lvl) + Sp(t) : MathMin(Oo(t), mwait.lvl);
            double target = mwait.target + d * MAIN_EXTRA;
            if((target - entry) * d > 0)
              {
               mpos.open = true; mpos.d = d; mpos.entry = entry; mpos.sl = entry - d * MAIN_SL; mpos.tp = target;
               mpos.tp0 = mwait.target; mpos.t = t; mpos.n = mwait.n; mpos.taken = Keep(t, d);
              }
            mwait.on = false;
           }
        }
      if(mwait.on)
         for(int i = 0; i < nb; i++)
           {
            if(bsw[i].kind == (d == 1 ? 1 : -1)) { mwait.lvl = bsw[i].price; mwait.hasLvl = true; mwait.seen = false; }
            else if(mwait.hasLvl) { mwait.seen = true; mwait_armed = Tt(t); }
           }
     }
  }

//+------------------------------------------------------------------+
//| zone structures (E-A and F-E), zone re-entries, MZ               |
//+------------------------------------------------------------------+
struct VTrade { bool open; double entry, stop, target, risk; int t; bool taken; };

struct MZCand { double G; int from; int until; bool on; };
struct DBSet  { double top, base; int conf, until, key; bool on; };
int g_dbLast = -1;   // bar of the last double-bottom entry (any zone): one entry per bar, as in the backtest

class CZone
  {
public:
   int    id;
   int    d;
   int    region;          // 0 E-A, 1 F-E
   double A, E, F, depth;
   int    t0, endBar;
   bool   searching;
   int    taken;
   int    searchFrom;
   bool   hasG, hasH, iok, armed;
   double G, Hl;
   int    armConf;
   VTrade tr;
   // zone re-entry
   bool   reOn;
   int    reFrom, reStop, reV0;
   bool   reHasLvl, reSeen, reArmed;
   double reLvl;
   int    reArmConf;
   VTrade rt;
   // MZ (E-A only)
   int    mzTaken;
   MZCand mz[];
   VTrade mzt[];           // MZ trades (virtual) -> 3-micro after their stops (Robust)
   // F-E structure: F-E zone trades on/off, double bottom (+Both)
   bool   feTrade;
   bool   dbHas; int dbI; double dbP; int dbLastEntry;
   DBSet  db[];
   VTrade dbt[];

   bool InZone(double p)
     {
      if(region == 0) return (E - p) * d > 0 && (E - p) * d < depth;
      return (F - p) * d > 0 && (F - p) * d < (F - E) * d;
     }
   bool Beyond(double p, double lvl) { return d == 1 ? p < lvl : p > lvl; }
  };

CZone *zones[];
int    zone_seq = 0;
datetime mz_seen_t[]; int mz_seen_d[];
int      db_seq = 0;

bool MZSeen(datetime t, int d)
  {
   for(int i = ArraySize(mz_seen_t) - 1; i >= 0 && i >= ArraySize(mz_seen_t) - 200; i--)
      if(mz_seen_t[i] == t && mz_seen_d[i] == d) return true;
   return false;
  }
void MZMark(datetime t, int d)
  {
   int n = ArraySize(mz_seen_t); ArrayResize(mz_seen_t, n + 1, 500); ArrayResize(mz_seen_d, n + 1, 500);
   mz_seen_t[n] = t; mz_seen_d[n] = d;
  }

void AddZones(ALevel &a)
  {
   if((a.E - a.A) * a.d <= 0) return;
   for(int region = 0; region < 2; region++)
     {
      if(region == 1 && ((!FeOn() && !DbOn()) || (a.F - a.E) * a.d <= 0)) continue;
      CZone *z = new CZone;
      z.id = ++zone_seq; z.d = a.d; z.region = region; z.A = a.A; z.E = a.E; z.F = a.F; z.depth = (a.E - a.A) * a.d;
      z.t0 = a.t0; z.endBar = a.t0 + ZONE_BARS; z.searching = true; z.taken = 0; z.searchFrom = a.t0;
      z.hasG = false; z.hasH = false; z.iok = false; z.armed = false; z.tr.open = false;
      z.reOn = false; z.rt.open = false; z.mzTaken = 0;
      z.feTrade = region == 0 || FeOn(); z.searching = z.feTrade;
      z.dbHas = false; z.dbI = 0; z.dbP = 0; z.dbLastEntry = -1;
      int n = ArraySize(zones); ArrayResize(zones, n + 1, 100); zones[n] = z;
     }
  }

// virtual exit check for a zone-type trade on bar t (stop includes the entry bar, target from the next bar)
int VExit(VTrade &v, int d, int t)
  {
   if(!v.open) return 0;
   if(d == 1 ? Ll(t) <= v.stop : Hh(t) + Sp(t) >= v.stop) return -1;
   if(t > v.t && (d == 1 ? Hh(t) >= v.target : Ll(t) + Sp(t) <= v.target)) return 1;
   return 0;
  }

void ZoneOpen(CZone *z, VTrade &v, int t, double level, double ext)
  {
   int d = z.d;
   double entry = level + (d == 1 ? Sp(t) : 0);
   double risk = MathMax(MathAbs(entry - ext) + 1.0, RISK_MIN);
   v.open = true; v.entry = entry; v.risk = risk; v.stop = entry - d * risk; v.target = entry + d * 2 * risk; v.t = t;
   v.taken = Keep(t, d);
  }

void ZoneStep(CZone *z, int t)
  {
   int d = z.d;
   // 1) open zone trade
   if(z.tr.open)
     {
      int r = (t > z.tr.t) ? VExit(z.tr, d, t) : 0;
      if(r != 0)
        {
         z.tr.open = false; z.taken++; z.searchFrom = t;
         if(r < 0)
           {
            if(z.tr.taken) AddM3(d, t, z.region == 0 ? T_M3C : T_M3FE);
            z.reOn = true; z.reFrom = t; z.reV0 = t; z.reStop = MathMax(z.endBar, t + ZRE_BARS);
            z.reHasLvl = false; z.reSeen = false; z.reArmed = false;
           }
         if(z.taken >= ZONE_PER) z.searching = false;
        }
     }
   else if(z.searching)
     {
      if(nx3 > 0)
        {
         z.armed = false;   // the break window ends before a new swing's bar
         if(t >= z.endBar) z.searching = false;
         else if(t > z.searchFrom)
            for(int i = 0; i < nx3 && z.searching; i++)
              {
               Swing x = x3[i];
               int lo = d == 1 ? -1 : 1;
               if(!z.hasG) { if(x.kind == lo && z.InZone(x.price)) { z.hasG = true; z.G = x.price; } continue; }
               if(x.kind == lo)
                 {
                  if(z.Beyond(x.price, z.G))
                    {
                     if(z.InZone(x.price)) { z.G = x.price; z.hasH = false; z.iok = false; }
                     else { z.searching = false; break; }   // left the zone: this structure is done
                    }
                  else if(z.hasH) z.iok = true;
                 }
               else { z.hasH = true; z.Hl = x.price; z.iok = false; }
               if(z.hasH && z.iok) { z.armed = true; z.armConf = t; }
               else z.armed = false;
              }
        }
      else if(z.armed && t > z.armConf)
        {
         if(t >= z.endBar) { z.armed = false; z.searching = false; }
         else if(d == 1 ? Ll(t) < z.G : Hh(t) > z.G) z.armed = false;
         else if(d == 1 ? Hh(t) > z.Hl : Ll(t) < z.Hl)
           {
            ZoneOpen(z, z.tr, t, z.Hl, z.G);
            z.armed = false; z.hasG = false; z.hasH = false; z.iok = false;
            if(InpLog && g_live) PrintFormat("CFX zone %s #%d %s at %.2f risk $%.1f%s", z.region == 0 ? "E-A" : "F-E", z.id, d == 1 ? "BUY" : "SELL", z.tr.entry, z.tr.risk, z.tr.taken ? "" : " - filtered");
            int r = VExit(z.tr, d, t);   // stop on the entry bar
            if(r < 0)
              {
               z.tr.open = false; z.taken++; z.searchFrom = t;
               if(z.tr.taken) AddM3(d, t, z.region == 0 ? T_M3C : T_M3FE);
               z.reOn = true; z.reFrom = t; z.reV0 = t; z.reStop = MathMax(z.endBar, t + ZRE_BARS);
               z.reHasLvl = false; z.reSeen = false; z.reArmed = false;
               if(z.taken >= ZONE_PER) z.searching = false;
              }
           }
        }
     }
   // 2) zone re-entry (one, after a zone stop)
   if(z.rt.open)
     {
      int r = (t > z.rt.t) ? VExit(z.rt, d, t) : 0;
      if(r != 0)
        {
         z.rt.open = false;
         if(r < 0 && z.rt.taken) AddM3(d, t, z.region == 0 ? T_M3C : T_M3FE);
        }
     }
   else if(z.reOn)
     {
      if(t >= z.reStop) z.reOn = false;
      else if(nx3 > 0)
        {
         z.reArmed = false;
         if(t > z.reFrom)
            for(int i = 0; i < nx3; i++)
              {
               if(x3[i].kind == (d == 1 ? 1 : -1)) { z.reLvl = x3[i].price; z.reHasLvl = true; z.reSeen = false; }
               else if(z.reHasLvl) z.reSeen = true;
               z.reArmed = z.reHasLvl && z.reSeen; z.reArmConf = t;
              }
        }
      else if(z.reArmed && t > z.reArmConf)
        {
         if(d == 1 ? Hh(t) > z.reLvl : Ll(t) < z.reLvl)
           {
            double ext = d == 1 ? Ll(z.reV0) : Hh(z.reV0);
            for(int i = z.reV0; i <= t; i++) ext = d == 1 ? MathMin(ext, Ll(i)) : MathMax(ext, Hh(i));
            ZoneOpen(z, z.rt, t, z.reLvl, ext);
            z.reOn = false;
            int r = VExit(z.rt, d, t);
            if(r < 0) { z.rt.open = false; if(z.rt.taken) AddM3(d, t, z.region == 0 ? T_M3C : T_M3FE); }
           }
        }
     }
   // 4) double bottom above E (+Both): two 3-candle lows inside F-E within $2, at least 10 bars apart, nothing
   //    deeper than $2 below them in between; buy the break of the highest high between them within 24 h.
   //    Stop $1 below the lower low (min $5), target 2x risk, one trade per base (research/strong_base.py)
   if(z.region == 1 && DbOn())
     {
      int lo = d == 1 ? -1 : 1;
      for(int i = 0; i < nx3; i++)
        {
         Swing x = x3[i];
         if(x.kind != lo || x.conf <= z.t0 || x.conf >= z.t0 + ZONE_BARS || !z.InZone(x.price)) continue;
         if(z.dbHas && MathAbs(x.price - z.dbP) <= DB_TOL && x.index - z.dbI >= DB_GAP)
           {
            double base = d == 1 ? MathMin(x.price, z.dbP) : MathMax(x.price, z.dbP);
            double top = d == 1 ? Hh(z.dbI) : Ll(z.dbI); bool bad = false;
            for(int j = z.dbI; j <= x.index; j++)
              {
               if(d == 1) { if(Ll(j) < base - DB_TOL) bad = true; top = MathMax(top, Hh(j)); }
               else       { if(Hh(j) > base + DB_TOL) bad = true; top = MathMin(top, Ll(j)); }
              }
            if(!bad)
              {
               int n = ArraySize(z.db); ArrayResize(z.db, n + 1, 10); ArrayResize(z.dbt, n + 1, 10);
               z.db[n].top = top; z.db[n].base = base; z.db[n].conf = t; z.db[n].until = t + DB_BARS;
               z.db[n].key = ++db_seq; z.db[n].on = true; z.dbt[n].open = false;
              }
           }
         z.dbHas = true; z.dbI = x.index; z.dbP = x.price;
        }
      for(int i = 0; i < ArraySize(z.db); i++)
        {
         if(z.dbt[i].open)
           {
            int r = (t > z.dbt[i].t) ? VExit(z.dbt[i], d, t) : 0;
            if(r != 0) { z.dbt[i].open = false; if(r < 0 && z.dbt[i].taken) AddM3(d, t, T_M3DB); }
            continue;
           }
         if(!z.db[i].on) continue;
         if(t >= z.db[i].until || (d == 1 ? Ll(t) < z.db[i].base : Hh(t) > z.db[i].base)) { z.db[i].on = false; continue; }
         if(d == 1 ? Hh(t) > z.db[i].top : Ll(t) < z.db[i].top)
           {
            z.db[i].on = false;
            if(t == z.db[i].conf || t == z.dbLastEntry || t == g_dbLast || !Keep(t, d)) continue;   // no real fill on the pivot's own bar
            double entry = z.db[i].top + (d == 1 ? Sp(t) : 0);
            double risk = MathMax(MathAbs(entry - z.db[i].base) + 1.0, RISK_MIN);
            VTrade v; v.open = true; v.entry = entry; v.risk = risk; v.stop = entry - d * risk; v.target = entry + d * 2 * risk;
            v.t = t; v.taken = true;
            double op = Oo(t) + (d == 1 ? Sp(t) : 0);
            if((op - entry) * d > MKT_MAX_SLIP * risk) continue;                     // gapped too far past the level
            if((op - entry) * d > 0) v.entry = op;
            z.dbt[i] = v; z.dbLastEntry = t; g_dbLast = t;
            if(InpLog && g_live) PrintFormat("CFX double bottom #%d %s at %.2f risk $%.1f", z.id, d == 1 ? "BUY" : "SELL", v.entry, risk);
            if(VExit(z.dbt[i], d, t) < 0) { z.dbt[i].open = false; AddM3(d, t, T_M3DB); }
           }
        }
      int w = 0;
      for(int i = 0; i < ArraySize(z.db); i++) if(z.db[i].on || z.dbt[i].open) { z.db[w] = z.db[i]; z.dbt[w] = z.dbt[i]; w++; }
      ArrayResize(z.db, w, 10); ArrayResize(z.dbt, w, 10);
     }
   // 3) MZ: G in the E-A zone at RSI 32, then 3 micro
   if(z.region == 0)
     {
      for(int i = 0; i < nx3; i++)
        {
         Swing x = x3[i];
         if(x.kind != (d == 1 ? -1 : 1) || x.conf <= z.t0 || x.conf >= z.t0 + ZONE_BARS || !z.InZone(x.price)) continue;
         double rx = Rr(x.index);
         for(int j = x.index - 3; j <= x.index + 3; j++) rx = d == 1 ? MathMin(rx, Rr(j)) : MathMax(rx, Rr(j));
         if(d == 1 ? rx > MZ_RSI : rx < 100 - MZ_RSI) continue;
         int n = ArraySize(z.mz); ArrayResize(z.mz, n + 1, 20);
         z.mz[n].G = x.price; z.mz[n].from = t; z.mz[n].until = t + MZ_WAIT; z.mz[n].on = true;
        }
      for(int i = 0; i < ArraySize(z.mz); i++)
        {
         if(!z.mz[i].on) continue;
         if(z.mzTaken >= MZ_PER || t >= z.mz[i].until) { z.mz[i].on = false; continue; }
         if(d == 1 ? Ll(t) < z.mz[i].G : Hh(t) > z.mz[i].G) { z.mz[i].on = false; continue; }
         if(Micro3(t, d))
           {
            z.mz[i].on = false;
            if(MZSeen(Tt(t), d) || !Keep(t, d)) continue;
            MZMark(Tt(t), d); z.mzTaken++;
            double entry = Cc(t) + (d == 1 ? Sp(t) : 0);
            double risk = MathMax(MathAbs(entry - z.mz[i].G) + 1.0, RISK_MIN);
            if(g_live) QueueMarket(d, T_MZ, risk, t, "CFX ZM");
            int nm = ArraySize(z.mzt); ArrayResize(z.mzt, nm + 1, 10);
            z.mzt[nm].open = true; z.mzt[nm].entry = entry; z.mzt[nm].risk = risk; z.mzt[nm].t = t; z.mzt[nm].taken = true;
            z.mzt[nm].stop = entry - d * risk; z.mzt[nm].target = entry + d * 2 * risk;
           }
        }
      // MZ trades: a stop arms a 3-micro re-entry (T_M3MZ, Robust only)
      int wm = 0;
      for(int i = 0; i < ArraySize(z.mzt); i++)
        {
         int r = (t > z.mzt[i].t) ? VExit(z.mzt[i], d, t) : 0;
         if(r < 0) AddM3(d, t, T_M3MZ);
         if(r == 0) z.mzt[wm++] = z.mzt[i];
        }
      ArrayResize(z.mzt, wm, 10);
      // drop finished candidates
      int w = 0;
      for(int i = 0; i < ArraySize(z.mz); i++) if(z.mz[i].on) z.mz[w++] = z.mz[i];
      ArrayResize(z.mz, w, 20);
     }
  }

int Last();
bool ZoneDead(CZone *z)
  {
   bool mzOn = (z.region == 0 && (ArraySize(z.mz) > 0 || ArraySize(z.mzt) > 0)) || (z.region == 0 && z.mzTaken < MZ_PER && Last() < z.t0 + ZONE_BARS);
   bool dbAlive = z.region == 1 && DbOn() && (Last() < z.t0 + ZONE_BARS || ArraySize(z.db) > 0);
   return !z.searching && !z.tr.open && !z.reOn && !z.rt.open && !mzOn && !dbAlive;
  }
int Last() { return N - 1; }

//+------------------------------------------------------------------+
//| the bar engine                                                    |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| v1.23 leg trades (research/leg_trades.py, owner idea 28 Nov)      |
//| 3-candle swings in the order they are confirmed (alternating; a  |
//| more extreme repeat replaces the last one). A new higher low ->  |
//| market BUY at once (lower high -> SELL): stop $1 beyond that low |
//| (min $5, max $10), target $10. One at a time, magic InpMagic+1,  |
//| not counted by the day rule. Backtest 0.01: 2026 +$1,381 alone,  |
//| 2025 +$348 (max drop ~$220). Needs an MT5 test before live use.  |
//+------------------------------------------------------------------+
#define LEG_TP    10.0
#define LEG_MAXSL 10.0
// v1.29 ladder (owner 29 Nov, research/ladder_compare.py 'stepsboth'): small legs always; $200 + Robust+, $300 + normal
// legs, $400 + M5 3-green, $500 + M5 chain (full). InpAllAt300 = the v1.28 way (everything at $300).
int Stage()
  {
   if(!InpLadder || InpAccount == CFX_PROP) return 4;
   double b = AccountInfoDouble(ACCOUNT_BALANCE);
   if(InpAllAt300 || InpLadderB) return b < 300 ? 0 : 4;
   return b < 200 ? 0 : b < 300 ? 1 : b < 400 ? 2 : b < 500 ? 3 : 4;
  }
int    lg_k[3]; double lg_p[3]; int lg_n = 0;
CTrade legTrade;
double LotNow();
bool   MarginOk(int d, double lot, double price);
CTrade smallTrade;                          // v1.27 small legs (stop $3), magic +4
bool LegOpen(long mg)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) == mg && PositionGetString(POSITION_SYMBOL) == _Symbol) return true;
     }
   return false;
  }
// v1.27 (owner 29 Nov, research/legs_both.py): small legs (stop $3, magic +4) ALWAYS, normal legs (stop up to $10,
// magic +1) from $300 as well; each one at a time. 0.01: 2026 ALL $11,483 -> $13,548 (drop $579 -> $565), 2025 $2,004 -> $2,363.
string   g_legWhy = "waiting for a leg pattern";                 // v1.31: why the last small leg was skipped (on the chart)
void LegWhy(string w) { g_legWhy = w + " " + TimeToString(TimeCurrent(), TIME_MINUTES); }
void LegTry(int t, int d, double ext)
  {
   if(!InpLegs || !g_live || !InpTrade || g_dayStop || g_hardStop) { LegWhy("legs off / trading off"); return; }
   if(Tt(t) < iTime(_Symbol, PERIOD_M1, 1)) return;                 // only on the bar that just closed
   double r = Rr(t);                                                // same filters as the other trades (next bar)
   if(d == 1 && r < 50) { LegWhy("buy skipped: RSI side < 50"); return; }
   if(d == -1 && r > 50) { LegWhy("sell skipped: RSI side > 50"); return; }
   MqlDateTime dt; TimeToStruct(RefTime(Tt(t) + 60), dt);
   if(dt.hour == 15 || dt.hour == 23) { LegWhy("skipped: hour 15/23"); return; }
   if(InpQuality && dt.hour >= 8 && dt.hour <= 13) { LegWhy("skipped: quality hours 08-13"); return; }
   double rr = RangeRatio(t);
   if(rr != EMPTY_VALUE && rr < 0.6) { LegWhy("skipped: tight market (range)"); return; }
   double ad = ADXB[IX(t)];
   if(ad != EMPTY_VALUE && ad > 25 && ad <= 35) { LegWhy("skipped: ADX 25-35"); return; }
   for(int kind = 0; kind < 2; kind++)                              // 0 = small legs, 1 = normal legs
     {
      if(kind == 1 && Stage() < 2 && !InpLadderB) continue;        // normal legs from $300 (ladder B: always)
      if(kind == 0 && InpLadderB) continue;                        // ladder B (tested mix): no small legs
      long mg = InpMagic + (kind == 0 ? 4 : 1);
      if(LegOpen(mg)) { if(kind == 0) LegWhy("small leg already open"); continue; }
      double e = d == 1 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
      double risk = MathMin(MathMax(MathAbs(e - ext) + 1.0, 5.0), kind == 0 ? 3.0 : LEG_MAXSL);
      double minStop = (SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) + SymbolInfoInteger(_Symbol, SYMBOL_SPREAD)) * _Point;
      if(risk <= minStop)                                          // v1.31: broker minimum stop above $3 -> use it (up to $6) instead of skipping
        {
         if(kind == 0 && minStop + 0.3 <= 6.0) risk = minStop + 0.3;
         else { if(kind == 0) LegWhy(StringFormat("skipped: broker min stop $%.2f", minStop)); continue; }
        }
      double sl = NormalizeDouble(e - d * risk, _Digits), tp = NormalizeDouble(e + d * LEG_TP, _Digits);
      double lot = LotNow();
      if(!MarginOk(d, lot, e)) { if(kind == 0) LegWhy("skipped: not enough margin"); continue; }
      CTrade *tr = kind == 0 ? GetPointer(smallTrade) : GetPointer(legTrade);
      string tag = kind == 0 ? "CFX LS" : "CFX LG";
      bool ok = d == 1 ? tr.Buy(lot, _Symbol, 0, sl, tp, tag) : tr.Sell(lot, _Symbol, 0, sl, tp, tag);
      if(kind == 0) LegWhy(ok ? "small leg OPENED" : StringFormat("small leg FAILED: %s", tr.ResultRetcodeDescription()));
      if(InpLog) PrintFormat("%s %s lot %.2f stop $%.1f target $%.0f %s", tag, d == 1 ? "BUY" : "SELL", lot, risk, LEG_TP, ok ? "sent" : "FAILED");
     }
  }
void LegStep(int t)
  {
   for(int i = 0; i < nx3; i++)
     {
      int k = x3[i].kind; double p = x3[i].price;
      if(lg_n > 0 && lg_k[lg_n - 1] == k)
        {
         if((k == 1 && p > lg_p[lg_n - 1]) || (k == -1 && p < lg_p[lg_n - 1])) lg_p[lg_n - 1] = p;
         else continue;
        }
      else
        {
         if(lg_n == 3) { lg_k[0] = lg_k[1]; lg_p[0] = lg_p[1]; lg_k[1] = lg_k[2]; lg_p[1] = lg_p[2]; lg_n = 2; }
         lg_k[lg_n] = k; lg_p[lg_n] = p; lg_n++;
        }
      if(lg_n < 3) continue;
      int d = k == -1 ? 1 : -1;                                     // new low -> buy, new high -> sell
      if((p - lg_p[0]) * d > 0) LegTry(t, d, p);                     // higher low / lower high
     }
  }

//+------------------------------------------------------------------+
//| v1.25 M5 engines (own magic, not in the day rule)                 |
//| M5 bars are built from the M1 bars; a bar is known at its 4th    |
//| minute (as research/m5_rsi_reentry.py).                          |
//| 3-GREEN (research/m5_three.py, magic +2): M5 RSI 14 falls to 30, |
//|   then 3 green rising M5 candles closing above the M5 SMA 10     |
//|   (within 8 h), M1 RSI reaches 68, price breaks the pattern low  |
//|   (sweep; within 24 h) -> G-H-I on M1, buy stop at H, stop $1    |
//|   below G (min $5), target 5R; 1 re-entry after a stop (5R).     |
//|   Setups may overlap. Backtest 0.01: 2026 +$1,298, 2025 +$700.   |
//| CHAIN (research/m5_chain.py, magic +3): M5 RSI crosses 32 ->     |
//|   G-H-I within 8 h, stop cap $15, target 3R; after a stop up to  |
//|   3 re-entries (new G-H-I within 8 h, cap $15, target 8R). One    |
//|   chain at a time. Backtest 0.01: 2026 +$1,198, 2025 +$225.      |
//| Sells mirror everything. Needs an MT5 test.                      |
//+------------------------------------------------------------------+
#define CAP5   4096
#define I5(i)  ((i) & (CAP5 - 1))
double M5O[CAP5], M5H[CAP5], M5L[CAP5], M5C[CAP5], M5R[CAP5], M5M[CAP5]; datetime M5T[CAP5];
int    M5N = 0;
datetime m5_blk = 0; bool m5_open = false; double m5o, m5h, m5l, m5c;
double m5_au = 0, m5_ad = 0, m5_sum = 0;
bool   m5_new = false;                      // a new M5 bar was finished on this M1 bar
void M5Close()
  {
   int k = M5N, x = I5(k);
   M5O[x] = m5o; M5H[x] = m5h; M5L[x] = m5l; M5C[x] = m5c; M5T[x] = m5_blk;
   if(k == 0) M5R[x] = 50;
   else
     {
      double d = m5c - M5C[I5(k - 1)], up = d > 0 ? d : 0, dn = d < 0 ? -d : 0;
      if(k <= 14) { m5_au += up; m5_ad += dn; M5R[x] = 50; if(k == 14) { m5_au /= 14.0; m5_ad /= 14.0; } }
      else
        {
         m5_au = (m5_au * 13.0 + up) / 14.0; m5_ad = (m5_ad * 13.0 + dn) / 14.0;
         M5R[x] = m5_ad == 0 ? 100.0 : 100.0 - 100.0 / (1.0 + m5_au / m5_ad);
        }
     }
   m5_sum += m5c; if(k >= 10) m5_sum -= M5C[I5(k - 10)];
   M5M[x] = k >= 9 ? m5_sum / 10.0 : EMPTY_VALUE;
   M5N++; m5_open = false; m5_new = true;
  }
void M5Step(int t)
  {
   m5_new = false;
   datetime blk = (datetime)(((long)Tt(t) / 300) * 300);
   if(m5_open && blk != m5_blk) M5Close();                         // block ended without its 4th minute
   if(!m5_open) { m5_open = true; m5_blk = blk; m5o = Oo(t); m5h = Hh(t); m5l = Ll(t); m5c = Cc(t); }
   else { m5h = MathMax(m5h, Hh(t)); m5l = MathMin(m5l, Ll(t)); m5c = Cc(t); }
   if(Tt(t) - blk >= 240) M5Close();
  }
// 3 green rising M5 candles closing above SMA 10 completed at M5 bar k (mirror for sells); Z = pattern low (high)
bool Green3(int k, int d, double &Z)
  {
   if(k < 12) return false;
   double ma = M5M[I5(k)]; if(ma == EMPTY_VALUE) return false;
   for(int i = k - 2; i <= k; i++)
     {
      double o = M5O[I5(i)], c = M5C[I5(i)], m = M5M[I5(i)];
      if(m == EMPTY_VALUE) return false;
      if(d == 1 && !(c > o && c > m)) return false;
      if(d == -1 && !(c < o && c < m)) return false;
     }
   double c0 = M5C[I5(k - 2)], c1 = M5C[I5(k - 1)], c2 = M5C[I5(k)];
   if(d == 1 && !(c1 > c0 && c2 > c1)) return false;
   if(d == -1 && !(c1 < c0 && c2 < c1)) return false;
   Z = d == 1 ? MathMin(M5L[I5(k)], MathMin(M5L[I5(k - 1)], M5L[I5(k - 2)])) : MathMax(M5H[I5(k)], MathMax(M5H[I5(k - 1)], M5H[I5(k - 2)]));
   return true;
  }
bool FilterOk(int t, int d)                 // the bot's filters, as for the other trades (next bar's hour)
  {
   double r = Rr(t);
   if(d == 1 && r < 50) return false;
   if(d == -1 && r > 50) return false;
   MqlDateTime dt; TimeToStruct(RefTime(Tt(t) + 60), dt);
   if(dt.hour == 15 || dt.hour == 23) return false;
   if(InpQuality && dt.hour >= 8 && dt.hour <= 13) return false;
   double rr = RangeRatio(t);
   if(rr != EMPTY_VALUE && rr < 0.6) return false;
   double ad = ADXB[IX(t)];
   if(ad != EMPTY_VALUE && ad > 25 && ad <= 35) return false;
   return true;
  }
struct Trk5
  {
   int    eng, d, st;                       // eng 2 = 3-green, 3 = chain; st 0 pattern, 1 sweep, 2 G-H-I, 3 trade, 9 done
   int    j5, s1, e1; double Z; bool hot;
   int    end; bool hasG, hasH, I; double G, H; int Gi;
   double cap, rr; int re;
   bool   armed; double lvl; bool placed; ulong ticket;
  };
Trk5   g5[];
CTrade g3Trade, chTrade;
double m5_prevR = EMPTY_VALUE;
bool   Live1(int t) { return Tt(t) >= iTime(_Symbol, PERIOD_M1, 1); }   // the bar that just closed
bool   EngOn(int eng)
  {
   if(!g_live || !InpTrade || g_dayStop || g_hardStop) return false;
   if(InpLadderB && InpLadder && InpAccount != CFX_PROP)          // ladder B: 3-green + chain from $250
      return (eng == 2 ? InpG3 : InpChain) && AccountInfoDouble(ACCOUNT_BALANCE) >= 250;
   return eng == 2 ? (InpG3 && Stage() >= 3) : (InpChain && Stage() >= 4);
  }
void StartGhi(Trk5 &x, int from, int len, double cap, double rr)
  { x.st = 2; x.end = from + len; x.hasG = false; x.hasH = false; x.I = false; x.cap = cap; x.rr = rr; x.armed = false; x.placed = false; x.ticket = 0; }
bool PosOf(ulong ticket)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     { ulong tk = PositionGetTicket(i); if((ulong)PositionGetInteger(POSITION_IDENTIFIER) == ticket) return true; }
   return false;
  }
// 1 = closed (pnl set), 0 = still open, -1 = never filled
int Outcome(ulong ticket, double &pnl)
  {
   pnl = 0;
   if(PosOf(ticket)) return 0;
   if(!HistorySelectByPosition((long)ticket)) return -1;
   bool in = false, out = false;
   for(int i = 0; i < HistoryDealsTotal(); i++)
     {
      ulong tk = HistoryDealGetTicket(i);
      long en = HistoryDealGetInteger(tk, DEAL_ENTRY);
      if(en == DEAL_ENTRY_IN) in = true;
      if(en == DEAL_ENTRY_OUT || en == DEAL_ENTRY_OUT_BY) out = true;
      pnl += HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) + HistoryDealGetDouble(tk, DEAL_COMMISSION);
     }
   return out ? 1 : (in ? 0 : -1);
  }
void Unplace(Trk5 &x)
  {
   if(x.placed && x.ticket > 0 && OrderSelect(x.ticket)) { CTrade *tr = x.eng == 2 ? GetPointer(g3Trade) : GetPointer(chTrade); tr.OrderDelete(x.ticket); }
   x.placed = false; x.ticket = 0;
  }
bool SameLevelTaken(int me, int eng, int d, double lvl)   // one trade per entry (backtest: one per entry bar)
  {
   for(int i = 0; i < ArraySize(g5); i++)
      if(i != me && g5[i].eng == eng && g5[i].d == d && g5[i].placed && MathAbs(g5[i].lvl - lvl) < 0.05) return true;
   return false;
  }
// one bar of G-H-I (research/m5_chain.find_entry) + order upkeep. Returns false when the tracker ends.
bool GhiBar(int me, Trk5 &x, int t)
  {
   int d = x.d;
   if(x.placed && x.ticket > 0 && !OrderSelect(x.ticket))            // our stop order is gone: filled?
     {
      double pnl; int oc = Outcome(x.ticket, pnl);
      if(oc >= 0) { x.st = 3; x.placed = false; return true; }
      x.placed = false; x.ticket = 0;
     }
   if(x.armed && !x.placed && ((d == 1 && Hh(t) > x.lvl) || (d == -1 && Ll(t) < x.lvl))) return false;   // broke without us: setup over
   double ext = d == 1 ? Ll(t) : Hh(t);
   if(!x.hasG || (d == 1 && ext < x.G) || (d == -1 && ext > x.G)) { x.G = ext; x.Gi = t; x.hasG = true; x.hasH = false; x.I = false; }
   int p = t - 3;
   if(p > x.Gi && p >= 3)
     {
      bool ph = true, pl = true;
      for(int j = p - 3; j <= p + 3; j++) { if(Hh(j) > Hh(p)) ph = false; if(Ll(j) < Ll(p)) pl = false; }
      bool top = d == 1 ? ph : pl, bot = d == 1 ? pl : ph;
      double tp_ = d == 1 ? Hh(p) : Ll(p), bp_ = d == 1 ? Ll(p) : Hh(p);
      if(top) { x.H = tp_; x.hasH = true; x.I = false; }
      if(bot && x.hasH && ((d == 1 && bp_ > x.G) || (d == -1 && bp_ < x.G))) x.I = true;
     }
   if(t >= x.end) { Unplace(x); return false; }
   x.armed = x.hasH && x.I;
   if(!x.armed) { Unplace(x); return true; }
   x.lvl = x.H;
   if(!Live1(t) || !EngOn(x.eng)) { Unplace(x); return true; }
   double spr = SymbolInfoDouble(_Symbol, SYMBOL_ASK) - SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double entry = x.H + (d == 1 ? spr : 0);
   double risk = MathMax(MathAbs(entry - x.G) + 1.0, RISK_MIN);
   if((x.cap > 0 && risk > x.cap) || !FilterOk(t, d) || SameLevelTaken(me, x.eng, d, x.lvl)) { Unplace(x); return true; }
   int dg = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   double sl = NormalizeDouble(entry - d * risk, dg), tp = NormalizeDouble(entry + d * x.rr * risk, dg), px = NormalizeDouble(entry, dg);
   CTrade *tr = x.eng == 2 ? GetPointer(g3Trade) : GetPointer(chTrade);
   string tag = x.eng == 2 ? "CFX G3" : "CFX CH";
   double lot = LotNow();
   double now = d == 1 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   if((now - px) * d >= 0)                                            // already past the level: market if close enough
     {
      Unplace(x);
      if((now - px) * d > MKT_MAX_SLIP * risk || !MarginOk(d, lot, now)) return true;
      sl = NormalizeDouble(now - d * risk, dg); tp = NormalizeDouble(now + d * x.rr * risk, dg);
      bool ok = d == 1 ? tr.Buy(lot, _Symbol, 0, sl, tp, tag) : tr.Sell(lot, _Symbol, 0, sl, tp, tag);
      if(ok) { x.ticket = tr.ResultOrder(); x.placed = false; x.st = 3; }
      if(InpLog) PrintFormat("%s %s market lot %.2f stop $%.1f target %.0fR %s", tag, d == 1 ? "BUY" : "SELL", lot, risk, x.rr, ok ? "sent" : "FAILED");
      return true;
     }
   double minD = MathMax(SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL), SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL)) * _Point;
   if((px - now) * d < minD) return true;                            // v1.28: too close for this broker: keep / wait a bar
   if(x.placed && OrderSelect(x.ticket))
     {
      if(MathAbs(OrderGetDouble(ORDER_PRICE_OPEN) - px) > _Point || MathAbs(OrderGetDouble(ORDER_SL) - sl) > _Point || MathAbs(OrderGetDouble(ORDER_TP) - tp) > _Point)
         tr.OrderModify(x.ticket, px, sl, tp, ORDER_TIME_GTC, 0);
      return true;
     }
   if(!MarginOk(d, lot, px)) return true;
   bool ok = d == 1 ? tr.BuyStop(lot, px, _Symbol, sl, tp, ORDER_TIME_GTC, 0, tag) : tr.SellStop(lot, px, _Symbol, sl, tp, ORDER_TIME_GTC, 0, tag);
   if(ok) { x.ticket = tr.ResultOrder(); x.placed = true; }
   if(InpLog) PrintFormat("%s %s stop at %.2f lot %.2f stop $%.1f target %.0fR %s", tag, d == 1 ? "BUY" : "SELL", px, lot, risk, x.rr, ok ? "placed" : "FAILED");
   return true;
  }
bool ChainBusy()
  {
   for(int i = 0; i < ArraySize(g5); i++) if(g5[i].eng == 3 && g5[i].st == 3) return true;
   return false;
  }
void EnginesStep(int t)
  {
   M5Step(t);
   if(!g_live) { if(m5_new && M5N > 0) m5_prevR = M5R[I5(M5N - 1)]; return; }
   // new events from a freshly finished M5 bar
   if(m5_new && M5N > 1)
     {
      int k = M5N - 1; double r = M5R[I5(k)], pr = m5_prevR == EMPTY_VALUE ? M5R[I5(k - 1)] : m5_prevR;
      for(int d = 1; d >= -1; d -= 2)
        {
         if(InpG3 && ((d == 1 && r <= 30 && pr > 30) || (d == -1 && r >= 70 && pr < 70)))
           { Trk5 x; ZeroMemory(x); x.eng = 2; x.d = d; x.st = 0; x.j5 = k; int n = ArraySize(g5); ArrayResize(g5, n + 1, 50); g5[n] = x; }
         if(InpChain && !ChainBusy() && ((d == 1 && r <= 32 && pr > 32) || (d == -1 && r >= 68 && pr < 68)))
           { Trk5 x; ZeroMemory(x); x.eng = 3; x.d = d; x.re = 0; StartGhi(x, t, 480, 15, 3); x.st = 2; int n = ArraySize(g5); ArrayResize(g5, n + 1, 50); g5[n] = x; }
        }
      m5_prevR = r;
     }
   for(int i = 0; i < ArraySize(g5); i++)
     {
      int d = g5[i].d;
      if(g5[i].st == 0)
        {
         if(!m5_new) continue;
         int k = M5N - 1; double Z;
         if(k > g5[i].j5 + 96) { g5[i].st = 9; continue; }
         if(k > g5[i].j5 && Green3(k, d, Z)) { g5[i].st = 1; g5[i].Z = Z; g5[i].s1 = t + 1; g5[i].e1 = t + 1 + 1440; g5[i].hot = false; }
         continue;
        }
      if(g5[i].st == 1)
        {
         if(t < g5[i].s1) continue;
         if(t >= g5[i].e1) { g5[i].st = 9; continue; }
         if((d == 1 && Ll(t) < g5[i].Z) || (d == -1 && Hh(t) > g5[i].Z))
           {
            if(!g5[i].hot) { g5[i].st = 9; continue; }
            StartGhi(g5[i], t, 480, 0, 5); g5[i].re = 0;              // sweep: G-H-I from this bar, no stop cap, 5R
           }
         else
           {
            if((d == 1 && Rr(t) >= 68) || (d == -1 && Rr(t) <= 32)) g5[i].hot = true;
            continue;
           }
        }
      if(g5[i].st == 2)
        {
         if(!GhiBar(i, g5[i], t)) { g5[i].st = 9; continue; }
         if(g5[i].st == 3 && g5[i].eng == 3)                          // a chain trade filled: drop the other chain searches
            for(int j = 0; j < ArraySize(g5); j++) if(j != i && g5[j].eng == 3 && g5[j].st == 2) { Unplace(g5[j]); g5[j].st = 9; }
         continue;
        }
      if(g5[i].st == 3)
        {
         double pnl; int oc = Outcome(g5[i].ticket, pnl);
         if(oc == 0) continue;
         if(oc < 0 || pnl >= 0) { g5[i].st = 9; continue; }
         int reMax = g5[i].eng == 2 ? 1 : 3;
         if(g5[i].re >= reMax) { g5[i].st = 9; continue; }
         g5[i].re++;
         if(g5[i].eng == 2) StartGhi(g5[i], t + 1, 480, 0, 5); else StartGhi(g5[i], t + 1, 480, 15, 8);
         if(InpLog) PrintFormat("%s stopped: re-entry %d of %d armed", g5[i].eng == 2 ? "CFX G3" : "CFX CH", g5[i].re, reMax);
        }
     }
   int w = 0;
   for(int i = 0; i < ArraySize(g5); i++) if(g5[i].st != 9) g5[w++] = g5[i];
   ArrayResize(g5, w, 50);
  }

//+------------------------------------------------------------------+
//| v1.32 M5 STRUCTURE (research/owner_af_buyE.py entries_piv, owner  |
//| charts 2-3 Dec 2026), magic +5, from ANY balance, no day rule,    |
//| no other filters. M5 pivot high (3 bars each side) with M5 RSI   |
//| >= 68 in its last 4 bars that is HIGHER than the last M5 pivot   |
//| high; pull back with any RSI; BUY when price is back at that     |
//| high (buy stop at it). Stop $1 under the pull back low (max $20),|
//| no target: from +$40 the stop goes to break-even and trails $40. |
//| One trade at a time; a setup lives 8 h. Sell = mirror (RSI <= 32,|
//| lower low). Backtest 0.01: 2026 +$2,037 (517 trades, 32% win).   |
//+------------------------------------------------------------------+
#define MS_PIV   3
#define MS_CAP   20.0
#define MS_TRAIL 40.0
struct MsSet { int d; double lvl, f; datetime end; bool placed; ulong ticket; };
MsSet  ms[];
double ms_last[2]; bool ms_has[2] = {false, false};
CTrade msTrade;
long   ms_pos = -1; double ms_best = 0;
bool MsBusy() { return LegOpen(InpMagic + 5); }
bool MsOn()   { return InpM5S && g_live && InpTrade && !g_dayStop && !g_hardStop; }
void MsUnplace(MsSet &z)
  {
   if(z.placed && z.ticket > 0 && OrderSelect(z.ticket)) msTrade.OrderDelete(z.ticket);
   z.placed = false; z.ticket = 0;
  }
void MsNewBar5()                              // an M5 bar was finished: is bar k-3 a pivot that makes a setup?
  {
   int k = M5N - 1, i = k - MS_PIV;
   if(i < 20) return;
   for(int d = 1; d >= -1; d -= 2)
     {
      double x = d == 1 ? M5H[I5(i)] : M5L[I5(i)];
      bool piv = true;
      for(int j = i - MS_PIV; j <= i + MS_PIV; j++)
        { double y = d == 1 ? M5H[I5(j)] : M5L[I5(j)]; if((d == 1 && y > x) || (d == -1 && y < x)) { piv = false; break; } }
      if(!piv) continue;
      int s = d == 1 ? 0 : 1;
      bool had = ms_has[s]; double prev = ms_last[s]; ms_has[s] = true; ms_last[s] = x;
      double rx = d == 1 ? -1.0 : 101.0;
      for(int j = i - MS_PIV; j <= i; j++) rx = d == 1 ? MathMax(rx, M5R[I5(j)]) : MathMin(rx, M5R[I5(j)]);
      if((d == 1 && rx < 68) || (d == -1 && rx > 32)) continue;
      if(!had || (x - prev) * d <= 0) continue;                    // must be a higher high (lower low)
      MsSet z; ZeroMemory(z); z.d = d; z.lvl = x; z.end = M5T[I5(i)] + 8 * 3600; z.placed = false; z.ticket = 0;
      z.f = M5L[I5(i + 1)]; if(d == -1) z.f = M5H[I5(i + 1)];
      for(int j = i + 2; j <= k; j++) z.f = d == 1 ? MathMin(z.f, M5L[I5(j)]) : MathMax(z.f, M5H[I5(j)]);
      int n = ArraySize(ms); ArrayResize(ms, n + 1, 20); ms[n] = z;
      if(InpLog && g_live) PrintFormat("CFX MS setup %s at %.2f (pull back %.2f)", d == 1 ? "BUY" : "SELL", x, z.f);
     }
  }
void MsPlace(MsSet &z, bool &busy)
  {
   int d = z.d, dg = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   double stp = d == 1 ? z.f - 1.0 : z.f + 1.0;
   if(MathAbs(z.lvl - stp) > MS_CAP) stp = z.lvl - d * MS_CAP;
   double lot = LotNow();
   double now = d == 1 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   if((now - z.lvl) * d >= 0)                                       // already at / past the high: market (as the backtest)
     {
      MsUnplace(z); z.end = 0;                                      // setup used
      if(MathAbs(now - stp) > MS_CAP) stp = now - d * MS_CAP;
      if((now - stp) * d <= 0 || !MarginOk(d, lot, now)) return;
      bool ok = d == 1 ? msTrade.Buy(lot, _Symbol, 0, NormalizeDouble(stp, dg), 0, "CFX MS") : msTrade.Sell(lot, _Symbol, 0, NormalizeDouble(stp, dg), 0, "CFX MS");
      if(ok) busy = true;
      if(InpLog) PrintFormat("CFX MS %s market lot %.2f stop %.2f %s", d == 1 ? "BUY" : "SELL", lot, stp, ok ? "sent" : "FAILED");
      return;
     }
   double px = NormalizeDouble(z.lvl, dg), sl = NormalizeDouble(stp, dg);
   double minD = MathMax(SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL), SymbolInfoInteger(_Symbol, SYMBOL_TRADE_FREEZE_LEVEL)) * _Point;
   if((px - now) * d < minD) return;                                // too close for this broker: wait a bar
   if(z.placed && OrderSelect(z.ticket))
     {
      if(MathAbs(OrderGetDouble(ORDER_SL) - sl) > _Point) msTrade.OrderModify(z.ticket, px, sl, 0, ORDER_TIME_GTC, 0);
      return;
     }
   if(!MarginOk(d, lot, px)) return;
   bool ok = d == 1 ? msTrade.BuyStop(lot, px, _Symbol, sl, 0, ORDER_TIME_GTC, 0, "CFX MS") : msTrade.SellStop(lot, px, _Symbol, sl, 0, ORDER_TIME_GTC, 0, "CFX MS");
   if(ok) { z.ticket = msTrade.ResultOrder(); z.placed = true; }
   if(InpLog) PrintFormat("CFX MS %s stop at %.2f lot %.2f stop %.2f %s", d == 1 ? "BUY" : "SELL", px, lot, sl, ok ? "placed" : "FAILED");
  }
void MsStep(int t)
  {
   if(!InpM5S) return;
   int w = 0;
   for(int q = 0; q < ArraySize(ms); q++)                           // this M1 bar against the waiting setups
     {
      int d = ms[q].d;
      bool touch = d == 1 ? Hh(t) + Sp(t) >= ms[q].lvl : Ll(t) <= ms[q].lvl;
      if(touch || Tt(t) >= ms[q].end) { MsUnplace(ms[q]); continue; }   // touched (taken or skipped while busy) / too old
      ms[q].f = d == 1 ? MathMin(ms[q].f, Ll(t)) : MathMax(ms[q].f, Hh(t));
      ms[w++] = ms[q];
     }
   ArrayResize(ms, w, 20);
   if(m5_new) MsNewBar5();
   if(!g_live || !Live1(t)) return;
   bool busy = MsBusy();
   for(int q = 0; q < ArraySize(ms); q++)
     {
      if(busy || !MsOn()) { MsUnplace(ms[q]); continue; }
      MsPlace(ms[q], busy);
     }
  }
void MsTrail()                                                      // on every tick: break-even + trail $40 from +$40
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) != InpMagic + 5 || PositionGetString(POSITION_SYMBOL) != _Symbol) continue;
      // one at a time: drop any other M5 structure pending order
      for(int q = 0; q < ArraySize(ms); q++) MsUnplace(ms[q]);
      int d = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
      double e = PositionGetDouble(POSITION_PRICE_OPEN), sl = PositionGetDouble(POSITION_SL), tp = PositionGetDouble(POSITION_TP);
      long id = PositionGetInteger(POSITION_IDENTIFIER);
      if(id != ms_pos)                                              // new (or after a restart): best price since the open
        {
         ms_pos = id; ms_best = e;
         datetime ot = (datetime)PositionGetInteger(POSITION_TIME);
         int n = Bars(_Symbol, PERIOD_M1, ot, TimeCurrent());
         if(n > 1)
           {
            if(d == 1) ms_best = MathMax(e, iHigh(_Symbol, PERIOD_M1, iHighest(_Symbol, PERIOD_M1, MODE_HIGH, n - 1, 1)));
            else ms_best = MathMin(e, iLow(_Symbol, PERIOD_M1, iLowest(_Symbol, PERIOD_M1, MODE_LOW, n - 1, 1)) + (SymbolInfoDouble(_Symbol, SYMBOL_ASK) - SymbolInfoDouble(_Symbol, SYMBOL_BID)));
           }
        }
      double px = d == 1 ? SymbolInfoDouble(_Symbol, SYMBOL_BID) : SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      ms_best = d == 1 ? MathMax(ms_best, px) : MathMin(ms_best, px);
      if((ms_best - e) * d < MS_TRAIL) continue;
      double nsl = d == 1 ? MathMax(e, ms_best - MS_TRAIL) : MathMin(e, ms_best + MS_TRAIL);
      nsl = NormalizeDouble(nsl, (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS));
      double minD = SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) * _Point;
      if((sl == 0 || (nsl - sl) * d > _Point) && (px - nsl) * d > minD) msTrade.PositionModify(tk, nsl, tp);
     }
  }

void ProcessBar(int t)
  {
   UpdIndicators(t);
   engA.Step(t);
   engB.Step(t);
   AddPivot5(t);
   Pivots3(t);
   LegStep(t);
   EnginesStep(t);
   MsStep(t);
   // main
   MainSignal sig; MainTriggers(t, sig);
   nNewA = 0;
   for(int i = 0; i < engA.nout; i++) MainSwing(t, engA.out[i]);
   Swing bsw[]; ArrayResize(bsw, engB.nout);
   for(int i = 0; i < engB.nout; i++) bsw[i] = engB.out[i];
   MainStep(t, sig, bsw, engB.nout);
   // zones
   for(int i = 0; i < ArraySize(zones); i++) ZoneStep(zones[i], t);
   // 3-micro waits (checked before new waits from this bar are added... they need a later bar anyway)
   int w = 0;
   for(int i = 0; i < ArraySize(m3w); i++)
     {
      bool keepw = true;
      if(t > m3w[i].from && t < m3w[i].until)
        {
         int d = m3w[i].d;
         if(Micro3(t, d))
           {
            keepw = false;
            if(Keep(t, d))
              {
               double entry = Cc(t) + (d == 1 ? Sp(t) : 0);
               double ext = d == 1 ? Ll(m3w[i].from) : Hh(m3w[i].from);
               for(int j = m3w[i].from; j <= t; j++) ext = d == 1 ? MathMin(ext, Ll(j)) : MathMax(ext, Hh(j));
               double risk = MathMax(MathAbs(entry - ext) + 1.0, RISK_MIN);
               if(g_live) QueueMarket(d, m3w[i].type, risk, t, "CFX 3M");
              }
           }
        }
      else if(t >= m3w[i].until) keepw = false;
      if(keepw) m3w[w++] = m3w[i];
     }
   ArrayResize(m3w, w, 100);
   // new structures from this bar
   for(int i = 0; i < nNewA; i++) AddZones(newA[i]);
   // drop finished zones
   int zw = 0;
   for(int i = 0; i < ArraySize(zones); i++)
     {
      if(ZoneDead(zones[i])) { delete zones[i]; continue; }
      zones[zw++] = zones[i];
     }
   ArrayResize(zones, zw, 100);
  }

//+------------------------------------------------------------------+
//| account modes, lots, protection                                  |
//+------------------------------------------------------------------+
int    g_mask = T_ALL;
// trade types each version uses (research/onhold_exact.py: Robust = main + E-A zone + MZ + DB + 3m after MZ and DB)
int VMask()
  {
   if(InpVersion == CFX_V_CHOSEN)    return T_ALL & ~(T_DB | T_M3DB | T_M3MZ);
   if(InpVersion == CFX_V_BOTH)      return T_ALL & ~T_M3MZ;
   if(InpVersion == CFX_V_BOTH_NOFE) return T_ALL & ~(T_ZFE | T_ZFERE | T_M3FE | T_M3MZ);
   int robust = T_MAIN | T_MAINRE | T_ZEA | T_ZEARE | T_MZ | T_DB | T_M3DB | T_M3MZ;
   if(InpVersion == CFX_V_ROBUST_PLUS) return robust | T_M3C;   // research/more_opps.py: + in 2026 and 2025
   return robust;
  }
int    g_maxOpen = 999;
double g_cap = 1e9;
bool   g_dedupe = false;
string g_modeName = "";
int    g_day = -1;
double g_dayStartEquity = 0;

void SetMode()
  {
   double bal = AccountInfoDouble(ACCOUNT_BALANCE);
   g_mask = T_ALL & VMask(); g_maxOpen = 999; g_cap = 1e9; g_dedupe = false; g_modeName = "full";
   if(InpAccount == CFX_PROP || InpLotPer > 0) return;   // v1.18: the 0.01-per-$X plan trades the full version at any size
   if(bal < 200)       { g_mask = VMask() & (T_C | T_M3C | T_MZ); g_maxOpen = 1; g_cap = 10; g_modeName = "$100 mode"; }
   else if(bal < 400)  { g_mask = VMask() & (T_C | T_M3C | T_MZ | T_FLIP); g_maxOpen = 1; g_cap = 15; g_modeName = "$200 mode"; }
   else if(bal < 1000) { g_mask = VMask() & (T_C | T_FLIP); g_dedupe = true; g_modeName = "$400 mode"; }
  }

int LossesInARow()
  {
   if(!HistorySelect(TimeCurrent() - 90 * 86400, TimeCurrent())) return 0;
   int n = 0;
   for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
     {
      ulong tk = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(tk, DEAL_MAGIC) != InpMagic) continue;
      if(HistoryDealGetString(tk, DEAL_SYMBOL) != _Symbol) continue;
      if(HistoryDealGetInteger(tk, DEAL_ENTRY) != DEAL_ENTRY_OUT) continue;
      double p = HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) + HistoryDealGetDouble(tk, DEAL_COMMISSION);
      if(p < 0) n++; else break;
     }
   return n;
  }

double NormLot(double lot)
  {
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double mn = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double mx = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   lot = MathFloor(lot / step + 1e-9) * step;
   lot = MathMax(mn, MathMin(mx, lot));
   return NormalizeDouble(lot, 2);
  }

double LotUnits(double bal)
  {
   double u;
   if(bal <= 10000) u = MathFloor(bal / 2000.0);
   else if(bal <= 50000) u = 5 + MathFloor((bal - 10000) / 4000.0);
   else u = 15 + MathFloor((bal - 50000) / 8000.0);
   return MathMax(1.0, u);
  }

#define SAFE_PER_001 640.0          // v1.24 safe balance per 0.01 lot (EA v1.23 engines: biggest drop ~$426 x 1.5)
double LotNow()
  {
   if(InpFixedLot > 0) return NormLot(InpFixedLot);
   if(InpAccount == CFX_PROP)   // funded: constant lot = 0.01 per InpLotPer of InpPropShare % of the start (never grows)
     {                         // v1.30: owner lot plan on the tradable balance (InpPropShare % of the start), constant
      double k = MathFloor(InpPropStart * InpPropShare / 100.0 / (InpLotPer > 0 ? InpLotPer : 500.0) + 1e-9);
      if(InpLotLinear) return NormLot(MathMax(1.0, k) * 0.01);       // v1.35: 0.01 per InpLotPer of the share (100k: 10% -> 0.10, 5% -> 0.05)
      return NormLot((k < 1 ? 1.0 : (k < 3 ? 2.0 : k)) * 0.01);
     }
   double bal = AccountInfoDouble(ACCOUNT_BALANCE);
   // v1.24 owner plan (InpLotPer 500): 0.01 below $500, 0.02 from $500 up to $1,499, 0.03 at $1,500, +0.01 per $500
   double k = InpLotPer > 0 ? MathFloor(bal / InpLotPer + 1e-9) : 0;
   double units = InpLotPer > 0 ? (k < 1 ? 1.0 : (k < 3 ? 2.0 : k)) : LotUnits(bal);
   if(InpLotLinear && InpLotPer > 0) units = MathMax(1.0, k);      // owner 7 Dec: $1,000 0.01, $2,000 0.02, $6,000 0.06 ... no cap
   if(LOT_HALF_AFTER > 0 && LossesInARow() >= LOT_HALF_AFTER) units = MathMax(1.0, MathFloor(units / 2));
   if(InpSafeLot) units = MathMin(units, MathMax(1.0, MathFloor(bal / SAFE_PER_001 + 1e-9)));
   return NormLot(units * 0.01);
  }

int CountOpen()
  {
   int n = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) == InpMagic && PositionGetString(POSITION_SYMBOL) == _Symbol) n++;
     }
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      ulong tk = OrderGetTicket(i);
      if(OrderGetInteger(ORDER_MAGIC) == InpMagic && OrderGetString(ORDER_SYMBOL) == _Symbol) n++;
     }
   return n;
  }

bool MarginOk(int d, double lot, double price)
  {
   double m = 0;
   if(!OrderCalcMargin(d == 1 ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, _Symbol, lot, price, m)) return false;
   return m <= AccountInfoDouble(ACCOUNT_MARGIN_FREE);
  }

void DeleteAllPendings();
void CloseAll(string why)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      long mg = PositionGetInteger(POSITION_MAGIC);
      if(mg >= InpMagic && mg <= InpMagic + 5 && PositionGetString(POSITION_SYMBOL) == _Symbol) trade.PositionClose(tk);
     }
   DeleteAllPendings();
   Print("CFX: closed everything - ", why);
  }

int OursOpen()
  {
   int n = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i); long mg = PositionGetInteger(POSITION_MAGIC);
      if(mg >= InpMagic && mg <= InpMagic + 5 && PositionGetString(POSITION_SYMBOL) == _Symbol) n++;
     }
   return n;
  }
// v1.32: the day start equity is saved in the terminal (survives an EA / MT5 restart during the day), and the
// day / max stop keep closing on every tick until no trade of ours is left (a close can fail on a fast move).
void Protect()
  {
   if(InpAccount != CFX_PROP) return;
   MqlDateTime dt; TimeToStruct(TimeCurrent(), dt);
   double eq = AccountInfoDouble(ACCOUNT_EQUITY);
   if(dt.day_of_year != g_day)
     {
      g_day = dt.day_of_year; g_dayStop = false;
      string gd = StringFormat("CFX_%I64d_%I64d_day", AccountInfoInteger(ACCOUNT_LOGIN), InpMagic), ge = StringFormat("CFX_%I64d_%I64d_dse", AccountInfoInteger(ACCOUNT_LOGIN), InpMagic);
      double stamp = dt.year * 1000 + dt.day_of_year;
      if(GlobalVariableCheck(gd) && GlobalVariableGet(gd) == stamp && GlobalVariableCheck(ge)) g_dayStartEquity = GlobalVariableGet(ge);
      else { g_dayStartEquity = MathMax(eq, AccountInfoDouble(ACCOUNT_BALANCE)); GlobalVariableSet(gd, stamp); GlobalVariableSet(ge, g_dayStartEquity); }
     }
   if(!g_hardStop && eq <= InpPropStart * (1.0 - InpPropMaxStop / 100.0))
     { g_hardStop = true; CloseAll("prop max drawdown stop reached"); }
   if(!g_dayStop && eq <= g_dayStartEquity - InpPropStart * InpPropDailyStop / 100.0)
     { g_dayStop = true; CloseAll("prop daily loss stop reached"); }
   if((g_dayStop || g_hardStop) && OursOpen() > 0) CloseAll("prop stop: closing what is still open");
  }

// v1.18 day rule (research/day_stop.py): stop opening trades for the day when today's closed profit reaches
// InpDayTarget x (day-start lot / 0.01), or when it is back to $0 after being red. Open trades keep running.
bool   g_dayDone = false, g_dayNeg = false;
int    g_ruleDay = -1;
double g_dayUnits = 1;
double TodayClosed()
  {
   datetime now = TimeCurrent(), ref = RefTime(now);
   MqlDateTime dt; TimeToStruct(ref, dt); dt.hour = 0; dt.min = 0; dt.sec = 0;
   datetime d0 = now - (ref - StructToTime(dt));          // HF midnight on the broker clock
   if(!HistorySelect(d0, TimeCurrent() + 60)) return 0;
   double p = 0;
   for(int i = HistoryDealsTotal() - 1; i >= 0; i--)
     {
      ulong tk = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(tk, DEAL_MAGIC) != InpMagic || HistoryDealGetString(tk, DEAL_SYMBOL) != _Symbol) continue;
      p += HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) + HistoryDealGetDouble(tk, DEAL_COMMISSION);
     }
   return p;
  }
double LotNow();
void DayRule()
  {
   if(!InpDayRule) { g_dayDone = false; return; }
   MqlDateTime dt; TimeToStruct(RefTime(TimeCurrent()), dt);
   if(dt.day_of_year != g_ruleDay)
     { g_ruleDay = dt.day_of_year; g_dayDone = false; g_dayNeg = false; g_dayUnits = MathMax(1.0, MathRound(LotNow() / 0.01)); }
   if(g_dayDone) return;
   double c = TodayClosed();
   if(c < 0) g_dayNeg = true;
   if(c >= InpDayTarget * g_dayUnits || (g_dayNeg && c >= 0))
     {
      g_dayDone = true;
      if(InpLog) PrintFormat("CFX day rule: today's closed profit %.2f -> no new trades until midnight", c);
     }
  }

bool CanTrade() { return InpTrade && g_live && !g_dayStop && !g_hardStop && !g_dayDone && Stage() >= 1; }   // v1.25: Robust+ from $200

//+------------------------------------------------------------------+
//| orders                                                            |
//+------------------------------------------------------------------+
struct Want { string key; int d; int type; double price, sl, tp, risk; datetime armed; };
string   fill_key[];
datetime fill_time[];
void RegisterFill(string key, datetime t)
  {
   int n = ArraySize(fill_key);
   for(int i = 0; i < n; i++) if(fill_key[i] == key) { fill_time[i] = t; return; }
   ArrayResize(fill_key, n + 1, 100); ArrayResize(fill_time, n + 1, 100); fill_key[n] = key; fill_time[n] = t;
  }
// a setup that already got a real fill since it was armed must not be placed again
bool FilledSince(string key, datetime armed)
  {
   for(int i = 0; i < ArraySize(fill_key); i++) if(fill_key[i] == key) return fill_time[i] >= armed;
   return false;
  }
Want want[];
void AddWant(string key, int d, int type, double price, double sl, double tp, double risk, datetime armed)
  {
   if(FilledSince(key, armed)) return;
   int n = ArraySize(want); ArrayResize(want, n + 1, 50);
   want[n].armed = armed; want[n].key = key; want[n].d = d; want[n].type = type; want[n].price = price; want[n].sl = sl; want[n].tp = tp; want[n].risk = risk;
  }

void DeleteAllPendings()                     // v1.25: main + M5 engine pending orders (full clean-up)
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      ulong tk = OrderGetTicket(i);
      long mg = OrderGetInteger(ORDER_MAGIC);
      if(mg >= InpMagic && mg <= InpMagic + 5 && OrderGetString(ORDER_SYMBOL) == _Symbol) trade.OrderDelete(tk);
     }
   ArrayResize(g5, 0);
  }
void DeletePendings(string keepPrefix)
  {
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      ulong tk = OrderGetTicket(i);
      if(OrderGetInteger(ORDER_MAGIC) != InpMagic || OrderGetString(ORDER_SYMBOL) != _Symbol) continue;
      trade.OrderDelete(tk);
     }
  }

// pending stop orders for every armed setup (filters checked at the last closed bar, next bar's hour)
void BuildWants(int t)
  {
   ArrayResize(want, 0);
   double sp = SymbolInfoInteger(_Symbol, SYMBOL_SPREAD) * _Point;
   // main first entry
   for(int k = 0; k < 2; k++)
     {
      int d = k == 0 ? 1 : -1;
      if(!setup_[k].active || !setup_[k].hasG || !setup_[k].hasH || boss != d) continue;
      if(mpos.open && mpos.d == d) continue;
      double entry = setup_[k].h + (d == 1 ? sp : 0);
      double tp = MainTargetSize(setup_[k].f, setup_[k].g);
      AddWant(StringFormat("CFX M%d", d), d, T_MAIN, entry, entry - d * MAIN_SL, entry + d * tp, MAIN_SL, Tt(setup_[k].h_conf));
     }
   // main RSI re-entry
   if(mwait.on && !mpos.open && mwait.hasLvl && mwait.seen)
     {
      int d = mwait.d;
      double entry = mwait.lvl + (d == 1 ? sp : 0);
      double target = mwait.target + d * MAIN_EXTRA;
      if((target - entry) * d > 0) AddWant("CFX R", d, T_MAINRE, entry, entry - d * MAIN_SL, target, MAIN_SL, mwait_armed);
     }
   // zones
   for(int i = 0; i < ArraySize(zones); i++)
     {
      CZone *z = zones[i];
      int d = z.d;
      if(z.armed && !z.tr.open)
        {
         double entry = z.Hl + (d == 1 ? sp : 0);
         double risk = MathMax(MathAbs(entry - z.G) + 1.0, RISK_MIN);
         AddWant(StringFormat("CFX %s%d", z.region == 0 ? "Z" : "F", z.id), d, z.region == 0 ? T_ZEA : T_ZFE, entry, entry - d * risk, entry + d * 2 * risk, risk, Tt(z.armConf));
        }
      if(z.reOn && z.reArmed && !z.rt.open)
        {
         double ext = d == 1 ? Ll(z.reV0) : Hh(z.reV0);
         for(int j = z.reV0; j <= t; j++) ext = d == 1 ? MathMin(ext, Ll(j)) : MathMax(ext, Hh(j));
         double entry = z.reLvl + (d == 1 ? sp : 0);
         double risk = MathMax(MathAbs(entry - ext) + 1.0, RISK_MIN);
         AddWant(StringFormat("CFX %sR%d", z.region == 0 ? "Z" : "F", z.id), d, z.region == 0 ? T_ZEARE : T_ZFERE, entry, entry - d * risk, entry + d * 2 * risk, risk, Tt(z.reArmConf));
        }
      // double bottom: buy stop at the top, armed from the bar after the second low is confirmed
      for(int k = 0; k < ArraySize(z.db); k++)
        {
         if(!z.db[k].on || z.dbt[k].open || t < z.db[k].conf) continue;
         double entry = z.db[k].top + (d == 1 ? sp : 0);
         double risk = MathMax(MathAbs(entry - z.db[k].base) + 1.0, RISK_MIN);
         bool dup = false;   // the same double bottom seen by several zones: one order only
         for(int q = 0; q < ArraySize(want) && !dup; q++) dup = want[q].type == T_DB && MathAbs(want[q].price - entry) < 0.01;
         if(dup) continue;
         AddWant(StringFormat("CFX D%d", z.db[k].key), d, T_DB, entry, entry - d * risk, entry + d * 2 * risk, risk, Tt(z.db[k].conf));
        }
     }
  }

bool AllowedNow(int t, int d, int type, double risk)
  {
   if((g_mask & type) == 0) return false;
   if(risk > g_cap) return false;
   // filters as at the next bar (hour of the next minute)
   double r = Rr(t);
   if(d == 1 && r < 50) return false;
   if(d == -1 && r > 50) return false;
   MqlDateTime dt; TimeToStruct(RefTime(Tt(t) + 60), dt);
   if(dt.hour == 15 || dt.hour == 23) return false;
   if(InpQuality && dt.hour >= 8 && dt.hour <= 13) return false;   // v1.17: London morning loses in 2025 and 2026
   double rr = RangeRatio(t);
   if(rr != EMPTY_VALUE && rr < 0.6) return false;
   double ad = ADXB[IX(t)];
   if(ad != EMPTY_VALUE && ad > 25 && ad <= 35) return false;
   return true;
  }

void SyncOrders(int t)
  {
   if(!CanTrade()) { DeletePendings(""); return; }
   SetMode();
   BuildWants(t);
   // filter, dedupe, max open
   int open = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) == InpMagic && PositionGetString(POSITION_SYMBOL) == _Symbol) open++;
     }
   int slots = g_maxOpen - open;
   Want ok[]; int nok = 0;
   double lot = LotNow();
   for(int i = 0; i < ArraySize(want); i++)
     {
      if(nok >= slots) break;
      if(!AllowedNow(t, want[i].d, want[i].type, want[i].risk)) continue;
      bool dup = false;
      if(g_dedupe) for(int j = 0; j < nok; j++) if(ok[j].d == want[i].d && MathAbs(ok[j].price - want[i].price) < 0.02) dup = true;
      if(dup) continue;
      ArrayResize(ok, nok + 1); ok[nok++] = want[i];
     }
   // delete pendings that are no longer wanted, keep matching ones
   bool have[]; ArrayResize(have, nok); ArrayInitialize(have, false);
   for(int i = OrdersTotal() - 1; i >= 0; i--)
     {
      ulong tk = OrderGetTicket(i);
      if(OrderGetInteger(ORDER_MAGIC) != InpMagic || OrderGetString(ORDER_SYMBOL) != _Symbol) continue;
      string c = OrderGetString(ORDER_COMMENT);
      double p = OrderGetDouble(ORDER_PRICE_OPEN);
      int found = -1;
      for(int j = 0; j < nok; j++) if(ok[j].key == c) { found = j; break; }
      if(found < 0 || MathAbs(p - ok[found].price) > 0.05) { trade.OrderDelete(tk); continue; }
      have[found] = true;
     }
   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK), bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   int digits = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   double stopsLvl = SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) * _Point;
   for(int j = 0; j < nok; j++)
     {
      if(have[j]) continue;
      Want w = ok[j];
      double price = NormalizeDouble(w.price, digits), sl = NormalizeDouble(w.sl, digits), tp = NormalizeDouble(w.tp, digits);
      bool through = (w.d == 1 && price <= ask + stopsLvl) || (w.d == -1 && price >= bid - stopsLvl);
      if(through)
        {
         // v1.14: price is already past the level -> enter at market with the same stop and target,
         // unless price moved too far (more than half the risk) or is already at the stop/target
         double now = w.d == 1 ? ask : bid;
         double slip = (now - price) * w.d;
         if(slip > MKT_MAX_SLIP * w.risk) continue;
         if((now - sl) * w.d <= stopsLvl || (tp - now) * w.d <= stopsLvl) continue;
         if(!MarginOk(w.d, lot, now)) { if(InpLog) Print("CFX: not enough margin for ", w.key); continue; }
         bool rm = w.d == 1 ? trade.Buy(lot, _Symbol, 0, sl, tp, w.key) : trade.Sell(lot, _Symbol, 0, sl, tp, w.key);
         if(InpLog) PrintFormat("CFX %s market (price past level by $%.2f) %s", w.key, slip, rm ? "sent" : "FAILED");
         continue;
        }
      if(!MarginOk(w.d, lot, price)) { if(InpLog) Print("CFX: not enough margin for ", w.key); continue; }
      bool r = w.d == 1 ? trade.BuyStop(lot, price, _Symbol, sl, tp, ORDER_TIME_GTC, 0, w.key)
                        : trade.SellStop(lot, price, _Symbol, sl, tp, ORDER_TIME_GTC, 0, w.key);
      if(!r && InpLog) PrintFormat("CFX: pending %s failed (%d)", w.key, trade.ResultRetcode());
     }
  }

void SendMarkets()
  {
   if(!CanTrade()) { ArrayResize(mkt, 0); return; }
   SetMode();
   double lot = LotNow();
   int digits = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   for(int i = 0; i < ArraySize(mkt); i++)
     {
      MktOrder m = mkt[i];
      if((g_mask & m.type) == 0 || m.risk > g_cap) continue;
      if(CountOpen() >= g_maxOpen) continue;
      double price = m.d == 1 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
      if(!MarginOk(m.d, lot, price)) { if(InpLog) Print("CFX: not enough margin for ", m.tag); continue; }
      double sl = NormalizeDouble(price - m.d * m.risk, digits), tp = NormalizeDouble(price + m.d * 2 * m.risk, digits);
      bool r = m.d == 1 ? trade.Buy(lot, _Symbol, 0, sl, tp, m.tag) : trade.Sell(lot, _Symbol, 0, sl, tp, m.tag);
      if(InpLog) PrintFormat("CFX %s %s lot %.2f risk $%.1f %s", m.tag, m.d == 1 ? "BUY" : "SELL", lot, m.risk, r ? "sent" : "FAILED");
     }
   ArrayResize(mkt, 0);
  }

// a new main trade closes the opposite main trade (the new trend leads)
void MainOpposite()
  {
   datetime newest = 0; int nd = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) != InpMagic || PositionGetString(POSITION_SYMBOL) != _Symbol) continue;
      string c = PositionGetString(POSITION_COMMENT);
      if(StringFind(c, "CFX M") != 0 && c != "CFX R") continue;
      datetime tm = (datetime)PositionGetInteger(POSITION_TIME);
      if(tm > newest) { newest = tm; nd = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1; }
     }
   if(nd == 0) return;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) != InpMagic || PositionGetString(POSITION_SYMBOL) != _Symbol) continue;
      string c = PositionGetString(POSITION_COMMENT);
      if(StringFind(c, "CFX M") != 0 && c != "CFX R") continue;
      int d = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1;
      if(d != nd) trade.PositionClose(tk);
     }
  }

//+------------------------------------------------------------------+
//| flip: when a main / zone trade hits its stop, trade the other way |
//+------------------------------------------------------------------+
void OnTradeTransaction(const MqlTradeTransaction &trans, const MqlTradeRequest &request, const MqlTradeResult &result)
  {
   if(trans.type != TRADE_TRANSACTION_DEAL_ADD || !g_live) return;
   ulong deal = trans.deal;
   if(!HistoryDealSelect(deal)) return;
   if(HistoryDealGetInteger(deal, DEAL_MAGIC) != InpMagic || HistoryDealGetString(deal, DEAL_SYMBOL) != _Symbol) return;
   if(HistoryDealGetInteger(deal, DEAL_ENTRY) == DEAL_ENTRY_IN)
     { RegisterFill(HistoryDealGetString(deal, DEAL_COMMENT), (datetime)HistoryDealGetInteger(deal, DEAL_TIME)); return; }
   if(HistoryDealGetInteger(deal, DEAL_ENTRY) != DEAL_ENTRY_OUT) return;
   if(HistoryDealGetInteger(deal, DEAL_REASON) != DEAL_REASON_SL) return;
   double outPrice = HistoryDealGetDouble(deal, DEAL_PRICE);
   long posId = HistoryDealGetInteger(deal, DEAL_POSITION_ID);
   if(!HistorySelectByPosition(posId)) return;
   double openPrice = 0, sl = 0; string cmt = ""; int dOld = 0;
   for(int i = 0; i < HistoryDealsTotal(); i++)
     {
      ulong tk = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(tk, DEAL_ENTRY) != DEAL_ENTRY_IN) continue;
      openPrice = HistoryDealGetDouble(tk, DEAL_PRICE);
      sl = HistoryDealGetDouble(tk, DEAL_SL);
      cmt = HistoryDealGetString(tk, DEAL_COMMENT);
      dOld = HistoryDealGetInteger(tk, DEAL_TYPE) == DEAL_TYPE_BUY ? 1 : -1;
     }
   if(dOld == 0) return;
   // flips only follow main and zone trades (not 3-micro, MZ or other flips), as in the backtest
   if(StringFind(cmt, "CFX 3M") == 0 || StringFind(cmt, "CFX ZM") == 0 || StringFind(cmt, "CFX FL") == 0) return;
   double risk = sl > 0 ? MathAbs(openPrice - sl) : MathAbs(openPrice - outPrice);
   if(risk <= 0) return;
   if(!CanTrade()) return;
   SetMode();
   int d = -dOld;
   double fr = risk * FLIP_STOP;
   if(!FLIPS_ON || (g_mask & T_FLIP) == 0 || fr > g_cap || CountOpen() >= g_maxOpen) return;   // flips: $200 mode and up, prop
   double lot = LotNow();
   double price = d == 1 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   if(!MarginOk(d, lot, price)) { if(InpLog) Print("CFX: not enough margin for a flip"); return; }
   int digits = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   double fsl = NormalizeDouble(price - d * fr, digits), ftp = NormalizeDouble(price + d * FLIP_TARGET * fr, digits);
   bool r = d == 1 ? trade.Buy(lot, _Symbol, 0, fsl, ftp, "CFX FL") : trade.Sell(lot, _Symbol, 0, fsl, ftp, "CFX FL");
   if(InpLog) PrintFormat("CFX flip %s after a stop: lot %.2f stop $%.1f target $%.1f %s", d == 1 ? "BUY" : "SELL", lot, fr, FLIP_TARGET * fr, r ? "sent" : "FAILED");
  }

//+------------------------------------------------------------------+
//| feeding bars                                                      |
//+------------------------------------------------------------------+
datetime g_lastBar = 0;

void AddBar(const MqlRates &r)
  {
   int k = IX(N);
   BT[k] = r.time; BO[k] = r.open; BH[k] = r.high; BL[k] = r.low; BC[k] = r.close; BS[k] = r.spread * _Point;
   int t = N; N++;
   ProcessBar(t);
   g_lastBar = r.time;
  }

bool Warm()
  {
   engA.Init(true); engB.Init(false);
   ZeroMemory(setup_[0]); ZeroMemory(setup_[1]); ZeroMemory(trk[0]); ZeroMemory(trk[1]);
   mpos.open = false; mwait.on = false;
   int need = InpWarmDays * 1440;
   if(need > CAP - 2000) need = CAP - 2000;
   MqlRates rates[];
   ArraySetAsSeries(rates, false);
   int got = CopyRates(_Symbol, PERIOD_M1, 1, need, rates);
   if(got < 2000) { Print("CFX: waiting for M1 history (open an M1 chart once to download it)"); return false; }
   for(int i = 0; i < got; i++) AddBar(rates[i]);
   g_live = true;
   DeleteAllPendings();
   PrintFormat("CFX: broker clock %+.1f h from UTC -> time rules on HF time%s", BrokerOffsetSec(TimeCurrent()) / 3600.0,
               (MQLInfoInteger(MQL_TESTER) && InpBrokerUTC == -99) ? " (TESTER: set InpBrokerUTC for your broker, e.g. Exness 0)" : "");
   PrintFormat("CFX: replayed %d M1 bars (%s to %s), %d zones active, trend %s. Live.", got,
               TimeToString(rates[0].time), TimeToString(rates[got - 1].time), ArraySize(zones),
               boss == 1 ? "BUY" : boss == -1 ? "SELL" : "none");
   return true;
  }

// v1.24: chart warning when the balance is below the safe level for the current lot.
string SmallInfo()
  {
   double bal = AccountInfoDouble(ACCOUNT_BALANCE), need = SAFE_PER_001 * MathMax(1.0, MathRound(LotNow() / 0.01));
   string st[5] = {"small legs", "small legs + Robust+", "+ normal legs", "+ 3-green", "FULL (all modes)"};
   string s = InpLadder && InpAccount != CFX_PROP ? " | ladder: " + st[Stage()] : "";
   if(s != "") return s + " | last leg: " + g_legWhy;            // the ladder protects small balances itself (v1.31: + leg reason)
   return bal < need ? StringFormat(" | WARNING: balance below safe $%.0f for this lot", need) : "";
  }

int OnInit()
  {
   trade.SetExpertMagicNumber(InpMagic);
   legTrade.SetExpertMagicNumber(InpMagic + 1);
   legTrade.SetTypeFillingBySymbol(_Symbol);
   smallTrade.SetExpertMagicNumber(InpMagic + 4); smallTrade.SetTypeFillingBySymbol(_Symbol);
   g3Trade.SetExpertMagicNumber(InpMagic + 2); g3Trade.SetTypeFillingBySymbol(_Symbol);
   chTrade.SetExpertMagicNumber(InpMagic + 3); chTrade.SetTypeFillingBySymbol(_Symbol);
   msTrade.SetExpertMagicNumber(InpMagic + 5); msTrade.SetTypeFillingBySymbol(_Symbol);
   trade.SetTypeFillingBySymbol(_Symbol);
   if(StringFind(_Symbol, "XAU") < 0 && StringFind(_Symbol, "GOLD") < 0)
      Print("CFX: warning - this bot was built and tested on gold (XAUUSD)");
   Warm();
   return INIT_SUCCEEDED;
  }

void OnDeinit(const int reason)
  {
   DeleteAllPendings();
   for(int i = 0; i < ArraySize(zones); i++) delete zones[i];
   ArrayResize(zones, 0);
   Comment("");
  }

void OnTick()
  {
   if(!g_live) { if(N == 0) Warm(); return; }
   Protect();
   MsTrail();
   MainOpposite();
   datetime last_closed = iTime(_Symbol, PERIOD_M1, 1);
   if(last_closed <= g_lastBar) return;
   MqlRates rates[];
   ArraySetAsSeries(rates, false);
   int got = CopyRates(_Symbol, PERIOD_M1, g_lastBar + 1, last_closed, rates);
   if(got <= 0) return;
   for(int i = 0; i < got; i++) if(rates[i].time > g_lastBar) AddBar(rates[i]);
   DayRule();
   SendMarkets();
   SyncOrders(N - 1);
   Comment(StringFormat("Castimofx Sweep | %s | mode: %s | lot %.2f | zones %d | trend %s%s%s",
                        InpAccount == CFX_PROP ? "PROP" : "NORMAL", g_modeName, LotNow(), ArraySize(zones),
                        boss == 1 ? "BUY" : boss == -1 ? "SELL" : "-", g_dayStop ? " | DAY STOP" : g_hardStop ? " | STOPPED" : g_dayDone ? " | DAY DONE" : "", SmallInfo()));
  }
//+------------------------------------------------------------------+

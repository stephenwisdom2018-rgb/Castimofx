"""Owner 23 Dec: simple_reentry.py rules, but ALL zone plays run together on one account with a MAX number of open trades
(MAXOPEN, default 2): a new entry or a limit that is reached while the account already holds MAXOPEN trades is skipped
(limit deleted). Reports account result, biggest drop (closed + open, wick-worst) and safe balance at 0.01.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv MAXOPEN=2 python research/owner_m5/simple_global.py [MONTH]
PULLFIRST=1 RETR=20 (owner 23 Dec: price first comes $20 below the best price, THEN engulfing + 3, entry <= best-20): Dec drop $120;
  worst moment 16 Dec 18:35 = the 16 Dec fall with entry-1 limit + re-entry + its limit open.
RETR=20 (re-entry only after a $20 pull back from the best price): Dec drop $120 (no cap) / $105 (max 2), smaller result.
SL=10 (stop $10 per trade, re-enter at the entry price when price comes back): Dec 45 stops / 53 TP (54%), max floating -$23,
  drop $135 (safe $203), result ~1/13 of no-stop.
SL=40 REENT=0: Dec 10 stops / 58 TP (85%), floating -$59, drop $155, result ~1/3. REENT=1: 86%, drop $135.
OCT 2026 (no stop, 2 limits): 99 entries, 95 TP, 4 never closed (buys at 4184-4212 from mid-Oct, gold fell to 3870 on 30 Oct),
  max floating -$1,689 (30 Oct 21:45), drop $1,104 (safe ~$1,655). Dec: -$132 / $104.
STOP STUDY Oct-Dec (23 Dec): no stop Oct/Nov/Dec drop $1,104/$4,151/$104 (stuck trades). Per-trade SL 60/80/100/150, time stop 24/48 h,
  close at next zone, H4/H1 trend filter: November loses with every stop; best = SL 60 ~ break-even over 3 months.
PAUSE 40/60/80 (no new trades while the 24 h move > X): fewer stuck trades (Oct 4->2, Nov 8->5 at 60), floating about halved,
  but trades opened BEFORE the big move still get stuck. Not a fix.
SWITCH=1 (owner: in loss, opposite engulfing + 3 -> close all, trade the other way): Dec 23 switches (23 trades closed at a loss),
  61 TP -> real win rate ~73%, floating -$93, drop $101, result ~1/2 of no switch.
SWITCH=1 KEEPOLD=1 (switch, keep the old open trades, delete limits): Dec 23 switches, 85 TP / 0 loss closes, 3 still open,
  floating -$288, drop $190 (safe $284), result a bit above no switch.
SWITCH=2 (owner 23 Dec: back AT the low the first entry came from, opposite engulfing + 3 opposite, 3rd close not the newest extreme):
  Dec 4 switches; 16 Dec switches to SELL at 11:25 (owner's 2nd circle). KEEPOLD=1: 76 TP, floating -$341 (17 Dec: the new
  sells re-enter near the 16 Dec bottom and get stuck on the 17 Dec rally), drop $250 (safe $375).
FROMLINE=1 (owner: $50 run measured from the line): with SWITCH=2 KEEPOLD=1 Dec: no SELL 2 at 3622.43, floating -$132, drop $100 (safe $151).
RELOOK=1 (owner: after the $50 run, back at the line the first sign decides): Dec 2 revisit trades (1 Dec sell, 4 Dec buy), both won;
  16-17 Dec: no engulfing + 3 at the line on the way back. Floating -$132, safe $151.
FIX 23 Dec: switch kept a wrong line (bug: whole-history max); now the switch keeps the SAME line; touch tolerance $2.
  Dec: 17 Dec 03:30 BUY at the line 3670.95 (owner saw it), 4 revisit trades, 75 TP, 100%, floating -$132, safe $151.
NEWZONE=1 (owner 23 Dec, simple_signs: close back past the higher high / lower low -> old line dead, that level = new zone, broken the other way):
  Dec: 17 Dec 17:00 sell gone (17 Dec now sell 15:40 + buy 17:15, quick TPs), 78 TP, 100%; new worst 21 Dec 03:00 -$133
  (18 Dec sells 3634.71 + limit 3654.71 + 3647.62, stuck over the weekend), drop $134 (safe $201).
ENGCOUNT=1 (engulfing = 1st of the 3): Dec 80 TP, floating -$258 (23 Dec), drop $162 (safe $243) vs -$133 / $201.
ODD=1 (every old pivot crossed 3 times = zone): 566 zones, nonsense -> dropped. 3643 on 21 Dec = structure 35 (line 3642.73,
  12:35), ended by structure 36 (13:40) and 37 (15:00, up). ZEND=opp (same-direction structure does not end a zone) + ENGCOUNT:
  114 TP, 100%, floating -$268 (21 Dec 03:00), drop $239 (safe $358).
SWITCH=3 (owner 23 Dec: opposite engulfing + 3 on the OTHER side of the zone line closes the trades, KEEPOLD=0) + ENGCOUNT=1:
  Dec 10 switches, 13 trades closed at a loss, 74 TP (~85%), floating -$100, drop $88 (safe $132), result ~2/3 of no switch.
  The 18 Dec sells were closed by a buy at 18 Dec 19:40 (3656.21), not at the 21 Dec open.
GAP=10 NLIM=3 CSL=40 REENT=0 (owner 24 Dec: 3 limits $10 apart, one stop $40 from entry 1, all TPs $10): Dec stops on 3,9,11,14,15,16,21 Dec
  (10 stop events, 6 came back to entry1+$10 within a day), 77 TP, floating -$127, drop $285 (safe $427), result much smaller.
  LTP=20 (TPs 10,20,20,20): more stops (11 events, 28 trades, 7 came back within a day), 68 TP, drop $360 (safe $539), result smaller still.
GAP=10 NLIM=3 no stop (owner 24 Dec, 4 positions $10 apart): TPs 10/20/20/20: 102 TP, 0 loss, floating -$244 (16 Dec), drop $228
  (safe $342); all TPs $10: 103 TP, floating -$211 (21 Dec), drop $212 (safe $318). Base 2 limits $20: -$133 / $201.
OWNER PLAN 24 Dec: GAP=10 NLIM=3 LTP=20 CSL=0 + close on the opposite confirm (SWITCH=3 KEEPOLD=0 ENGCOUNT=1): Dec 10 switches, 23 trades
  closed at a loss, 97 TP (~81%), floating -$211 (3 Dec 15:10), drop $211 (safe $316), result ~70% of keeping them.
OWNER PLAN (later 24 Dec, $20 spacing): GAP=20 NLIM=2 LTP=20 + SWITCH=3 KEEPOLD=0 ENGCOUNT=1: Dec 14 closed at a loss, 73 TP (~84%),
  floating -$153 (3 Dec 15:10), safe $229 (keep trades: 0 loss, -$165, safe $248).
OWNER PLAN (final 24 Dec): GAP=20 NLIM=2 LTP=0 (old TP rule) + SWITCH=3 KEEPOLD=0 ENGCOUNT=1 + NEWZONE FROMLINE RELOOK:
  Dec 13 closed at a loss, 74 TP, floating -$100 (15 Dec 15:55), drop $88, safe $132.
C50=50 MULT=2 (owner 24 Dec: close the set at $50 from its 1st entry, then same strategy with TPs x2 until a lead TP) on the plan:
  MARCH 2026: 10 closes (18 trades), net +$84, nothing stuck, floating -$100, drop $280 (safe $420) vs no close: closed +$843 but
  4 buys stuck from 5185/5027/5007 (floating -$3,833 on 23 Mar). DEC: 3 closes, +$418 (vs +$598), drop $123 (safe $184 vs $132).
  C50 OCT: 12 closes, month end -$15 (closed -$207), drop $359 (safe $539) vs no close -$979 (5 stuck, floating -$2,865).
  C50 NOV: 13 closes, -$514, drop $609 (safe $913) vs no close -$1,035 (4 stuck, floating -$2,061). Many switch losses both months.
C50=50 SWITCH=0 (no switch closes): win rate Oct 86% / Nov 67% / Dec 86% / Mar 73%; month end Oct +$418 / Nov -$567 / Dec +$288 / Mar +$31;
  safe Oct $357 / Nov $1,222 / Dec $300 / Mar $572 (with switch closes: -$15 / -$514 / +$418 / +$84).
C50=50 SWITCH=3 KEEPOLD=1 (keep open trades, also open the opposite): win Oct 82% / Nov 67% / Dec 90% / Mar 77%; month end
  Oct +$363 / Nov -$745 / Dec +$392 / Mar -$11; safe $304 / $1,260 / $246 / $532.
STOP DISTANCE (C50=X, keep + flip, TP 10) month ends Oct/Nov/Dec/Mar, total, worst drop: 40: +254/-507/+192/-71 = -132 ($563);
  50: +363/-745/+392/-11 = -1 ($840); 60: +433/-865/+502/+169 = +239 ($960); 80: +473/-1155/+742/+169 = +229 ($1,250);
  100: +553/-1524/+702/+129 = -140 ($1,619); 150: +103/-2570/+694/-61 = -1,834 ($2,798). November loses at every stop.
SWFREE=1 (switch even with no open trade): only 2-4 more switches a month; totals Oct/Nov/Dec/Mar SL50 +413/-655/+263/-12 = +9,
  SL60 +423/-765/+353/+158 = +169 (vs +239 without). November still loses.
DEC CHECK 24 Dec (OBS=1): in the December plan only 16 opposite confirms across a zone line happen while a zone is live; 10 were
  switched, 5 missed (no trade open: 1 Dec 05:20, 1 Dec 22:55, 2 Dec 01:25/01:45, 3 Dec 08:40), 1 other. Most signs across lines
  are SAME-direction (re-entries). SWFREE=2 (switch on every opposite confirm, also with no trade / after the run): 13 switches,
  +$620 (vs +$598), floating -$108, safe $148.
NOREV (24 Dec, Dec plan SWFREE=2, no stop) month ends Oct/Nov/Dec/Mar: none -923/-975/+609/-898; no reversal first entries
  at all -944/-154/+193/-342 (still stuck trades: floating $2,301/$1,114/$100/$1,087); live rule skip reversal after a 24 h move
  > $40/60/80 against: no help (same stuck trades, floating unchanged). Stuck trades also come from continuations, re-entries, switches.
NIGHT=1 (owner 24 Dec: no new trades 20:00-08:00 server, retake later only at a better price): month ends Oct/Nov/Dec/Mar
  -817/-357/+67/-400 (vs -923/-975/+609/-898), floating $1,728/$842/$272/$2,924, still 1-3 stuck trades per month.
DEC PLAN (SWFREE=2) + C50: 50 -> Oct/Nov/Dec/Mar +61/-536/+319/-34 = -190 (worst drop $631); 60 -> +101/-599/+269/-84 = -313.
  Math: TP $10 vs a $50 loss needs ~5 wins per loss; November gives ~2. No stop fixes November; the entries lose there.
BETP=1 (owner 24 Dec: once a limit opens, or an opposite trade is open, all trades TP at the 1st entry) + C50=50 MULT=1:
  Oct/Nov/Dec/Mar +62/-449/+257/-106 = -236 (without: +51/-496/+319/-64 = -190). Nov loses a bit less, Dec/Mar less profit.
OWNER 24 Dec: $10 spacing, 3 trades, stop $30 from entry, TPs 10/20/20, after a stop same strategy with TPs x2, switch closes
  (C50=30 GAP=10 LTP=20 MULT=2 SWFREE=2): Dec 13 stops (28 trades; 7 of 13 came back to entry+$10 within a day), 22 switch
  losses, floating -$61, drop $229 (safe $343), net ~+$5 (vs +$620 for the Dec plan).
RECOVER=1 (owner 24 Dec: after a stop keep looking for the x2 trade for 1 day even if the zone ended; before, 10 of 13 stops
  got no recovery trade because the zone had ended): Dec 15 stops, 14 x2 recovery sets, 80 TP, net +$123 (vs +$5),
  drop $139 (safe $209). Dec plan (no stop) still +$620.
RECANY=1 (after a stop, re-enter on ANY 3 candles our way, no engulfing): Dec 14 stops, 81 TP, win 61%, net +$173 (vs +$123),
  drop $114 (safe $171).
  RECANY same TPs after a stop (MULT=1): Dec win 62%, net +$93, safe $209 vs doubled (MULT=2) 61%, +$173, safe $171.
REIN (owner 24 Dec: with 0-1 trade open, re-enter closed losing trades when price is back at their price, 1 day): Dec
  stop-closed only: 29 re-entries, many stopped again, win 56%, net -$233 (safe $575); + switch-closed: 48, -$536. Plan +$173.
$30 STOP PLAN (C50=30 GAP=10 LTP=20 MULT=2 RECOVER RECANY) other months: Oct +$19 (win 53%, drop $572), Nov -$854 (46%, drop $947),
  Mar +$17 (57%, drop $288). No-stop $20 plan: Oct -$923, Nov -$975, Mar -$898 (stuck trades).
HOLD TIME (no-stop $20 plan): minutes to TP median/75%/90%: Dec 87/193/605, Oct 120/345/929, Nov 80/180/955, Mar 25/75/512.
TIME CLOSE (TSTOP hours, no-stop $20 plan) Dec/Oct/Nov/Mar = total (worst drop): none +609/-923/-975/-898 = -2,187 ($3,647);
  2h +138/-45/-270/+84 = -93 ($361); 4h +336/-127/-580/+211 = -160 ($664); 8h +335/+64/-684/-36 = -321 ($779);
  12h +431/+15/-746/-82 = -382 ($842). $30 stop plan: +173/+19/-854/+17 = -645. Nov red with all.
  TSTOP=3: +215/-71/-443/+206 = -93 ($518); 2h+NIGHT -683; 4h+NIGHT -772; 3h + $50 close -223. No version is positive over the 4 months.
OWNER 24 Dec: 2 trades $10 apart, stop $20 (C50=20 NLIM=1 GAP=10 LTP=20 RECOVER RECANY): Dec/Oct/Nov/Mar TPs x2 after a stop
  +240/-76/-457/+43 = -250 (drop $506, win 43-58%); same TPs +200/-188/-290/-1 = -279 (drop $430).
STOPFLIP (owner 24 Dec: after a stop trade the opposite way) on the 2-trade $20-stop plan, Dec/Oct/Nov/Mar: same way -250;
  opposite after 3 candles +74/-185/-266/-238 = -615; opposite at once +16/-723/-100/+240 = -567 (Oct drop $1,054).
HEDGE (owner 24 Dec: at the stop level hold the trades and open the opposite on engulfing + 3, SWITCH=4 KEEPOLD=1, no close):
  2 trades $10, level $20: Dec +$887 / Oct -$882 / Nov -$3,147 / Mar -$2,168, 11-12 trades stuck, floating up to -$8,586.
  3 trades $20, level $50: +$670 / -$960 / -$2,196 / -$1,422, floating up to -$6,400. Both sides end up stuck.
LINE HEDGE (owner 24 Dec: price back across the zone line = look for the reversal, open it and HOLD the old trades; SWITCH=3 KEEPOLD=1)
  2 trades $10: with $20 stop +287/+96/-540/+48 = -109 (drop $589, win 44-61%); no stop +995/-1364/-2929/-1942 (13-15 stuck).
REVSTRICT=1 (reversal: engulfing then 3 candles AFTER it, all closing past the line) on the line-hedge $20-stop plan:
  Dec/Oct/Nov/Mar +173/+130/-527/-99 = -323 (vs -109); fewer reversals (23-35 vs 29-47) but no better.
LINESL=10 (owner 24 Dec: sell stop $10 above the zone line, buy $10 below; e.g. line 3740 -> 3750), 2 trades $10, x2 after stop:
  keep+flip +276/-113/-496/-249 = -582; close+flip +251/-57/-454/-235 = -495 (33-80 stops a month). $20 stop plan -109.
STOPMODE (24 Dec, stop place, line-hedge plan 2 trades $10, Dec/Oct/Nov/Mar totals): swing 30min -189, 1h -302, 2h -486;
  2x candle size -97, 3x -161; line+$10 -495, +$20 -1,104, +$30 -361; $20 from entry -109, $30 -646. None positive.
LINE FLIP (owner 24 Dec "when price flips the line it often looks for the opposite"): $10-before-$20 rate, reversal vs continuation:
  Dec 78% vs 67%, Oct 79% vs 62%, Nov 54% vs 67%, Mar 69% vs 70%. One trade TP $10 stop $20: reversals +74/+182/-146/-5 = +105; continuations +2.
AGAINST FIRST (24 Dec): how far price goes against before +$10 (241 signals Dec/Oct/Nov/Mar): <$2 19%, $2-5 14%, $5-10 17%,
  $10-20 18%, $20-40 11%, $40+ or never 20%. Most trades go against first; Nov worst (29% $40+).
DEEP=10 (owner 24 Dec): no entry at the signal; 3 limits at -$10/-$20/-$30, TP $20 each, shared stop $30 from the 1st limit; opposite confirm = opposite
  limit $10 away, old side closed only when it fills; after a stop re-enter on any 3 candles. Dec/Oct/Nov/Mar: TPs x2 after stop +164/+231/-364/+7 = +38
  (drop $650); same TPs +172/+231/-364/-145 = -106.
DEEP=20 (owner 24 Dec: 1st entry $20 away, limits -$30/-$40, opposite limit also $20 away): same TPs +83/+227/-197/+458 = +571 (drop $482,
  safe ~$723) BEST SO FAR; TPs x2 after stop +41/+227/-285/+380 = +363.
DEEP 30/40/50 same TPs: +52/+67/-63/+377 = +433 (drop $399); -22/+19/-167/+265 = +95; -82/-61/-175/+24 = -294. x2: 30 +370, 40 +98.
NLIM=1 (one limit only): Dec 66 entries, 64 won, 0 lost, drop $104 (same), result ~1/10 less.
Dec 1-23 (23 Dec): no limit drop $104; max 3 $104; max 2 $99 (~1/4 less result); max 1 $68 (less than half the result)."""
import sys, os; sys.argv = sys.argv[:2]
sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import contextlib, io, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import simple_signs as ss
T, S, o, h, l, c, ix, UP, DN = ss.T, ss.S, ss.o, ss.h, ss.l, ss.c, ss.ix, ss.UP, ss.DN
MAXOPEN = int(os.environ.get('MAXOPEN', 2)); NLIM = int(os.environ.get('NLIM', 2)); SL = float(os.environ.get('SL', 0)); REENT = os.environ.get('REENT', '1') == '1'; TSTOP = float(os.environ.get('TSTOP', 0)); ZSTOP = os.environ.get('ZSTOP') == '1'; stops = 0  # owner: SL per trade, re-enter at the entry price when price comes back
RETR = float(os.environ.get('RETR', 0)); PULLFIRST = os.environ.get('PULLFIRST') == '1'  # owner: engulfing only AFTER the $RETR pull back  # owner: re-entry only after a $RETR pull back from the best price
PREVSL = os.environ.get('PREVSL') == '1'     # owner: stop at the previous swing low (buy) / high (sell) known at entry
LTP = float(os.environ.get('LTP', 0)); GAP = float(os.environ.get('GAP', 20)); CSL = float(os.environ.get('CSL', 0))   # owner 24 Dec: limits GAP apart, one stop CSL from entry 1 for the whole set
STOPLOG = []
TPB = float(os.environ.get('TPB', 10))   # base TP: entry TPB, limit 2*TPB while a trade above is open else TPB
SWFREE = os.environ.get('SWFREE') == '1'; SWFREE_ALL = os.environ.get('SWFREE') == '2'; SWFREE = SWFREE or SWFREE_ALL   # 2 = also after the $50 run ended
OBS = os.environ.get('OBS') == '1'; OBSLOG = []
BETP = os.environ.get('BETP') == '1'
be = [0]; SETLOG = []; TLOG = []
LINESL = float(os.environ.get('LINESL', 0)); HEDGE = float(os.environ.get('HEDGE', 0)); STOPFLIP = int(os.environ.get('STOPFLIP', 0)); REIN = os.environ.get('REIN', ''); REQ = []; rein_n = [0]
RECOVER = os.environ.get('RECOVER') == '1'; RECANY = os.environ.get('RECANY') == '1'   # owner 24 Dec: after a stop keep looking for the x2 trade even if the zone ended
C50 = float(os.environ.get('C50', 0)); MULT = float(os.environ.get('MULT', 2)); c50_loss = [0]; c50_log = []
PIVN = int(os.environ.get('PIVN', 5)); PH, PL = ss.st.pivots(h, l, PIVN)
def prev_sl(k, x, e):
    if x == 1:
        cand = [l[j] for j in PL if j + PIVN <= k and l[j] < e]
        return cand[-1] if cand else None
    cand = [h[j] for j in PH if j + PIVN <= k and h[j] > e]
    return cand[-1] if cand else None
NIGHT = os.environ.get('NIGHT') == '1'; HRS = ix.hour   # owner 24 Dec: no new trades 20:00-08:00 (server); a skipped entry is taken later only at a better price
def night(k): return NIGHT and (HRS[k] >= 20 or HRS[k] < 8)
late_taken = [0]; late_skipped = [0]
DEEP = float(os.environ.get('DEEP', 0))
STOPMODE = os.environ.get('STOPMODE', '')    # owner 24 Dec: where to put the stop. ext<N>: beyond the extreme of the last N bars +$2;
STOPPAR = float(os.environ.get('STOPPAR', 0))   # atr: STOPPAR x ATR(14); line: STOPPAR beyond the zone line. Min $5, max $60 from entry.
_tr = np.maximum(h[1:] - l[1:], np.maximum(abs(h[1:] - c[:-1]), abs(l[1:] - c[:-1]))); ATR = np.r_[0, _pd.Series(_tr).ewm(alpha=1/14, adjust=False).mean().to_numpy()] if False else None
def set_stop(P, k, x, e):
    if STOPMODE.startswith('ext'):
        N = int(STOPMODE[3:]); st_ = (l[k - N:k + 1].min() - 2) if x == 1 else (h[k - N:k + 1].max() + 2)
    elif STOPMODE == 'atr':
        tr = np.maximum(h[k - 14:k + 1] - l[k - 14:k + 1], 0).mean(); st_ = e - STOPPAR * tr * x
    elif STOPMODE == 'line': st_ = P['L'] - STOPPAR * x
    else: return None
    d_ = (e - st_) * x; d_ = min(max(d_, 5), 60); return e - d_ * x
def new_set(P, k, x, kind):
    if kind == 'lead' and (P.get('base') is None or P.get('newbase')):          # base = the low the FIRST entry came from; kept for re-entries
        w0 = P.get('wstart', max(0, k - 36)); P['base'] = (l[w0:k + 1].min() if x == 1 else h[w0:k + 1].max()); P['newbase'] = False
    e = c[k]; sl = prev_sl(k, x, e) if PREVSL else (e - CSL * x if CSL else None)
    if kind == 'lead' and night(k):
        P['late'] = (c[k], x); late_skipped[0] += 1; return
    if STOPMODE:
        P['stp_set'] = set_stop(P, k, x, e)
    P['recover'] = None; P['armed'] = False; M = P.get('mult', 1); SETLOG.append((k, P['n'], x, M))
    if DEEP and kind == 'lead':      # owner 24 Dec: no entry at the signal; 3 limits from $DEEP away, $GAP apart, shared stop C50 from the 1st
        e = e - DEEP * x; P['se1'] = e; P['pend'] = [(e - GAP * x * i, None) for i in range(3)]; P['deep_lead'] = e; return
    P['se1'] = e
    P['trades'].append([e, e + TPB * M * x, kind, sl, k])
    P['pend'] = [(p, sl) for p in [e - GAP * x * (i + 1) for i in range(NLIM)] if (sl is None or (p - sl) * x > 0) and (not STOPMODE or P.get('stp_set') is None or (p - P['stp_set']) * x > 0)]
TREND = os.environ.get('TREND', '')   # 'h4' = trade only with the H4 EMA50 side (price above = buys only), 'h1' = H1 EMA200
import pandas as _pd
_cl = _pd.Series(c, index=ix)
def _side(rule, span):
    e = _cl.resample(rule).last().dropna().ewm(span=span, adjust=False).mean()
    e = e.shift(1).reindex(ix, method='ffill')                 # only CLOSED higher-timeframe candles
    return e.to_numpy()
TRE = _side('4h', 50) if TREND == 'h4' else (_side('1h', 200) if TREND == 'h1' else None)
PAUSE = float(os.environ.get('PAUSE', 0)); PAUSEALL = os.environ.get('PAUSEALL', '1') == '1'   # no new trades while |move over last 24 h| > PAUSE
def paused(k): return PAUSE and k >= 288 and abs(c[k] - c[k - 288]) > PAUSE
SWITCH_MODE = int(os.environ.get('SWITCH', 0)); SWITCH = SWITCH_MODE > 0; KEEPOLD = os.environ.get('KEEPOLD') == '1'  # owner: on a switch keep the open trades (delete only the limits)   # owner: while in loss, opposite engulfing + 3 opposite candles -> close all, trade the other way
switches = 0; sw_loss = 0; SWLOG = []
FROMLINE = os.environ.get('FROMLINE') == '1'   # owner 23 Dec: the $50 run is measured from the LINE (the low/high the trade came from), not entry 1
def REF(P): return P['base'] if (FROMLINE and P.get('base') is not None) else P['E1']
RELOOK = os.environ.get('RELOOK') == '1'; TOL = float(os.environ.get('TOL', 2))   # owner 23 Dec: after the $50 run, when price comes back to the line the first sign there decides (above = buy, below = sell)
relooks_taken = []
plays = []
NOREV = os.environ.get('NOREV', '')    # 'all' = no reversal first entries (cheat test when used only in crash months); a number X = live rule:
REVMOVE = float(NOREV) if NOREV.replace('.', '').isdigit() else 0   # skip a reversal when price moved > X against it in the last 24 h
def _rev_ok(r):
    if not str(r.kind).endswith('reversal'): return True
    if NOREV == 'all': return False
    if REVMOVE: t = int(r.t); return not (t >= 288 and (c[t] - c[t - 288]) * r.x < -REVMOVE)
    return True
T = T[[_rev_ok(r) for _, r in T.iterrows()]]
for _, r in T.iterrows():
    n = int(r.n); plays.append(dict(L=float(r.L), zb=int(r.z0), n=n, x=int(r.x), t0=int(r.t), zend=int(r.z1), started=False, done=False,
                                    trades=[], pend=[], reent=[], oe=None, on=True, state='hold', tpb=None, eb=None, best=None, E1=None))
openn = lambda: sum(len(p['trades']) for p in plays)
FLOAT = np.zeros(len(c)); SNAP = {}; closed = 0.0; EQ = np.zeros(len(c)); skipped = 0; entries = 0; won = 0; maxopen_seen = 0
k0 = min(p['t0'] for p in plays); k1 = min(len(c) - 1, max(p['t0'] for p in plays) + 1440)
for k in range(k0, k1 + 1):
    for P in plays:
        if P['done']: continue
        x = P['x']
        if not P['started']:
            if k == P['t0']:
                P['started'] = True
                if openn() >= MAXOPEN: P['done'] = True; skipped += 1; continue
                if paused(k): P['done'] = True; skipped += 1; continue
                if TRE is not None and TRE[k] == TRE[k] and (c[k] - TRE[k]) * x < 0: P['done'] = True; skipped += 1; continue
                P['E1'] = c[k]; P['best'] = max(h[k] if x == 1 else -l[k], c[k] * x)
                P['wstart'] = P['zb']; P['newbase'] = True; P['trades'] = []; new_set(P, k, x, 'lead'); entries += 1
            continue
        if P.get('late') is not None and not night(k):
            Ez, xz = P['late']
            if xz != x or k > P['zend']: P['late'] = None
            elif (x == 1 and l[k] <= Ez) or (x == -1 and h[k] >= Ez):
                M = P.get('mult', 1); P['se1'] = Ez; P['late'] = None; late_taken[0] += 1; entries += 1
                P['trades'].append([Ez, Ez + TPB * M * x, 'lead', None, k]); P['state'] = 'hold'
                P['pend'] = [(p_, None) for p_ in [Ez - GAP * x * (i + 1) for i in range(NLIM)]]
        up = (lambda j: c[j] > o[j]) if x == 1 else (lambda j: c[j] < o[j]); dn = (lambda j: c[j] < o[j]) if x == 1 else (lambda j: c[j] > o[j])
        eng = UP if x == 1 else DN
        if P.get('recover') is not None and k > P['recover'] + 288: P['recover'] = None   # look for the recovery trade for 1 day
        if P['on'] and ((k > P['zend'] and P.get('recover') is None) or (x == 1 and h[k] >= REF(P) + 50) or (x == -1 and l[k] <= REF(P) - 50)):
            if RELOOK and k <= P['zend'] and P.get('base') is not None: P['relook'] = P['base']; P['rleng'] = None; P['rltouch'] = False
            P['on'] = False; P['pend'] = []; P['reent'] = []
        if RELOOK and P.get('relook') is not None and not P.get('orphan'):
            Lr = P['relook']
            if k > P['zend']: P['relook'] = None
            else:
                touch = l[k] <= Lr + TOL and h[k] >= Lr - TOL
                if touch: P['rltouch'] = True
                if P['rltouch'] and touch and UP(k): P['rleng'] = (k, 1)
                elif P['rltouch'] and touch and DN(k): P['rleng'] = (k, -1)
                elif P['rleng'] is not None and k >= P['rleng'][0] + ss.ENGOFF:
                    xx = P['rleng'][1]; col = (lambda j: c[j] > o[j]) if xx == 1 else (lambda j: c[j] < o[j])
                    if col(k) and col(k - 1) and col(k - 2):
                        if P['trades']: plays.append(dict(P, trades=P['trades'], pend=[], reent=[], on=False, started=True, done=False, oe=None, orphan=True, relook=None, n=P['n'] + 2000))
                        relooks_taken.append((str(ix[k])[:16], 'BUY' if xx == 1 else 'SELL', round(c[k], 2), round(Lr, 2)))
                        x = xx; P['x'] = x; P['E1'] = c[k]; P['best'] = max(h[k] if x == 1 else -l[k], c[k] * x); P['on'] = True; P['state'] = 'hold'
                        P['oe'] = None; P['trades'] = []; P['reent'] = []; P['base'] = Lr; P['newbase'] = False; P['relook'] = None
                        new_set(P, k, x, 'lead'); entries += 1; continue
        if SL:
            for tr in P['trades'][:]:
                if (x == 1 and l[k] <= tr[0] - SL) or (x == -1 and h[k] >= tr[0] + SL):
                    P['trades'].remove(tr); closed += -SL - 0.2; stops += 1
                    if P['on'] and REENT: P['reent'].append([tr[0], tr[1], tr[2], k])
            for rr in P['reent'][:]:
                if k > rr[3] and ((x == 1 and h[k] >= rr[0]) or (x == -1 and l[k] <= rr[0])):
                    P['reent'].remove(rr); P['trades'].append(rr[:3] + [None, k]); entries += 1
        if DEEP and P.get('opp') is not None and ((x == 1 and h[k] >= P['opp']) or (x == -1 and l[k] <= P['opp'])):
            op = P['opp']; P['opp'] = None
            for tr in P['trades']:
                pl = (op - tr[0]) * x - 0.2; closed += pl; sw_loss += pl < 0; TLOG.append((tr[4], k, pl, 'switch'))
            SWLOG.append((str(ix[k])[:16], 'to SELL' if x == 1 else 'to BUY', round(op, 2), round(P['base'] or 0, 2))); switches += 1; x = -x; P['x'] = x
            P['mult'] = 1; P['se1'] = op; P['deep_lead'] = None; P['trades'] = [[op, op + TPB * x, 'lead', None, k]]; entries += 1
            P['pend'] = [(op - GAP * x * i, None) for i in (1, 2)]; P['reent'] = []; P['on'] = True; P['state'] = 'hold'; P['recover'] = None
            P['E1'] = op; P['best'] = h[k] if x == 1 else -l[k]
        for pp in P['pend'][:]:
            p, psl = pp
            if (x == 1 and l[k] <= p) or (x == -1 and h[k] >= p):
                P['pend'].remove(pp)
                if openn() >= MAXOPEN or (PAUSEALL and paused(k)): skipped += 1; continue
                if DEEP and P.get('deep_lead') is not None and abs(p - P['deep_lead']) < 1e-9:
                    P['trades'].append([p, p + TPB * P.get('mult', 1) * x, 'lead', psl, k]); entries += 1; continue
                P['trades'].append([p, p + (LTP if LTP else (2 * TPB if P['trades'] else TPB)) * P.get('mult', 1) * x, 'limit', psl, k]); entries += 1
        if TSTOP or ZSTOP:
            for tr in P['trades'][:]:
                if (TSTOP and k - tr[4] >= TSTOP * 12) or (ZSTOP and k > P['zend']):
                    TLOG.append((tr[4], k, (c[k] - tr[0]) * x - 0.2, 'time')); P['trades'].remove(tr); closed += (c[k] - tr[0]) * x - 0.2; stops += 1
        for tr in P['trades'][:]:
            if len(tr) > 3 and tr[3] is not None and ((x == 1 and l[k] <= tr[3]) or (x == -1 and h[k] >= tr[3])):
                P['trades'].remove(tr); closed += (tr[3] - tr[0]) * x - 0.2; stops += 1; STOPLOG.append((k, x, tr[3], tr[2]))
                P['pend'] = [q for q in P['pend'] if q[1] != tr[3]]
        if STOPMODE and P.get('stp_set') is not None: stp = P['stp_set']
        elif LINESL and P.get('se1') is not None:      # owner 24 Dec: stop $LINESL beyond the zone line (sell: above the line, buy: below)
            stp = P['L'] - LINESL * x
            if (P['se1'] - stp) * x < 5: stp = P['se1'] - 20 * x        # entry already past that level: plain $20 stop
        else: stp = P['se1'] - C50 * x if P.get('se1') is not None else None
        if (C50 or LINESL or STOPMODE) and P['trades'] and stp is not None and ((x == 1 and l[k] <= stp) or (x == -1 and h[k] >= stp)):
            cp = stp                     # owner 24 Dec: close all at $50 from the set's 1st entry, then same strategy with TPs x2
            for tr in P['trades']: closed += (cp - tr[0]) * x - 0.2; c50_loss[0] += 1
            if REIN and not P.get('rein'): REQ.extend([tr[0], tr[1], x, k, P] for tr in P['trades'])
            c50_log.append((str(ix[k])[:16], 'BUY' if x == 1 else 'SELL', round(cp, 2), len(P['trades']), P['n']))
            P['trades'] = []; P['pend'] = []; P['mult'] = MULT; P['state'], P['tpb'] = 'wait_red', k
            if RECOVER and not P.get('orphan'): P['recover'] = k; P['on'] = True
            if STOPFLIP and not P.get('orphan'):          # owner 24 Dec: price back at the stop = likely the other way -> trade the opposite
                x = -x; P['x'] = x; P['best'] = h[k] if x == 1 else -l[k]; P['E1'] = c[k]; P['recover'] = k; P['on'] = True
                if STOPFLIP == 2: new_set(P, k, x, 'lead'); entries += 1; P['state'] = 'hold'
        if BETP and P['trades'] and P.get('se1') is not None:
            # owner 24 Dec: a limit opened (2+ trades) or an opposite trade is open on the account -> all trades TP at the 1st entry
            opp = any(Q['x'] != x and Q['trades'] for Q in plays if Q is not P)
            if (len(P['trades']) >= 2 or opp) and (c[k] - P['se1']) * x < 0:
                for tr in P['trades']: tr[1] = P['se1'] if (P['se1'] - tr[0]) * x > 0 else tr[1]
                if len(P['trades']) == 1 and opp and abs(P['trades'][0][0] - P['se1']) < 1e-9: P['trades'][0][1] = P['se1']
        for tr in P['trades'][:]:
            if (x == 1 and h[k] >= tr[1]) or (x == -1 and l[k] <= tr[1]):
                TLOG.append((tr[4], k, (tr[1] - tr[0]) * x - 0.2, 'tp')); P['trades'].remove(tr); closed += (tr[1] - tr[0]) * x - 0.2; won += (tr[1] - tr[0]) * x > 0; be[0] += (tr[1] - tr[0]) * x <= 0
                if tr[2] == 'lead': P['state'], P['tpb'] = 'wait_red', k; P['mult'] = 1
        if OBS and k <= P['zend'] and not P.get('orphan'):     # observe every opposite confirm across the line, taken or not
            _oe = DN if x == 1 else UP; _oc = (lambda j: c[j] < o[j]) if x == 1 else (lambda j: c[j] > o[j])
            _oth = (c[k] < P['L']) if x == 1 else (c[k] > P['L'])
            if _oe(k) and _oth: P['obe'] = k
            elif P.get('obe') is not None and k >= P['obe'] + ss.ENGOFF and _oc(k) and _oc(k - 1) and _oc(k - 2):
                OBSLOG.append((k, P['n'], x, bool(P['trades']), any((c[k] - tr[0]) * x < 0 for tr in P['trades']), P['on'])); P['obe'] = None
        if SWITCH and (P['trades'] or (SWFREE and (P['on'] or SWFREE_ALL))) and k <= P['zend'] and not P.get('orphan'):
            oeng = DN if x == 1 else UP; ocol = (lambda j: c[j] < o[j]) if x == 1 else (lambda j: c[j] > o[j])
            inloss = any((c[k] - tr[0]) * x < 0 for tr in P['trades']) or (SWFREE and not P['trades'])   # SWFREE (owner 24 Dec): flip even with no trade open
            B = P.get('base'); atbase = B is not None and l[k] <= B + 1 and h[k] >= B - 1
            # SWITCH=1: opposite engulfing anywhere while in loss; SWITCH=2 (owner 23 Dec): the engulfing is AT the low the buy came from
            # SWITCH=3 (owner 23 Dec): the opposite sign forms on the OTHER side of the zone line (buy above a sell zone's line)
            other = (c[k] < P['L']) if x == 1 else (c[k] > P['L'])
            if HEDGE and P.get('se1') is not None and ((x == 1 and l[k] <= P['se1'] - HEDGE) or (x == -1 and h[k] >= P['se1'] + HEDGE)): P['armed'] = True
            if SWITCH_MODE == 4: other = bool(P.get('armed')); inloss = True     # owner 24 Dec: at the stop level hold, look for the opposite trade
            if oeng(k) and inloss and (SWITCH_MODE == 1 or (SWITCH_MODE == 2 and atbase) or (SWITCH_MODE in (3, 4) and other)): P['oe'] = k
            elif P['oe'] is not None and k >= P['oe'] + ss.ENGOFF and ocol(k) and ocol(k - 1) and ocol(k - 2) and \
                    (SWITCH_MODE != 2 or ((c[k] > l[P['oe']:k].min()) if x == 1 else (c[k] < h[P['oe']:k].max()))):
                if DEEP:
                    P['opp'] = c[k] + DEEP * x; P['oe'] = None      # opposite sell (for buys) waits $DEEP above; old side closes only when it fills
                elif KEEPOLD:
                    plays.append(dict(P, trades=P['trades'], pend=[], reent=[], on=False, started=True, done=False, oe=None, orphan=True, n=P['n'] + 1000))
                else:
                    for tr in P['trades']:
                        pl = (c[k] - tr[0]) * x - 0.2; closed += pl; sw_loss += pl < 0
                        TLOG.append((tr[4], k, pl, 'switch'))
                    if REIN == 'all' and not P.get('rein'): REQ.extend([tr[0], tr[1], x, k, P] for tr in P['trades'] if (c[k] - tr[0]) * x < 0)
                if DEEP: continue
                SWLOG.append((str(ix[k])[:16], 'to SELL' if x == 1 else 'to BUY', round(c[k], 2), round(P['base'], 2))); switches += 1; x = -x; P['x'] = x
                oe_bar = P['oe']; P['E1'] = c[k]; P['best'] = max(h[k] if x == 1 else -l[k], c[k] * x); P['on'] = True; P['state'] = 'hold'; P['oe'] = None
                P['trades'] = []; P['reent'] = []; P['wstart'] = oe_bar; P['newbase'] = False; new_set(P, k, x, 'lead'); entries += 1
                continue
        if P['on'] and RECANY and P.get('recover') is not None and k >= P['recover'] + 3 and up(k) and up(k - 1) and up(k - 2):
            new_set(P, k, x, 'lead'); entries += 1; P['state'] = 'hold'          # owner 24 Dec: after a stop, ANY 3 candles our way (no engulfing)
        elif P['on']:
            if P['state'] == 'wait_red' and k > P['tpb'] and (dn(k) if not PULLFIRST else ((l[k] <= P['best'] - RETR) if x == 1 else (-h[k] <= P['best'] - RETR))):
                P['state'] = 'wait_eng'; P['pb'] = k                   # PULLFIRST: price first comes $RETR from the best price
            elif P['state'] == 'wait_eng' and PULLFIRST and k <= P['pb']: pass
            elif P['state'] == 'wait_eng' and k > P['tpb'] and eng(k): P['state'], P['eb'] = 'wait3', k
            elif P['state'] == 'wait3' and eng(k) and k > P['eb']: P['eb'] = k
            elif P['state'] == 'wait3' and k >= P['eb'] + ss.ENGOFF and up(k) and up(k - 1) and up(k - 2) and c[k] * x < P['best'] and c[k] * x <= P['best'] - RETR:
                if openn() < MAXOPEN and not paused(k):
                    new_set(P, k, x, 'lead'); entries += 1
                else: skipped += 1
                P['state'] = 'hold'
        P['best'] = max(P['best'], h[k] if x == 1 else -l[k])
        if not P['on'] and not P['trades'] and not P['reent'] and P.get('relook') is None: P['done'] = True; P['done_k'] = k
    if REIN:                       # owner 24 Dec: with 0 or 1 trade open, re-enter closed losing trades when price is back at their price
        for q in REQ[:]:
            pq, tq, xq, kq, Pq = q
            if k > kq + 288: REQ.remove(q); continue
            if k > kq and openn() <= 1 and ((xq == 1 and l[k] <= pq) or (xq == -1 and h[k] >= pq)):
                REQ.remove(q); rein_n[0] += 1; entries += 1
                plays.append(dict(Pq, trades=[[pq, tq, 're', None, k]], pend=[], reent=[], on=False, started=True, done=False, oe=None,
                                  orphan=True, rein=True, relook=None, recover=None, late=None, se1=pq, n=9000 + rein_n[0]))
    maxopen_seen = max(maxopen_seen, openn())
    SNAP[k] = [(P['n'], round(tr[0], 2), tr[2]) for P in plays for tr in P['trades']]  # WORSTDUMP
    FLOAT[k] = sum(((l[k] if P['x'] == 1 else h[k]) - tr[0]) * P['x'] - 0.2 for P in plays for tr in P['trades'])
    EQ[k] = closed + sum(((l[k] if P['x'] == 1 else h[k]) - tr[0]) * P['x'] - 0.2 for P in plays for tr in P['trades'])
EQ[k1 + 1:] = EQ[k1]; E = EQ[k0:k1 + 1]; dd = (np.maximum.accumulate(np.maximum(E, 0)) - E).max()
kw = k0 + int(np.argmax(np.maximum.accumulate(np.maximum(E, 0)) - E)); print('worst moment', ix[kw], 'open', SNAP.get(kw))
print('max open floating loss $', round(-FLOAT.min()), 'at', ix[int(FLOAT.argmin())])
print('switch log', SWLOG)
print('night entries skipped', late_skipped[0], 'taken later at a better price', late_taken[0])
print('$50 closes', len(c50_log), 'trades closed', c50_loss[0], c50_log)
print('line revisits taken', relooks_taken)
print('switches', switches, '| trades closed at a loss by a switch', sw_loss)
print('SL', SL, '| stops hit', stops, '| take profits', won, f'| win rate {won/(won+stops)*100:.0f}%' if won + stops else '')
print(f"NLIM {NLIM} PULLFIRST {int(PULLFIRST)} RETR {RETR:.0f} MAXOPEN {MAXOPEN}: entries {entries} | won {won} | skipped (account full) {skipped} | still open {openn()} | most open at once {maxopen_seen}"
      f" | net internal {closed:.0f} | biggest drop ${dd:.0f} | safe 1.5x ${dd*1.5:.0f}")

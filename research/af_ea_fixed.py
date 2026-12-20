"""A-F G1/G2 EA, FIXED by Claude (20 Dec 2026) from Meta AI's v2. Python twin of mt5/CastimofxAF_GG.mq5.

Fixes vs Meta AI v2:
 1. No freezing: A-F is checked on the LAST 6 RSI swings after every new swing (rolling), so new
    structures always appear; a new OPPOSITE structure takes over (newest leads); a new same-side
    structure replaces one that has not swept E yet.
 2. G1 / G2 are the small lows (5-bar fractal) right after the sweep, not late RSI swings.
 3. Race after G1: G1 broken before price gets back to F (or breaks the high just before G1)
    -> Model 1, G2 = next small low below G1; zone = G2 once price is back below G2.
    Otherwise Model 2: zone = G1 (buy in memory) AND sell above F (small low, higher high above F,
    break of that low = SELL).
 4. Below the zone: H = REAL RSI swing high (68 then 32) under the zone; buy when price breaks H.
    Lower highs just replace H (no trade until a break).
 5. Stop $10, TP $40, 0.01 lot, one trade at a time; ONE re-entry only after a stop: at the same
    price or at the break of the next small high (mirror for sells).
Ticks per bar: Open, Low/High (Low first on an up bar), Close. Buy at ask = bid + spread.
Usage: python research/af_ea_fixed.py 2026.08
"""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, 'research')
from meta_ea_test import load

SL, TP, HI, LO, PER, FR = 10.0, 40.0, 68.0, 32.0, 14, 2


class Setup:
    def __init__(s, d, pts, t):
        s.d = d; s.pts = pts; s.E = pts[4]; s.F = pts[5]; s.born = t
        s.stage = 1        # 1 wait sweep E, 2 swept, 3 G1 fixed (race), 4 M1 wait G2, 5 wait back below G2,
        s.runLow = None    # 6 zone live (buy hunt), 99 done
        s.G1 = s.G2 = s.zone = None; s.raceHigh = s.F; s.lastSmallHigh = None
        s.H = None; s.zoneT = None; s.model = 0
        s.m2 = 0; s.m2Low = None; s.m2PrevHigh = None   # Model 2 sell above F


class EA:
    def __init__(s):
        s.cH = s.cL = 0.0; s.hasH = s.hasL = False; s.cHt = s.cLt = None
        s.swings = []            # (kind 'H'/'L', price, bar)
        s.set = None
        s.pos = None; s.trades = []; s.log = []
        s.re = None              # dict(dir, price, high) after a stop

    def L(s, t, m): s.log.append((t, m))

    # ---------- bar events ----------
    def rsi_bar(s, rsi, hi, lo, i, t):
        if rsi >= HI:
            if not s.hasH or hi > s.cH: s.cH, s.cHt = hi, i
            s.hasH = True
            if s.hasL: s.hasL = False; s.new_swing('L', s.cL, s.cLt, t)
        if rsi <= LO:
            if not s.hasL or lo < s.cL: s.cL, s.cLt = lo, i
            s.hasL = True
            if s.hasH: s.hasH = False; s.new_swing('H', s.cH, s.cHt, t)

    def new_swing(s, k, p, bar, t):
        s.swings.append((k, p, bar))
        a = s.set
        # H for the buy hunt (real RSI swing high in setup space, made after the zone went live)
        if a and a.stage == 6:
            xk = 'H' if a.d > 0 else 'L'
            if k == xk and bar >= a.zoneT and a.d * p < a.zone:
                a.H = a.d * p; s.L(t, '%s H=%.2f (zone %.2f)' % (s.nm(a.d), p, a.d * a.zone))
        if len(s.swings) < 6: return
        k6 = s.swings[-6:]; kinds = ''.join(x[0] for x in k6); v = [x[1] for x in k6]
        for d, pat in ((1, 'LHLHLH'), (-1, 'HLHLHL')):
            if kinds != pat: continue
            ok = (v[0] < v[2] < v[4] and v[1] < v[3] < v[5]) if d > 0 else (v[0] > v[2] > v[4] and v[1] > v[3] > v[5])
            if not ok: continue
            if a is None or a.d != d or a.stage in (1, 99):
                s.set = Setup(d, [d * x for x in v], t)
                s.L(t, '%s A-F  E=%.2f F=%.2f' % (s.nm(d), v[4], v[5]))

    def fractal(s, h, l, c, t):  # c = centre bar
        """bar c is a 5-bar fractal (2 each side); called once bars c+1, c+2 closed."""
        a = s.set
        for d in (1, -1):
            # small high / low in d-space
            if d > 0:
                isH = h[c] > max(h[c - 2:c].max(), h[c + 1:c + 3].max()); vH = h[c]
                isL = l[c] < min(l[c - 2:c].min(), l[c + 1:c + 3].min()); vL = l[c]
            else:
                isH = l[c] < min(l[c - 2:c].min(), l[c + 1:c + 3].min()); vH = -l[c]
                isL = h[c] > max(h[c - 2:c].max(), h[c + 1:c + 3].max()); vL = -h[c]
            # re-entry: next small high after a stop
            if s.re and s.re['dir'] == d and isH and c > s.re['bar']:
                if s.re['high'] is None: s.re['high'] = vH
            if not a or a.d != d: continue
            if isH and a.stage in (2, 3):
                a.lastSmallHigh = vH
            if isL and a.stage == 2 and vL < a.E:
                a.G1 = vL; a.stage = 3
                a.raceHigh = min(a.F, a.lastSmallHigh) if a.lastSmallHigh is not None else a.F
                s.L(t, '%s G1=%.2f' % (s.nm(d), d * vL))
            elif isL and a.stage == 4 and vL < a.G1:
                a.G2 = vL; a.stage = 5; s.L(t, '%s M1 G2=%.2f' % (s.nm(d), d * vL))
            # Model 2 sell above F (in setup space: small low, then higher high above F, break of low)
            if a.model == 2 and a.m2 in (1, 2, 3):
                if isL and a.m2 in (1, 2, 3) and (a.m2 == 1 or a.m2 == 2):
                    a.m2Low = vL; a.m2 = 2
                elif isH and a.m2 == 2 and vH > a.F and (a.m2PrevHigh is None or vH > a.m2PrevHigh):
                    a.m2 = 3; s.L(t, '%s M2 higher high %.2f, sell on break %.2f' % (s.nm(d), d * vH, d * a.m2Low))
                if isH: a.m2PrevHigh = vH if a.m2PrevHigh is None else max(a.m2PrevHigh, vH)

    # ---------- ticks ----------
    def open(s, d, bid, spr, t, why, re_ok=True):
        if s.pos: return False
        e = bid + spr if d > 0 else bid
        s.pos = dict(d=d, e=e, sl=e - d * SL, tp=e + d * TP, t=t, why=why, re_ok=re_ok)
        s.L(t, 'OPEN %s %s at %.2f' % ('BUY' if d > 0 else 'SELL', why, e))
        return True

    def broker(s, bid, spr, t, bar):
        p = s.pos
        if not p: return
        px = bid if p['d'] > 0 else bid + spr
        if (px - p['sl']) * p['d'] <= 0: x, why = p['sl'], 'SL'
        elif (px - p['tp']) * p['d'] >= 0: x, why = p['tp'], 'TP'
        else: return
        s.trades.append(dict(open=p['t'], close=t, d=p['d'], why=p['why'], e=p['e'], x=x,
                             pnl=(x - p['e']) * p['d'], end=why))
        s.pos = None
        s.re = dict(dir=p['d'], price=p['e'], high=None, bar=bar) if (why == 'SL' and p['re_ok']) else None

    def tick(s, bid, spr, t):
        if s.re and not s.pos:
            d = s.re['dir']
            if d * bid >= d * s.re['price'] or (s.re['high'] is not None and d * bid > s.re['high']):
                s.open(d, bid, spr, t, 're-entry', re_ok=False); s.re = None; return
        a = s.set
        if not a or a.stage == 99: return
        x = a.d * bid
        if a.stage == 1 and x < a.E:
            a.stage = 2; a.runLow = x
        if a.stage == 2:
            a.runLow = min(a.runLow, x)
            if x >= a.F:       # back to F before a G1 formed -> Model 2 with G1 = lowest since sweep
                a.G1 = a.runLow; s.model2(a, t)
        elif a.stage == 3:
            if x < a.G1: a.stage = 4; a.model = 1; s.L(t, '%s M1: G1 broken first' % s.nm(a.d))
            elif x > a.raceHigh: s.model2(a, t)
        elif a.stage == 5 and x < a.G2:
            a.stage = 6; a.zone = a.G2; a.zoneT = s.bar; a.H = None
            s.L(t, '%s zone live below G2 %.2f' % (s.nm(a.d), a.d * a.G2))
        if a.model == 2:
            if a.m2 == 3 and x < a.m2Low:
                a.m2 = 4
                if s.re is None: s.open(-a.d, bid, spr, t, 'M2 sell above F' if a.d > 0 else 'M2 buy below F')
            if a.stage == 7 and x < a.G1:
                a.stage = 6; a.zone = a.G1; a.zoneT = s.bar; a.H = None
                s.L(t, '%s zone live below G1 %.2f' % (s.nm(a.d), a.d * a.G1))
        if a.stage == 6 and a.H is not None and x > a.H and x < a.zone:
            if s.re is None and s.open(a.d, bid, spr, t, 'buy below zone' if a.d > 0 else 'sell above zone'):
                a.stage = 99

    def model2(s, a, t):
        a.model = 2; a.stage = 7; a.m2 = 1
        s.L(t, '%s M2: back up first, G1 %.2f kept' % (s.nm(a.d), a.d * a.G1))

    @staticmethod
    def nm(d): return 'BUY' if d > 0 else 'SELL'


def rsi_arr(c):
    d = np.diff(c, prepend=c[0]); g = np.clip(d, 0, None); l = np.clip(-d, 0, None)
    A = np.full(len(c), np.nan); B = A.copy()
    A[PER] = g[1:PER + 1].mean(); B[PER] = l[1:PER + 1].mean()
    for i in range(PER + 1, len(c)):
        A[i] = (A[i - 1] * (PER - 1) + g[i]) / PER; B[i] = (B[i - 1] * (PER - 1) + l[i]) / PER
    with np.errstate(divide='ignore', invalid='ignore'):
        return 100 - 100 / (1 + A / B)


def run(month):
    df, start = load(month)
    h, l, c, o = (df[k].to_numpy(float) for k in ('high', 'low', 'close', 'open'))
    rsi = rsi_arr(c)
    ea = EA(); peak = 0.0; maxdd = 0.0; low = 0.0
    for i in range(len(df)):
        t = df.t.iat[i]
        if t < start: continue
        spr = df.spread.iat[i] * 0.01
        wk = t.dayofweek <= 4
        ea.bar = i
        path = [o[i], l[i], h[i], c[i]] if c[i] >= o[i] else [o[i], h[i], l[i], c[i]]
        for k, px in enumerate(path):
            ea.broker(px, spr, t, i)
            if not wk: continue
            if k == 0:
                if rsi[i - 1] == rsi[i - 1]: ea.rsi_bar(rsi[i - 1], h[i - 1], l[i - 1], i - 1, t)
                ea.fractal(h, l, i - 3, t)
            ea.tick(px, spr, t)
            closed = sum(x['pnl'] for x in ea.trades)
            op = 0.0
            if ea.pos:
                p = ea.pos; op = (px - p['e']) if p['d'] > 0 else (p['e'] - px - spr)
            eq = closed + op; peak = max(peak, eq); maxdd = max(maxdd, peak - eq); low = min(low, eq)
    if ea.pos:
        p = ea.pos; last = c[-1]
        ea.trades.append(dict(open=p['t'], close=df.t.iat[-1], d=p['d'], why=p['why'], e=p['e'],
                              x=last, pnl=(last - p['e']) * p['d'], end='open at end'))
    return ea, maxdd, low


if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else '2026.08'
    ea, maxdd, low = run(m)
    if '-v' in sys.argv:
        for t, msg in ea.log: print(t, msg)
    print('A-F:', sum(' A-F ' in x[1] for x in ea.log), ' G1:', sum(' G1=' in x[1] for x in ea.log),
          ' M1:', sum('M1: G1 broken' in x[1] for x in ea.log), ' M2:', sum('M2: back' in x[1] for x in ea.log))
    t = pd.DataFrame(ea.trades)
    if len(t):
        t['side'] = t.d.map({1: 'BUY', -1: 'SELL'})
        print(t[['open', 'side', 'why', 'e', 'x', 'pnl', 'end']].to_string(index=False, float_format='%.2f'))
        print('trades', len(t), 'wins', (t.pnl > 0).sum(), 'net %.2f' % t.pnl.sum(),
              'maxDD %.2f' % maxdd, 'lowest %.2f' % low)

"""FRESH standalone test of the owner-approved picture (20 Dec 2026). Uses no other strategy code.

BUY (sell = mirror), M1, RSI 14, lines 68 / 32:
 1. Staircase A < C < E (lows) and B < D < F (highs) from RSI swings.
 2. G1: the next low after F takes out E.
 3. H: the next high after G1. The OLD buy (wick above H) must FAIL: price falls below G1 first.
    If H breaks first, the old buy happened -> forget this setup.
 4. G2: the next swing low (below G1). Price bounces, then comes back BELOW G2.
 5. Under G2: small high h (3-bar pivot, below G2), small pullback i, wick breaks h = BUY at h.
Trade: stop $10 (spread $0.20), targets $20-$60, checked one by one. Setups live up to 90 days.

python research/picture_fresh.py
"""
import sys
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from castimofx import load_csv

HI, LO, PIV, MEM, SP, SL = 68.0, 32.0, 3, 90 * 1440, 0.20, 10.0
TPS = (20, 30, 40, 50, 60)


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0]); up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    out = np.full(len(c), 50.0); au, ad = up[1:n + 1].mean(), dn[1:n + 1].mean()
    for t in range(n + 1, len(c)):
        au = (au * (n - 1) + up[t]) / n; ad = (ad * (n - 1) + dn[t]) / n
        out[t] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    return out


def swings(h, l, r):
    """Alternating swings: a high = top of a leg where RSI reached 68, known when RSI next reaches 32 (low mirror).
    Returns list of (kind, price, bar_of_extreme, bar_known)."""
    out, state, ep, ei, seen = [], None, 0.0, 0, False
    for t in range(len(h)):
        if state is None:
            if r[t] >= HI: state, ep, ei, seen = 'up', h[t], t, True
            elif r[t] <= LO: state, ep, ei, seen = 'dn', l[t], t, True
            continue
        if state == 'up':
            if h[t] > ep: ep, ei = h[t], t
            if r[t] >= HI: seen = True
            if r[t] <= LO and seen:
                out.append(('H', ep, ei, t)); k = ei + int(np.argmin(l[ei:t + 1]))
                state, ep, ei, seen = 'dn', l[k], k, True
        else:
            if l[t] < ep: ep, ei = l[t], t
            if r[t] <= LO: seen = True
            if r[t] >= HI and seen:
                out.append(('L', ep, ei, t)); k = ei + int(np.argmax(h[ei:t + 1]))
                state, ep, ei, seen = 'up', h[k], k, True
    return out


def setups(df):
    h, l, c = (df[k].to_numpy(float) for k in ('high', 'low', 'close'))
    sw = swings(h, l, rsi(c))
    known = {}
    for s in sw:
        known.setdefault(s[3], []).append(s)
    ph, pl = {}, {}
    for i in range(PIV, len(h) - PIV):
        if h[i] == h[i - PIV:i + PIV + 1].max(): ph[i + PIV] = (i, h[i])
        if l[i] == l[i - PIV:i + PIV + 1].min(): pl[i + PIV] = (i, l[i])
    trades, seen_f, hist = [], set(), []
    active = []
    for t in range(len(h)):
        new = known.get(t, [])
        for s in new:
            hist.append(s)
            if len(hist) >= 6:
                k6 = hist[-6:]; kinds = ''.join(x[0] for x in k6); p = [x[1] for x in k6]
                for d, pat in ((1, 'LHLHLH'), (-1, 'HLHLHL')):
                    ok = kinds == pat and ((p[0] < p[2] < p[4] and p[1] < p[3] < p[5]) if d == 1
                                           else (p[0] > p[2] > p[4] and p[1] > p[3] > p[5]))
                    if ok and (d, k6[5][2]) not in seen_f:
                        seen_f.add((d, k6[5][2]))
                        active.append(dict(d=d, E=p[4], F=p[5], st='g1', born=t, times={'F': k6[5][2]}))
        keep = []
        for a in active:
            d = a['d']; lowk, highk = ('L', 'H') if d == 1 else ('H', 'L')
            below = (lambda x, y: x < y) if d == 1 else (lambda x, y: x > y)
            lo_t, hi_t = (l[t], h[t]) if d == 1 else (h[t], l[t])
            if t - a['born'] > MEM:
                continue
            st = a['st']
            if st == 'g1':
                for s in new:
                    if s[0] == highk and below(a['F'], s[1]): a['F'] = s[1]          # higher F
                    elif s[0] == lowk:
                        if below(s[1], a['E']): a['G1'], a['st'] = s[1], 'h'; a['times']['G1'] = s[2]
                        else: a['st'] = 'dead'                                      # no sweep: a newer staircase
            elif st == 'h':
                for s in new:
                    if s[0] == highk: a['H'], a['st'] = s[1], 'old'
            elif st == 'old':
                if below(a['H'], hi_t): a['st'] = 'dead'                            # old buy worked: forget
                elif below(lo_t, a['G1']): a['st'] = 'g2'                            # old buy failed
            elif st == 'g2':
                for s in new:
                    if s[0] == lowk: a['G2'], a['st'] = s[1], 'back'; a['times']['G2'] = s[2]
            elif st == 'back':
                if below(lo_t, a['G2']): a['st'], a['hh'], a['ii'] = 'struct', None, None
            elif st == 'struct':
                hh, ii = a['hh'], a['ii']
                if hh and ii and ii[0] > hh[0] and below(hh[1], hi_t):
                    trades.append(dict(d=d, bar=t, entry=hh[1], G2=a['G2'], F=a['F'], times=a['times']))
                    a['st'] = 'dead'
                else:
                    p_ = (ph if d == 1 else pl).get(t); q_ = (pl if d == 1 else ph).get(t)
                    if p_ and below(p_[1], a['G2']): a['hh'], a['ii'] = p_, None
                    if q_ and a['hh'] and q_[0] > a['hh'][0]: a['ii'] = q_
            if a['st'] != 'dead':
                keep.append(a)
        active = keep
    return trades


def outcome(h, l, t, d, entry, tp):
    e = entry + (SP if d == 1 else 0); stop, tgt = e - d * SL, e + d * tp
    for k in range(t, min(len(h), t + 2880)):
        if (l[k] <= stop) if d == 1 else (h[k] + SP >= stop): return -SL
        if k > t and ((h[k] >= tgt) if d == 1 else (l[k] + SP <= tgt)): return tp
    return None


if __name__ == '__main__':
    for fp, start in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-01'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-01')):
        df = load_csv(fp); h, l = df.high.to_numpy(float), df.low.to_numpy(float)
        tr = [x for x in setups(df) if df.index[x['bar']] >= pd.Timestamp(start)]
        b = sum(1 for x in tr if x['d'] == 1)
        print(f'\n{fp}: {len(tr)} trades ({b} buys, {len(tr) - b} sells), stop ${SL:.0f}')
        for tp in TPS:
            res = [outcome(h, l, x['bar'], x['d'], x['entry'], tp) for x in tr]
            v = [r for r in res if r is not None]
            be = 100 * SL / (SL + tp)
            print(f'  TP ${tp}: win {100*np.mean([r > 0 for r in v]):4.0f}%  (break-even {be:.0f}%)  net ${sum(v):+.0f}')
        print('  examples (server time):')
        for x in tr[:8]:
            print(f"    {'BUY ' if x['d']==1 else 'SELL'} {df.index[x['bar']]}  at {x['entry']:.2f}  G2 {x['G2']:.2f}  "
                  f"G1 at {df.index[x['times']['G1']]}  G2 at {df.index[x['times']['G2']]}  TP50: {outcome(h, l, x['bar'], x['d'], x['entry'], 50)}")

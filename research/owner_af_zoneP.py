"""Owner (1 Dec 2026): the zone between the B line and the take-profit point P is FERTILE: take extra entries there.
Main A-F setups = the best clean combo (owner_af_search). After the main entry, until price reaches P (= B + $p) or the
main stop level (B - $30) or `hours`, look for extra entries on M1 (BUY side, SELL mirrors), price must be between B and P:
  dip    = RSI14 <= 40 then crosses back above 40
  3green = 3 green candles with the MA10 inside them
  hammer = lower wick >= 2x body
  ma     = candle low touches the MA10 and closes green above it
Extra trade: entry at the candle close, stop $s below the B line, target P. Several extras may run together.
Judged on 2026 H1 / 2026 H2 / 2025 Jan-Jul. 0.01, $0.10 cost."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_af_more as M, research.owner_levels as O, research.wonder as W
K = dict(lo=35, hi=65, skip=((12, 15),), ac_min=3, reentry=2, away=10)

def extras(m1, st, kind, p=20.0, s=3.0, hours=6, gap=5):
    b = O.bars(m1, 1); o, h, l, c, ma = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); t = b.index
    r = W.rsi(c); sp = m1.sp.reindex(b.index).fillna(0).to_numpy(); out = []
    for q in st.itertuples():
        d, B = q.d, q.line; P = B + d * p; stopm = B - d * 30; j0 = t.searchsorted(q.t) + 1; last = -10**9; armed = False
        for j in range(j0, min(j0 + hours * 60, len(t) - 1)):
            if (d == 1 and (h[j] >= P or l[j] <= stopm)) or (d == -1 and (l[j] <= P or h[j] >= stopm)): break
            inside = (B < c[j] < P) if d == 1 else (P < c[j] < B)
            if d == 1: armed = armed or r[j] <= 40
            else: armed = armed or r[j] >= 60
            hit = False
            if kind == 'dip': hit = armed and ((r[j - 1] <= 40 < r[j]) if d == 1 else (r[j - 1] >= 60 > r[j]))
            elif kind == '3green': hit = all((c[k] - o[k]) * d > 0 for k in (j - 2, j - 1, j)) and any(l[k] <= ma[k] <= h[k] for k in (j - 2, j - 1, j))
            elif kind == 'hammer':
                wick = (min(o[j], c[j]) - l[j]) if d == 1 else (h[j] - max(o[j], c[j])); hit = wick > 0 and wick >= 2 * abs(c[j] - o[j])
            elif kind == 'ma': hit = (l[j] <= ma[j] < c[j] and c[j] > o[j]) if d == 1 else (h[j] >= ma[j] > c[j] and c[j] < o[j])
            if hit and inside and j - last >= gap and not (12 <= t[j].hour <= 15):
                e = c[j] + (sp[j] if d == 1 else 0); out.append((t[j], d, e, B - d * s, P)); last = j
                if kind == 'dip': armed = False
    return out

def money(m1, ex, comm=0.10):
    mh, ml, ms, mt = m1.h.to_numpy(), m1.l.to_numpy(), m1.sp.to_numpy(), m1.index; res = []
    for tt, d, e, stop, P in ex:
        j = mt.searchsorted(tt) + 1
        hs = (ml[j:] <= stop) if d == 1 else (mh[j:] + ms[j:] >= stop); ht = (mh[j:] >= P) if d == 1 else (ml[j:] + ms[j:] <= P)
        a = int(np.argmax(hs)) if hs.any() else 10**9; b = int(np.argmax(ht)) if ht.any() else 10**9
        if a == b == 10**9: continue
        res.append(((P - e) * d if b < a else (stop - e) * d) - comm)
    res = np.array(res); return len(res), round(100 * (res > 0).mean()) if len(res) else 0, round(res.sum()) if len(res) else 0

if __name__ == '__main__':
    A.FILE = 'data/XAUUSDb_M1_2025-12_2026-11.csv'; m26 = A.load(); A.FILE = 'data/XAUUSDb_M1_2025-01_2025-08.csv'; m25 = A.load()
    P3 = [(m26, '2026-01-05', '2026-07-01'), (m26, '2026-07-01', '2026-11-26'), (m25, '2025-01-07', '2025-08-01')]
    ST = [M.setups(m, a, z, **K) for m, a, z in P3]
    for kind in ('dip', '3green', 'hammer', 'ma'):
        for p, s in ((20, 3), (20, 8), (30, 3)):
            r = [money(m, extras(m, st, kind, p=p, s=s)) for (m, _, _), st in zip(P3, ST)]
            print(f'{kind:7s} P=B+{p} stop B-{s}:', ' | '.join(f'{n} {w}% {v:+d}' for n, w, v in r), '| total', sum(x[2] for x in r))

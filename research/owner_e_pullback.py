"""Owner (1 Dec 2026): trade the PULLBACK FROM E (the reversal down from E back toward the B line) on the A-F shape.
Causal: swings from M1 RSI14 35/65. When swing C (low, below A by >= $5) is finished (RSI reaches 65) and price has broken
above B, the E leg is running. SELL triggers (mirror for the sell shape):
  hook   = RSI was >= 70, then crosses back below 65
  3red   = 3 red candles with the MA10 inside them, after RSI >= 70
  strong = strong bear candle (body >= 70% of range, range >= 20-bar average) after RSI >= 70
Only while price is still above B (the target zone). Skip 13:00-15:59. Check: +X before -X (M1), real data 2026 + 2025."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_abcdef as F, research.wonder as W

def swings(b, lo=35, hi=65):
    r = W.rsi(b.c.to_numpy()); H, L = b.h.to_numpy(), b.l.to_numpy(); t = b.index; out = []; st = 0; ext = et = None
    for i in range(20, len(r)):
        if st == 0:
            if r[i] <= lo: st, ext, et = -1, L[i], t[i]
            elif r[i] >= hi: st, ext, et = 1, H[i], t[i]
            continue
        if st == -1:
            if L[i] < ext: ext, et = L[i], t[i]
            if r[i] >= hi: out.append(('low', ext, et, i)); st, ext, et = 1, H[i], t[i]
        else:
            if H[i] > ext: ext, et = H[i], t[i]
            if r[i] <= lo: out.append(('high', ext, et, i)); st, ext, et = -1, L[i], t[i]
    return out, r

def entries(m1, S, E, ac_min=5.0, max_h=12):
    b = O.bars(m1, 1); sw, r = swings(b); o, h, l, c, m = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c', 'ma')); t = b.index
    rng = h - l; avg = pd.Series(rng).rolling(20).mean().to_numpy(); out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(2, len(sw)):
        A_, B_, C_ = sw[k - 2], sw[k - 1], sw[k]
        if C_[0] == 'low': d = -1; ok = A_[0] == 'low' and C_[1] < A_[1] - ac_min       # buy shape -> SELL the E pullback
        else: d = 1; ok = A_[0] == 'high' and C_[1] > A_[1] + ac_min                     # sell shape -> BUY its pullback
        if not ok: continue
        i0 = C_[3]; line = B_[1]
        if not (S <= t[i0] < E): continue
        broke = ob = False; got = {}
        for j in range(i0, min(i0 + max_h * 60, len(t))):
            if (d == -1 and h[j] > line) or (d == 1 and l[j] < line): broke = True
            if not broke: continue
            if (d == -1 and c[j] <= line) or (d == 1 and c[j] >= line): break             # already back at B: too late
            if (d == -1 and r[j] >= 70) or (d == 1 and r[j] <= 30): ob = True
            if not ob: continue
            if (d == -1 and r[j - 1] >= 65 > r[j]) or (d == 1 and r[j - 1] <= 35 < r[j]): got.setdefault('hook', j)
            if all((c[q] - o[q]) * d > 0 for q in (j - 2, j - 1, j)) and any(l[q] <= m[q] <= h[q] for q in (j - 2, j - 1, j)):
                got.setdefault('3red', j)
            if (c[j] - o[j]) * d >= 0.7 * rng[j] and rng[j] >= avg[j]: got.setdefault('strong', j)
            if len(got) == 3: break
        for name, j in got.items():
            if 13 <= t[j].hour <= 15: continue
            out.append(dict(kind=name, t=t[j], e=c[j], d=d, line=line, dist=abs(c[j] - line)))
    return pd.DataFrame(out)

if __name__ == '__main__':
    for f, S, E in (('data/XAUUSDb_M1_2025-12_2026-11.csv', '2026-01-05', '2026-11-26'), ('data/XAUUSDb_M1_2025-01_2025-08.csv', '2025-01-07', '2025-08-01')):
        A.FILE = f; m1 = A.load(); df = entries(m1, S, E)
        for name, g in df.groupby('kind'):
            res = {X: [x for x in (F.first_hit(m1, q.t, q.e, q.d, X) for q in g.itertuples()) if x is not None] for X in (5, 10, 20)}
            back = np.mean([F.first_hit(m1, q.t, q.e, q.d, max(q.dist, 1)) or False for q in g.itertuples()])
            print(S[:4], name, len(g), {X: round(100 * np.mean(v)) for X, v in res.items()}, 'reaches B before same $ against:', round(100 * back), '%  median dist', round(g.dist.median(), 1))

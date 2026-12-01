"""Owner (1 Dec 2026): BUY AT F instead of at the B line. Same A-B-C-E structure as owner_abcdef (A > C, E > B).
F zone = after E, price is UNDER the B line and RSI <= 30 (SELL mirrors). Entry triggers tried inside the F zone
(before price is back at the line, cancel below C or after 24 h):
  rsi30  = close of the first bar under the line with RSI <= 30
  hook   = close of the bar where RSI crosses back above 30 (still under the line)
  hammer = close of the first hammer (lower wick >= 2x body) after RSI <= 30
  strong = close of the first strong bull candle (body >= 70% of range, range >= 20-bar average) after RSI <= 30
Check: +X before -X from the entry (M1)."""
import sys, os; os.chdir('/home/user/Castimofx'); sys.path.insert(0, '.'); sys.argv = ['x', '2026']
import numpy as np, pandas as pd
import research.apostle as A, research.owner_levels as O, research.owner_abcdef as F, research.wonder as W

def entries(m1, S, E, max_h=24):
    b = O.bars(m1, 1); sw = O.make_lines(b); r = W.rsi(b.c.to_numpy())
    o, h, l, c = (b[x].to_numpy() for x in ('o', 'h', 'l', 'c')); t = b.index
    rng = h - l; avg = pd.Series(rng).rolling(20).mean().to_numpy(); out = []; S, E = pd.Timestamp(S), pd.Timestamp(E)
    for k in range(3, len(sw)):
        A_, B_, C_, E_ = sw[k - 3], sw[k - 2], sw[k - 1], sw[k]
        d = 1 if E_[0] == 'high' else -1
        ok = (A_[0] == 'low' and C_[1] < A_[1] and E_[1] > B_[1]) if d == 1 else (A_[0] == 'high' and C_[1] > A_[1] and E_[1] < B_[1])
        if not ok or not (S <= E_[2] < E): continue
        line, cc = B_[1], C_[1]; j = t.searchsorted(E_[2]) + 1; j_end = min(j + max_h * 60, len(t))
        got = {}; seen = False
        while j < j_end and len(got) < 4:
            if (d == 1 and l[j] < cc) or (d == -1 and h[j] > cc): break
            under = (c[j] < line) if d == 1 else (c[j] > line)
            if seen and not under: break                                   # back at the line: F is over
            os_ = r[j] <= 30 if d == 1 else r[j] >= 70
            if under and os_ and not seen: seen = True; got.setdefault('rsi30', j)
            if seen and under:
                if (r[j - 1] <= 30 < r[j]) if d == 1 else (r[j - 1] >= 70 > r[j]): got.setdefault('hook', j)
                body = (c[j] - o[j]) * d
                wick = (min(o[j], c[j]) - l[j]) if d == 1 else (h[j] - max(o[j], c[j]))
                if wick > 0 and wick >= 2 * abs(c[j] - o[j]): got.setdefault('hammer', j)
                if body > 0 and body >= 0.7 * rng[j] and rng[j] >= avg[j]: got.setdefault('strong', j)
            j += 1
        for name, jj in got.items(): out.append(dict(kind=name, t=t[jj], e=c[jj], d=d, line=line, month=t[jj].month))
    return pd.DataFrame(out)

if __name__ == '__main__':
    m1 = A.load(); df = entries(m1, '2026-01-05', '2026-11-26'); df.to_csv('research/owner_buyF_2026.csv', index=False)
    for name, g in df.groupby('kind'):
        res = {X: [x for x in (F.first_hit(m1, r.t, r.e, r.d, X) for r in g.itertuples()) if x is not None] for X in (5, 10, 20)}
        print(name, len(g), {X: round(100 * np.mean(v)) for X, v in res.items()})

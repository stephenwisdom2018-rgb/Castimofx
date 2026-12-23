"""Owner 23 Dec: for structures that CONTINUED, was there an engulfing in the move's direction AT THE ZONE (the broken
line), and for those that CAME BACK, an engulfing the other way? Zone = an engulfing candle whose range touches the
line (+-$1), from the break candle up to 6 candles (30 min) after it, before the outcome was decided.
'with' = engulfing in the direction of the break (continuation), 'against' = the opposite (coming back).
Oct-Dec 2026, M5, PIV 5. M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/engulf_at_zone.py"""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd
from owner_ae15 import load
b = st.m5(load()); o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); ix = b.index


def bull(k): return c[k - 1] < o[k - 1] and c[k] > o[k] and o[k] <= c[k - 1] and c[k] >= o[k - 1]
def bear(k): return c[k - 1] > o[k - 1] and c[k] < o[k] and o[k] >= c[k - 1] and c[k] <= o[k - 1]


rows = []
for m in ('2026-10', '2026-11', '2026-12'):
    for s in st.find(b, m):
        d = s['d']; L = s['low'][1]; R = abs(s['hi1'][1] - L); k = s['done']; res, rt = 'open', None
        if R < 1: continue
        for t in range(k + 1, min(len(c), k + 48)):
            ext = (L - l[t]) if d == 1 else (h[t] - L); back = (h[t] - L) if d == 1 else (L - l[t])
            if back >= R / 2: res, rt = 'came back', t; break
            if ext >= R: res, rt = 'continued', t; break
        if res == 'open': continue
        eng = 'none'
        for t in range(k, min(rt + 1, k + 7)):
            if not (l[t] <= L + 1 and h[t] >= L - 1): continue
            # drawing (d=1) breaks DOWN: 'with' = bearish engulfing, 'against' = bullish; mirror the other way
            if (bear(t) if d == 1 else bull(t)): eng = 'with'; break
            if (bull(t) if d == 1 else bear(t)): eng = 'against'; break
        rows.append(dict(res=res, eng=eng, side='break down' if d == 1 else 'break up', when=ix[k]))
t = pd.DataFrame(rows)
print(pd.crosstab(t.eng, t.res, margins=True))
print(pd.crosstab([t.side, t.eng], t.res))

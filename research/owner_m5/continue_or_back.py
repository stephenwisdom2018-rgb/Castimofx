"""After step 5 (price breaks the most recent low), did it CONTINUE (another box-size move beyond the line) or COME BACK
(half a box back over the line) first? Compared by features. Oct-Dec 2026, M5, PIV 5. Result 23 Dec 2026:
178 structures; break candle CLOSED beyond the line -> 53% continued (86 cases); only a WICK beyond -> 25% continued
(75% came back, 89 cases). Engulfing, size of the sweep, close back under the high: no difference.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/continue_or_back.py"""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd
from owner_ae15 import load
b = st.m5(load()); o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); rows = []
for m in ('2026-10', '2026-11', '2026-12'):
    for s in st.find(b, m):
        d = s['d']; L = s['low'][1]; R = abs(s['hi1'][1] - L); k = s['done']; res = 'open'
        if R < 1: continue
        for t in range(k + 1, min(len(c), k + 48)):
            ext = (L - l[t]) if d == 1 else (h[t] - L); back = (h[t] - L) if d == 1 else (L - l[t])
            if back >= R / 2: res = 'came back'; break
            if ext >= R: res = 'continued'; break
        rows.append(dict(res=res, body=(c[k] < L) if d == 1 else (c[k] > L)))
t = pd.DataFrame(rows); t = t[t.res != 'open']
print(t.groupby('body').res.value_counts().unstack())

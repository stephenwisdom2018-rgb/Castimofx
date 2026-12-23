"""Same as engulf_at_zone.py but the engulfing is looked for on the 15-MINUTE chart: M15 candles from the one holding the
5-minute break candle up to 3 M15 candles later (45 min), touching the line (+-$1), closed before the outcome was decided.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/engulf_m15.py"""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd
from owner_ae15 import load
df = load(); b = st.m5(df); ix = b.index
q = df.resample('15min').agg({'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'}).dropna()
O, Hq, Lq, C, qi = q.open.to_numpy(), q.high.to_numpy(), q.low.to_numpy(), q.close.to_numpy(), q.index
h, l = b.high.to_numpy(), b.low.to_numpy()
bull = lambda k: C[k - 1] < O[k - 1] and C[k] > O[k] and O[k] <= C[k - 1] and C[k] >= O[k - 1]
bear = lambda k: C[k - 1] > O[k - 1] and C[k] < O[k] and O[k] >= C[k - 1] and C[k] <= O[k - 1]
rows = []
for m in ('2026-10', '2026-11', '2026-12'):
    for s in st.find(b, m):
        d = s['d']; L = s['low'][1]; R = abs(s['hi1'][1] - L); k = s['done']; res, rt = 'open', None
        if R < 1: continue
        for t in range(k + 1, min(len(h), k + 48)):
            ext = (L - l[t]) if d == 1 else (h[t] - L); back = (h[t] - L) if d == 1 else (L - l[t])
            if back >= R / 2: res, rt = 'came back', t; break
            if ext >= R: res, rt = 'continued', t; break
        if res == 'open': continue
        j0 = qi.searchsorted(ix[k].floor('15min')); tend = ix[rt] + pd.Timedelta('5min'); eng = 'none'
        for j in range(j0, min(len(C), j0 + 4)):
            if qi[j] + pd.Timedelta('15min') > tend: break       # M15 candle must close before the outcome
            if not (Lq[j] <= L + 1 and Hq[j] >= L - 1): continue
            if (bear(j) if d == 1 else bull(j)): eng = 'with'; break
            if (bull(j) if d == 1 else bear(j)): eng = 'against'; break
        rows.append(dict(res=res, eng=eng, side='break down' if d == 1 else 'break up'))
t = pd.DataFrame(rows)
print(pd.crosstab(t.eng, t.res, margins=True)); print(pd.crosstab([t.side, t.eng], t.res))

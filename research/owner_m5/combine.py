"""Combine the come-back signs and look at more features (Oct-Dec 2026, M5 PIV 5 structures).
wick = break candle closed back inside the line; opp5 / opp15 = opposite engulfing at the line on M5 / M15
(as engulf_at_zone.py / engulf_m15.py). Extra: hour (server), RSI14 M5 at the break candle, box size R, how far the
break candle went beyond the line, size of the sweep (4) vs the box.
M1_FILE=data/XAUUSDb_M1_2025-12_2026-12.csv python research/owner_m5/combine.py"""
import sys; sys.path.insert(0, '.'); sys.path.insert(0, 'research'); sys.path.insert(0, 'research/owner_m5')
import structure1 as st, pandas as pd, numpy as np, picture_fresh as pf
from owner_ae15 import load
df = load(); b = st.m5(df); ix = b.index
o, h, l, c = (b[k].to_numpy() for k in ('open', 'high', 'low', 'close')); r5 = pf.rsi(c)
q = df.resample('15min').agg({'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last'}).dropna()
O, Hq, Lq, C, qi = q.open.to_numpy(), q.high.to_numpy(), q.low.to_numpy(), q.close.to_numpy(), q.index
B5 = lambda k: c[k-1] < o[k-1] and c[k] > o[k] and o[k] <= c[k-1] and c[k] >= o[k-1]
S5 = lambda k: c[k-1] > o[k-1] and c[k] < o[k] and o[k] >= c[k-1] and c[k] <= o[k-1]
B15 = lambda k: C[k-1] < O[k-1] and C[k] > O[k] and O[k] <= C[k-1] and C[k] >= O[k-1]
S15 = lambda k: C[k-1] > O[k-1] and C[k] < O[k] and O[k] >= C[k-1] and C[k] <= O[k-1]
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
        opp5 = any((l[t] <= L + 1 and h[t] >= L - 1) and (B5(t) if d == 1 else S5(t)) for t in range(k, min(rt + 1, k + 7)))
        j0 = qi.searchsorted(ix[k].floor('15min')); tend = ix[rt] + pd.Timedelta('5min'); opp15 = False
        for j in range(j0, min(len(C), j0 + 4)):
            if qi[j] + pd.Timedelta('15min') > tend: break
            if Lq[j] <= L + 1 and Hq[j] >= L - 1 and (B15(j) if d == 1 else S15(j)): opp15 = True; break
        rows.append(dict(res=res, wick=(c[k] >= L) if d == 1 else (c[k] <= L), opp5=opp5, opp15=opp15, hour=ix[k].hour,
                         rsi=r5[k] if d == 1 else 100 - r5[k], R=R, poke=((L - l[k]) if d == 1 else (h[k] - L)) / R,
                         sweep=abs(s['top'][1] - s['hi1'][1]) / R))
t = pd.DataFrame(rows); t['back'] = t.res == 'came back'
rate = lambda g: f"{g.back.mean()*100:.0f}% came back ({g.back.sum()}/{len(g)})"
print('all', rate(t))
for lab, msk in (('wick only', t.wick), ('opp engulf M5', t.opp5), ('opp engulf M15', t.opp15), ('opp engulf M5 or M15', t.opp5 | t.opp15),
                 ('wick + opp M5', t.wick & t.opp5), ('wick + opp M15', t.wick & t.opp15), ('wick + (M5 or M15)', t.wick & (t.opp5 | t.opp15))):
    print(f'{lab:22s}', rate(t[msk]))
print('\nmore features (all structures):')
for col, bins in (('rsi', [0, 20, 30, 40, 100]), ('R', [0, 5, 10, 20, 999]), ('poke', [0, .1, .25, .5, 99]), ('sweep', [0, .25, .5, 1, 99])):
    g = t.groupby(pd.cut(t[col], bins), observed=True).back.agg(['mean', 'count']); g['mean'] = (g['mean'] * 100).round(); print(col, g.to_dict('index'))
g = t.groupby(pd.cut(t.hour, [-1, 7, 13, 18, 24]), observed=True).back.agg(['mean', 'count']); g['mean'] = (g['mean'] * 100).round(); print('hour', g.to_dict('index'))
w = t[t.wick]
print('\nwick-only breaks, extra features:')
for col, bins in (('rsi', [0, 30, 100]), ('poke', [0, .25, 99]), ('R', [0, 10, 999])):
    g = w.groupby(pd.cut(w[col], bins), observed=True).back.agg(['mean', 'count']); g['mean'] = (g['mean'] * 100).round(); print(col, g.to_dict('index'))
print('\ncombos:')
for lab, msk in (('wick + RSI>40', t.wick & (t.rsi > 40)), ('wick + RSI>40 + opp engulf', t.wick & (t.rsi > 40) & (t.opp5 | t.opp15)),
                 ('RSI>40 (any break)', t.rsi > 40)):
    print(f'{lab:28s}', rate(t[msk]))
for lab, msk in (('body close + RSI<=35', ~t.wick & (t.rsi <= 35)), ('body close + poke>half box', ~t.wick & (t.poke > .5)),
                 ('body + (RSI<=35 or poke>half)', ~t.wick & ((t.rsi <= 35) | (t.poke > .5)))):
    g = t[msk]; print(f'{lab:28s}', f"{(1-g.back.mean())*100:.0f}% continued ({(~g.back).sum()}/{len(g)})")
